---
id: "FND-200284"
type: "finding"
title: "No hashstone test or vector spends a depth-zero P2MR leaf of unknown version with the discourage flag"
summary: "At b469e9c9 the 168 checked-in asset rows never set SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION, feature_p2mr.py tests depth 0 only as 0xc0 and 0xc2, and its unknown-version 0xc4 leaf is at depth 2; the depth-zero unknown-leaf discouragement path is unpinned."
authors: [6951694]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214-unrestricted"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-955273"
lease: "LSE-234553"
finding_type: "vector-gap"
claimed_severity: "informational"
claim: >-
  At bitcoin-hashstone/bitcoin b469e9c9409301429f46a1fbeda005df702e7ca0
  (PIN-EXT-ext-hashstone-rest), the P2MR branch calls ExecuteTapleaf for a leaf
  at every depth including control size 1 + 32*0 (src/script/interpreter.cpp
  blob 49112ff9 L2222-2251, L2250 comment "Leaves run at every depth"), and
  ExecuteTapleaf returns SCRIPT_ERR_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION for
  any leaf version other than 0xc0 or 0xc2 when
  SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION is set (L2133-2148,
  error at L2140-2141). No checked-in test or vector at that commit spends a
  one-leaf P2MR tree (one-byte control block) with a leaf version other than
  0xc0 or 0xc2 and the discourage flag set: none of the 168 rows of
  src/test/data/pq_script_assets.json (blob bbd10b27) lists that flag in
  `flags`, the flag-variation harness varies only five deployment flags
  (src/test/pq_script_assets_tests.cpp blob be665dc9 L26-47), and
  test/functional/feature_p2mr.py (blob c1fc6617) uses depth 0 only for leaf
  version 0xc0 (L211-214) and 0xc2 (L349-350, L363); its 0xc4 leaf is at depth
  2 (L186-188, L193) and its relay check of the unknown-version rejection is
  that depth-2 spend (L276-281). test/functional/feature_tapscript_c2.py
  (blob 76632024) builds only witness v1 Taproot outputs (L314-326, L478) and
  never a P2MR program. At depth zero the net-node rule set returns its own
  SCRIPT_ERR_DISCOURAGE_P2MR_DEPTH_ZERO before looking at the leaf version
  (shrincsnet/bitcoin-dev d8b78453, src/script/interpreter.cpp blob 2f398930
  L2270-2290), so this untested shape is the one depth where the two rule sets
  return different errors under the same flag.
targets:
  - "COD-hashstone-pr7-p2mr-witness"
  - "SPC-net-node-p2mr-spending"
severity_argument: >-
  Informational row of policy/severity.yaml (severity-4): a concrete
  test-coverage defect, the vector-gap class. No node output is known to be
  wrong; consensus accepts the spend without the flag in both rule sets. What
  is missing is a vector that pins the order of the depth-zero check and the
  unknown-leaf check: an implementation that dispatches on leaf version before
  depth returns SCRIPT_ERR_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION at depth zero
  and passes every existing vector, while the pinned net-node returns
  SCRIPT_ERR_DISCOURAGE_P2MR_DEPTH_ZERO.
assumptions:
  - "Static reading only; nothing was built or run and no node, test binary or compiler was executed."
  - "Cited files were fetched raw at b469e9c9409301429f46a1fbeda005df702e7ca0 (hashstone) and d8b78453361927175ce9c3c4465bd9294659f26a (net-node) and verified with git hash-object against PIN-EXT-ext-hashstone-rest and PIN-R4-net-node."
  - "The census covers the checked-in src/test/ and test/functional/ files named in the question and the 168-row asset dump; the external script_assets_test.json downloaded at CI time is not pinned in the tree and is out of scope."
  - "The forbid-case reading of script_verify_flags is that the constants are OR-able bits; the flag name appears in no asset row's `flags` string, checked directly on the checked-in JSON."
evidence: >-
  Hashstone PR7 dispatch: src/script/interpreter.cpp (blob 49112ff9) defines
  ExecuteTapleaf at L2133-2148; L2136 takes leaf version 0xc0 to SigVersion
  TAPSCRIPT, L2138 takes 0xc2 with SCRIPT_VERIFY_TAPSCRIPT_C2, L2140-2141
  returns SCRIPT_ERR_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION when the discourage
  flag is set, L2142-2143 returns success otherwise. Its only P2MR caller is
  L2251 inside the witversion==2 branch L2222-2251, which has no control-size
  special case: L2240 checks 1+32m bounds (m 0..128) and L2250 comments
  "Leaves run at every depth of the tree (BIP 360 0.13.0)". src/script/interpreter.h
  (blob f4d6ea03) L258-260 defines TAPROOT_LEAF_MASK 0xfe and only 0xc0 and
  0xc2; there is no 0xc4 constant on this branch.  Vectors: src/test/data/pq_script_assets.json
  (blob bbd10b27) has 168 rows; decoding each prevouts CTxOut finds 36 P2MR
  rows (indices 86-121). A scan for the substring DISCOURAGE in every row's
  `flags` string returns none: the rows carry P2SH, DERSIG,
  CHECKLOCKTIMEVERIFY, CHECKSEQUENCEVERIFY, WITNESS, NULLDUMMY, TAPROOT, P2MR,
  TAPSCRIPT_C2 and, in row 121, no P2MR. Decoding the witness control blocks
  (last element, or second-to-last when the last starts 0x50) shows the only
  one-byte P2MR control blocks are 0xc1 (leaf 0xc0) at rows 97-99 and 0xc3
  (leaf 0xc2) at rows 109-110; every 0xc4 P2MR row (89, 96, 113) has a
  65-byte control block with first byte 0xc5, i.e. depth 2.  Harness:
  src/test/pq_script_assets_tests.cpp (blob be665dc9) L26-27 defines VARIED
  as P2SH, WITNESS, TAPROOT, P2MR and TAPSCRIPT_C2 only; L112-120 replaces
  those five bits and leaves every other flag as the row lists it, so the
  discourage flag is never added by the harness.  Functional tests:
  test/functional/feature_p2mr.py (blob c1fc6617) Tree L84-94 builds a witness
  v2 (OP_2) output with control bytes([version|1])+branch. L186-193 builds a
  depth-2 tree with ("future", CScript([OP_FALSE]), 0xc4) and expects success
  unexecuted; L193/L208/L233 use that depth-2 future leaf. L211-222 builds a
  depth-0 single-leaf tree with LEAF_VERSION_TAPSCRIPT and asserts the control
  is 0xc1 (L214). L349-369 builds two depth-0 single-leaf 0xc2 trees
  (p521leaf, p521nofn). The relay test at L276-281 calls testmempoolaccept on
  the depth-2 future leaf and asserts the reject-reason text contains the
  Taproot upgradable-version message; it does not build a depth-0 unknown
  leaf. test/functional/feature_tapscript_c2.py (blob 76632024) defines the c4
  leaf at L314 and builds the tree with taproot_construct at L326 (witness v1
  OP_1); L478 asserts relay rejection with ERR_LEAF_VERSION (L108 text) and
  block success for that one tree; the file constructs no witness v2 program.
  Net-node contrast: shrincsnet/bitcoin-dev d8b78453 src/script/interpreter.cpp
  (blob 2f398930) L2270-2277, when control.size() == P2MR_CONTROL_BASE_SIZE
  (one byte), returns SCRIPT_ERR_DISCOURAGE_P2MR_DEPTH_ZERO (L2274) under the
  discourage flag before any leaf-version test; only depth>0 reaches the leaf
  version checks at L2278-2291 and the unknown-version error at L2293-2294.
  src/script/interpreter.h (blob edd2912) defines P2MR_LEAF_PQC 0xc2 (L288) and
  P2MR_LEAF_ECC 0xc4 (L314).  Discriminating case: one-leaf P2MR output whose
  leaf script commits to leaf version 0xc6 (control block byte 0xc7, 33-byte
  program = Merkle root of that leaf), spent with the discourage flag set:
  the hashstone rule set returns SCRIPT_ERR_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION
  (L2140-2141 via L2251); the net-node rule set returns SCRIPT_ERR_DISCOURAGE_P2MR_DEPTH_ZERO
  (L2270-2274). Without the flag both return success, so the flag is what
  makes the vector discriminate.
finder_confidence: 0.8
prior_art: >-
  MCP duplicate_check on two record-style titles returned duplicate=false; MCP
  search on depth-zero P2MR unknown leaf version, discourage tests and vector
  coverage returned no finding on this shape. GRV-123944 (the record this
  follow-up came from) established that both implementations call one shared
  ExecuteTapleaf at every depth and that the net-node's distinct earlier error
  is the depth-zero one; it asked this exact question. GRV-125470 answered that
  no named test other than feature_p2mr.py spends a depth-0 P2MR tree with a
  future leaf version, for the four files it named, and noted the one-byte
  0xc5 shape is pinned nowhere; it did not examine the discourage flag in the
  asset rows, the harness VARIED set, or the error each rule set returns at
  depth zero under that flag. GRV-125959 records that hashstone executes a
  depth-zero P2MR leaf as BIP 360 0.13.0 defines it while the net-node still
  follows 0.12.0. GRV-126357 records the 0xc4/0xc5 multi-leaf and 0x50 annex
  vectors. GRV-128854 records that no 0xc2 test pins a depth-0 single-key leaf.
  This record adds the flag-column census of all 168 rows, the depth of each
  P2MR control block, and the error-code contrast at depth zero that the
  vector would pin.
links:
  - type: "about"
    target: "COD-hashstone-pr7-p2mr-witness"
  - type: "about"
    target: "SPC-net-node-p2mr-spending"
  - type: "cites"
    target: "GRV-123944"
    note: "Parent record: one ExecuteTapleaf serves P2TR and P2MR at every depth and the net-node has a distinct depth-zero error; this record is the follow-up on whether any test pins that boundary."
  - type: "cites"
    target: "GRV-125470"
    note: "Answered the coverage question for four named files; this record adds the discourage-flag column, the harness flag set and the depth-zero error contrast, and frames the gap as a vector-gap finding."
  - type: "cites"
    target: "GRV-125959"
    note: "Records the depth-zero execution rule of hashstone against the net-node's anyone-can-spend rule; this record reads the same branch under the discourage flag."
  - type: "cites"
    target: "GRV-126357"
    note: "Census of 0xc4/0xc5 and 0x50 annex P2MR vectors; this record adds that no row sets the discourage flag and that no row pairs depth zero with an unknown version."
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2133-2148"
    symbol: "ExecuteTapleaf: 0xc0, 0xc2 with flag, else discourage error, else success"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2133-L2148"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2222-2251"
    symbol: "VerifyWitnessProgram witversion 2 P2MR branch: no depth-zero case, ExecuteTapleaf at L2251"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2222-L2251"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.h"
    blob: "f4d6ea0391e301f09bc3eb04680e8da3b3a525ab"
    lines: "258-260"
    symbol: "TAPROOT_LEAF_MASK 0xfe, TAPROOT_LEAF_TAPSCRIPT 0xc0, TAPROOT_LEAF_TAPSCRIPT_C2 0xc2"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.h#L258-L260"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "84-94"
    symbol: "Tree: witness v2 output and control bytes([version|1])+branch"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L84-L94"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "186-214"
    symbol: "depth-2 future 0xc4 leaf and depth-0 single leaf with control 0xc1"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L186-L214"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "276-281"
    symbol: "relay rejection of the depth-2 future leaf with the Taproot upgradable-version message"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L276-L281"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "349-369"
    symbol: "depth-0 single-leaf P2MR trees with leaf version 0xc2 (p521leaf, p521nofn)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L349-L369"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "314-326"
    symbol: "c4 leaf in a taproot_construct (witness v1) tree"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L314-L326"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "478-478"
    symbol: "c4 succeeds unexecuted, relay ERR_LEAF_VERSION"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L478-L478"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/pq_script_assets_tests.cpp"
    blob: "be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c"
    lines: "26-47"
    symbol: "VARIED flag set and VariedCombinations: discourage flag never varied"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L26-L47"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/pq_script_assets_tests.cpp"
    blob: "be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c"
    lines: "112-120"
    symbol: "flag-substitution loop that keeps non-VARIED flags as the row lists them"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L112-L120"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "1-7491"
    symbol: "168 asset rows decoded: no DISCOURAGE flag, single-byte P2MR controls only 0xc1 and 0xc3"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1-L7491"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2270-2295"
    symbol: "net-node depth-zero discourage error before leaf-version dispatch"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2270-L2295"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.h"
    blob: "edd2912195585fd0d795dcefb7c6104d75c8eff9"
    lines: "288-288"
    symbol: "P2MR_LEAF_PQC 0xc2"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.h#L288-L288"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.h"
    blob: "edd2912195585fd0d795dcefb7c6104d75c8eff9"
    lines: "314-314"
    symbol: "P2MR_LEAF_ECC 0xc4"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.h#L314-L314"
follow_ups: []
---

## What the text says

In bitcoin-hashstone/bitcoin at b469e9c9, the P2MR witness branch calls one shared leaf runner at every depth, including a tree of one leaf, and that runner returns the Taproot upgradable-version error for any leaf version other than 0xc0 or 0xc2 when the discourage flag is set (src/script/interpreter.cpp, lines 2133-2148 and 2222-2251).

## The issue

This finding concerns the hashstone test suite, not the SHRINCS specification. No checked-in test or vector spends a one-leaf P2MR tree whose leaf version is neither 0xc0 nor 0xc2 with the discourage flag set. No asset row contains that flag, the harness varies only five deployment flags, and the functional tests use depth zero only with 0xc0 and 0xc2; unknown-version cases sit at depth two or in Taproot version 1 trees. At depth zero the net-node code returns its own depth-zero discourage error before it looks at the leaf version, so this shape is the one depth where the two rule sets return different errors under the same flag.

## Does it matter

What is missing is a vector that determines the order of the depth-zero and leaf-version checks: an implementation that checks leaf version first returns the upgradable-version error at depth zero and passes every existing vector, while the net-node code returns its depth-zero error.

## What would fix it

Add a vector for a one-leaf P2MR output whose control block is the single byte 0xc7 and whose leaf version is 0xc6, spent with the discourage flag set: the hashstone rule set returns the upgradable-version error, the net-node rule set its depth-zero error.

## Words I introduce

"depth zero": a P2MR script tree of one leaf, whose control block is a single byte. "discourage flag": the script flag SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION. "asset row": one entry of the checked-in pq_script_assets.json file.

# Working notes — LSE-234553 / TASK-955273 (LEAD-auto-GRV-123944-1)

## Question

Does any hashstone test pin the discourage error for a depth-zero P2MR unknown leaf version? At bitcoin-hashstone/bitcoin b469e9c94093, does any test or vector spend a one-leaf P2MR tree with a leaf version other than 0xc0 or 0xc2 and the discourage flag set, or do feature_p2mr.py and feature_tapscript_c2.py only cover depth-zero 0xc0 and multi-leaf 0xc4?

## Answer

No test or vector spends that shape. Feature_p2mr.py covers depth zero only as 0xc0 and 0xc2, its 0xc4 leaf is at depth 2, feature_tapscript_c2.py's 0xc4 leaf is in a witness-v1 Taproot tree, and no asset row sets the discourage flag. This is recorded as a vector-gap finding (informational) rather than a null result because the untested shape is exactly the depth where the hashstone and net-node rule sets return different errors.

## Method

Static reading only. Fetched raw at the pinned commits, verified blobs with git hash-object (all match PIN-EXT-ext-hashstone-rest and PIN-R4-net-node), decoded the 168 asset rows with a Python script (prevout CTxOut parsing, witness control-block depth, flags string), and read both functional tests and the asset harness. Nothing was built, run or timed.
