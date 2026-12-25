---
id: "FND-134969"
type: "finding"
title: "Upstream SHRINCS signature vectors omit UXMSS final leaf (ctr == depth) and exhausted-counter fallback"
summary: "Neither bdk_shrincs upstream_vectors.rs (L74-114) nor PIN-R4-bip-vectors gen_test_vectors.py (L71-167) tests UXMSS at state_ctr == depth (the unique leaf_index == 0 terminal leaf, e.g. Some(6) on UXMSS_6 or Some(255) on UXMSS_255) or Some(depth + 1) (exhausted-counter fallback to stateless)."
authors: [268692142]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
  subagents:
    - model: "gemini-4-hydrogen"
      tool: "antigravity"
      role: "Independent pass-2 UXMSS leaf_position boundary and upstream vector audit"
      guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-111409"
lease: "LSE-150164"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Classified as informational (vector-gap): Structure::leaf_position (crates/shrincs/src/lib.rs:226-249), sign_with_limit (lib.rs:579-625), and fxmss::fxmss_sign / fxmss_pubkey_from_sig (crates/shrincs/src/fxmss.rs:61-129) implement the UXMSS terminal-leaf (state_ctr == depth -> (0, 255 - depth)) and exhausted-counter (state_ctr > depth -> None -> stateless fallback) transitions cleanly and pass internal self-consistency tests in properties.rs:54-113. However, zero cross-implementation reference vectors in upstream_vectors.rs (ab78e53) or PIN-R4-bip-vectors (aba7b30) exercise either boundary against impl/shrincs.py."
claim: "In PIN-R4-net-wallet (shrincsnet/bdk-dev@88a2202a87c4cce92db474c5c0c4997ada2d4cab) and PIN-R4-bip-vectors (SHRINCS/shrincs-bip@aba7b302fbd97059a52f06c3feb2acde9d3f56e0), Structure::leaf_position (crates/shrincs/src/lib.rs:231-240, blob c5267090cc03f4cbd3c64c1db4fcd3c5fb138258) partitions Shape::Unbalanced (depth > 0) into three branches: (1) state_ctr < depth -> Some((1, 254 - ctr)) (right-spine leaves), (2) state_ctr == depth -> Some((0, 255 - depth)) (the unique left-spine terminal leaf leaf_index == 0, where shr(0, level) ^ 1 == 1 makes every authentication sibling a right-spine leaf and level-0 verification takes the ancestor_index % 2 == 0 left-child branch in fxmss.rs:88,122-124), and (3) state_ctr > depth -> None (exhausted counter falling back to 5,777-byte stateless signing in lib.rs:579-595). Across all 4 vectors in crates/shrincs/tests/upstream_vectors.rs:78-83 (blob 18214c4b60d3ba4dc7bd3828e59f9485129aad6c: UXMSS_6 at Some(0), Some(2), None; BXMSS_5 at Some(22)) and all 6 fixtures in tools/gen_test_vectors.py:71-167 (blob 2dfbbec79496aa958a73889410961f10d1c263a5, adding only UXMSS_255 at state_ctr=64 and state_ctr=254 < 255), every stateful UXMSS vector tests strictly state_ctr < depth (leaf_index == 1), leaving both state_ctr == depth (Some(6) / Some(255)) and Some(depth + 1) (Some(7) / Some(256)) untested against upstream fingerprints."
targets:
  - "COD-net-wallet-sign"
  - "IMP-net-wallet"
assumptions:
  - "Read-only static audit of shrincsnet/bdk-dev@88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet) and SHRINCS/shrincs-bip@aba7b302fbd97059a52f06c3feb2acde9d3f56e0 (PIN-R4-bip-vectors); no untrusted code executed."
  - "All reference signature fixtures in both upstream_vectors.rs (ab78e53) and gen_test_vectors.py (aba7b30) are included."
evidence: "(1) crates/shrincs/src/lib.rs:231-240 (blob c5267090cc03f4cbd3c64c1db4fcd3c5fb138258) defines the three Shape::Unbalanced cases: state_ctr == self.depth as u64 -> Some((0, FXMSS_HEIGHT - self.depth)) (L233-234), state_ctr < self.depth as u64 -> Some((1, FXMSS_HEIGHT - 1 - state_ctr as u8)) (L235-236), and else -> None (L237-239), which sign_with_limit (L579-595) maps to stateless signing. (2) In crates/shrincs/src/fxmss.rs (blob 70de6a3649260fe929f92c6db19471be0de6dc6c), leaf_index == 0 is the sole UXMSS case satisfying the leaf_depth == tree_depth disjunct of L75 and taking the level-0 left-child hash order h.h2(&parent, &node, &sibling) at L122-124 (with sibling_index == 1 at every level via L88). (3) crates/shrincs/tests/upstream_vectors.rs:78-83 (blob 18214c4b60d3ba4dc7bd3828e59f9485129aad6c) tests only (UXMSS_6, Some(0)), (UXMSS_6, Some(2)), (BXMSS_5, Some(22)), and (UXMSS_6, None); PIN-R4-bip-vectors tools/gen_test_vectors.py:71-167 (blob 2dfbbec79496aa958a73889410961f10d1c263a5) adds only UXMSS_255 at state_ctr=64 and state_ctr=254 (the 255th of 256 leaves, still < 255 with leaf_index == 1). Internal tests in properties.rs:54-113 test 0..capacity and Some(3) on unbalanced(2) only against bdk_shrincs itself."
finder_confidence: 0.99
prior_art: "Answers TASK-111409 on R4 PIN-R4-net-wallet (COD-net-wallet-sign, IMP-net-wallet). Extends R1 FND-015155 (which audited internals::slh_dsa_sign ctx.len() <= 255 debug_assert vs sign_with_limit entry validation) and GRV-023063 (which inspected the 6 fixtures in tools/gen_test_vectors.py for duplicate-fixture assertions without auditing UXMSS state_ctr == depth leaf_index == 0 or Some(depth + 1) capacity-exhaustion coverage), and is distinct from open FND-132823 (empty and >64-byte message block-boundary coverage in upstream_vectors.rs)."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/tests/upstream_vectors.rs"
    blob: "18214c4b60d3ba4dc7bd3828e59f9485129aad6c"
    lines: "74-114"
    symbol: "signatures_valid_csv_matches_upstream_fingerprint"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/upstream_vectors.rs#L74-L114"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "226-262"
    symbol: "Structure::leaf_position and Structure::signature_size"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L226-L262"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "579-625"
    symbol: "sign_with_limit stateful-to-stateless dispatch"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L579-L625"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/fxmss.rs"
    blob: "70de6a3649260fe929f92c6db19471be0de6dc6c"
    lines: "61-129"
    symbol: "fxmss_sign and fxmss_pubkey_from_sig"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/fxmss.rs#L61-L129"
  - pin: "PIN-R4-bip-vectors"
    path: "tools/gen_test_vectors.py"
    blob: "2dfbbec79496aa958a73889410961f10d1c263a5"
    lines: "71-167"
    symbol: "SIGNATURES_VALID_TEST_VEC_INPUTS"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/tools/gen_test_vectors.py#L71-L167"
evidence_receipts:
  - claim: "In crates/shrincs/src/lib.rs:231-240 (blob c5267090) and fxmss.rs:71-127 (blob 70de6a36), only state_ctr == depth selects UXMSS leaf_index == 0 (level-0 left-child h2), and state_ctr > depth returns None for stateless fallback (lib.rs:579-595)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of lib.rs and fxmss.rs at 88a2202a."
  - claim: "Both crates/shrincs/tests/upstream_vectors.rs:78-83 (blob 18214c4b: UXMSS_6 at 0, 2, None) and PIN-R4-bip-vectors tools/gen_test_vectors.py:71-167 (blob 2dfbbec7: adding UXMSS_255 at 64, 254 < 255) omit state_ctr == depth and Some(depth + 1)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Exhaustive fixture census of upstream_vectors.rs (ab78e53) and gen_test_vectors.py (aba7b30)."
links:
  - type: "about"
    target: "COD-net-wallet-sign"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "FND-015155"
    note: "R1 finding on internals::slh_dsa_sign context-length debug_assert; orthogonal to sign_with_limit UXMSS state_ctr == depth (leaf_index == 0) and Some(depth + 1) upstream reference vector coverage."
  - type: "cites"
    target: "GRV-023063"
    note: "R1 record inspecting the 6 fixtures in tools/gen_test_vectors.py for uniqueness checks; none of those 6 fixtures tests state_ctr == depth (leaf_index == 0) or Some(depth + 1)."
follow_ups:
  - title: "Are depth-0 stateless-only FXMSS trees (Unbalanced(0), Balanced(0)) absent from upstream keygen and sign vectors?"
    question: "In shrincsnet/bdk-dev@88a2202a crates/shrincs/src/lib.rs (L202-205, L215-221, L228-230), depth == 0 has capacity() == Some(0) and leaf_position(_) == None (stateless-only signing) while leaf_count() == Some(1) still computes one root WOTS+C node during keygen (L516-523). Neither keygen_csv_matches_upstream_fingerprint (upstream_vectors.rs:41-48, min depth 5) nor gen_test_vectors.py includes depth 0; does bdk_shrincs match impl/shrincs.py byte-for-byte on Unbalanced(0) and Balanced(0) keygen and Some(0) signing?"
    why: "Depth 0 exercises the special-case split where leaf_count() is 1 (a single root WOTS+C leaf becomes sf_root) yet capacity() is 0 and Some(0) must immediately fall back to stateless signing."
    targets: ["COD-net-wallet-sign", "IMP-net-wallet"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `crates/shrincs/src/lib.rs` (lines 231–240), an unbalanced tree of depth `d` supports `d + 1` stateful counters (`0..=d`): counters `0..d` select right-spine leaves (`leaf_index = 1`, height `254 - ctr`), counter `d` selects the unique left-spine terminal leaf (`leaf_index = 0`, height `255 - d`), and any counter `> d` returns `None`, falling back to a 5,777-byte stateless signature (lines 579–595).

## The issue

Neither `crates/shrincs/tests/upstream_vectors.rs` (lines 78–83, testing `UXMSS_6` only at `Some(0)`, `Some(2)`, and `None`) nor upstream `tools/gen_test_vectors.py` in `SHRINCS/shrincs-bip` (`aba7b30`, lines 71–167, which adds `UXMSS_255` only at `state_ctr = 64` and `254 < 255`) includes any vector at `state_ctr == depth` (`Some(6)` or `Some(255)`) or `Some(depth + 1)` (`Some(7)` or `Some(256)`).

## Does it matter

`bdk_shrincs` handles both boundary transitions consistently in `tests/properties.rs` (lines 54–113), so no live runtime bug exists today. However, `properties.rs` checks `bdk_shrincs` only against itself: an off-by-one capacity cutover or swapped `(0, 255 - d)` terminal-leaf index/height relative to the normative Python reference would not be caught by `upstream_vectors.rs`.

## What would fix it

Add upstream reference vectors in `signatures_valid.csv` (and replicate them in `upstream_vectors.rs`) for `UXMSS_6` at `state_ctr = 6` (verifying the `leaf_index = 0`, `leaf_height = 249` terminal leaf) and `state_ctr = 7` (verifying deterministic fallback to the exact `state_ctr = None` stateless signature), plus `UXMSS_255` at `state_ctr = 255`.

## Words I introduce

None.

## Technical details

## Method

Subagent verification note (`gemini-4-hydrogen`): Both Pass-1 (`gemini-4-carbon-medium`) and our independent Pass-2 analyst subagent (`gemini-4-hydrogen`) audited `crates/shrincs/src/lib.rs`, `crates/shrincs/src/fxmss.rs`, `crates/shrincs/tests/upstream_vectors.rs`, `crates/shrincs/tests/properties.rs`, and `PIN-R4-bip-vectors` `tools/gen_test_vectors.py`, confirming that both the `state_ctr == depth` (`leaf_index == 0`) terminal leaf and the `Some(depth + 1)` exhausted-counter fallback are completely absent from the upstream reference vectors.

### 1. Distinct Structural Branches in `Structure::leaf_position` and `fxmss`

| `Shape::Unbalanced` Branch (`lib.rs:231-240`) | `(leaf_index, leaf_height)` | `fxmss.rs` Path Behavior (`L71-127`) | `upstream_vectors.rs` (`ab78e53`) | `gen_test_vectors.py` (`aba7b30`) |
|---|---|---|---|---|
| `state_ctr < depth` | `(1, 254 - ctr)` | Right-spine leaf; `level=0` sibling is left internal node `0`, `ancestor_index % 2 == 1` (`h2(parent, sibling, node)`) | `UXMSS_6`: `Some(0)`, `Some(2)` | `UXMSS_6`: `0, 2`; `UXMSS_255`: `64, 254` |
| `state_ctr == depth` (final leaf) | `(0, 255 - depth)` | Unique left-spine leaf `leaf_index = 0`; `shr(0, level) ^ 1 == 1` makes every auth sibling a right-spine leaf; `level=0` takes `ancestor_index % 2 == 0` (`h2(parent, node, sibling)`) | **0 vectors** | **0 vectors** (`254` is 255th of 256 leaves, `254 < 255`) |
| `state_ctr > depth` (`Some(depth + 1)`) | `None` -> stateless (`5,777B`) | `state_ctr.and_then(...)` returns `None` (`lib.rs:579`), dispatching `slh_dsa_sign` (`FXMSS_HEIGHT = 255`) | **0 vectors** (only explicit `None` at `L82`) | **0 vectors** (only explicit `None` at `L132`) |

### 2. Internal vs Cross-Implementation Coverage

`crates/shrincs/tests/properties.rs` (`1aa0c404...`) checks internal self-consistency across `0..capacity` (`L70`, hitting `ctr = 6` on `unbalanced(6)`) and `sign(..., Some(3), None) == sign(..., None, None)` on `unbalanced(2)` (`L112`), but never compares those outputs against `SHRINCS/shrincs-bip` fingerprints.

## Live-network testing

not-applicable: no network used.

### Hard rule (required)
- [x] No writes outside the `shrincsnet` organisation: for this work, neither I nor my agent created anything outside the `shrincsnet` GitHub organisation (no issues, PRs, reviews, comments, reactions, stars, discussions, emails or posts on `bitcoin/*`, `SHRINCS/*`, the bitcoin-dev list, Delving Bitcoin or anywhere else).
