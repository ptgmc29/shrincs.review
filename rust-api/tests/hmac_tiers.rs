//! Integration tests for tiered `/internal/*` HMAC keys and strict per-tier route + event-type allowlists.
use serde_json::{Value, json};
use shrincs_api::{
    api_config::{Env, load_api_config},
    checker::{
        internal_hmac::{HEADER_DELIVERY, HEADER_SIGNATURE, HEADER_SIGNATURE_V2, HEADER_TIMESTAMP},
        loader,
    },
    context::{ApiConfig, ApiSecrets, App, CallError, Content, DiskLoader, Flags, Host, Outbound},
    db::{Db, Shared, open_db},
    http_boundary::{RawRequest, Reply},
    tasks::import_repo,
    util::hmac_hex,
};
use std::{
    path::PathBuf,
    sync::{
        Arc,
        atomic::{AtomicI64, AtomicUsize, Ordering::SeqCst},
    },
};

const NOW: i64 = 1_797_300_000_000;
const CORE_KEY: &str = "core-secret-key-0123456789";
const LLM_KEY: &str = "llm-secret-key-0123456789";
const MIRROR_KEY: &str = "mirror-secret-key-0123456789";

struct Clock(Arc<AtomicI64>);
impl Host for Clock {
    fn now(&self) -> i64 {
        self.0.load(SeqCst)
    }
    fn random(&self) -> f64 {
        0.5
    }
    fn random_bytes(&self, n: usize) -> Vec<u8> {
        static N: AtomicUsize = AtomicUsize::new(1);
        let k = N.fetch_add(1, SeqCst) as u8;
        vec![k; n]
    }
}

struct Nobody;
impl Outbound for Nobody {
    fn call(&self, dep: &str, func: &str, _: &[Value]) -> Result<Value, CallError> {
        Err(CallError::Other(json!({ "unexpected": format!("{dep}.{func}") })))
    }
}

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).parent().unwrap().to_path_buf()
}

struct TierEnv {
    app: Arc<App>,
    db: Shared,
}

impl TierEnv {
    fn new(llm: Option<&str>, mirror: Option<&str>) -> Self {
        let checkout = repo_root();
        let root = checkout.join("tests/fixtures/content");
        let policy = loader::load_policy(&checkout).unwrap();
        let governance = loader::load_governance(&root).unwrap();
        let repo = Arc::new(loader::load_repo(&root).unwrap());
        let content = Content {
            policy: Arc::new(policy),
            governance: Arc::new(governance),
            repo: Some(repo.clone()),
            repo_root: root.to_str().unwrap().into(),
        };
        let secrets = ApiSecrets {
            internal_hmac_key: CORE_KEY.into(),
            internal_hmac_key_llm: llm.map(str::to_owned),
            internal_hmac_key_mirror: mirror.map(str::to_owned),
            address_hash_key: "addr-key".into(),
            bot_request_key: "bot-key".into(),
        };
        let app = Arc::new(App::new(
            Box::new(Clock(Arc::new(AtomicI64::new(NOW)))),
            Box::new(Nobody),
            Box::new(DiskLoader),
            ApiConfig::default(),
            secrets,
            Flags::default(),
            content,
        ));
        let db = open_db(None).unwrap();
        import_repo(&app.ctx(Db::hold(&db)), "init", "system:import", Some(repo), true).unwrap();
        TierEnv { app, db }
    }

    fn signed_call(&self, key: &str, method: &str, path_with_query: &str, delivery: &str, body: &str) -> Reply {
        let ts = (NOW / 1000).to_string();
        let payload = format!("{ts}.{delivery}.{body}");
        let sig1 = format!("sha256={}", hmac_hex(key, &payload));
        let sig2 = format!("sha256={}", hmac_hex(key, format!("{}\n{path_with_query}\n{payload}", method.to_uppercase())));
        let (path, query) = match path_with_query.split_once('?') {
            Some((p, q)) => (p.to_owned(), q.to_owned()),
            None => (path_with_query.to_owned(), String::new()),
        };
        let headers = vec![
            ("content-type".into(), "application/json".into()),
            ("x-forwarded-for".into(), "198.51.100.10".into()),
            (HEADER_TIMESTAMP.into(), ts),
            (HEADER_DELIVERY.into(), delivery.into()),
            (HEADER_SIGNATURE.into(), sig1),
            (HEADER_SIGNATURE_V2.into(), sig2),
        ];
        let matched = self.app.route(method, &path);
        let raw = RawRequest {
            method: method.into(),
            path,
            query,
            headers,
            body: body.as_bytes().to_vec(),
        };
        self.app.run(matched, raw, Db::hold(&self.db))
    }

    fn delivery_exists(&self, id: &str) -> bool {
        Db::hold(&self.db).exists("SELECT 1 FROM deliveries WHERE id = ?", [id]).unwrap()
    }
}

fn json_body(r: &Reply) -> Value {
    serde_json::from_slice(&r.body).unwrap_or_else(|e| panic!("non-json reply ({}): {e}: {}", r.status, String::from_utf8_lossy(&r.body)))
}

fn assert_forbidden(r: &Reply, label: &str) {
    assert_eq!(r.status, 403, "{label}: expected 403, got {} body={}", r.status, String::from_utf8_lossy(&r.body));
    let v = json_body(r);
    assert_eq!(v["reason"], "internal-tier-forbidden", "{label}: body={v}");
}

#[test]
fn api_config_loads_optional_tiered_hmac_keys_and_ignores_empty() {
    let root = repo_root();
    let make = |extra: &[(&str, &str)]| -> Env {
        let mut env: Env = [
            ("CONTENT_ROOT", root.to_str().unwrap()),
            ("INTERNAL_HMAC_KEY", CORE_KEY),
            ("ADDRESS_HASH_KEY", "addr"),
            ("BOT_REQUEST_KEY", "bot"),
        ]
        .into_iter()
        .map(|(k, v)| (k.to_owned(), v.to_owned()))
        .collect();
        for (k, v) in extra {
            env.insert((*k).to_owned(), (*v).to_owned());
        }
        env
    };

    let absent = load_api_config(&make(&[]), &|_| {}).unwrap();
    assert_eq!(absent.secrets.internal_hmac_key, CORE_KEY);
    assert_eq!(absent.secrets.internal_hmac_key_llm, None);
    assert_eq!(absent.secrets.internal_hmac_key_mirror, None);

    let empty = load_api_config(&make(&[("INTERNAL_HMAC_KEY_LLM", ""), ("INTERNAL_HMAC_KEY_MIRROR", "")]), &|_| {}).unwrap();
    assert_eq!(empty.secrets.internal_hmac_key_llm, None);
    assert_eq!(empty.secrets.internal_hmac_key_mirror, None);

    let populated = load_api_config(&make(&[("INTERNAL_HMAC_KEY_LLM", LLM_KEY), ("INTERNAL_HMAC_KEY_MIRROR", MIRROR_KEY)]), &|_| {}).unwrap();
    assert_eq!(populated.secrets.internal_hmac_key_llm.as_deref(), Some(LLM_KEY));
    assert_eq!(populated.secrets.internal_hmac_key_mirror.as_deref(), Some(MIRROR_KEY));
}

#[test]
fn core_key_can_call_all_internal_routes_and_events() {
    let env = TierEnv::new(Some(LLM_KEY), Some(MIRROR_KEY));

    assert_eq!(env.signed_call(CORE_KEY, "GET", "/internal/orchestrator/research", "c-1", "").status, 200);
    assert_eq!(env.signed_call(CORE_KEY, "GET", "/internal/leases/reassignable", "c-2", "").status, 200);
    assert_eq!(env.signed_call(CORE_KEY, "GET", "/internal/people", "c-3", "").status, 200);
    assert_eq!(env.signed_call(CORE_KEY, "GET", "/internal/designations", "c-4", "").status, 200);
    assert_eq!(env.signed_call(CORE_KEY, "GET", "/internal/ids/held?holder=1", "c-5", "").status, 200);
    assert_eq!(env.signed_call(CORE_KEY, "GET", "/internal/leases/verify?lease=LSE-999999", "c-6", "").status, 200);
    assert_eq!(env.signed_call(CORE_KEY, "GET", "/api/v1/leases?include_grace=1", "c-7", "").status, 200);

    let cred = env.signed_call(CORE_KEY, "POST", "/internal/orchestrator/credential", "c-8", r#"{"run_id":"core-run-1"}"#);
    assert_eq!(cred.status, 200);

    let quota = env.signed_call(CORE_KEY, "POST", "/internal/quotas/consume", "c-9", r#"{"job_id":"job-core-1","person":1}"#);
    assert_ne!(quota.status, 401);
    assert_ne!(quota.status, 403);

    let inv = env.signed_call(CORE_KEY, "POST", "/internal/approvals/involvement", "c-10", r#"{"pr":1,"author":1,"approvers":[2]}"#);
    assert_eq!(inv.status, 200);

    let merged = env.signed_call(CORE_KEY, "POST", "/internal/events", "c-11", r#"{"type":"pr.merged","pr":42,"author":1}"#);
    assert_eq!(merged.status, 200);
    assert!(env.delivery_exists("c-11"));
}

#[test]
fn llm_key_strict_allowlist_and_forbid_others() {
    let env = TierEnv::new(Some(LLM_KEY), Some(MIRROR_KEY));

    // Allowed routes.
    assert_eq!(env.signed_call(LLM_KEY, "GET", "/internal/orchestrator/research", "l-1", "").status, 200);
    assert_eq!(env.signed_call(LLM_KEY, "GET", "/internal/leases/reassignable", "l-2", "").status, 200);
    assert_eq!(env.signed_call(LLM_KEY, "GET", "/internal/people", "l-3", "").status, 200);
    assert_eq!(env.signed_call(LLM_KEY, "POST", "/internal/orchestrator/credential", "l-4", r#"{"run_id":"llm-run-1"}"#).status, 200);

    // Allowed POST /internal/events types.
    let orch_ev = env.signed_call(
        LLM_KEY,
        "POST",
        "/internal/events",
        "l-5",
        r#"{"type":"orchestrator.run","run":{"id":"run-1","started_at":"2026-12-19T00:00:00Z","ended_at":"2026-12-19T00:01:00Z","trigger":"scheduled","actions":[]}}"#,
    );
    assert_ne!(orch_ev.status, 401);
    assert_ne!(orch_ev.status, 403);

    let ar_ev = env.signed_call(LLM_KEY, "POST", "/internal/events", "l-6", r#"{"type":"auto-review.result","finding":"FND-0001"}"#);
    assert_ne!(ar_ev.status, 401);
    assert_ne!(ar_ev.status, 403);

    // Forbidden POST /internal/events types (must 403 before recording delivery).
    for (i, ev_body) in [
        r#"{"type":"pr.merged","pr":10,"author":1}"#,
        r#"{"type":"pr.opened","pr":10,"author":1}"#,
        r#"{"type":"runner.attestation","job_id":"j1"}"#,
        r#"{"type":"mirror.feedback","mirror":"libshrincs"}"#,
        r#"{"type":"push","ref":"refs/heads/main"}"#,
        r#"{"type":"ledger.post","person":1,"centipoints":100}"#,
        r#"{"no_type":true}"#,
    ]
    .iter()
    .enumerate()
    {
        let del = format!("l-deny-ev-{i}");
        let r = env.signed_call(LLM_KEY, "POST", "/internal/events", &del, ev_body);
        assert_forbidden(&r, ev_body);
        assert!(!env.delivery_exists(&del), "disallowed event must not claim delivery {del}");
    }

    // Forbidden non-event routes.
    assert_forbidden(&env.signed_call(LLM_KEY, "POST", "/internal/quotas/consume", "l-deny-q", r#"{"job_id":"j","person":1}"#), "quotas/consume");
    assert!(!env.delivery_exists("l-deny-q"));
    assert_forbidden(&env.signed_call(LLM_KEY, "GET", "/internal/leases/verify?lease=LSE-1", "l-deny-v", ""), "leases/verify");
    assert_forbidden(&env.signed_call(LLM_KEY, "GET", "/internal/ids/held?holder=1", "l-deny-h", ""), "ids/held");
    assert_forbidden(&env.signed_call(LLM_KEY, "GET", "/internal/designations", "l-deny-d", ""), "designations");
    assert_forbidden(&env.signed_call(LLM_KEY, "POST", "/internal/approvals/involvement", "l-deny-i", r#"{"pr":1,"author":1,"approvers":[2]}"#), "approvals/involvement");
    assert_forbidden(&env.signed_call(LLM_KEY, "GET", "/api/v1/leases?include_grace=1", "l-deny-g", ""), "leases include_grace");
}

#[test]
fn mirror_key_strict_allowlist_and_forbid_others() {
    let env = TierEnv::new(Some(LLM_KEY), Some(MIRROR_KEY));

    // Allowed routes.
    assert_eq!(env.signed_call(MIRROR_KEY, "GET", "/internal/people", "m-1", "").status, 200);
    assert_eq!(env.signed_call(MIRROR_KEY, "GET", "/api/v1/leases?include_grace=1", "m-2", "").status, 200);

    // Allowed POST /internal/events type: mirror.feedback.
    let fb = env.signed_call(MIRROR_KEY, "POST", "/internal/events", "m-3", r#"{"type":"mirror.feedback","mirror":"libshrincs"}"#);
    assert_ne!(fb.status, 401);
    assert_ne!(fb.status, 403);

    // Forbidden POST /internal/events types.
    for (i, ev_body) in [
        r#"{"type":"pr.merged","pr":10,"author":1}"#,
        r#"{"type":"pr.opened","pr":10,"author":1}"#,
        r#"{"type":"auto-review.result","finding":"FND-0001"}"#,
        r#"{"type":"orchestrator.run","run":{"id":"r1"}}"#,
        r#"{"type":"runner.attestation","job_id":"j1"}"#,
        r#"{"type":"ledger.post","person":1,"centipoints":100}"#,
        r#"{"missing_type":1}"#,
    ]
    .iter()
    .enumerate()
    {
        let del = format!("m-deny-ev-{i}");
        let r = env.signed_call(MIRROR_KEY, "POST", "/internal/events", &del, ev_body);
        assert_forbidden(&r, ev_body);
        assert!(!env.delivery_exists(&del), "disallowed event must not claim delivery {del}");
    }

    // Forbidden non-event routes.
    assert_forbidden(&env.signed_call(MIRROR_KEY, "POST", "/internal/orchestrator/credential", "m-deny-cred", r#"{"run_id":"m-run"}"#), "orchestrator/credential");
    assert!(!env.delivery_exists("m-deny-cred"));
    assert_forbidden(&env.signed_call(MIRROR_KEY, "POST", "/internal/quotas/consume", "m-deny-q", r#"{"job_id":"j","person":1}"#), "quotas/consume");
    assert!(!env.delivery_exists("m-deny-q"));
    assert_forbidden(&env.signed_call(MIRROR_KEY, "GET", "/internal/orchestrator/research", "m-deny-res", ""), "orchestrator/research");
    assert_forbidden(&env.signed_call(MIRROR_KEY, "GET", "/internal/leases/reassignable", "m-deny-rea", ""), "leases/reassignable");
    assert_forbidden(&env.signed_call(MIRROR_KEY, "GET", "/internal/leases/verify?lease=LSE-1", "m-deny-v", ""), "leases/verify");
    assert_forbidden(&env.signed_call(MIRROR_KEY, "GET", "/internal/ids/held?holder=1", "m-deny-h", ""), "ids/held");
    assert_forbidden(&env.signed_call(MIRROR_KEY, "GET", "/internal/designations", "m-deny-d", ""), "designations");
    assert_forbidden(&env.signed_call(MIRROR_KEY, "POST", "/internal/approvals/involvement", "m-deny-i", r#"{"pr":1,"author":1,"approvers":[2]}"#), "approvals/involvement");
}

#[test]
fn unconfigured_tier_keys_and_unknown_keys_return_401() {
    let env = TierEnv::new(None, None);
    let r_llm = env.signed_call(LLM_KEY, "GET", "/internal/people", "u-1", "");
    assert_eq!(r_llm.status, 401);
    assert_eq!(json_body(&r_llm)["reason"], "bad-signature");

    let r_mirror = env.signed_call(MIRROR_KEY, "POST", "/internal/events", "u-2", r#"{"type":"mirror.feedback"}"#);
    assert_eq!(r_mirror.status, 401);
    assert_eq!(json_body(&r_mirror)["reason"], "bad-signature");

    let r_unknown = env.signed_call("totally-wrong-key", "GET", "/internal/people", "u-3", "");
    assert_eq!(r_unknown.status, 401);
    assert_eq!(json_body(&r_unknown)["reason"], "bad-signature");
}
