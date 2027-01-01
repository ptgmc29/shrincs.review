//! Regression tests for all 12 MCP server, corpus scoring, schema, independent-view,
//! graveyard parity, ASK-* get fallback, and web-draft validation fixes (`mcp-wp-2`).
mod common;

use common::{Env, Nobody, Temp, api::Api, content_tree};
use serde_json::{Value, json};
use shrincs_api::{
    checker::{
        knowledge_web::{WebRecordInput, compute_inputs_merkle_root, record_content_sha256},
        loader,
    },
    db::Db,
    mcp::{
        corpus::corpus,
        tools::{MAX_RESULT_BYTES, ToolCaller, ToolError, call_tool},
    },
};
use std::{fs, path::Path, sync::Arc};

const BLOB_A: &str = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
const COMMIT_A: &str = "1111111111111111111111111111111111111111";

fn write_file(root: &Path, rel: &str, body: &str) {
    let p = root.join(rel);
    fs::create_dir_all(p.parent().unwrap()).unwrap();
    fs::write(p, body).unwrap();
}

fn call_json(ctx: &shrincs_api::context::Ctx, name: &str, args: Value) -> Value {
    let text = call_tool(ctx, name, Some(&args), &ToolCaller::default()).unwrap_or_else(|e| panic!("{name} failed: {e:?}"));
    serde_json::from_str(&text).unwrap()
}

#[test]
fn independent_view_falls_back_to_ctx_repo_without_rebuilding_stale_corpus_or_leaking_reviews() {
    let tmp = Temp::new();
    content_tree(&tmp.0, None);
    write_file(
        &tmp.0,
        "graph/spec/SPC-state.md",
        "---\nid: SPC-state\ntype: spec-section\ntitle: State rule\nsummary: State spec\nauthors: [1]\ncreated: \"2026-12-01\"\nupdated: \"2026-12-01\"\nlicense: MIT\nbaseline: R0\n---\n",
    );
    let env = Env::with(&tmp.0, Box::new(Nobody));

    // Warm the cached corpus before the new finding arrives.
    {
        let ctx = env.app.ctx(Db::hold(&env.db));
        let c = corpus(&ctx).unwrap();
        assert!(c.get("FND-000999").is_none());
    }

    // Hold the heavy turn so `corpus(&ctx)` keeps serving the stale cached corpus (simulating pending refresh_after_import).
    let _turn = env.app.try_heavy_turn("test-sync").expect("heavy turn");
    write_file(
        &tmp.0,
        "findings/FND-000999/finding.md",
        "---\nid: FND-000999\ntype: finding\ntitle: Freshly imported counter edge case\nsummary: Fresh summary.\nauthors: [77]\ncreated: \"2026-12-15\"\nupdated: \"2026-12-15\"\nlicense: MIT\nfinding_type: sec\nclaim: Counter edge case claim.\ntargets: [SPC-state]\nbaseline: R0\nclaimed_severity: high\nseverity_argument: High.\nassumptions: [none]\nevidence: evidence/poc.txt\nfinder_confidence: 0.9\nprior_art: None.\ntask: TASK-000001\nlease: LSE-000999\n---\nBody.\n",
    );
    write_file(
        &tmp.0,
        "findings/FND-000999/reviews/REV-000999.md",
        "---\nid: REV-000999\ntype: review\ntitle: Secret review text that must never leak\nsummary: Review summary.\nauthors: [88]\ncreated: \"2026-12-15\"\nupdated: \"2026-12-15\"\nlicense: MIT\nsubject: FND-000999\nreview_round: 1\nverdict: invalid\nreproduction: not-reproduced\nlinks: [{ type: reviews, target: FND-000999 }]\n---\nSecret review body.\n",
    );
    let new_repo = Arc::new(loader::load_repo(&tmp.0).unwrap());
    env.app.content.write().repo = Some(new_repo);

    let ctx = env.app.ctx(Db::hold(&env.db));
    let pack = call_json(&ctx, "context_pack", json!({ "target": "FND-000999", "review_subject": "FND-000999" }));
    assert_eq!(pack["view"], "independent");
    assert_eq!(pack["availability"], "available");
    assert_eq!(pack["id"], "FND-000999");
    assert_eq!(pack["subject"]["title"]["_untrusted"], true);
    assert!(pack["subject"]["title"]["content"].as_str().unwrap().contains("Freshly imported counter edge case"));
    assert_eq!(pack["subject"]["claim"]["_untrusted"], true);
    assert_eq!(pack["spec_and_code"]["total"], 1);
    assert_eq!(pack["spec_and_code"]["items"][0]["id"], "SPC-state");
    assert!(!pack.to_string().contains("REV-000999"));
    assert!(!pack.to_string().contains("Secret review"));

    let lineage = call_json(&ctx, "lineage_tree", json!({ "id": "FND-000999", "review_subject": "FND-000999" }));
    assert_eq!(lineage["view"], "independent");
    assert_eq!(lineage["ancestors"][0]["id"], "TASK-000001");

    // Stale corpus was NOT synchronously rebuilt inside independent_view.
    assert!(corpus(&ctx).unwrap().get("FND-000999").is_none());
}

#[test]
fn context_pack_prioritizes_direct_file_path_citations_over_question_hits() {
    let tmp = Temp::new();
    content_tree(&tmp.0, None);
    write_file(
        &tmp.0,
        "baseline/R0/PIN-R0-net-node.md",
        &format!(
            "---\nid: PIN-R0-net-node\ntype: baseline-pin\ntitle: Node pin\nsummary: Node\nkey: net-node\nbaseline: R0\nlane: as-deployed\nrole: node\nrepo: shrincsnet/bitcoin-dev\ncommit: \"{COMMIT_A}\"\nobject_format: sha1\npaths:\n  src/script/p2mr.cpp: \"{BLOB_A}\"\n  src/other.cpp: \"{BLOB_A}\"\nlicense: MIT\nfamily: A\nbip_window: none\nconstant_time_claim: false\ndate_pinned: \"2026-12-01\"\n---\n"
        ),
    );
    write_file(
        &tmp.0,
        "graph/code/COD-direct-p2mr.md",
        &format!(
            "---\nid: COD-direct-p2mr\ntype: code-location\ntitle: Direct P2MR helper\nsummary: P2MR file\nauthors: [1]\ncreated: \"2026-12-01\"\nupdated: \"2026-12-01\"\nlicense: MIT\nbaseline: R0\npins: [{{ pin: PIN-R0-net-node, path: src/script/p2mr.cpp, blob: \"{BLOB_A}\" }}]\n---\n"
        ),
    );
    write_file(
        &tmp.0,
        "findings/FND-000101/finding.md",
        &format!(
            "---\nid: FND-000101\ntype: finding\ntitle: Older direct p2mr finding\nsummary: Direct path citation.\nauthors: [2]\ncreated: \"2026-12-02\"\nupdated: \"2026-12-02\"\nlicense: MIT\nfinding_type: impl-bug\nclaim: Direct.\ntargets: [COD-direct-p2mr]\nbaseline: R0\nclaimed_severity: high\nseverity_argument: High.\nassumptions: [none]\nevidence: evidence/poc.txt\nfinder_confidence: 0.9\nprior_art: None.\ntask: TASK-000001\nlease: LSE-000101\npins: [{{ pin: PIN-R0-net-node, path: src/script/p2mr.cpp, blob: \"{BLOB_A}\" }}]\n---\nBody.\n"
        ),
    );
    // Newer finding on a different file matching the question keyword.
    write_file(
        &tmp.0,
        "findings/FND-000102/finding.md",
        &format!(
            "---\nid: FND-000102\ntype: finding\ntitle: Zymurgy witness budget mismatch\nsummary: Matches question zymurgy.\nauthors: [3]\ncreated: \"2026-12-14\"\nupdated: \"2026-12-14\"\nlicense: MIT\nfinding_type: impl-bug\nclaim: Indirect.\ntargets: [PIN-R0-net-node]\nbaseline: R0\nclaimed_severity: high\nseverity_argument: High.\nassumptions: [none]\nevidence: evidence/poc.txt\nfinder_confidence: 0.9\nprior_art: None.\ntask: TASK-000001\nlease: LSE-000102\npins: [{{ pin: PIN-R0-net-node, path: src/other.cpp, blob: \"{BLOB_A}\" }}]\n---\nZymurgy details.\n"
        ),
    );

    let env = Env::with(&tmp.0, Box::new(Nobody));
    let ctx = env.app.ctx(Db::hold(&env.db));
    let pack = call_json(
        &ctx,
        "context_pack",
        json!({
            "target": "PIN-R0-net-node:src/script/p2mr.cpp",
            "question": "zymurgy witness budget",
            "per_section": 5
        }),
    );
    assert_eq!(pack["anchors"][0], "COD-direct-p2mr");
    assert_eq!(pack["prior_findings"]["items"][0]["id"], "FND-000101");
}

#[test]
fn duplicate_check_excludes_self_task_and_subject_and_accepts_long_titles() {
    let tmp = Temp::new();
    content_tree(&tmp.0, None);
    let long_title = format!("Graveyard verification of {}", "alpha ".repeat(65));
    assert!(long_title.len() > 350 && long_title.len() < 2000);

    write_file(
        &tmp.0,
        "leads/LEAD-000055.md",
        "---\nid: LEAD-000055\ntype: lead\ntitle: Verify Merkle leaf domain separation under counter wrap\nsummary: Lead summary.\nauthors: [2]\ncreated: \"2026-12-05\"\nupdated: \"2026-12-05\"\nlicense: MIT\nstate: open\nsuggested_kind: lead-research\nhypothesis: Domain separation holds.\ntargets: [SPC-state]\n---\n",
    );
    write_file(
        &tmp.0,
        "tasks/TASK-000055.md",
        "---\nid: TASK-000055\ntype: task\ntitle: Verify Merkle leaf domain separation under counter wrap\nsummary: Task summary.\nauthors: [1]\ncreated: \"2026-12-06\"\nupdated: \"2026-12-06\"\nlicense: MIT\nkind: lead-research\nscope: Investigate LEAD-000055.\ntargets: [SPC-state]\nbaseline: R0\nskill_track: cryptography\nmin_tier: T1\nslots: 1\npriority: 5\npoints_basis: by-outcome\ndeliverable: PR\nsource: maintainer\ncreated_by_pr: \"#55\"\nsubject: LEAD-000055\n---\n",
    );

    let env = Env::with(&tmp.0, Box::new(Nobody));
    let ctx = env.app.ctx(Db::hold(&env.db));
    // Insert a lease row bound to TASK-000055 so `lease` lookup resolves TASK-000055 -> LEAD-000055.
    ctx.db
        .run(
            "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at) VALUES ('LSE-000055', 'TASK-000055', 1, 1, 'lead-research', '{}', '2026-12-15T00:00:00Z', '2026-12-15T00:00:00Z', '2026-12-16T00:00:00Z', '2026-12-16T00:00:00Z', 'active', '2026-12-15T00:00:00Z')",
            [],
        )
        .unwrap();

    // Without task/lease: matches TASK-000055 and LEAD-000055 -> duplicate: true.
    let raw = call_json(
        &ctx,
        "duplicate_check",
        json!({ "title": "Verify Merkle leaf domain separation under counter wrap" }),
    );
    assert_eq!(raw["duplicate"], true);

    // With task: excludes TASK-000055 and its subject LEAD-000055 -> duplicate: false, annotated self_match: true.
    let by_task = call_json(
        &ctx,
        "duplicate_check",
        json!({ "title": "Verify Merkle leaf domain separation under counter wrap", "task": "TASK-000055" }),
    );
    assert_eq!(by_task["duplicate"], false);
    assert!(by_task["nearest"].as_array().unwrap().iter().any(|n| n["id"] == "TASK-000055" && n["self_match"] == true));
    assert!(by_task["nearest"].as_array().unwrap().iter().any(|n| n["id"] == "LEAD-000055" && n["self_match"] == true));

    // With lease: same exclusion.
    let by_lease = call_json(
        &ctx,
        "duplicate_check",
        json!({ "title": "Verify Merkle leaf domain separation under counter wrap", "lease": "LSE-000055" }),
    );
    assert_eq!(by_lease["duplicate"], false);

    // 350+ char title accepted (#186518).
    let long_res = call_json(&ctx, "duplicate_check", json!({ "title": long_title }));
    assert_eq!(long_res["duplicate"], false);
}

#[test]
fn search_uses_idf_minimum_term_matching_and_exact_record_id_matching() {
    let tmp = Temp::new();
    content_tree(&tmp.0, None);
    for i in 1..=6 {
        write_file(
            &tmp.0,
            &format!("graveyard/GRV-{i:06}.md"),
            &format!(
                "---\nid: GRV-{i:06}\ntype: graveyard\nkind: null-result\ntitle: Generic counter verification number {i}\nsummary: Standard counter check across the protocol.\nauthors: [1]\ncreated: \"2026-12-0{i}\"\nupdated: \"2026-12-0{i}\"\nlicense: MIT\nbaseline: R0\nsubject: SPC-state\nreason_code: claim-survived\nwhat_was_tried: Checked counter.\nwhere_it_broke: Held.\n---\n"
            ),
        );
    }
    write_file(
        &tmp.0,
        "graveyard/GRV-000099.md",
        "---\nid: GRV-000099\ntype: graveyard\nkind: null-result\ntitle: Generic counter and quasar entanglement invariant\nsummary: Rare quasar check with counter.\nauthors: [1]\ncreated: \"2026-12-10\"\nupdated: \"2026-12-10\"\nlicense: MIT\nbaseline: R0\nsubject: SPC-state\nreason_code: claim-survived\nwhat_was_tried: Checked quasar.\nwhere_it_broke: Held.\nfollow_ups:\n  - title: Check quasar boundary\n    question: Does quasar hold?\n    why: Precision.\n    targets: [SPC-state]\n---\n",
    );

    let env = Env::with(&tmp.0, Box::new(Nobody));
    let ctx = env.app.ctx(Db::hold(&env.db));

    // Multi-term query with stopword + common term + rare term: strict conjunctive match returns only GRV-000099!
    let multi = call_json(&ctx, "search", json!({ "query": "the counter quasar" }));
    assert_eq!(multi["total"], 1);
    assert_eq!(multi["results"][0]["id"], "GRV-000099");

    // Exact record-ID query for LEAD-auto-* does NOT split on hyphens ("lead", "auto", "grv") and inflate total.
    let lead_id = call_json(&ctx, "search", json!({ "query": "LEAD-auto-GRV-000099-1" }));
    assert_eq!(lead_id["total"], 1);
    assert_eq!(lead_id["results"][0]["id"], "LEAD-auto-GRV-000099-1");

    // Non-existent GRV-* ID returns 0 instead of matching every record with "grv".
    let missing_id = call_json(&ctx, "search", json!({ "query": "GRV-999999" }));
    assert_eq!(missing_id["total"], 0);
}

#[test]
fn context_pack_compact_budget_and_topic_relevance_and_partial_reasons() {
    let tmp = Temp::new();
    content_tree(&tmp.0, None);
    write_file(
        &tmp.0,
        "graph/spec/SPC-alpha.md",
        "---\nid: SPC-alpha\ntype: spec-section\ntitle: Alpha specification\nsummary: Alpha details.\nauthors: [1]\ncreated: \"2026-12-01\"\nupdated: \"2026-12-01\"\nlicense: MIT\nbaseline: R0\n---\n",
    );
    write_file(
        &tmp.0,
        "graph/spec/SPC-beta.md",
        "---\nid: SPC-beta\ntype: spec-section\ntitle: Beta specification\nsummary: Beta details.\nauthors: [1]\ncreated: \"2026-12-01\"\nupdated: \"2026-12-01\"\nlicense: MIT\nbaseline: R0\n---\n",
    );
    // Create enough findings with large summaries on SPC-alpha to exceed the 48 KB compact budget.
    let big_summary = "Detailed alpha analysis paragraph. ".repeat(150);
    for i in 1..=14 {
        write_file(
            &tmp.0,
            &format!("findings/FND-{i:06}/finding.md"),
            &format!(
                "---\nid: FND-{i:06}\ntype: finding\ntitle: Alpha finding {i}\nsummary: \"{big_summary}\"\nauthors: [2]\ncreated: \"2026-12-10\"\nupdated: \"2026-12-10\"\nlicense: MIT\nfinding_type: math\nclaim: Claim {i}.\ntargets: [SPC-alpha]\nbaseline: R0\nclaimed_severity: medium\nseverity_argument: Medium.\nassumptions: [none]\nevidence: evidence/poc.txt\nfinder_confidence: 0.8\nprior_art: None.\ntask: TASK-000001\nlease: LSE-{i:06}\n---\nBody {i}.\n"
            ),
        );
    }

    let env = Env::with(&tmp.0, Box::new(Nobody));
    let ctx = env.app.ctx(Db::hold(&env.db));

    let compact_text = call_tool(
        &ctx,
        "context_pack",
        Some(&json!({ "target": "SPC-alpha", "per_section": 14, "compact": true })),
        &ToolCaller::default(),
    )
    .unwrap();
    assert!(compact_text.len() <= 48_500, "compact payload was {} bytes", compact_text.len());
    let pack: Value = serde_json::from_str(&compact_text).unwrap();
    assert_eq!(pack["availability"], "partial");
    assert_eq!(pack["budget_trimmed"], true);
    let reasons: Vec<&str> = pack["partial_reasons"].as_array().unwrap().iter().filter_map(Value::as_str).collect();
    assert!(reasons.contains(&"compact_budget_trimmed"));
    assert!(reasons.contains(&"section:prior_findings"));
    assert!(pack["prior_findings"]["omitted"].as_u64().unwrap() > 0);

    // topic_synthesis emits structured partial_reasons when per_section caps findings.
    let syn = call_json(&ctx, "topic_synthesis", json!({ "target": "SPC-alpha", "per_section": 2 }));
    assert_eq!(syn["availability"], "partial");
    let syn_reasons: Vec<&str> = syn["partial_reasons"].as_array().unwrap().iter().filter_map(Value::as_str).collect();
    assert!(syn_reasons.contains(&"section:what_breaks"));
}

#[test]
fn graph_neighbors_truncates_cleanly_at_byte_budget_instead_of_too_large_error() {
    let tmp = Temp::new();
    content_tree(&tmp.0, None);
    write_file(
        &tmp.0,
        "graph/spec/SPC-hub.md",
        "---\nid: SPC-hub\ntype: spec-section\ntitle: Central hub\nsummary: Hub node.\nauthors: [1]\ncreated: \"2026-12-01\"\nupdated: \"2026-12-01\"\nlicense: MIT\nbaseline: R0\n---\n",
    );
    // 80 neighbors with ~3.5 KB summaries each -> >280 KB total (> MAX_RESULT_BYTES = 200_000).
    let huge_summary = "Neighbor node summary text for byte budget truncation testing. ".repeat(55);
    for i in 1..=80 {
        write_file(
            &tmp.0,
            &format!("graph/concepts/CON-nb-{i:03}.md"),
            &format!(
                "---\nid: CON-nb-{i:03}\ntype: concept\ntitle: Neighbor {i}\nsummary: \"{huge_summary}\"\nauthors: [1]\ncreated: \"2026-12-01\"\nupdated: \"2026-12-01\"\nlicense: MIT\nbaseline: R0\nlinks: [{{ type: about, target: SPC-hub }}]\n---\n"
            ),
        );
    }

    let env = Env::with(&tmp.0, Box::new(Nobody));
    let ctx = env.app.ctx(Db::hold(&env.db));
    let text = call_tool(&ctx, "graph_neighbors", Some(&json!({ "id": "SPC-hub", "depth": 1, "max_nodes": 100 })), &ToolCaller::default()).unwrap();
    assert!(text.len() <= MAX_RESULT_BYTES);
    let out: Value = serde_json::from_str(&text).unwrap();
    assert_eq!(out["truncated"], true);
    assert_eq!(out["max_bytes"], MAX_RESULT_BYTES);
    assert_eq!(out["nodes"][0]["id"], "SPC-hub");
    let total = out["total_nodes"].as_u64().unwrap();
    let returned = out["returned_nodes"].as_u64().unwrap();
    let omitted = out["omitted_nodes"].as_u64().unwrap();
    assert_eq!(total, 81);
    assert!(returned >= 1 && returned < total);
    assert_eq!(returned + omitted, total);
    let kept: std::collections::HashSet<&str> = out["nodes"].as_array().unwrap().iter().filter_map(|n| n["id"].as_str()).collect();
    for e in out["edges"].as_array().unwrap() {
        assert!(kept.contains(e["from"].as_str().unwrap()));
        assert!(kept.contains(e["to"].as_str().unwrap()));
    }
}

#[test]
fn graveyard_state_is_unified_across_get_lineage_tree_and_topic_synthesis() {
    let tmp = Temp::new();
    content_tree(&tmp.0, None);
    write_file(
        &tmp.0,
        "graveyard/GRV-000201.md",
        "---\nid: GRV-000201\ntype: graveyard\nkind: null-result\ntitle: Promoted null result\nsummary: Later overturned by FND-000001.\nauthors: [2]\ncreated: \"2026-12-05\"\nupdated: \"2026-12-05\"\nlicense: MIT\nbaseline: R0\nsubject: SPC-state\nreason_code: claim-survived\nwhat_was_tried: Checked.\nwhere_it_broke: Held.\npromoted_to_finding: FND-000001\n---\n",
    );
    write_file(
        &tmp.0,
        "graveyard/GRV-000202.md",
        "---\nid: GRV-000202\ntype: graveyard\nkind: null-result\ntitle: Disputed null result\nsummary: Has an invalid review.\nauthors: [2]\ncreated: \"2026-12-06\"\nupdated: \"2026-12-06\"\nlicense: MIT\nbaseline: R0\nsubject: SPC-state\nreason_code: claim-survived\nwhat_was_tried: Checked.\nwhere_it_broke: Held.\n---\n",
    );
    write_file(
        &tmp.0,
        "reviews/REV-000202.md",
        "---\nid: REV-000202\ntype: review\ntitle: Refute GRV-000202\nsummary: Invalid check.\nauthors: [1]\ncreated: \"2026-12-07\"\nupdated: \"2026-12-07\"\nlicense: MIT\nsubject: GRV-000202\nreview_round: 1\nverdict: invalid\nreproduction: not-reproduced\nlinks: [{ type: reviews, target: GRV-000202 }]\n---\n",
    );

    let env = Env::with(&tmp.0, Box::new(Nobody));
    let ctx = env.app.ctx(Db::hold(&env.db));

    let g1 = call_json(&ctx, "get", json!({ "id": "GRV-000201" }));
    assert_eq!(g1["state"], "superseded-by-finding");
    assert_eq!(g1["facts"]["graveyard_kind"], "null-result");
    let lt1 = call_json(&ctx, "lineage_tree", json!({ "id": "GRV-000201" }));
    assert_eq!(lt1["state"], "superseded-by-finding");
    assert_eq!(lt1["evidence_group"], "superseded");

    let g2 = call_json(&ctx, "get", json!({ "id": "GRV-000202" }));
    let lt2 = call_json(&ctx, "lineage_tree", json!({ "id": "GRV-000202" }));
    assert_eq!(g2["state"], lt2["state"]);
    assert_eq!(lt2["evidence_group"], "disputed");
}

#[test]
fn get_returns_approved_ask_questions_and_hides_pending_or_rejected_ones() {
    let api = Api::new();
    let maintainer = api.sign_in(1);
    let observer = api.sign_in(42);
    Db::hold(&api.env.db).run("UPDATE people SET tier = 'T0' WHERE id = 42", []).unwrap();

    // Maintainer question opens immediately (no queue).
    let (st, open_q) = api.ask(
        &maintainer,
        "POST",
        "/api/v1/questions",
        json!({
            "title": "Does backup restore preserve the FXMSS leaf counter?",
            "question": "When a signer restores from backup, is the leaf counter strictly monotonic across restarts?",
            "targets": ["SPC-state"]
        }),
    );
    assert_eq!(st, 200, "{open_q}");
    let open_id = open_q["question"]["id"].as_str().unwrap().to_owned();

    // T0 observer question goes to pending-review queue.
    let (st_q, queued_q) = api.ask(
        &observer,
        "POST",
        "/api/v1/questions",
        json!({
            "title": "Is WOTS+C checksum encoding big endian?",
            "question": "Check the byte order of the WOTS+C checksum digits in the reference implementation."
        }),
    );
    assert_eq!(st_q, 200, "{queued_q}");
    assert_eq!(queued_q["state"], "pending-review");
    let queued_id = queued_q["question"]["id"].as_str().unwrap().to_owned();

    {
        let ctx = api.env.app.ctx(Db::hold(&api.env.db));
        let got = call_json(&ctx, "get", json!({ "id": open_id }));
        assert_eq!(got["id"], open_id);
        assert_eq!(got["kind"], "question");
        assert_eq!(got["state"], "open");
        assert_eq!(got["title"]["_untrusted"], true);
        assert_eq!(got["question"]["_untrusted"], true);
        assert!(got["task"].as_str().unwrap().starts_with("TASK-"));
        assert_eq!(got["targets"], json!(["SPC-state"]));
        assert_eq!(got["incoming_total"], 0);

        // Pending-review question must NOT be returned by `get` (ADR 0041).
        let err = call_tool(&ctx, "get", Some(&json!({ "id": queued_id })), &ToolCaller::default()).unwrap_err();
        assert!(matches!(err, ToolError::InvalidParams(_)));
    }

    // Reject the queued question and confirm it remains hidden.
    let maint_browser = api.browser(1);
    let (st_rev, rev_body) = api.ask(
        &maint_browser,
        "POST",
        "/api/v1/admin/questions/review",
        json!({ "decisions": [{ "id": queued_id, "decision": "reject", "reason": "off-topic" }] }),
    );
    assert_eq!(st_rev, 200, "{rev_body}");
    let ctx = api.env.app.ctx(Db::hold(&api.env.db));
    let err_rej = call_tool(&ctx, "get", Some(&json!({ "id": queued_id })), &ToolCaller::default()).unwrap_err();
    assert!(matches!(err_rej, ToolError::InvalidParams(_)));
}

#[test]
fn validate_draft_runs_web_digest_and_web_topic_rules() {
    let env = Env::new();
    let ctx = env.app.ctx(Db::hold(&env.db));
    let repo = ctx.repo.as_deref().unwrap();
    let fnd = &repo.findings[0].finding;
    let fnd_sha = record_content_sha256(fnd);
    let inputs = vec![WebRecordInput {
        id: "FND-000001".into(),
        sha256: fnd_sha.clone(),
        state: "in-review".into(),
        severity: Some("medium".into()),
    }];
    let root = compute_inputs_merkle_root(&inputs);

    // Bad web-topic: missing "## What holds", uncited bullet, undeclared citation [FND-999999].
    let bad_topic = format!(
        "---\nid: TOP-core-protocol-test\ntype: web-topic\ntitle: Test topic\nsummary: Topic summary.\nauthors: [1]\ncreated: \"2026-12-15\"\nupdated: \"2026-12-15\"\nlicense: MIT\nstratum: core-protocol\ntargets: [SPC-state]\nthemes: [state]\ninputs_merkle_root: \"{root}\"\nrecords:\n  - {{ id: FND-000001, sha256: \"{fnd_sha}\", state: in-review, severity: medium }}\n---\n## What breaks\n- Claim without any bracketed finding citation.\n- Hallucinated finding [FND-999999].\n"
    );
    let res = call_json(
        &ctx,
        "validate_draft",
        json!({ "path": "web/topics/TOP-core-protocol-test.md", "content": bad_topic }),
    );
    assert_eq!(res["ok"], false);
    let rules: Vec<&str> = res["issues"].as_array().unwrap().iter().filter_map(|i| i["rule"].as_str()).collect();
    assert!(rules.contains(&"web.missing-section"));
    assert!(rules.contains(&"web.uncited-claim"));
    assert!(rules.contains(&"web.undeclared-citation"));

    // Clean web-topic passes all web.* error rules.
    let good_topic = format!(
        "---\nid: TOP-core-protocol-test\ntype: web-topic\ntitle: Test topic\nsummary: Topic summary.\nauthors: [1]\ncreated: \"2026-12-15\"\nupdated: \"2026-12-15\"\nlicense: MIT\nstratum: core-protocol\ntargets: [SPC-state]\nthemes: [state]\ninputs_merkle_root: \"{root}\"\nrecords:\n  - {{ id: FND-000001, sha256: \"{fnd_sha}\", state: in-review, severity: medium }}\n---\n## What breaks\n- Counter rollback issue [FND-000001].\n\n## What holds\n- None.\n"
    );
    let res_ok = call_json(
        &ctx,
        "validate_draft",
        json!({ "path": "web/topics/TOP-core-protocol-test.md", "content": good_topic }),
    );
    let web_errors: Vec<&Value> = res_ok["issues"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|i| i["level"] == "error" && i["rule"].as_str().is_some_and(|r| r.starts_with("web.")))
        .collect();
    assert!(web_errors.is_empty(), "unexpected web errors: {web_errors:?}");
}
