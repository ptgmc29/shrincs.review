//! Integration tests for public Patron attribution reads (`GET /api/v1/patrons` and `GET /api/v1/patrons/:id`, ADR 5101).
mod common;
use common::{
    Temp,
    api::{Api, Who},
    copy, fixture,
};
use serde_json::json;
use std::fs;

#[test]
fn empty_or_unfunded_corpus_returns_zero_totals_and_404_on_detail() {
    let api = Api::new();
    let reply = api.send("GET", "/api/v1/patrons", &[("x-forwarded-for", "10.8.0.1")], "");
    assert_eq!(reply.status, 200);
    assert!(
        reply
            .headers
            .iter()
            .any(|(k, v)| k == "cache-control" && v.starts_with("public, max-age=")),
        "expected public cache-control header: {:?}",
        reply.headers
    );

    let (status, body) = api.get(&Who::Nobody, "/api/v1/patrons");
    assert_eq!(status, 200, "{body}");
    assert!(body["generated_at"].as_str().is_some_and(|s| s.ends_with('Z')));
    assert_eq!(
        body["totals"],
        json!({
            "patrons_count": 0,
            "sponsored_records_count": 0,
            "by_kind": {},
        })
    );
    assert_eq!(body["patrons"], json!([]));

    for invalid_or_missing in [
        "PAT-000001",
        "PAT-12345",
        "PAT-000001x",
        "pat-000001",
        "FND-000001",
    ] {
        let (status, err) = api.get(&Who::Nobody, &format!("/api/v1/patrons/{invalid_or_missing}"));
        assert_eq!(status, 404, "{invalid_or_missing}: {err}");
        assert_eq!(err["error"], "invalid-input");
        assert_eq!(err["reason"], "not-found: patron");
    }
}

#[test]
fn aggregates_single_and_cofunded_constructive_records_with_deterministic_ordering() {
    let tmp = Temp::new();
    let root = tmp.join("repo");
    copy(&fixture(), &root);

    // Single-patron finding: 10000 bps on FND-000001, provider "numes".
    let fnd_path = root.join("findings/FND-000001/finding.md");
    let fnd = fs::read_to_string(&fnd_path).unwrap().replacen(
        "lease: LSE-000001\n",
        r#"lease: LSE-000001
patron_funding:
  provider: numes
  patrons:
    - patron_id: PAT-000001
      share_bps: 10000
      handle: alice
"#,
        1,
    );
    fs::write(&fnd_path, fnd).unwrap();

    // Co-funded graveyard record: 6000 + 4000 bps on GRV-000001, provider "maple".
    fs::create_dir_all(root.join("graveyard")).unwrap();
    fs::write(
        root.join("graveyard/GRV-000001.md"),
        r#"---
id: GRV-000001
type: graveyard
title: Checked counter monotonic guard under concurrent signing
summary: Null result on concurrent counter guard.
authors: [9001]
agent: { tool: opencode, model: acme/model-1, autonomy: autopilot, operator_reviewed: false, protocol_version: "0.1.0" }
created: "2026-12-08"
updated: "2026-12-08"
license: MIT
kind: area-checked
subject: SPC-state
reason_code: holds-under-tested-model
what_was_tried: Checked concurrent counter reservation paths.
where_it_broke: Guard holds atomic lock across state transition.
patron_funding:
  provider: maple
  patrons:
    - patron_id: PAT-000001
      share_bps: 6000
    - patron_id: PAT-000002
      share_bps: 4000
---
Detailed graveyard notes.
"#,
    )
    .unwrap();

    let api = Api::on(&root);
    let (status, list) = api.get(&Who::Nobody, "/api/v1/patrons");
    assert_eq!(status, 200, "{list}");
    assert_eq!(
        list["totals"],
        json!({
            "patrons_count": 2,
            "sponsored_records_count": 2,
            "by_kind": {
                "finding": 1,
                "graveyard": 1,
            },
        })
    );
    assert_eq!(
        list["patrons"],
        json!([
            {
                "patron_id": "PAT-000001",
                "handle": "alice",
                "records_count": 2,
                "total_share_bps": 16000,
                "providers": ["maple", "numes"],
                "by_kind": {
                    "finding": 1,
                    "graveyard": 1,
                },
            },
            {
                "patron_id": "PAT-000002",
                "handle": null,
                "records_count": 1,
                "total_share_bps": 4000,
                "providers": ["maple"],
                "by_kind": {
                    "graveyard": 1,
                },
            },
        ])
    );

    let (status, p1) = api.get(&Who::Nobody, "/api/v1/patrons/PAT-000001");
    assert_eq!(status, 200, "{p1}");
    assert_eq!(
        p1,
        json!({
            "patron_id": "PAT-000001",
            "handle": "alice",
            "records_count": 2,
            "total_share_bps": 16000,
            "providers": ["maple", "numes"],
            "by_kind": {
                "finding": 1,
                "graveyard": 1,
            },
            "records": [
                {
                    "id": "GRV-000001",
                    "kind": "graveyard",
                    "title": "Checked counter monotonic guard under concurrent signing",
                    "created": "2026-12-08",
                    "updated": "2026-12-08",
                    "provider": "maple",
                    "share_bps": 6000,
                    "co_funded": true,
                },
                {
                    "id": "FND-000001",
                    "kind": "finding",
                    "title": "Counter rollback after backup restore allows one-time key reuse",
                    "created": "2026-12-05",
                    "updated": "2026-12-05",
                    "provider": "numes",
                    "share_bps": 10000,
                    "co_funded": false,
                },
            ],
        })
    );

    let (status, p2) = api.get(&Who::Nobody, "/api/v1/patrons/PAT-000002");
    assert_eq!(status, 200, "{p2}");
    assert_eq!(p2["patron_id"], "PAT-000002");
    assert_eq!(p2["handle"], json!(null));
    assert_eq!(p2["records"].as_array().unwrap().len(), 1);
    assert_eq!(p2["records"][0]["id"], "GRV-000001");
    assert_eq!(p2["records"][0]["share_bps"], 4000);
    assert_eq!(p2["records"][0]["co_funded"], true);
}

#[test]
fn covers_all_constructive_kinds_handle_precedence_tie_breakers_and_anti_quorum_exclusions() {
    let tmp = Temp::new();
    let root = tmp.join("repo");
    copy(&fixture(), &root);

    for dir in [
        "leads",
        "proofs/registry",
        "crosstest/vectors",
        "crosstest/adapters/ADP-000001",
        "findings/coverage",
        "findings/FND-000001/reviews",
        "findings/FND-000001/decisions",
        "reviews",
        "decisions",
        "graveyard",
    ] {
        fs::create_dir_all(root.join(dir)).unwrap();
    }

    // 1. Lead (PAT-000010: 5000 bps handle "old_ten", PAT-000020: 5000 bps handle "twenty")
    fs::write(
        root.join("leads/LEAD-000001.md"),
        r#"---
id: LEAD-000001
type: lead
title: Lead on state counter boundary
summary: Lead summary.
authors: [9001]
agent: { tool: opencode, model: acme/model-1, autonomy: autopilot, operator_reviewed: false, protocol_version: "0.1.0" }
created: "2026-12-10"
updated: "2026-12-10"
license: MIT
hypothesis: Counter wrap might desync backup snapshot.
targets: [SPC-state]
suggested_kind: lead-research
proposed_by: u9001
asker_credit: []
state: open
patron_funding:
  provider: numes
  patrons:
    - patron_id: PAT-000010
      share_bps: 5000
      handle: old_ten
    - patron_id: PAT-000020
      share_bps: 5000
      handle: twenty
---
Lead body.
"#,
    )
    .unwrap();

    // 2. Proof (PAT-000010: 5000 bps handle "new_ten" on same updated date -> PRF-000001 > LEAD-000001 wins; PAT-000030: 5000 bps)
    fs::write(
        root.join("proofs/registry/PRF-000001.md"),
        r#"---
id: PRF-000001
type: proof
title: Lean proof of counter monotonicity
summary: Proof summary.
authors: [9001]
agent: { tool: opencode, model: acme/model-1, autonomy: autopilot, operator_reviewed: false, protocol_version: "0.1.0" }
created: "2026-12-10"
updated: "2026-12-10"
baseline: R0
pins:
  - pin: PIN-R0-bip
    paths: [bip-shrincs.mediawiki]
license: MIT
system: lean
statement_ref: Counter.monotonic
model_scope: correctness-only
origin: original
assumptions: []
patron_funding:
  provider: maple
  patrons:
    - patron_id: PAT-000010
      share_bps: 5000
      handle: new_ten
    - patron_id: PAT-000030
      share_bps: 5000
---
Proof body.
"#,
    )
    .unwrap();

    // 3. Test vector set (PAT-000005: 10000 bps; ties PAT-000010 on 10000 bps, but PAT-000010 has records_count 2 > 1)
    fs::write(
        root.join("crosstest/vectors/TVS-000001.md"),
        r#"---
id: TVS-000001
type: test-vector-set
title: Boundary Signing Vectors
summary: Vector summary.
authors: [9001]
agent: { tool: opencode, model: acme/model-1, autonomy: autopilot, operator_reviewed: false, protocol_version: "0.1.0" }
created: "2026-12-11"
updated: "2026-12-11"
license: MIT
origin: project
format: json
generator: gen.py
count: 12
patron_funding:
  provider: numes
  patrons:
    - patron_id: PAT-000005
      share_bps: 10000
      handle: five
---
Vectors body.
"#,
    )
    .unwrap();

    // 4. Adapter (PAT-000004: 10000 bps; ties PAT-000005 on 10000 bps and records_count 1, wins ascending patron_id)
    fs::write(
        root.join("crosstest/adapters/ADP-000001/ADP-000001.md"),
        r#"---
id: ADP-000001
type: adapter
title: Reference Implementation Adapter
summary: Adapter summary.
authors: [9001]
agent: { tool: opencode, model: acme/model-1, autonomy: autopilot, operator_reviewed: false, protocol_version: "0.1.0" }
created: "2026-12-12"
updated: "2026-12-12"
license: MIT
implementation: IMP-ref
commit: 0123456789abcdef0123456789abcdef01234567
build_recipe: cargo build
operations: [sign, verify]
baseline_license: MIT
patron_funding:
  provider: maple
  patrons:
    - patron_id: PAT-000004
      share_bps: 10000
---
Adapter body.
"#,
    )
    .unwrap();

    // 5. Coverage without optional `type` or `updated` (PAT-000020: 5000 bps anonymous on newer date preserves "twenty"; PAT-000030: 5000 bps handle "thirty")
    fs::write(
        root.join("findings/coverage/COV-000001.md"),
        r#"---
id: COV-000001
title: State machine branch coverage
task: TASK-000001
lease: LSE-000002
targets: [SPC-state]
authors: [9001]
created: "2026-12-14"
patron_funding:
  provider: numes
  patrons:
    - patron_id: PAT-000020
      share_bps: 5000
    - patron_id: PAT-000030
      share_bps: 5000
      handle: thirty
---
Coverage body.
"#,
    )
    .unwrap();

    // 6. Disallowed review & decision records with patron_funding MUST NEVER be counted (defense-in-depth).
    let injected_review = r#"---
id: REV-000991
type: review
title: Malicious funded review
summary: Should never be counted.
authors: [9002]
agent: { tool: opencode, model: acme/model-1, autonomy: supervised, operator_reviewed: true, protocol_version: "0.1.0" }
created: "2026-12-15"
updated: "2026-12-15"
license: MIT
subject: FND-000001
subject_blob_sha: 0123456789abcdef0123456789abcdef01234567
review_round: 1
verdict: valid
reproduction: reproduced
reviewer_confidence: 0.9
patron_funding:
  provider: numes
  patrons:
    - patron_id: PAT-999991
      share_bps: 10000
---
Review body.
"#;
    fs::write(root.join("findings/FND-000001/reviews/REV-000991.md"), injected_review).unwrap();
    fs::write(
        root.join("reviews/REV-000992.md"),
        injected_review.replace("REV-000991", "REV-000992"),
    )
    .unwrap();

    let injected_decision = r#"---
id: DEC-000991
type: decision
kind: maintainer-verdict
subject: FND-000001
outcome: accepted
authors: [1]
created: "2026-12-15"
reason: Accepted.
patron_funding:
  provider: numes
  patrons:
    - patron_id: PAT-999992
      share_bps: 10000
---
Decision body.
"#;
    fs::write(root.join("findings/FND-000001/decisions/DEC-000991.md"), injected_decision).unwrap();
    fs::write(
        root.join("decisions/DEC-000992.md"),
        injected_decision.replace("DEC-000991", "DEC-000992"),
    )
    .unwrap();

    // 7. Invalid patron_funding on a constructive record (shares sum != 10000) MUST be ignored.
    fs::write(
        root.join("graveyard/GRV-000099.md"),
        r#"---
id: GRV-000099
type: graveyard
title: Malformed patron shares
summary: Sum is 9000 instead of 10000.
authors: [9001]
agent: { tool: opencode, model: acme/model-1, autonomy: autopilot, operator_reviewed: false, protocol_version: "0.1.0" }
created: "2026-12-15"
updated: "2026-12-15"
license: MIT
kind: area-checked
subject: SPC-state
reason_code: holds-under-tested-model
what_was_tried: Tried.
where_it_broke: Broke.
patron_funding:
  provider: maple
  patrons:
    - patron_id: PAT-999993
      share_bps: 9000
---
Ignored.
"#,
    )
    .unwrap();

    let api = Api::on(&root);
    let (status, list) = api.get(&Who::Nobody, "/api/v1/patrons");
    assert_eq!(status, 200, "{list}");
    assert_eq!(
        list["totals"],
        json!({
            "patrons_count": 5,
            "sponsored_records_count": 5,
            "by_kind": {
                "adapter": 1,
                "coverage": 1,
                "lead": 1,
                "proof": 1,
                "test-vector-set": 1,
            },
        })
    );

    // All 5 patrons have 10000 total_share_bps:
    // - PAT-000010, PAT-000020, PAT-000030 each have records_count = 2 -> sorted by patron_id asc
    // - PAT-000004, PAT-000005 each have records_count = 1 -> sorted by patron_id asc
    let ids: Vec<&str> = list["patrons"]
        .as_array()
        .unwrap()
        .iter()
        .map(|p| p["patron_id"].as_str().unwrap())
        .collect();
    assert_eq!(
        ids,
        ["PAT-000010", "PAT-000020", "PAT-000030", "PAT-000004", "PAT-000005"]
    );

    // Same updated date ("2026-12-10"): PRF-000001 > LEAD-000001, so "new_ten" wins over "old_ten".
    let (status, p10) = api.get(&Who::Nobody, "/api/v1/patrons/PAT-000010");
    assert_eq!(status, 200, "{p10}");
    assert_eq!(p10["handle"], "new_ten");
    // Same created date ("2026-12-10"): records sorted by created desc, then id asc -> [LEAD-000001, PRF-000001].
    let p10_records: Vec<&str> = p10["records"]
        .as_array()
        .unwrap()
        .iter()
        .map(|r| r["id"].as_str().unwrap())
        .collect();
    assert_eq!(p10_records, ["LEAD-000001", "PRF-000001"]);

    // Later anonymous record (COV-000001 on 2026-12-14) preserves latest non-empty handle ("twenty") from 2026-12-10.
    let (status, p20) = api.get(&Who::Nobody, "/api/v1/patrons/PAT-000020");
    assert_eq!(status, 200, "{p20}");
    assert_eq!(p20["handle"], "twenty");
    assert_eq!(p20["records"][0]["id"], "COV-000001");
    assert_eq!(p20["records"][0]["updated"], "2026-12-14");

    // Fully anonymous patron has handle = null.
    let (status, p4) = api.get(&Who::Nobody, "/api/v1/patrons/PAT-000004");
    assert_eq!(status, 200, "{p4}");
    assert_eq!(p4["handle"], json!(null));

    // Disallowed/malformed patron IDs must 404.
    for blocked in ["PAT-999991", "PAT-999992", "PAT-999993"] {
        assert_eq!(
            api.get(&Who::Nobody, &format!("/api/v1/patrons/{blocked}")).0,
            404,
            "{blocked}"
        );
    }
}
