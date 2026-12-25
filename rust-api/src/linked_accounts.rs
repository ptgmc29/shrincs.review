//! Linked accounts (REQ-593 rings/clusters, REQ-596 independence violations, REQ-204 conflicts register). One source for
//! settlement (a linked reviewer's own review payout is withheld) and derivation (a linked reviewer's review does not
//! count toward quorum, `DeriveContext.notCounted`).
use crate::{
    checker::{derive::ById, governance::second_account_target, model::{Records, RepoContent}},
    context::Ctx, controls::clusters, util::Res,
};
use serde_json::Value;
use std::{cell::RefCell, collections::{HashMap, HashSet}, rc::Rc, sync::Arc};

/// Directed (a, b) links plus symmetric cluster / second-account equivalence classes.
/// Cluster and second-account links hold both ways; a violation row holds reviewer to author.
pub struct LinkedAccounts {
    directed: HashSet<(i64, i64)>,
    /// Symmetric equivalence classes (flagged `cluster:*` + `second account of` pairs), transitively closed.
    symmetric: HashMap<i64, HashSet<i64>>,
}

impl LinkedAccounts {
    /// Whether `a` is linked to `b` (directed or symmetric, excluding self).
    pub fn linked(&self, a: i64, b: i64) -> bool {
        a != b && (self.directed.contains(&(a, b)) || self.same_class(a, b))
    }
    /// Whether `a` and `b` belong to the same flagged cluster / second-account equivalence class.
    pub fn same_class(&self, a: i64, b: i64) -> bool {
        a == b || self.symmetric.get(&a).is_some_and(|peers| peers.contains(&b))
    }
    /// Other accounts in `a`'s flagged cluster / second-account equivalence class (excluding `a`).
    pub fn peers_of(&self, a: i64) -> Vec<i64> {
        let mut out: Vec<i64> = self.symmetric.get(&a).into_iter().flatten().copied().filter(|&x| x != a).collect();
        out.sort_unstable();
        out
    }
    /// Number of distinct independent (non-cluster / non-linked) accounts represented in `ids`.
    /// Input IDs are sorted before greedy selection so the result is deterministic regardless of caller iteration order.
    pub fn independent_count(&self, ids: impl IntoIterator<Item = i64>) -> usize {
        let mut sorted: Vec<i64> = ids.into_iter().collect();
        sorted.sort_unstable();
        sorted.dedup();
        let mut reps: Vec<i64> = Vec::new();
        for id in sorted {
            if !reps.iter().any(|&r| self.same_class(r, id) || self.directed.contains(&(r, id)) || self.directed.contains(&(id, r))) {
                reps.push(id);
            }
        }
        reps.len()
    }
    /// True when no review is ever excluded for a link.
    pub fn is_empty(&self) -> bool {
        self.directed.is_empty() && self.symmetric.is_empty()
    }
}

fn push_unique(map: &mut HashMap<String, Vec<i64>>, login: &str, id: i64) {
    if login.is_empty() {
        return;
    }
    let entry = map.entry(login.to_lowercase()).or_default();
    if !entry.contains(&id) {
        entry.push(id);
    }
}

/// Directed account links from the live database and the given repo content:
/// - every pair of members of a flagged cluster (`controls` scope `cluster:*`), both ways;
/// - every (reviewer, author) pair of a `review_history` row with `violation = 1`, reviewer to author only;
/// - every `governance/conflicts.yaml` entry whose relationship reads "second account of @login", both ways.
///
/// Built fresh on each call: the inputs change between imports (a maintainer flags a cluster, an outcome event records
/// a violation), so a caller that wants a cache scopes it to one derivation or settlement pass.
pub fn linked_accounts(ctx: &Ctx, repo: Option<&RepoContent>) -> Res<LinkedAccounts> {
    let mut directed = HashSet::new();
    let mut adj: HashMap<i64, Vec<i64>> = HashMap::new();
    let add_sym = |directed: &mut HashSet<(i64, i64)>, adj: &mut HashMap<i64, Vec<i64>>, a: i64, b: i64| {
        if a != b {
            directed.extend([(a, b), (b, a)]);
            adj.entry(a).or_default().push(b);
            adj.entry(b).or_default().push(a);
        }
    };
    for members in clusters(ctx)? {
        for (i, a) in members.iter().enumerate() {
            for b in &members[i + 1..] {
                add_sym(&mut directed, &mut adj, *a, *b);
            }
        }
    }
    let violations = ctx.db.all::<(i64, i64)>("SELECT DISTINCT reviewer, author FROM review_history WHERE violation = 1", [])?;
    directed.extend(violations.into_iter().filter(|(a, b)| a != b));
    let conflicts = ctx.governance.conflicts.iter().chain(repo.iter().flat_map(|r| &r.governance.conflicts));
    let second: Vec<_> = conflicts.filter_map(|c| Some((c, second_account_target(&c.relationship)?))).collect();
    if !second.is_empty() {
        // SEC-30: Keep authoritative repo/governance login->ID mappings separate from mutable `people.login` rows
        // so renaming a GitHub account to a maintainer's or contributor's login can never overwrite their ID.
        let mut authoritative: HashMap<String, Vec<i64>> = HashMap::new();
        for p in repo.iter().flat_map(|r| &r.people) {
            if let (Some(id), Some(login)) = (p.get("id").and_then(Value::as_i64), p.str("login")) {
                push_unique(&mut authoritative, login, id);
            }
        }
        for m in ctx.governance.org_admins.iter().chain(&ctx.governance.maintainers) {
            push_unique(&mut authoritative, &m.login, m.id);
        }
        let mut db_by_login: HashMap<String, Vec<i64>> = HashMap::new();
        for (login, id) in ctx.db.all::<(String, i64)>("SELECT login, id FROM people", [])? {
            push_unique(&mut db_by_login, &login, id);
        }
        let resolve = |login: &str| -> &[i64] {
            let key = login.to_lowercase();
            authoritative.get(&key).or_else(|| db_by_login.get(&key)).map_or(&[], Vec::as_slice)
        };
        for (c, other) in second {
            let a_ids: Vec<i64> = match c.id {
                Some(id) => vec![id],
                None => c.login.as_deref().map_or_else(Vec::new, |l| resolve(l).to_vec()),
            };
            let b_ids = resolve(&other);
            for a in &a_ids {
                for b in b_ids {
                    add_sym(&mut directed, &mut adj, *a, *b);
                }
            }
        }
    }
    // Transitive closure of symmetric links (clusters + second-account pairs).
    let mut symmetric: HashMap<i64, HashSet<i64>> = HashMap::new();
    let mut visited: HashSet<i64> = HashSet::new();
    for &start in adj.keys() {
        if !visited.insert(start) {
            continue;
        }
        let mut comp = HashSet::new();
        let mut stack = vec![start];
        while let Some(u) = stack.pop() {
            comp.insert(u);
            if let Some(nexts) = adj.get(&u) {
                for &v in nexts {
                    if visited.insert(v) {
                        stack.push(v);
                    }
                }
            }
        }
        for &u in &comp {
            symmetric.insert(u, comp.clone());
        }
    }
    Ok(LinkedAccounts { directed, symmetric })
}

/// Review ID -> reviewer, subject and authors of the record it reviews, over the finding bundles and the non-finding
/// reviews of graph nodes, graveyard records and leads.
struct ReviewEntry {
    reviewer: i64,
    subject: String,
    authors: Vec<i64>,
}

struct ReviewSubjects {
    by_id: HashMap<String, ReviewEntry>,
    /// Review IDs of each subject, ordered by review ID.
    by_subject: HashMap<String, Vec<String>>,
}

impl ReviewSubjects {
    fn build(repo: &RepoContent) -> ReviewSubjects {
        let reviewer = |authors: Vec<i64>| authors.first().copied().unwrap_or(0);
        let mut by_id: HashMap<String, ReviewEntry> = HashMap::new();
        for b in &repo.findings {
            let subject = b.finding.id().to_owned();
            let authors = b.finding.authors();
            for r in &b.reviews {
                by_id.insert(r.id().to_owned(), ReviewEntry { reviewer: reviewer(r.authors()), subject: subject.clone(), authors: authors.clone() });
            }
        }
        let lists: [&Records; 3] = [&repo.nodes, &repo.graveyard, &repo.leads];
        let authors_by_id: HashMap<&str, Vec<i64>> = lists.into_iter().flatten().filter_map(|r| Some((r.str("id")?, r.authors()))).collect();
        for r in &repo.reviews {
            by_id.entry(r.id().to_owned()).or_insert_with(|| {
                let subject = r.str("subject").unwrap_or("").to_owned();
                let authors = authors_by_id.get(subject.as_str()).cloned().unwrap_or_default();
                ReviewEntry { reviewer: reviewer(r.authors()), subject, authors }
            });
        }
        let mut by_subject: HashMap<String, Vec<String>> = HashMap::new();
        for (id, entry) in &by_id {
            by_subject.entry(entry.subject.clone()).or_default().push(id.clone());
        }
        for ids in by_subject.values_mut() {
            ids.sort();
        }
        ReviewSubjects { by_id, by_subject }
    }

    /// Reviews of a subject that are linked to an earlier review's reviewer; only the earliest linked peer counts.
    fn linked_peer_later(&self, links: &LinkedAccounts) -> HashSet<String> {
        let mut excluded = HashSet::new();
        for ids in self.by_subject.values() {
            for (i, id) in ids.iter().enumerate() {
                let Some(entry) = self.by_id.get(id) else { continue };
                let linked_to_earlier = ids[..i].iter().any(|earlier| {
                    self.by_id.get(earlier).is_some_and(|other| {
                        other.reviewer != entry.reviewer
                            && (links.linked(entry.reviewer, other.reviewer) || links.linked(other.reviewer, entry.reviewer))
                    })
                });
                if linked_to_earlier {
                    excluded.insert(id.clone());
                }
            }
        }
        excluded
    }
}

/// `DeriveContext::not_counted` for linked accounts: a review is not counted ("linked-account") when its reviewer is
/// linked to any author of the record it reviews, or to the reviewer of an earlier review of the same subject (only
/// the earliest linked peer review counts). The link set is read once, on first use; with no links the review index is
/// never built and every review keeps its classification. `repo` defaults to `ctx.repo`.
pub fn linked_account_not_counted(ctx: &Ctx, repo: Option<&Arc<RepoContent>>) -> ById<Option<String>> {
    let (ctx, repo) = (ctx.clone(), repo.cloned());
    let links: RefCell<Option<LinkedAccounts>> = RefCell::default();
    let peer_excluded: RefCell<Option<HashSet<String>>> = RefCell::default();
    Rc::new(move |review| {
        if links.borrow().is_none() {
            let read = linked_accounts(&ctx, repo.as_deref())?;
            *links.borrow_mut() = Some(read);
        }
        let links = links.borrow();
        let (Some(links), Some(repo)) = (links.as_ref().filter(|l| !l.is_empty()), &repo) else { return Ok(None) };
        let subjects = repo.memo.get(|| ReviewSubjects::build(repo));
        let Some(entry) = subjects.by_id.get(review) else { return Ok(None) };
        if entry.authors.iter().any(|a| links.linked(entry.reviewer, *a)) {
            return Ok(Some("linked-account".to_owned()));
        }
        let mut excluded = peer_excluded.borrow_mut();
        if excluded.is_none() {
            *excluded = Some(subjects.linked_peer_later(links));
        }
        Ok(excluded.as_ref().is_some_and(|set| set.contains(review)).then(|| "linked-account".to_owned()))
    })
}
