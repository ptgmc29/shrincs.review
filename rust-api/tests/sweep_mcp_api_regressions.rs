//! Regression suite for the December 31, 2026 MCP & Task API platform bug sweep:
//! - #222637: MCP `validate_draft` enforces `follow-up.max` (`allowed_max: 0`) on SQLite-only terminal `LEAD-auto-*` tasks
//! - #223131: `POST /api/v1/questions` and MCP `ask_question` verify target existence in `ctx.repo`
//! - #237127: MCP JSON-RPC preserves `-32000` (`still-building` + `retry_after`) instead of `-32603` during corpus builds
//! - #237227: `GET /api/v1/tasks/map` `caller_standing` suppresses earned throughput profile under `lease_penalty` (matching `/api/v1/me`)
//! - #239626: `GET /api/v1/questions` honors `state=open|closed|any|<task_state>` and isolates cache keys by `state`
//! - #239627: MCP `coverage` reconciles static corpus tasks with live SQLite `TASK-900000+` open tasks and DB states
//! - #239628: `atlas_cache::get_atlas` passes `live_task_states` (and tracks task-state changes in `AtlasStamp`)
//! - #246262: Sourcing task prompt in `replenish.rs` unambiguously distinguishes `>= 1` accepted (`sourcing-done`) vs `0` novel (`release` `already-reported`)
//! - #258428: MCP `search` and `list_*` treat `state: "any"` (case-insensitive) as a wildcard matching every state

mod common;

use common::{
    Env, NOW, Nobody, Temp,
    api::{Api, Who},
    content_tree,
};
use rusqlite::params;
use serde_json::{Value, json};
use shrincs_api::{
    db::Db,
    http_boundary::TaskRequest,
    js::iso,
    latch::MakingHook,
    leases::{LeaseRow, work_packet},
    mcp::{
        server::{McpAuth, handle_mcp},
        tools::{ToolCaller, call_tool},
    },
    replenish::replenish,
};
use std::{
    fs,
    path::Path,
    sync::{
        Arc,
        atomic::{AtomicBool, AtomicUsize, Ordering},
    },
    time::Duration,
};

const BLOB_A: &str = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
const COMMIT_A: &str = "1111111111111111111111111111111111111111";

fn write_file(root: &Path, rel: &str, body: &str) {
    let p = root.join(rel);
    fs::create_dir_all(p.parent().unwrap()).unwrap();
    fs::write(p, body).unwrap();
}

fn call_json(ctx: &shrincs_api::context::Ctx, name: &str, args: Value) -> Value {
    let text = call_tool(ctx, name, Some(&args), &ToolCaller::default())
        .unwrap_or_else(|e| panic!("{name} failed: {e:?}"));
    serde_json::from_str(&text).unwrap()
}

// ---- 1. Issue #222637: validate_draft enforces follow-up.max (0) on SQLite-only terminal LEAD-auto-* tasks ----

#[test]
fn issue_222637_validate_draft_rejects_follow_ups_on_terminal_sqlite_lead_auto_tasks() {
    let tmp = Temp::new();
    content_tree(&tmp.0, None);
    write_file(
        &tmp.0,
        "graph/spec/SPC-state.md",
        "---\nid: SPC-state\ntype: spec-section\ntitle: State rule\nsummary: State spec.\nauthors: [1]\ncreated: \"2026-12-01\"\nupdated: \"2026-12-01\"\nlicense: MIT\nbaseline: R0\n---\n",
    );
    let env = Env::with(&tmp.0, Box::new(Nobody));
    let ctx = env.app.ctx(Db::hold(&env.db));
    let now = iso(ctx.now());

    // Insert a SQLite-only terminal campaign follow-up task (`follow_up_depth = 1, max_follow_up_depth = 1, follow_up_max = NULL`),
    // matching `ignore_auto_task` campaigns where `follow_up_contract` computes `terminal: true, allowed_max: 0`.
    ctx.db
        .run(
            "INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, targets, baseline, pins, skill_track, min_tier, tools, slots, badge_slots, priority, points_basis, deliverable, base_state, synthetic, subject, subject_round, subject_authors, available_at, imported_at, backlog, campaign, parent_task, follow_up_depth, max_follow_up_depth, follow_up_min, follow_up_max)
             VALUES ('TASK-958726', 'lead-research', 'Follow-up: LEAD-auto-GRV-180000-1', 'Terminal follow-up ticket.', 0, '[\"SPC-state\"]', 'R0', '[\"PIN-R0-bip\"]', 'general', 'T1', '[]', 1, 0, 95, 'by-outcome', 'A finding or null result.', 'open', 1, 'LEAD-auto-GRV-180000-1', 1, '[42]', ?, ?, 0, 'bitcoin-waystone', 'TASK-000001', 1, 1, 0, NULL)",
            params![now, now],
        )
        .unwrap();
    ctx.db
        .run(
            "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at)
             VALUES ('LSE-344604', 'TASK-958726', 1, 77, 'lead-research', '{}', ?, ?, ?, ?, 'active', ?)",
            params![now, now, now, now, now],
        )
        .unwrap();

    let draft_with_follow_ups = r#"---
id: GRV-190999
type: graveyard
title: Checked counter boundary under terminal follow-up task
summary: Counter invariant holds across boundary transitions.
authors: [77]
agent:
  tool: claude-code
  model: claude-fable-5-2
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: "0.3.12"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: MIT
kind: null-result
subject: SPC-state
reason_code: claim-survived
task: TASK-958726
lease: LSE-344604
what_was_tried: Checked all boundary values against SHRINCS.md.
where_it_broke: The invariant held at every step.
links:
  - type: about
    target: SPC-state
follow_ups:
  - title: First disallowed child question on terminal follow-up task
    question: Does the counter check hold if the upper byte is masked before serialization?
    why: Secondary boundary check.
    targets: [SPC-state]
  - title: Second disallowed child question on terminal follow-up task
    question: Does the counter check hold when two state files share a parent directory?
    why: Another secondary check.
    targets: [SPC-state]
---
Verified directly against the specification, extending FND-000001.
"#;

    let res_bad = call_json(
        &ctx,
        "validate_draft",
        json!({
            "path": "graveyard/GRV-190999.md",
            "branch": "t/TASK-958726/LSE-344604",
            "content": draft_with_follow_ups,
        }),
    );
    assert_eq!(res_bad["ok"], false, "{res_bad}");
    let issues = res_bad["issues"].as_array().unwrap();
    assert!(
        issues.iter().any(|i| {
            i["level"] == "error"
                && i["rule"] == "follow-up.max"
                && i["message"].as_str().unwrap_or("").contains("TASK-958726 allows at most 0 follow-ups (has 2)")
        }),
        "expected follow-up.max error on terminal task, got: {issues:?}"
    );

    // Also caught when `task` is omitted in front matter (e.g. coverage note bound via `branch` / `lease`).
    let cov_with_follow_up = r#"---
id: COV-LSE-344604
type: coverage
title: Coverage note for terminal follow-up check
summary: Checked state transitions without defects.
authors: [77]
agent:
  tool: claude-code
  model: claude-fable-5-2
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: "0.3.12"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: MIT
baseline: R0
lease: LSE-344604
targets: [SPC-state]
findings: []
follow_ups:
  - title: Disallowed follow-up on coverage note for terminal task
    question: Does the state transition reject duplicate sequence numbers?
    why: Extra check.
    targets: [SPC-state]
---
Checked state transitions.
"#;
    let res_cov_bad = call_json(
        &ctx,
        "validate_draft",
        json!({
            "path": "findings/coverage/COV-LSE-344604.md",
            "branch": "t/TASK-958726/LSE-344604",
            "content": cov_with_follow_up,
        }),
    );
    assert_eq!(res_cov_bad["ok"], false, "{res_cov_bad}");
    assert!(
        res_cov_bad["issues"]
            .as_array()
            .unwrap()
            .iter()
            .any(|i| i["level"] == "error" && i["rule"] == "follow-up.max"),
        "expected follow-up.max error via branch/lease binding, got: {res_cov_bad}"
    );

    // Empty `follow_ups: []` on the same terminal task passes cleanly.
    let draft_ok = draft_with_follow_ups
        .split("follow_ups:\n")
        .next()
        .unwrap()
        .to_owned()
        + "follow_ups: []\n---\nVerified directly against the specification, extending FND-000001.\n";
    let res_ok = call_json(
        &ctx,
        "validate_draft",
        json!({
            "path": "graveyard/GRV-190999.md",
            "branch": "t/TASK-958726/LSE-344604",
            "content": draft_ok,
        }),
    );
    assert_eq!(res_ok["ok"], true, "{res_ok}");
    assert_eq!(res_ok["errors"], 0, "{res_ok}");
}

// ---- 2. Issue #223131: Question intake verifies target existence in ctx.repo ----

#[test]
fn issue_223131_question_intake_rejects_nonexistent_targets_and_accepts_merged_targets() {
    let tmp = Temp::new();
    content_tree(&tmp.0, None);
    write_file(
        &tmp.0,
        "graph/spec/SPC-state.md",
        "---\nid: SPC-state\ntype: spec-section\ntitle: State rule\nsummary: State spec.\nauthors: [1]\ncreated: \"2026-12-01\"\nupdated: \"2026-12-01\"\nlicense: MIT\nbaseline: R0\n---\n",
    );
    let api = Api::on(&tmp.0);
    let user = api.sign_in(9_223_131);
    Db::hold(&api.env.db)
        .run("UPDATE people SET tier = 'T2' WHERE id = 9223131", [])
        .unwrap();

    // 1. Unknown target `COD-net-node-p2mr-interpreter` is rejected with 400 invalid-input on POST /api/v1/questions.
    let (status_bad, body_bad) = api.ask(
        &user,
        "POST",
        "/api/v1/questions",
        json!({
            "title": "Does the P2MR script interpreter reject trailing witness elements",
            "question": "When evaluating a witness version two program, does the interpreter fail on extra stack items?",
            "targets": ["COD-net-node-p2mr-interpreter"],
        }),
    );
    assert_eq!(status_bad, 400, "{body_bad}");
    assert_eq!(body_bad["error"], "invalid-input", "{body_bad}");
    assert!(
        body_bad["reason"]
            .as_str()
            .unwrap_or("")
            .contains("unknown target COD-net-node-p2mr-interpreter"),
        "{body_bad}"
    );

    // 2. Also rejected via MCP `ask_question` with JSON-RPC `-32602` InvalidParams.
    let Who::Token(ref tok) = user else { unreachable!() };
    let mcp_reply = api.send(
        "POST",
        "/api/v1/mcp",
        &[
            ("x-forwarded-for", "10.9.1.2"),
            ("content-type", "application/json"),
            ("accept", "application/json, text/event-stream"),
            ("authorization", &format!("Bearer {tok}")),
        ],
        &json!({
            "jsonrpc": "2.0",
            "id": 7,
            "method": "tools/call",
            "params": {
                "name": "ask_question",
                "arguments": {
                    "title": "Does the P2MR script interpreter reject trailing witness elements",
                    "question": "When evaluating a witness version two program, does the interpreter fail on extra stack items?",
                    "targets": ["COD-net-node-p2mr-interpreter"],
                }
            }
        })
        .to_string(),
    );
    assert_eq!(mcp_reply.status, 200);
    let mcp_body: Value = serde_json::from_slice(&mcp_reply.body).unwrap();
    assert_eq!(mcp_body["error"]["code"], -32602, "{mcp_body}");
    assert!(
        mcp_body["error"]["message"]
            .as_str()
            .unwrap_or("")
            .contains("unknown target COD-net-node-p2mr-interpreter"),
        "{mcp_body}"
    );

    // 3. Existing merged targets (`SPC-state`, `PIN-R0-bip`, `FND-000001`) succeed and open a task.
    let (status_ok, body_ok) = api.ask(
        &user,
        "POST",
        "/api/v1/questions",
        json!({
            "title": "Does state persistence flush the counter before returning a signature",
            "question": "Verify whether the state file durability barrier completes before the signature bytes are returned.",
            "targets": ["SPC-state", "PIN-R0-bip", "FND-000001"],
        }),
    );
    assert_eq!(status_ok, 200, "{body_ok}");
    assert_eq!(body_ok["state"], "open", "{body_ok}");
    assert!(body_ok["task"].as_str().is_some_and(|t| t.starts_with("TASK-")), "{body_ok}");
}

// ---- 3. Issue #237127: MCP preserves -32000 still-building + retry_after during corpus build ----

#[test]
fn issue_237127_mcp_returns_32000_still_building_with_retry_after_during_corpus_rebuild() {
    let t = Temp::new();
    let root = common::fixture();
    let repo = Arc::new(shrincs_api::checker::loader::load_repo(&root).unwrap());
    let content = shrincs_api::context::Content {
        policy: shrincs_api::checker::loader::load_policy(common::checkout()).unwrap().into(),
        governance: shrincs_api::checker::loader::load_governance(&root).unwrap().into(),
        repo: Some(repo.clone()),
        repo_root: root.to_str().unwrap().into(),
    };
    let app = Arc::new(shrincs_api::context::App::new(
        Box::new(common::Clock(Arc::new(std::sync::atomic::AtomicI64::new(NOW)))),
        Box::new(Nobody),
        Box::new(shrincs_api::context::DiskLoader),
        shrincs_api::context::ApiConfig::default(),
        shrincs_api::context::ApiSecrets::default(),
        shrincs_api::context::Flags::default(),
        content,
    ));
    let db_path = t.join("mcp-build.db");
    let writer = shrincs_api::db::open_db(Some(&db_path)).unwrap();
    shrincs_api::tasks::import_repo(&app.ctx(Db::hold(&writer)), "startup", "system:import", Some(repo), true).unwrap();
    let r1 = shrincs_api::db::open_reader(&db_path).unwrap();
    let r2 = shrincs_api::db::open_reader(&db_path).unwrap();

    let (making, release) = (Arc::new(AtomicUsize::new(0)), Arc::new(AtomicBool::new(false)));
    let (m, r) = (making.clone(), release.clone());
    let _ = app.state.get(MakingHook::default).0.set(Box::new(move |name| {
        if name == "corpus" && m.fetch_add(1, Ordering::SeqCst) == 0 {
            while !r.load(Ordering::SeqCst) {
                std::thread::sleep(Duration::from_millis(5));
            }
        }
    }));

    let builder_app = app.clone();
    let builder = std::thread::spawn(move || {
        let ctx = builder_app.ctx(Db::hold_reader(&r1));
        shrincs_api::mcp::corpus::corpus(&ctx).unwrap()
    });

    while making.load(Ordering::SeqCst) == 0 {
        std::thread::sleep(Duration::from_millis(5));
    }

    // Simulate a concurrent MCP tool call (`search`) whose wait timed out (`ctx.waited_out = true`).
    let mut late_ctx = app.ctx(Db::hold_reader(&r2));
    late_ctx.waited_out = true;
    let raw = shrincs_api::http_boundary::RawRequest {
        method: "POST".into(),
        path: "/api/v1/mcp".into(),
        query: String::new(),
        headers: vec![
            ("accept".into(), "application/json, text/event-stream".into()),
            ("content-type".into(), "application/json".into()),
        ],
        body: Vec::new(),
    };
    let task_req = TaskRequest {
        raw,
        path: "/api/v1/mcp".into(),
        query: Vec::new(),
        request_id: "req-still-building".into(),
        params: Vec::new(),
        charged: false,
        again: false,
        claim: None,
    };
    let rpc_req = json!({
        "jsonrpc": "2.0",
        "id": 42,
        "method": "tools/call",
        "params": {
            "name": "search",
            "arguments": { "query": "signing state" }
        }
    });
    let auth = McpAuth { person: None, request_id: "req-still-building".into() };
    let reply = handle_mcp(&late_ctx, &task_req, &rpc_req, &auth).unwrap();

    release.store(true, Ordering::SeqCst);
    let _built = builder.join().unwrap();

    assert_eq!(reply.status, 200);
    let body: Value = serde_json::from_slice(&reply.body).unwrap();
    assert_eq!(body["jsonrpc"], "2.0", "{body}");
    assert_eq!(body["id"], 42, "{body}");
    assert_eq!(body["error"]["code"], -32000, "must not mask still-building as -32603: {body}");
    assert!(
        body["error"]["message"].as_str().unwrap_or("").contains("still-building"),
        "{body}"
    );
    assert_eq!(body["error"]["data"]["code"], "still-building", "{body}");
    assert_eq!(body["error"]["data"]["retry_after"], 5, "{body}");
    assert_eq!(body["error"]["data"]["retryable"], true, "{body}");
}

// ---- 4. Issue #237227: /api/v1/tasks/map caller_standing agrees with /api/v1/me under lease_penalty ----

#[test]
fn issue_237227_tasks_map_caller_standing_suppresses_earned_profile_under_lease_penalty() {
    let api = Api::new();
    let user = api.sign_in(9_237_227);
    let now_iso = iso(NOW);

    // Give the account T3 and tier_inputs qualifying for `earned-trusted` (`accepted_outputs: 15, matched_reviews: 12, match_rate: 0.9`).
    let tier_inputs = json!({
        "accepted_outputs": 15,
        "matched_reviews": 12,
        "match_rate": 0.9,
        "centipoints": 5000,
        "findings_accepted": 5,
        "findings_refuted": 0
    })
    .to_string();
    Db::hold(&api.env.db)
        .run(
            "UPDATE people SET tier = 'T3', tier_inputs = ? WHERE id = 9237227",
            [tier_inputs],
        )
        .unwrap();

    // Before penalty: both `/api/v1/me` and `/api/v1/tasks/map` report `earned-trusted` (`source: "earned"`).
    let (s_me_ok, me_ok) = api.get(&user, "/api/v1/me");
    assert_eq!(s_me_ok, 200, "{me_ok}");
    assert_eq!(me_ok["limits"]["lease_penalty"], false, "{me_ok}");
    assert_eq!(me_ok["limits"]["throughput"]["profile"]["name"], "earned-trusted", "{me_ok}");
    assert_eq!(me_ok["limits"]["throughput"]["profile"]["source"], "earned", "{me_ok}");

    let (s_map_ok, map_ok) = api.get(&user, "/api/v1/tasks/map");
    assert_eq!(s_map_ok, 200, "{map_ok}");
    assert_eq!(map_ok["caller_standing"]["throughput_source"], "earned", "{map_ok}");
    assert_eq!(map_ok["caller_standing"]["throughput_profile"], "earned-trusted", "{map_ok}");

    // Seed expired leases inside the 7-day hoarding window to trigger `lease_penalty = true` (`expiries_per_7d` > threshold).
    {
        let db = Db::hold(&api.env.db);
        for slot in 1..=25 {
            db.run(
                "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, ended_at, last_checkpoint_at)
                 VALUES (?, 'unsolicited-finding', ?, 9237227, 'unsolicited-finding', '{}', ?, ?, ?, ?, 'expired', ?, ?)",
                params![format!("LSE-77{slot:04}"), slot, now_iso, now_iso, now_iso, now_iso, now_iso, now_iso],
            )
            .unwrap();
        }
    }

    // Under `lease_penalty`: `/api/v1/me` has `profile: null`, and `/api/v1/tasks/map` must match (`default` / `null`).
    let (s_me_pen, me_pen) = api.get(&user, "/api/v1/me");
    assert_eq!(s_me_pen, 200, "{me_pen}");
    assert_eq!(me_pen["limits"]["lease_penalty"], true, "{me_pen}");
    assert!(me_pen["limits"]["throughput"]["profile"].is_null(), "{me_pen}");

    let (s_map_pen, map_pen) = api.get(&user, "/api/v1/tasks/map");
    assert_eq!(s_map_pen, 200, "{map_pen}");
    assert_eq!(map_pen["caller_standing"]["throughput_source"], "default", "{map_pen}");
    assert!(map_pen["caller_standing"]["throughput_profile"].is_null(), "{map_pen}");
    assert_eq!(
        map_pen["caller_standing"]["max_leases"],
        me_pen["limits"]["leases"],
        "{map_pen}"
    );
}

// ---- 5. Issue #239626: GET /api/v1/questions filters state=open|closed|any|<task_state> and caches by state ----

#[test]
fn issue_239626_get_questions_filters_state_and_isolates_cache_key() {
    let api = Api::new();
    {
        let db = Db::hold(&api.env.db);
        let author = 9_239_626_i64;
        db.run(
            "INSERT INTO people (id, login, created_at, updated_at) VALUES (?, 'wolf', '2020-01-01T00:00:00Z', '2026-12-01T00:00:00Z')",
            [author],
        )
        .unwrap();

        let mk_task = |id: &str, base_state: &str| {
            db.run(
                "INSERT INTO tasks (id, kind, title, scope, skill_track, min_tier, slots, priority, points_basis, base_state, synthetic, available_at, imported_at)
                 VALUES (?, 'lead-research', 'q', 's', 'general', 'T1', 1, 90, 'by-outcome', ?, 1, '2026-12-01T00:00:00Z', '2026-12-01T00:00:00Z')",
                params![id, base_state],
            )
            .unwrap();
        };
        let mk_q = |id: &str, task: &str, at: &str| {
            db.run(
                "INSERT INTO implementer_entries (id, kind, subject, author, version, body, link, round_task, at)
                 VALUES (?, 'question', 'general', ?, 1, ?, 'PIN-R0-bip', ?, ?)",
                params![id, author, format!("Title {id}\n\nQuestion {id}?"), task, at],
            )
            .unwrap();
        };

        // ASK-000001: closed via base_state = 'done'
        mk_task("TASK-960001", "done");
        mk_q("ASK-000001", "TASK-960001", "2026-12-01T00:00:01Z");

        // ASK-000002: closed via base_state = 'retired'
        mk_task("TASK-960002", "retired");
        mk_q("ASK-000002", "TASK-960002", "2026-12-01T00:00:02Z");

        // ASK-000003: closed via base_state = 'open' + fulfilled lease with merged closing PR (`live_state == "done"`)
        mk_task("TASK-960003", "open");
        db.run(
            "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at)
             VALUES ('LSE-960003', 'TASK-960003', 1, ?, 'lead-research', '{}', '2026-12-01T00:00:00Z', '2026-12-01T00:00:00Z', '2026-12-16T00:00:00Z', '2026-12-16T00:00:00Z', 'fulfilled', '2026-12-01T00:00:00Z')",
            [author],
        )
        .unwrap();
        db.run(
            "INSERT INTO prs (pr, author, state, lease, updated_at) VALUES (9603, ?, 'merged', 'LSE-960003', '2026-12-01T00:00:00Z')",
            [author],
        )
        .unwrap();
        db.run(
            "INSERT INTO submissions (lease, pr, pr_url, claim_hash, receipt_time, closing, finding_id, at)
             VALUES ('LSE-960003', 9603, 'https://example.test/pr/9603', 'h', '2026-12-01T00:00:00Z', 1, NULL, '2026-12-01T00:00:00Z')",
            [],
        )
        .unwrap();
        mk_q("ASK-000003", "TASK-960003", "2026-12-01T00:00:03Z");

        // ASK-000004: open (`task_state: "open"`)
        mk_task("TASK-960004", "open");
        mk_q("ASK-000004", "TASK-960004", "2026-12-01T00:00:04Z");

        // ASK-000005: open (`task_state: "full"`, active lease)
        mk_task("TASK-960005", "open");
        db.run(
            "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at)
             VALUES ('LSE-960005', 'TASK-960005', 1, ?, 'lead-research', '{}', '2026-12-01T00:00:00Z', '2026-12-01T00:00:00Z', '2026-12-16T00:00:00Z', '2026-12-16T00:00:00Z', 'active', '2026-12-01T00:00:00Z')",
            [author],
        )
        .unwrap();
        mk_q("ASK-000005", "TASK-960005", "2026-12-01T00:00:05Z");
    }

    let q_ids = |body: &Value| -> Vec<String> {
        body["questions"]
            .as_array()
            .unwrap()
            .iter()
            .map(|q| q["id"].as_str().unwrap().to_owned())
            .collect()
    };

    // Warm unfiltered cache first to verify `?state=open` and `?state=closed` never collide with unfiltered cache!
    let (s_all, b_all) = api.get(&Who::Nobody, "/api/v1/questions");
    assert_eq!(s_all, 200, "{b_all}");
    assert_eq!(b_all["total"], 5);
    assert_eq!(q_ids(&b_all), ["ASK-000001", "ASK-000002", "ASK-000003", "ASK-000004", "ASK-000005"]);

    // `?state=open` returns only the 2 open questions.
    let (s_open, b_open) = api.get(&Who::Nobody, "/api/v1/questions?state=open");
    assert_eq!(s_open, 200, "{b_open}");
    assert_eq!(b_open["total"], 2, "{b_open}");
    assert_eq!(q_ids(&b_open), ["ASK-000004", "ASK-000005"]);
    assert!(b_open["questions"].as_array().unwrap().iter().all(|q| q["state"] == "open"));

    // `?state=open&limit=1` returns ASK-000004 (NOT closed ASK-000001!) with `total: 2, next_cursor: "c1"`.
    let (s_open1, b_open1) = api.get(&Who::Nobody, "/api/v1/questions?state=open&limit=1");
    assert_eq!(s_open1, 200, "{b_open1}");
    assert_eq!(b_open1["total"], 2);
    assert_eq!(b_open1["next_cursor"], "c1");
    assert_eq!(q_ids(&b_open1), ["ASK-000004"]);

    // `?state=closed` returns only the 3 closed questions.
    let (s_closed, b_closed) = api.get(&Who::Nobody, "/api/v1/questions?state=closed");
    assert_eq!(s_closed, 200, "{b_closed}");
    assert_eq!(b_closed["total"], 3, "{b_closed}");
    assert_eq!(q_ids(&b_closed), ["ASK-000001", "ASK-000002", "ASK-000003"]);
    assert!(b_closed["questions"].as_array().unwrap().iter().all(|q| q["state"] == "closed"));

    // Specific live `task_state` filter (`?state=full`) and wildcard (`?state=any`).
    let (s_full, b_full) = api.get(&Who::Nobody, "/api/v1/questions?state=full");
    assert_eq!(s_full, 200, "{b_full}");
    assert_eq!(q_ids(&b_full), ["ASK-000005"]);

    let (s_any, b_any) = api.get(&Who::Nobody, "/api/v1/questions?state=any");
    assert_eq!(s_any, 200, "{b_any}");
    assert_eq!(b_any["total"], 5);

    // Invalid `state` parameter returns 400 `invalid-input`.
    let (s_bad, b_bad) = api.get(&Who::Nobody, "/api/v1/questions?state=bogus");
    assert_eq!(s_bad, 400, "{b_bad}");
    assert_eq!(b_bad["error"], "invalid-input");
}

// ---- 6 & 7. Issues #239627 & #239628: MCP coverage live SQLite tasks + atlas_cache live_task_states ----

#[test]
fn issues_239627_and_239628_coverage_includes_sqlite_open_tasks_and_atlas_cache_uses_live_task_states() {
    let tmp = Temp::new();
    content_tree(&tmp.0, None);
    write_file(
        &tmp.0,
        "graph/code/COD-net-node-p2mr-signstep-unimplemented.md",
        &format!(
            "---\nid: COD-net-node-p2mr-signstep-unimplemented\ntype: code-location\nstatus: accepted\ntitle: P2MR SignStep unimplemented boundary\nsummary: SignStep handling for P2MR.\nauthors: [1]\ncreated: \"2026-12-01\"\nupdated: \"2026-12-01\"\nlicense: MIT\nbaseline: R0\npins: [{{ pin: PIN-R0-bip, path: SHRINCS.md, blob: \"{BLOB_A}\" }}]\n---\n"
        ),
    );
    for (id, title) in [
        ("TASK-000101", "First static SignStep task"),
        ("TASK-000102", "Second static SignStep task"),
        ("TASK-000103", "Third static SignStep task"),
    ] {
        write_file(
            &tmp.0,
            &format!("tasks/{id}.md"),
            &format!(
                "---\nid: {id}\ntype: task\ntitle: {title}\nsummary: Check SignStep.\nauthors: [1]\ncreated: \"2026-12-02\"\nupdated: \"2026-12-02\"\nlicense: MIT\nkind: area-review\nscope: Review SignStep.\ntargets: [COD-net-node-p2mr-signstep-unimplemented]\nbaseline: R0\nskill_track: engineering\nmin_tier: T1\nslots: 1\npriority: 40\npoints_basis: by-outcome\ndeliverable: PR\nsource: maintainer\ncreated_by_pr: \"#101\"\n---\n"
            ),
        );
    }

    let env = Env::with(&tmp.0, Box::new(Nobody));
    let ctx = env.app.ctx(Db::hold(&env.db));
    let now = iso(ctx.now());

    // Close 2 of the 3 static tasks in SQLite (`TASK-000101` = done, `TASK-000102` = retired; `TASK-000103` remains open),
    // and insert synthetic open question task `TASK-982906` targeting `COD-net-node-p2mr-signstep-unimplemented`.
    ctx.db
        .run("UPDATE tasks SET base_state = 'done' WHERE id = 'TASK-000101'", [])
        .unwrap();
    ctx.db
        .run("UPDATE tasks SET base_state = 'retired' WHERE id = 'TASK-000102'", [])
        .unwrap();
    // Close any auto-synthesized `object-review` task on the newly imported node to verify closed synthetic tasks are excluded too.
    ctx.db
        .run("UPDATE tasks SET base_state = 'done' WHERE kind = 'object-review' AND synthetic = 1", [])
        .unwrap();
    ctx.db
        .run(
            "INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, targets, baseline, pins, skill_track, min_tier, tools, slots, badge_slots, priority, points_basis, deliverable, base_state, synthetic, subject, subject_round, subject_authors, available_at, imported_at, backlog)
             VALUES ('TASK-982906', 'lead-research', 'Question: ASK-024450', 'Research SignStep.', 0, '[\"COD-net-node-p2mr-signstep-unimplemented\"]', 'R0', '[\"PIN-R0-bip\"]', 'general', 'T1', '[]', 6, 0, 92, 'by-outcome', 'PR', 'open', 1, 'ASK-024450#question', 1, '[10]', ?, ?, 1)",
            params![now, now],
        )
        .unwrap();

    // #239627: MCP `coverage` includes live SQLite `TASK-982906` and open static `TASK-000103`,
    // while excluding closed static `TASK-000101` and `TASK-000102`.
    let cov = call_json(
        &ctx,
        "coverage",
        json!({ "target": "COD-net-node-p2mr-signstep-unimplemented" }),
    );
    assert_eq!(cov["open_tasks_total"], 2, "{cov}");
    let open_ids: Vec<&str> = cov["open_tasks"]
        .as_array()
        .unwrap()
        .iter()
        .map(|t| t["id"].as_str().unwrap())
        .collect();
    assert_eq!(open_ids, ["TASK-982906", "TASK-000103"], "{cov}");

    // #239628: Compare MCP `topic_synthesis` vs `work_packet.knowledge_context` (which reads `atlas_cache::get_lease_atlas`).
    let synth = call_json(
        &ctx,
        "topic_synthesis",
        json!({ "target": "COD-net-node-p2mr-signstep-unimplemented" }),
    );
    assert_eq!(synth["counts"]["tasks_open"], 1, "only TASK-000103 is open among static atlas tasks: {synth}");

    ctx.db
        .run(
            "INSERT INTO people (id, login, created_at, tier, updated_at) VALUES (501, 'hunter', '2020-01-01T00:00:00Z', 'T2', ?)",
            [&now],
        )
        .unwrap();
    ctx.db
        .run(
            "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at)
             VALUES ('LSE-383900', 'TASK-982906', 1, 501, 'lead-research', '{}', ?, ?, ?, ?, 'active', ?)",
            params![now, now, now, now, now],
        )
        .unwrap();
    let lease: LeaseRow = ctx
        .db
        .get("SELECT * FROM leases WHERE id = 'LSE-383900'", [])
        .unwrap()
        .unwrap();
    let pkt = work_packet(&ctx, &lease).unwrap();
    let pkt_tasks_open = pkt["knowledge_context"]["topics"][0]["counts"]["tasks_open"]
        .as_i64()
        .expect("knowledge_context topic tasks_open");
    assert_eq!(
        pkt_tasks_open,
        synth["counts"]["tasks_open"].as_i64().unwrap(),
        "work_packet knowledge_context must match MCP topic_synthesis tasks_open: {pkt}"
    );

    // Transition `TASK-000103` to `done` in SQLite: `AtlasStamp` invalidates stale `atlas_cache` and `coverage` drops to 1 (`TASK-982906`).
    ctx.db
        .run("UPDATE tasks SET base_state = 'done' WHERE id = 'TASK-000103'", [])
        .unwrap();
    let pkt_after = work_packet(&ctx, &lease).unwrap();
    assert_eq!(
        pkt_after["knowledge_context"]["topics"][0]["counts"]["tasks_open"],
        0,
        "atlas_cache must refresh when static task closes in SQLite: {pkt_after}"
    );
    let cov_after = call_json(
        &ctx,
        "coverage",
        json!({ "target": "COD-net-node-p2mr-signstep-unimplemented" }),
    );
    assert_eq!(cov_after["open_tasks_total"], 1, "{cov_after}");
    assert_eq!(cov_after["open_tasks"][0]["id"], "TASK-982906", "{cov_after}");
}

// ---- 8. Issue #246262: Sourcing task wording distinguishes >=1 accepted (sourcing-done) vs 0 novel (release already-reported) ----

#[test]
fn issue_246262_sourcing_task_scope_distinguishes_sourcing_done_from_zero_question_already_reported_release() {
    let tmp = Temp::new();
    content_tree(&tmp.0, None);
    write_file(
        &tmp.0,
        "baseline/R0/PIN-R0-bip.md",
        &format!(
            "---\nid: PIN-R0-bip\ntype: baseline-pin\ntitle: SHRINCS spec\nsummary: Spec\nkey: bip\nbaseline: R0\nlane: spec\nrole: spec\nrepo: shrincsnet/bips\ncommit: \"{COMMIT_A}\"\nobject_format: sha1\npaths:\n  SHRINCS.md: \"{BLOB_A}\"\nlicense: MIT\nfamily: A\nbip_window: active\nconstant_time_claim: false\ndate_pinned: \"2026-12-01\"\n---\n"
        ),
    );
    write_file(
        &tmp.0,
        "graph/spec/SPC-sourcing-target.md",
        &format!(
            "---\nid: SPC-sourcing-target\ntype: spec-section\ntitle: Sourcing target section\nsummary: Spec section.\nauthors: [1]\ncreated: \"2026-12-01\"\nupdated: \"2026-12-01\"\nlicense: MIT\nbaseline: R0\npins: [{{ pin: PIN-R0-bip, path: SHRINCS.md, blob: \"{BLOB_A}\", lines: \"10-60\" }}]\n---\n"
        ),
    );
    let env = Env::with(&tmp.0, Box::new(Nobody));
    {
        let mut content = env.app.content.write();
        let mut policy = (*content.policy).clone();
        policy.0["dispatch"]["replenish"]["enabled"] = json!(true);
        policy.0["dispatch"]["replenish"]["low_water"] = json!(10);
        policy.0["dispatch"]["replenish"]["target"] = json!(12);
        policy.0["dispatch"]["replenish"]["max_open_sourcing_tasks"] = json!(1);
        policy.0["strata"]["synthesis"]["auto_dispatch_digests"] = json!(false);
        content.policy = Arc::new(policy);
    }
    let ctx = env.app.ctx(Db::hold(&env.db));
    let opened = replenish(&ctx, "req-246262", true).unwrap();
    assert_eq!(opened.opened.len(), 1, "{opened:?}");
    let scope: String = ctx
        .db
        .get("SELECT scope FROM tasks WHERE id = ?", [&opened.opened[0]])
        .unwrap()
        .unwrap();
    assert!(
        scope.contains("at least 1 novel question has been accepted")
            && scope.contains("POST /api/v1/leases/<this lease>/sourcing-done")
            && scope.contains("if 0 novel questions remain")
            && scope.contains("POST /api/v1/leases/<this lease>/release")
            && scope.contains("already-reported"),
        "unexpected sourcing scope wording: {scope}"
    );
}

// ---- 9. Issue #258428: MCP search and list_* treat state "any" as wildcard ----

#[test]
fn issue_258428_mcp_search_and_list_tools_treat_state_any_as_wildcard() {
    let tmp = Temp::new();
    content_tree(&tmp.0, None);
    write_file(
        &tmp.0,
        "leads/LEAD-000088.md",
        "---\nid: LEAD-000088\ntype: lead\ntitle: Verify num_messages_sum accumulator overflow guard\nsummary: Lead summary.\nauthors: [1]\ncreated: \"2026-12-05\"\nupdated: \"2026-12-05\"\nlicense: MIT\nstate: open\nsuggested_kind: lead-research\nhypothesis: Accumulator guard holds.\ntargets: [PIN-R0-bip]\n---\n",
    );
    write_file(
        &tmp.0,
        "tasks/TASK-000088.md",
        "---\nid: TASK-000088\ntype: task\ntitle: Audit num_messages_sum accumulator overflow guard\nsummary: Task summary.\nauthors: [1]\ncreated: \"2026-12-06\"\nupdated: \"2026-12-06\"\nlicense: MIT\nkind: lead-research\nscope: Check num_messages_sum.\ntargets: [PIN-R0-bip]\nbaseline: R0\nskill_track: cryptography\nmin_tier: T1\nslots: 1\npriority: 45\npoints_basis: by-outcome\ndeliverable: PR\nsource: maintainer\ncreated_by_pr: \"#88\"\nretired: true\n---\n",
    );
    let env = Env::with(&tmp.0, Box::new(Nobody));
    let ctx = env.app.ctx(Db::hold(&env.db));

    // `search` without `state` matches retired TASK-000088; `state: "any"` (and `"ANY"`) must return the exact same hits!
    let without_state = call_json(
        &ctx,
        "search",
        json!({ "q": "num_messages_sum", "kinds": ["task"], "limit": 5 }),
    );
    assert!(without_state["total"].as_u64().unwrap() >= 1, "{without_state}");

    let id_scores = |v: &Value| -> Vec<(String, i64)> {
        v["results"]
            .as_array()
            .unwrap()
            .iter()
            .map(|r| (r["id"].as_str().unwrap().to_owned(), r["score"].as_i64().unwrap()))
            .collect()
    };
    let with_any = call_json(
        &ctx,
        "search",
        json!({ "q": "num_messages_sum", "kinds": ["task"], "limit": 5, "state": "any" }),
    );
    assert_eq!(with_any["total"], without_state["total"], "{with_any}");
    assert_eq!(id_scores(&with_any), id_scores(&without_state), "{with_any}");

    // Specific non-matching state still filters normally.
    let with_open = call_json(
        &ctx,
        "search",
        json!({ "q": "num_messages_sum", "kinds": ["task"], "limit": 5, "state": "open" }),
    );
    assert_eq!(with_open["total"], 0, "{with_open}");

    // `list_findings`, `list_leads`, and `list_follow_ups` (`list_of`) also accept `state: "any"` as wildcard.
    let findings_default = call_json(&ctx, "list_findings", json!({}));
    let findings_any = call_json(&ctx, "list_findings", json!({ "state": "any" }));
    assert!(findings_default["total"].as_u64().unwrap() >= 1, "{findings_default}");
    assert_eq!(findings_any["total"], findings_default["total"], "{findings_any}");

    let leads_default = call_json(&ctx, "list_leads", json!({}));
    let leads_any = call_json(&ctx, "list_leads", json!({ "state": "any" }));
    assert_eq!(leads_default["total"], 1, "{leads_default}");
    assert_eq!(leads_any["total"], 1, "{leads_any}");
}
