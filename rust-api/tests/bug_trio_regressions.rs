//! Regression tests for the three December 2026 platform bug fixes:
//! 1. Bug 1: `POST /api/v1/questions` transactional delta dedup (`sourced_duplicate_of_since`)
//!    avoids rescanning `ctx.repo` while holding the SQLite writer lock, and `PreparedSimilarity`
//!    matches `similar` exactly.
//! 2. Bug 2: `dispatch.deprioritize_already_reported` ranks previously `already-reported`
//!    lead-research tasks behind fresh untouched questions and surfaces `prior_duplicate_reports`
//!    (counts + open `prior-work` reports) in `work_packet`.
//! 3. Bug 3 (BUG-gCIIApcyPfU): `POST /api/v1/leases/:id/notes` explicitly warns when a `progress`
//!    note does not reset the no-progress timer (`repeated-waiting-progress-note` /
//!    `duplicate-progress-note`), and `no-progress` sweep releases receive the `grace_minutes`
//!    PR-linking and gate-verification grace window.
mod common;
use common::{Env, NOW};
use rusqlite::params;
use serde_json::{Value, json};
use shrincs_api::{
    checker::{
        follow_ups::{PreparedSimilarity, follow_up_policy, similar},
        model::{RecordFile, RepoContent},
    },
    context::Ctx,
    db::Db,
    js::{MIN, iso},
    leases::{claim_task, heartbeat, lease_row, link_submission, next_task, post_note, release, sweep, work_packet},
    ops::verify_lease,
    ops_community::report,
    replenish::sourced_duplicate_among_new_entries,
    util::Object,
};
use std::sync::{Arc, atomic::Ordering};

fn obj(value: Value) -> Object {
    value.as_object().unwrap().clone()
}

fn agent(model: &str) -> Value {
    json!({
        "tool": "claude-code",
        "model": model,
        "autonomy": "supervised",
        "operator_reviewed": true,
        "protocol_version": "0.3.11"
    })
}

fn seed_person(ctx: &Ctx, id: i64, login: &str) {
    let at = iso(ctx.now());
    ctx.db
        .run(
            "INSERT INTO people (id, login, created_at, tier, tier_inputs, capability, updated_at)
             VALUES (?, ?, '2020-01-01T00:00:00.000Z', 'T2', '{}', '{\"tracks\":[\"cryptography\",\"general\"],\"tools\":[\"python\"]}', ?)",
            params![id, login, at],
        )
        .unwrap();
}

fn seed_lead_research(ctx: &Ctx, id: &str, title: &str, priority: f64) {
    let at = iso(ctx.now());
    ctx.db
        .run(
            "INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, targets, baseline, pins, skill_track, min_tier, tools, slots, badge_slots, priority, points_basis, deliverable, base_state, synthetic, available_at, imported_at, backlog)
             VALUES (?, 'lead-research', ?, 'Scope', 1, '[\"COD-example\"]', 'R4', '[]', 'cryptography', 'T1', '[]', 1, 0, ?, 'by-outcome', 'One PR', 'open', 0, ?, ?, 0)",
            params![id, title, priority, at, at],
        )
        .unwrap();
}

// ---- Bug 1: PreparedSimilarity parity + transactional delta sourced_duplicate_of_since ----

#[test]
fn bug1_prepared_similarity_and_transactional_delta_dedup_skip_repo_rescan() {
    let env = Env::new();
    let policy = env.app.content.read().policy.clone();
    let fp = follow_up_policy(&policy);

    let pairs = [
        ("Does WOTS+C chain digit 15 skip F iterations?", "Does WOTS+C chain digit 15 skip F iterations?"),
        ("Does WOTS+C chain digit 15 skip F iterations?", "does wots c chain digit 15 skip f iterations"),
        ("Completely unrelated scalar carry verification", "Does WOTS+C chain digit 15 skip F iterations?"),
        ("short text", "short text"),
        ("", "anything"),
        ("a b", "a b c"),
    ];
    for (a, b) in pairs {
        let pa = PreparedSimilarity::new(a);
        assert_eq!(pa.matches(b, &fp), similar(b, a, &fp), "mismatch for ({a:?}, {b:?})");
    }

    // Attach a RepoContent containing a task matching our needle to prove sourced_duplicate_of_since
    // ONLY inspects SQLite delta rows (rowid > cursor) and never rescans the already-scanned Arc<RepoContent>.
    let mut repo = RepoContent::default();
    repo.tasks.push(Arc::new(RecordFile {
        path: "tasks/TASK-999001.md".into(),
        data: json!({
            "id": "TASK-999001",
            "title": "Does P521 wNAF scalar negation carry stay zero across all high scalars?",
        }),
        body: String::new(),
    }));
    env.app.content.write().repo = Some(Arc::new(repo));

    let ctx = env.app.ctx(Db::hold(&env.db));
    let at = iso(ctx.now());
    let title = "Does P521 wNAF scalar negation carry stay zero across all high scalars?";
    let question = "Verify carry == 0 for every negated high P-521 scalar in P521_DEFINE_ECMULT_WNAF.";

    // Existing row inserted BEFORE the precheck cursor.
    ctx.db
        .run(
            "INSERT INTO implementer_entries (id, kind, subject, author, version, body, at)
             VALUES ('ASK-000001', 'question', 'general', 1001, 1, ?, ?)",
            params![format!("{title}\n\n{question}"), at],
        )
        .unwrap();
    let entries_before = ctx.db.count("SELECT COALESCE(MAX(rowid), 0) FROM implementer_entries", []).unwrap();

    // No concurrent delta rows => None (proves neither older SQLite rows nor ctx.repo are rescanned in tx).
    assert_eq!(sourced_duplicate_among_new_entries(&ctx, title, question, entries_before).unwrap(), None);

    // Concurrent rejected entry inserted after precheck must be ignored.
    ctx.db
        .run(
            "INSERT INTO implementer_entries (id, kind, subject, author, version, body, at)
             VALUES ('ASK-000002', 'question', 'general', 1002, 1, ?, ?)",
            params![format!("{title}\n\n{question}"), at],
        )
        .unwrap();
    ctx.db
        .run("INSERT INTO question_reviews (question, decision, queued_at) VALUES ('ASK-000002', 'rejected', ?)", [&at])
        .unwrap();
    assert_eq!(sourced_duplicate_among_new_entries(&ctx, title, question, entries_before).unwrap(), None);

    // Concurrent non-rejected entry inserted after precheck IS caught.
    ctx.db
        .run(
            "INSERT INTO implementer_entries (id, kind, subject, author, version, body, at)
             VALUES ('ASK-000003', 'question', 'general', 1003, 1, ?, ?)",
            params![format!("{title}\n\n{question}"), at],
        )
        .unwrap();
    assert_eq!(
        sourced_duplicate_among_new_entries(&ctx, title, question, entries_before).unwrap().as_deref(),
        Some("ASK-000003"),
    );
}

// ---- Bug 2: Deprioritize already-reported tasks & surface prior_duplicate_reports in work_packet ----

#[test]
fn bug2_already_reported_deprioritizes_dispatch_and_surfaces_prior_duplicate_reports() {
    let env = Env::new();
    // Enable dispatch.deprioritize_already_reported in policy.
    {
        let mut content = env.app.content.write();
        let mut policy = (*content.policy).clone();
        policy.0["dispatch"]["deprioritize_already_reported"] = json!(true);
        policy.0["dispatch"]["already_reported_retire_after"] = json!(3);
        content.policy = Arc::new(policy);
    }

    let ctx = env.app.ctx(Db::hold(&env.db));
    ctx.db.run("DELETE FROM tasks", []).unwrap();
    seed_person(&ctx, 2001, "reporter-one");
    seed_person(&ctx, 2002, "next-contributor");

    // High-priority task (96) vs lower-priority fresh task (50).
    seed_lead_research(&ctx, "TASK-800001", "Question: P-521 wNAF carry check (already answered elsewhere)", 96.0);
    seed_lead_research(&ctx, "TASK-800002", "Question: Fresh untouched invariant check", 50.0);

    // Untouched task work_packet must NOT have prior_duplicate_reports.
    let first = claim_task(&ctx, 2001, &obj(json!({ "task_id": "TASK-800001", "agent": agent("claude-opus-5-5") })), "c1").unwrap();
    assert!(first.get("prior_duplicate_reports").is_none(), "untouched task should omit prior_duplicate_reports");
    let first_lease = first["lease"]["id"].as_str().unwrap().to_owned();

    // Reporter 1 files a prior-work report referencing the lease and releases with already-reported.
    let rpt = report(
        &ctx,
        2001,
        "prior-work",
        &obj(json!({
            "lease_id": first_lease,
            "url": "https://github.com/shrincsnet/shrincs.review/blob/main/graveyard/GRV-074641.md",
            "note": "Exact same P-521 wNAF carry question already answered by GRV-074641."
        })),
        "rpt1",
    )
    .unwrap();
    let rpt_id = rpt["report"].as_str().unwrap().to_owned();
    release(&ctx, 2001, &first_lease, &obj(json!({ "reason": "already-reported" })), "rel1").unwrap();

    // Even though TASK-800001 has priority 96 > TASK-800002's priority 50, next_task for contributor 2
    // must prefer the fresh untouched TASK-800002 because TASK-800001 was already-reported.
    let assigned = next_task(&ctx, 2002, &obj(json!({ "agent": agent("gemini-4-neon") })), "next1").unwrap();
    assert_eq!(assigned["task"]["id"], "TASK-800002", "fresh task must outrank already-reported task");
    assert!(assigned.get("prior_duplicate_reports").is_none());

    // When contributor 2 receives/claims TASK-800001 (e.g. once fresh tasks are exhausted or via claim),
    // the work packet prominently surfaces prior_duplicate_reports with the filed prior-work report.
    let dup_pkt = claim_task(&ctx, 2002, &obj(json!({ "task_id": "TASK-800001", "agent": agent("gemini-4-neon") })), "c2").unwrap();
    let dups = dup_pkt.get("prior_duplicate_reports").expect("work_packet must include prior_duplicate_reports");
    assert_eq!(dups["already_reported_leases"], 1);
    assert_eq!(dups["distinct_reporters"], 1);
    assert_eq!(dups["retire_threshold"], 3);
    let reports = dups["prior_work_reports"].as_array().unwrap();
    assert_eq!(reports.len(), 1);
    assert_eq!(reports[0]["id"], rpt_id);
    assert_eq!(reports[0]["url"], "https://github.com/shrincsnet/shrincs.review/blob/main/graveyard/GRV-074641.md");
    assert_eq!(reports[0]["note"]["_untrusted"], json!(true));
    assert!(reports[0]["note"]["content"].as_str().unwrap().contains("GRV-074641"), "enveloped note: {}", reports[0]["note"]);

    // Reloading work_packet directly matches.
    let lrow = lease_row(&ctx, dup_pkt["lease"]["id"].as_str().unwrap()).unwrap().unwrap();
    let reloaded = work_packet(&ctx, &lrow).unwrap();
    assert_eq!(reloaded["prior_duplicate_reports"]["already_reported_leases"], 1);
}

// ---- Bug 3 (BUG-gCIIApcyPfU): Explicit no-progress note warnings + 60m grace for no-progress releases ----

#[test]
fn bug3_progress_note_warns_when_not_resetting_and_no_progress_gets_linking_grace() {
    let env = Env::new();
    let t0 = NOW;
    env.clock.store(t0, Ordering::SeqCst);
    let ctx = env.app.ctx(Db::hold(&env.db));
    seed_person(&ctx, 3001, "intangiblecoins");
    seed_lead_research(&ctx, "TASK-800010", "Question: Verify PR linking grace after no-progress sweep", 80.0);
    seed_lead_research(&ctx, "TASK-800011", "Question: Verify outside-grace rejection after no-progress sweep", 80.0);

    let claimed = claim_task(&ctx, 3001, &obj(json!({ "task_id": "TASK-800010", "agent": agent("claude-opus-5-5") })), "c1").unwrap();
    let lease_id = claimed["lease"]["id"].as_str().unwrap().to_owned();

    // 1. First ship-time progress note mentioning "waiting": advances the clock, no warning.
    env.clock.store(t0 + 20 * MIN, Ordering::SeqCst);
    let n1 = post_note(
        &ctx,
        3001,
        &lease_id,
        &obj(json!({
            "type": "progress",
            "content": "Deliverable is complete and pushed to the operator fork; waiting for the operator to open the pull request."
        })),
        "n1",
    )
    .unwrap();
    assert!(n1.get("resets_no_progress").is_none(), "first waiting progress note resets timer with no warning: {n1}");
    assert!(n1.get("no_progress_warning").is_none());

    // 2. Second consecutive waiting progress note: stored (HTTP 200) but explicitly warns resets_no_progress=false.
    env.clock.store(t0 + 130 * MIN, Ordering::SeqCst);
    let n2 = post_note(
        &ctx,
        3001,
        &lease_id,
        &obj(json!({
            "type": "progress",
            "content": "Branch is pushed and validated; waiting for the operator to open the pull request, then it will be linked."
        })),
        "n2",
    )
    .unwrap();
    assert_eq!(n2["resets_no_progress"], json!(false), "repeated waiting note must warn resets_no_progress=false: {n2}");
    assert_eq!(n2["no_progress_warning"]["reason"], "repeated-waiting-progress-note");
    assert_eq!(n2["no_progress_warning"]["release_at"], iso(t0 + 170 * MIN));

    // 3. Duplicate consecutive non-waiting progress note also warns with duplicate-progress-note.
    env.clock.store(t0 + 135 * MIN, Ordering::SeqCst);
    let n3 = post_note(&ctx, 3001, &lease_id, &obj(json!({ "type": "progress", "content": "Re-ran unit tests cleanly." })), "n3").unwrap();
    assert!(n3.get("resets_no_progress").is_none());
    env.clock.store(t0 + 140 * MIN, Ordering::SeqCst);
    let n4 = post_note(&ctx, 3001, &lease_id, &obj(json!({ "type": "progress", "content": "  re-ran   unit tests cleanly! " })), "n4").unwrap();
    assert_eq!(n4["resets_no_progress"], json!(false));
    assert_eq!(n4["no_progress_warning"]["reason"], "duplicate-progress-note");
    assert_eq!(n4["no_progress_warning"]["release_at"], iso(t0 + 285 * MIN));

    // 4. Heartbeat regularly while advancing past 150m from n3 (t0 + 286m) so the sweep releases
    //    the lease as no-progress (not silence-expired).
    for mins in [180, 220, 260] {
        env.clock.store(t0 + mins * MIN, Ordering::SeqCst);
        heartbeat(&ctx, 3001, &lease_id, &obj(json!({})), &format!("hb-{mins}")).unwrap();
    }
    let sweep_at = t0 + 286 * MIN;
    env.clock.store(sweep_at, Ordering::SeqCst);
    sweep(&ctx, sweep_at, None).unwrap();
    let swept = lease_row(&ctx, &lease_id).unwrap().unwrap();
    assert_eq!(swept.state, "released");
    assert_eq!(swept.release_reason.as_deref(), Some("no-progress"));

    // 5. Within grace_minutes (30m after sweep_at): verify_lease returns valid=true, in_grace=true,
    //    and link_submission succeeds and fulfills the lease (clearing release_reason).
    env.clock.store(sweep_at + 30 * MIN, Ordering::SeqCst);
    let verified = verify_lease(&ctx, Some(&lease_id), Some("3001"), None).unwrap();
    assert_eq!(verified["valid"], json!(true), "gate verify must accept no-progress lease in grace: {verified}");
    assert_eq!(verified["in_grace"], json!(true));

    let linked = link_submission(&ctx, "u3001", &swept, &obj(json!({ "pr": 155783, "closing": true })), "sub1").unwrap();
    assert_eq!(linked["state"], "fulfilled", "link_submission response: {linked}");
    let after = lease_row(&ctx, &lease_id).unwrap().unwrap();
    assert_eq!(after.state, "fulfilled");
    assert_eq!(after.release_reason, None);

    // 6. Outside grace_minutes (61m after no-progress sweep): both verify_lease and link_submission reject.
    let base2 = sweep_at + 30 * MIN;
    let claimed2 = claim_task(&ctx, 3001, &obj(json!({ "task_id": "TASK-800011", "agent": agent("claude-opus-5-5") })), "c2").unwrap();
    let lease2_id = claimed2["lease"]["id"].as_str().unwrap().to_owned();
    for mins in [40, 80, 120] {
        env.clock.store(base2 + mins * MIN, Ordering::SeqCst);
        heartbeat(&ctx, 3001, &lease2_id, &obj(json!({})), &format!("hb2-{mins}")).unwrap();
    }
    let sweep2_at = base2 + 151 * MIN;
    env.clock.store(sweep2_at, Ordering::SeqCst);
    sweep(&ctx, sweep2_at, None).unwrap();
    let swept2 = lease_row(&ctx, &lease2_id).unwrap().unwrap();
    assert_eq!(swept2.release_reason.as_deref(), Some("no-progress"));

    env.clock.store(sweep2_at + 61 * MIN, Ordering::SeqCst);
    let verified2 = verify_lease(&ctx, Some(&lease2_id), Some("3001"), None).unwrap();
    assert_eq!(verified2["valid"], json!(false));
    assert_eq!(verified2["reason"], "lease-released");

    let err = link_submission(&ctx, "u3001", &swept2, &obj(json!({ "pr": 155784, "closing": true })), "sub2").unwrap_err();
    assert!(format!("{err:?}").contains("lease-released-outside-grace"), "unexpected error: {err:?}");
}
