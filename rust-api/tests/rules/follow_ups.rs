//! Follow-up leads, and the similarity of titles. The first line has the leads.
use serde_json::{Value, json};
use shrincs_api::{checker::{follow_ups as f, loader, model::RecordFile, text::tokens}, js};
use std::{path::Path, sync::Arc};

pub fn compare(lines: &[Value]) -> Vec<String> {
    let p = f::follow_up_policy(&loader::load_policy(super::checkout()).unwrap());
    let root = lines[0]["root"].as_str().unwrap();
    let leads: Value = f::derive_follow_ups(&loader::load_repo(Path::new(root)).unwrap()).iter().map(|d| json!({
        "id": d.id, "derived": true, "source": d.source, "source_path": d.source_path, "index": d.index, "title": d.title, "question": d.question, "why": d.why, "targets": d.targets, "severity_guess": d.severity_guess,
        "suggested_kind": d.suggested_kind, "credited": d.credited, "agent": d.agent, "created": d.created, "state": d.state, "promoted_to": d.promoted_to,
    })).collect();
    let mut out: Vec<String> = super::different("leads", &js::stringify(&lines[0]["leads"]), &js::stringify(&leads)).into_iter().collect();
    let task_files = [Arc::new(RecordFile { path: "tasks/TASK-046016.md".into(), body: String::new(), data: json!({ "id": "TASK-046016", "follow_up_min": 2, "follow_up_max": 2 }) })];
    let bounds = f::follow_up_task_bounds(&task_files);
    let bounds_got: Value = lines[0]["boundsCases"].as_array().unwrap().iter().map(|c| {
        let reason = c[0].as_str();
        let n = c[1].as_u64().unwrap() as usize;
        let mut data = json!({ "task": "TASK-046016", "follow_ups": vec![json!({}); n] });
        if let Some(r) = reason {
            data["reason_code"] = r.into();
        }
        let issues: Vec<Value> = f::check_follow_up_task_bounds("p.md", "graveyard", &data, &bounds).into_iter().map(|i| json!([i.rule, i.message])).collect();
        json!([c[0], n, issues])
    }).collect();
    out.extend(super::different("boundsCases", &js::stringify(&lines[0]["boundsCases"]), &js::stringify(&bounds_got)));
    out.extend(lines[1..].iter().filter_map(|c| {
        let (a, b) = (c[0].as_str().unwrap(), c[1].as_str().unwrap());
        let got = json!([a, b, f::normalise_text(a), tokens(a), js::num(f::jaccard(&tokens(a), &tokens(b))), f::similar(a, b, &p)]);
        super::different("pair", &js::stringify(c), &js::stringify(&got))
    }));
    out
}
