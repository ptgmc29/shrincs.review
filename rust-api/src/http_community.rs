//! Public community reads (ADRs 0016, 0025, 0039). An unknown subject still
//! has an empty public view.
use crate::{
    app::{CACHE_MS, Lane, Route, cached, plain, public_read}, context::Ctx, http_boundary::{Reply, TaskRequest}, js,
    implementers::{EntryFilter, all_entries, context_index as context_ids, paginate_watch_items, parse_scope, parse_watch_filter, read_index, snapshot_section, subject_view, watch_items, watch_json_items, watch_rss},
    questions::{how_to_ask, question_view_by_id, question_views_page_filtered, queue_view}, snapshot::follow_up_items_page, util::{Object, Res},
};
use parking_lot::Mutex;
use regex::Regex;
use serde_json::{Value, json};
use std::{collections::HashMap, sync::{Arc, LazyLock}};

pub const ROUTES: &[Route] = &[
    cached("/api/v1/follow-ups", Lane::Read, follow_ups),
    cached("/api/v1/implementer", Lane::Read, implementer),
    cached("/api/v1/implementer/subjects/:id", Lane::Read, subject),
    // Calls `app::public_read` and caches by `(id, target, offset, limit, sort)` so `cursor` and `sort` never collide.
    plain("GET", "/api/v1/questions", Lane::Read, questions),
    cached("/api/v1/questions/:id", Lane::Read, question),
    cached("/api/v1/implementer/focus", Lane::Read, focus),
    cached("/api/v1/implementer/context-index", Lane::Read, context_index),
    cached("/api/v1/questions/queue", Lane::Read, question_queue),
    // Calls `app::public_read` itself.
    plain("GET", "/api/v1/implementer/watch", Lane::Read, watch),
];

/// `{ generated_at, ...body }`
fn generated(ctx: &Ctx, body: Value) -> Object {
    let mut out = Object::new();
    out.insert("generated_at".into(), ctx.now_iso().into());
    if let Value::Object(body) = body {
        out.extend(body);
    }
    out
}

/// Default page size for opt-in GET /api/v1/follow-ups pagination when `offset` is given without `limit`.
const FOLLOW_UPS_PAGE_DEFAULT: usize = 100;
/// Maximum accepted `limit` for opt-in GET /api/v1/follow-ups pagination.
const FOLLOW_UPS_PAGE_MAX: usize = 500;
/// Default page size for opt-in GET /api/v1/questions pagination when `offset` is given without `limit`.
pub const QUESTIONS_PAGE_DEFAULT: usize = 100;
/// Maximum accepted `limit` for opt-in GET /api/v1/questions pagination.
pub const QUESTIONS_PAGE_MAX: usize = 500;

/// Opt-in pagination, (offset, limit); absent or empty parameters keep the full unpaginated read. Or why it is refused.
fn page_params(c: &TaskRequest, default_limit: usize, max_limit: usize) -> Result<Option<(usize, usize)>, String> {
    let given = |k: &str| c.query(k).filter(|v| !v.is_empty());
    let whole = |v: &str| if v.bytes().all(|b| b.is_ascii_digit()) { js::to_number(v) } else { f64::NAN };
    let (limit, offset) = (given("limit"), given("offset"));
    if limit.is_none() && offset.is_none() {
        return Ok(None);
    }
    let limit = limit.map_or(default_limit as f64, whole);
    if !(1.0..=max_limit as f64).contains(&limit) {
        return Err(format!("limit: integer 1..{max_limit}"));
    }
    let offset = offset.map_or(0.0, whole);
    if !(0.0..=9_007_199_254_740_991.0).contains(&offset) {
        return Err("offset: integer >= 0".into());
    }
    Ok(Some((offset as usize, limit as usize)))
}

/// Opt-in follow-up pagination, (offset, limit); absent or empty parameters keep the full unpaginated read. Or why it is refused.
fn follow_up_page(c: &TaskRequest) -> Result<Option<(usize, usize)>, String> {
    page_params(c, FOLLOW_UPS_PAGE_DEFAULT, FOLLOW_UPS_PAGE_MAX)
}

/// Opt-in question pagination, (offset, limit); absent or empty parameters keep the full unpaginated read. Or why it is refused.
fn question_page(c: &TaskRequest) -> Result<Option<(usize, usize)>, String> {
    page_params(c, QUESTIONS_PAGE_DEFAULT, QUESTIONS_PAGE_MAX)
}

/// Optional `id` filter (a question ID); absent or empty keeps the full list.
fn question_id_filter(c: &TaskRequest) -> Result<Option<&str>, String> {
    let Some(id) = c.query("id").filter(|id| !id.is_empty()) else { return Ok(None) };
    let digits = id.strip_prefix("ASK-").unwrap_or("");
    if digits.len() >= 6 && digits.bytes().all(|b| b.is_ascii_digit()) { Ok(Some(id)) } else { Err("id: a question ID (ASK-000001)".into()) }
}

/// Optional `target` filter; absent or empty keeps the full list. A record or graph node ID, up to 126 characters: the longest
/// target a question may name (`TARGET_RE` of questions.rs).
fn target_filter(c: &TaskRequest) -> Result<Option<&str>, String> {
    let Some(target) = c.query("target").filter(|t| !t.is_empty()) else { return Ok(None) };
    let known = target.len() <= 126 && target.as_bytes()[0].is_ascii_alphanumeric() && target.bytes().all(|b| b.is_ascii_alphanumeric() || matches!(b, b'.' | b'_' | b'-'));
    if known { Ok(Some(target)) } else { Err("target: a record or graph node ID".into()) }
}

/// Optional `cursor` (`c<offset>`) for GET /api/v1/questions pagination, matching GET /api/v1/tasks.
fn question_cursor_offset(c: &TaskRequest) -> Result<Option<usize>, String> {
    static CURSOR: LazyLock<Regex> = LazyLock::new(|| Regex::new("^c([0-9]{1,9})$").unwrap());
    let Some(cursor) = c.query("cursor").filter(|v| !v.is_empty()) else { return Ok(None) };
    let Some(m) = CURSOR.captures(cursor) else { return Err("cursor: c<offset> from next_cursor".into()) };
    m[1].parse::<usize>().map(Some).map_err(|_| "cursor: c<offset> from next_cursor".into())
}

/// Optional `sort` (`oldest` | `newest`) for GET /api/v1/questions; defaults to oldest-first.
fn question_sort(c: &TaskRequest) -> Result<bool, String> {
    match c.query("sort").filter(|s| !s.is_empty()) {
        None | Some("oldest") => Ok(false),
        Some("newest") => Ok(true),
        Some(_) => Err("sort: oldest | newest".into()),
    }
}

/// Optional `state` (`open` | `closed` | `any` | specific live `task_state`) for GET /api/v1/questions.
fn question_state(c: &TaskRequest) -> Result<Option<&str>, String> {
    let Some(state) = c.query("state").filter(|s| !s.is_empty()) else { return Ok(None) };
    if state.eq_ignore_ascii_case("any") {
        return Ok(None);
    }
    match state {
        "open" | "closed" | "full" | "awaiting-outcome" | "paused" | "done" | "retired" => Ok(Some(state)),
        _ => Err("state: open | closed | any | full | awaiting-outcome | paused | done | retired".into()),
    }
}

fn refused(reason: &str) -> Res<Reply> {
    Ok(Reply::json(400, &json!({ "error": "invalid-input", "reason": reason })))
}

fn follow_ups(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    let (page, target) = match follow_up_page(c).and_then(|page| Ok((page, target_filter(c)?))) {
        Ok(v) => v,
        Err(reason) => return refused(&reason),
    };
    let (offset, limit) = page.unwrap_or((0, FOLLOW_UPS_PAGE_DEFAULT));
    let total = ctx.repo.as_deref().map_or(0, |repo| {
        let all = crate::snapshot::follow_ups(repo);
        match target {
            Some(t) => all.0.iter().filter(|l| l.source == t || l.targets.iter().any(|x| x == t)).count(),
            None => all.0.len(),
        }
    });
    let follow_ups = follow_up_items_page(ctx, offset, limit, target);
    let next = offset.saturating_add(follow_ups.len());
    let next_offset = (next < total).then_some(next);
    let proposals = all_entries(ctx, EntryFilter::Kind("focus"))?.into_iter().map(|e| {
        let task = e.round_task.clone();
        let mut out = json!(e);
        out["state"] = if task.as_ref().is_some_and(|t| !t.is_empty()) { "open" } else { "proposed" }.into();
        out["task"] = json!(task);
        out["priority"] = true.into();
        out
    }).collect::<Vec<_>>();
    Ok(Reply::json(200, &generated(ctx, json!({
        "total": total, "offset": offset, "limit": limit, "next_offset": next_offset,
        "follow_ups": follow_ups, "priority_proposals": proposals,
    })).into()))
}
fn implementer(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    let mut out = generated(ctx, snapshot_section(ctx)?);
    out.insert("reads".into(), read_index());
    Ok(Reply::json(200, &out.into()))
}
fn subject(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    Ok(Reply::json(200, &subject_view(ctx, c.param("id"), None)?))
}
const QUESTIONS_CACHE_MAX: usize = 256;

#[derive(Default)]
struct QuestionsCache(Mutex<HashMap<String, (i64, Arc<[u8]>)>>);

fn questions_cache_key(
    id: Option<&str>,
    target: Option<&str>,
    state: Option<&str>,
    offset: usize,
    limit: Option<usize>,
    newest_first: bool,
) -> String {
    format!(
        "{}|{}|{}|{}|{}|{}",
        id.unwrap_or(""),
        target.unwrap_or(""),
        state.unwrap_or(""),
        offset,
        limit.map_or_else(|| "all".into(), |n| n.to_string()),
        if newest_first { "newest" } else { "oldest" },
    )
}

fn questions(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    public_read(ctx, c)?;
    let page = match question_page(c) { Ok(page) => page, Err(reason) => return refused(&reason) };
    let cursor = match question_cursor_offset(c) { Ok(cursor) => cursor, Err(reason) => return refused(&reason) };
    if cursor.is_some() && c.query("offset").is_some_and(|v| !v.is_empty()) {
        return refused("offset and cursor cannot both be set");
    }
    let newest_first = match question_sort(c) { Ok(newest) => newest, Err(reason) => return refused(&reason) };
    let state = match question_state(c) { Ok(state) => state, Err(reason) => return refused(&reason) };
    let target = match target_filter(c) { Ok(target) => target, Err(reason) => return refused(&reason) };
    let id = match question_id_filter(c) { Ok(id) => id, Err(reason) => return refused(&reason) };
    let (offset, limit) = match (page, cursor) {
        (Some((_, limit)), Some(offset)) => (offset, Some(limit)),
        (Some((offset, limit)), None) => (offset, Some(limit)),
        (None, Some(offset)) => (offset, Some(QUESTIONS_PAGE_DEFAULT)),
        (None, None) => (0, None),
    };
    let key = questions_cache_key(id, target, state, offset, limit, newest_first);
    let now = ctx.now();
    let cache = ctx.app.state.get(QuestionsCache::default);
    if let Some((at, body)) = cache.0.lock().get(&key).cloned() {
        let remaining = CACHE_MS - (now - at);
        if remaining > 0 {
            return Ok(Reply {
                status: 200,
                headers: vec![
                    ("content-type".into(), "application/json".into()),
                    ("cache-control".into(), format!("public, max-age={}", remaining.div_euclid(1000))),
                ],
                body,
                encoded: true,
            });
        }
    }
    let (total, items) = question_views_page_filtered(ctx, None, target, id, state, offset, limit, newest_first)?;
    let next = offset.saturating_add(items.len());
    let has_more = next < total;
    let mut body = json!({
        "total": total,
        "offset": offset,
        "next_offset": has_more.then_some(next),
        "next_cursor": has_more.then(|| format!("c{next}")),
        "questions": items,
        "ask": how_to_ask(ctx)?,
    });
    if let Some(limit) = limit {
        body["limit"] = limit.into();
    }
    let reply = Reply::json(200, &generated(ctx, body).into())
        .header("cache-control", format!("public, max-age={}", CACHE_MS / 1000));
    {
        let mut guard = cache.0.lock();
        if guard.len() >= QUESTIONS_CACHE_MAX {
            guard.retain(|_, (at, _)| now - *at < CACHE_MS);
            if guard.len() >= QUESTIONS_CACHE_MAX {
                guard.clear();
            }
        }
        guard.insert(key, (now, reply.body.clone()));
    }
    Ok(reply)
}
fn question(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    Ok(question_view_by_id(ctx, c.param("id"), None)?.map_or_else(|| Reply::json(404, &json!({ "error": "invalid-input", "reason": "not-found: question" })), |q| Reply::json(200, &q)))
}
fn focus(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    Ok(Reply::json(200, &json!({ "proposals": all_entries(ctx, EntryFilter::Kind("focus"))? })))
}
fn context_index(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    Ok(Reply::json(200, &generated(ctx, json!({ "context": context_ids(ctx)? })).into()))
}
fn question_queue(ctx: &Ctx, _: &TaskRequest) -> Res<Reply> {
    Ok(Reply::json(200, &generated(ctx, queue_view(ctx, None)?).into()))
}

fn watch(ctx: &Ctx, c: &TaskRequest) -> Res<Reply> {
    public_read(ctx, c)?;
    let scope = parse_scope(c.query("scope"))?;
    let is_rss = c.query("format") == Some("rss");
    let filter = parse_watch_filter(|k| c.query(k), is_rss)?;
    let all = watch_items(ctx, &scope, &filter)?;
    let reply = if is_rss {
        Reply::new(200, "application/rss+xml; charset=utf-8", watch_rss(&ctx.config.site_origin, &scope, &all, filter.limit))
    } else {
        let page = paginate_watch_items(all, filter.limit, filter.cursor.as_deref())?;
        let items = watch_json_items(ctx, &page.items);
        Reply::json_reply(&generated(ctx, json!({
            "scope": scope, "items": items, "next_cursor": page.next_cursor, "total_matching": page.total_matching,
        })).into())
    };
    Ok(reply.header("cache-control", "public, max-age=60"))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::http_boundary::RawRequest;

    fn request(query: &[(&str, &str)]) -> TaskRequest {
        TaskRequest {
            raw: RawRequest { method: "GET".into(), path: "/api/v1/questions".into(), query: String::new(), headers: vec![], body: vec![] },
            path: "/api/v1/questions".into(),
            query: query.iter().map(|(k, v)| ((*k).into(), (*v).into())).collect(),
            request_id: String::new(), params: vec![], charged: false, again: false, claim: None,
        }
    }

    #[test]
    fn question_reads_have_filters_and_pagination() {
        assert!(ROUTES.iter().any(|r| r.method == "GET" && r.path == "/api/v1/questions/:id"));
        assert_eq!(question_page(&request(&[])).unwrap(), None);
        assert_eq!(question_page(&request(&[("limit", ""), ("offset", "")])).unwrap(), None);
        assert_eq!(question_page(&request(&[("limit", "1")])).unwrap(), Some((0, 1)));
        assert_eq!(question_page(&request(&[("limit", "2"), ("offset", "3")])).unwrap(), Some((3, 2)));
        assert_eq!(question_page(&request(&[("offset", "3")])).unwrap(), Some((3, QUESTIONS_PAGE_DEFAULT)));
        assert_eq!(question_page(&request(&[("limit", "0")])).unwrap_err(), "limit: integer 1..500");
        assert_eq!(question_page(&request(&[("limit", "501")])).unwrap_err(), "limit: integer 1..500");
        assert_eq!(question_page(&request(&[("offset", "-1")])).unwrap_err(), "offset: integer >= 0");
        assert_eq!(question_page(&request(&[("offset", "9007199254740992")])).unwrap_err(), "offset: integer >= 0");

        assert_eq!(question_id_filter(&request(&[])).unwrap(), None);
        assert_eq!(question_id_filter(&request(&[("id", "")])).unwrap(), None);
        assert_eq!(question_id_filter(&request(&[("id", "ASK-000001")])).unwrap(), Some("ASK-000001"));
        assert_eq!(question_id_filter(&request(&[("id", "ASK-1")])).unwrap_err(), "id: a question ID (ASK-000001)");
    }
}
