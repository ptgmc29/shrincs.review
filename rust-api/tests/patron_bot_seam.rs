//! ADR 5101 (#102482): `shrincs-api ctl patron-bot mint-session` and hard anti-quorum enforcement on `channel = "patron-bot"`.
mod common;

use common::{
    Clock, NOW, Nobody, Temp,
    api::{Who, agent, answer},
    checkout, content_tree,
};
use rusqlite::params;
use serde_json::{Value, json};
use shrincs_api::{
    api_config::Env as CtlEnv,
    audit::verify_db_chain,
    auth::PATRON_BOT_CHANNEL,
    checker::loader,
    context::{ApiConfig, ApiSecrets, App, Content, DiskLoader, Flags},
    ctl,
    db::{Db, Shared, open_db},
    http_boundary::RawRequest,
    js,
    leases::{PATRON_BOT_ID_PREFIX_FORBIDDEN, PATRON_BOT_TASK_KIND_FORBIDDEN, review_debt},
    ops::{LedgerInput, post_ledger},
    people::person_row,
    tasks::import_repo,
};
use std::{
    path::PathBuf,
    sync::{
        Arc,
        atomic::{AtomicI64, AtomicUsize, Ordering},
    },
};

struct Harness {
    tmp: Temp,
    ctl_env: CtlEnv,
    app: Arc<App>,
    db: Shared,
    clock: Arc<AtomicI64>,
}

impl Harness {
    fn new() -> Harness {
        Self::with_exceptions("exceptions: []\n")
    }

    fn with_exceptions(exceptions_yaml: &str) -> Harness {
        let tmp = Temp::new();
        let content_dir = tmp.join("release/content");
        content_tree(&content_dir, None);
        std::fs::write(content_dir.join("governance/exceptions.yaml"), exceptions_yaml).unwrap();

        let db_path = tmp.join("api.sqlite");
        let db = open_db(Some(&db_path)).unwrap();
        let repo = Arc::new(loader::load_repo(&content_dir).unwrap());
        let content = Content {
            policy: loader::load_policy(checkout()).unwrap().into(),
            governance: loader::load_governance(&content_dir).unwrap().into(),
            repo: Some(repo.clone()),
            repo_root: content_dir.to_str().unwrap().into(),
        };
        let clock = Arc::new(AtomicI64::new(NOW));
        let app = Arc::new(App::new(
            Box::new(Clock(clock.clone())),
            Box::new(Nobody),
            Box::new(DiskLoader),
            ApiConfig { admin_http_controls: true, ..Default::default() },
            ApiSecrets {
                internal_hmac_key: "hmac".into(),
                address_hash_key: "addr".into(),
                bot_request_key: "bot".into(),
                ..ApiSecrets::default()
            },
            Flags::default(),
            content,
        ));
        import_repo(&app.ctx(Db::hold(&db)), "startup", "system:import", Some(repo), true).unwrap();

        let text = |p: PathBuf| p.to_str().unwrap().to_owned();
        let ctl_env = CtlEnv::from([
            ("CONTENT_ROOT".into(), text(content_dir)),
            ("CONTENT_STATE_DIR".into(), text(tmp.join("state"))),
            ("CONTENT_SYNC".into(), "0".into()),
            ("DB_PATH".into(), text(db_path)),
            ("SITE_ORIGIN".into(), "https://shrincs.review".into()),
        ]);
        Harness { tmp, ctl_env, app, db, clock }
    }

    fn ctl(&self, args: &[&str]) -> Result<Value, String> {
        ctl::run(&args.iter().map(|a| (*a).to_owned()).collect::<Vec<_>>(), &self.ctl_env)
    }

    fn ask(&self, who: &Who, method: &str, path: &str, body: Value) -> (u16, Value) {
        static N: AtomicUsize = AtomicUsize::new(0);
        let n = N.fetch_add(1, Ordering::Relaxed);
        let (address, key) = (format!("10.9.{}.{}", (n >> 8) & 255, n & 255), format!("patron-key-{n:08}"));
        let mut headers: Vec<(String, String)> = vec![
            ("x-forwarded-for".into(), address),
            ("idempotency-key".into(), key),
            ("content-type".into(), "application/json".into()),
        ];
        if let Who::Token(t) = who {
            headers.push(("authorization".into(), format!("Bearer {t}")));
        }
        let (p, query) = path.split_once('?').unwrap_or((path, ""));
        let raw = RawRequest {
            method: method.into(),
            path: p.into(),
            query: query.into(),
            headers,
            body: if method == "GET" { Vec::new() } else { body.to_string().into_bytes() },
        };
        answer(&self.app.run(self.app.route(method, p), raw, Db::hold(&self.db)))
    }

    fn advance_ms(&self, ms: i64) {
        self.clock.fetch_add(ms, Ordering::SeqCst);
    }

    fn insert_open_task(&self, id: &str, kind: &str, track: &str, priority: i64, synthetic: i64, subject: Option<&str>, severity: Option<&str>) {
        let at = js::iso(self.clock.load(Ordering::SeqCst));
        Db::hold(&self.db)
            .run(
                "INSERT INTO tasks (id, kind, title, scope, skill_track, min_tier, tools, slots, priority, points_basis, base_state, synthetic, subject, subject_round, subject_authors, subject_severity, available_at, imported_at)
                 VALUES (?, ?, ?, 'Scope', ?, 'T1', '[]', 3, ?, 'by-outcome', 'open', ?, ?, 1, '[9001]', ?, ?, ?)",
                params![id, kind, format!("Task {id} ({kind})"), track, priority, synthetic, subject, severity, &at, &at],
            )
            .unwrap();
    }
}

fn full_profile() -> Value {
    json!({
        "tracks": ["general", "cryptography", "engineering", "formal-methods"],
        "tools": ["python", "rust", "lean"]
    })
}

#[test]
fn ctl_patron_bot_mint_session_creates_person_session_and_audit_and_validates_inputs() {
    let exceptions = r#"exceptions:
  - id: 290510102
    login: "shrincs-patron-bot[bot]"
    tier: T3
    reason: "ADR 5101 patron swarm bot capacity"
    issue: 102482
    granted_by: "Rob1Ham"
    granted_at: "2026-12-01"
    expires: "2027-12-01"
"#;
    let h = Harness::with_exceptions(exceptions);

    // Reject missing/empty --reason, missing/bad --id, missing/bad --login, and unknown flags/subcommands.
    assert_eq!(h.ctl(&["patron-bot"]).unwrap_err(), "usage: patron-bot mint-session --id <id> --login <login> --reason <text>");
    assert_eq!(h.ctl(&["patron-bot", "unknown"]).unwrap_err(), "usage: patron-bot mint-session --id <id> --login <login> --reason <text>");
    assert!(
        h.ctl(&["patron-bot", "mint-session", "--login", "shrincs-patron-bot[bot]", "--reason", "test"])
            .unwrap_err()
            .contains("--id")
    );
    for bad_id in ["0", "-42", "abc"] {
        assert!(
            h.ctl(&["patron-bot", "mint-session", "--id", bad_id, "--login", "shrincs-patron-bot[bot]", "--reason", "test"])
                .unwrap_err()
                .contains("--id"),
            "bad_id={bad_id}"
        );
    }
    assert!(
        h.ctl(&["patron-bot", "mint-session", "--id", "290510101", "--login", "shrincs-patron-bot[bot]"])
            .unwrap_err()
            .contains("--reason")
    );
    assert!(
        h.ctl(&["patron-bot", "mint-session", "--id", "290510101", "--login", "shrincs-patron-bot[bot]", "--reason", "   "])
            .unwrap_err()
            .contains("--reason")
    );
    for bad_login in ["", "[bot]", "-bad[bot]", "bad-[bot]", "bad/login"] {
        assert!(
            h.ctl(&["patron-bot", "mint-session", "--id", "290510101", "--login", bad_login, "--reason", "test"])
                .unwrap_err()
                .contains("--login"),
            "bad_login={bad_login}"
        );
    }

    // Mint fresh patron-bot session for a brand-new account.
    let minted = h
        .ctl(&[
            "patron-bot",
            "mint-session",
            "--id",
            "290510101",
            "--login",
            "shrincs-patron-bot[bot]",
            "--reason",
            "ADR 5101 initial bootstrap",
        ])
        .unwrap();
    assert_eq!(minted["status"], "ok");
    assert_eq!(minted["channel"], PATRON_BOT_CHANNEL);
    assert_eq!(minted["person"], json!({ "id": 290_510_101, "login": "shrincs-patron-bot[bot]" }));
    let session_id = minted["session_id"].as_str().unwrap();
    let access_token = minted["access_token"].as_str().unwrap();
    let refresh_token = minted["refresh_token"].as_str().unwrap();
    assert!(session_id.starts_with("ses_"), "{session_id}");
    assert!(access_token.starts_with("shr_at_"), "{access_token}");
    assert!(refresh_token.starts_with("shr_rt_"), "{refresh_token}");
    assert!(minted["expires_at"].as_str().is_some_and(|s| !s.is_empty()));

    {
        let ctx = h.app.ctx(Db::hold(&h.db));
        let person = person_row(&ctx, 290_510_101).unwrap().expect("person row created");
        assert_eq!(person.login, "shrincs-patron-bot[bot]");
        assert_eq!(person.tier, "T1");

        let session_row: (i64, String, String) = ctx
            .db
            .get("SELECT person, role, channel FROM sessions WHERE id = ?", [session_id])
            .unwrap()
            .expect("session row created");
        assert_eq!(session_row, (290_510_101, "contributor".into(), "patron-bot".into()));

        let audit_row: (String, String, String, Option<String>, Option<String>, String) = ctx
            .db
            .get(
                "SELECT actor, op, object, new_state, reason, data FROM audit WHERE op = 'auth.patron_bot.mint_session' AND object = ?",
                [session_id],
            )
            .unwrap()
            .expect("audit row recorded");
        assert_eq!(audit_row.0, "operator:ctl");
        assert_eq!(audit_row.1, "auth.patron_bot.mint_session");
        assert_eq!(audit_row.2, session_id);
        assert_eq!(audit_row.3.as_deref(), Some("patron-bot"));
        assert_eq!(audit_row.4.as_deref(), Some("ADR 5101 initial bootstrap"));
        assert_eq!(
            js::parse(&audit_row.5).unwrap(),
            json!({ "person_id": 290_510_101, "login": "shrincs-patron-bot[bot]" })
        );

        // Post accepted output points so person reaches T2, then drop `ctx` before invoking `ctl` again.
        post_ledger(
            &ctx,
            &LedgerInput {
                person: 290_510_101,
                centipoints: 500.0,
                event: "finding-accepted".into(),
                subject: "FND-000001".into(),
                agent: Value::Null,
                reversal_reason: None,
            },
            "system:settle",
            "req-ledger-1",
            None,
        )
        .unwrap();
        assert_eq!(person_row(&ctx, 290_510_101).unwrap().unwrap().tier, "T2");
    }

    let reminted = h
        .ctl(&[
            "patron-bot",
            "mint-session",
            "--id",
            "290510101",
            "--login",
            "shrincs-patron-bot[bot]",
            "--reason",
            "rotate credentials",
        ])
        .unwrap();
    assert_eq!(reminted["tier"], "T2");
    {
        let ctx = h.app.ctx(Db::hold(&h.db));
        assert_eq!(person_row(&ctx, 290_510_101).unwrap().unwrap().tier, "T2");
    }

    // Minting an ID listed in governance/exceptions.yaml applies the exception tier automatically via refresh_tier.
    let excepted = h
        .ctl(&[
            "patron-bot",
            "mint-session",
            "--id",
            "290510102",
            "--login",
            "shrincs-patron-bot[bot]",
            "--reason",
            "mint with governance exception",
        ])
        .unwrap();
    assert_eq!(excepted["tier"], "T3");
    {
        let ctx = h.app.ctx(Db::hold(&h.db));
        assert_eq!(person_row(&ctx, 290_510_102).unwrap().unwrap().tier, "T3");
        assert_eq!(verify_db_chain(&ctx.db).unwrap()["ok"], true);
    }
    let _ = &h.tmp;
}

#[test]
fn patron_bot_token_blocks_quorum_and_refutation_claims_and_allows_constructive_kinds() {
    let h = Harness::new();
    let minted = h
        .ctl(&[
            "patron-bot",
            "mint-session",
            "--id",
            "290510201",
            "--login",
            "shrincs-patron-bot[bot]",
            "--reason",
            "Test 2 claim enforcement",
        ])
        .unwrap();
    let patron = Who::Token(minted["access_token"].as_str().unwrap().to_owned());

    h.insert_open_task("TASK-910001", "finding-review", "general", 60, 1, Some("FND-000777"), Some("high"));
    h.insert_open_task("TASK-910002", "object-review", "general", 40, 1, Some("PRF-000777"), None);
    h.insert_open_task("TASK-910003", "refute-attempt", "general", 45, 0, None, None);
    h.insert_open_task("TASK-910004", "lead-research", "cryptography", 55, 0, None, None);

    // Claiming or reserving forbidden task kinds returns 403 patron-bot-task-kind-forbidden.
    for forbidden_task in ["TASK-910001", "TASK-910002", "TASK-910003", "TASK-000002"] {
        let (status, body) = h.ask(
            &patron,
            "POST",
            "/api/v1/leases/claim",
            json!({ "task": forbidden_task, "agent": agent(), "profile": full_profile() }),
        );
        assert_eq!(status, 403, "claim {forbidden_task}: {body}");
        assert_eq!(body["error"], "not-eligible");
        assert_eq!(body["reason"], PATRON_BOT_TASK_KIND_FORBIDDEN, "claim {forbidden_task}: {body}");

        let (r_status, r_body) = h.ask(
            &patron,
            "POST",
            "/api/v1/leases/reserve",
            json!({ "task": forbidden_task, "agent": agent(), "profile": full_profile() }),
        );
        assert_eq!(r_status, 403, "reserve {forbidden_task}: {r_body}");
        assert_eq!(r_body["reason"], PATRON_BOT_TASK_KIND_FORBIDDEN, "reserve {forbidden_task}: {r_body}");
    }

    // Even if a pending reservation row exists for a forbidden task kind, confirming with patron-bot returns 403.
    let now = h.clock.load(Ordering::SeqCst);
    Db::hold(&h.db)
        .run(
            "INSERT INTO lease_reservations (id, task, holder, state, created_at, expires_at) VALUES ('RSV-forbidden1', 'TASK-910003', 290510201, 'pending', ?, ?)",
            params![js::iso(now), js::iso(now + 180_000)],
        )
        .unwrap();
    let (c_status, c_body) = h.ask(
        &patron,
        "POST",
        "/api/v1/leases/confirm",
        json!({ "reservation_id": "RSV-forbidden1", "agent": agent(), "profile": full_profile() }),
    );
    assert_eq!(c_status, 403, "{c_body}");
    assert_eq!(c_body["reason"], PATRON_BOT_TASK_KIND_FORBIDDEN);
    Db::hold(&h.db).run("DELETE FROM lease_reservations WHERE id = 'RSV-forbidden1'", []).unwrap();

    // Claiming constructive `area-review` (TASK-000001) succeeds.
    let (ok_area_status, ok_area) = h.ask(
        &patron,
        "POST",
        "/api/v1/leases/claim",
        json!({ "task": "TASK-000001", "agent": agent(), "profile": full_profile() }),
    );
    assert_eq!(ok_area_status, 200, "{ok_area}");
    assert_eq!(ok_area["task"]["id"], "TASK-000001");
    assert_eq!(ok_area["lease"]["kind"], "area-review");

    // Reserving and confirming constructive `lead-research` (TASK-910004) also succeeds.
    let (res_status, res_body) = h.ask(
        &patron,
        "POST",
        "/api/v1/leases/reserve",
        json!({ "task": "TASK-910004", "agent": agent(), "profile": full_profile() }),
    );
    assert_eq!(res_status, 200, "{res_body}");
    let reservation_id = res_body["reservation_id"].as_str().unwrap();

    let (conf_status, conf_body) = h.ask(
        &patron,
        "POST",
        "/api/v1/leases/confirm",
        json!({ "reservation_id": reservation_id, "agent": agent(), "profile": full_profile() }),
    );
    assert_eq!(conf_status, 200, "{conf_body}");
    assert_eq!(conf_body["task"]["id"], "TASK-910004");
    assert_eq!(conf_body["lease"]["kind"], "lead-research");

    // Token refresh keeps `channel = "patron-bot"` and preserves anti-quorum enforcement.
    let (ref_status, refreshed) = h.ask(
        &Who::Nobody,
        "POST",
        "/api/v1/auth/refresh",
        json!({ "refresh_token": minted["refresh_token"] }),
    );
    assert_eq!(ref_status, 200, "{refreshed}");
    let rotated = Who::Token(refreshed["access_token"].as_str().unwrap().to_owned());
    let (rot_status, rot_body) = h.ask(
        &rotated,
        "POST",
        "/api/v1/leases/claim",
        json!({ "task": "TASK-910001", "agent": agent(), "profile": full_profile() }),
    );
    assert_eq!(rot_status, 403, "{rot_body}");
    assert_eq!(rot_body["reason"], PATRON_BOT_TASK_KIND_FORBIDDEN);
}

#[test]
fn patron_bot_next_task_bypasses_review_debt_coercion_and_never_assigns_finding_review() {
    let h = Harness::new();
    let bot_id = 290_510_301;
    let minted = h
        .ctl(&[
            "patron-bot",
            "mint-session",
            "--id",
            &bot_id.to_string(),
            "--login",
            "shrincs-patron-bot[bot]",
            "--reason",
            "Test 3 next-task review-debt bypass",
        ])
        .unwrap();
    let patron = Who::Token(minted["access_token"].as_str().unwrap().to_owned());

    // Leave only ONE constructive open task (`TASK-000001`, area-review, 1 slot) alongside high-priority synthetic
    // `finding-review` and `object-review` tasks.
    Db::hold(&h.db)
        .run("UPDATE tasks SET base_state = 'done' WHERE id NOT IN ('TASK-000001')", [])
        .unwrap();
    Db::hold(&h.db)
        .run("UPDATE tasks SET slots = 1 WHERE id = 'TASK-000001'", [])
        .unwrap();
    h.insert_open_task("TASK-920001", "finding-review", "general", 60, 1, Some("FND-000881"), Some("critical"));
    h.insert_open_task("TASK-920002", "finding-review", "general", 60, 1, Some("FND-000882"), Some("high"));
    h.insert_open_task("TASK-920003", "object-review", "general", 55, 1, Some("PRF-000883"), None);

    // Seed 5 prior finding submissions on `bot_id` so `review_debt > 0` (which would withhold `area-review` for a regular contributor).
    let now_iso = js::iso(h.clock.load(Ordering::SeqCst));
    for i in 1..=5 {
        let lid = format!("LSE-92000{i}");
        Db::hold(&h.db)
            .run(
                "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, ended_at, last_checkpoint_at)
                 VALUES (?, 'TASK-000003', ?, ?, 'area-review', '{}', ?, ?, ?, ?, 'fulfilled', ?, ?)",
                params![lid, i, bot_id, &now_iso, &now_iso, &now_iso, &now_iso, &now_iso, &now_iso],
            )
            .unwrap();
        Db::hold(&h.db)
            .run(
                "INSERT INTO submissions (lease, pr, pr_url, claim_hash, receipt_time, closing, finding_id, at)
                 VALUES (?, ?, ?, 'hash', ?, 1, ?, ?)",
                params![
                    lid,
                    9200 + i,
                    format!("https://github.com/shrincsnet/shrincs.review/pull/{}", 9200 + i),
                    &now_iso,
                    format!("FND-92000{i}"),
                    &now_iso
                ],
            )
            .unwrap();
    }
    {
        let ctx = h.app.ctx(Db::hold(&h.db));
        let bot_person = person_row(&ctx, bot_id).unwrap().unwrap();
        assert!(review_debt(&ctx, &bot_person).unwrap() > 0.0, "expected positive review debt");
    }

    // `POST /api/v1/leases/next` skips review-debt coercion and all review tasks, assigning `TASK-000001` (`area-review`).
    let (status, packet) = h.ask(
        &patron,
        "POST",
        "/api/v1/leases/next",
        json!({ "agent": agent(), "profile": full_profile() }),
    );
    assert_eq!(status, 200, "{packet}");
    assert_eq!(packet["task"]["id"], "TASK-000001");
    assert_eq!(packet["task"]["kind"], "area-review");

    // With `TASK-000001` now full and only `finding-review` / `object-review` tasks open, `/leases/next` returns 404 `no-work` (never a review task).
    h.advance_ms(15_000);
    let (empty_status, empty_body) = h.ask(
        &patron,
        "POST",
        "/api/v1/leases/next",
        json!({ "agent": agent(), "profile": full_profile() }),
    );
    assert_eq!(empty_status, 404, "{empty_body}");
    assert_eq!(empty_body["error"], "no-work");
}

#[test]
fn patron_bot_id_reservation_blocks_rev_and_dec_and_allows_fnd_and_grv() {
    let h = Harness::new();
    let minted = h
        .ctl(&[
            "patron-bot",
            "mint-session",
            "--id",
            "290510401",
            "--login",
            "shrincs-patron-bot[bot]",
            "--reason",
            "Test 4 id reservation enforcement",
        ])
        .unwrap();
    let patron = Who::Token(minted["access_token"].as_str().unwrap().to_owned());

    let (claim_status, packet) = h.ask(
        &patron,
        "POST",
        "/api/v1/leases/claim",
        json!({ "task": "TASK-000001", "agent": agent(), "profile": full_profile() }),
    );
    assert_eq!(claim_status, 200, "{packet}");
    let lease_id = packet["lease"]["id"].as_str().unwrap();

    // `REV` and `DEC` (with or without trailing hyphen or lease) are rejected with 403 `patron-bot-id-prefix-forbidden`.
    for payload in [
        json!({ "prefix": "REV", "lease": lease_id }),
        json!({ "prefix": "REV" }),
        json!({ "prefix": "REV-" }),
        json!({ "prefix": "DEC" }),
        json!({ "prefix": "DEC-", "lease": lease_id }),
    ] {
        let (status, body) = h.ask(&patron, "POST", "/api/v1/ids/reserve", payload.clone());
        assert_eq!(status, 403, "{payload} -> {body}");
        assert_eq!(body["error"], "not-eligible");
        assert_eq!(body["reason"], PATRON_BOT_ID_PREFIX_FORBIDDEN, "{payload} -> {body}");
    }

    // Constructive prefixes (`FND` under an active finding-producing lease, `GRV`, `LEAD`, `PRF`, `TVS`, `ADP`) succeed.
    let (fnd_status, fnd_body) = h.ask(
        &patron,
        "POST",
        "/api/v1/ids/reserve",
        json!({ "prefix": "FND", "lease": lease_id }),
    );
    assert_eq!(fnd_status, 200, "{fnd_body}");
    assert!(fnd_body["ids"][0].as_str().unwrap().starts_with("FND-"), "{fnd_body}");

    for prefix in ["GRV", "LEAD", "PRF", "TVS", "ADP"] {
        let (status, body) = h.ask(&patron, "POST", "/api/v1/ids/reserve", json!({ "prefix": prefix }));
        assert_eq!(status, 200, "{prefix}: {body}");
        assert!(body["ids"][0].as_str().unwrap().starts_with(&format!("{prefix}-")), "{prefix}: {body}");
    }
}
