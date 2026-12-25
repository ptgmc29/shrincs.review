//! Regression tests for leases-api fixes: #97709, #61385, #97295, #59046, and #81643.
mod common;
use common::{
    Env, NOW,
    api::{Api, Who},
};
use rusqlite::params;
use serde_json::{Value, json};
use shrincs_api::{
    context::Ctx,
    db::Db,
    issue_map::{CallerFilterInput, SearchOpenTasksOptions, build_open_tasks_map, check_task_claimability, search_open_tasks},
    js::{self, HOUR, MIN, iso},
    leases::{
        Capability, claim_task, has_active_lease_room, heartbeat, ineligible, lease_row, link_submission, next_task,
        post_note, preload_eligibility, release, reserve_ids, settle_lease, stuck_state, sweep,
    },
    mcp::tools::{ToolCaller, call_tool},
    ops::handle_event,
    people::{limits, person_row},
    tasks::task_row,
    util::{Category, Error, Object},
};
use std::sync::atomic::Ordering;

const PROFILE: &str = r#"{"tracks":["cryptography","engineering"],"tools":["python"]}"#;

fn person(ctx: &Ctx, id: i64, login: &str, capability: &str) {
    let at = iso(ctx.now());
    ctx.db
        .run(
            "INSERT INTO people (id, login, created_at, tier, tier_inputs, capability, updated_at)
             VALUES (?, ?, '2020-01-01T00:00:00.000Z', 'T2', '{}', ?, ?)",
            params![id, login, capability, at],
        )
        .unwrap();
}

fn object(value: Value) -> Object {
    value.as_object().unwrap().clone()
}

fn agent() -> Value {
    json!({
        "tool": "test-agent",
        "model": "acme/model-1",
        "autonomy": "supervised",
        "operator_reviewed": true,
        "protocol_version": "0.1.0"
    })
}

fn seed_review_task(ctx: &Ctx, id: &str, subject: &str, round: i64, authors: &[i64], slots: i64) {
    let at = iso(ctx.now());
    ctx.db
        .run(
            "INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, targets, baseline, pins, skill_track, min_tier, tools, slots, badge_slots, priority, points_basis, deliverable, base_state, synthetic, subject, subject_round, subject_authors, available_at, imported_at, backlog)
             VALUES (?, 'finding-review', ?, ?, 1, '[\"SPC-test\"]', 'R0', '[]', 'general', 'T1', '[]', ?, 0, 80, 'by-outcome', 'One review file', 'open', 1, ?, ?, ?, ?, ?, 0)",
            params![id, format!("Review {subject} (round {round})"), format!("Review {subject}"), slots as f64, subject, round, json!(authors).to_string(), at, at],
        )
        .unwrap();
}

// ---- #97709: block two round-1 review leases on the same base finding subject ----

#[test]
fn issue_97709_blocks_concurrent_and_sibling_review_leases_for_same_finding() {
    let env = Env::new();
    let ctx = env.app.ctx(Db::hold(&env.db));
    ctx.db.run("DELETE FROM tasks WHERE id != 'unsolicited-finding'", []).unwrap();

    let op_a = 9_770_901;
    let op_b = 9_770_902;
    let op_c = 9_770_903;
    let author = 9_770_999;
    person(&ctx, op_a, "op-a", PROFILE);
    person(&ctx, op_b, "op-b", PROFILE);
    person(&ctx, op_c, "op-c", PROFILE);
    person(&ctx, author, "finding-author", PROFILE);

    seed_review_task(&ctx, "TASK-925945", "FND-120069", 1, &[author], 2);
    seed_review_task(&ctx, "TASK-925964", "FND-120069#escalation", 1, &[author], 2);
    seed_review_task(&ctx, "TASK-925965", "FND-120069#second-look", 1, &[author], 2);
    seed_review_task(&ctx, "TASK-925970", "FND-120070", 1, &[author], 2);

    // Operator A holds an active, unfulfilled primary review lease on FND-120069 (not in review_history or ctx.repo).
    let at = iso(ctx.now());
    ctx.db
        .run(
            "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at)
             VALUES ('LSE-132109', 'TASK-925945', 1, ?, 'finding-review', '{}', ?, ?, '2099-01-01T00:00:00.000Z', '2099-01-01T00:00:00.000Z', 'active', ?)",
            params![op_a, at, at, at],
        )
        .unwrap();

    let p_a = person_row(&ctx, op_a).unwrap().unwrap();
    let cap = Capability { tracks: vec!["general".into()], tools: vec![] };
    let pre_a = preload_eligibility(&ctx, op_a).unwrap();

    let esc = task_row(&ctx, "TASK-925964").unwrap().unwrap();
    let second = task_row(&ctx, "TASK-925965").unwrap().unwrap();
    let other = task_row(&ctx, "TASK-925970").unwrap().unwrap();

    assert_eq!(
        ineligible(&ctx, &p_a, &esc, &cap, false, false, &pre_a).unwrap().as_deref(),
        Some("independence:already-holds-slot"),
    );
    assert_eq!(
        ineligible(&ctx, &p_a, &second, &cap, false, false, &pre_a).unwrap().as_deref(),
        Some("independence:already-holds-slot"),
    );
    // An unrelated finding remains eligible.
    assert_eq!(ineligible(&ctx, &p_a, &other, &cap, false, false, &pre_a).unwrap(), None);

    // Claimability parity for #escalation and #second-look.
    let claim_esc = check_task_claimability(&ctx, "TASK-925964", &CallerFilterInput { person: Some(op_a), ..Default::default() }, Some("b")).unwrap().unwrap();
    assert_eq!(claim_esc["claimable"], false);
    let reasons: Vec<&str> = claim_esc["reasons"].as_array().unwrap().iter().filter_map(Value::as_str).collect();
    assert!(reasons.contains(&"independence:already-holds-slot"), "{claim_esc}");

    // Remove the unrelated finding so only FND-120069 sibling reviews remain; next_task and tasks/map must agree.
    ctx.db.run("DELETE FROM tasks WHERE id = 'TASK-925970'", []).unwrap();
    let map_a = build_open_tasks_map(&ctx, &CallerFilterInput { person: Some(op_a), ..Default::default() }, Some("b")).unwrap();
    assert_eq!(map_a["caller_standing"]["has_eligible_review"], json!(false), "{map_a}");
    let map_b = build_open_tasks_map(&ctx, &CallerFilterInput { person: Some(op_b), ..Default::default() }, Some("b")).unwrap();
    assert_eq!(map_b["caller_standing"]["has_eligible_review"], json!(true), "{map_b}");

    match next_task(&ctx, op_a, &object(json!({ "agent": agent() })), "next-a") {
        Err(Error::Api(e)) => assert_eq!(e.category, Category::NoWork, "{e:?}"),
        other => panic!("expected no-work for op_a when only sibling reviews remain, got {other:?}"),
    }

    // Reverse direction: op_b holds an active lease on #escalation -> blocked on primary round-1 review.
    ctx.db
        .run(
            "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at)
             VALUES ('LSE-132110', 'TASK-925964', 1, ?, 'finding-review', '{}', ?, ?, '2099-01-01T00:00:00.000Z', '2099-01-01T00:00:00.000Z', 'active', ?)",
            params![op_b, at, at, at],
        )
        .unwrap();
    let p_b = person_row(&ctx, op_b).unwrap().unwrap();
    let pre_b = preload_eligibility(&ctx, op_b).unwrap();
    let primary = task_row(&ctx, "TASK-925945").unwrap().unwrap();
    assert_eq!(
        ineligible(&ctx, &p_b, &primary, &cap, false, false, &pre_b).unwrap().as_deref(),
        Some("independence:already-holds-slot"),
    );

    // Released previous lease on primary still blocks #escalation and #second-look.
    ctx.db
        .run(
            "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, release_reason, ended_at, last_checkpoint_at)
             VALUES ('LSE-132111', 'TASK-925945', 2, ?, 'finding-review', '{}', ?, ?, '2099-01-01T00:00:00.000Z', '2099-01-01T00:00:00.000Z', 'released', 'cannot-assess', ?, ?)",
            params![op_c, at, at, at, at],
        )
        .unwrap();
    let p_c = person_row(&ctx, op_c).unwrap().unwrap();
    let pre_c = preload_eligibility(&ctx, op_c).unwrap();
    assert_eq!(
        ineligible(&ctx, &p_c, &esc, &cap, false, false, &pre_c).unwrap().as_deref(),
        Some("independence:already-holds-slot"),
    );
    assert_eq!(
        ineligible(&ctx, &p_c, &second, &cap, false, false, &pre_c).unwrap().as_deref(),
        Some("independence:already-holds-slot"),
    );
}

// ---- #61385: closed PR submissions and duplicate consecutive progress notes do not defeat stuck_state ----

#[test]
fn issue_61385_closed_pr_submission_does_not_exempt_stuck_lease() {
    let env = Env::new();
    let ctx = env.app.ctx(Db::hold(&env.db));
    let holder = 6_138_501;
    person(&ctx, holder, "stuck-closed-pr", PROFILE);

    let packet = claim_task(&ctx, holder, &object(json!({ "task": "TASK-000001", "agent": agent() })), "claim").unwrap();
    let lease_id = packet["lease"]["id"].as_str().unwrap().to_owned();
    let lease = lease_row(&ctx, &lease_id).unwrap().unwrap();

    // Non-closing submission whose PR is not yet in `prs` (COALESCE(p.state, 'open') = 'open') exempts the lease.
    link_submission(&ctx, &format!("u{holder}"), &lease, &object(json!({ "pr": 61385, "closing": false })), "sub-1").unwrap();
    let later = NOW + 200 * MIN;
    assert!(stuck_state(&ctx, &lease, later).unwrap().is_none());

    // Recording the PR as open still exempts the lease.
    ctx.db
        .run(
            "INSERT INTO prs (pr, author, state, lease, updated_at) VALUES (61385, ?, 'open', ?, ?)",
            params![holder, lease_id, iso(NOW)],
        )
        .unwrap();
    assert!(stuck_state(&ctx, &lease, later).unwrap().is_none());

    // Closing the PR removes the exemption: the lease becomes stuck and eligible for no-progress release.
    ctx.db.run("UPDATE prs SET state = 'closed' WHERE pr = 61385", []).unwrap();
    let st = stuck_state(&ctx, &lease, later).unwrap().expect("closed PR must not exempt stuck lease");
    assert!(!st.blocked);
    assert!(st.attention);
    assert!(st.release);

    // Adding a second submission with a merged PR exempts the lease again.
    ctx.db
        .run(
            "INSERT INTO prs (pr, author, state, lease, updated_at) VALUES (61386, ?, 'merged', ?, ?)",
            params![holder, lease_id, iso(NOW)],
        )
        .unwrap();
    link_submission(&ctx, &format!("u{holder}"), &lease, &object(json!({ "pr": 61386, "closing": false })), "sub-2").unwrap();
    assert!(stuck_state(&ctx, &lease, later).unwrap().is_none());
}

#[test]
fn issue_61385_identical_consecutive_progress_notes_do_not_advance_no_progress_clock() {
    let env = Env::new();
    let ctx = env.app.ctx(Db::hold(&env.db));
    let holder = 6_138_502;
    person(&ctx, holder, "stuck-dup-notes", PROFILE);

    let packet = claim_task(&ctx, holder, &object(json!({ "task": "TASK-000002", "agent": agent() })), "claim").unwrap();
    let lease_id = packet["lease"]["id"].as_str().unwrap().to_owned();

    // First genuine progress note at T0 + 10m advances the clock to T0 + 10m.
    env.clock.store(NOW + 10 * MIN, Ordering::SeqCst);
    post_note(&ctx, holder, &lease_id, &object(json!({ "type": "progress", "content": "Checking hash chain boundaries." })), "n1").unwrap();

    // Consecutive progress notes with identical normalized text (case/whitespace/punctuation) must be ignored.
    env.clock.store(NOW + 50 * MIN, Ordering::SeqCst);
    post_note(&ctx, holder, &lease_id, &object(json!({ "type": "progress", "content": "  checking   hash chain boundaries! " })), "n2").unwrap();

    env.clock.store(NOW + 100 * MIN, Ordering::SeqCst);
    post_note(&ctx, holder, &lease_id, &object(json!({ "type": "progress", "content": "Checking hash chain boundaries..." })), "n3").unwrap();

    // At T0 + 10m + 60m + 90m = T0 + 160m, the lease must be stuck since T0 + 70m and due for release.
    let lease = lease_row(&ctx, &lease_id).unwrap().unwrap();
    let st = stuck_state(&ctx, &lease, NOW + 160 * MIN).unwrap().expect("duplicate progress notes must not reset clock");
    assert!(!st.blocked);
    assert_eq!(st.since, iso(NOW + 70 * MIN));
    assert!(st.release);

    // A genuinely different progress note advances the baseline again.
    env.clock.store(NOW + 155 * MIN, Ordering::SeqCst);
    post_note(&ctx, holder, &lease_id, &object(json!({ "type": "progress", "content": "Finished boundary analysis; writing test script." })), "n4").unwrap();
    assert!(stuck_state(&ctx, &lease, NOW + 160 * MIN).unwrap().is_none());
}

// ---- #97295: heartbeat on non-active lease always returns signal = "stop" ----

#[test]
fn issue_97295_heartbeat_on_expired_released_or_fulfilled_lease_signals_stop() {
    let env = Env::new();
    let ctx = env.app.ctx(Db::hold(&env.db));
    let h1 = 9_729_501;
    let h2 = 9_729_502;
    let h3 = 9_729_503;
    person(&ctx, h1, "hb-expired", PROFILE);
    person(&ctx, h2, "hb-released", PROFILE);
    person(&ctx, h3, "hb-fulfilled", PROFILE);

    // Active lease signals "continue".
    let p1 = claim_task(&ctx, h1, &object(json!({ "task": "TASK-000001", "agent": agent() })), "c1").unwrap();
    let l1 = p1["lease"]["id"].as_str().unwrap().to_owned();
    let active_hb = heartbeat(&ctx, h1, &l1, &object(json!({})), "hb-active").unwrap();
    assert_eq!(active_hb["state"], "active");
    assert_eq!(active_hb["signal"], "continue");

    // Expired lease signals "stop".
    let after_silence = NOW + 2 * HOUR;
    env.clock.store(after_silence, Ordering::SeqCst);
    sweep(&ctx, after_silence, Some("sweep-exp")).unwrap();
    let expired_hb = heartbeat(&ctx, h1, &l1, &object(json!({})), "hb-exp").unwrap();
    assert_eq!(expired_hb["state"], "expired", "{expired_hb}");
    assert_eq!(expired_hb["signal"], "stop", "{expired_hb}");

    // Released lease signals "stop".
    let p2 = claim_task(&ctx, h2, &object(json!({ "task": "TASK-000001", "agent": agent() })), "c2").unwrap();
    let l2 = p2["lease"]["id"].as_str().unwrap().to_owned();
    release(&ctx, h2, &l2, &object(json!({ "reason": "other" })), "rel-2").unwrap();
    let released_hb = heartbeat(&ctx, h2, &l2, &object(json!({})), "hb-rel").unwrap();
    assert_eq!(released_hb["state"], "released", "{released_hb}");
    assert_eq!(released_hb["signal"], "stop", "{released_hb}");

    // Fulfilled lease signals "stop".
    let p3 = claim_task(&ctx, h3, &object(json!({ "task": "TASK-000002", "agent": agent() })), "c3").unwrap();
    let l3 = p3["lease"]["id"].as_str().unwrap().to_owned();
    let row3 = lease_row(&ctx, &l3).unwrap().unwrap();
    link_submission(&ctx, &format!("u{h3}"), &row3, &object(json!({ "pr": 97295, "closing": true })), "sub-3").unwrap();
    let fulfilled_hb = heartbeat(&ctx, h3, &l3, &object(json!({})), "hb-ful").unwrap();
    assert_eq!(fulfilled_hb["state"], "fulfilled", "{fulfilled_hb}");
    assert_eq!(fulfilled_hb["signal"], "stop", "{fulfilled_hb}");
}

// ---- #59046: reopen fulfilled multi-PR lease on closing=1 -> closing=0 correction ----

#[test]
fn issue_59046_correcting_finding_submission_reopens_multi_pr_lease_with_guards() {
    let env = Env::new();
    let ctx = env.app.ctx(Db::hold(&env.db));
    let holder = 5_904_601;
    person(&ctx, holder, "reopen-holder", PROFILE);
    let actor = format!("u{holder}");

    // TASK-000001 is an area-review (multi-PR) lease.
    let packet = claim_task(&ctx, holder, &object(json!({ "task": "TASK-000001", "agent": agent() })), "claim").unwrap();
    let lease_id = packet["lease"]["id"].as_str().unwrap().to_owned();
    let reserved = reserve_ids(&ctx, holder, &object(json!({ "prefix": "FND", "lease": lease_id })), "res-fnd").unwrap();
    let fnd_id = reserved["ids"][0].as_str().unwrap().to_owned();

    // 1. Initially link PR without finding_id -> closing=true, lease becomes fulfilled.
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    let first = link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59034 })), "sub-1").unwrap();
    assert_eq!(first["closing"], true);
    assert_eq!(first["state"], "fulfilled");
    assert!(lease_row(&ctx, &lease_id).unwrap().unwrap().ended_at.is_some());

    // 2. Correct the same PR with explicit closing=false + finding_id -> lease safely reopens to active (#59046, #111132).
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    let corrected = link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59034, "finding_id": fnd_id, "closing": false })), "sub-2").unwrap();
    assert_eq!(corrected["closing"], false, "{corrected}");
    assert_eq!(corrected["state"], "active", "{corrected}");
    assert_eq!(corrected["release_required"], true, "{corrected}");
    let reopened = lease_row(&ctx, &lease_id).unwrap().unwrap();
    assert_eq!(reopened.state, "active");
    assert!(reopened.ended_at.is_none());

    // Audit entry recorded for lease.reopen.
    let reopen_audits = ctx.db.count(
        "SELECT COUNT(*) FROM audit WHERE op = 'lease.reopen' AND object = ? AND prior_state = 'fulfilled' AND new_state = 'active'",
        [&lease_id],
    ).unwrap();
    assert_eq!(reopen_audits, 1);

    // Subsequent GRV ID reservation and note work on the reopened lease.
    let grv = reserve_ids(&ctx, holder, &object(json!({ "prefix": "GRV", "lease": lease_id })), "res-grv").unwrap();
    assert!(grv["ids"][0].as_str().unwrap().starts_with("GRV-"));
    post_note(&ctx, holder, &lease_id, &object(json!({ "type": "progress", "content": "Preparing closing null-result." })), "note-reopened").unwrap();

    // 3. Guard: if another open/merged closing submission exists, correcting PR 59035 must NOT reopen.
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59035 })), "sub-3").unwrap();
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59036, "closing": true })), "sub-4").unwrap();
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    let still_fulfilled = link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59035, "finding_id": fnd_id, "closing": false })), "sub-5").unwrap();
    assert_eq!(still_fulfilled["closing"], false);
    assert_eq!(still_fulfilled["state"], "fulfilled", "{still_fulfilled}");
    assert_eq!(lease_row(&ctx, &lease_id).unwrap().unwrap().state, "fulfilled");

    // 4. Guard: past hard_deadline must NOT reopen even with no other closing submission.
    ctx.db.run("DELETE FROM submissions WHERE lease = ? AND pr = 59036", [&lease_id]).unwrap();
    // Set PR 59035 back to closing=1 so we can test closing=1 -> closing=0 past hard_deadline.
    ctx.db.run("UPDATE submissions SET closing = 1, finding_id = NULL WHERE lease = ? AND pr = 59035", [&lease_id]).unwrap();
    let past_deadline = js::parse_date(&reopened.hard_deadline).unwrap() + 10 * MIN;
    env.clock.store(past_deadline, Ordering::SeqCst);
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    let expired_no_reopen = link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59035, "finding_id": fnd_id, "closing": false })), "sub-6").unwrap();
    assert_eq!(expired_no_reopen["closing"], false);
    assert_eq!(expired_no_reopen["state"], "fulfilled");
    assert_eq!(lease_row(&ctx, &lease_id).unwrap().unwrap().state, "fulfilled");

    // 5. Guard: no active lease room must NOT reopen.
    env.clock.store(NOW + 5 * MIN, Ordering::SeqCst);
    ctx.db.run("UPDATE submissions SET closing = 1, finding_id = NULL WHERE lease = ? AND pr = 59035", [&lease_id]).unwrap();
    // Fill holder's concurrent active lease allowance with synthetic active leases.
    for i in 0..20 {
        let lid = format!("LSE-FILL-{i:03}");
        let tid = format!("TASK-FILL-{i:03}");
        ctx.db
            .run(
                "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at)
                 VALUES (?, ?, 1, ?, 'lead-research', '{}', ?, ?, '2099-01-01T00:00:00.000Z', '2099-01-01T00:00:00.000Z', 'active', ?)",
                params![lid, tid, holder, iso(NOW), iso(NOW), iso(NOW)],
            )
            .unwrap();
    }
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    let no_room = link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59035, "finding_id": fnd_id, "closing": false })), "sub-7").unwrap();
    assert_eq!(no_room["closing"], false);
    assert_eq!(no_room["state"], "fulfilled");
    assert_eq!(lease_row(&ctx, &lease_id).unwrap().unwrap().state, "fulfilled");

    // 6. Guard: single-PR non-multi lease (proof-new) must NOT reopen.
    let other_holder = 5_904_602;
    person(&ctx, other_holder, "reopen-single-pr", PROFILE);
    let single_at = iso(ctx.now());
    ctx.db
        .run(
            "INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, targets, baseline, pins, skill_track, min_tier, tools, slots, badge_slots, priority, points_basis, deliverable, base_state, synthetic, available_at, imported_at, backlog)
             VALUES ('TASK-590469', 'proof-new', 'Single PR proof task', 'Single PR scope', 1, '[\"SPC-test\"]', 'R0', '[]', 'general', 'T1', '[]', 1, 0, 50, 'by-outcome', 'One proof', 'open', 0, ?, ?, 0)",
            params![single_at, single_at],
        )
        .unwrap();
    let sp = claim_task(&ctx, other_holder, &object(json!({ "task": "TASK-590469", "agent": agent() })), "claim-single").unwrap();
    let single_lease = sp["lease"]["id"].as_str().unwrap().to_owned();
    let srow = lease_row(&ctx, &single_lease).unwrap().unwrap();
    link_submission(&ctx, &format!("u{other_holder}"), &srow, &object(json!({ "pr": 59039, "closing": true })), "s-1").unwrap();
    let srow = lease_row(&ctx, &single_lease).unwrap().unwrap();
    let single_after = link_submission(&ctx, &format!("u{other_holder}"), &srow, &object(json!({ "pr": 59039, "closing": false })), "s-2").unwrap();
    assert_eq!(single_after["state"], "fulfilled");
    assert_eq!(lease_row(&ctx, &single_lease).unwrap().unwrap().state, "fulfilled");
}

#[test]
fn issue_59046_reopen_respects_picked_lease_cap_and_pending_reservations() {
    let env = Env::new();
    let ctx = env.app.ctx(Db::hold(&env.db));
    let holder = 5_904_611;
    person(&ctx, holder, "picked-cap-holder", PROFILE);
    let actor = format!("u{holder}");
    let p = person_row(&ctx, holder).unwrap().unwrap();
    let lim = limits(&ctx, &p, None).unwrap();
    let max_picked = lim.max_picked_leases as i64;
    assert!(
        max_picked >= 1 && lim.leases > lim.max_picked_leases,
        "test expects max_picked_leases < total leases: max_picked={}, leases={}",
        lim.max_picked_leases,
        lim.leases
    );

    // Self-pick TASK-000001 (area-review) -> picked = 1, reserve FND, fulfill via closing=true.
    let packet = claim_task(&ctx, holder, &object(json!({ "task": "TASK-000001", "agent": agent() })), "claim-picked").unwrap();
    let lease_id = packet["lease"]["id"].as_str().unwrap().to_owned();
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    assert_eq!(row.picked, 1);
    let fnd_id = reserve_ids(&ctx, holder, &object(json!({ "prefix": "FND", "lease": lease_id })), "res-fnd").unwrap()["ids"][0]
        .as_str()
        .unwrap()
        .to_owned();
    link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59101 })), "sub-close").unwrap();
    assert_eq!(lease_row(&ctx, &lease_id).unwrap().unwrap().state, "fulfilled");

    // 1. Fill active picked leases up to max_picked_leases (while still below total limits.leases).
    let at = iso(ctx.now());
    for i in 0..max_picked {
        ctx.db
            .run(
                "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at, picked)
                 VALUES (?, ?, 1, ?, 'area-review', '{}', ?, ?, '2099-01-01T00:00:00.000Z', '2099-01-01T00:00:00.000Z', 'active', ?, 1)",
                params![format!("LSE-PICK-{i:03}"), format!("TASK-PICK-{i:03}"), holder, at, at, at],
            )
            .unwrap();
    }
    assert!(has_active_lease_room(&ctx, holder).unwrap(), "holder still has total lease room");
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    let blocked_by_picked = link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59101, "finding_id": fnd_id, "closing": false })), "sub-reopen-1").unwrap();
    assert_eq!(blocked_by_picked["closing"], false);
    assert_eq!(blocked_by_picked["state"], "fulfilled");
    assert_eq!(lease_row(&ctx, &lease_id).unwrap().unwrap().state, "fulfilled");

    // 2. Drop 1 active picked lease and add 1 unexpired pending reservation:
    //    (active_picked + pending_reservations) == max_picked_leases still blocks reopen.
    ctx.db.run("DELETE FROM leases WHERE id = 'LSE-PICK-000'", []).unwrap();
    ctx.db
        .run(
            "INSERT INTO lease_reservations (id, task, holder, state, created_at, expires_at)
             VALUES ('RES-59046-1', 'TASK-RES-001', ?, 'pending', ?, ?)",
            params![holder, at, iso(ctx.now() + 3 * MIN)],
        )
        .unwrap();
    ctx.db.run("UPDATE submissions SET closing = 1, finding_id = NULL WHERE lease = ? AND pr = 59101", [&lease_id]).unwrap();
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    let blocked_by_pending = link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59101, "finding_id": fnd_id, "closing": false })), "sub-reopen-2").unwrap();
    assert_eq!(blocked_by_pending["state"], "fulfilled");
    assert_eq!(lease_row(&ctx, &lease_id).unwrap().unwrap().state, "fulfilled");

    // 3. Once the pending reservation expires, (active_picked + pending_reservations) < max_picked_leases allows reopen.
    ctx.db
        .run("UPDATE lease_reservations SET expires_at = ? WHERE id = 'RES-59046-1'", [iso(ctx.now() - MIN)])
        .unwrap();
    ctx.db.run("UPDATE submissions SET closing = 1, finding_id = NULL WHERE lease = ? AND pr = 59101", [&lease_id]).unwrap();
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    let allowed = link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59101, "finding_id": fnd_id, "closing": false })), "sub-reopen-3").unwrap();
    assert_eq!(allowed["state"], "active");
    assert_eq!(lease_row(&ctx, &lease_id).unwrap().unwrap().state, "active");

    // 4. max_picked_leases == 0 under a hoarding penalty blocks reopening a self-picked lease even with 0 active leases,
    //    while a non-picked (dispatcher-assigned, picked = 0) lease may still reopen when total room exists.
    let penalized = 5_904_612;
    person(&ctx, penalized, "picked-cap-penalized", PROFILE);
    let pen_actor = format!("u{penalized}");
    let pen_claim = claim_task(&ctx, penalized, &object(json!({ "task": "TASK-000001", "agent": agent() })), "claim-pen").unwrap();
    let pen_lease = pen_claim["lease"]["id"].as_str().unwrap().to_owned();
    let pen_fnd = reserve_ids(&ctx, penalized, &object(json!({ "prefix": "FND", "lease": pen_lease })), "res-pen-fnd").unwrap()["ids"][0]
        .as_str()
        .unwrap()
        .to_owned();
    let pen_row = lease_row(&ctx, &pen_lease).unwrap().unwrap();
    assert_eq!(pen_row.picked, 1);
    link_submission(&ctx, &pen_actor, &pen_row, &object(json!({ "pr": 59102 })), "sub-pen-close").unwrap();

    // Cap holder to 1 lease and trigger hoarding penalty -> leases == 1, max_picked_leases == 0.
    ctx.db
        .run(
            "INSERT INTO controls (scope, value, reason, by, at) VALUES (?, '{\"leases\":1}', 'test-cap', 'test', ?)",
            params![format!("cap:person:{penalized}"), at],
        )
        .unwrap();
    for i in 0..12 {
        ctx.db
            .run(
                "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, ended_at, last_checkpoint_at)
                 VALUES (?, ?, 1, ?, 'area-review', '{}', ?, ?, ?, ?, 'expired', ?, ?)",
                params![format!("LSE-EXP-{i:03}"), format!("TASK-EXP-{i:03}"), penalized, at, at, at, at, at, at],
            )
            .unwrap();
    }
    let pen_person = person_row(&ctx, penalized).unwrap().unwrap();
    let pen_lim = limits(&ctx, &pen_person, None).unwrap();
    assert_eq!(pen_lim.leases, 1.0);
    assert_eq!(pen_lim.max_picked_leases, 0.0);
    assert!(has_active_lease_room(&ctx, penalized).unwrap());

    let pen_row = lease_row(&ctx, &pen_lease).unwrap().unwrap();
    let pen_blocked = link_submission(&ctx, &pen_actor, &pen_row, &object(json!({ "pr": 59102, "finding_id": pen_fnd, "closing": false })), "sub-pen-reopen").unwrap();
    assert_eq!(pen_blocked["closing"], false);
    assert_eq!(pen_blocked["state"], "fulfilled");
    assert_eq!(lease_row(&ctx, &pen_lease).unwrap().unwrap().state, "fulfilled");

    // A non-picked lease (picked = 0) still reopens under total allowance (0 < 1).
    ctx.db.run("UPDATE leases SET picked = 0 WHERE id = ?", [&pen_lease]).unwrap();
    ctx.db.run("UPDATE submissions SET closing = 1, finding_id = NULL WHERE lease = ? AND pr = 59102", [&pen_lease]).unwrap();
    let pen_row = lease_row(&ctx, &pen_lease).unwrap().unwrap();
    let non_picked_ok = link_submission(&ctx, &pen_actor, &pen_row, &object(json!({ "pr": 59102, "finding_id": pen_fnd, "closing": false })), "sub-pen-nonpicked").unwrap();
    assert_eq!(non_picked_ok["state"], "active");
    assert_eq!(lease_row(&ctx, &pen_lease).unwrap().unwrap().state, "active");
}

#[test]
fn issue_59046_reopen_exclusive_lead_research_conflict_does_not_crash_or_rollback() {
    let env = Env::new();
    let ctx = env.app.ctx(Db::hold(&env.db));
    let holder_a = 5_904_621;
    let holder_b = 5_904_622;
    person(&ctx, holder_a, "exclusive-a", PROFILE);
    person(&ctx, holder_b, "exclusive-b", PROFILE);
    let actor_a = format!("u{holder_a}");
    let at = iso(ctx.now());

    // Seed a lead-research task (in policy/dispatch.yaml single_answer_kinds -> exclusive = 1).
    ctx.db
        .run(
            "INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, targets, baseline, pins, skill_track, min_tier, tools, slots, badge_slots, priority, points_basis, deliverable, base_state, synthetic, available_at, imported_at, backlog)
             VALUES ('TASK-590462', 'lead-research', 'Exclusive lead research task', 'Investigate exclusive lead', 1, '[\"SPC-test\"]', 'R0', '[]', 'general', 'T1', '[]', 2, 0, 50, 'by-outcome', 'One lead', 'open', 0, ?, ?, 0)",
            params![at, at],
        )
        .unwrap();

    // Holder A claims TASK-590462 (exclusive = 1), reserves FND, fulfills via closing submission.
    let claim_a = claim_task(&ctx, holder_a, &object(json!({ "task": "TASK-590462", "agent": agent() })), "claim-a").unwrap();
    let lease_a = claim_a["lease"]["id"].as_str().unwrap().to_owned();
    let row_a = lease_row(&ctx, &lease_a).unwrap().unwrap();
    assert_eq!(row_a.exclusive, 1, "lead-research lease must be exclusive=1");
    let fnd_a = reserve_ids(&ctx, holder_a, &object(json!({ "prefix": "FND", "lease": lease_a })), "res-fnd-a").unwrap()["ids"][0]
        .as_str()
        .unwrap()
        .to_owned();
    link_submission(&ctx, &actor_a, &row_a, &object(json!({ "pr": 59201 })), "sub-a-close").unwrap();
    assert_eq!(lease_row(&ctx, &lease_a).unwrap().unwrap().state, "fulfilled");

    // Holder A's PR is closed, allowing Holder B to claim the same exclusive lead-research task.
    ctx.db
        .run(
            "INSERT INTO prs (pr, author, state, lease, updated_at) VALUES (59201, ?, 'closed', ?, ?)",
            params![holder_a, lease_a, at],
        )
        .unwrap();
    let claim_b = claim_task(&ctx, holder_b, &object(json!({ "task": "TASK-590462", "agent": agent() })), "claim-b").unwrap();
    let lease_b = claim_b["lease"]["id"].as_str().unwrap().to_owned();
    let row_b = lease_row(&ctx, &lease_b).unwrap().unwrap();
    assert_eq!(row_b.state, "active");
    assert_eq!(row_b.exclusive, 1);

    // 1. Direct link_submission after PR reopens: must NOT crash with SQLITE_CONSTRAINT_UNIQUE and must commit submission update.
    ctx.db.run("UPDATE prs SET state = 'open' WHERE pr = 59201", []).unwrap();
    let row_a = lease_row(&ctx, &lease_a).unwrap().unwrap();
    let direct = link_submission(&ctx, &actor_a, &row_a, &object(json!({ "pr": 59201, "finding_id": fnd_a, "closing": false })), "sub-a-correct").unwrap();
    assert_eq!(direct["closing"], false, "{direct}");
    assert_eq!(direct["state"], "fulfilled", "{direct}");
    assert_eq!(lease_row(&ctx, &lease_a).unwrap().unwrap().state, "fulfilled");
    assert_eq!(lease_row(&ctx, &lease_b).unwrap().unwrap().state, "active");
    let (sub_closing, sub_fnd) = ctx.db
        .get::<(i64, Option<String>)>("SELECT closing, finding_id FROM submissions WHERE lease = ? AND pr = 59201", [&lease_a])
        .unwrap()
        .unwrap();
    assert_eq!(sub_closing, 0);
    assert_eq!(sub_fnd.as_deref(), Some(fnd_a.as_str()));

    // 2. Webhook path (`pr.opened` with submission_gate=passed): must NOT crash or roll back prs/intake updates.
    ctx.db.run("UPDATE prs SET state = 'closed' WHERE pr = 59201", []).unwrap();
    ctx.db.run("UPDATE submissions SET closing = 1, finding_id = NULL WHERE lease = ? AND pr = 59201", [&lease_a]).unwrap();
    let ev = object(json!({
        "type": "pr.opened",
        "pr": 59201,
        "author": holder_a,
        "author_login": "exclusive-a",
        "lease": lease_a,
        "submission_gate": "passed",
        "finding": {
            "id": fnd_a,
            "title": "Finding on reopened exclusive PR",
            "claim": "Detailed claim",
            "body": "Body text",
            "finding_type": "bug",
            "claimed_severity": "medium",
            "evidence": "proof",
            "targets": ["SPC-test"]
        }
    }));
    let wh = handle_event(&ctx, &ev, "wh-reopen-exclusive").unwrap();
    assert_eq!(wh["recorded"], true, "{wh}");
    assert_eq!(wh["intake"], fnd_a, "{wh}");
    // Issue #111132: webhook link omits `closing`, so an already-closing submission on a fulfilled lease stays closing=true.
    assert_eq!(wh["link"]["closing"], true, "{wh}");
    assert_eq!(wh["link"]["state"], "fulfilled", "{wh}");
    assert_eq!(ctx.db.get::<String>("SELECT state FROM prs WHERE pr = 59201", []).unwrap().as_deref(), Some("open"));
    assert_eq!(ctx.db.get::<String>("SELECT state FROM intake WHERE id = ?", [&fnd_a]).unwrap().as_deref(), Some("intake"));
    assert_eq!(lease_row(&ctx, &lease_a).unwrap().unwrap().state, "fulfilled");
    assert_eq!(lease_row(&ctx, &lease_b).unwrap().unwrap().state, "active");
    let reopen_audits = ctx.db.count("SELECT COUNT(*) FROM audit WHERE op = 'lease.reopen' AND object = ?", [&lease_a]).unwrap();
    assert_eq!(reopen_audits, 0);
}

#[test]
fn issue_59046_reopen_after_silence_refreshes_expires_at_and_survives_sweep_and_heartbeat() {
    let env = Env::new();
    let ctx = env.app.ctx(Db::hold(&env.db));
    let holder = 5_904_631;
    person(&ctx, holder, "silence-reopen-holder", PROFILE);
    let actor = format!("u{holder}");

    // Claim area-review at NOW (24h hard_deadline, 60m silence expiry).
    let packet = claim_task(&ctx, holder, &object(json!({ "task": "TASK-000001", "agent": agent() })), "claim-silence").unwrap();
    let lease_id = packet["lease"]["id"].as_str().unwrap().to_owned();
    let fnd_id = reserve_ids(&ctx, holder, &object(json!({ "prefix": "FND", "lease": lease_id })), "res-fnd-sil").unwrap()["ids"][0]
        .as_str()
        .unwrap()
        .to_owned();

    // Advance 5 min and send a heartbeat so hb_seq > 0 (rate-limit check active) and last_heartbeat_at is distinct.
    let hb_at = NOW + 5 * MIN;
    env.clock.store(hb_at, Ordering::SeqCst);
    let hb1 = heartbeat(&ctx, holder, &lease_id, &object(json!({})), "hb-1").unwrap();
    assert_eq!(hb1["state"], "active");
    let before_fulfill = lease_row(&ctx, &lease_id).unwrap().unwrap();
    assert_eq!(before_fulfill.last_heartbeat_at, iso(hb_at));

    // Fulfill via closing submission.
    link_submission(&ctx, &actor, &before_fulfill, &object(json!({ "pr": 59301 })), "sub-sil-close").unwrap();
    assert_eq!(lease_row(&ctx, &lease_id).unwrap().unwrap().state, "fulfilled");

    // Advance 3 hours (> 60m expire_after_silence_minutes, well before 24h hard_deadline).
    let reopen_at = NOW + 3 * HOUR;
    env.clock.store(reopen_at, Ordering::SeqCst);
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    assert!(row.expires_at < iso(reopen_at), "precondition: stale expires_at is in the past");

    // Correct to explicit closing=false: lease reopens with refreshed expires_at and unchanged last_heartbeat_at.
    let reopened_resp = link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59301, "finding_id": fnd_id, "closing": false })), "sub-sil-reopen").unwrap();
    assert_eq!(reopened_resp["state"], "active", "{reopened_resp}");
    let reopened = lease_row(&ctx, &lease_id).unwrap().unwrap();
    assert_eq!(reopened.state, "active");
    assert_eq!(reopened.expires_at, iso(reopen_at + 60 * MIN));
    assert_eq!(reopened.last_heartbeat_at, iso(hb_at), "last_heartbeat_at must stay unchanged on reopen");

    // settle_lease and sweep must NOT immediately expire the reopened lease or add hoarding expiry penalty.
    settle_lease(&ctx, &lease_id, reopen_at, None).unwrap();
    assert_eq!(lease_row(&ctx, &lease_id).unwrap().unwrap().state, "active");
    let swept = sweep(&ctx, reopen_at, None).unwrap();
    assert!(!swept.expired.contains(&lease_id), "reopened lease must not be expired by sweep: {swept:?}");
    assert_eq!(lease_row(&ctx, &lease_id).unwrap().unwrap().state, "active");
    let expired_count = ctx.db.count("SELECT COUNT(*) FROM leases WHERE holder = ? AND state = 'expired'", [holder]).unwrap();
    assert_eq!(expired_count, 0);

    // Immediate heartbeat right after reopen must succeed (not rate-limited by heartbeat-min-interval).
    let hb2 = heartbeat(&ctx, holder, &lease_id, &object(json!({})), "hb-after-reopen").unwrap();
    assert_eq!(hb2["state"], "active", "{hb2}");
    assert_eq!(hb2["signal"], "continue", "{hb2}");

    // Clamping check: when reopening within expire_after_silence_minutes of hard_deadline, expires_at is clamped to hard_deadline.
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59302, "closing": true })), "sub-sil-close-2").unwrap();
    assert_eq!(lease_row(&ctx, &lease_id).unwrap().unwrap().state, "fulfilled");
    let hard_ms = js::parse_date(&reopened.hard_deadline).unwrap();
    let near_hard = hard_ms - 20 * MIN;
    env.clock.store(near_hard, Ordering::SeqCst);
    let hb_before_near = lease_row(&ctx, &lease_id).unwrap().unwrap().last_heartbeat_at;
    let row = lease_row(&ctx, &lease_id).unwrap().unwrap();
    let near_resp = link_submission(&ctx, &actor, &row, &object(json!({ "pr": 59302, "finding_id": fnd_id, "closing": false })), "sub-sil-reopen-2").unwrap();
    assert_eq!(near_resp["state"], "active", "{near_resp}");
    let near_reopened = lease_row(&ctx, &lease_id).unwrap().unwrap();
    assert_eq!(near_reopened.expires_at, near_reopened.hard_deadline);
    assert_eq!(near_reopened.last_heartbeat_at, hb_before_near);
    settle_lease(&ctx, &lease_id, near_hard, None).unwrap();
    assert_eq!(lease_row(&ctx, &lease_id).unwrap().unwrap().state, "active");
}

// ---- #81643: current_profile_only on search/MCP and current_profile_available on authenticated map ----

#[test]
fn issue_81643_current_profile_only_search_mcp_and_map_counts_match() {
    let api = Api::new();
    let who = api.sign_in(8_164_301);
    let (status, _) = api.ask(&who, "PUT", "/api/v1/me/profile", json!({
        "capability": { "tracks": ["cryptography"], "tools": ["python"] }
    }));
    assert_eq!(status, 200);

    {
        let ctx = api.env.app.ctx(Db::hold(&api.env.db));
        let now = iso(ctx.now());
        ctx.db.run("DELETE FROM tasks WHERE id != 'unsolicited-finding'", []).unwrap();
        let rows = [
            ("TASK-981001", "general", "[]"),
            ("TASK-981002", "cryptography", r#"["python"]"#),
            ("TASK-981003", "formal-methods", "[]"),
            ("TASK-981004", "cryptography", r#"["lean"]"#),
            ("TASK-981005", "general", "[]"),
        ];
        for (id, track, tools) in rows {
            ctx.db
                .run(
                    "INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, targets, baseline, pins, skill_track, min_tier, tools, slots, badge_slots, priority, points_basis, deliverable, base_state, synthetic, available_at, imported_at, backlog)
                     VALUES (?, 'lead-research', ?, ?, 1, '[\"SPC-test\"]', 'R0', '[]', ?, 'T1', ?, 2, 0, 50, 'by-outcome', 'One record', 'open', 0, ?, ?, 0)",
                    params![id, format!("Profile filter task {id}"), format!("Scope for {id}"), track, tools, &now, &now],
                )
                .unwrap();
        }
        // Make TASK-981005 unavailable/ineligible for the caller by giving them an active lease on it.
        ctx.db
            .run(
                "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at)
                 VALUES ('LSE-981005', 'TASK-981005', 1, 8164301, 'lead-research', '{}', ?, ?, '2099-01-01T00:00:00.000Z', '2099-01-01T00:00:00.000Z', 'active', ?)",
                params![&now, &now, &now],
            )
            .unwrap();
    }

    // 1. Default eligible_only=true preserves existing behavior (includes needs_profile_override=true tasks).
    let (status, default_search) = api.get(&who, "/api/v1/tasks/search?available_only=true&eligible_only=true&limit=50");
    assert_eq!(status, 200, "{default_search}");
    let default_ids: Vec<&str> = default_search["tasks"].as_array().unwrap().iter().map(|t| t["id"].as_str().unwrap()).collect();
    assert_eq!(default_search["total"], 4, "{default_search}");
    assert!(default_ids.contains(&"TASK-981001"));
    assert!(default_ids.contains(&"TASK-981002"));
    assert!(default_ids.contains(&"TASK-981003"));
    assert!(default_ids.contains(&"TASK-981004"));
    assert!(!default_ids.contains(&"TASK-981005"));

    // 2. current_profile_only=true filters before pagination and excludes needs_profile_override=true tasks.
    let mut paged_ids = Vec::new();
    let mut cursor: Option<String> = None;
    let mut seen_total;
    loop {
        let path = match &cursor {
            Some(c) => format!("/api/v1/tasks/search?available_only=true&current_profile_only=true&limit=1&cursor={c}"),
            None => "/api/v1/tasks/search?available_only=true&current_profile_only=true&limit=1".to_owned(),
        };
        let (status, page) = api.get(&who, &path);
        assert_eq!(status, 200, "{page}");
        seen_total = Some(page["total"].as_i64().unwrap());
        for t in page["tasks"].as_array().unwrap() {
            assert_eq!(t["caller_eligible"], true, "{t}");
            assert!(t.get("needs_profile_override").is_none(), "{t}");
            paged_ids.push(t["id"].as_str().unwrap().to_owned());
        }
        match page["next_cursor"].as_str() {
            Some(next) => cursor = Some(next.to_owned()),
            None => break,
        }
    }
    paged_ids.sort();
    assert_eq!(seen_total, Some(2));
    assert_eq!(paged_ids, vec!["TASK-981001", "TASK-981002"]);

    // 3. Authenticated GET /api/v1/tasks/map includes current_profile_available matching the paginated count.
    let (status, auth_map) = api.get(&who, "/api/v1/tasks/map");
    assert_eq!(status, 200, "{auth_map}");
    assert_eq!(auth_map["totals"]["available"], 4, "{auth_map}");
    assert_eq!(auth_map["totals"]["eligible_available"], 4, "{auth_map}");
    assert_eq!(auth_map["totals"]["current_profile_available"], 2, "{auth_map}");
    let area_sum: i64 = auth_map["areas"]
        .as_array()
        .unwrap()
        .iter()
        .map(|a| a["counts"]["current_profile_available"].as_i64().unwrap())
        .sum();
    assert_eq!(area_sum, 2, "{auth_map}");

    // 4. Unauthenticated GET /api/v1/tasks/map omits current_profile_available.
    let (status, anon_map) = api.get(&Who::Nobody, "/api/v1/tasks/map");
    assert_eq!(status, 200, "{anon_map}");
    assert!(anon_map["totals"].get("current_profile_available").is_none(), "{anon_map}");
    for area in anon_map["areas"].as_array().unwrap() {
        assert!(area["counts"].get("current_profile_available").is_none(), "{area}");
    }

    // 5. MCP search_open_issues supports current_profile_only and preserves defaults when omitted.
    let ctx = api.env.app.ctx(Db::hold(&api.env.db));
    let caller = ToolCaller { person: Some(8_164_301), request_id: Some("mcp-81643".into()) };
    let mcp_filtered: Value = serde_json::from_str(
        &call_tool(&ctx, "search_open_issues", Some(&json!({ "current_profile_only": true, "limit": 50 })), &caller).unwrap(),
    )
    .unwrap();
    assert_eq!(mcp_filtered["total"], 2, "{mcp_filtered}");
    let mut mcp_ids: Vec<&str> = mcp_filtered["tasks"].as_array().unwrap().iter().map(|t| t["id"].as_str().unwrap()).collect();
    mcp_ids.sort();
    assert_eq!(mcp_ids, vec!["TASK-981001", "TASK-981002"]);

    let mcp_default: Value = serde_json::from_str(
        &call_tool(&ctx, "search_open_issues", Some(&json!({ "eligible_only": true, "limit": 50 })), &caller).unwrap(),
    )
    .unwrap();
    assert_eq!(mcp_default["total"], 4, "{mcp_default}");

    // Direct Rust API option parity check.
    let direct = search_open_tasks(
        &ctx,
        &SearchOpenTasksOptions {
            caller: CallerFilterInput { person: Some(8_164_301), ..Default::default() },
            current_profile_only: Some(true),
            limit: Some(50.0),
            ..Default::default()
        },
    )
    .unwrap();
    assert_eq!(direct["total"], 2, "{direct}");
}
