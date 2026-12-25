//! Content sync publishes an import's task rows with the content, then runs each later step in a writer hold of its own, and works
//! the ledger settlement out on a reader before it takes the writer (#132717). With nobody writing in between, that writes exactly
//! what one `import_repo` writes; a plan whose ledger rows moved is refused, and the caller settles on the writer instead.
mod common;

use common::{Clock, Env, NOW, Nobody, Temp, checkout, content_tree, hash_of_all_tables};
use shrincs_api::{
    checker::{loader, model::RepoContent},
    context::{ApiConfig, ApiSecrets, App, Content, DiskLoader, Flags},
    db::{Db, Shared, open_db, open_reader, params},
    ops::{LedgerInput, post_ledger},
    settle::{plan_settlement, post_settlement, post_settlement_part},
    tasks::{IMPORT_STEPS, ImportResult, ImportStep, import_repo, import_rows, import_step, prepare_content_for_import},
};
use std::{path::Path, sync::{Arc, atomic::AtomicI64}};

const FINDER: i64 = 9001;
const REVIEWER_A: i64 = 9101;
const REVIEWER_B: i64 = 9102;

/// The fixture, imported into a database file (a reader needs one), with the finder as a person.
fn env_on_file(path: &Path) -> (Env, Shared) {
    let root = common::fixture();
    let repo = Arc::new(loader::load_repo(&root).unwrap());
    let content = Content {
        policy: loader::load_policy(checkout()).unwrap().into(), governance: loader::load_governance(&root).unwrap().into(), repo: Some(repo.clone()),
        repo_root: root.to_str().unwrap().into(),
    };
    let clock = Arc::new(AtomicI64::new(NOW));
    let app = Arc::new(App::new(Box::new(Clock(clock.clone())), Box::new(Nobody), Box::new(DiskLoader), ApiConfig { admin_http_controls: true, ..Default::default() },
        ApiSecrets { internal_hmac_key: "hmac".into(), address_hash_key: "addr".into(), bot_request_key: "bot".into(), ..ApiSecrets::default() }, Flags::default(), content));
    let db = open_db(Some(path)).unwrap();
    import_repo(&app.ctx(Db::hold(&db)), "startup", "system:import", Some(repo), true).unwrap();
    let env = Env { app, db, clock };
    add_person(&env, FINDER, "finder");
    let reader = open_reader(path).unwrap();
    (env, reader)
}

fn add_person(env: &Env, id: i64, login: &str) {
    Db::hold(&env.db).run(
        "INSERT INTO people (id, login, created_at, tier_inputs, updated_at)
         VALUES (?, ?, '2026-01-01T00:00:00Z', '{\"entry_bar_met\":true,\"account_age_days\":0,\"contributions\":0,\"distinct_months\":0,\"window_days\":365}', '2026-01-01T00:00:00Z')",
        params![id, login],
    ).unwrap();
}

/// The fixture plus a finding with two independent valid reviews (so it is accepted and settles), one follow-up and one new task.
fn content_v2(root: &Path) -> RepoContent {
    content_tree(root, Some("TASK-000900"));
    let finding_path = root.join("findings/FND-000001/finding.md");
    let text = std::fs::read_to_string(&finding_path).unwrap();
    let close = text.find("\n---\n").expect("finding front matter");
    let inserted = "\nfollow_ups:\n  - title: \"Can a restore reuse the one-time key after a restart?\"\n    question: \"Does restoring a signer backup and signing the same message reuse the key?\"";
    std::fs::write(&finding_path, format!("{}{inserted}\n{}", &text[..close], &text[close + 1..])).unwrap();
    let reviews = root.join("findings/FND-000001/reviews");
    std::fs::create_dir_all(&reviews).unwrap();
    for (id, reviewer) in [("REV-000001", REVIEWER_A), ("REV-000002", REVIEWER_B)] {
        std::fs::write(
            reviews.join(format!("{id}.md")),
            format!(
                "---\nid: {id}\ntype: review\nsubject: FND-000001\nauthors: [{reviewer}]\ncreated: \"2026-12-05\"\nverdict: valid\n\
                 severity_assessment: {{ level: medium }}\nreview_round: 1\n\
                 agent: {{ tool: fixture, model: fixture, autonomy: manual, operator_reviewed: true, protocol_version: \"0.1.0\" }}\n---\n\
                 Independent reproduction of the counter rollback.\n"
            ),
        )
        .unwrap();
    }
    loader::load_repo(root).unwrap()
}

/// As content sync did before: the whole import in one transaction.
fn import_whole(env: &Env, root: &Path, repo: Arc<RepoContent>) -> ImportResult {
    let policy = Arc::new(loader::load_policy(root).unwrap());
    prepare_content_for_import(&repo, &policy);
    let ctx = env.app.ctx(Db::hold(&env.db)).staged().replace_content(|c| (c.policy, c.repo_root) = (policy, root.to_string_lossy().into()));
    let res = ctx.db.tx(|| import_repo(&ctx, "content-sync", "system:content-sync", Some(repo), true)).unwrap();
    // As content sync does, the staged content comes into force.
    let content = ctx.content();
    drop(ctx);
    *env.app.content.write() = content;
    res
}

/// As content sync does now: the rows with the content, then `steps` in holds of their own.
fn import_rows_then(env: &Env, root: &Path, repo: Arc<RepoContent>, steps: &[ImportStep]) -> (ImportResult, Vec<i64>) {
    let policy = Arc::new(loader::load_policy(root).unwrap());
    prepare_content_for_import(&repo, &policy);
    let ctx = env.app.ctx(Db::hold(&env.db)).staged().replace_content(|c| (c.policy, c.repo_root) = (policy, root.to_string_lossy().into()));
    let res = import_rows(&ctx, "content-sync", "system:content-sync", repo, None).unwrap();
    let content = ctx.content();
    drop(ctx);
    *env.app.content.write() = content;
    let counts = steps.iter().map(|&step| import_step(&env.app.ctx(Db::hold(&env.db)), step, "content-sync", "system:content-sync", true).unwrap()).collect();
    (res, counts)
}

fn hash(env: &Env) -> String {
    hash_of_all_tables(&Db::hold(&env.db))
}

#[test]
fn the_import_in_steps_writes_what_one_import_writes() {
    let tmp = Temp::new();
    let root = tmp.join("content");
    let (env_whole, env_steps) = (Env::new(), Env::new());
    for env in [&env_whole, &env_steps] {
        add_person(env, FINDER, "finder");
    }
    let whole = import_whole(&env_whole, &root, Arc::new(content_v2(&root)));
    let (rows, counts) = import_rows_then(&env_steps, &root, Arc::new(content_v2(&root)), &IMPORT_STEPS);
    assert_eq!(whole.imported, 1, "TASK-000900 imported");
    assert!(whole.synthesized >= 1 && whole.ledger_posted >= 1, "synthesized {} posted {}", whole.synthesized, whole.ledger_posted);
    assert_eq!((rows.imported, rows.changed, rows.retired), (whole.imported, whole.changed, whole.retired));
    let at = |step| IMPORT_STEPS.iter().position(|s| *s == step).unwrap();
    assert_eq!(counts[at(ImportStep::Synthesize)], whole.synthesized);
    assert_eq!(counts[at(ImportStep::Ledger)], whole.ledger_posted);
    assert_eq!(hash(&env_whole), hash(&env_steps), "the import in steps wrote other rows than the import in one");
    // Again, with nothing new: neither writes anything.
    let before = hash(&env_steps);
    let (_, again) = import_rows_then(&env_steps, &root, Arc::new(content_v2(&root)), &IMPORT_STEPS);
    assert_eq!(again[at(ImportStep::Synthesize)], 0);
    assert_eq!(again[at(ImportStep::Ledger)], 0);
    assert_eq!(hash(&env_steps), before, "a second import of the same content wrote rows");
}

#[test]
fn a_settlement_planned_on_a_reader_posts_what_settle_ledger_posts() {
    let tmp = Temp::new();
    let root = tmp.join("content");
    let (env_a, _) = env_on_file(&tmp.join("a.db"));
    let (env_b, reader_b) = env_on_file(&tmp.join("b.db"));
    let before_ledger: Vec<ImportStep> = IMPORT_STEPS.iter().copied().take_while(|s| *s != ImportStep::Ledger).collect();
    import_rows_then(&env_a, &root, Arc::new(content_v2(&root)), &before_ledger);
    import_rows_then(&env_b, &root, Arc::new(content_v2(&root)), &before_ledger);
    assert_eq!(hash(&env_a), hash(&env_b));

    let on_writer = import_step(&env_a.app.ctx(Db::hold(&env_a.db)), ImportStep::Ledger, "content-sync", "system:content-sync", true).unwrap();
    let plan = {
        let ctx = env_b.app.ctx(Db::hold_reader(&reader_b));
        let repo = ctx.repo.clone().unwrap();
        (plan_settlement(&ctx, &repo).unwrap(), repo)
    };
    assert_eq!(plan.0.len() as i64, on_writer);
    let mut plan = plan;
    let posted = post_settlement(&env_b.app.ctx(Db::hold(&env_b.db)), &plan.1, &mut plan.0, "content-sync").unwrap();
    assert!(on_writer >= 1, "the accepted finding settles");
    assert_eq!(posted, Some(on_writer));
    assert_eq!(hash(&env_a), hash(&env_b), "the planned settlement posted other rows than settle_ledger");
    // The plan left the settlement cache as settle_ledger leaves it: settling again on the writer posts nothing.
    for env in [&env_a, &env_b] {
        assert_eq!(import_step(&env.app.ctx(Db::hold(&env.db)), ImportStep::Ledger, "content-sync", "system:content-sync", true).unwrap(), 0);
    }
    assert_eq!(hash(&env_a), hash(&env_b));
}

#[test]
fn a_plan_is_refused_once_the_ledger_rows_it_compared_with_moved() {
    let tmp = Temp::new();
    let root = tmp.join("content");
    let (env, reader) = env_on_file(&tmp.join("a.db"));
    let before_ledger: Vec<ImportStep> = IMPORT_STEPS.iter().copied().take_while(|s| *s != ImportStep::Ledger).collect();
    import_rows_then(&env, &root, Arc::new(content_v2(&root)), &before_ledger);
    let (mut plan, repo) = {
        let ctx = env.app.ctx(Db::hold_reader(&reader));
        let repo = ctx.repo.clone().unwrap();
        (plan_settlement(&ctx, &repo).unwrap(), repo)
    };
    assert!(!plan.is_empty());
    // A settled row of the finding is posted in between, as a settlement after an automatic review would.
    let entry = LedgerInput { person: FINDER, centipoints: 100.0, event: "finding-accepted".into(), subject: "FND-000001".into(), ..Default::default() };
    post_ledger(&env.app.ctx(Db::hold(&env.db)), &entry, "system:settle", "test", None).unwrap();
    let before = hash(&env);
    assert_eq!(post_settlement(&env.app.ctx(Db::hold(&env.db)), &repo, &mut plan, "content-sync").unwrap(), None, "a stale plan must not be posted");
    assert_eq!(hash(&env), before, "a refused plan wrote rows");
    // The caller then settles on the writer, against the ledger as it is, and the ledger is settled: once more posts nothing.
    let settle = || import_step(&env.app.ctx(Db::hold(&env.db)), ImportStep::Ledger, "content-sync", "system:content-sync", true).unwrap();
    settle();
    assert_eq!(settle(), 0);
}

#[test]
fn a_plan_posted_one_entry_at_a_time_posts_what_settle_ledger_posts() {
    let tmp = Temp::new();
    let root = tmp.join("content");
    let (env_a, _) = env_on_file(&tmp.join("a.db"));
    let (env_b, reader_b) = env_on_file(&tmp.join("b.db"));
    let before_ledger: Vec<ImportStep> = IMPORT_STEPS.iter().copied().take_while(|s| *s != ImportStep::Ledger).collect();
    import_rows_then(&env_a, &root, Arc::new(content_v2(&root)), &before_ledger);
    import_rows_then(&env_b, &root, Arc::new(content_v2(&root)), &before_ledger);
    let on_writer = import_step(&env_a.app.ctx(Db::hold(&env_a.db)), ImportStep::Ledger, "content-sync", "system:content-sync", true).unwrap();
    let (mut plan, repo) = {
        let ctx = env_b.app.ctx(Db::hold_reader(&reader_b));
        let repo = ctx.repo.clone().unwrap();
        (plan_settlement(&ctx, &repo).unwrap(), repo)
    };
    let mut parts = 0;
    while post_settlement_part(&env_b.app.ctx(Db::hold(&env_b.db)), &repo, &mut plan, 1, "content-sync").unwrap() == Some(false) {
        parts += 1;
    }
    assert_eq!((parts + 1, plan.posted() as i64), (on_writer.max(1), on_writer));
    assert_eq!(hash(&env_a), hash(&env_b), "the settlement posted in parts wrote other rows than settle_ledger");
    assert_eq!(import_step(&env_b.app.ctx(Db::hold(&env_b.db)), ImportStep::Ledger, "content-sync", "system:content-sync", true).unwrap(), 0);
}
