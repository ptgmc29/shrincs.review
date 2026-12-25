// How long a content-sync import holds the writer, on a copy of a database into which the server has imported CONTENT once:
// each round loads CONTENT again (a new checkout, as every merge to main gives) and imports it as content sync does.
// It writes to DB: give it a copy. AUTO_REVIEW=1 turns automatic review on, as in production. SPLIT=1 imports as content sync
// does now: the rows with the content, then each step in a writer hold of its own; the longest hold is what requests wait for.
//   cargo run --release --example import_time -- DB CONTENT [ROUNDS]
#[global_allocator]
static ALLOC: mimalloc::MiMalloc = mimalloc::MiMalloc;
use serde_json::{Value, json};
use shrincs_api::{
    checker::loader, context::{App, CallError, Content, DiskLoader, Flags, Host, Outbound}, db::{Db, open_db, open_reader}, settle::{plan_settlement, post_settlement}, tasks::ImportStep, tasks::{IMPORT_STEPS, import_repo, import_rows, import_step, prepare_content_for_import}, audit::{AuditInput, append_audit},
};
use std::{path::Path, sync::{Arc, atomic::{AtomicI64, Ordering::SeqCst}}, time::{Instant, SystemTime}};
static NOW: AtomicI64 = AtomicI64::new(0);
static DRAWN: AtomicI64 = AtomicI64::new(0);
struct Fixed;
impl Host for Fixed {
    fn now(&self) -> i64 { NOW.load(SeqCst) }
    fn random(&self) -> f64 { 0.5 }
    fn random_bytes(&self, n: usize) -> Vec<u8> {
        let k = DRAWN.fetch_add(1, SeqCst) as u64;
        (0..n as u64).map(|i| ((k << 8 ^ i).wrapping_mul(0x9e37_79b9_7f4a_7c15).rotate_left(23).wrapping_mul(0xbf58_476d_1ce4_e5b9) >> 56) as u8).collect()
    }
}
struct Nothing;
impl Outbound for Nothing { fn call(&self, _: &str, _: &str, _: &[Value]) -> Result<Value, CallError> { unreachable!() } }
fn rss() -> u64 { std::fs::read_to_string("/proc/self/status").unwrap().lines().find_map(|l| l.strip_prefix("VmRSS:")?.trim().split(' ').next()?.parse::<u64>().ok()).unwrap() / 1024 }
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let (db, root) = (a[1].clone(), std::path::PathBuf::from(&a[2]));
    let rounds: usize = a.get(3).map_or(3, |n| n.parse().unwrap());
    NOW.store(SystemTime::now().duration_since(SystemTime::UNIX_EPOCH).unwrap().as_millis() as i64, SeqCst);
    std::thread::Builder::new().stack_size(64 << 20).spawn(move || {
        let load = || {
            let repo = loader::load_repo(&root).map_err(|e| format!("{e:?}")).unwrap();
            let policy = Arc::new(loader::load_policy(&root).unwrap());
            prepare_content_for_import(&repo, &policy);
            (Arc::new(repo), policy)
        };
        let (repo, policy) = load();
        let content = Content { policy, governance: loader::load_governance(&root).unwrap().into(), repo: Some(repo), repo_root: root.to_string_lossy().into() };
        let flags = Flags {
            auto_review: std::env::var("AUTO_REVIEW").is_ok().then(|| json!({ "functionName": "f", "model": "m", "limits": {}, "maxInFlight": 5 })),
            ..Default::default()
        };
        let app = Arc::new(App::new(Box::new(Fixed), Box::new(Nothing), Box::new(DiskLoader), Default::default(), Default::default(), flags, content));
        let writer = open_db(Some(Path::new(&db))).unwrap();
        let reader = open_reader(Path::new(&db)).unwrap();
        for round in 1..=rounds {
            let (repo, policy) = load();
            NOW.fetch_add(60_000, SeqCst);
            let before = rss();
            if std::env::var_os("SPLIT").is_some() {
                let t = Instant::now();
                let ctx = app.ctx(Db::hold(&writer)).staged();
                let res = app.publish(&ctx.db, || {
                    let ctx = &ctx.replace_content(|c| c.policy = policy.clone());
                    let res = import_rows(ctx, "content-sync", "system:content-sync", repo.clone(), None)?;
                    let e = append_audit(ctx, AuditInput { at: ctx.now_iso(), actor: "system:content-sync".into(), op: "content.sync", object: format!("round-{round}"),
                        new_state: Some("imported".into()), request_id: "content-sync".into(), data: json!(res), ..Default::default() })?;
                    Ok((res, ctx.content(), e.seq))
                }).unwrap();
                drop(ctx);
                let mut held = vec![("publish", t.elapsed().as_secs_f64() * 1e3)];
                let mut counts = vec![];
                for step in IMPORT_STEPS {
                    let plan = (step == ImportStep::Ledger).then(|| {
                        let t = Instant::now();
                        let ctx = app.ctx(Db::hold_reader(&reader));
                        let repo = ctx.repo.clone().unwrap();
                        let plan = plan_settlement(&ctx, &repo).unwrap();
                        ctx.db.end_snapshot();
                        held.push(("(ledger plan, no hold)", t.elapsed().as_secs_f64() * 1e3));
                        (repo, plan)
                    });
                    let t = Instant::now();
                    let ctx = app.ctx(Db::hold(&writer));
                    let n = match plan.map(|(repo, mut plan)| post_settlement(&ctx, &repo, &mut plan, "content-sync").unwrap()) {
                        Some(Some(n)) => n,
                        _ => import_step(&ctx, step, "content-sync", "system:content-sync", true).unwrap(),
                    };
                    counts.push(n);
                    drop(ctx);
                    held.push((step.name(), t.elapsed().as_secs_f64() * 1e3));
                }
                let max = held.iter().filter(|h| !h.0.starts_with('(')).map(|h| h.1).fold(0.0, f64::max);
                let total: f64 = held.iter().filter(|h| !h.0.starts_with('(')).map(|h| h.1).sum();
                println!("== round {round} (split): longest hold {max:.0} ms, all holds {total:.0} ms; {}; imported {} synthesized {} ledger_posted {}; RSS {before} -> {} MiB",
                    held.iter().map(|(n, ms)| format!("{n} {ms:.0}")).collect::<Vec<_>>().join(", "), res.imported, counts[0], counts[3], rss());
                continue;
            }
            let db = Db::hold(&writer);
            let t = Instant::now();
            let ctx = app.ctx(db).staged();
            let ctx = ctx.replace_content(|c| c.policy = policy.clone());
            let res = ctx.db.tx(|| import_repo(&ctx, "content-sync", "system:content-sync", Some(repo.clone()), true)).unwrap();
            let held = t.elapsed().as_secs_f64() * 1e3;
            drop(ctx);
            println!("== round {round}: writer held {held:.0} ms; imported {} changed {} retired {} synthesized {} ledger_posted {}; RSS {before} -> {} MiB",
                res.imported, res.changed, res.retired, res.synthesized, res.ledger_posted, rss());
        }
    }).unwrap().join().unwrap();
}
