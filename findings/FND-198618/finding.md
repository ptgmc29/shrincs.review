---
id: FND-198618
type: finding
title: p2mr.py negative tests omit walk_script_tree_paths and collect_control_blocks
summary: In p2mr.py, negative_structure_tests calls only compute_merkle_root and compute_control_block (not on a ternary branch). walk_script_tree_paths and collect_control_blocks run only on 13 valid, binary, depth-at-most-2 vector trees, so the assert at line 308 is untested and removed under python -O.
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
task: TASK-953700
lease: LSE-232476
finding_type: vector-gap
claim: 'At bitcoin-hashstone/bips 621d3bb8, p2mr.py negative_structure_tests (L435-465) calls only compute_merkle_root and compute_control_block: it never calls walk_script_tree_paths or collect_control_blocks, and calls compute_control_block only on the depth-128 valid tree and the depth-129 over-deep tree, not on the ternary branch. The only calls to collect_control_blocks (L414) and hence walk_script_tree_paths (L321) are in run_single_test on the 13 test vectors of p2mr_construction.json and p2mr_pqc_construction.json that have a script tree and expected control blocks, all binary trees of depth at most 2. Thus the assert at L308 and the malformed-tree behavior of the helpers are unguarded by the shipped negative tests; under python -O, walk_script_tree_paths on a ternary branch returns paths for the first two leaves and omits the third without raising.'
targets:
- SPC-hashstone-bip360-p2mr
claimed_severity: informational
assumptions:
- Read the pinned p2mr.py and both pinned construction vector files at bitcoin-hashstone/bips 621d3bb8; no pinned file was executed.
- python -O removes assert statements, per the language semantics the source itself cites at L435-436.
- A malformed tree is a node that is neither a leaf dictionary nor a two-element list branch; the ternary tree is the one built at L438-444.
- Reference helpers means walk_script_tree_paths, collect_control_blocks, and the construction test runner in p2mr.py.
evidence: 'PIN-EXT-ext-hashstone-bips, bitcoin-hashstone/bips 621d3bb8e3ccf8643a1313177a997361cb538d52. Blob hashes recomputed with git hash-object: bip-0360/ref-impl/python/p2mr.py c07132c9a9608a9a26a795ec78769b5224089b9d; bip-0360/ref-impl/common/tests/data/p2mr_construction.json f6da2c5480d89a756e1a36249998e7344ba110bd; bip-0360/ref-impl/common/tests/data/p2mr_pqc_construction.json 06f626f6c15fe071830d74df609248efe8288850. p2mr.py L301-313 walk_script_tree_paths (assert at L308; recursive calls L309-L311); L316-322 collect_control_blocks (calls walk at L321, compute_control_block at L322); L345-432 run_single_test (collect_control_blocks only at L414, inside the general branch after L385 compute_merkle_root); L435-465 negative_structure_tests (ternary case L442-447 calls only compute_merkle_root; valid depth 128 L449-455 calls compute_control_block at L453; depth 129 L457-463 calls compute_merkle_root and compute_control_block at L458). Vector census with the local script check_p2mr_coverage.py,
  which parses p2mr.py with ast and both JSON files as data without executing them: p2mr_construction.json has 9 test vectors (1 internalPubkey error, 1 null-tree error, 7 valid); p2mr_pqc_construction.json has 7 (1 null-tree error, 6 valid); all 13 valid script trees have binary branches and maximum depth 2; the 3 error rows have scriptTree null and no scriptPathControlBlocks. AST census shows negative_structure_tests calls only compute_merkle_root and compute_control_block, while walk_script_tree_paths is called only from itself (L309-L310) and collect_control_blocks (L321), and collect_control_blocks only from run_single_test (L414).'
finder_confidence: 0.94
prior_art: GRV-123373 (parent) recorded that the negative tests at L444-460 do not call the walk and that python -O removes the L308 assert, but judged the assert harmless and did not inspect the vector files; this check adds the full call-site census and confirms both construction files contain only valid binary trees (13 non-error rows, depth at most 2) and also corrects the lead's statement that compute_control_block has a ternary-branch negative test. FND-195909 covers the vector-comparison asserts under python -O and lists L308 in its assert list, but does not address missing malformed-tree cases or the ternary walk path. FND-189131 showed negative_structure_tests never calls collect_leaf_hashes; this record covers the other two helpers, walk_script_tree_paths and collect_control_blocks. GRV-123587 noted negative_structure_tests asserts the exception type only, without censusing which helpers it calls. GRV-122783 and GRV-123410 constrain the vector-harness order (compute_merkle_root
  before control blocks), which explains why malformed trees in the flow stop before L414.
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/python/p2mr.py
  blob: c07132c9a9608a9a26a795ec78769b5224089b9d
  lines: 301-322
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/python/p2mr.py#L301-L322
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
  target: GRV-123373
- type: cites
  target: FND-195909
- type: cites
  target: FND-189131
- type: cites
  target: GRV-123587
- type: cites
  target: GRV-123410
- type: cites
  target: GRV-122783
- type: cites
  target: GRV-127977
---

# p2mr.py negative tests omit walk_script_tree_paths and collect_control_blocks

## What the text says

The BIP 360 Python file's negative structure tests say malformed trees must raise, never silently return a wrong root, including under python -O. Its ternary branch case calls only compute_merkle_root; its depth-129 case calls compute_merkle_root and compute_control_block.

## The issue

This concerns only the BIP 360 Python file, not SHRINCS itself. No negative case calls walk_script_tree_paths or collect_control_blocks, and none calls compute_control_block on a ternary branch. Those helpers run only on the 13 valid, binary, depth-at-most-2 vector trees. walk_script_tree_paths checks a branch only with an assert at line 308, removed under python -O; on a ternary branch it returns paths for two leaves and omits the third without raising.

## Does it matter

Only that Python file is affected. If reused to build test vectors for other trees, these helpers are the first tree validation. Under python -O a malformed ternary tree yields incomplete paths with no error, and no negative test exercises collect_control_blocks on a malformed tree.

## What would fix it

Add negative cases calling walk_script_tree_paths, collect_control_blocks and compute_control_block on a ternary branch and expect an exception, plus walk_script_tree_paths and collect_control_blocks on a depth-129 tree. Replace the line 308 assert with an explicit ValueError raise so it remains under python -O.

## Words I introduce

None.

# LSE-232476 working notes

Lead: TASK-953700 / LEAD-auto-GRV-123373-2, baseline R4.
Targets: SPC-hashstone-bip360-p2mr, COD-hashstone-pr7-p2mr-witness.

## Question checked

At bitcoin-hashstone/bips 621d3bb8 (PIN-EXT-ext-hashstone-bips), are
`walk_script_tree_paths` and `collect_control_blocks` in
`bip-0360/ref-impl/python/p2mr.py` ever called on a malformed script tree with
an expected exception, or only on the valid vector trees?

## Answer found

Only on valid vector trees. `negative_structure_tests` (p2mr.py L435-465)
calls `compute_merkle_root` and `compute_control_block` only:
- L442-447 ternary branch: `compute_merkle_root` only;
- L449-455 depth 128: `compute_control_block` (valid tree);
- L457-463 depth 129: `compute_merkle_root` and `compute_control_block`.

It never calls `walk_script_tree_paths` (L301-313) or `collect_control_blocks`
(L316-322), and never calls `compute_control_block` on a ternary branch.

The only call to `collect_control_blocks` is `run_single_test` L414, which is
reached only for vector rows that have a script tree and
`scriptPathControlBlocks`. `collect_control_blocks` calls
`walk_script_tree_paths` at L321 and `compute_control_block` at L322.

## Vector census

Script `check_p2mr_coverage.py` (AST call-site census + JSON tree walk, no
pinned file executed):
- `p2mr_construction.json` (blob f6da2c54..., 303 lines): 9 vectors, 2 error
  rows (1 internalPubkey, 1 null scriptTree), 7 valid.
- `p2mr_pqc_construction.json` (blob 06f626f6..., 252 lines): 7 vectors,
  1 error row (null scriptTree), 6 valid.
- All 13 valid script trees are binary and have maximum depth 2.
- Error rows have `scriptTree: null` and no expected control blocks, so they
  skip the general branch (L358) and never reach L414.

Pinned blobs (git hash-object):
- `p2mr.py` c07132c9a9608a9a26a795ec78769b5224089b9d
- `p2mr_construction.json` f6da2c5480d89a756e1a36249998e7344ba110bd
- `p2mr_pqc_construction.json` 06f626f6c15fe071830d74df609248efe8288850

## Consequence

`walk_script_tree_paths` validates a branch only with `assert ...` at L308.
Under python -O that assert is removed; on a ternary branch `[leaf_a, leaf_b,
leaf_c]` it recurses into indices 0 and 1 and returns two paths, silently
omitting the third leaf. No shipped negative test catches this, and
`collect_control_blocks` on a malformed tree is also untested. In normal mode
`collect_control_blocks` on a ternary tree still raises via
`compute_control_block` L133-134 (ValueError), so this is a test-coverage gap
in the reference helper/test file, not a consensus defect.

## Prior records checked

- GRV-123373: says negative tests L444-460 do not call the walk; records the
  L308 assert under -O; does not inspect the vector files and calls the assert
  harmless.
- FND-195909: vector comparisons are asserts removed under -O; lists L308 but
  does not report the missing negative malformed-tree cases.
- FND-189131: collect_leaf_hashes accepts non-binary/depth>128 and is not
  called by negative_structure_tests.
- GRV-123587: negative_structure_tests asserts exception type only; model of
  malformed-node exception messages.
- GRV-123410, GRV-122783, GRV-127977: vector harness computes root before
  control blocks; compute_control_block never reads chosen leaf script.

## Limits

Read-only; no pinned file was executed. The script models the call graph and
the tree shapes; the python -O behavior follows from language semantics and the
pinned source. No node/PR7 code was built or run. Follow-ups are empty because
the task is terminal.

## Wording moved out of the five answer sections

The answer sections were shortened to fit the 40-250 word limit. Detail kept
here:

- The negative structure test comment states that malformed trees must raise,
  never silently return a wrong root, including under python -O.
- The ternary branch case (L442-447) calls only compute_merkle_root, not
  compute_control_block. The depth-128 valid-tree case (L449-455) calls
  compute_control_block; the depth-129 over-deep case (L457-463) calls
  compute_merkle_root and compute_control_block.
- No negative case exercises walk_script_tree_paths, collect_control_blocks,
  or compute_control_block on a ternary branch.
- Suggested fix detail: add negative cases for walk_script_tree_paths and
  collect_control_blocks on both a ternary branch and a depth-129 tree, plus
  compute_control_block on a ternary branch, each expecting an exception.
  Replace the L308 assert with an explicit ValueError raise so the check
  survives python -O.


## Script check_p2mr_coverage.py

```python
#!/usr/bin/env python3
"""Read-only census of p2mr.py call sites and its two construction vector files.

Uses only the Python standard library. Loads the pinned p2mr.py and
p2mr_construction.json / p2mr_pqc_construction.json as data (ast/JSON); it does
not import or execute the pinned module.
"""
import ast, json, os, sys

PIN = "pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52"
PY = os.path.join(PIN, "bip-0360/ref-impl/python/p2mr.py")
VECS = [
    os.path.join(PIN, "bip-0360/ref-impl/common/tests/data/p2mr_construction.json"),
    os.path.join(PIN, "bip-0360/ref-impl/common/tests/data/p2mr_pqc_construction.json"),
]

src = open(PY).read()
lines = src.splitlines()
tree = ast.parse(src)

funcs = {}
for node in tree.body:
    if isinstance(node, ast.FunctionDef):
        funcs[node.name] = node

targets = {"compute_merkle_root", "compute_control_block",
           "collect_leaf_hashes", "walk_script_tree_paths",
           "collect_control_blocks", "joint_placeholder"}

def enclosing(func, line):
    return getattr(func, "name", "<module>")

print("== call sites of the four tree helpers ==")
for node in ast.walk(tree):
    if isinstance(node, ast.Call):
        f = node.func
        name = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
        if name in {"compute_merkle_root", "compute_control_block", "collect_leaf_hashes",
                    "walk_script_tree_paths", "collect_control_blocks"}:
            # find enclosing top-level function
            enc = None
            for fn in tree.body:
                if isinstance(fn, ast.FunctionDef) and fn.lineno <= node.lineno <= getattr(fn, "end_lineno", fn.lineno):
                    enc = fn.name
            print(f"  {name:26s} called at L{node.lineno:3d} inside {enc}")

print("\n== negative_structure_tests calls (L435-465) ==")
neg = funcs["negative_structure_tests"]
for node in ast.walk(neg):
    if isinstance(node, ast.Call):
        f = node.func
        name = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
        if name in {"compute_merkle_root", "compute_control_block", "collect_leaf_hashes",
                    "walk_script_tree_paths", "collect_control_blocks"}:
            print(f"  L{node.lineno}: {name}")

print("\n== run_single_test calls (L345-432) ==")
run = funcs["run_single_test"]
for node in ast.walk(run):
    if isinstance(node, ast.Call):
        f = node.func
        name = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
        if name in {"compute_merkle_root", "compute_control_block", "collect_leaf_hashes",
                    "walk_script_tree_paths", "collect_control_blocks"}:
            print(f"  L{node.lineno}: {name}")

def scan_tree(t, depth=0, leaves=None):
    """Return (ok, max_depth, n_leaves, error)."""
    if leaves is None:
        leaves = []
    if isinstance(t, dict):
        if "leafVersion" not in t:
            return False, depth, len(leaves), "leaf missing leafVersion"
        if "script" not in t:
            return False, depth, len(leaves), "leaf missing script"
        leaves.append(t)
        return True, depth, len(leaves), None
    if isinstance(t, list):
        if len(t) != 2:
            return False, depth, len(leaves), f"branch has {len(t)} children"
        ok1, d1, _, e1 = scan_tree(t[0], depth + 1, leaves)
        if not ok1:
            return False, max(d1, depth), len(leaves), e1
        ok2, d2, _, e2 = scan_tree(t[1], depth + 1, leaves)
        if not ok2:
            return False, max(d2, depth), len(leaves), e2
        return True, max(d1, d2), len(leaves), None
    return False, depth, len(leaves), f"node is {type(t).__name__}"

print("\n== vector census ==")
total = 0
for path in VECS:
    d = json.load(open(path))
    vs = d["test_vectors"]
    print(f"\n{os.path.basename(path)}: {len(vs)} test_vectors")
    for i, v in enumerate(vs, 1):
        total += 1
        g = v.get("given", {})
        e = v.get("expected", {})
        st = g.get("scriptTree")
        has_int = "internalPubkey" in g
        reaches_general = (not has_int) and (st is not None)
        ok, md, nl, err = (True, 0, 0, None)
        if st is not None:
            ok, md, nl, err = scan_tree(st)
        print(f"  #{i:2d} {v.get('id')}")
        print(f"      internalPubkey={has_int} scriptTree={type(st).__name__} "
              f"reaches_general_branch={reaches_general} valid_binary={ok} max_depth={md} leaves={nl} "
              f"error={err!r} expected_error={e.get('error')!r} "
              f"expected_control_blocks={bool(e.get('scriptPathControlBlocks'))}")
        if reaches_general and not ok:
            print("      *** malformed tree would reach collect_control_blocks")
        if not reaches_general and e.get("scriptPathControlBlocks"):
            print("      *** control blocks expected on an error/null-tree row")
print(f"\nTotal rows across both files: {total}")
```
