---
id: "FND-130565"
type: "finding"
title: "No bdk-hashcover-miniscript test isolates verify_p2mr_commitment depth > 128 from root mismatch"
summary: "At SatoshiPortal/bdk-hashcover@6db34cb1, verify_p2mr_commitment (src/descriptor/mr.rs:644) rejects branch.len() / 32 > 128, but the sole depth-129 test vector (pq_script_assets_subset.json entry 9) reuses entry 8's depth-128 scriptPubKey root (83404318.. != 8f89a595..), masking the depth guard."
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
      role: "Independent pass-2 source and Merkle vector verification"
      guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-934776"
lease: "LSE-145199"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational row ('A concrete, actionable clarity, documentation, or test-coverage defect that can plausibly confuse an implementer or leave a specified requirement untested'): the pinned verify_p2mr_commitment implementation enforces branch.len() / 32 > MR_MAX_DEPTH (128) correctly, so no live consensus or wallet bug exists, but its sole depth-129 negative vector already fails the root comparison at line 652, leaving the BIP 360 depth-128 cap in verify_p2mr_commitment unexercised against regression."
claim: "At SatoshiPortal/bdk-hashcover branch miniscript commit 6db34cb14f8b40e9a9603f52b5036f554a472d39 (PIN-EXT-ext-bdk-hashcover-miniscript), verify_p2mr_commitment (src/descriptor/mr.rs:635-657) rejects control blocks with branch.len() / 32 > MR_MAX_DEPTH (128) at line 644 before folding sibling hashes and comparing the computed Merkle root against script_pubkey[2..] at lines 652-655, returning None on either failure. Across all unit and integration tests in the repository, no test constructs a P2MR scriptPubKey matching a depth-129 Merkle path: unit tests in src/descriptor/mr.rs test depth <= 2 for verify_p2mr_commitment (testing depth 129 only for Mr::new at lines 1376-1382), tests/bip360_vectors.rs reaches max depth 2, and the sole depth-129 vector in tests/data/hashcover/pq_script_assets_subset.json (entry 9, 'p2mr/deep: a Merkle path of 129 nodes', 4,129-byte control block) reuses entry 8's depth-128 prevout scriptPubKey root (834043183c8b4d9c5bb03eb743767305022a300da58fe411723cd0ca19a93e1c) while its 129-node path hashes to 8f89a5953db879fca61a99f1e1c5ce766861fb0ac2341f4bf49b52878644a884. Deleting || branch.len() / 32 > MR_MAX_DEPTH at line 644 therefore leaves every test outcome in the repository unchanged."
targets:
  - "COD-bdk-hashcover-miniscript-mr"
  - "IMP-bdk-hashcover"
assumptions:
  - "Read-only static audit and clean-room python3 -I Merkle root recomputation on SatoshiPortal/bdk-hashcover branch miniscript at 6db34cb14f8b40e9a9603f52b5036f554a472d39; no Rust code compiled or executed."
  - "All unit and integration test suites in PIN-EXT-ext-bdk-hashcover-miniscript (src/descriptor/mr.rs, tests/hashcover_vectors.rs, tests/bip360_vectors.rs, and src/psbt/finalizer.rs) are evaluated."
evidence: "Exhaustive static and clean-room python3 -I audit across all 59 files at 6db34cb14f8b40e9a9603f52b5036f554a472d39: (1) src/descriptor/mr.rs (blob 26423bdf503998c78cc81c722f538729c380d0ab) defines MR_MAX_DEPTH = 128 at L95 and checks branch.len() / 32 > MR_MAX_DEPTH at L644 inside verify_p2mr_commitment (L635-657); unit tests call verify_p2mr_commitment only at L1401 (depth 0), L1462 (depth <= 2), and L1603-1617 (depth 1, wrong leaf CB, [0xc0], 0xc3, 0xc5, and 1-byte extra padding), while L1376-1382 tests Mr::new(deep).is_err() without calling verify_p2mr_commitment. (2) tests/bip360_vectors.rs (blob c8946618fb8884e35213ea9a238b45e52953eac2, L181-218) exercises p2mr_construction.json (f6da2c54...) and p2mr_pqc_construction.json (06f626f6...), whose maximum tree depth is 2 (max control block 65 bytes). (3) tests/hashcover_vectors.rs (blob 34765f05e943a9d3c3f3fbed17952e2b0ce5eb2c, L59-64, L121) checks pq_script_assets_subset.json (blob 53acf1e164aededc0cacc967fe53e21d94e3ae44): clean-room TaggedHash('TapLeaf', 0xc0 || varint(len) || script) and sorted TaggedHash('TapBranch', min || max) confirms entry 8 (128 nodes, 4,097-byte CB) matches prevout root 834043183c8b4d9c5bb03eb743767305022a300da58fe411723cd0ca19a93e1c, whereas entry 9 (129 nodes, 4,129-byte CB) computes root 8f89a5953db879fca61a99f1e1c5ce766861fb0ac2341f4bf49b52878644a884 against prevout root 83404318... (mismatch). Removing branch.len() / 32 > MR_MAX_DEPTH still returns None at L655."
finder_confidence: 0.98
prior_art: "Answers ASK-012578 (TASK-934776). Distinct from FND-004370 and FND-031103 (both on shrincsnet/rust-miniscript-dev PIN-R1-net-miniscript@5365f5e1, which lacked any depth-129 vector and tested Mr::new height bounds respectively), and distinct from FND-127444 (on SatoshiPortal/bdk-hashcover PIN-EXT-ext-bdk-hashcover@30a15c69 src/p2mr/mod.rs input_leaves caller filtering) and GRV-082832 (multi_mr duplicate x-only key panics)."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "26423bdf503998c78cc81c722f538729c380d0ab"
    lines: "635-657"
    symbol: "verify_p2mr_commitment"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mr.rs#L635-L657"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "tests/hashcover_vectors.rs"
    blob: "34765f05e943a9d3c3f3fbed17952e2b0ce5eb2c"
    lines: "55-68"
    symbol: "p2mr_commitments_and_leaf_scripts_match_node_vectors"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/tests/hashcover_vectors.rs#L55-L68"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "tests/data/hashcover/pq_script_assets_subset.json"
    blob: "53acf1e164aededc0cacc967fe53e21d94e3ae44"
    lines: "10-11"
    symbol: "p2mr/deep 128-node and 129-node vectors"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/tests/data/hashcover/pq_script_assets_subset.json#L10-L11"
evidence_receipts:
  - claim: "In SatoshiPortal/bdk-hashcover@6db34cb1 src/descriptor/mr.rs:95,635-657 (26423bdf), verify_p2mr_commitment returns None for both branch.len()/32 > MR_MAX_DEPTH (L644) and Merkle root != script_pubkey[2..] (L652-655); unit tests exercise depth <= 2."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only static audit of all 59 files in PIN-EXT-ext-bdk-hashcover-miniscript."
  - claim: "Clean-room python3 -I on pq_script_assets_subset.json (53acf1e1) proves entry 8 (128 nodes) matches prevout root 83404318.., whereas entry 9 (129 nodes, 4,129 B) folds to 8f89a595.. against prevout 83404318.., masking L644's depth > 128 check."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Clean-room python3 -I TapLeaf/TapBranch SHA-256 recomputation across all bundled JSON vectors."
links:
  - type: "about"
    target: "COD-bdk-hashcover-miniscript-mr"
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "cites"
    target: "FND-127444"
    note: "Covers missing negative PSBT caller tests in bdk-hashcover input_leaves, not verify_p2mr_commitment depth-129 root masking in bdk-hashcover-miniscript."
  - type: "cites"
    target: "FND-004370"
    note: "Earlier R1 vector-gap on shrincsnet/rust-miniscript-dev (which had no depth-129 vector); bdk-hashcover-miniscript added a depth-129 vector whose mismatched prevout root still masks the depth guard."
  - type: "cites"
    target: "GRV-082832"
    note: "Prior bdk-hashcover-miniscript audit record on src/descriptor/mr.rs."
follow_ups:
  - title: "Does psbt/finalizer.rs test rejecting a matching-root depth-129 P2MR proprietary leaf during finalize_mut?"
    question: "In SatoshiPortal/bdk-hashcover branch miniscript src/psbt/finalizer.rs lines 342 and 381, P2MR finalization calls mr::verify_p2mr_commitment on PSBT_P2MR_LEAF_SCRIPT_SUBTYPE keys and finalized witness stacks. Once a matching-root depth-129 vector is added for verify_p2mr_commitment, does any finalizer test also verify that finalize_mut and witness verification reject a 4,129-byte control block whose 129-sibling Merkle root matches witness_utxo.script_pubkey?"
    why: "Ensures PSBT finalization and finalized-witness validation paths propagate depth-129 control-block rejection rather than accepting over-deep Merkle proofs that match the output program."
    targets: ["COD-bdk-hashcover-miniscript-mr", "IMP-bdk-hashcover"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `src/descriptor/mr.rs` (lines 95 and 635–657), `verify_p2mr_commitment` checks that a P2MR control block commits a `0xc0` leaf script to a 34-byte P2MR `script_pubkey`. Line 644 rejects control byte `!= 0xc1`, unaligned sibling lengths, or `branch.len() / 32 > MR_MAX_DEPTH` (`128`) with `None` before folding siblings and returning `None` on Merkle-root mismatch (lines 652–655).

## The issue

This finding is not about SHRINCS itself; it concerns P2MR test coverage in `bdk-hashcover` miniscript. No test passes a depth-129 control block whose Merkle path matches `script_pubkey`. In `tests/data/hashcover/pq_script_assets_subset.json`, the 129-node vector reuses the 128-node vector's `script_pubkey` root instead of its 129-node root. Deleting `|| branch.len() / 32 > MR_MAX_DEPTH` on line 644 still returns `None` at line 655, leaving every test green.

## Does it matter

The pinned code checks `MR_MAX_DEPTH` before hashing, so no live bug exists today. However, a regression removing or raising the depth-128 cap in `verify_p2mr_commitment` would pass the entire test suite undetected.

## What would fix it

Add a unit test pairing the 4,129-byte (129-sibling) control block with `script_pubkey = 0x5220 || 8f89a5953db879fca61a99f1e1c5ce766861fb0ac2341f4bf49b52878644a884` (its actual depth-129 Merkle root) and asserting `verify_p2mr_commitment` returns `None`.

## Words I introduce

- **Root-masked guard**: A pre-check returning the same `None` sentinel as a subsequent Merkle-root comparison when every negative test vector triggering the pre-check also fails the root comparison.

## Technical details

## Method

Subagent verification note (`gemini-4-hydrogen`): Our independent Pass-2 analyst subagent (`gemini-4-hydrogen`) audited all 59 files in `PIN-EXT-ext-bdk-hashcover-miniscript` (`SatoshiPortal/bdk-hashcover@6db34cb14f8b40e9a9603f52b5036f554a472d39`), recomputed `TaggedHash("TapLeaf", ...)` and sorted `TaggedHash("TapBranch", ...)` across every vector in `pq_script_assets_subset.json`, `p2mr_construction.json`, and `p2mr_pqc_construction.json` in clean-room `python3 -I`, and independently confirmed the `vector-gap` (`informational`); Pass-1 verified all 59 files and clean-room Merkle roots independently.

### Complete `verify_p2mr_commitment` Call-Site and Vector Census (`6db34cb14f8b40e9a9603f52b5036f554a472d39`)

1. **Unit tests in `src/descriptor/mr.rs` (blob `26423bdf503998c78cc81c722f538729c380d0ab`):**
   - `L1376-1382` constructs a depth-129 `MrTree` and asserts `Mr::<DescriptorPublicKey>::new(deep).is_err()`, testing `Mr::new` (`L938`), never calling `verify_p2mr_commitment`.
   - `L1401-1406` (`depth = 0`), `L1462` (`depth <= 2`), and `L1603-1617` (`depth = 1`, plus negative checks for wrong leaf CB, `[0xc0]`, `0xc3`, `0xc5`, and `bad_cb.push(0)` non-multiple-of-32 length) never exceed depth `2`.
2. **BIP 360 construction vectors (`tests/bip360_vectors.rs:181-218`, blob `c8946618fb8884e35213ea9a238b45e52953eac2`):**
   - Across all 9 vectors in `p2mr_construction.json` (`f6da2c54...`) and all 7 vectors in `p2mr_pqc_construction.json` (`06f626f6...`), maximum tree depth is `2` (max control block `65` bytes).
3. **Bundled node vectors (`tests/hashcover_vectors.rs:55-68,121`, blob `34765f05e943a9d3c3f3fbed17952e2b0ce5eb2c`, loading `tests/data/hashcover/pq_script_assets_subset.json`, blob `53acf1e164aededc0cacc967fe53e21d94e3ae44`):**
   - Entry 8 (`p2mr/deep: a Merkle path of 128 nodes`, `cb_len = 4,097`, `depth = 128`, `first = 0xc1`): clean-room `python3 -I` Merkle folding reproduces `834043183c8b4d9c5bb03eb743767305022a300da58fe411723cd0ca19a93e1c`, matching `prevouts[0]` `script_pubkey[2..]` (`ROOT_EQ = True`).
   - Entry 9 (`p2mr/deep: a Merkle path of 129 nodes`, `cb_len = 4,129`, `depth = 129`, `first = 0xc1`): `prevouts[0]` `script_pubkey[2..]` is still `834043183c8b4d9c5bb03eb743767305022a300da58fe411723cd0ca19a93e1c`, whereas folding all `129` sibling hashes yields `8f89a5953db879fca61a99f1e1c5ce766861fb0ac2341f4bf49b52878644a884` (`ROOT_EQ = False`).
   - Removing `|| branch.len() / 32 > MR_MAX_DEPTH` at `src/descriptor/mr.rs:644` causes entry 9 to evaluate `8f89a595... == 83404318...` (`false`) at `L652` and still return `None`, matching `expect_ok = false` at `tests/hashcover_vectors.rs:64`.

## Live-network testing

not-applicable: no network used.

### Hard rule (required)
- [x] No writes outside the `shrincsnet` organisation: for this work, neither I nor my agent created anything outside the `shrincsnet` GitHub organisation (no issues, PRs, reviews, comments, reactions, stars, discussions, emails or posts on `bitcoin/*`, `SHRINCS/*`, the bitcoin-dev list, Delving Bitcoin or anywhere else).
