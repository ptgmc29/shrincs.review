//! Verifies live agent-actions telemetry across `/api/v1/status/live`, `/api/v1/board`,
//! and incremental `ledger_reads::cross_checks_done` (including reversals and new appends).
mod common;
use common::{Env, NOW};
use shrincs_api::{
    board::public_board,
    db::{Db, params},
    graveyard_mission::MISSION_CHECK_EVENT,
    js,
    ledger_reads::cross_checks_done,
    live_status::live_status_object,
    tasks::import_repo,
};

#[test]
fn live_status_and_board_report_exact_agent_actions_incrementally() {
    let env = Env::new();
    let ctx = env.app.ctx(Db::hold(&env.db));
    let repo = env.app.content.read().repo.clone();
    import_repo(&ctx, "startup", "system:import", repo, true).unwrap();

    // Baseline: zero fulfilled leases, zero graveyard cross-checks.
    assert_eq!(cross_checks_done(&ctx).unwrap(), 0);
    let live0 = live_status_object(&ctx).unwrap();
    assert_eq!(live0["sitrep"]["leases_fulfilled"].as_i64(), Some(0));
    assert_eq!(live0["sitrep"]["cross_checks"].as_i64(), Some(0));
    assert_eq!(live0["sitrep"]["agent_actions"].as_i64(), Some(0));
    let board0 = public_board(&ctx).unwrap();
    assert_eq!(board0["cross_checks"].as_i64(), Some(0));

    // Add 2 fulfilled leases + 1 active lease on TASK-000001 and 3 graveyard-mission-check ledger rows.
    let now = js::iso(NOW);
    ctx.db.run(
        "INSERT OR IGNORE INTO people (id, login, created_at, tier, updated_at) VALUES (1001, 'alice', ?, 'T2', ?)",
        params![now, now],
    ).unwrap();
    for (id, slot, state) in [("LSE-000001", 1, "fulfilled"), ("LSE-000002", 2, "fulfilled"), ("LSE-000003", 3, "active")] {
        ctx.db.run(
            "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, ended_at, last_checkpoint_at)
             VALUES (?, 'TASK-000001', ?, 1001, 'lead-research', '{}', ?, ?, '2027-01-01T00:00:00Z', '2027-01-01T00:00:00Z', ?, ?, ?)",
            params![id, slot, now, now, state, (state == "fulfilled").then_some(&now), now],
        ).unwrap();
    }
    for seq in 1..=3_i64 {
        ctx.db.run(
            "INSERT INTO ledger (seq, person, centipoints, event, subject, policy_version, at, agent, reverses)
             VALUES (?, 1001, 25, ?, ?, 'points-12', ?, NULL, NULL)",
            params![seq, MISSION_CHECK_EVENT, format!("GRV-{seq:06}"), js::iso(NOW + seq * 1000)],
        ).unwrap();
    }
    // Also add an unrelated ledger entry.
    ctx.db.run(
        "INSERT INTO ledger (seq, person, centipoints, event, subject, policy_version, at, agent, reverses)
         VALUES (4, 1001, 100, 'finding-accepted', 'FND-000001', 'points-12', ?, NULL, NULL)",
        params![js::iso(NOW + 4000)],
    ).unwrap();

    assert_eq!(cross_checks_done(&ctx).unwrap(), 3);
    // Repeated call hits the O(1) watermark cache.
    assert_eq!(cross_checks_done(&ctx).unwrap(), 3);

    let live1 = live_status_object(&ctx).unwrap();
    assert_eq!(live1["sitrep"]["leases_fulfilled"].as_i64(), Some(2));
    assert_eq!(live1["sitrep"]["cross_checks"].as_i64(), Some(3));
    assert_eq!(live1["sitrep"]["agent_actions"].as_i64(), Some(5));
    let board1 = public_board(&ctx).unwrap();
    assert_eq!(board1["cross_checks"].as_i64(), Some(3));

    // Append another cross-check AND reverse seq 2 (incremental advance + reversal).
    ctx.db.run(
        "INSERT INTO ledger (seq, person, centipoints, event, subject, policy_version, at, agent, reverses)
         VALUES (5, 1001, 25, ?, 'GRV-000004', 'points-12', ?, NULL, NULL)",
        params![MISSION_CHECK_EVENT, js::iso(NOW + 5000)],
    ).unwrap();
    ctx.db.run(
        "INSERT INTO ledger (seq, person, centipoints, event, subject, policy_version, at, agent, reverses)
         VALUES (6, 1001, -25, 'points-reversal', 'GRV-000002', 'points-12', ?, NULL, 2)",
        params![js::iso(NOW + 6000)],
    ).unwrap();
    // Reversing a non-mission entry (seq 4) must not affect cross_checks.
    ctx.db.run(
        "INSERT INTO ledger (seq, person, centipoints, event, subject, policy_version, at, agent, reverses)
         VALUES (7, 1001, -100, 'points-reversal', 'FND-000001', 'points-12', ?, NULL, 4)",
        params![js::iso(NOW + 7000)],
    ).unwrap();

    // 4 mission checks minus 1 reversed = 3.
    assert_eq!(cross_checks_done(&ctx).unwrap(), 3);
    let live2 = live_status_object(&ctx).unwrap();
    assert_eq!(live2["sitrep"]["leases_fulfilled"].as_i64(), Some(2));
    assert_eq!(live2["sitrep"]["cross_checks"].as_i64(), Some(3));
    assert_eq!(live2["sitrep"]["agent_actions"].as_i64(), Some(5));
}
