//! Reads of the points ledger.
use crate::{
    checker::{ledger_reasons::explain_ledger_entry, points::REVERSAL_EVENT},
    context::Ctx,
    graveyard_mission::MISSION_CHECK_EVENT,
    js,
    settle::ReversalCauseHelper,
    util::{Res, parse_json},
};
use parking_lot::Mutex;
use serde_json::{Value, json};
use std::collections::{HashMap, HashSet};

crate::row! {
    struct LedgerRow {
        seq: i64, person: i64, centipoints: f64, event: String, subject: String, policy_version: String, at: String, agent: Option<String>, reverses: Option<i64>,
        reversal_reason: Option<String>,
    }
}

/// Entries in sequence order, including reversals and their derived explanations: the whole ledger for the snapshot, or the
/// entries of one person.
pub fn read_ledger_entries(ctx: &Ctx, person: Option<i64>) -> Res<Vec<Value>> {
    let rows = match person {
        None => ctx.db.all::<LedgerRow>("SELECT * FROM ledger ORDER BY seq", [])?,
        Some(person) => ctx.db.all::<LedgerRow>("SELECT * FROM ledger WHERE person = ? ORDER BY seq", [person])?,
    };
    let events: HashMap<i64, &str> = rows.iter().map(|r| (r.seq, r.event.as_str())).collect();
    let mut causes: Option<ReversalCauseHelper> = None;
    let mut out = Vec::with_capacity(rows.len());
    for r in &rows {
        let mut v = json!({
            "seq": r.seq, "person": r.person, "centipoints": js::num(r.centipoints), "event": r.event, "subject": r.subject, "policy_version": r.policy_version,
            "at": r.at, "agent": parse_json(r.agent.as_deref()), "reverses": r.reverses,
        });
        let stored = r.reversal_reason.as_deref().map(str::trim).filter(|reason| !reason.is_empty());
        let mut reason: Option<String> = stored.map(str::to_owned);
        if reason.is_none() && r.event == REVERSAL_EVENT {
            let original = match r.reverses {
                Some(seq) => match events.get(&seq).copied() {
                    Some(event) => Some(event.to_owned()),
                    None => ctx.db.get::<String>("SELECT event FROM ledger WHERE seq = ?", [seq])?,
                },
                None => None,
            };
            if let (Some(original), Some(repo)) = (original, ctx.repo.as_ref()) {
                let helper = causes.get_or_insert_with(|| ReversalCauseHelper::new(ctx, repo));
                reason = Some(helper.reason(&original, &r.subject, r.person, None)?);
            }
        }
        if let Some((code, note)) = explain_ledger_entry(&r.event, r.reverses, reason.as_deref(), |seq| events.get(&seq).copied()) {
            v["reason_code"] = code.into();
            v["note"] = note.into();
        }
        out.push(v);
    }
    Ok(out)
}

/// `{ ledger_entry_count, ledger_max_seq }`: the watermark that public snapshots and authenticated ledger reads share, to
/// compare how fresh they are.
pub fn read_ledger_watermark(ctx: &Ctx) -> Res<(i64, Option<i64>)> {
    Ok(ctx.db.get::<(i64, Option<i64>)>("SELECT COUNT(*) AS ledger_entry_count, MAX(seq) AS ledger_max_seq FROM ledger", [])?.unwrap_or_default())
}

#[derive(Default)]
struct CrossChecksState {
    total_count: i64,
    last_seq: i64,
    last_at: String,
    cross_checks: i64,
    reversed_mission: HashSet<i64>,
}

#[derive(Default)]
struct CrossChecksMemo(Mutex<CrossChecksState>);

/// Non-reversed `graveyard-mission-check` ledger entries, matching `site/src/lib/board.ts` `crossChecksDone()`.
/// Incrementally maintained across calls using the append-only `ledger` watermark so repeated live-status and
/// board reads stay O(delta) instead of rescanning hundreds of thousands of ledger rows.
pub fn cross_checks_done(ctx: &Ctx) -> Res<i64> {
    let (total_count, max_seq) = read_ledger_watermark(ctx)?;
    let Some(max_seq) = max_seq.filter(|_| total_count > 0) else {
        let memo = ctx.app.state.get(CrossChecksMemo::default);
        *memo.0.lock() = CrossChecksState::default();
        return Ok(0);
    };
    let memo = ctx.app.state.get(CrossChecksMemo::default);
    let mut state = memo.0.lock();

    if state.total_count == total_count && state.last_seq == max_seq {
        let same_head = ctx.db.get::<String>("SELECT at FROM ledger WHERE seq = ?", [max_seq])?.as_deref() == Some(state.last_at.as_str());
        if same_head {
            return Ok(state.cross_checks);
        }
    }

    let can_advance = state.total_count > 0
        && total_count > state.total_count
        && max_seq > state.last_seq
        && ctx.db.get::<String>("SELECT at FROM ledger WHERE seq = ?", [state.last_seq])?.as_deref() == Some(state.last_at.as_str());

    if can_advance {
        let rows = ctx.db.all::<(i64, String, Option<i64>, String)>(
            "SELECT seq, event, reverses, at FROM ledger WHERE seq > ? AND seq <= ? ORDER BY seq",
            [state.last_seq, max_seq],
        )?;
        if state.total_count + rows.len() as i64 == total_count {
            for (seq, event, reverses, at) in rows {
                if event == MISSION_CHECK_EVENT {
                    let already_reversed = ctx.db.get::<i64>("SELECT 1 FROM ledger WHERE reverses = ? LIMIT 1", [seq])?.is_some();
                    if already_reversed {
                        state.reversed_mission.insert(seq);
                    } else {
                        state.cross_checks += 1;
                    }
                }
                if let Some(target) = reverses {
                    if target <= state.last_seq
                        && ctx.db.get::<String>("SELECT event FROM ledger WHERE seq = ?", [target])?.as_deref() == Some(MISSION_CHECK_EVENT)
                        && state.reversed_mission.insert(target)
                    {
                        state.cross_checks -= 1;
                    }
                }
                state.last_seq = seq;
                state.last_at = at;
            }
            state.total_count = total_count;
            return Ok(state.cross_checks);
        }
    }

    let last_at = ctx.db.get::<String>("SELECT at FROM ledger WHERE seq = ?", [max_seq])?.unwrap_or_default();
    let raw_checks = ctx.db.count("SELECT COUNT(*) AS n FROM ledger WHERE event = ?", [MISSION_CHECK_EVENT])?;
    let reversed_mission: HashSet<i64> = ctx
        .db
        .all::<i64>(
            "SELECT DISTINCT r.reverses FROM ledger r JOIN ledger o ON o.seq = r.reverses WHERE r.reverses IS NOT NULL AND o.event = ?",
            [MISSION_CHECK_EVENT],
        )?
        .into_iter()
        .collect();
    let cross_checks = (raw_checks - reversed_mission.len() as i64).max(0);
    *state = CrossChecksState { total_count, last_seq: max_seq, last_at, cross_checks, reversed_mission };
    Ok(cross_checks)
}
