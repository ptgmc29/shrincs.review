//! Who is in force on a date. Mirrors the lookups of checker/src/governance.ts.
//! Not ported: `validateGovernance` and the bug-credit rules (part 3).
use super::model::{GovernanceRoster, Implementer, PrizeClaimEntry, TierException};
use crate::js::{self, Ms, utc_day};
use regex::Regex;
use serde_json::Value;
use std::{collections::HashSet, sync::LazyLock};

/// Matches declared contributor account switches in `governance/conflicts.yaml` (`"second account of @login"`).
pub static SECOND_ACCOUNT_RE: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"(?i-u:\bsecond account of)\s+@?([A-Za-z0-9-]+)(?-u:\b)").unwrap());

/// Primary login named by a `"second account of @login"` relationship string, lowercased, or `None`.
pub fn second_account_target(relationship: &str) -> Option<String> {
    SECOND_ACCOUNT_RE.captures(relationship).map(|m| m[1].to_lowercase())
}

/// Numeric GitHub IDs and fallback login-only entries (`c.id.is_none()`) that are SHRINCS-author / implementer
/// conflicted on `now` (#39518). `"second account of @login"` entries link accounts for review independence without
/// marking the account SHRINCS-author-conflicted unless the referenced `@login` is itself conflicted.
pub fn conflicted_accounts(g: &GovernanceRoster, now: Ms) -> (HashSet<i64>, HashSet<String>) {
    let mut ids = HashSet::new();
    let mut logins = HashSet::new();
    let mut login_only_conflicts = HashSet::new();
    let mut second_entries = Vec::new();

    for e in active_implementers(g, now) {
        ids.insert(e.id);
        if !e.login.is_empty() {
            logins.insert(e.login.to_lowercase());
        }
    }
    for c in &g.conflicts {
        if let Some(target) = second_account_target(&c.relationship) {
            second_entries.push((c, target));
        } else {
            if let Some(id) = c.id {
                ids.insert(id);
            } else if let Some(l) = c.login.as_deref().filter(|l| !l.is_empty()) {
                login_only_conflicts.insert(l.to_lowercase());
            }
            if let Some(l) = c.login.as_deref().filter(|l| !l.is_empty()) {
                logins.insert(l.to_lowercase());
            }
        }
    }

    let mut changed = true;
    while changed {
        changed = false;
        for &(c, ref target) in &second_entries {
            if !logins.contains(target) {
                continue;
            }
            if let Some(id) = c.id {
                if ids.insert(id) {
                    changed = true;
                }
            } else if let Some(l) = c.login.as_deref().filter(|l| !l.is_empty()) && login_only_conflicts.insert(l.to_lowercase()) {
                changed = true;
            }
            if let Some(l) = c.login.as_deref().filter(|l| !l.is_empty()) && logins.insert(l.to_lowercase()) {
                changed = true;
            }
        }
    }
    (ids, login_only_conflicts)
}

/// The exception in force for `id` on `now` (granted_at <= today < expires, UTC dates), if any.
pub fn active_exception(g: &GovernanceRoster, id: i64, now: Ms) -> Option<&TierException> {
    let today = utc_day(now);
    g.exceptions.iter().find(|e| e.id == id && e.granted_at <= today && today < e.expires)
}

/// `^[a-z0-9][a-z0-9-]{0,40}$`: a scope key, the part of a pin ID after `PIN-R<n>-` (`bip-impl`, `net-node`).
pub fn is_implementer_scope(s: &str) -> bool {
    (1..=41).contains(&s.len()) && !s.starts_with('-') && s.bytes().all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'-')
}

/// Roster entries in force on `now` (granted_at <= today < expires, UTC dates).
pub fn active_implementers(g: &GovernanceRoster, now: Ms) -> impl Iterator<Item = &Implementer> {
    let today = utc_day(now);
    g.implementers.iter().filter(move |e| e.granted_at <= today && today < e.expires)
}

/// Whether `s` is an exact `PIN-R<n>-<key>` or `PIN-EXT-<key>` ID.
pub fn is_pin_id(s: &str) -> bool {
    let Some((kind, key)) = s.strip_prefix("PIN-").and_then(|p| p.split_once('-')) else { return false };
    let release = kind.strip_prefix('R').is_some_and(|n| !n.is_empty() && n.bytes().all(|b| b.is_ascii_digit()));
    (release || kind == "EXT") && !key.is_empty() && key.split('-').all(|seg| !seg.is_empty() && seg.bytes().all(|b| b.is_ascii_alphanumeric()))
}

/// Extract the key portion of a pin ID (`PIN-R4-libshrincs` -> `libshrincs`), or the input unchanged.
pub fn pin_key_of(pin: &str) -> &str {
    if let Some((kind, key)) = pin.strip_prefix("PIN-").and_then(|p| p.split_once('-')) {
        let release = kind.strip_prefix('R').is_some_and(|n| !n.is_empty() && n.bytes().all(|b| b.is_ascii_digit()));
        if (release || kind == "EXT") && !key.is_empty() {
            return key;
        }
    }
    pin
}

/// Whether a pin ID (`PIN-R1-net-node`) falls in an implementer scope key (`net-node`). Exact key match.
pub fn pin_in_scope(pin: &str, scope: &[String]) -> bool {
    let Some((kind, key)) = pin.strip_prefix("PIN-").and_then(|p| p.split_once('-')) else { return false };
    let release = kind.strip_prefix('R').is_some_and(|n| !n.is_empty() && n.bytes().all(|b| b.is_ascii_digit()));
    (release || kind == "EXT") && scope.iter().any(|s| s == key)
}

/// Dedupe key and ledger subject of a bug credit (points-11): `ISSUE-<issue>` for bug/feature, the advisory ID for security.
pub fn bug_credit_subject(e: &Value) -> String {
    if e.get("kind").and_then(Value::as_str) == Some("security") { js::text_of(e.get("advisory")).into_owned() } else { format!("ISSUE-{}", js::text_of(e.get("issue"))) }
}

/// Active trusted-reporter entry for `id` on the UTC day of `at` (`YYYY-MM-DD...`): `granted_at <= day < expires`.
pub fn active_trusted_reporter<'a>(reporters: &'a [Value], id: i64, at: &str) -> Option<&'a Value> {
    let day = js::slice(at, 0, 10);
    reporters.iter().find(|e| {
        let is = |key: &str, test: fn(std::cmp::Ordering) -> bool| e.get(key).and_then(Value::as_str).is_some_and(|d| test(js::cmp(d, &day)));
        js::integer(e.get("id")) == Some(id) && is("granted_at", |o| o.is_le()) && is("expires", |o| o.is_gt())
    })
}

/// Unclaimed weekly prize entries for numeric GitHub `id`, ordered by `(week, rank)`.
pub fn unclaimed_prize_claims(g: &GovernanceRoster, id: i64) -> Vec<&PrizeClaimEntry> {
    let mut out: Vec<&PrizeClaimEntry> = g.prize_claims.iter().filter(|e| e.id == id && e.status == "unclaimed").collect();
    out.sort_by_key(|e| (e.week, e.rank));
    out
}
