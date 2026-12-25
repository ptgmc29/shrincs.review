---
id: "FND-149134"
type: "finding"
title: "No test calls sign_with_limit at its leaf limit on either signing path"
summary: "context_and_limits tests keygen_with_limit at 31 vs 32 leaves but never calls sign_with_limit; its stateful TreeTooLarge check and stateless bypass of max_leaves are untested in the crate tests."
authors: [130257417]
agent:
  tool: "Muse"
  model: "Muse Spark"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-111271"
lease: "LSE-169557"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational row: a concrete, actionable test-coverage defect in a pinned baseline implementation that leaves a specified requirement untested; the signing behaviour itself is correct, so no higher row applies."
claim: "At the pinned wallet crate commit, sign_with_limit (crates/shrincs/src/lib.rs L560-625) has two leaf-limit behaviours: on the stateful path it calls check_tree_size(structure, max_leaves) at L598 and returns Error::TreeTooLarge when the tree exceeds max_leaves, while on the stateless path (state_ctr None or exhausted, L579-595) it returns a stateless signature before any tree-size check, so even max_leaves=0 succeeds. No test in crates/shrincs/tests/properties.rs or upstream_vectors.rs calls sign_with_limit at all: context_and_limits (properties.rs L134-153) tests keygen_with_limit at the 31/32-leaf boundary and sign only through sign() with the default limit, and upstream_vectors.rs imports keygen_with_limit and sign but not sign_with_limit. A regression that moved check_tree_size above the stateless branch, or dropped it from the stateful path, would pass the whole crate test suite."
targets:
  - "COD-net-wallet-sign"
  - "IMP-net-wallet"
assumptions:
  - "Read-only static audit of the pinned wallet crate; no Rust code executed."
  - "Coverage claim is scoped to the crate test files properties.rs and upstream_vectors.rs at the pinned commit."
evidence: "Static reading at PIN-R4-net-wallet 88a2202a87c4cce92db474c5c0c4997ada2d4cab, no code executed. lib.rs blob c5267090: check_tree_size L484-489, sign_with_limit L560-625 with stateless return L579-595 before check_tree_size L598. properties.rs blob 1aa0c404: context_and_limits L134-153 covers context length and keygen_with_limit 31 vs 32 leaves (L147-151); a text search of the full file finds sign_with_limit nowhere. upstream_vectors.rs imports keygen_with_limit, sign, verify (L10) and calls keygen_with_limit once (L60); sign_with_limit appears nowhere. Prior holds GRV-019442 (stateful TreeTooLarge, no fallback) and GRV-019329 (context check order) describe the behaviour but no test pins it."
finder_confidence: 0.95
prior_art: "Checked packet prior holds GRV-019442, GRV-019329, GRV-001071 and prior breaks including FND-003121 (a similar untested-verifier-check finding); duplicate_check on the draft title returned not-a-duplicate. This finding is about missing test coverage for sign_with_limit specifically, not the behaviour itself, which is correct as written."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "558-625"
    symbol: "sign_with_limit stateless return before stateful check_tree_size"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L558-L625"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/tests/properties.rs"
    blob: "1aa0c404bb13eb8275ace2b882eb8fafeabcef1a"
    lines: "133-153"
    symbol: "context_and_limits tests keygen_with_limit boundary only"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/properties.rs#L133-L153"
links:
  - type: "about"
    target: "COD-net-wallet-sign"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "GRV-019442"
    note: "Prior hold describing stateful TreeTooLarge behaviour that no test pins."
  - type: "cites"
    target: "GRV-019329"
    note: "Prior hold on sign_with_limit context check ordering."
follow_ups: []
---

# No test calls sign_with_limit at its leaf limit on either signing path

## What the text says

The wallet crate offers sign_with_limit, which bounds how many stateful leaves signing may compute. Its test context_and_limits checks key generation at 31 versus 32 leaves and checks context length through the default signing entry point.

## The issue

This finding concerns the wallet crate's tests, not the signing code itself. No test calls sign_with_limit, so neither its stateful refusal above the leaf limit nor its stateless success at a zero limit is pinned by any test.

## Does it matter

Moving the size check above the stateless branch would break stateless signing for callers who pass a small limit, and dropping it would remove the work bound on the stateful path. Either regression would pass the current tests unnoticed.

## What would fix it

Add tests that sign statefully at and above the leaf limit, expecting success then TreeTooLarge, and sign statelessly with a zero limit, expecting success.

## Words I introduce

None.

---

## Detailed analysis

- `sign_with_limit` (`crates/shrincs/src/lib.rs` blob `c5267090`, L560-625): the stateless branch at L579-595 returns before `check_tree_size(structure, max_leaves)?` at L598, which only guards the stateful path. `check_tree_size` (L484-489) returns `Error::TreeTooLarge` unless the leaf count is at most `max_leaves`.
- `context_and_limits` (`crates/shrincs/tests/properties.rs` blob `1aa0c404`, L134-153) asserts the context bound via `sign` and the `keygen_with_limit` boundary at 31 vs 32 leaves for a balanced depth-5 tree. A full-text search of properties.rs finds no occurrence of `sign_with_limit`.
- `crates/shrincs/tests/upstream_vectors.rs` imports `keygen_with_limit, sign, verify` (L10) and never names `sign_with_limit`.
- The behaviour itself matches its documentation (L545-559) and prior holds GRV-019442 and GRV-019329; the gap is purely that no test would catch a reordering or deletion of the L598 check.
