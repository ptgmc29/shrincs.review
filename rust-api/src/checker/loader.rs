//! Reads a content checkout, in parallel. Mirrors `loadRepo` of checker/src/loader.ts, `loadPolicy` and `loadGovernance`:
//! same files, same order.
//! A symbolic link is followed only when its target exists within the checkout: content is written by contributors.
//! Not ported: collecting issues instead of stopping, which only the command-line tools do. The record cache is `load_repo_after`.
use super::{frontmatter::{parse_front_matter, parse_yaml}, packed_json::{Body, Packed}, shelf::Shelf, model::{FindingBundle, GovernanceRoster, RecordFile, Records, RepoContent}, policy::{DEFAULT_STRATA_POLICY, Policy}, text::locale_cmp, yaml};
use crate::js;
use rayon::prelude::*;
use regex::Regex;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{collections::{HashMap, HashSet}, path::{Path, PathBuf}, sync::Arc};

struct Checkout<'a> {
    root: &'a Path,
    /// `root` without links. None when it does not exist: then nothing is within it.
    real: Option<PathBuf>,
    /// Records of other content, by path, to share those that are the same.
    known: HashMap<&'a str, &'a Arc<RecordFile>>,
    /// Where the front matter and the bodies of new records go: apart, because every search reads the first and few read the second.
    shelves: [Option<Arc<Shelf>>; 2],
}

/// The identity of a directory, to visit each once when links lead back.
fn identity(p: &Path) -> Option<(u64, u64)> {
    use std::os::unix::fs::MetadataExt;
    std::fs::metadata(p).ok().map(|m| (m.dev(), m.ino()))
}

/// Reads `p` unless a symbolic link leads it out of `root`, the real path of the checkout. Then it does not exist, as for
/// `diskCheckoutFor` of checker/src/loader.ts.
fn read_within(root: &Path, p: &Path) -> std::io::Result<Vec<u8>> {
    let real = p.canonicalize()?;
    if real.starts_with(root) { std::fs::read(real) } else { Err(std::io::Error::from_raw_os_error(ENOENT)) }
}
const ENOENT: i32 = 2;

/// A file of a checkout. Everything that reads content goes through here or through `Checkout`: contributors write it, and a link to
/// a file of the host must not be followed.
pub fn read_content(root: &Path, file: &str) -> std::io::Result<Vec<u8>> {
    read_within(&root.canonicalize()?, &root.join(file))
}

/// A file found by `walk`, with the path to read it from. A regular file is read at its own path: it lies beneath real
/// directories (or a symbolic link to a directory whose real path `contained` checked) below a start directory that
/// `files` checked to resolve within the checkout, and `DirEntry::file_type` does not follow the last link. That a regular
/// file reached through real directories cannot escape the checkout is the same TOCTOU window as `diskCheckoutFor` of
/// checker/src/loader.ts. A symbolic link is read at the real path `contained` resolved for it.
struct Walked {
    path: PathBuf,
    /// The resolved path of a symbolic link, already checked to be within the checkout.
    real: Option<PathBuf>,
}

/// The same text without room to grow. A new one: the allocator leaves a text that only shrinks in its old block.
fn exact_text(s: String) -> String {
    if s.capacity() == s.len() { s } else { s.as_str().to_owned() }
}

impl<'a> Checkout<'a> {
    fn new(root: &'a Path) -> Checkout<'a> {
        Checkout { root, real: root.canonicalize().ok(), known: HashMap::new(), shelves: [None, None] }
    }
    fn path(&self, p: &Path) -> String {
        p.strip_prefix(self.root).unwrap_or(p).to_string_lossy().into_owned()
    }
    /// Whether `p` exists and its real path stays within the checkout.
    fn exists(&self, p: &Path) -> bool {
        self.contained(p).is_some()
    }
    fn contained(&self, p: &Path) -> Option<PathBuf> {
        p.canonicalize().ok().filter(|real| self.real.as_ref().is_some_and(|root| real.starts_with(root)))
    }
    /// Whether `p` is a directory within the checkout, for a `p` whose parent directory is already known to resolve
    /// within it. `symlink_metadata` does not follow the last link, so only a link needs `contained`.
    fn dir_within(&self, p: &Path) -> bool {
        match std::fs::symlink_metadata(p) {
            Ok(m) if m.is_dir() => self.real.is_some(),
            Ok(_) => self.exists(p),
            Err(_) => false,
        }
    }
    fn read(&self, p: &Path) -> Result<Vec<u8>, String> {
        let read = match &self.real { Some(root) => read_within(root, p), None => Err(std::io::ErrorKind::NotFound.into()) };
        read.map_err(|e| format!("{}: {e}", self.path(p)))
    }
    /// Reads `read`, the already resolved path of the file displayed as `p`.
    fn read_at(&self, p: &Path, read: &Path) -> Result<Vec<u8>, String> {
        std::fs::read(read).map_err(|e| format!("{}: {e}", self.path(p)))
    }
    fn read_walked(&self, w: &Walked) -> Result<Vec<u8>, String> {
        self.read_at(&w.path, w.real.as_deref().unwrap_or(&w.path))
    }
    fn text(&self, p: &Path) -> Result<String, String> {
        Ok(js::from_utf8(&self.read(p)?).into_owned())
    }
    fn text_walked(&self, w: &Walked) -> Result<String, String> {
        Ok(js::from_utf8(&self.read_walked(w)?).into_owned())
    }
    fn record_bytes(&self, p: &Path, bytes: &[u8]) -> Result<Arc<RecordFile>, String> {
        let path = self.path(p);
        // Reading the front matter again would give what `known` has: with 350,000 files, 28 s of processor time in each import.
        let hash: [u8; 32] = Sha256::digest(bytes).into();
        let known = self.known.get(path.as_str());
        if let Some(old) = known.filter(|old| old.body.is_of(&hash)) {
            return Ok(Arc::clone(old));
        }
        let (data, body) = parse_front_matter(&js::from_utf8(bytes), &path)?;
        if let Some(old) = known.filter(|old| *old.body == *body && old.data.same(&data)) {
            return Ok(Arc::clone(old));
        }
        Ok(Arc::new(RecordFile { path: exact_text(path), data: Packed::on(&data, self.shelves[0].as_ref()), body: Body::on(body, self.shelves[1].as_ref()).of_file(hash) }))
    }
    fn record_at(&self, p: &Path, read: &Path) -> Result<Arc<RecordFile>, String> {
        let bytes = self.read_at(p, read)?;
        self.record_bytes(p, &bytes)
    }
    fn record_walked(&self, w: &Walked) -> Result<Arc<RecordFile>, String> {
        let bytes = self.read_walked(w)?;
        self.record_bytes(&w.path, &bytes)
    }

    /// The files below `dir` that `keep` takes, depth first, each directory in the order of its names.
    fn files(&self, dir: &str, keep: &dyn Fn(&Path) -> bool) -> Vec<Walked> {
        let dir = self.root.join(dir);
        if self.exists(&dir) { self.walk_into(&dir, keep) } else { Vec::new() }
    }
    /// The files below `dir`, whose parent directory is known to resolve within the checkout.
    fn files_under(&self, dir: &Path, keep: &dyn Fn(&Path) -> bool) -> Vec<Walked> {
        if self.dir_within(dir) { self.walk_into(dir, keep) } else { Vec::new() }
    }
    fn walk_into(&self, dir: &Path, keep: &dyn Fn(&Path) -> bool) -> Vec<Walked> {
        let mut out = vec![];
        self.walk(dir, keep, &mut None, &mut out);
        out
    }
    /// `visited`: the directories seen so far, kept from the first link to a directory on.
    fn walk(&self, dir: &Path, keep: &dyn Fn(&Path) -> bool, visited: &mut Option<HashSet<(u64, u64)>>, out: &mut Vec<Walked>) {
        let Ok(read) = std::fs::read_dir(dir) else { return };
        let mut entries: Vec<_> = read.flatten().collect();
        // DirEntry::file_name allocates. A flat tasks/ can have 100,000 entries.
        entries.sort_by_cached_key(|e| e.file_name());
        for e in entries {
            let (p, Ok(t)) = (e.path(), e.file_type()) else { continue };
            if t.is_dir() {
                if visited.as_mut().is_none_or(|seen| identity(&p).is_some_and(|id| seen.insert(id))) {
                    self.walk(&p, keep, visited, out);
                }
            } else if t.is_file() {
                if keep(&p) { out.push(Walked { path: p, real: None }) }
            } else if t.is_symlink() && let Some(real) = self.contained(&p) {
                if real.is_dir() {
                    let seen = visited.get_or_insert_with(|| self.real.iter().map(PathBuf::as_path).chain([dir]).filter_map(identity).collect());
                    if identity(&real).is_some_and(|id| seen.insert(id)) {
                        self.walk(&p, keep, visited, out);
                    }
                } else if keep(&p) {
                    out.push(Walked { path: p, real: Some(real) });
                }
            }
        }
    }
    /// Records below `dir` whose file name matches.
    fn records(&self, dir: &str, name: &str) -> Result<Records, String> {
        self.matching_records(dir, &Regex::new(name).unwrap())
    }
    fn matching_records(&self, dir: &str, name: &Regex) -> Result<Records, String> {
        let keep = |p: &Path| p.file_name().is_some_and(|n| name.is_match(&n.to_string_lossy()));
        in_order(self.files(dir, &keep).par_iter().map(|w| self.record_walked(w)))
    }
    /// Records below a directory whose parent is known to resolve within the checkout.
    fn matching_records_under(&self, dir: &Path, name: &Regex) -> Result<Records, String> {
        let keep = |p: &Path| p.file_name().is_some_and(|n| name.is_match(&n.to_string_lossy()));
        in_order(self.files_under(dir, &keep).par_iter().map(|w| self.record_walked(w)))
    }

    fn findings(&self) -> Result<Vec<FindingBundle>, String> {
        let name = Regex::new(r"^FND-[0-9]{6,}$").unwrap();
        let base = self.root.join("findings");
        if !self.exists(&base) {
            return Ok(vec![]);
        }
        // `real_dir`: the entry is a real directory, not a link. Only then is a child path safe to walk with the cheap
        // `files_under`; a linked finding dir falls back to the canonicalizing `files`, as a symlink may lead elsewhere.
        let mut dirs: Vec<(String, bool)> = std::fs::read_dir(&base).into_iter().flatten().flatten()
            .filter_map(|e| {
                let n = e.file_name().into_string().ok()?;
                let real_dir = e.file_type().ok()?.is_dir();
                name.is_match(&n).then_some((n, real_dir))
            }).collect();
        dirs.sort();
        let review = Regex::new(r"^REV-[0-9]+\.md$").unwrap();
        let decision = Regex::new(r"^DEC-[0-9]+\.md$").unwrap();
        in_order(dirs.par_iter().filter_map(|(n, real_dir)| {
            let finding = base.join(n).join("finding.md");
            self.contained(&finding).map(|real| (n, *real_dir, finding, real))
        }).map(|(n, real_dir, finding_path, finding_real)| {
            let dir = format!("findings/{n}");
            let finding_dir = base.join(n);
            let withdrawal = finding_dir.join("withdrawal.md");
            let finding = self.record_at(&finding_path, &finding_real)?;
            let reviews = if real_dir {
                self.matching_records_under(&finding_dir.join("reviews"), &review)?
            } else {
                self.matching_records(&format!("{dir}/reviews"), &review)?
            };
            let decisions = if real_dir {
                self.matching_records_under(&finding_dir.join("decisions"), &decision)?
            } else {
                self.matching_records(&format!("{dir}/decisions"), &decision)?
            };
            let withdrawal = match self.contained(&withdrawal) {
                Some(real) => Some(self.record_at(&withdrawal, &real)?),
                None => None,
            };
            let evidence = if real_dir {
                self.files_under(&finding_dir.join("evidence"), &|_| true)
            } else {
                self.files(&format!("{dir}/evidence"), &|_| true)
            };
            let evidence = evidence.iter().map(|w| self.path(&w.path)).collect();
            Ok(FindingBundle { finding, reviews, decisions, withdrawal, evidence, dir })
        }))
    }
}

/// The results in their order, or the first error in that order, whichever thread is faster.
fn in_order<T: Send>(results: impl ParallelIterator<Item = Result<T, String>>) -> Result<Vec<T>, String> {
    results.collect::<Vec<_>>().into_iter().collect()
}

pub fn load_repo(root: &Path) -> Result<RepoContent, String> {
    load_repo_after(root, None)
}

/// `load_repo` next to other content: what did not change is in memory once. Two commits of main share nearly everything, and both
/// are there from the load until the last request with the old one ends.
pub fn load_repo_after(root: &Path, before: Option<&RepoContent>) -> Result<RepoContent, String> {
    let mut c = Checkout::new(root);
    if let Some(r) = before {
        let lists = [&r.pins, &r.tasks, &r.reviews, &r.decisions, &r.leads, &r.graveyard, &r.nodes, &r.coverage, &r.people];
        let findings = r.findings.iter().flat_map(|b| [&b.finding].into_iter().chain(&b.reviews).chain(&b.decisions).chain(&b.withdrawal));
        c.known = lists.into_iter().flatten().chain(findings).map(|f| (f.path.as_str(), f)).collect();
    }
    // A later load has a few new records beside all the known ones: no file for each of these.
    if c.known.is_empty() {
        c.shelves = [Shelf::new(), Shelf::new()];
    }
    let mut nodes = vec![];
    for (dir, name) in [
        ("graph", r"^(CON|SPC|COD|IMP|QST)-.+\.md$"), ("web/digests", r"^DIG-.+\.md$"), ("web/topics", r"^TOP-.+\.md$"), ("web/dossiers", r"^DOS-.+\.md$"),
        ("explainer/modules", r"^EXP-.+\.md$"), ("proofs/registry", r"^PRF-.+\.md$"), ("crosstest/vectors", r"^TVS-.+\.md$"),
    ] {
        nodes.extend(c.records(dir, name)?);
    }
    let adapter = Regex::new(r"/ADP-[^/]+/ADP-[^/]+\.md$").unwrap();
    for w in c.files("crosstest/adapters", &|p| adapter.is_match(&p.to_string_lossy())) {
        nodes.push(c.record_walked(&w)?);
    }
    let mut campaigns = vec![];
    for w in c.files("campaigns", &|p| p.ends_with("campaign.yaml")) {
        let (path, data) = (c.path(&w.path), parse_yaml(&c.text_walked(&w)?)?);
        if !data.is_object() {
            return Err(format!("{path}: campaign.yaml must be a YAML mapping"));
        }
        campaigns.push((path, data));
    }
    campaigns.sort_by(|a, b| locale_cmp(&a.0, &b.0));
    let current = root.join("baseline/CURRENT");
    Ok(RepoContent {
        root: root.to_string_lossy().into_owned(),
        baseline_current: if c.exists(&current) { js::trim(&c.text(&current)?).to_owned() } else { "R0".into() },
        pins: c.records("baseline", r"^PIN-(?:R[0-9]+|EXT)-.+\.md$")?,
        tasks: c.records("tasks", r"^TASK-[0-9]+\.md$")?,
        findings: c.findings()?,
        reviews: c.records("reviews", r"^REV-[0-9]+\.md$")?,
        decisions: c.records("decisions", r"^DEC-[0-9]+\.md$")?,
        leads: c.records("leads", r"^LEAD-[0-9]+\.md$")?,
        graveyard: c.records("graveyard", r"^GRV-[0-9]+\.md$")?,
        nodes,
        coverage: c.records("findings/coverage", r"^COV-.+\.md$")?,
        people: c.records("people", r"^u[0-9]+\.md$")?,
        governance: load_governance(root)?,
        campaigns: campaigns.into_iter().map(|(path, data)| json!({ "path": path, "data": data })).collect(),
        memo: Default::default(),
    })
}

/// governance/*.yaml; a missing file is an empty list.
pub fn load_governance(root: &Path) -> Result<GovernanceRoster, String> {
    let (mut out, c) = (crate::util::Object::new(), Checkout::new(root));
    for key in ["maintainers", "badges", "exceptions", "conflicts", "throughput", "implementers", "org_admins", "bug_credits", "trusted_reporters", "unranked", "prize_claims"] {
        let file = root.join("governance").join(format!("{}.yaml", key.replace('_', "-")));
        let list = if c.exists(&file) { parse_yaml(&c.text(&file)?)?.get(key).filter(|v| !v.is_null()).cloned() } else { None };
        out.insert(key.into(), list.unwrap_or_else(|| json!([])));
    }
    serde_json::from_value(out.into()).map_err(|e| format!("governance: {e}"))
}

/// Policy and roster, as the server reads them when it starts. `ctl check` reads the same before a release is installed.
pub fn load_rules(root: &Path) -> Result<(Policy, GovernanceRoster), String> {
    Ok((load_policy(root)?, load_governance(root)?))
}

/// policy/*.yaml.
pub fn load_policy(root: &Path) -> Result<Policy, String> {
    let (mut out, c) = (crate::util::Object::new(), Checkout::new(root));
    // A limit of `.inf` would be null here and mean "not set". TypeScript takes it as a number; no policy has one.
    let rules = |p: &Path| match yaml::parse_marked(&c.text(p)?)? {
        (v, non_finite) if non_finite.is_empty() => Ok::<Value, String>(v),
        _ => Err(format!("{}: .nan and .inf are not supported", c.path(p))),
    };
    for (key, file) in [
        ("quorum", "quorum"), ("severity", "severity"), ("points", "points"), ("tiers", "tiers"), ("leases", "leases"), ("rates", "rates"), ("dispatch", "dispatch"),
        ("paths", "paths"), ("labels", "labels"), ("linkTypes", "link-types"), ("contentLint", "content-lint"), ("quotes", "quotes"), ("throughput", "throughput"),
    ] {
        out.insert(key.into(), rules(&root.join("policy").join(format!("{file}.yaml")))?);
    }
    let strata = root.join("policy/strata.yaml");
    out.insert("strata".into(), if c.exists(&strata) { rules(&strata)? } else { DEFAULT_STRATA_POLICY.clone() });
    let policy = Policy(out.into());
    // checker/ compiles these when it uses them. Here some could take all memory.
    let one = |path: &[&str]| policy.str(path).map(str::to_owned).into_iter();
    let patterns = one(&["leases", "guardrail", "held_from_model_pattern"]).chain(one(&["leases", "stuck", "blocked_note_pattern"]))
        .chain(policy.strings(&["contentLint", "imperative_patterns"])).chain(policy.strings(&["contentLint", "guardrail_patterns"]));
    match patterns.into_iter().find(|p| js::is_unsafe_pattern(p)) {
        Some(p) => Err(format!("policy: the pattern {p} repeats too much, or repeats what can match nothing")),
        None => Ok(policy),
    }
}
