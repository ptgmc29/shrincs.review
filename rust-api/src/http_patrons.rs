//! Public Patron attribution reads (ADR 5101): purely corpus-derived from constructive records carrying valid `patron_funding`.
use crate::{
    app::{Lane, Route, cached},
    checker::{
        frontmatter::has_forbidden_chars,
        model::{FindingBundle, RecordFile, RepoContent},
    },
    context::Ctx,
    http_boundary::{Reply, TaskRequest},
    js,
    util::Res,
};
use serde::Serialize;
use serde_json::{Value, json};
use std::{
    collections::{BTreeMap, BTreeSet, HashMap, HashSet},
    sync::{Arc, LazyLock},
};

pub const ROUTES: &[Route] = &[
    cached("/api/v1/patrons", Lane::Read, list),
    cached("/api/v1/patrons/:id", Lane::Read, detail),
];

/// Constructive record kinds eligible for Patron compute attribution (ADR 5101).
/// Never includes `review` or `decision` records (anti-quorum defense-in-depth).
const CONSTRUCTIVE_KINDS: [&str; 7] = [
    "finding",
    "graveyard",
    "lead",
    "proof",
    "test-vector-set",
    "adapter",
    "coverage",
];

#[derive(Clone, Debug, Default, Serialize)]
pub struct PatronsTotals {
    pub patrons_count: usize,
    pub sponsored_records_count: usize,
    pub by_kind: BTreeMap<String, usize>,
}

#[derive(Clone, Debug, Serialize)]
pub struct PatronSummary {
    pub patron_id: String,
    pub handle: Option<String>,
    pub records_count: usize,
    pub total_share_bps: i64,
    pub providers: Vec<String>,
    pub by_kind: BTreeMap<String, usize>,
}

#[derive(Clone, Debug, Serialize)]
pub struct PatronRecord {
    pub id: String,
    pub kind: String,
    pub title: String,
    pub created: String,
    pub updated: String,
    pub provider: String,
    pub share_bps: i64,
    pub co_funded: bool,
}

#[derive(Clone, Debug, Serialize)]
pub struct PatronDetail {
    pub patron_id: String,
    pub handle: Option<String>,
    pub records_count: usize,
    pub total_share_bps: i64,
    pub providers: Vec<String>,
    pub by_kind: BTreeMap<String, usize>,
    pub records: Vec<PatronRecord>,
}

#[derive(Default)]
pub struct PatronsIndex {
    pub totals: PatronsTotals,
    pub patrons: Vec<PatronSummary>,
    pub details: HashMap<String, PatronDetail>,
}

struct ParsedShare {
    patron_id: String,
    share_bps: i64,
    handle: Option<String>,
}

struct ParsedFunding {
    provider: String,
    patrons: Vec<ParsedShare>,
}

#[derive(Default)]
struct PatronAcc {
    /// `(updated, id, handle)` for the latest non-empty handle ordered by `(updated, id)`.
    latest_handle: Option<(String, String, String)>,
    total_share_bps: i64,
    providers: BTreeSet<String>,
    by_kind: BTreeMap<String, usize>,
    records: Vec<PatronRecord>,
}

/// Validates `^PAT-\d{6,}$` (ASCII digits).
pub fn is_valid_patron_id(id: &str) -> bool {
    id.strip_prefix("PAT-")
        .is_some_and(|digits| digits.len() >= 6 && digits.bytes().all(|b| b.is_ascii_digit()))
}

/// Validates `^[a-z0-9][a-z0-9-]{1,31}$`.
fn is_valid_provider(provider: &str) -> bool {
    let bytes = provider.as_bytes();
    (2..=32).contains(&bytes.len())
        && (bytes[0].is_ascii_lowercase() || bytes[0].is_ascii_digit())
        && bytes[1..]
            .iter()
            .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || *b == b'-')
}

fn parse_patron_funding(r: &RecordFile) -> Option<ParsedFunding> {
    let Value::Object(pf) = r.get("patron_funding")? else {
        return None;
    };
    if !pf.keys().all(|k| matches!(k.as_str(), "provider" | "patrons")) {
        return None;
    }
    let provider = pf.get("provider")?.as_str()?;
    if !is_valid_provider(provider) {
        return None;
    }
    let patrons_arr = pf.get("patrons")?.as_array()?;
    if !(1..=32).contains(&patrons_arr.len()) {
        return None;
    }
    let mut seen = HashSet::with_capacity(patrons_arr.len());
    let mut sum: i64 = 0;
    let mut patrons = Vec::with_capacity(patrons_arr.len());
    for entry in patrons_arr {
        let rec = entry.as_object()?;
        if !rec
            .keys()
            .all(|k| matches!(k.as_str(), "patron_id" | "share_bps" | "handle"))
        {
            return None;
        }
        let patron_id = rec.get("patron_id")?.as_str()?;
        if !is_valid_patron_id(patron_id) || !seen.insert(patron_id) {
            return None;
        }
        let bps_val = rec.get("share_bps")?;
        let share_bps = bps_val
            .as_i64()
            .or_else(|| bps_val.as_f64().filter(|n| n.fract() == 0.0).map(|n| n as i64))?;
        if !(1..=10_000).contains(&share_bps) {
            return None;
        }
        sum += share_bps;
        let handle = match rec.get("handle") {
            None | Some(Value::Null) => None,
            Some(Value::String(s)) => {
                if js::trim(s).is_empty() || js::points(s) > 64 || has_forbidden_chars(s) {
                    return None;
                }
                Some(s.clone())
            }
            Some(_) => return None,
        };
        patrons.push(ParsedShare {
            patron_id: patron_id.to_owned(),
            share_bps,
            handle,
        });
    }
    if sum != 10_000 {
        return None;
    }
    Some(ParsedFunding {
        provider: provider.to_owned(),
        patrons,
    })
}

fn is_redacted_finding(b: &FindingBundle) -> bool {
    b.decisions
        .iter()
        .any(|d| d.str("kind") == Some("redaction") || d.str("outcome") == Some("redacted"))
}

pub fn build_patrons_index(repo: &RepoContent) -> PatronsIndex {
    let mut totals = PatronsTotals::default();
    let mut acc_by_id: HashMap<String, PatronAcc> = HashMap::new();

    let mut visit = |r: &RecordFile, kind: &str| {
        if !CONSTRUCTIVE_KINDS.contains(&kind) {
            return;
        }
        let recorded_type = r.str("type");
        if matches!(recorded_type, Some("review" | "decision")) {
            return;
        }
        let valid_kind = if kind == "coverage" {
            matches!(recorded_type, None | Some("coverage"))
        } else {
            recorded_type == Some(kind)
        };
        if !valid_kind {
            return;
        }
        let id = r.id();
        if id.is_empty() || has_forbidden_chars(id) {
            return;
        }
        let Some(pf) = parse_patron_funding(r) else {
            return;
        };

        let created = r.str("created").unwrap_or("").to_owned();
        let updated = r
            .str("updated")
            .filter(|s| !s.is_empty())
            .unwrap_or(&created)
            .to_owned();
        let title = r
            .str("title")
            .filter(|s| !js::trim(s).is_empty())
            .unwrap_or(id)
            .to_owned();
        let co_funded = pf.patrons.len() > 1;

        totals.sponsored_records_count += 1;
        *totals.by_kind.entry(kind.to_owned()).or_insert(0) += 1;

        for share in pf.patrons {
            let acc = acc_by_id.entry(share.patron_id).or_default();
            acc.total_share_bps += share.share_bps;
            acc.providers.insert(pf.provider.clone());
            *acc.by_kind.entry(kind.to_owned()).or_insert(0) += 1;
            if let Some(handle) = share.handle {
                let wins = match &acc.latest_handle {
                    None => true,
                    Some((best_updated, best_id, _)) => {
                        (updated.as_str(), id) >= (best_updated.as_str(), best_id.as_str())
                    }
                };
                if wins {
                    acc.latest_handle = Some((updated.clone(), id.to_owned(), handle));
                }
            }
            acc.records.push(PatronRecord {
                id: id.to_owned(),
                kind: kind.to_owned(),
                title: title.clone(),
                created: created.clone(),
                updated: updated.clone(),
                provider: pf.provider.clone(),
                share_bps: share.share_bps,
                co_funded,
            });
        }
    };

    for b in repo.findings.iter().filter(|b| !is_redacted_finding(b)) {
        visit(&b.finding, "finding");
    }
    for r in &repo.graveyard {
        visit(r, "graveyard");
    }
    for r in &repo.leads {
        visit(r, "lead");
    }
    for r in &repo.nodes {
        if let Some(kind @ ("proof" | "test-vector-set" | "adapter")) = r.str("type") {
            visit(r, kind);
        }
    }
    for r in &repo.coverage {
        visit(r, "coverage");
    }

    totals.patrons_count = acc_by_id.len();
    let mut patrons = Vec::with_capacity(acc_by_id.len());
    let mut details = HashMap::with_capacity(acc_by_id.len());

    for (patron_id, mut acc) in acc_by_id {
        acc.records
            .sort_by(|a, b| b.created.cmp(&a.created).then_with(|| a.id.cmp(&b.id)));
        let handle = acc.latest_handle.map(|(_, _, h)| h);
        let records_count = acc.records.len();
        let providers: Vec<String> = acc.providers.into_iter().collect();
        patrons.push(PatronSummary {
            patron_id: patron_id.clone(),
            handle: handle.clone(),
            records_count,
            total_share_bps: acc.total_share_bps,
            providers: providers.clone(),
            by_kind: acc.by_kind.clone(),
        });
        details.insert(
            patron_id.clone(),
            PatronDetail {
                patron_id,
                handle,
                records_count,
                total_share_bps: acc.total_share_bps,
                providers,
                by_kind: acc.by_kind,
                records: acc.records,
            },
        );
    }

    patrons.sort_by(|a, b| {
        b.total_share_bps
            .cmp(&a.total_share_bps)
            .then_with(|| b.records_count.cmp(&a.records_count))
            .then_with(|| a.patron_id.cmp(&b.patron_id))
    });

    PatronsIndex {
        totals,
        patrons,
        details,
    }
}

fn patrons_index(ctx: &Ctx) -> Arc<PatronsIndex> {
    static EMPTY: LazyLock<Arc<PatronsIndex>> = LazyLock::new(|| Arc::new(PatronsIndex::default()));
    match &ctx.repo {
        Some(repo) => repo.memo.get(|| build_patrons_index(repo)),
        None => Arc::clone(&EMPTY),
    }
}

fn missing_patron() -> Reply {
    Reply::json(404, &json!({ "error": "invalid-input", "reason": "not-found: patron" }))
}

fn list(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    let idx = patrons_index(ctx);
    Ok(Reply::json(
        200,
        &json!({
            "generated_at": ctx.now_iso(),
            "totals": &idx.totals,
            "patrons": &idx.patrons,
        }),
    ))
}

fn detail(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    let id = c.param("id");
    if !is_valid_patron_id(id) {
        return Ok(missing_patron());
    }
    let idx = patrons_index(ctx);
    let Some(patron) = idx.details.get(id) else {
        return Ok(missing_patron());
    };
    Ok(Reply::json(200, &json!(patron)))
}
