//! Regression tests for lease grace/submission recovery, merged-PR webhook/backfill,
//! lease contract/heartbeat/notes/ID-reservation/onboarding invariants, and community
//! pagination & non-sourcing question deduplication.
use serde_json::{Value, json};
use shrincs_api::{
    auth::{SessionOptions, create_session},
    bugreport::seconds_until_utc_day_reset,
    checker::{
        loader::{load_governance, load_policy},
        model::{RecordFile, RepoContent},
    },
    context::{ApiConfig, ApiSecrets, App, CallError, Content, DiskLoader, Flags, Host, Outbound},
    db::{Db, Shared, open_db, params},
    http_boundary::RawRequest,
    internal::release_fulfilled_leases_for_closed_prs,
    leases::{
        EXP_ID_RESERVATIONS_PER_DAY, MAX_CLOSED_PR_REPLACEMENTS, TASK_ID_RESERVATIONS_PER_DAY,
        UNVERIFIED_SUBMISSIONS_CAP, heartbeat, in_no_progress_grace, lease_row, link_submission,
        other_answer_warning, post_note, reserve_ids, work_packet,
    },
    onboarding::{exception_issue_url, standing},
    ops::{handle_event, me, verify_lease},
    people::person_row,
    questions::ask_question,
    tasks::task_row,
    util::{Category, DAY, Error, HOUR, MIN, Ms, Object, iso},
};
use std::{
    path::Path,
    sync::{
        Arc,
        atomic::{AtomicI64, AtomicU64, Ordering},
    },
};

const BASE_NOW: Ms = 1_797_300_000_000; // 2026-12-15T02:00:00.000Z

struct TestClock {
    now: Arc<AtomicI64>,
    nonce: AtomicU64,
}

impl Host for TestClock {
    fn now(&self) -> Ms {
        self.now.load(Ordering::Relaxed)
    }
    fn random(&self) -> f64 {
        0.0
    }
    fn random_bytes(&self, n: usize) -> Vec<u8> {
        let seq = self.nonce.fetch_add(1, Ordering::Relaxed).to_le_bytes();
        (0..n).map(|i| seq[i % 8].wrapping_add(i as u8)).collect()
    }
}

struct NoOutbound;

impl Outbound for NoOutbound {
    fn call(&self, _: &str, _: &str, _: &[Value]) -> Result<Value, CallError> {
        Err(CallError::NotPorted("outbound"))
    }
}

struct PullStub(Value);

impl Outbound for PullStub {
    fn call(&self, dep: &str, function: &str, _: &[Value]) -> Result<Value, CallError> {
        assert_eq!((dep, function), ("pullReader", "pull"));
        Ok(self.0.clone())
    }
}

fn repo_root() -> &'static Path {
    Path::new(env!("CARGO_MANIFEST_DIR")).parent().expect("workspace root")
}

fn make_app(
    clock: Arc<AtomicI64>,
    outbound: Box<dyn Outbound>,
    flags: Flags,
    repo: Option<RepoContent>,
) -> (Arc<App>, Shared) {
    let root = repo_root();
    let policy = load_policy(root).expect("load policy");
    let governance = load_governance(root).expect("load governance");
    let content = Content {
        policy: Arc::new(policy),
        governance: Arc::new(governance),
        repo: repo.map(Arc::new),
        repo_root: root.to_string_lossy().into_owned().into(),
    };
    let app = Arc::new(App::new(
        Box::new(TestClock { now: clock, nonce: AtomicU64::new(1) }),
        outbound,
        Box::new(DiskLoader),
        ApiConfig::default(),
        ApiSecrets::default(),
        flags,
        content,
    ));
    let db = open_db(None).expect("open in-memory db");
    (app, db)
}

fn obj(v: Value) -> Object {
    match v {
        Value::Object(o) => o,
        _ => panic!("expected JSON object"),
    }
}

fn http_call(
    app: &Arc<App>,
    db: &Shared,
    method: &str,
    path: &str,
    query: &str,
    headers: Vec<(String, String)>,
    body: Vec<u8>,
) -> (u16, Value, Vec<(String, String)>) {
    let matched = app.route(method, path);
    let raw = RawRequest {
        method: method.into(),
        path: path.into(),
        query: query.into(),
        headers,
        body,
    };
    let reply = app.run(matched, raw, Db::hold(db));
    let json: Value = serde_json::from_slice(&reply.body).unwrap_or(Value::Null);
    (reply.status, json, reply.headers)
}

fn seed_person(ctx: &shrincs_api::context::Ctx, id: i64, login: &str, tier: &str, created_at: &str) {
    let now = ctx.now_iso();
    ctx.db
        .run(
            "INSERT INTO people (id, login, created_at, tier, tier_inputs, capability, updated_at)
             VALUES (?, ?, ?, ?, '{}', '{}', ?)",
            params![id, login, created_at, tier, now],
        )
        .expect("insert person");
}

fn seed_task(ctx: &shrincs_api::context::Ctx, id: &str, kind: &str, base_state: &str) {
    let now = ctx.now_iso();
    ctx.db
        .run(
            "INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, targets, baseline, pins,
                skill_track, min_tier, tools, slots, badge_slots, priority, points_basis, deliverable,
                base_state, synthetic, available_at, imported_at)
             VALUES (?, ?, ?, 'Check conformance', 1, '[\"SPC-test\"]', 'R4', '[]',
                'general', 'T1', '[]', 1, 0, 50, '100', 'finding or graveyard',
                ?, 0, ?, ?)",
            params![id, kind, format!("Task {id}"), base_state, now, now],
        )
        .expect("insert task");
}

fn seed_lease(
    ctx: &shrincs_api::context::Ctx,
    id: &str,
    task: &str,
    holder: i64,
    kind: &str,
    state: &str,
    slot: i64,
) {
    let now = ctx.now();
    let issued = iso(now - 5 * MIN);
    let expires = iso(now + 55 * MIN);
    let hard = iso(now + 24 * HOUR);
    let agent = r#"{"tool":"test","model":"acme/model-1","autonomy":"supervised","operator_reviewed":true,"protocol_version":"0.3.11"}"#;
    ctx.db
        .run(
            "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at,
                expires_at, hard_deadline, state, last_checkpoint_at)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            params![id, task, slot, holder, kind, agent, issued, issued, expires, hard, state, issued],
        )
        .expect("insert lease");
}

// ---- Item 1: Bounded replacement-PR grace window on closed-unmerged PRs (#186410, #128527) ----

#[test]
fn closed_pr_unmerged_replacement_grace_is_bounded() {
    let clock = Arc::new(AtomicI64::new(BASE_NOW));
    let (app, db) = make_app(clock.clone(), Box::new(NoOutbound), Flags::default(), None);
    let ctx = app.ctx(Db::hold(&db));

    seed_person(&ctx, 1001, "alice", "T1", "2020-01-01T00:00:00.000Z");
    seed_task(&ctx, "TASK-000101", "lead-research", "open");
    seed_lease(&ctx, "LSE-000101", "TASK-000101", 1001, "lead-research", "active", 1);
    ctx.db
        .run(
            "INSERT INTO lease_ids (id, lease, prefix, person, at, preallocated) VALUES ('FND-000101', 'LSE-000101', 'FND', 1001, ?, 1)",
            [ctx.now_iso()],
        )
        .unwrap();

    // Original PR #101 fulfills the lease.
    let lease = lease_row(&ctx, "LSE-000101").unwrap().unwrap();
    let res = link_submission(
        &ctx,
        "u1001",
        &lease,
        &obj(json!({ "pr": 101, "closing": true, "finding_id": "FND-000101" })),
        "req-link-101",
    )
    .unwrap();
    assert_eq!(res["state"], "fulfilled");

    // 1st closed-unmerged PR release (e.g. gate naming auto-close).
    let released1 = release_fulfilled_leases_for_closed_prs(&ctx, Some(101), "req-close-101", "internal:webhook", clock.load(Ordering::Relaxed)).unwrap();
    assert_eq!(released1.len(), 1);
    let lease = lease_row(&ctx, "LSE-000101").unwrap().unwrap();
    assert_eq!(lease.state, "released");
    assert_eq!(lease.release_reason.as_deref(), Some("no-progress"));

    // Within grace_minutes: holder + reserved FND-000101 passes verify_lease; wrong holder/ID fails.
    clock.fetch_add(10 * MIN, Ordering::Relaxed);
    assert!(in_no_progress_grace(&ctx, &lease, clock.load(Ordering::Relaxed)).unwrap());
    let ok = verify_lease(&ctx, Some("LSE-000101"), Some("1001"), Some("FND-000101")).unwrap();
    assert_eq!(ok["valid"], true);
    assert_eq!(ok["in_grace"], true);
    let bad_holder = verify_lease(&ctx, Some("LSE-000101"), Some("9999"), Some("FND-000101")).unwrap();
    assert_eq!(bad_holder["valid"], false);
    assert_eq!(bad_holder["reason"], "holder-mismatch");
    let bad_fnd = verify_lease(&ctx, Some("LSE-000101"), Some("1001"), Some("FND-999999")).unwrap();
    assert_eq!(bad_fnd["valid"], false);
    assert_eq!(bad_fnd["reason"], "finding-id-not-reserved");

    // Re-linking the closed PR #101 itself is rejected.
    let err_closed = link_submission(
        &ctx,
        "u1001",
        &lease,
        &obj(json!({ "pr": 101, "closing": true, "finding_id": "FND-000101" })),
        "req-relink-101",
    )
    .unwrap_err();
    assert!(matches!(err_closed, Error::Api(ref e) if e.reason.as_deref() == Some("pr-closed")));

    // Replacement PR #102 succeeds during grace window #1.
    let rep1 = link_submission(
        &ctx,
        "u1001",
        &lease,
        &obj(json!({ "pr": 102, "closing": true, "finding_id": "FND-000101" })),
        "req-link-102",
    )
    .unwrap();
    assert_eq!(rep1["state"], "fulfilled");

    // 2nd closed-unmerged PR release still receives bounded grace (count == MAX_CLOSED_PR_REPLACEMENTS == 2).
    assert_eq!(MAX_CLOSED_PR_REPLACEMENTS, 2);
    let released2 = release_fulfilled_leases_for_closed_prs(&ctx, Some(102), "req-close-102", "internal:webhook", clock.load(Ordering::Relaxed)).unwrap();
    assert_eq!(released2.len(), 1);
    let lease = lease_row(&ctx, "LSE-000101").unwrap().unwrap();
    assert!(in_no_progress_grace(&ctx, &lease, clock.load(Ordering::Relaxed)).unwrap());
    let rep2 = link_submission(
        &ctx,
        "u1001",
        &lease,
        &obj(json!({ "pr": 103, "closing": true, "finding_id": "FND-000101" })),
        "req-link-103",
    )
    .unwrap();
    assert_eq!(rep2["state"], "fulfilled");

    // 3rd closed-unmerged PR release exceeds the replacement cap -> no further grace.
    let released3 = release_fulfilled_leases_for_closed_prs(&ctx, Some(103), "req-close-103", "internal:webhook", clock.load(Ordering::Relaxed)).unwrap();
    assert_eq!(released3.len(), 1);
    let lease = lease_row(&ctx, "LSE-000101").unwrap().unwrap();
    assert!(!in_no_progress_grace(&ctx, &lease, clock.load(Ordering::Relaxed)).unwrap());
    let denied = verify_lease(&ctx, Some("LSE-000101"), Some("1001"), Some("FND-000101")).unwrap();
    assert_eq!(denied["valid"], false);
    assert_eq!(denied["in_grace"], false);
    assert_eq!(denied["reason"], "lease-released");
    let err_cap = link_submission(
        &ctx,
        "u1001",
        &lease,
        &obj(json!({ "pr": 104, "closing": true, "finding_id": "FND-000101" })),
        "req-link-104",
    )
    .unwrap_err();
    assert!(matches!(err_cap, Error::Api(ref e) if e.reason.as_deref() == Some("lease-released-outside-grace")));

    // Grace expires once `leases.grace_minutes` (60m) has elapsed even after 1 closed-unmerged release.
    seed_task(&ctx, "TASK-000102", "lead-research", "open");
    seed_lease(&ctx, "LSE-000102", "TASK-000102", 1001, "lead-research", "active", 1);
    let lease2 = lease_row(&ctx, "LSE-000102").unwrap().unwrap();
    link_submission(&ctx, "u1001", &lease2, &obj(json!({ "pr": 110, "closing": true })), "req-link-110").unwrap();
    release_fulfilled_leases_for_closed_prs(&ctx, Some(110), "req-close-110", "internal:webhook", clock.load(Ordering::Relaxed)).unwrap();
    let lease2 = lease_row(&ctx, "LSE-000102").unwrap().unwrap();
    assert!(!in_no_progress_grace(&ctx, &lease2, clock.load(Ordering::Relaxed) + 61 * MIN).unwrap());
}

// ---- Item 2A: backfill_pull accepts merged PRs and runs answer settlement (#133436, #132284) ----

#[test]
fn backfill_pull_accepts_merged_prs_and_settles_answer() {
    let clock = Arc::new(AtomicI64::new(BASE_NOW));
    let flags = Flags { pull_reader: true, ..Flags::default() };
    let (app, db) = make_app(
        clock,
        Box::new(PullStub(json!({ "state": "closed", "merged": true, "author_id": 42 }))),
        flags,
        None,
    );
    let token = {
        let ctx = app.ctx(Db::hold(&db));
        seed_person(&ctx, 42, "bob", "T1", "2020-01-01T00:00:00.000Z");
        // Fill UNVERIFIED_SUBMISSIONS_CAP unverified fulfilled leases so submit triggers backfill_pull.
        for i in 0..UNVERIFIED_SUBMISSIONS_CAP {
            let tid = format!("TASK-0002{i:02}");
            let lid = format!("LSE-0002{i:02}");
            seed_task(&ctx, &tid, "lead-research", "open");
            seed_lease(&ctx, &lid, &tid, 42, "lead-research", "fulfilled", 1);
            let pr = 2000 + i;
            ctx.db
                .run(
                    "INSERT INTO submissions (lease, pr, pr_url, claim_hash, receipt_time, closing, at)
                     VALUES (?, ?, ?, 'h', ?, 1, ?)",
                    params![lid, pr, format!("https://github.com/shrincsnet/shrincs.review/pull/{pr}"), ctx.now_iso(), ctx.now_iso()],
                )
                .unwrap();
        }
        seed_task(&ctx, "TASK-000299", "lead-research", "open");
        seed_lease(&ctx, "LSE-000299", "TASK-000299", 42, "lead-research", "active", 1);
        create_session(&ctx, 42, "contributor", "device", SessionOptions::default()).unwrap().access_token
    };

    let (status, body, _) = http_call(
        &app,
        &db,
        "POST",
        "/api/v1/leases/LSE-000299/submissions",
        "",
        vec![
            ("authorization".into(), format!("Bearer {token}")),
            ("idempotency-key".into(), "idem-merged-backfill".into()),
            ("content-type".into(), "application/json".into()),
        ],
        serde_json::to_vec(&json!({ "pr": 7777, "closing": true })).unwrap(),
    );
    assert_eq!(status, 200, "body={body}");
    assert_eq!(body["state"], "fulfilled");

    {
        let ctx = app.ctx(Db::hold(&db));
        let pr_row: (i64, String, Option<String>) = ctx.db
            .get("SELECT author, state, lease FROM prs WHERE pr = 7777", [])
            .unwrap()
            .expect("backfilled merged prs row");
        assert_eq!(pr_row, (42, "merged".into(), Some("LSE-000299".into())));
        assert_eq!(lease_row(&ctx, "LSE-000299").unwrap().unwrap().state, "fulfilled");
        seed_task(&ctx, "TASK-000298", "lead-research", "open");
        seed_lease(&ctx, "LSE-000298", "TASK-000298", 42, "lead-research", "active", 1);
    }

    // Invalid finding_id on an active lease must fail without backfilling `prs` or retiring the task.
    let (s_bad_fnd, b_bad_fnd, _) = http_call(
        &app,
        &db,
        "POST",
        "/api/v1/leases/LSE-000298/submissions",
        "",
        vec![
            ("authorization".into(), format!("Bearer {token}")),
            ("idempotency-key".into(), "idem-bad-fnd".into()),
            ("content-type".into(), "application/json".into()),
        ],
        serde_json::to_vec(&json!({ "pr": 7779, "closing": true, "finding_id": "FND-999999" })).unwrap(),
    );
    assert_eq!(s_bad_fnd, 400, "body={b_bad_fnd}");
    assert_eq!(b_bad_fnd["reason"], "finding-id-not-reserved-under-lease");
    {
        let ctx = app.ctx(Db::hold(&db));
        assert_eq!(ctx.db.count("SELECT COUNT(*) FROM prs WHERE pr = 7779", []).unwrap(), 0);
        assert_eq!(task_row(&ctx, "TASK-000298").unwrap().unwrap().base_state, "open");
    }

    // Pre-lease merged PR (`merged_at < lease.issued_at`) must NOT be backfilled or retire the task.
    let (app_old, db_old) = make_app(
        Arc::new(AtomicI64::new(BASE_NOW)),
        Box::new(PullStub(json!({
            "state": "closed",
            "merged": true,
            "author_id": 42,
            "merged_at": iso(BASE_NOW - 2 * HOUR),
        }))),
        Flags { pull_reader: true, ..Flags::default() },
        None,
    );
    let tok_old = {
        let ctx = app_old.ctx(Db::hold(&db_old));
        seed_person(&ctx, 42, "bob", "T1", "2020-01-01T00:00:00.000Z");
        for i in 0..UNVERIFIED_SUBMISSIONS_CAP {
            let tid = format!("TASK-0009{i:02}");
            let lid = format!("LSE-0009{i:02}");
            seed_task(&ctx, &tid, "lead-research", "open");
            seed_lease(&ctx, &lid, &tid, 42, "lead-research", "fulfilled", 1);
            let pr = 3000 + i;
            ctx.db
                .run(
                    "INSERT INTO submissions (lease, pr, pr_url, claim_hash, receipt_time, closing, at)
                     VALUES (?, ?, ?, 'h', ?, 1, ?)",
                    params![lid, pr, format!("https://github.com/shrincsnet/shrincs.review/pull/{pr}"), ctx.now_iso(), ctx.now_iso()],
                )
                .unwrap();
        }
        seed_task(&ctx, "TASK-000999", "lead-research", "open");
        seed_lease(&ctx, "LSE-000999", "TASK-000999", 42, "lead-research", "active", 1);
        create_session(&ctx, 42, "contributor", "device", SessionOptions::default()).unwrap().access_token
    };
    let (s_old, b_old, _) = http_call(
        &app_old,
        &db_old,
        "POST",
        "/api/v1/leases/LSE-000999/submissions",
        "",
        vec![
            ("authorization".into(), format!("Bearer {tok_old}")),
            ("idempotency-key".into(), "idem-old-merged".into()),
            ("content-type".into(), "application/json".into()),
        ],
        serde_json::to_vec(&json!({ "pr": 7778, "closing": true })).unwrap(),
    );
    assert_eq!(s_old, 403, "body={b_old}");
    assert_eq!(b_old["reason"], "unverified-submissions");
    {
        let ctx = app_old.ctx(Db::hold(&db_old));
        assert_eq!(ctx.db.count("SELECT COUNT(*) FROM prs WHERE pr = 7778", []).unwrap(), 0);
        assert_eq!(task_row(&ctx, "TASK-000999").unwrap().unwrap().base_state, "open");
    }
}

// ---- Item 2B: pr.merged upserts missing prs row and fulfills active/grace lease (#133436, #132284) ----

#[test]
fn pr_merged_upserts_missing_pr_and_fulfills_active_or_grace_lease() {
    let clock = Arc::new(AtomicI64::new(BASE_NOW));
    let (app, db) = make_app(clock.clone(), Box::new(NoOutbound), Flags::default(), None);
    let ctx = app.ctx(Db::hold(&db));

    seed_person(&ctx, 50, "carol", "T1", "2020-01-01T00:00:00.000Z");
    seed_person(&ctx, 51, "dave", "T1", "2020-01-01T00:00:00.000Z");
    seed_task(&ctx, "TASK-000300", "lead-research", "open");
    seed_lease(&ctx, "LSE-000300", "TASK-000300", 50, "lead-research", "active", 1);

    // Missed pr.opened: no prs row and no submissions row exist yet.
    handle_event(
        &ctx,
        &obj(json!({ "type": "pr.merged", "pr": 8880, "author": 50, "lease": "LSE-000300" })),
        "req-merge-8880",
    )
    .unwrap();

    let pr_row: (i64, String, Option<String>) = ctx.db
        .get("SELECT author, state, lease FROM prs WHERE pr = 8880", [])
        .unwrap()
        .expect("upserted merged prs row");
    assert_eq!(pr_row, (50, "merged".into(), Some("LSE-000300".into())));
    let lease = lease_row(&ctx, "LSE-000300").unwrap().unwrap();
    assert_eq!(lease.state, "fulfilled");
    assert_eq!(
        ctx.db.count("SELECT COUNT(*) FROM submissions WHERE lease = 'LSE-000300' AND pr = 8880 AND closing = 1", []).unwrap(),
        1
    );
    let task = task_row(&ctx, "TASK-000300").unwrap().unwrap();
    assert!(other_answer_warning(&ctx, &task, &lease).unwrap().is_none());

    // Spoofed ev.lease belonging to another holder must NOT bind or fulfill the victim's lease.
    seed_task(&ctx, "TASK-000301", "lead-research", "open");
    seed_lease(&ctx, "LSE-000301", "TASK-000301", 51, "lead-research", "active", 1);
    handle_event(
        &ctx,
        &obj(json!({ "type": "pr.merged", "pr": 8881, "author": 50, "lease": "LSE-000301" })),
        "req-merge-8881",
    )
    .unwrap();
    assert_eq!(lease_row(&ctx, "LSE-000301").unwrap().unwrap().state, "active");
    let spoof_lease: Option<String> = ctx.db.get("SELECT lease FROM prs WHERE pr = 8881", []).unwrap().flatten();
    assert_eq!(spoof_lease, None);

    // Expired lease within grace window with prs.lease already recorded from pr.opened is fulfilled on pr.merged.
    seed_task(&ctx, "TASK-000302", "lead-research", "open");
    seed_lease(&ctx, "LSE-000302", "TASK-000302", 50, "lead-research", "expired", 1);
    ctx.db
        .run(
            "UPDATE leases SET ended_at = ? WHERE id = 'LSE-000302'",
            [iso(clock.load(Ordering::Relaxed) - 10 * MIN)],
        )
        .unwrap();
    ctx.db
        .run(
            "INSERT INTO prs (pr, author, state, failing_since, lease, updated_at) VALUES (8882, 50, 'open', NULL, 'LSE-000302', ?)",
            [ctx.now_iso()],
        )
        .unwrap();
    handle_event(
        &ctx,
        &obj(json!({ "type": "pr.merged", "pr": 8882, "author": 50 })),
        "req-merge-8882",
    )
    .unwrap();
    assert_eq!(lease_row(&ctx, "LSE-000302").unwrap().unwrap().state, "fulfilled");

    // Non-closing finding submission on `lead-research` with `prs.lease = NULL` and no `ev.lease`:
    // must preserve the non-closing multi-PR lease AND still record `prs.state = 'merged'` without rollback.
    seed_task(&ctx, "TASK-000303", "lead-research", "open");
    seed_lease(&ctx, "LSE-000303", "TASK-000303", 50, "lead-research", "active", 1);
    ctx.db
        .run(
            "INSERT INTO lease_ids (id, lease, prefix, person, at, preallocated) VALUES ('FND-000303', 'LSE-000303', 'FND', 50, ?, 1)",
            [ctx.now_iso()],
        )
        .unwrap();
    ctx.db
        .run(
            "INSERT INTO prs (pr, author, state, failing_since, lease, updated_at) VALUES (8883, 50, 'open', NULL, NULL, ?)",
            [ctx.now_iso()],
        )
        .unwrap();
    ctx.db
        .run(
            "INSERT INTO submissions (lease, pr, pr_url, claim_hash, receipt_time, closing, finding_id, at)
             VALUES ('LSE-000303', 8883, 'https://github.com/shrincsnet/shrincs.review/pull/8883', 'h', ?, 0, 'FND-000303', ?)",
            params![ctx.now_iso(), ctx.now_iso()],
        )
        .unwrap();
    handle_event(
        &ctx,
        &obj(json!({ "type": "pr.merged", "pr": 8883, "author": 50 })),
        "req-merge-8883",
    )
    .unwrap();
    assert_eq!(ctx.db.get::<String>("SELECT state FROM prs WHERE pr = 8883", []).unwrap().as_deref(), Some("merged"));
    assert_eq!(lease_row(&ctx, "LSE-000303").unwrap().unwrap().state, "active");

    // Non-closing submission without finding_id on `area-review` with `prs.lease = NULL` and no `ev.lease`:
    // binds `prs.lease` and fulfills cleanly without failing `pr-not-bound-to-lease` or rolling back `pr.merged`.
    seed_task(&ctx, "TASK-000304", "area-review", "open");
    seed_lease(&ctx, "LSE-000304", "TASK-000304", 50, "area-review", "active", 1);
    ctx.db
        .run(
            "INSERT INTO prs (pr, author, state, failing_since, lease, updated_at) VALUES (8884, 50, 'open', NULL, NULL, ?)",
            [ctx.now_iso()],
        )
        .unwrap();
    ctx.db
        .run(
            "INSERT INTO submissions (lease, pr, pr_url, claim_hash, receipt_time, closing, finding_id, at)
             VALUES ('LSE-000304', 8884, 'https://github.com/shrincsnet/shrincs.review/pull/8884', 'h', ?, 0, NULL, ?)",
            params![ctx.now_iso(), ctx.now_iso()],
        )
        .unwrap();
    handle_event(
        &ctx,
        &obj(json!({ "type": "pr.merged", "pr": 8884, "author": 50 })),
        "req-merge-8884",
    )
    .unwrap();
    let pr8884: (String, Option<String>) = ctx.db.get("SELECT state, lease FROM prs WHERE pr = 8884", []).unwrap().unwrap();
    assert_eq!(pr8884, ("merged".into(), Some("LSE-000304".into())));
    assert_eq!(lease_row(&ctx, "LSE-000304").unwrap().unwrap().state, "fulfilled");
}

// ---- Item 4a: Terminal follow_up_contract emits allowed_max: 0 (#188373) ----

#[test]
fn terminal_follow_up_contract_emits_allowed_max_zero() {
    let clock = Arc::new(AtomicI64::new(BASE_NOW));
    let (app, db) = make_app(clock, Box::new(NoOutbound), Flags::default(), None);
    let ctx = app.ctx(Db::hold(&db));

    seed_person(&ctx, 10, "eve", "T1", "2020-01-01T00:00:00.000Z");
    seed_task(&ctx, "TASK-000401", "lead-research", "open");
    ctx.db
        .run(
            "UPDATE tasks SET campaign = 'camp-1', follow_up_depth = 1, max_follow_up_depth = 1, follow_up_min = 0, follow_up_max = NULL WHERE id = 'TASK-000401'",
            [],
        )
        .unwrap();
    seed_lease(&ctx, "LSE-000401", "TASK-000401", 10, "lead-research", "active", 1);
    let lease = lease_row(&ctx, "LSE-000401").unwrap().unwrap();
    let packet = work_packet(&ctx, &lease).unwrap();
    let contract = &packet["task"]["follow_up_contract"];
    assert_eq!(contract["terminal"], true);
    assert_eq!(contract["allowed_max"], 0);

    // Non-terminal task with follow_up_max = NULL keeps allowed_max: null.
    seed_task(&ctx, "TASK-000402", "lead-research", "open");
    ctx.db
        .run(
            "UPDATE tasks SET campaign = 'camp-1', follow_up_depth = 0, max_follow_up_depth = 2, follow_up_min = 1, follow_up_max = NULL WHERE id = 'TASK-000402'",
            [],
        )
        .unwrap();
    seed_lease(&ctx, "LSE-000402", "TASK-000402", 10, "lead-research", "active", 1);
    let lease2 = lease_row(&ctx, "LSE-000402").unwrap().unwrap();
    let packet2 = work_packet(&ctx, &lease2).unwrap();
    let contract2 = &packet2["task"]["follow_up_contract"];
    assert_eq!(contract2["terminal"], false);
    assert!(contract2["allowed_max"].is_null());
}

// ---- Item 4b: Heartbeat cursor advances by last scanned row, not task MAX(seq) (#132082) ----

#[test]
fn heartbeat_cursor_paginates_past_100_notes_without_skipping() {
    let clock = Arc::new(AtomicI64::new(BASE_NOW));
    let (app, db) = make_app(clock.clone(), Box::new(NoOutbound), Flags::default(), None);
    let ctx = app.ctx(Db::hold(&db));

    seed_person(&ctx, 10, "holder-a", "T1", "2020-01-01T00:00:00.000Z");
    seed_person(&ctx, 11, "holder-b", "T1", "2020-01-01T00:00:00.000Z");
    seed_task(&ctx, "TASK-000500", "lead-research", "open");
    seed_lease(&ctx, "LSE-000501", "TASK-000500", 10, "lead-research", "active", 1);
    seed_lease(&ctx, "LSE-000502", "TASK-000500", 11, "lead-research", "active", 2);

    // 90 notes from B (seq 1..=90), 10 own notes from A (seq 91..=100), 35 notes from B (seq 101..=135).
    for seq in 1..=135_i64 {
        let (lease, author) = if (91..=100).contains(&seq) { ("LSE-000501", 10) } else { ("LSE-000502", 11) };
        ctx.db
            .run(
                "INSERT INTO notes (lease, task, author, type, content, flags, at) VALUES (?, 'TASK-000500', ?, 'progress', ?, '[]', ?)",
                params![lease, author, format!("note {seq}"), ctx.now_iso()],
            )
            .unwrap();
    }

    let hb1 = heartbeat(&ctx, 10, "LSE-000501", &obj(json!({ "cursor": 0 })), "req-hb-1").unwrap();
    assert_eq!(hb1["notes"].as_array().unwrap().len(), 90);
    assert_eq!(hb1["cursor"], 100);

    clock.fetch_add(10 * MIN, Ordering::Relaxed);
    let hb2 = heartbeat(&ctx, 10, "LSE-000501", &obj(json!({ "cursor": 100 })), "req-hb-2").unwrap();
    let page2 = hb2["notes"].as_array().unwrap();
    assert_eq!(page2.len(), 35);
    assert_eq!(page2[0]["seq"], 101);
    assert_eq!(page2[34]["seq"], 135);
    assert_eq!(hb2["cursor"], 135);

    clock.fetch_add(10 * MIN, Ordering::Relaxed);
    let hb3 = heartbeat(&ctx, 10, "LSE-000501", &obj(json!({ "cursor": 135 })), "req-hb-3").unwrap();
    assert!(hb3["notes"].as_array().unwrap().is_empty());
    assert_eq!(hb3["cursor"], 135);
}

// ---- Item 4c & 4d: Neutralized POST note receipts + uncached holder-only ?include_notes=1 (#164809, #178426) ----

#[test]
fn note_receipt_neutralizes_guardrail_terms_and_holder_include_notes_is_uncached() {
    let clock = Arc::new(AtomicI64::new(BASE_NOW));
    let (app, db) = make_app(clock, Box::new(NoOutbound), Flags::default(), None);
    let (holder_tok, other_tok) = {
        let ctx = app.ctx(Db::hold(&db));
        seed_person(&ctx, 60, "frank", "T1", "2020-01-01T00:00:00.000Z");
        seed_person(&ctx, 61, "grace", "T1", "2020-01-01T00:00:00.000Z");
        seed_task(&ctx, "TASK-000600", "lead-research", "open");
        seed_lease(&ctx, "LSE-000600", "TASK-000600", 60, "lead-research", "active", 1);

        let receipt = post_note(
            &ctx,
            60,
            "LSE-000600",
            &obj(json!({ "type": "progress", "text": "Attacker can exploit this vulnerability in parsing." })),
            "req-note-1",
        )
        .unwrap();
        let flags = receipt["flags"].as_array().unwrap();
        assert!(flags.iter().any(|f| f == "content.guardrail-term"), "flags={flags:?}");
        assert_eq!(receipt["content"]["_untrusted"], true);
        let content = receipt["content"]["content"].as_str().unwrap();
        assert!(content.contains("Arbitrary-input caller can trigger this specification discrepancy"), "content={content}");
        assert!(!content.contains("Attacker") && !content.contains("exploit") && !content.contains("vulnerability"), "content={content}");

        let t1 = create_session(&ctx, 60, "contributor", "device", SessionOptions::default()).unwrap().access_token;
        let t2 = create_session(&ctx, 61, "contributor", "device", SessionOptions::default()).unwrap().access_token;
        (t1, t2)
    };

    // Public detail omits notes.
    let (s_pub, b_pub, _) = http_call(&app, &db, "GET", "/api/v1/leases/LSE-000600", "", vec![], vec![]);
    assert_eq!(s_pub, 200);
    assert!(b_pub.get("notes").is_none());

    // Unauthenticated ?include_notes=1 -> 401.
    let (s_unauth, _, _) = http_call(&app, &db, "GET", "/api/v1/leases/LSE-000600", "include_notes=1", vec![], vec![]);
    assert_eq!(s_unauth, 401);

    // Non-holder ?include_notes=1 -> 404.
    let (s_other, _, _) = http_call(
        &app,
        &db,
        "GET",
        "/api/v1/leases/LSE-000600",
        "include_notes=1",
        vec![("authorization".into(), format!("Bearer {other_tok}"))],
        vec![],
    );
    assert_eq!(s_other, 404);

    // Holder ?include_notes=1 -> 200 with no-store and neutralized note.
    let (s_own, b_own, h_own) = http_call(
        &app,
        &db,
        "GET",
        "/api/v1/leases/LSE-000600",
        "include_notes=1",
        vec![("authorization".into(), format!("Bearer {holder_tok}"))],
        vec![],
    );
    assert_eq!(s_own, 200);
    assert!(h_own.iter().any(|(k, v)| k == "cache-control" && v == "no-store"));
    let notes = b_own["notes"].as_array().unwrap();
    assert_eq!(notes.len(), 1);
    assert_eq!(notes[0]["content"]["_untrusted"], true);
    assert!(notes[0]["content"]["content"].as_str().unwrap().contains("specification discrepancy"));

    // Post a second note and verify immediate uncached read-back without waiting 15s.
    {
        let ctx = app.ctx(Db::hold(&db));
        post_note(
            &ctx,
            60,
            "LSE-000600",
            &obj(json!({ "type": "progress", "text": "Second progress update verified." })),
            "req-note-2",
        )
        .unwrap();
    }
    let (s_own2, b_own2, _) = http_call(
        &app,
        &db,
        "GET",
        "/api/v1/leases/LSE-000600",
        "include_notes=1",
        vec![("authorization".into(), format!("Bearer {holder_tok}"))],
        vec![],
    );
    assert_eq!(s_own2, 200);
    assert_eq!(b_own2["notes"].as_array().unwrap().len(), 2);
}

// ---- Item 4e: Daily *-ids-per-day LimitReached refusals attach retry_after (#186198) ----

#[test]
fn daily_id_reservation_caps_attach_retry_after() {
    let clock = Arc::new(AtomicI64::new(BASE_NOW));
    let (app, db) = make_app(clock, Box::new(NoOutbound), Flags::default(), None);
    let ctx = app.ctx(Db::hold(&db));

    seed_person(&ctx, 70, "heidi", "T1", "2020-01-01T00:00:00.000Z");
    let now = ctx.now();
    let expected_retry = seconds_until_utc_day_reset(now);
    assert!(expected_retry > 0.0);

    // TASK daily cap (25).
    for i in 0..TASK_ID_RESERVATIONS_PER_DAY {
        ctx.db
            .run(
                "INSERT INTO lease_ids (id, lease, prefix, person, at) VALUES (?, NULL, 'TASK', 70, ?)",
                params![format!("TASK-8{:05}", i), ctx.now_iso()],
            )
            .unwrap();
    }
    let err_task = reserve_ids(&ctx, 70, &obj(json!({ "prefix": "TASK", "count": 1 })), "req-id-task").unwrap_err();
    match err_task {
        Error::Api(e) => {
            assert_eq!(e.category, Category::LimitReached);
            assert_eq!(e.reason.as_deref(), Some("task-ids-per-day"));
            assert_eq!(e.retry_after, Some(expected_retry));
        }
        other => panic!("unexpected error: {other:?}"),
    }

    // EXP daily cap (5).
    for i in 0..EXP_ID_RESERVATIONS_PER_DAY {
        ctx.db
            .run(
                "INSERT INTO lease_ids (id, lease, prefix, person, at) VALUES (?, NULL, 'EXP', 70, ?)",
                params![format!("EXP-{:03}", 100 + i), ctx.now_iso()],
            )
            .unwrap();
    }
    let err_exp = reserve_ids(&ctx, 70, &obj(json!({ "prefix": "EXP", "count": 1 })), "req-id-exp").unwrap_err();
    match err_exp {
        Error::Api(e) => {
            assert_eq!(e.category, Category::LimitReached);
            assert_eq!(e.reason.as_deref(), Some("exp-ids-per-day"));
            assert_eq!(e.retry_after, Some(expected_retry));
        }
        other => panic!("unexpected error: {other:?}"),
    }

    // Lease-free GRV daily cap (T1 submissions_per_day = 200).
    for i in 0..200_i64 {
        ctx.db
            .run(
                "INSERT INTO lease_ids (id, lease, prefix, person, at) VALUES (?, NULL, 'GRV', 70, ?)",
                params![format!("GRV-9{:05}", i), ctx.now_iso()],
            )
            .unwrap();
    }
    let err_grv = reserve_ids(&ctx, 70, &obj(json!({ "prefix": "GRV", "count": 1 })), "req-id-grv").unwrap_err();
    match err_grv {
        Error::Api(e) => {
            assert_eq!(e.category, Category::LimitReached);
            assert_eq!(e.reason.as_deref(), Some("grv-ids-per-day"));
            assert_eq!(e.retry_after, Some(expected_retry));
        }
        other => panic!("unexpected error: {other:?}"),
    }
}

// ---- Item 4g: New-account cap reflected in onboarding::standing and GET /api/v1/me (#144680) ----

#[test]
fn new_account_cap_reflected_in_standing_and_me() {
    let clock = Arc::new(AtomicI64::new(BASE_NOW));
    let (app, db) = make_app(clock.clone(), Box::new(NoOutbound), Flags::default(), None);
    let ctx = app.ctx(Db::hold(&db));

    // Young T1 account (1 day old) with 20 historical leases (exhausted 20-lease newcomer cap).
    let young_created = iso(clock.load(Ordering::Relaxed) - DAY);
    seed_person(&ctx, 80, "ivan", "T1", &young_created);
    seed_task(&ctx, "TASK-000800", "lead-research", "open");
    for i in 1..=20_i64 {
        let tid = format!("TASK-0008{i:02}");
        seed_task(&ctx, &tid, "lead-research", "done");
        seed_lease(&ctx, &format!("LSE-0008{i:02}"), &tid, 80, "lead-research", "released", 1);
    }

    let p = person_row(&ctx, 80).unwrap().unwrap();
    let st = standing(&ctx, &p).unwrap();
    assert_eq!(st["next_action"]["code"], "new-account-lease-cap");
    assert_eq!(st["next_action"]["url"], exception_issue_url(&ctx));
    assert_eq!(st["next_action"]["used"], 20);
    assert_eq!(st["next_action"]["total"], 20);
    assert_eq!(st["next_action"]["remaining"], 0);

    let me_young = me(&ctx, 80, "req-me-young").unwrap();
    assert_eq!(me_young["next_action"]["code"], "new-account-lease-cap");
    assert_eq!(me_young["new_account_allowance"]["used"], 20);
    assert_eq!(me_young["new_account_allowance"]["total"], 20);
    assert_eq!(me_young["new_account_allowance"]["remaining"], 0);

    // Mature T1 account is not subject to the newcomer cap.
    seed_person(&ctx, 81, "judy", "T1", "2020-01-01T00:00:00.000Z");
    let me_mature = me(&ctx, 81, "req-me-mature").unwrap();
    assert!(me_mature["new_account_allowance"].is_null());
    assert_ne!(me_mature["next_action"]["code"], "new-account-lease-cap");
}

// ---- Item 5a & 5b: Bounded default pagination on /follow-ups + metadata & sort on /questions (#169273, #146134) ----

#[test]
fn follow_ups_bounded_default_pagination_and_questions_metadata_and_sort() {
    let clock = Arc::new(AtomicI64::new(BASE_NOW));
    let mut repo = RepoContent { baseline_current: "R4".into(), ..Default::default() };
    for i in 1..=120_usize {
        repo.graveyard.push(Arc::new(RecordFile {
            path: format!("graveyard/GRV-{i:06}.md"),
            data: json!({
                "id": format!("GRV-{i:06}"),
                "created": "2026-12-10",
                "authors": [100],
                "follow_ups": [{
                    "title": format!("Follow-up title number {i}"),
                    "question": format!("Does invariant check number {i} hold under boundary input?"),
                    "targets": [if i <= 15 { "SPC-alpha" } else { "SPC-beta" }],
                }],
            }).into(),
            body: "".into(),
        }));
    }
    let (app, db) = make_app(clock, Box::new(NoOutbound), Flags::default(), Some(repo));

    // Default /api/v1/follow-ups enforces limit=100, offset=0 and returns total + next_offset.
    let (s1, b1, _) = http_call(&app, &db, "GET", "/api/v1/follow-ups", "", vec![], vec![]);
    assert_eq!(s1, 200);
    assert_eq!(b1["total"], 120);
    assert_eq!(b1["offset"], 0);
    assert_eq!(b1["limit"], 100);
    assert_eq!(b1["next_offset"], 100);
    assert_eq!(b1["follow_ups"].as_array().unwrap().len(), 100);

    // Second page returns remaining 20 items and next_offset: null.
    let (s2, b2, _) = http_call(&app, &db, "GET", "/api/v1/follow-ups", "offset=100&limit=50", vec![], vec![]);
    assert_eq!(s2, 200);
    assert_eq!(b2["total"], 120);
    assert_eq!(b2["offset"], 100);
    assert_eq!(b2["limit"], 50);
    assert!(b2["next_offset"].is_null());
    assert_eq!(b2["follow_ups"].as_array().unwrap().len(), 20);

    // Target-filtered total matches only SPC-alpha (15).
    let (s3, b3, _) = http_call(&app, &db, "GET", "/api/v1/follow-ups", "target=SPC-alpha", vec![], vec![]);
    assert_eq!(s3, 200);
    assert_eq!(b3["total"], 15);
    assert!(b3["next_offset"].is_null());
    assert_eq!(b3["follow_ups"].as_array().unwrap().len(), 15);

    // Seed 3 formal questions and verify total, next_offset, next_cursor, cursor paging, and sort=newest.
    {
        let ctx = app.ctx(Db::hold(&db));
        seed_person(&ctx, 90, "mallory", "T1", "2020-01-01T00:00:00.000Z");
        for (i, at) in [
            (1, "2026-12-10T01:00:00.000Z"),
            (2, "2026-12-10T02:00:00.000Z"),
            (3, "2026-12-10T03:00:00.000Z"),
        ] {
            ctx.db
                .run(
                    "INSERT INTO implementer_entries (id, kind, subject, author, version, body, link, at)
                     VALUES (?, 'question', 'general', 90, 1, ?, 'SPC-alpha', ?)",
                    params![format!("ASK-{i:06}"), format!("Question title {i}\n\nQuestion body {i}"), at],
                )
                .unwrap();
        }
    }

    let (sq1, bq1, _) = http_call(&app, &db, "GET", "/api/v1/questions", "limit=2", vec![], vec![]);
    assert_eq!(sq1, 200);
    assert_eq!(bq1["total"], 3);
    assert_eq!(bq1["offset"], 0);
    assert_eq!(bq1["limit"], 2);
    assert_eq!(bq1["next_offset"], 2);
    assert_eq!(bq1["next_cursor"], "c2");
    let q1 = bq1["questions"].as_array().unwrap();
    assert_eq!(q1.len(), 2);
    assert_eq!(q1[0]["id"], "ASK-000001");
    assert_eq!(q1[1]["id"], "ASK-000002");

    let (sq2, bq2, _) = http_call(&app, &db, "GET", "/api/v1/questions", "cursor=c2&limit=2", vec![], vec![]);
    assert_eq!(sq2, 200);
    assert_eq!(bq2["total"], 3);
    assert_eq!(bq2["offset"], 2);
    assert!(bq2["next_offset"].is_null());
    assert!(bq2["next_cursor"].is_null());
    let q2 = bq2["questions"].as_array().unwrap();
    assert_eq!(q2.len(), 1);
    assert_eq!(q2[0]["id"], "ASK-000003");

    let (sq3, bq3, _) = http_call(&app, &db, "GET", "/api/v1/questions", "sort=newest&limit=2", vec![], vec![]);
    assert_eq!(sq3, 200);
    assert_eq!(bq3["total"], 3);
    assert_eq!(bq3["next_offset"], 2);
    assert_eq!(bq3["next_cursor"], "c2");
    let q3 = bq3["questions"].as_array().unwrap();
    assert_eq!(q3[0]["id"], "ASK-000003");
    assert_eq!(q3[1]["id"], "ASK-000002");

    let (sq_bad, _, _) = http_call(&app, &db, "GET", "/api/v1/questions", "sort=invalid", vec![], vec![]);
    assert_eq!(sq_bad, 400);
}

// ---- Item 5c: Non-sourcing POST /api/v1/questions dedups against repo work & closed questions (#167453) ----

#[test]
fn non_sourcing_ask_question_dedups_against_repo_work_and_closed_questions() {
    let clock = Arc::new(AtomicI64::new(BASE_NOW));
    let task_title = "Does the hypertree verifier reject a truncated authentication path at layer zero";
    let grv_title = "Does the signing state counter overflow after maximum tree leaf consumption";
    let closed_q_title = "Does the witness parser reject trailing garbage bytes after signature footer";

    let repo = RepoContent {
        baseline_current: "R4".into(),
        tasks: vec![Arc::new(RecordFile {
            path: "tasks/TASK-000500.md".into(),
            data: json!({ "id": "TASK-000500", "title": task_title, "baseline": "R4" }).into(),
            body: "".into(),
        })],
        graveyard: vec![Arc::new(RecordFile {
            path: "graveyard/GRV-000500.md".into(),
            data: json!({ "id": "GRV-000500", "title": grv_title, "baseline": "R4" }).into(),
            body: "".into(),
        })],
        ..Default::default()
    };
    let (app, db) = make_app(clock, Box::new(NoOutbound), Flags::default(), Some(repo));
    let ctx = app.ctx(Db::hold(&db));

    seed_person(&ctx, 95, "oscar", "T1", "2020-01-01T00:00:00.000Z");
    seed_task(&ctx, "TASK-000599", "lead-research", "done");
    ctx.db
        .run(
            "INSERT INTO implementer_entries (id, kind, subject, author, version, body, round_task, at)
             VALUES ('ASK-000500', 'question', 'general', 95, 1, ?, 'TASK-000599', ?)",
            params![format!("{closed_q_title}\n\nCheck witness parser trailing bytes."), ctx.now_iso()],
        )
        .unwrap();

    // Non-sourcing question duplicating an existing repo task returns HTTP 409 duplicate-of TASK-000500.
    let err_task = ask_question(
        &ctx,
        95,
        &obj(json!({ "title": task_title, "question": "Verify whether layer zero rejects truncated paths." })),
        "req-ask-dup-task",
    )
    .unwrap_err();
    match err_task {
        Error::Api(e) => {
            assert_eq!(e.status, 409);
            assert!(e.reason.as_deref().is_some_and(|r| r.starts_with("duplicate-of TASK-000500")), "reason={:?}", e.reason);
        }
        other => panic!("unexpected error: {other:?}"),
    }

    // Non-sourcing question duplicating an existing graveyard entry returns HTTP 409 duplicate-of GRV-000500.
    let err_grv = ask_question(
        &ctx,
        95,
        &obj(json!({ "title": grv_title, "question": "Check leaf counter wraparound behavior." })),
        "req-ask-dup-grv",
    )
    .unwrap_err();
    match err_grv {
        Error::Api(e) => {
            assert_eq!(e.status, 409);
            assert!(e.reason.as_deref().is_some_and(|r| r.starts_with("duplicate-of GRV-000500")), "reason={:?}", e.reason);
        }
        other => panic!("unexpected error: {other:?}"),
    }

    // Non-sourcing question duplicating a closed question returns HTTP 409 duplicate-of ASK-000500.
    let err_closed = ask_question(
        &ctx,
        95,
        &obj(json!({ "title": closed_q_title, "question": "Check whether trailing bytes are rejected." })),
        "req-ask-dup-closed",
    )
    .unwrap_err();
    match err_closed {
        Error::Api(e) => {
            assert_eq!(e.status, 409);
            assert!(e.reason.as_deref().is_some_and(|r| r.starts_with("duplicate-of ASK-000500")), "reason={:?}", e.reason);
        }
        other => panic!("unexpected error: {other:?}"),
    }

    // A genuinely novel non-sourcing question still succeeds.
    let ok = ask_question(
        &ctx,
        95,
        &obj(json!({
            "title": "Does domain separation distinguish leaf tweak bytes from subtree internal nodes",
            "question": "Check whether the hash domain separator prevents cross-level collisions between leaf and internal hashes."
        })),
        "req-ask-novel",
    )
    .unwrap();
    assert_eq!(ok["state"], "open");
}
