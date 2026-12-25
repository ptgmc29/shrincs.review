---
id: FND-191011
type: finding
title: Exact 0/-1 budget rows omit the 50-unit charge and 32-byte-key boundary
summary: Both 0xc2 vector files have exact 0/-1 sigops budget pairs only for 160, 750 and 201; no row ends on a 50-unit charge and no 32-byte-key row approaches the boundary (tightest leaves 105). pq_script_assets.json has 168 entries, not 200.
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
task: TASK-150608
lease: LSE-222380
finding_type: vector-gap
claim: 'Both vector files contain exact 0 or -1 sigops-budget pairs only for 160, 750 and 201 charges, none for the 50-unit charge: all nine exact rows end on a 160, 750 or 201 charge, and every 32-byte secp256k1 key vector in src/test/data/pq_script_assets.json (21 rows) and bip-tapscript-c2/test-vectors.json (12 rows) leaves at least 105 units, so a verifier charging 0 for 32-byte keys passes every vector and the asset replay. The file with 200 entries is bip-tapscript-c2/test-vectors.json; src/test/data/pq_script_assets.json has 168 entries (blob bbd10b27, identical at PR 6 99618baa and PR 7 b469e9c9).'
targets:
- COD-hashstone-pr6-shared-vectors
- SPC-hashstone-tapscript-c2
- COD-hashstone-pr7-tapscript-c2
claimed_severity: informational
assumptions:
- PR 4 (bips 621d3bb8), PR 6 (bitcoin 99618baa) and PR 7 (bitcoin b469e9c9) are evaluated as merged together, per the task scope.
- A vector's validation-weight budget is 50 plus the serialized witness size, including the CompactSize element-count prefix and every element's length prefix, as CScriptWitness and bip-tapscript-c2.md lines 251-252 define it.
- No node or functional test binary was built or executed; the check is static reading plus arithmetic on the pinned JSON files.
evidence: 'Blobs match sources.txt. bip-tapscript-c2.md (PIN-EXT-ext-hashstone-bips, blob 5d3b3e86) lines 154-159, 195-201, 251-252 give charges 50/160/750/201, fail below zero, and budget 50 plus serialized witness size. bip-tapscript-c2/test-vectors.json (blob 0a57e3e2, 200 entries) lines 39-42, 134-139 contain the 9 exact-budget rows: 37/38 (1610/1609 = 29*50+160), 39/40 (6650/6649 = 118*50+750), 133/134 (603/602 = 3*201), 135 (603 = 3*201 before an empty signature), 136/137 (603/602 with annex); none ends on a 50 charge. src/test/data/pq_script_assets.json (PIN-EXT-ext-hashstone-rest, blob bbd10b27, identical blob at PIN-EXT-ext-hashstone-crypto 99618baa) has 168 entries, not 200; it repeats these rows at 37-40 (lines 773-870), 158-159 (7281/7301), 160 (7322), 161-162 (7343/7364). The pinned asset-test source (pins[3], blob be665dc9) lines 75-122 reads the JSON and checks pass/fail, error string and flag variants, not budget arithmetic. The pinned interpreter source (pins[4], blob 49112ff9)
  lines 378-397 choose 50/160/750/201 and test < 0; lines 2138-2147 initialize the budget as GetSerializeSize(witness)+50; script.h (blob 9d407e51) lines 66-91 hold the constants. Command: python3 check_boundaries.py (saved in the work folder, output in check_boundaries.out) computed budgets and found 12 test-vectors rows and 21 pq_script_assets rows with a direct 32-byte key push followed by CHECKSIG/CHECKSIGVERIFY/CHECKSIGADD; zero have a weight error, tightest is p2mr/p521leaf (test-vectors row 95 line 97 budget 356, charges 201+50=251, leaving 105; pq_script_assets row 109 line 3281 budget 356). Thus 0<=c<=127 for a 32-byte-key charge passes p2mr/leaf row 97 (budget 254, 2 checks, 2*127=254) and every other 32-byte row has more room; a charge of 0 or 100 passes all vectors.'
finder_confidence: 0.96
prior_art: GRV-120305 proved the <0 boundary in the pinned interpreter source (pins[4]) for all four charges, GRV-122657 verified the 160/750 vector pairs, FND-188980 listed the nine exact rows while addressing only the P2MR gap, and FND-189181 covered empty-signature margins; this check differs by testing vector coverage of each charge's boundary and finding the 50-unit boundary, including every 32-byte-key row, absent from both files.
follow_ups:
- title: Do the 0xc2 functional tests pin the 50-unit charge on a 32-byte key?
  question: Do test/functional/feature_tapscript_c2.py and test/functional/feature_p521_tapscript.py spend a leaf version 0xc2 leaf with a non-empty 32-byte secp256k1 key check at a remaining validation-weight budget below 128, so that an implementation charging 0 for 32-byte keys fails a functional test?
  why: The shared vectors leave every non-empty 32-byte-key check with at least 105 units after the 50 charge, so a verifier charging 0 for 32-byte keys passes all vectors; a tight functional-test spend would close that mutation blind spot.
  targets:
  - SPC-hashstone-tapscript-c2
  - COD-hashstone-pr7-tapscript-c2
  severity_guess: informational
  suggested_kind: lead-research
- title: Should bip-tapscript-c2.md name the exact-budget rows by charge?
  question: bip-tapscript-c2.md lines 507-513 describe the c2 and p521 groups as including exact budgets without naming which charges are bounded; should the c2 group description or test-vectors.json list the exact-budget rows by charge and record that the 50-unit secp256k1 and unknown-key cases appear only inside the 160 and 750 mixed totals?
  why: Readers and independent implementers may take 'exact budgets' to mean each of the four charges has a 0/-1 pair, when the 50-unit secp256k1 path and a final 50-unit charge are absent from both files.
  targets:
  - SPC-hashstone-tapscript-c2
  - COD-hashstone-pr6-shared-vectors
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 154-159
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L154-L159
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 39-42
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L39-L42
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 773-870
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L773-L870
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/pq_script_assets_tests.cpp
  blob: be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c
  lines: 75-122
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L75-L122
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 378-397
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L378-L397
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/script.h
  blob: 9d407e51e512387b7d75fb900999019b4e401f04
  lines: 66-91
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script.h#L66-L91
links:
- type: about
  target: COD-hashstone-pr6-shared-vectors
- type: cites
  target: GRV-120305
- type: cites
  target: GRV-122657
- type: cites
  target: FND-188980
- type: cites
  target: FND-189181
---

# Exact 0/-1 budget rows omit the 50-unit charge and 32-byte-key boundary

## What the text says

bip-tapscript-c2.md lines 154-159 and 195-201 set signature-check charges of 50, 160, 750 and 201 against a budget of 50 plus the serialized witness size (lines 251-252), failing only when the budget falls below zero. src/test/data/pq_script_assets.json has 168 entries, not 200; bip-tapscript-c2/test-vectors.json has 200, and the pinned asset-test source (pins[3], lines 75-122) replays the node file.

## The issue

Neither vector file exercises an exact 0 or -1 budget boundary whose last charge is 50. All nine exact-budget rows end on 160, 750 or 201: 1610/1609 and 6650/6649 combine 29 or 118 fifty-unit unknown-key checks with a final SHRINCS charge, and 603/602, 603/603 and 603/602 use only 201 charges. The 21 rows in the node file and 12 in the draft file containing a 32-byte secp256k1 key check never hit a weight error; the tightest leaves 105 units.

## Does it matter

The reference node matches the text, but an independent verifier that charges 0 for 32-byte keys, or accepts or rejects at a 50-unit boundary, still passes every vector and test replay, so the corpora do not pin that specified charge.

## What would fix it

Add a pair of leaf version 0xc2 spends with a non-empty 32-byte key check as the last charge, at exactly 0 remaining budget and one byte short, to both vector files and the asset replay, and state the covered charges in the c2 group description.

## Words I introduce

None.

# LSE-222380 / TASK-150608 working report

Baseline R4, assuming merged PR 4 (bips `621d3bb8`), PR 6 (bitcoin `99618baa`)
and PR 7 (bitcoin `b469e9c9`).

## Answer

The premise in the title is wrong in its count: `src/test/data/pq_script_assets.json`
has **168** entries, not 200; the 200-entry file is
`bip-tapscript-c2/test-vectors.json`.  The substantive answer is also no for the
50-unit boundary: both vector files contain exact 0 / -1 validation-weight rows
for charges 160, 750 and 201, but none whose last charge is 50.  In particular,
no 32-byte secp256k1 key check appears in a row that hits the weight error, and
the tightest 32-byte-key row leaves 105 units.  A verifier that charges 0 for
32-byte keys (or 100, up to 127) passes every vector and the asset replay.
Filed as an informational vector-gap finding in `answer.json`.

## Pinned files and blobs checked

All hashes were recomputed with `git hash-object` on the files in `pins/`.

| pin | path | blob | lines used |
|---|---|---|---|
| PIN-EXT-ext-hashstone-bips | `bip-tapscript-c2.md` | `5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59` | 154-159 key table; 195-201 step 3; 251-252 budget |
| PIN-EXT-ext-hashstone-bips | `bip-tapscript-c2/test-vectors.json` | `0a57e3e2c891f327d31691cf13b0a9de43875a3f` | 200 entries; exact rows L39-42, L134-139; 32-byte rows L34-35, L48, L97, L192-198 |
| PIN-EXT-ext-hashstone-rest | `src/test/data/pq_script_assets.json` | `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44` | 168 entries; exact rows L773-870, L7260-7385; 32-byte rows L669-708, L2787-2810, L3015-3040, L3281 |
| PIN-EXT-ext-hashstone-rest | pinned asset-test source, pin path `pins[3]` | `be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c` | 75-122 replay; reads JSON at L79, checks verdict/error/flags, not budgets |
| PIN-EXT-ext-hashstone-rest | pinned interpreter source, pin path `pins[4]` | `49112ff94aa1f95e4c4afdda35a0b3d1d7162330` | 378-397 charge and `< 0`; 2138-2147 budget = GetSerializeSize(witness)+50 |
| PIN-EXT-ext-hashstone-rest | `src/script/script.h` | `9d407e51e512387b7d75fb900999019b4e401f04` | 66-91 constants 50/201/160/750 and offset 50 |
| PIN-EXT-ext-hashstone-crypto | `src/test/data/pq_script_assets.json` | `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44` | identical blob at 99618baa and b469e9c9 |

The asset test is not present under the crypto pin's 86 listed files; it is under
the PR 7 rest pin.  The PR 6/PR 7 data file is byte-identical.

In `answer.json` each pin carries one primary contiguous line range; the table above
lists every range used in the evidence.

## Budget arithmetic

`check_boundaries.py` (in this directory, output `check_boundaries.out`) computes
for each entry:

```
budget = 50 + compact_size(len(witness)) + sum(compact_size(len(item)) + len(item))
```

This reproduces the comments:

- row 37: 29 unknown-key checks at 50 + one stateful SHRINCS at 160; `29*50+160=1610`.
- row 38: one witness byte fewer -> 1609, weight error.
- row 39: 118 unknown-key checks at 50 + one stateless SHRINCS at 750; `118*50+750=6650`.
- row 40: one byte fewer -> 6649, weight error.
- P-521 rows: `3*201=603`; 603/602 for witness-byte and annex pairs, 603 for the
  empty-signature row at 0 remaining.
- row 132 (bips) / 157 (core): four P-521 checks (804) against budget 421; the
  third charge drives it negative (421-603=-182), not an exact boundary.

### Exact-budget rows in both files

| bips index / line | core index / line | budget(s) | final charge | result |
|---|---|---|---|---|
| 37 L39, 38 L40 | 37 L780, 38 L804 | 1610 / 1609 | 160 SHRINCS | pass / weight error |
| 39 L41, 40 L42 | 39 L829, 40 L853 | 6650 / 6649 | 750 SHRINCS | pass / weight error |
| 133 L135, 134 L136 | 158 L7288, 159 L7308 | 603 / 602 | 201 P-521 | pass / weight error |
| 135 L137 | 160 L7329 | 603 | 201 (then empty sig costs 0) | pass |
| 136 L138, 137 L139 | 161 L7350, 162 L7371 | 603 / 602 | 201 P-521 | pass / weight error |

All 9 exact rows (plus the row-132/157 exhaustion row) are accounted for; none
has a 50-unit check as its last charge.  The unknown-key 50-unit amount itself is
pinned inside the mixed totals 1610 and 6650 (e.g. charging 49 or 51 for the
unknown key changes row 38/37), but the 0/-1 boundary with 50 as the deciding
charge is not present.

### 32-byte key census

`check_boundaries.py` finds leaf scripts with a direct `0x20 <32 bytes>` push
immediately followed by CHECKSIG (0xac), CHECKSIGVERIFY (0xad) or CHECKSIGADD
(0xba):

- `bip-tapscript-c2/test-vectors.json`: 12 rows, indices 32, 33, 46, 89, 95,
  190-196.  Zero weight-error rows.
- `src/test/data/pq_script_assets.json`: 21 rows, indices 32, 33, 46, 86-88,
  90-93, 97-99, 103, 109, 111, 112, 114-116, 121.  Zero weight-error rows.

Budgets of representative rows and slack after known charges:

| row | budget | charges | remaining |
|---|---|---|---|
| test-vectors 32 / core 32 (`c2/xonly`) | 345 | 50 | 295 |
| test-vectors 46 / core 46 (`c2/hybrid`) | 1219 | 50+160 | 1009 |
| core 86 (`p2mr/secp` valid) | 185 | 50 | 135 |
| core 97 (`p2mr/leaf` 2-of-2) | 254 | 2*50 | 154 |
| test-vectors 95 / core 109 (`p2mr/p521leaf`) | 356 | 50+201 | 105 |
| core 99 (`p2mr/leaf` invalid sig, one empty sig) | 190 | 50 | 140 |

Tightest upper constraint is core row 97: two 32-byte checks and budget 254, so
any per-check charge <=127 passes; every other 32-byte row has at least 105 slack
after a 50 charge (row 95/109), and charges 0, 100 or 127 still pass all rows
except that 128 fails core row 97.  So the vectors bound the 32-byte charge only
from above (<=127) and not from below above zero.

## Relationship to existing records / notes

- `notes.md` says already reported by GRV-122657 and GRV-120305.  I opened both:
  - GRV-120305 (context/records) proves the **code** accepts budget 0 and fails
    at -1 for all four charges, but says nothing about vector coverage.
  - GRV-122657 (context/records) confirms exact pairs for 160 and 750 (entries
    37-40) and 168 entries, but does not address the 201 exact rows or the 50
    boundary, and lists no 32-byte tight-budget gap.
  Thus the note does not close the question; not filed as already-reported.
- `FND-188980` enumerates all 9 exact-budget rows in the 200-vector file and
  shows they are all P2TR, but its defect is the missing P2MR exact-budget row.
  It does not state the 50-charge absence or the 32-byte-key mutation blindness.
- `FND-189181` covers empty-signature tight-budget gaps for 32- and 48-byte keys;
  our gap is non-empty 32-byte-key checks and the 50 boundary.
- `GRV-120545` and `GRV-120570` cover functional-test exact budgets for 160/750
  and empty signatures, not 32-byte keys.
- `GRV-122587` covers 67/133-byte unknown-key rows not separating 50 from 201;
  different key sizes and rows.
- `FND-190079` reports the 57 rows in test-vectors missing from
  pq_script_assets.json; not this boundary issue.

## What was not done

No node or functional tests were built or run.  Functional-test coverage of a
tight 32-byte-key spend is left as one follow-up.  The docs follow-up asks whether
the c2 group description should name which charges the exact-budget rows cover.

## Reproducing

From `the work folder`:

```
python3 check_boundaries.py
```

The script prints both file counts, every declared exact-budget row with its
recomputed budget and error, and every direct 32-byte-key row with its budget and
error.  Output is saved in `check_boundaries.out`.


## Script check_boundaries.py

```python
#!/usr/bin/env python3
"""Re-check 0xc2 sigops budget-boundary coverage in the two pinned vector files.

Computes budget = 50 + serialized witness size (including the CompactSize
element-count prefix), lists every row whose comment declares an exact-budget
boundary, and finds every leaf script containing a direct 32-byte pubkey push
followed by a signature opcode.  Read-only; needs only python3.
"""
import json
from pathlib import Path

BIPS = Path("pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json")
CORE = Path("pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json")

def compact_size(n):
    if n < 253: return 1
    if n <= 0xffff: return 3
    if n <= 0xffffffff: return 5
    return 9

def witness_size(stack):
    # CScriptWitness::GetSerializeSize: count prefix + length-prefixed elements
    total = compact_size(len(stack))
    for item in stack:
        raw = bytes.fromhex(item)
        total += compact_size(len(raw)) + len(raw)
    return total

def get_stack(entry):
    for key in ("success", "failure"):
        if isinstance(entry.get(key), dict) and "witness" in entry[key]:
            return entry[key]["witness"]
    return None

def direct_32b_key_checks(script_hex):
    """Count 32-byte data pushes immediately followed by CHECKSIG/VERIFY/ADD."""
    b = bytes.fromhex(script_hex)
    i = n = 0
    while i < len(b):
        op = b[i]; i += 1
        if 1 <= op <= 75:
            if i + op > len(b): break
            data = b[i:i + op]; i += op
            if op == 32 and i < len(b) and b[i] in (0xac, 0xad, 0xba):
                n += 1
        elif op == 0x4c and i < len(b):
            i += 1 + b[i]
        elif op == 0x4d and i + 2 <= len(b):
            i += 2 + int.from_bytes(b[i:i+2], "little")
        elif op == 0x4e and i + 4 <= len(b):
            i += 4 + int.from_bytes(b[i:i+4], "little")
    return n

for label, path in (("bips-test-vectors", BIPS), ("core-assets", CORE)):
    entries = json.loads(path.read_text())
    print(f"=== {label}: {len(entries)} entries")
    exact = []
    keys32 = []
    for idx, entry in enumerate(entries):
        stack = get_stack(entry)
        if stack is None or len(stack) < 2:
            continue
        budget = 50 + witness_size(stack)
        comment = entry.get("comment", "")
        error = entry.get("error")
        if ("budget of exactly" in comment or "budget of 16" in comment
                or "budget of 66" in comment
                or "leaves -1" in comment or "leaves a budget of -1" in comment
                or "bring the budget to exactly" in comment
                or "3 checks at weight 201 leave" in comment
                or "one witness byte fewer" in comment
                or "one key checked 4 times exhausts" in comment):
            exact.append((idx, budget, error, comment))
        n32 = direct_32b_key_checks(stack[-2])
        if n32:
            weight_err = bool(error and "signature validation relative to witness weight" in error)
            keys32.append((idx, n32, budget, weight_err, error, comment))
    print("declared exact-budget rows (index, budget, error, comment):")
    for idx, budget, error, comment in exact:
        print(f"  {idx:3d} budget={budget:5d} error={error!r} :: {comment}")
    print(f"rows with direct 32-byte key checks: {len(keys32)}")
    print(f"  of those, weight-error rows: {sum(x[3] for x in keys32)}")
    print("  rows (index, n32, budget, error, comment):")
    for idx, n32, budget, werr, error, comment in keys32:
        print(f"    {idx:3d} n32={n32} budget={budget:6d} error={error!r} :: {comment[:80]}")
```
