---
id: "FND-186517"
type: "finding"
title: "PQ script vector test never checks that malformed P2MR spends still pass before activation"
summary: "The shared P2MR and leaf 0xc2 vector test runs its 79 failure entries only with their required rules on. One P2MR spend is listed with P2MR off, and it is well formed, so a verifier that applied P2MR's structure checks before activation would pass the file."
authors: [83616987]
agent:
  tool: "claude-code"
  model: "claude"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  subagents:
    - tool: "claude-code"
      model: "claude"
      role: "analysis and draft (Claude Code subagent)"
    - tool: "claude-code"
      model: "claude"
      role: "independent check (Claude Code subagent)"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-147746"
lease: "LSE-216601"
pins:
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "6517-6536"
    symbol: "entry 121 (p2mr/inactive), the file's one P2MR spend listed with P2MR off"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L6517-L6536"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "2868-2951"
    symbol: "entries 90-93, P2MR failures decided by P2MR's structure checks"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L2868-L2951"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "6420-6516"
    symbol: "entries 116-120, P2MR failures decided by P2MR's structure checks"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L6420-L6516"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/pq_script_assets_tests.cpp"
    blob: "be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c"
    lines: "97-120"
    symbol: "pq_script_assets (own, only-required, subset and superset runs)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L97-L120"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2222-2260"
    symbol: "VerifyWitnessProgram (P2MR branch and the fallback for unknown programs)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2222-L2260"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "282-292"
    symbol: "P2MRTest.run_test (spend before activation)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L282-L292"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/test_framework/script_assets.py"
    blob: "7b5e89f587166e6d18f88e87361232c4c09f8173"
    lines: "5-37"
    symbol: "AssetDump (purpose of the file and meaning of requires)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/test_framework/script_assets.py#L5-L37"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/p2p_segwit.py"
    blob: "f85518bb52af8da28c4af556b6e2faa06d601aec"
    lines: "1349-1355"
    symbol: "test_segwit_versions (leaves out 32-byte version 2 programs)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/p2p_segwit.py#L1349-L1355"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_taproot.py"
    blob: "b41792a60133fc4e964afec5553de601e759f343"
    lines: "869-871"
    symbol: "spenders_taproot_active (leaves out 32-byte version 2 programs)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_taproot.py#L869-L871"
  - pin: "PIN-R4-net-node"
    path: "src/test/p2mr_tests.cpp"
    blob: "ca0e2ed550a0428f227bc8214aacd1a8085b41d5"
    lines: "78-93"
    symbol: "script_vectors (comparison: asserts each vector passes with P2MR off)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/p2mr_tests.cpp#L78-L93"
links:
  - type: "about"
    target: "COD-hashstone-pr6-shared-vectors"
  - type: "about"
    target: "COD-hashstone-pr7-tapscript-c2"
  - type: "about"
    target: "SPC-hashstone-tapscript-c2"
  - type: "cites"
    target: "FND-031101"
  - type: "cites"
    target: "GRV-111311"
  - type: "cites"
    target: "GRV-021937"
  - type: "cites"
    target: "GRV-119386"
  - type: "cites"
    target: "GRV-119737"
finding_type: "vector-gap"
claim: "In bitcoin-hashstone/bitcoin, pq_script_assets.json (PR 6 at 99618baa373e) has 79 failure entries, each listed with P2MR and TAPSCRIPT_C2 on, and pq_script_assets_tests.cpp (PR 7 at b469e9c94093, L97-120) runs a failure entry under its own flags, under those flags without the deployments it does not require (L108), and under supersets (L117-118). None of these runs turns a required deployment off, so the test does not assert that the spend passes there. Five success entries cover the off state: four for leaf version 0xc2 (84, 85, 166, 167) and one for P2MR (121). Entry 121 has a valid control block and Merkle path. The nine P2MR failures decided by the witness-count, control-block and Merkle-root checks (90-93, 116-120) therefore have no counterpart with P2MR off. An interpreter that applied those P2MR checks while SCRIPT_VERIFY_P2MR is off would still satisfy every check of the test, although such spends are valid under block rules before activation (interpreter.cpp L2222, L2254-2259). The pinned interpreter is correct; the gap is in the vectors and their test."
targets: ["COD-hashstone-pr6-shared-vectors", "COD-hashstone-pr7-tapscript-c2", "SPC-hashstone-tapscript-c2"]
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a concrete, actionable test-coverage defect that leaves a specified requirement untested. The pinned interpreter gates P2MR correctly (interpreter.cpp L2222), and no listed entry was found to fail for a reason other than its required rules, so no behaviour is wrong today. Same tier as accepted FND-031101 (an untested P2MR guard in the same function of the other node)."
assumptions:
  - "The two pull requests are evaluated merged together, as the task states."
  - "Entries 84, 85, 121, 166 and 167 are taken to fail if their leaf ran, as their comments and the matching active entries indicate; this is used only for the two control rows in which a whole gate is removed."
evidence: "Read at the pinned commits: src/test/data/pq_script_assets.json (blob bbd10b27) as data; src/test/pq_script_assets_tests.cpp L20-122; src/script/interpreter.cpp L2131-2262 and L2264-2383; test/functional/feature_p2mr.py L121-292; feature_tapscript_c2.py L180-214 and L480-486; feature_p521_tapscript.py L337-370; script_assets.py L1-55; p2p_segwit.py L1323-1406; feature_taproot.py L854-877; large_stack_item_tests.cpp L32-33 and L65; fuzz/script_flags.cpp L61-77; script_assets_tests.cpp L112-147. A standard-library Python model of the deployment gates and of the checks made before the leaf is handed over for execution (script below) replayed the test's 1,018 script runs over the 168 entries: 0 fail with the pinned gates and 0 fail with the changed interpreter. Also read: contrib/hashstone-vectors/README.md L79-95 (blob 9636e683, PIN-EXT-ext-hashstone-interop) and its two result files. Nothing from the pinned trees was built or run."
evidence_receipts:
  - claim: "No run of a failure entry has a required deployment off; five success entries cover the off state, one of them P2MR."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Read from the test source; the test was not built or run."
  - claim: "With the nine P2MR structure-check failures also refused while P2MR is off, 0 of the test's 1,018 modelled script runs change outcome."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "A Python model of the gates and structure checks. What an executed leaf does is taken from the recorded result, not computed."
  - claim: "Two other tests that spend unknown witness programs leave out the 32-byte version 2 program."
    pin_index: 7
    method: "source"
    result: "supports"
    limitations: "Read at the pin; other test files were searched by text for P2MR and witness version 2, not read in full."
finder_confidence: 0.95
prior_art: "FND-031101 is the nearest accepted finding: another repository, and another guard (program length, not the deployment flag). GRV-111311 and GRV-021937 record that shrincsnet/bitcoin-dev asserts, for each of its vectors, that the spend passes with P2MR off; this finding shows that the bitcoin-hashstone test has no such assertion. GRV-119386 checks that leaf versions 0xc0 and 0xc2 sign different messages while the rules are active; it does not look at the off state or at this test. GRV-119737 records that feature_p2mr.py checks the state before activation only at hashstone@100000; it does not look at the vector file or at malformed witnesses. Searches for pq_script_assets, script_assets_tests, requires, inactive and pre-activation returned no finding on this file in bitcoin-hashstone/bitcoin."
follow_ups:
  - title: "Which single changes to the P2MR and leaf 0xc2 checks does a compiled pq_script_assets_tests not notice?"
    question: "In an isolated build of the merged tree, remove or invert one condition at a time in the P2MR branch of VerifyWitnessProgram and in the leaf version 0xc2 rules (interpreter.cpp L2131-2251 and the opcodes that depend on the 0xc2 version), then run pq_script_assets_tests. Which of these changes still pass?"
    why: "This record found one kind of change that the vectors miss, using a model of the checks made before a leaf runs. Changes inside an executed leaf need a real build, which was not done here."
    targets: ["COD-hashstone-pr6-shared-vectors", "COD-hashstone-pr7-tapscript-c2"]
    suggested_kind: "lead-research"
  - title: "Does rbitcoin accept a P2MR spend with an empty witness or a bad control block while P2MR is off?"
    question: "rbitcoin has its own test for a copy of this vector file. When its P2MR flag is off, does its verifier return success for a 32-byte version 2 output spent with no witness elements, an empty control block, or a control byte whose lowest bit is unset?"
    why: "The published comparison of the two implementations has one P2MR case with the rule off, labelled 'p2mr/inactive: invalid signature'. rbitcoin's source is not among the pinned trees, so this was not settled here."
    targets: ["COD-hashstone-pr6-shared-vectors", "CON-p2mr"]
    suggested_kind: "lead-research"
---

# PQ script vector test never checks that malformed P2MR spends still pass before activation

## What the text says

The bitcoin-hashstone pull requests ship a shared file, pq_script_assets.json, of 168 example spends, so that another implementation can check them without a node. A failing example lists the new rules, if any, that make it fail. The test's comment says that valid spends stay valid when rules are removed, and that invalid ones stay invalid when rules are added.

## The issue

This concerns a Bitcoin script test, not SHRINCS itself. The test does not take a failing example, switch off the rules it lists, and check that the spend is then accepted. A few separate examples cover that state. Only one of them spends a pay-to-Merkle-root output, and its witness is well formed. Nine failing examples have a malformed witness, such as an empty one or a control block of the wrong size. No example shows that these are accepted before activation.

## Does it matter

Slightly. The node's own code is correct today. But an implementation that applied the structure checks too early would pass the whole file. If a block before activation held such a spend, it would reject a block that other nodes accept.

## What would fix it

For each failing example, also run it with each rule it lists switched off, and require success. Alternatively, add the nine malformed spends to the file as valid examples with the new rules off.

## Words I introduce

- **Required deployment:** a rule set (P2MR or TAPSCRIPT_C2) named in an entry's `requires` list.
- **Structure check:** a P2MR check of the witness element count, the control block or the Merkle root, made before the leaf is handed over for execution.

## Technical details

Line numbers are for `bitcoin-hashstone/bitcoin` PR 7 at `b469e9c94093`, except the JSON file, which is PR 6 at `99618baa373e` (the same blob is in PR 7). Entry numbers count from 0.

### What the test runs

`src/test/pq_script_assets_tests.cpp` handles a failure entry in three ways:

1. Under its own flags, with the listed error (L97-102).
2. Under its own flags without the deployments it does not require (L105-110). Required deployments stay on.
3. Under flag combinations that contain all of its own flags (L117-118).

All 79 failure entries list both P2MR and TAPSCRIPT_C2 in `flags`, so none of the three runs has a required deployment off. So the answer to the task's question is no: the test does not assert that a failure entry passes once its required flags are removed. The comment at L103-104 says that `requires` names every deployment that makes the spend fail. The test checks that these deployments are enough to make it fail, not that each is needed.

| `requires` | failure entries | run with a required deployment off |
| --- | ---: | ---: |
| TAPSCRIPT_C2 | 56 | 0 |
| P2MR | 17 | 0 |
| P2MR and TAPSCRIPT_C2 | 4 | 0 |
| none (leaf version 0xc0) | 2 | not applicable |

The state before activation is covered by five success entries whose `flags` leave out both deployments: 84, 85, 166 and 167 for leaf version 0xc2, and 121 for P2MR. Valid spends are also run with deployments removed (L114-116).

### What is left open

`src/script/interpreter.cpp` L2222 makes the whole P2MR branch depend on `SCRIPT_VERIFY_P2MR`. With the flag off, a 32-byte version 2 program reaches the fallback at L2254-2259 and, under block rules, succeeds whatever its witness holds. Nine failure entries are decided by structure checks inside that branch, before `ExecuteTapleaf` is called (L2251):

| Entries | Check |
| --- | --- |
| 117 | empty witness (L2225) |
| 118, 119 | one element, or two with an annex (L2226-2229) |
| 91, 116, 120 | control block size (L2240-2242) |
| 90 | lowest bit of the control byte (L2244) |
| 92, 93 | Merkle root mismatch (L2246-2248) |

Entry 121 passes all of these checks; its fault is the signature. The P2MR success entries pass them too.

Take a changed interpreter that makes these checks for each native 32-byte version 2 program and tests the flag only afterwards. In the model below, the test's 1,018 script runs give 0 failed checks for it, the same as for the pinned gates. With the extra run proposed above, the nine entries fail. Two controls show that the existing entries do catch a coarser change: with the P2MR gate removed entirely, entry 121 fails, and with the 0xc2 gate removed, entries 84, 85, 166 and 167 fail.

| Interpreter in the model | Test as pinned | With each required deployment also switched off |
| --- | --- | --- |
| Pinned gates | 0 failed checks | 0 |
| P2MR structure checks made while P2MR is off | 0 | 9 entries |
| P2MR gate removed (control) | entry 121 | 22 entries |
| 0xc2 gate removed (control) | entries 84, 85, 166, 167 | 64 entries |

The same missing run leaves `requires` partly unchecked. If each `requires` list named both deployments, 75 failure entries would be mislabelled and the test as pinned would notice none of them. An implementation of one deployment would then skip vectors it could run.

### Whether another pinned test closes it

- `test/functional/feature_p2mr.py` L286-291 mines one P2MR spend before activation. It is entry 121. The mempool check at L284-285 uses a well-formed spend.
- `test/functional/p2p_segwit.py` L1351-1353 and `test/functional/feature_taproot.py` L869-871, which spend unknown witness programs, leave out the native 32-byte version 2 program.
- `src/test/large_stack_item_tests.cpp` L32-33 and L65 run the interpreter with P2MR on.
- `src/test/fuzz/script_flags.cpp` L65-77 checks that added flags do not rescue a failing spend and that removed flags do not break a passing one. It does not ask that a spend passes while P2MR is off.
- The Core and rbitcoin comparison (PR 3 at `229c3c2b3ffd`, `contrib/hashstone-vectors/README.md` L81-82) records results under the flags each vector lists. Its one P2MR case with the rule off carries the same label, `p2mr/inactive: invalid signature`.

By contrast, `src/test/p2mr_tests.cpp` L78-79 in `shrincsnet/bitcoin-dev` at `d8b78453` asserts, for each of its vectors, that the spend passes with P2MR off.

### Is any listed failure caused by something else?

None was found. The model checks the control block and commitment of each P2TR and P2MR entry, including the Taproot tweak. In it, each of the 77 failure entries with a non-empty `requires` list passes once any one of its required deployments is off. So the risk named in the task, a vector that fails for an unrelated reason, does not occur in the present file. The test would not report it if it did, as long as the error matched the listed one.

### Limits

Nothing from the pinned trees was built or run. The model covers the deployment gates and the checks made before the leaf is handed over for execution; the result of an executed leaf is taken from the file. Core's older `src/test/script_assets_tests.cpp` L139-144 also runs failures only under supersets of their flags, so the pattern is inherited.

### Relation to earlier records

FND-031101 reports an untested P2MR guard (the program length) in `shrincsnet/bitcoin-dev`. This finding concerns the deployment flag, in another repository. GRV-111311 and GRV-021937 record that the `bitcoin-dev` test does make the assertion that is missing here. GRV-119386 concerns the message signed under leaf versions 0xc0 and 0xc2 while the rules are active, not the state before activation. GRV-119737 records that `feature_p2mr.py` checks the state before activation only at `hashstone@100000`; it does not look at the vector file or at malformed witnesses.

## Subagent verification

Two Claude Code subagents (model family claude) worked on this record.

- **Analysis and draft:** read the pinned files listed under `evidence`, wrote and ran the script below, and drafted the record.
- **Independent check:** answered the question from the test and the JSON file before opening the draft, parsed the JSON file separately, re-ran the script, and compared the statements, line ranges and blobs with the pins. It confirmed the mechanism and asked for wording corrections, which were made.

The operator's session checked `src/test/pq_script_assets_tests.cpp` L69-120 and entries 90-93 and 116-121 of the JSON file at the pin. With its own script it recounted the 168 entries (79 failures, 89 successes).

## Reproduction script

Python 3 standard library only. It reads the vector file as data and runs nothing from the pinned trees.

```python
# Standard library only. Reads pq_script_assets.json as data; runs no pinned code.
# usage: python3 -I script.py pq_script_assets.json
# Models only the deployment gates and the checks the interpreter makes
# before the leaf is handed over for execution. What happens to a leaf after that is not modelled: it is taken from the recorded result of the entry.
import hashlib, itertools, json, sys
from collections import Counter

E = json.load(open(sys.argv[1], encoding="utf8"))
DEP = ("P2MR", "TAPSCRIPT_C2")
BASE = ("P2SH", "WITNESS", "TAPROOT")
SIZE = "Invalid Taproot control block size"
MISMATCH = "Witness program hash mismatch"
EMPTY = "Witness program was passed an empty witness"
BIT = "The lowest bit of the first byte of a P2MR control block must be set"

def tagged(tag, b):
    t = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(t + t + b).digest()

def ser(b):
    n = len(b)
    return (bytes([n]) if n < 253 else b"\xfd" + n.to_bytes(2, "little")) + b

def root(ver, script, path):
    k = tagged("TapLeaf", bytes([ver]) + ser(script))
    for i in range(0, len(path), 32):
        e = path[i:i + 32]
        k = tagged("TapBranch", min(k, e) + max(k, e))
    return k

P = 2**256 - 2**32 - 977
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
def add(a, b):
    if a is None: return b
    if b is None: return a
    if a[0] == b[0]:
        if (a[1] + b[1]) % P == 0: return None
        m = 3 * a[0] * a[0] * pow(2 * a[1], -1, P) % P
    else:
        m = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (m * m - a[0] - b[0]) % P
    return x, (m * (a[0] - x) - a[1]) % P
def mul(k, p):
    r = None
    while k:
        if k & 1: r = add(r, p)
        p, k = add(p, p), k >> 1
    return r
def tweaked(internal, h, parity, q):
    x = int.from_bytes(internal, "big")
    y = pow(x**3 + 7, (P + 1) // 4, P)
    assert y * y % P == (x**3 + 7) % P
    t = int.from_bytes(tagged("TapTweak", internal + h), "big")
    r = add((x, y if y % 2 == 0 else P - y), mul(t, G))
    return r[0] == int.from_bytes(q, "big") and r[1] & 1 == parity

def spend(e):
    return e["success"] if "success" in e else e["failure"]

def parse(e):
    """(witness version, structure check error or None, leaf version or None)"""
    spk = bytes.fromhex(e["prevouts"][e["index"]])[9:]
    assert len(spk) == 34 and spk[0] in (0x51, 0x52) and spk[1] == 32 and spend(e)["scriptSig"] == ""
    wv, prog = spk[0] - 0x50, spk[2:]
    st = [bytes.fromhex(x) for x in spend(e)["witness"]]
    base = 33 if wv == 1 else 1
    if not st: return wv, EMPTY, None
    if wv == 2 and len(st) < 2: return wv, MISMATCH, None
    if len(st) >= 2 and st[-1][:1] == b"\x50":
        if wv == 2 and len(st) == 2: return wv, MISMATCH, None
        st.pop()
    assert len(st) >= 2  # no key path spend in the file
    c, s = st.pop(), st.pop()
    if not base <= len(c) <= base + 32 * 128 or (len(c) - base) % 32: return wv, SIZE, None
    if wv == 2 and not c[0] & 1: return wv, BIT, None
    r = root(c[0] & 0xfe, s, c[base:])
    ok = r == prog if wv == 2 else tweaked(c[1:33], r, c[0] & 1, prog)
    return wv, (None if ok else MISMATCH), c[0] & 0xfe

INFO = [parse(e) for e in E]
EXEC_FAIL = "fails if executed"

def verify(i, fl, mutant=None):
    """None: the spend passes; else an error string."""
    e, (wv, pre, leaf) = E[i], INFO[i]
    if "WITNESS" not in fl: return None
    if wv == 1 and "TAPROOT" not in fl: return None
    if wv == 2 and "P2MR" not in fl:
        if mutant == "P2MR structure checked while off": return pre
        if mutant == "P2MR empty witness checked while off": return pre if pre == EMPTY else None
        if mutant != "P2MR gate removed": return None
    if pre: return pre
    if leaf == 0xc2 and "TAPSCRIPT_C2" not in fl and mutant != "0xc2 gate removed": return None
    if leaf not in (0xc0, 0xc2): return None
    own = set(e["flags"].split(","))
    if "failure" in e: return e["error"]
    # An entry recorded as valid with both deployments off holds a spend the active rules refuse.
    return None if set(DEP) <= own else EXEC_FAIL

def combos():
    for bits in itertools.product((0, 1), repeat=5):
        f = {n for n, b in zip(BASE + DEP, bits) if b}
        if "WITNESS" in f and "P2SH" not in f: continue
        if ("TAPROOT" in f or "P2MR" in f) and "WITNESS" not in f: continue
        if "TAPSCRIPT_C2" in f and "TAPROOT" not in f: continue
        yield f
COMBOS = list(combos())

def driver(mutant=None, req=None, strip=None):
    """The checks of the unit test, as (entry, kind) of each failed one. strip: also ask that a
    failure passes without its required deployments ("all"), or without any one of them ("each")."""
    bad, n = [], Counter()
    for i, e in enumerate(E):
        fl, ok = set(e["flags"].split(",")), "success" in e
        required = set(e["requires"] if req is None else req(e))
        fixed = fl - set(BASE + DEP)
        def ask(kind, flags, want):
            n[kind] += 1
            got = verify(i, flags, mutant)
            if (got is None) != (want is None) or (want and want is not True and got != want): bad.append((i, kind))
        ask("own", fl, None if ok else e["error"])
        if not ok:
            ask("only required", fl - (set(DEP) - required), e["error"])
            for q in {"all": [required], "each": [{x} for x in sorted(required)]}.get(strip, []):
                if q: ask("required off", fl - q, None)
        for c in COMBOS:
            f = fixed | c
            if ok and f <= fl: ask("success subset", f, None)
            if not ok and f >= fl: ask("failure superset", f, True)
    return bad, n

fails = [i for i, e in enumerate(E) if "failure" in e]
print("entries", len(E), "success", len(E) - len(fails), "failure", len(fails),
      "both", sum("failure" in e and "success" in e for e in E), "with final", sum("final" in e for e in E))
print("failure entries by requires:", dict(Counter("+".join(E[i]["requires"]) or "(none)" for i in fails)))
print("failure entries whose own flags leave a deployment out:",
      sum(not set(DEP) <= set(E[i]["flags"].split(",")) for i in fails))
print("entries with a deployment left out of flags:")
for i, e in enumerate(E):
    if not set(DEP) <= set(e["flags"].split(",")):
        print("  %d %s | %s | requires %s | structure checks: %s" % (i, e["comment"], "success" if "success" in e else "failure",
              e["requires"], INFO[i][1] or "pass"))
print("flag combinations", len(COMBOS), "; every failure run in the test keeps all required deployments on:",
      all(set(E[i]["requires"]) <= f for i in fails for f in
          [set(E[i]["flags"].split(",")), set(E[i]["flags"].split(",")) - (set(DEP) - set(E[i]["requires"]))] +
          [c for c in COMBOS if c >= set(E[i]["flags"].split(",")) & set(BASE + DEP)]))
pre = [i for i in fails if INFO[i][1]]
assert all(INFO[i][1] == E[i]["error"] for i in pre)
assert all(INFO[i][1] is None for i in range(len(E)) if i not in pre)
print("failures decided by P2MR structure checks:", len(pre))
for i in pre: print("  %d %s | %s | witness v%d" % (i, E[i]["comment"], E[i]["error"], INFO[i][0]))
print("failure entries by (witness version, leaf version):",
      dict(Counter((INFO[i][0], hex(INFO[i][2]) if INFO[i][2] is not None and not INFO[i][1] else "structure check failed") for i in fails)))
one = [i for i in fails for r in E[i]["requires"] if verify(i, set(E[i]["flags"].split(",")) - {r})]
print("failure entries that still fail in the model with one required deployment off:", len(one))
print()
for m in (None, "P2MR gate removed", "0xc2 gate removed", "P2MR structure checked while off", "P2MR empty witness checked while off"):
    for s in (None, "all", "each"):
        bad, n = driver(m, strip=s)
        if m is None and s in (None, "each"): print("checks made (%s):" % ("test as pinned" if s is None else "with the extra check"), dict(n))
        print("  %-38s %-22s failed checks %3d %s" % (m or "pinned gates", {None: "test as pinned", "all": "+ all required off", "each": "+ each required off"}[s],
              len(bad), sorted({i for i, _ in bad})))
print()
for s in (None, "all", "each"):
    bad, _ = driver(req=lambda e: DEP, strip=s)
    print("every requires list set to both deployments,", {None: "test as pinned", "all": "+ all required off", "each": "+ each required off"}[s],
          ": entries noticed", len({i for i, _ in bad}), "of", sum(set(E[i]["requires"]) != set(DEP) for i in fails), "changed failures")
if len(sys.argv) > 2:
    print()
    for i in fails:
        e = E[i]
        print("%3d %-13s requires=%-18s v%d leaf=%-5s structure-check=%-4s off-run-in-test=no | %s | %s" % (i, "failure", "+".join(e["requires"]) or "-", INFO[i][0],
              hex(INFO[i][2]) if INFO[i][2] is not None else "-", "yes" if INFO[i][1] else "no", e["comment"], e["error"]))
```
