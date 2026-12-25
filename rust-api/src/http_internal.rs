//! HMAC-signed calls of the gate and the orchestrator.
//! The routes are complete. What they call (`handle_event`, `verify_lease` and so on) belongs to part 8, settling a lease to part 6.
use crate::{
    app::{Lane, Route, plain}, auth::{SessionOptions, create_session}, autoreview::effective_designations,
    checker::internal_hmac::{HEADER_DELIVERY, HEADER_SIGNATURE, HEADER_SIGNATURE_V2, HEADER_TIMESTAMP, HmacHeaders, InternalTier, RequestBinding, verify_internal, verify_internal_tiered}, context::{ApiSecrets, Ctx},
    http_boundary::{INTERNAL_BODY_LIMIT, PUBLIC_BODY_LIMIT, Reply, TaskRequest, attempt, parse_json_object, read_body},
    internal::{approver_involvement, reassignable_leases}, js::Ms, leases::{settle_lease, sweep_if_stale},
    ops::{consume_quota, handle_event, held_ids, record_delivery, verify_hmac_tiered, verify_lease}, people::{PersonRow, public_person}, research::read_research_brief,
    util::{ApiError, Category, DAY, MIN, Object, Res, fail, invalid, iso},
};
use parking_lot::Mutex;
use serde_json::{Value, json};
use std::collections::HashMap;

/// The per-address limit of `/internal` runs before the handler (app.rs). Signed GETs and involvement never consume a delivery.
pub const ROUTES: &[Route] = &[
    plain("POST", "/internal/events", Lane::Write, events),
    plain("POST", "/internal/quotas/consume", Lane::Write, consume),
    plain("GET", "/internal/leases/verify", Lane::Try, verify),
    plain("GET", "/internal/ids/held", Lane::Read, held),
    plain("GET", "/internal/orchestrator/research", Lane::Read, research),
    plain("GET", "/internal/people", Lane::Try, people),
    plain("GET", "/internal/designations", Lane::Read, designations),
    plain("POST", "/internal/approvals/involvement", Lane::Try, involvement),
    plain("GET", "/internal/leases/reassignable", Lane::Try, reassignable),
    plain("POST", "/internal/orchestrator/credential", Lane::Write, credential),
];

/// Whether `tier` is allowed to invoke `(method, path)` at all (before inspecting any `/internal/events` event type).
pub fn tier_allows_route(tier: InternalTier, method: &str, path: &str) -> bool {
    match tier {
        InternalTier::Core => true,
        InternalTier::Llm => matches!(
            (method, path),
            ("GET", "/internal/orchestrator/research")
                | ("POST", "/internal/orchestrator/credential")
                | ("GET", "/internal/leases/reassignable")
                | ("GET", "/internal/people")
                | ("POST", "/internal/events")
        ),
        InternalTier::Mirror => matches!(
            (method, path),
            ("GET", "/internal/people")
                | ("GET", "/api/v1/leases")
                | ("POST", "/internal/events")
        ),
    }
}

/// Whether `tier` is allowed to post `event_type` to `POST /internal/events`.
pub fn tier_allows_event(tier: InternalTier, event_type: Option<&str>) -> bool {
    match tier {
        InternalTier::Core => true,
        InternalTier::Llm => matches!(event_type, Some("auto-review.result" | "orchestrator.run")),
        InternalTier::Mirror => matches!(event_type, Some("mirror.feedback")),
    }
}

fn check_tier_route(tier: InternalTier, method: &str, path: &str) -> Res {
    if tier_allows_route(tier, method, path) { Ok(()) } else { fail(Category::NotEligible, "internal-tier-forbidden") }
}

fn check_tier_event(tier: InternalTier, body: &Object) -> Res {
    if tier_allows_event(tier, body.get("type").and_then(Value::as_str)) { Ok(()) } else { fail(Category::NotEligible, "internal-tier-forbidden") }
}

/// The signature headers of a request.
pub fn hmac_headers(c: &TaskRequest) -> HmacHeaders {
    HmacHeaders { timestamp: c.header(HEADER_TIMESTAMP), delivery: c.header(HEADER_DELIVERY), signature: c.header(HEADER_SIGNATURE), signature_v2: c.header(HEADER_SIGNATURE_V2) }
}

fn verify_tiered(secrets: &ApiSecrets, now: Ms, c: &TaskRequest, body: &str) -> Result<(String, InternalTier), &'static str> {
    let h = hmac_headers(c);
    let bound = RequestBinding { method: &c.raw.method, path_with_query: &c.raw_path_with_query() };
    verify_internal_tiered(
        &secrets.internal_hmac_key,
        secrets.internal_hmac_key_llm.as_deref(),
        secrets.internal_hmac_key_mirror.as_deref(),
        &h,
        body,
        now,
        Some(bound),
    ).map(|(delivery, tier)| (delivery.to_owned(), tier))
}

/// The delivery ID and matched tier of a request signed for this method, path and query, enforcing the tier route allowlist.
pub fn verify_request_tier(ctx: &Ctx, c: &TaskRequest, body: &str) -> Res<(String, InternalTier)> {
    let (delivery, tier) = verify_hmac_tiered(ctx, &hmac_headers(c), body, false, Some(RequestBinding { method: &c.raw.method, path_with_query: &c.raw_path_with_query() }))?;
    check_tier_route(tier, &c.raw.method, &c.path)?;
    Ok((delivery, tier))
}

/// The delivery ID of a request signed for this method, path and query. Claims nothing. Enforces the tier route allowlist.
pub fn verify_request(ctx: &Ctx, c: &TaskRequest, body: &str) -> Res<String> {
    verify_request_tier(ctx, c, body).map(|(delivery, _)| delivery)
}

/// The body limit of the signed commands.
fn signed_limit(path: &str) -> Option<usize> {
    match path {
        "/internal/events" => Some(INTERNAL_BODY_LIMIT),
        "/internal/quotas/consume" | "/internal/orchestrator/credential" | "/internal/approvals/involvement" => Some(PUBLIC_BODY_LIMIT),
        _ => None,
    }
}

/// Before the body is read: 401 without signature headers, or with malformed ones. A body above the limit is refused first, as after
/// reading it, where its length is known.
pub fn check_headers(secrets: &ApiSecrets, now: Ms, c: &TaskRequest, path: &str) -> Res {
    let Some(limit) = signed_limit(path) else { return Ok(()) };
    if read_body(c, limit).is_err() {
        return Ok(());
    }
    let bound = RequestBinding { method: &c.raw.method, path_with_query: &c.raw_path_with_query() };
    match verify_internal(&secrets.internal_hmac_key, &hmac_headers(c), "", now, Some(bound)) {
        Err(reason @ ("missing-signature-headers" | "malformed-signature-headers")) => fail(Category::Unauthenticated, reason),
        _ => Ok(()),
    }
}

/// What `signed_body` and signed GETs refuse, before the request waits for any database connection or write lock:
/// HMAC authentication across configured tiers + strict per-tier route and `/internal/events` event-type allowlists.
pub fn check_signature(secrets: &ApiSecrets, now: Ms, c: &TaskRequest, path: &str) -> Res {
    if let Some(limit) = signed_limit(path) {
        let raw = read_body(c, limit)?;
        let (_, tier) = verify_tiered(secrets, now, c, &raw).map_err(|reason| ApiError::new(Category::Unauthenticated, reason))?;
        check_tier_route(tier, &c.raw.method, path)?;
        if path == "/internal/events" && tier != InternalTier::Core {
            let body = parse_json_object(&raw)?;
            check_tier_event(tier, &body)?;
        }
        return Ok(());
    }
    if path.starts_with("/internal/") {
        let (_, tier) = verify_tiered(secrets, now, c, "").map_err(|reason| ApiError::new(Category::Unauthenticated, reason))?;
        check_tier_route(tier, &c.raw.method, path)?;
    }
    Ok(())
}

/// `signedBody(limit)`: size, then signature + tier route check, then JSON. Returns the delivery ID, tier, and body.
fn signed_body(ctx: &Ctx, c: &TaskRequest, limit: usize) -> Res<(String, InternalTier, Object)> {
    let raw = read_body(c, limit)?;
    let (delivery, tier) = attempt(verify_request_tier(ctx, c, &raw))?;
    Ok((delivery, tier, parse_json_object(&raw)?))
}

/// How long one answer of GET /internal/people and GET /internal/designations serves every caller. Both list everything,
/// and a batch of PR gate runs asks for each hundreds of times a minute.
const LIST_CACHE: Ms = 5_000;

/// By route.
#[derive(Default)]
struct SharedLists(Mutex<HashMap<&'static str, (Ms, Reply)>>);

/// `build`'s reply, reused for `LIST_CACHE`. Callers are authenticated before this, on every request.
fn shared(ctx: &Ctx, list: &'static str, build: impl FnOnce() -> Res<Value>) -> Res<Reply> {
    let (now, lists) = (ctx.now(), ctx.app.state.get(SharedLists::default));
    if let Some((_, reply)) = lists.0.lock().get(list).filter(|(at, _)| (0..LIST_CACHE).contains(&(now - at))) {
        return Ok(reply.clone());
    }
    let reply = Reply::json_reply(&attempt(build())?);
    lists.0.lock().insert(list, (now, reply.clone()));
    Ok(reply)
}

fn events(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    let (delivery, tier, body) = signed_body(ctx, c, INTERNAL_BODY_LIMIT)?;
    check_tier_event(tier, &body)?;
    let handle = || {
        attempt(record_delivery(ctx, &delivery))?;
        // A duplicate must never release another request's claim.
        match attempt(handle_event(ctx, &body, &format!("delivery:{delivery}"))) {
            Ok(result) => Ok(Reply::json_reply(&json!({ "delivery": delivery, "result": result }))),
            Err(e) => {
                ctx.db.run("DELETE FROM deliveries WHERE id = ?", [&delivery])?;
                Err(e)
            }
        }
    };
    // A push starts a content sync, which is a call to the outside, or imports right here.
    if body.get("type").and_then(Value::as_str) == Some("push") { handle() } else { ctx.db.at_once(handle)? }
}

fn consume(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    let (delivery, _, body) = signed_body(ctx, c, PUBLIC_BODY_LIMIT)?;
    attempt(record_delivery(ctx, &delivery))?;
    if !body.get("job_id").is_some_and(Value::is_string) || !body.get("person").is_some_and(Value::is_number) {
        return invalid("job_id, person");
    }
    Ok(Reply::json_reply(&attempt(consume_quota(ctx, &body, &format!("delivery:{delivery}")))?))
}

fn involvement(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    let (_, _, body) = signed_body(ctx, c, PUBLIC_BODY_LIMIT)?;
    Ok(Reply::json_reply(&attempt(approver_involvement(ctx, &body))?))
}

fn verify(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    attempt(verify_request(ctx, c, ""))?;
    // The gate checks one lease per PR: settle that lease only (as a sweep would), not every active lease.
    if let Some(lease) = c.query("lease").filter(|l| !l.is_empty()) {
        attempt(settle_lease(ctx, lease, ctx.now(), None))?;
    }
    Ok(Reply::json_reply(&attempt(verify_lease(ctx, c.query("lease"), c.query("holder"), c.query("finding")))?))
}

fn held(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    attempt(verify_request(ctx, c, ""))?;
    Ok(Reply::json_reply(&attempt(held_ids(ctx, c.query("holder")))?))
}

fn research(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    attempt(verify_request(ctx, c, ""))?;
    Ok(Reply::json_reply(&attempt(read_research_brief(ctx))?))
}

fn people(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    attempt(verify_request(ctx, c, ""))?;
    shared(ctx, "people", || {
        let rows = ctx.db.all::<PersonRow>("SELECT * FROM people ORDER BY id", [])?;
        Ok(json!({ "people": rows.iter().map(|p| public_person(ctx, p)).collect::<Res<Vec<_>>>()? }))
    })
}

fn designations(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    attempt(verify_request(ctx, c, ""))?;
    shared(ctx, "designations", || Ok(json!({ "designations": effective_designations(ctx)? })))
}

fn reassignable(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    attempt(verify_request(ctx, c, ""))?;
    attempt(sweep_if_stale(ctx))?;
    Ok(Reply::json_reply(&attempt(reassignable_leases(ctx, c.query("after"), c.query("limit")))?))
}

/// A credential for one orchestrator run: once per run ID, at most 60 a day.
fn credential(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    let (delivery, _, body) = signed_body(ctx, c, PUBLIC_BODY_LIMIT)?;
    attempt(record_delivery(ctx, &delivery))?;
    let valid = |r: &&str| (1..=64).contains(&r.len()) && r.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-');
    let Some(run) = body.get("run_id").and_then(Value::as_str).filter(valid) else { return invalid("run_id") };
    let recent = attempt(ctx.db.count("SELECT COUNT(*) AS n FROM orchestrator_credentials WHERE at > ?", [iso(ctx.now() - DAY)]))?;
    if recent >= 60 {
        return Err(ApiError::new(Category::RateLimited, "orchestrator-credentials-per-day").retry(3600.0).into());
    }
    if attempt(ctx.db.run("INSERT OR IGNORE INTO orchestrator_credentials (run_id, at) VALUES (?, ?)", [run, &ctx.now_iso()]))? == 0 {
        return fail(Category::IdempotencyConflict, "credential-already-issued-for-run");
    }
    let options = SessionOptions { run_id: Some(run.to_owned()), ttl: Some(ctx.config.orchestrator_run_minutes * MIN) };
    let t = attempt(create_session(ctx, 0, "orchestrator", "run", options))?;
    Ok(Reply::json_reply(&json!({ "delivery": delivery, "access_token": t.access_token, "expires_at": t.access_expires_at, "session_id": t.session_id })))
}
