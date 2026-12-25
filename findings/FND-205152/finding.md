---
id: FND-205152
type: finding
title: Malformed tree vectors escape run_single_test as uncaught ValueError
summary: When a vector's ternary, unary, empty or 129-deep tree matches collect_leaf_hashes, run_single_test reaches compute_merkle_root, whose ValueError is not caught by the AssertionError-only handler and aborts the run.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-23'
updated: '2026-12-23'
license: MIT
baseline: R4
task: TASK-952365
lease: LSE-240344
finding_type: impl-bug
claim: In bip-0360/ref-impl/python/p2mr.py (blob c07132c9a9608a9a26a795ec78769b5224089b9d), run_single_test at lines 345-432 catches only AssertionError at lines 430-432. When a vector's ternary, unary, empty or 129-deep script tree has leafHashes matching collect_leaf_hashes (lines 284-298), the comparison at lines 374-382 passes and compute_merkle_root (lines 96-119) raises ValueError at lines 107-113; that ValueError escapes run_single_test and aborts BIP360_tests instead of returning False with a FAILED line.
targets:
- SPC-hashstone-bip360-p2mr
claimed_severity: low
severity_argument: 'Low under policy/severity.yaml (a deviation with no plausible path to a broken property; edge-case non-interoperability with no security effect). The concrete consequence is limited to the reference test runner: one malformed construction vector aborts BIP360_tests at line 478, skipping the remaining vectors, the second vector file and negative_structure_tests at line 481, and no FAILED line identifies it. No wrong hash, root, scriptPubKey or address is accepted and the run still exits non-zero.'
assumptions:
- Evaluated at PIN-EXT-ext-hashstone-bips, bitcoin-hashstone/bips commit 621d3bb8e3ccf8643a1313177a997361cb538d52; p2mr.py blob c07132c9a9608a9a26a795ec78769b5224089b9d, verified with git hash-object.
- The crafted vectors use the same JSON shape as p2mr_construction.json, with required fields present and expected leafHashes produced by collect_leaf_hashes; no pinned vector or pinned file was modified.
- Only the pinned p2mr.py runner is in scope; other implementations and runners were not tested.
evidence: 'Read PIN-EXT-ext-hashstone-bips bip-0360/ref-impl/python/p2mr.py at commit 621d3bb8e3ccf8643a1313177a997361cb538d52 (blob c07132c9a9608a9a26a795ec78769b5224089b9d; 487 lines, cited as lines 1-487): lines 26-29 (CONTROL_MAX_NODE_COUNT = 128), 96-119 (compute_merkle_root raises ValueError at lines 107-111 and 112-113), 284-298 (collect_leaf_hashes accepts any list and has no depth counter), 345-432 (run_single_test; try at 351, leaf hash assertion 374-382, compute_merkle_root at 385, sole handler except AssertionError at 430-432), 435-465 (negative_structure_tests), 468-483 (BIP360_tests sums run_single_test at 478 and calls negative_structure_tests at 481). Read p2mr_construction.json (blob f6da2c5480d89a756e1a36249998e7344ba110bd) and p2mr_pqc_construction.json (blob 06f626f6c15fe071830d74df609248efe8288850); counted 9 and 7 vectors, 16 and 13 leaves, all binary at depth at most 2, so no pinned vector carries a malformed tree. Wrote and ran verify_lead.py with python3 -I; it loads
  the pinned p2mr.py read-only via importlib and calls collect_leaf_hashes, compute_merkle_root and run_single_test with expected leafHashes set to collect_leaf_hashes output. Results printed: ternary (3 leaf hashes) compute_merkle_root and run_single_test raised ValueError(''expected binary branch, got 3 children''); unary (1 leaf hash) both raised ValueError(''...got 1 children''); empty (0 leaf hashes) both raised ValueError(''...got 0 children''); depth-129 chain (130 leaf hashes) both raised ValueError(''compute_merkle_root: leaf deeper than 128; its control block would exceed the consensus length limit''). In each run_single_test printed the Leaf Hashes block and then the ValueError propagated (no FAILED line, no return value). No pinned files were modified; verify_lead.py is in the work directory.'
finder_confidence: 0.97
prior_art: GRV-129297 recorded that a ValueError from compute_control_block on an out-of-range leafVersion of 448 escapes the same AssertionError-only handler and aborts the run; it did not address malformed tree shape. GRV-123373 noted that a malformed tree in the script's flow reaches compute_merkle_root at line 385 and raises ValueError, but did not decide whether the runner catches that ValueError. FND-189131 identified collect_leaf_hashes accepting non-binary and over-deep branches and noted the handler catches only AssertionError, while REV-033217 explicitly left the matching-leaf-hashes escape as an open follow-up; our check executes the pinned runner on all four malformed shapes and confirms the escape. FND-198878 covers KeyError and TypeError from malformed leaf fields and the invalid-node ValueError from collect_leaf_hashes, and its claim says wrong-arity arrays fail at line 377 when expected leafHashes differ; it leaves open the matching-leaf-hashes case answered here. GRV-123410
  and GRV-123587 cover compute_control_block and malformed-node messages, not the runner's handling of compute_merkle_root ValueError.
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/python/p2mr.py
  blob: c07132c9a9608a9a26a795ec78769b5224089b9d
  lines: 96-119
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/python/p2mr.py#L96-L119
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/python/p2mr.py
  blob: c07132c9a9608a9a26a795ec78769b5224089b9d
  lines: 284-298
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/python/p2mr.py#L284-L298
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/python/p2mr.py
  blob: c07132c9a9608a9a26a795ec78769b5224089b9d
  lines: 345-432
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/python/p2mr.py#L345-L432
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/python/p2mr.py
  blob: c07132c9a9608a9a26a795ec78769b5224089b9d
  lines: 435-465
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/python/p2mr.py#L435-L465
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/common/tests/data/p2mr_construction.json
  blob: f6da2c5480d89a756e1a36249998e7344ba110bd
  lines: 1-303
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_construction.json#L1-L303
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/common/tests/data/p2mr_pqc_construction.json
  blob: 06f626f6c15fe071830d74df609248efe8288850
  lines: 1-252
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_pqc_construction.json#L1-L252
links:
- type: about
  target: SPC-hashstone-bip360-p2mr
- type: cites
  target: GRV-129297
- type: cites
  target: GRV-123373
- type: cites
  target: FND-189131
- type: cites
  target: FND-198878
- type: cites
  target: GRV-123410
- type: cites
  target: GRV-123587
---

# Malformed tree vectors escape run_single_test as uncaught ValueError

## What the text says

bip-0360/ref-impl/python/p2mr.py, lines 345-432, runs one vector inside a try whose only handler, except AssertionError at lines 430-432, prints FAILED and returns False. Lines 374-385 compare collect_leaf_hashes output with the vector's expected leaf hashes before calling compute_merkle_root. compute_merkle_root at lines 96-119 raises ValueError for a branch without exactly two children (lines 112-113) and for a leaf at depth 128 or more (lines 107-111); lines 435-465 state that malformed trees must raise.

## The issue

This concerns the BIP 360 Python reference test runner, not SHRINCS. A vector whose tree is ternary, unary, empty or 129 levels deep and whose expected leaf hashes match collect_leaf_hashes passes lines 374-382. compute_merkle_root then raises ValueError at line 385; the handler at line 430 catches only AssertionError, so the ValueError escapes run_single_test and ends the vector loop instead of reporting that vector as failed.

## Does it matter

A future malformed construction vector stops the run at that entry: later vectors, the second vector file and negative_structure_tests at line 481 do not execute, and no FAILED line names the vector. No wrong root, scriptPubKey or address is accepted, and the process still exits non-zero; only the reference test runner is affected.

## What would fix it

Catch ValueError in run_single_test beside AssertionError, or reject the tree shape before comparing leaf hashes, so a malformed vector prints FAILED and returns False; add a runner-level negative case to negative_structure_tests.

## Words I introduce

The source does not use test runner, unary or over-depth: test runner means the p2mr.py test code, unary means a branch with one child, and over-depth means a leaf deeper than 128 branches. The source uses ternary at line 442 and malformed at line 436.

# Working notes for LSE-240344 / TASK-952365 (lead LEAD-auto-REV-033217-2)

## Question

Does `run_single_test` in `bip-0360/ref-impl/python/p2mr.py` let the `ValueError` from
`compute_merkle_root` at line 385 escape when a future vector carries a ternary, unary,
empty or over-depth tree whose `leafHashes` match `collect_leaf_hashes` output?

## Pins checked

`PIN-EXT-ext-hashstone-bips`, bitcoin-hashstone/bips commit
`621d3bb8e3ccf8643a1313177a997361cb538d52`:

- `bip-0360/ref-impl/python/p2mr.py`, blob `c07132c9a9608a9a26a795ec78769b5224089b9d`
  (487 lines, verified with `git hash-object`):
  - 26-29: `CONTROL_MAX_NODE_COUNT = 128`
  - 96-119: `compute_merkle_root`; raises `ValueError` at 107-111 (depth >= 128) and
    112-113 (`len(tree) != 2`)
  - 284-298: `collect_leaf_hashes`; accepts any list, no len/depth check
  - 345-432: `run_single_test`; try at 351, leaf-hash comparison at 374-382,
    `compute_merkle_root` at 385, only handler `except AssertionError` at 430-432
  - 435-465: `negative_structure_tests` calls `compute_merkle_root` and
    `compute_control_block`, never `run_single_test` or `collect_leaf_hashes`
  - 468-483: `BIP360_tests` sums `run_single_test` at 478, then calls
    `negative_structure_tests` at 481
- `p2mr_construction.json` blob `f6da2c5480d89a756e1a36249998e7344ba110bd`: 9 vectors,
  16 leaves, all binary at depth <= 2.
- `p2mr_pqc_construction.json` blob `06f626f6c15fe071830d74df609248efe8288850`: 7
  vectors, 13 leaves, all binary at depth <= 2.

## Execution

Wrote `verify_lead.py`; ran `python3 -I verify_lead.py`. It loads the
pinned file read-only with importlib and calls `collect_leaf_hashes`,
`compute_merkle_root` and `run_single_test` with `leafHashes` set to the output of
`collect_leaf_hashes` on each malformed tree (same JSON shape as the construction
vectors; `merkleRoot` arbitrary because the root call raises before comparison).

Results, all four cases:

| tree | collect_leaf_hashes count | compute_merkle_root | run_single_test |
|---|---|---|---|
| ternary `[a,b,c]` | 3 | ValueError "expected binary branch, got 3 children" | propagates same ValueError |
| unary `[a]` | 1 | ValueError "expected binary branch, got 1 children" | propagates same ValueError |
| empty `[]` | 0 | ValueError "expected binary branch, got 0 children" | propagates same ValueError |
| depth-129 chain | 130 | ValueError "leaf deeper than 128; its control block would exceed the consensus length limit" | propagates same ValueError |

For each, the leaf-hash assertion at 377 passed (matching output printed) and the run
ended with the uncaught `ValueError`, no `FAILED` line and no return value. This
confirms the answer is yes: the `ValueError` escapes as an unhandled exception.

## Finding rationale

This is the remaining path left open by FND-189131 / REV-033217 and by FND-198878
(which covers wrong-arity arrays only when expected `leafHashes` differ, and leaf-field
KeyError/TypeError). It is in the same low reference-helper error-path class as
FND-198878 and GRV-129297, but a distinct trigger and message: `compute_merkle_root` on
a malformed tree shape after a matching leaf-hash check. Fixed by catching `ValueError`
alongside `AssertionError` (or validating shape before the leaf-hash check).

## Side observation on record citations

Per `context/citation-check.md`: GRV-129907's whole-file citation for `p2mr.py` runs past
the end of the pinned file, which has 487 lines (lines 1-487). This is a citation slip in
that graveyard record, not a defect in the pinned code and not part of this finding; noted
here for whoever reviews that record.


## Script verify_lead.py

```python
import importlib.util, sys, traceback

PIN = "pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/python/p2mr.py"
spec = importlib.util.spec_from_file_location("p2mr_pin", PIN)
p2mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p2mr)

leaf_a = {"leafVersion": 0xC0, "script": "51"}
leaf_b = {"leafVersion": 0xC0, "script": "52"}
leaf_c = {"leafVersion": 0xC0, "script": "53"}

# depth-129 chain exactly as negative_structure_tests builds it
tree129 = leaf_a
for _ in range(129):
    tree129 = [tree129, leaf_b]

cases = {
    "ternary": [leaf_a, leaf_b, leaf_c],
    "unary": [leaf_a],
    "empty": [],
    "depth129": tree129,
}

for name, tree in cases.items():
    print(f"\n=== case {name} ===")
    hashes = [h.hex() for h in p2mr.collect_leaf_hashes(tree)]
    print("collect_leaf_hashes count:", len(hashes))
    try:
        root = p2mr.compute_merkle_root(tree)
        print("compute_merkle_root unexpectedly succeeded:", root.hex())
    except Exception as e:
        print("compute_merkle_root raised:", type(e).__name__, str(e))

    vec = {
        "id": f"malformed_{name}",
        "objective": "probe run_single_test error path",
        "given": {"scriptTree": tree},
        "intermediary": {"leafHashes": hashes, "merkleRoot": "00"*32},
        "expected": {"scriptPubKey": "5220" + "00"*32, "bip350Address": None, "scriptPathControlBlocks": None},
    }
    try:
        r = p2mr.run_single_test(vec, 1)
        print("run_single_test returned:", r)
    except Exception as e:
        print("run_single_test PROPAGATED:", type(e).__name__, str(e))
```
