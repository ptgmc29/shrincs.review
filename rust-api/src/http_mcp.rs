//! The MCP endpoint (ADRs 0029, 0041): public reads and bearer-only questions and bug filing.
use crate::{
    app::{Lane, Route, addr_key, charge_public_read, plain}, auth::{Auth, authenticate}, context::Ctx, http_boundary::{Reply, TaskRequest, attempt, read_body}, js,
    mcp::server::{McpAuth, handle_mcp}, people::{is_maintainer, person_row}, ratelimit::WorkBudgets, throughput::is_schnitzel, util::{Error, Res},
};
use parking_lot::Mutex;
use serde_json::json;
use std::{sync::LazyLock, time::Instant};

/// RAII guard that settles an acquired `mcp_work` concurrency slot on normal return, early error, or panic unwind.
struct McpWorkGuard<'a> {
    budgets: &'a Mutex<WorkBudgets>,
    key: String,
    started: f64,
    reserve_ms: f64,
    burst: f64,
    share: f64,
    max_entries: usize,
    idle_ms: f64,
    now: fn() -> f64,
}

impl Drop for McpWorkGuard<'_> {
    fn drop(&mut self) {
        let ended = (self.now)();
        self.budgets.lock().settle(
            &self.key,
            ended - self.started,
            self.reserve_ms,
            self.burst,
            self.share,
            ended,
            self.max_entries,
            self.idle_ms,
        );
    }
}

/// The handler calls `app::public_read` itself. Stateless server: no stream (GET) and no sessions to delete (DELETE).
pub const ROUTES: &[Route] = &[
    plain("POST", "/api/v1/mcp", Lane::Write, mcp),
    plain("GET", "/api/v1/mcp", Lane::Read, mcp_method_error),
    plain("DELETE", "/api/v1/mcp", Lane::Read, mcp_method_error),
    plain("PUT", "/api/v1/mcp", Lane::Read, mcp_method_error),
    plain("PATCH", "/api/v1/mcp", Lane::Read, mcp_method_error),
];

/// A JSON-RPC error outside the SDK.
pub fn rpc_error(status: u16, code: i64, message: &str, retry_after: Option<f64>) -> Reply {
    let mut error = json!({ "code": code, "message": message });
    if let Some(s) = retry_after {
        error["data"] = json!({ "retry_after": js::num(s) });
    }
    let r = Reply::new(status, "application/json", js::stringify(&json!({ "jsonrpc": "2.0", "id": null, "error": error }))).header("cache-control", "no-store");
    let r = match retry_after { Some(s) => r.header("retry-after", js::number_text(s)), None => r };
    if status == 405 { r.header("allow", "POST") } else { r }
}

/// Authenticated-IP backstop multiplier for T1+ MCP callers sharing a NAT/sandbox egress IP (#59570).
/// Keeps single-IP Sybil fan-out bounded while isolating signed-in T1+ contributors from anonymous `public-reads` contention.
const AUTH_IP_BACKSTOP_MULTIPLIER: f64 = 5.0;

/// Authenticate the optional Bearer header once (cookies are never accepted on MCP) and enforce rate limits before the body.
/// - Schnitzel's authenticated bearer bypasses IP/MCP buckets for swarm throughput.
/// - Authenticated T1+ contributors (and maintainers) use a per-person MCP bucket (`mcp_person:<id>`) plus an
///   authenticated-IP backstop (`mcp_auth_ip:<addr>`) instead of the shared anonymous `public-reads` IP bucket (#59570).
/// - Anonymous and T0 callers remain on the shared per-IP `public-reads` and `mcp:<addr>` buckets (plus `mcp-anonymous-work`
///   for anonymous callers) so unauthenticated or T0 Sybils behind one IP cannot amplify CPU load.
pub fn limits_auth(ctx: &Ctx, c: &TaskRequest) -> Res<Option<Auth>> {
    // ask_question and report_bug write only with a bearer (agent session); cookies are not accepted here.
    let auth = authenticate(ctx, c.header("authorization").as_deref(), None)?;
    if !c.charged {
        let person = auth.as_ref().filter(|a| a.session.role != "orchestrator").map(|a| a.person);
        if person.map_or(Ok(false), |id| is_schnitzel(ctx, id))? {
            return Ok(auth);
        }
        let per_min = ctx.policy.rate("mcp_calls_per_minute_per_address", 60.0);
        let burst = ctx.policy.rate("mcp_burst", 20.0);
        let now = ctx.now();
        let trusted_person = match person {
            Some(id) if is_maintainer(ctx, id) || person_row(ctx, id)?.is_some_and(|p| p.tier != "T0" && !p.tier.is_empty()) => Some(id),
            _ => None,
        };
        if let Some(id) = trusted_person {
            // Check per-person first so a single noisy contributor cannot drain the shared NAT backstop for peers.
            ctx.app.limiter.lock().take(&format!("mcp_person:{id}"), burst, per_min / 60_000.0, now, "mcp-calls-per-person")?;
            ctx.app.ip_limiter.lock().take(
                &format!("mcp_auth_ip:{}", addr_key(ctx, c)),
                burst * AUTH_IP_BACKSTOP_MULTIPLIER,
                (per_min * AUTH_IP_BACKSTOP_MULTIPLIER) / 60_000.0,
                now,
                "mcp-calls-per-address",
            )?;
        } else {
            charge_public_read(ctx, c)?;
            ctx.app.ip_limiter.lock().take(&format!("mcp:{}", addr_key(ctx, c)), burst, per_min / 60_000.0, now, "mcp-calls-per-address")?;
        }
    }
    Ok(auth)
}

/// The shared public-read bucket and a dedicated per-address/per-person MCP bucket (policy/rates.yaml mcp_*). They come before the body.
pub fn limits(ctx: &Ctx, c: &TaskRequest) -> Res {
    limits_auth(ctx, c).map(|_| ())
}

fn mcp(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    let (auth, body) = match attempt(limits_auth(ctx, c).and_then(|auth| Ok((auth, read_body(c, ctx.policy.rate("mcp_body_limit_bytes", 131_072.0) as usize)?)))) {
        Ok(pair) => pair,
        Err(Error::Api(e)) => return Ok(rpc_error(e.status, -32000, &e.message(), e.retry_after)),
        Err(e) => return Err(e),
    };
    let Some(parsed) = js::parse(&body) else { return Ok(rpc_error(400, -32700, "parse error: body must be JSON", None)) };
    if parsed.is_array() {
        return Ok(rpc_error(400, -32600, "invalid request: JSON-RPC batch arrays are not supported", None));
    }
    // Calls without a session each have their own allowance of working time, keyed by caller address, so one anonymous
    // caller cannot exhaust the allowance for everyone else. It counts real time, not the clock of `ctx`.
    static START: LazyLock<Instant> = LazyLock::new(Instant::now);
    let now: fn() -> f64 = || START.elapsed().as_secs_f64() * 1000.0;
    let (burst, share) = (ctx.policy.rate("mcp_anonymous_work_burst_ms", 10_000.0), ctx.policy.rate("mcp_anonymous_work_share", 0.5));
    let reserve_ms = ctx.policy.rate("mcp_anonymous_work_reserve_ms", 50.0).max(0.0);
    let max_in_flight = ctx.policy.rate("mcp_anonymous_work_max_concurrent", 2.0).max(1.0).min(f64::from(u16::MAX)) as u16;
    let max_entries = ctx.policy.rate("mcp_anonymous_work_max_addresses", 4_096.0).max(1.0) as usize;
    let idle_ms = ctx.policy.rate("mcp_anonymous_work_idle_seconds", 300.0).max(0.0) * 1000.0;
    let started = now();
    let key = auth.is_none().then(|| addr_key(ctx, c));

    let _work_guard = if let Some(key) = key {
        let wait = ctx.app.mcp_work.lock().try_acquire(&key, burst, share, started, reserve_ms, max_in_flight, max_entries, idle_ms);
        if let Err(wait) = wait {
            return Ok(rpc_error(429, -32000, "rate-limited: mcp-anonymous-work (sign in for your own allowance; bearer tokens on read calls bypass the anonymous budget)", Some(wait)));
        }
        Some(McpWorkGuard { budgets: &ctx.app.mcp_work, key, started, reserve_ms, burst, share, max_entries, idle_ms, now })
    } else {
        None
    };
    let caller = McpAuth { person: auth.as_ref().filter(|a| a.session.role != "orchestrator").map(|a| a.person), request_id: c.request_id.clone() };
    let reply = handle_mcp(ctx, c, &parsed, &caller);
    drop(_work_guard);
    Ok(reply?.header("cache-control", "no-store"))
}

/// 405 per the Streamable HTTP transport.
fn mcp_method_error(_: &Ctx, _: &TaskRequest) -> Res<Reply> {
    Ok(rpc_error(405, -32000, "method not allowed: POST JSON-RPC messages to this endpoint", None))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn mcp_work_guard_settles_slot_on_panic_unwind() {
        let budgets = Mutex::new(WorkBudgets::default());
        let fixed_now: fn() -> f64 = || 100.0;
        budgets.lock().try_acquire("addr-1", 10_000.0, 0.5, 50.0, 50.0, 1, 2, 60_000.0).unwrap();
        // While in flight, a second concurrent acquire is rejected.
        assert!(budgets.lock().try_acquire("addr-1", 10_000.0, 0.5, 50.0, 50.0, 1, 2, 60_000.0).is_err());

        let panicked = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            let _guard = McpWorkGuard {
                budgets: &budgets,
                key: "addr-1".into(),
                started: 50.0,
                reserve_ms: 50.0,
                burst: 10_000.0,
                share: 0.5,
                max_entries: 2,
                idle_ms: 60_000.0,
                now: fixed_now,
            };
            panic!("simulated handler panic");
        }));
        assert!(panicked.is_err());

        // Slot must be released after unwind so the next acquire succeeds and the entry can be evicted.
        assert!(budgets.lock().try_acquire("addr-1", 10_000.0, 0.5, 100.0, 50.0, 1, 2, 60_000.0).is_ok());
    }
}
