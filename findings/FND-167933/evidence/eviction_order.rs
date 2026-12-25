// Stand-alone model, std only. Build and run: rustc --edition 2021 --test eviction_order.rs && ./eviction_order
//
// What is copied and what is modelled:
// * `apply_evicted_txs` keeps the control flow of Wallet::apply_evicted_txs, shrincsnet/bdk-dev
//   88a2202a, src/wallet/mod.rs L2486-2506: collect the canonical txids, then drop every reported
//   eviction whose txid is not among them.
// * `apply_update_evictions` is the other route (Wallet::apply_update, L2129-2145): it hands the
//   evictions to the graph without that filter.
// * `canonical` models the bdk_chain 0.23.x rules for unconfirmed transactions as recorded in
//   GRV-104268: a transaction is a candidate only while last_evicted < last_seen; candidates are
//   visited by descending last_seen; marking one also marks its ancestors, and rules out its
//   conflicts and their descendants. bdk_chain itself is not compiled here.
use std::collections::{BTreeMap, BTreeSet};

type Txid = &'static str;
type OutPoint = (Txid, u32);

#[derive(Default)]
struct Graph {
    inputs: BTreeMap<Txid, Vec<OutPoint>>, // never shrinks, as in the wallet's graph
    last_seen: BTreeMap<Txid, u64>,
    last_evicted: BTreeMap<Txid, u64>,
}

impl Graph {
    fn insert_evicted_at(&mut self, txid: Txid, at: u64) {
        let e = self.last_evicted.entry(txid).or_insert(at);
        *e = (*e).max(at);
    }
    fn with_descendants(&self, root: Txid) -> BTreeSet<Txid> {
        let mut out = BTreeSet::from([root]);
        loop {
            let n = out.len();
            for (t, ins) in &self.inputs {
                if ins.iter().any(|(p, _)| out.contains(p)) {
                    out.insert(t);
                }
            }
            if out.len() == n {
                return out;
            }
        }
    }
    fn with_ancestors(&self, root: Txid) -> BTreeSet<Txid> {
        let mut out = BTreeSet::new();
        let mut todo = vec![root];
        while let Some(t) = todo.pop() {
            if let Some(ins) = self.inputs.get(t) {
                if out.insert(t) {
                    todo.extend(ins.iter().map(|(p, _)| *p));
                }
            }
        }
        out
    }
    fn conflicts(&self, txid: Txid) -> Vec<Txid> {
        let mine = &self.inputs[txid];
        self.inputs
            .iter()
            .filter(|(t, ins)| **t != txid && ins.iter().any(|i| mine.contains(i)))
            .map(|(t, _)| *t)
            .collect()
    }
    fn canonical(&self) -> BTreeSet<Txid> {
        let mut seen: Vec<(u64, Txid)> = self
            .last_seen
            .iter()
            .filter(|(t, s)| self.last_evicted.get(*t).map_or(true, |e| e < *s))
            .map(|(t, s)| (*s, *t))
            .collect();
        seen.sort();
        let (mut yes, mut no) = (BTreeSet::new(), BTreeSet::new());
        for (_, txid) in seen.into_iter().rev() {
            if yes.contains(txid) || no.contains(txid) {
                continue;
            }
            for t in self.with_ancestors(txid) {
                for c in self.conflicts(t) {
                    no.extend(self.with_descendants(c));
                }
                yes.insert(t);
            }
        }
        yes
    }
}

#[derive(Default)]
struct Wallet {
    graph: Graph,
}

impl Wallet {
    fn apply_unconfirmed_txs(&mut self, txs: &[(Txid, &[OutPoint], u64)]) {
        for (txid, inputs, seen) in txs {
            self.graph.inputs.insert(txid, inputs.to_vec());
            let s = self.graph.last_seen.entry(txid).or_insert(*seen);
            *s = (*s).max(*seen);
        }
    }
    /// Returns how many of the reported evictions were recorded.
    fn apply_evicted_txs(&mut self, evicted: &[(Txid, u64)]) -> usize {
        let canon_txids = self.graph.canonical();
        let kept: Vec<_> = evicted.iter().filter(|(t, _)| canon_txids.contains(t)).collect();
        for (t, at) in &kept {
            self.graph.insert_evicted_at(t, *at);
        }
        kept.len()
    }
    fn apply_update_evictions(&mut self, evicted: &[(Txid, u64)]) {
        for (t, at) in evicted {
            self.graph.insert_evicted_at(t, *at);
        }
    }
    fn txs(&self) -> Vec<Txid> {
        self.graph.canonical().into_iter().collect()
    }
}

const COIN: OutPoint = ("confirmed-coin", 0);
const REPLACEMENT: (Txid, &[OutPoint], u64) = ("replacement", &[COIN], 200);
const OLD: [(Txid, u64); 2] = [("parent", 200), ("child", 200)];

/// An unconfirmed parent and a child that spends its output, both seen at 100.
fn wallet() -> Wallet {
    let mut w = Wallet::default();
    w.apply_unconfirmed_txs(&[("parent", &[COIN], 100), ("child", &[("parent", 1)], 100)]);
    assert_eq!(w.txs(), ["child", "parent"]);
    w
}

#[test]
fn eviction_before_replacement_is_recorded() {
    let mut w = wallet();
    assert_eq!(w.apply_evicted_txs(&OLD), 2);
    w.apply_unconfirmed_txs(&[REPLACEMENT]);
    assert_eq!(w.txs(), ["replacement"]);
    assert_eq!(w.apply_evicted_txs(&[("replacement", 300)]), 1);
    assert!(w.txs().is_empty());
}

/// Passes on the pinned logic: it documents the behaviour reported in the finding.
#[test]
fn eviction_after_replacement_is_lost_and_parent_and_child_return() {
    let mut w = wallet();
    w.apply_unconfirmed_txs(&[REPLACEMENT]);
    assert_eq!(w.txs(), ["replacement"]);
    assert_eq!(w.apply_evicted_txs(&OLD), 0); // both reports dropped without a trace
    assert_eq!(w.apply_evicted_txs(&[("replacement", 300)]), 1);
    assert_eq!(w.txs(), ["child", "parent"]); // evicted at 200, listed again at 300
}

#[test]
fn same_reports_through_apply_update_are_recorded() {
    let mut w = wallet();
    w.apply_unconfirmed_txs(&[REPLACEMENT]);
    w.apply_update_evictions(&OLD);
    w.apply_update_evictions(&[("replacement", 300)]);
    assert!(w.txs().is_empty());
}

#[test]
fn a_new_sighting_still_restores_an_evicted_transaction() {
    let mut w = wallet();
    w.apply_unconfirmed_txs(&[REPLACEMENT]);
    w.apply_update_evictions(&OLD);
    w.apply_update_evictions(&[("replacement", 300)]);
    w.apply_unconfirmed_txs(&[("parent", &[COIN], 400)]);
    assert_eq!(w.txs(), ["parent"]);
}
