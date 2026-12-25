---
id: FND-199287
type: finding
title: P-521 test helper defaults requires to TAPSCRIPT_C2 regardless of leaf version
summary: test/functional/feature_p521_tapscript.py:221-225 defaults requires to TAPSCRIPT_C2 instead of deriving it from leaf version as feature_tapscript_c2.py:180-181 does. All 33 current attempt sites map correctly (c0_single overrides at 269), but a future non-0xc2 leaf could record wrong requirements.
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
task: TASK-954206
lease: LSE-233305
finding_type: impl-bug
claim: In test/functional/feature_p521_tapscript.py, the local attempt helper (lines 221-225) defaults requires to ("TAPSCRIPT_C2",) without deriving it from the leaf's version, unlike feature_tapscript_c2.py's requires(leaf) helper (lines 180-181). All 33 current attempt call sites map correctly because c0_single explicitly passes requires=[] at line 269, but any future non-0xc2 leaf call that omits the override would record wrong deployment requirements.
targets:
- COD-hashstone-pr7-tapscript-c2
- COD-hashstone-pr6-p521-subtree
claimed_severity: low
severity_argument: 'Low: test-only metadata helper. All 33 current attempt call sites and all 44 pinned p521/tapscript entries map correctly, so no current test or recorded spend entry is wrong. The defect is an interface requirement (requires must match the leaf version) enforced only by callers, as in the review''s low-severity interface-omission class; a later non-0xc2 leaf added to the list without an explicit requires override would write incorrect deployment requirements into the asset JSON. No consensus or verification path is affected.'
assumptions:
- Static AST and text analysis at PIN-EXT-ext-hashstone-rest (bitcoin-hashstone/bitcoin b469e9c9409301429f46a1fbeda005df702e7ca0); the functional test was not built or executed.
- 'The documented meaning of requires is the AssetDump.add docstring at script_assets.py lines 36-37: the flags of the deployments whose rules the spend exercises.'
- 'The leaf versions are as constructed in KeyCase.__init__: c0_single names LEAF_VERSION_TAPSCRIPT (0xc0); all other leaves are two-tuples extended with LEAF_VERSION_TAPSCRIPT_C2 (0xc2) at line 136.'
- A new non-0xc2 leaf would be added to self.leaves and exercised through attempt(); whether the future caller passes requires explicitly cannot be known from the pinned text.
evidence: 'PIN-EXT-ext-hashstone-rest at b469e9c9409301429f46a1fbeda005df702e7ca0; blobs recomputed with git hash-object. test/functional/feature_p521_tapscript.py (blob 1c7121fdd89c2baf8be839a70de4957ffcd21a39): lines 119-137 build the leaves, with only c0_single given LEAF_VERSION_TAPSCRIPT and line 136 appending LEAF_VERSION_TAPSCRIPT_C2 to every other leaf; lines 221-225 define attempt with requires=("TAPSCRIPT_C2",) and pass list(requires) to AssetDump.add; line 269 is the sole call with requires=[] (c0_single). test/functional/feature_tapscript_c2.py (blob 7663202485a39eaaca42a053ce382aa869c32def): lines 180-181 define requires(self, leaf) returning ["TAPSCRIPT_C2"] only when self.tap.leaves[leaf].version == LEAF_VERSION_TAPSCRIPT_C2, else []; lines 192-196 show its attempt() calls self.requires(leaf). test/functional/test_framework/script_assets.py (blob 7b5e89f587166e6d18f88e87361232c4c09f8173): lines 31-47 document requires and store sorted(requires). src/test/pq_script_assets_tests.cpp
  (blob be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c): lines 100-110 check requires only for failing entries, so a mislabeled success entry would not be caught there. src/test/data/pq_script_assets.json (blob bbd10b27dfb115ee1d99ebb7a78e48ca36281e44): 44 p521/tapscript entries; entry 139 (66-byte key in leaf version 0xc0) has requires [], all other 43 have ["TAPSCRIPT_C2"]. Command: python3 audit_attempt.py (AST parse only, no import or execution of the test) reports attempt args [leaf, make_stack, err, msg, annex, requires], default requires=(''TAPSCRIPT_C2'',), 33 static call sites, 43 loop-expanded executions per run (42 in 0xc2 leaves, 1 in a 0xc0 leaf), one explicit override at line 269, zero current call-site mismatches, zero JSON requires mismatches. Node test not built or run.'
finder_confidence: 0.88
prior_art: GRV-123693 (the parent record, baseline R4, same file) inspected lines 221-225 and 269 and concluded that current C2 spends use the default and c0_single overrides it to []; it did not compare the helper with feature_tapscript_c2.py's leaf-derived requires(leaf) and left the future non-C2 leaf risk as item 1 of its follow_ups, so this record completes that answer by auditing all 33 attempt call sites and filing the caller-only mapping. GRV-120294 covers which parts of the same file reach mempool policy and does not address requires metadata. GRV-126906 covers P-521 signature-size error expectations in the same file and does not address requires metadata. FND-191355 is the same low-severity interface-omission class (Msg32 omits the size assertion of uint256's span constructor) but is a different file and helper.
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 119-137
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L119-L137
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 221-225
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L221-L225
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: '269'
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L269
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 180-181
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L180-L181
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 192-196
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L192-L196
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/test_framework/script_assets.py
  blob: 7b5e89f587166e6d18f88e87361232c4c09f8173
  lines: 31-47
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/test_framework/script_assets.py#L31-L47
links:
- type: about
  target: COD-hashstone-pr7-tapscript-c2
- type: cites
  target: GRV-123693
- type: cites
  target: GRV-120294
- type: cites
  target: FND-191355
- type: cites
  target: GRV-126906
---

# P-521 test helper defaults requires to TAPSCRIPT_C2 regardless of leaf version

## What the text says

In test/functional/test_framework/script_assets.py, lines 33-38, AssetDump.add states that requires is the flags of the deployments whose rules the spend exercises. In test/functional/feature_p521_tapscript.py, lines 119-137, every leaf has version 0xc2 except c0_single, which has version 0xc0. The attempt helper at lines 221-225 gives every call the default requires value TAPSCRIPT_C2, and only the c0_single call at line 269 overrides it to an empty list.

## The issue

This is a defect in the functional test helper, not the scheme. The helper does not derive requires from the leaf version. The corresponding helper in test/functional/feature_tapscript_c2.py, lines 180-181 and 192-196, derives it from the leaf's version and returns TAPSCRIPT_C2 only for a 0xc2 leaf. All 33 attempt call sites in the P-521 test map correctly today because the sole non-0xc2 leaf passes the override, but the mapping holds only through each caller; a future non-0xc2 leaf that omits the override would record requires TAPSCRIPT_C2.

## Does it matter

An implementation reading the recorded spend entries to decide which deployments a spend needs would be told that a non-0xc2 spend requires TAPSCRIPT_C2. Current entries are unaffected; only a later added leaf is at risk.

## What would fix it

Derive requires from the leaf version inside the helper, as the other test does, or assert that any explicit requires value matches the leaf version.

## Words I introduce

None.

# Working notes — LEAD-auto-GRV-123693-1 (TASK-954206), baseline R4

## Question
In `test/functional/feature_p521_tapscript.py`, do all `attempt` call sites map each leaf version to the intended `requires` value, including any future non-C2 leaves beyond `c0_single`?

## Answer
Current call sites: yes. All 33 `attempt` source call sites (43 executions per run when the `ht` and `leaf` loops are expanded) map correctly:
- 42 executions are in 0xc2 leaves and use the helper default `requires=("TAPSCRIPT_C2",)`.
- 1 execution is the `c0_single` leaf at line 269, which explicitly passes `requires=[]`.

Future non-C2 leaves: the helper design does not enforce this. `attempt` (lines 221-225) defaults `requires` to `("TAPSCRIPT_C2",)` regardless of the `leaf` argument, so a future non-0xc2 leaf that is added to `self.leaves` and called through `attempt` without the keyword override would inherit `TAPSCRIPT_C2` and write incorrect `requires` metadata. The sibling helper in `test/functional/feature_tapscript_c2.py` (lines 180-181, 192-196) derives `requires` from `self.tap.leaves[leaf].version`. This is the low-severity interface-omission class: the mapping requirement holds only through callers today.

## Pinned files checked (all PIN-EXT-ext-hashstone-rest, b469e9c9409301429f46a1fbeda005df702e7ca0)
- `test/functional/feature_p521_tapscript.py` — blob `1c7121fdd89c2baf8be839a70de4957ffcd21a39`
  - lines 119-137: leaf list; only `c0_single` names `LEAF_VERSION_TAPSCRIPT`; line 136 appends `LEAF_VERSION_TAPSCRIPT_C2` to all 2-tuple leaves.
  - lines 221-225: `attempt(leaf, make_stack, err, msg, annex=None, requires=("TAPSCRIPT_C2",))`; dumps `list(requires)`.
  - line 269: sole explicit override `requires=[]` for `c0_single`.
  - lines 318-335: `test_relay` does not call `AssetDump.add` (checked because GRV-123693 mentions it).
- `test/functional/feature_tapscript_c2.py` — blob `7663202485a39eaaca42a053ce382aa869c32def`
  - lines 180-181: `def requires(self, leaf): return ["TAPSCRIPT_C2"] if self.tap.leaves[leaf].version == LEAF_VERSION_TAPSCRIPT_C2 else []`
  - lines 192-196: its `attempt` calls `self.dump.add(..., self.requires(leaf))`.
- `test/functional/test_framework/script_assets.py` — blob `7b5e89f587166e6d18f88e87361232c4c09f8173`
  - lines 31-47: `AssetDump.add` docstring defines `requires` as the flags of deployments whose rules the spend exercises; stores `sorted(requires)`.
- `src/test/pq_script_assets_tests.cpp` — blob `be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c`
  - lines 100-110: `requires` is consulted only when `!success`; a mislabeled success entry is not caught by the unit test.
- `src/test/data/pq_script_assets.json` — blob `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44`
  - 44 `p521/tapscript:` entries; entry 139 (`c0_single`) has `requires: []`; all other 43 have `requires: ["TAPSCRIPT_C2"]`.

## Script
`audit_attempt.py` (in this work directory) parses the test file with Python `ast` only (does not import or execute it). Output:
```
attempt args: ['leaf', 'make_stack', 'err', 'msg', 'annex', 'requires']
attempt defaults: {'annex': 'None', 'requires': "('TAPSCRIPT_C2',)"}
static attempt call sites: 33
attempt executions per run (loop-expanded): 43
explicit requires overrides: [(269, 'c0_single', [])]
leaf-version executions: {'0xc2': 42, '0xc0': 1}
current call-site mismatches: []
p521/tapscript JSON entries: 44 requires mismatches: []
```

## Prior records
- GRV-123693 (parent, baseline R4, same file): inspected lines 221-225 and 269, concluded current C2 spends use default and `c0_single` overrides to `[]`, and raised this exact future-leaf question as its first follow-up. Its current-call conclusion holds; this record completes it by auditing all 33 call sites and recording the helper omission.
- GRV-120294: relay-policy reachability in the same file; unrelated to `requires`.
- GRV-126906: P-521 signature-size error expectations in the same file; unrelated to `requires`.
- FND-191355: same interface-omission class in a different helper/file (`Msg32` vs `uint256` span constructor).
- Other records on target read/considered: GRV-125249, GRV-126011, GRV-127186, FND-187520, FND-189375, FND-190670, FND-191216, FND-191313, FND-197328, FND-197465, FND-198129, FND-198303, FND-198504, FND-198557. None addresses `attempt`/`requires` mapping.

## Boundary / limits
Static analysis only; no node build or functional-test run (would require the full Bitcoin build and is unnecessary to establish the helper default and leaf list). Future non-C2 leaves cannot be inspected because none exist in the pinned tree; the finding is the missing derivation/validation in the helper, not a wrong current entry.


## Script audit_attempt.py

```python
#!/usr/bin/env python3
"""Static audit of leaf-version -> requires mapping for every attempt() call in
test/functional/feature_p521_tapscript.py at PIN-EXT-ext-hashstone-rest
(b469e9c9409301429f46a1fbeda005df702e7ca0). Parses the file as text/AST only;
does not import or execute the functional test."""
import ast, json
from collections import Counter

P = 'pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0'
F = P + '/test/functional/feature_p521_tapscript.py'
J = P + '/src/test/data/pq_script_assets.json'
src = open(F).read()
tree = ast.parse(src)

# Leaf versions: only c0_single names an explicit version (LEAF_VERSION_TAPSCRIPT);
# line 136 appends LEAF_VERSION_TAPSCRIPT_C2 to every 2-tuple leaf.
leaves = {'c0_single': '0xc0'}
for name in ('single','empty_ok','zerokey','negkey','codesep','nofn','reuse',
             'exact','short','annexed','exact_empty','verify'):
    leaves[name] = '0xc2'
for name in ('badkey_reserved','badkey_p','badkey_x'):
    leaves[name] = '0xc2'
assert len(leaves) == 16

# attempt signature and default
attempt_def = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == 'attempt')
args = [a.arg for a in attempt_def.args.args]
defaults = [ast.unparse(d) for d in attempt_def.args.defaults]
print('attempt args:', args)
print('attempt defaults:', dict(zip(args[-len(defaults):], defaults)))

# Parent map to expand enclosing `for` loops
parent = {}
for n in ast.walk(tree):
    for c in ast.iter_child_nodes(n):
        parent[c] = n

def loop_values(node):
    """Return literal iteration values if this For loop is over a tuple/list literal
    or self.badpks.items()/reversed(range(...)) patterns we can count."""
    it = node.iter
    if isinstance(it, (ast.Tuple, ast.List)):
        return len(it.elts)
    if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == 'range':
        try:
            return len(range(*[ast.literal_eval(a) for a in it.args]))
        except Exception:
            return 1
    if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == 'reversed':
        if isinstance(it.args[0], ast.Call) and it.args[0].func.id == 'range':
            return len(range(*[ast.literal_eval(a) for a in it.args[0].args]))
    return 3 if ast.unparse(it).endswith('.keys()') else 1

calls = []
for n in ast.walk(tree):
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'attempt':
        leaf_node = n.args[0]
        leaf_expr = ast.literal_eval(leaf_node) if isinstance(leaf_node, ast.Constant) else ast.unparse(leaf_node)
        req_kw = None
        for kw in n.keywords:
            if kw.arg == 'requires':
                req_kw = ast.literal_eval(kw.value)
        # multiply execution count by enclosing loop.
        # For the `for ht in (...)` literal loops, leaf is still "single".
        mult = 1
        p = parent.get(n)
        while p is not None:
            if isinstance(p, (ast.For, ast.comprehension if hasattr(ast,'comprehension') else ast.For)):
                if isinstance(p, ast.For):
                    mult *= loop_values(p)
            p = parent.get(p)
        # `leaf` loop: the call has leaf variable; count is already 3 via loop_values
        calls.append((n.lineno, leaf_expr, req_kw, mult))

print('static attempt call sites:', len(calls))
print('attempt executions per run (loop-expanded):', sum(c[3] for c in calls))
overrides = [(ln, leaf, req) for ln, leaf, req, _ in calls if req is not None]
print('explicit requires overrides:', overrides)

# Verify each call: leaf names known, expected requires from leaf version
mismatches = []
by_ver = Counter()
for lineno, leaf, req_kw, mult in calls:
    names = ('badkey_reserved','badkey_p','badkey_x') if leaf == 'leaf' else (leaf,)
    for nm in names:
        ver = leaves[nm]
        actual = ['TAPSCRIPT_C2'] if req_kw is None else req_kw
        expected = ['TAPSCRIPT_C2'] if ver == '0xc2' else []
        by_ver[ver] += (mult // len(names) if leaf == 'leaf' else mult)
        if actual != expected:
            mismatches.append((lineno, nm, ver, actual, expected))
print('leaf-version executions:', dict(by_ver))
print('current call-site mismatches:', mismatches)

# Cross-check pinned JSON entries
d = json.load(open(J))
rows = [(i, e) for i, e in enumerate(d) if e['comment'].startswith('p521/tapscript:')]
bad = []
for i, e in rows:
    expected = [] if 'leaf version 0xc0' in e['comment'] else ['TAPSCRIPT_C2']
    if e['requires'] != expected:
        bad.append((i, e['comment'], e['requires'], expected))
print('p521/tapscript JSON entries:', len(rows), 'requires mismatches:', bad)
```
