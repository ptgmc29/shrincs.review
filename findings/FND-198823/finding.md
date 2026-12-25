---
id: FND-198823
type: finding
title: No depth-0 P2MR 0xc2 SHRINCS spend vector covers valid and invalid-signature cases
summary: pq_script_assets.json's two depth-0 P2MR 0xc2 rows (109, 110) are P-521 successes; its SHRINCS rows (100-102) are depth 1 with 33-byte control blocks. The BIP 360 vectors have only depth-0 0xc0 CHECKSIG cases, so no depth-0 SHRINCS spend or invalid-signature rejection is pinned in either corpus.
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
task: TASK-953778
lease: LSE-232737
finding_type: vector-gap
claim: 'Neither src/test/data/pq_script_assets.json nor the BIP 360 vector files contains a depth-0 P2MR 0xc2 SHRINCS spend vector covering both a valid spend and an invalid-signature rejection: the only 1-byte c3 control blocks in pq_script_assets.json are rows 109 and 110, both successful P-521 leaves, while the SHRINCS-only rows 100 to 102 use a 33-byte control block at depth 1 (row 103 is depth 2), and the BIP 360 files contain no 0xc2 leaf at all.'
targets:
- SPC-hashstone-bip360-p2mr
- COD-hashstone-pr6-shared-vectors
claimed_severity: informational
assumptions:
- Static read-only inspection at the pinned commits; no contributor code was compiled or run.
- A P2MR row is a spend whose spent prevout is a 32-byte witness version 2 program; the control block is the last witness element, or the element before a final 0x50 annex.
- Depth is (control block length - 1) / 32 for a structurally valid control block, and leaf version is control[0] & 0xfe.
- Rows 109 and 110 (and rows 95 and 96 of bip-tapscript-c2/test-vectors.json) are P-521 leaves because their leaf scripts push 66-byte keys and their comments name P-521, not 48-byte SHRINCS keys.
- The BIP 360 vectors are the three JSON files under bip-0360/ref-impl/common/tests/data; bip-tapscript-c2/test-vectors.json was checked separately.
evidence: 'Blobs recomputed with git hash-object: pq_script_assets.json bbd10b27dfb115ee1d99ebb7a78e48ca36281e44 at PIN-EXT-ext-hashstone-rest b469e9c9; asset test source be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c; interpreter source 49112ff94aa1f95e4c4afdda35a0b3d1d7162330; p2mr_spending.json 77330a1c33e163eb81d6321660c29fd069db3720; p2mr_construction.json f6da2c5480d89a756e1a36249998e7344ba110bd; p2mr_pqc_construction.json 06f626f6c15fe071830d74df609248efe8288850; bip-0360.mediawiki 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b; bip-tapscript-c2/test-vectors.json 0a57e3e2c891f327d31691cf13b0a9de43875a3f at PIN-EXT-ext-hashstone-bips 621d3bb8. Local script census.py parsed the spent prevouts and witnesses of all 168 rows of pq_script_assets.json (36 P2MR rows, 11 leaf 0xc2 rows) and all 200 rows of bip-tapscript-c2/test-vectors.json (16 P2MR rows). In pq_script_assets.json the 1-byte control-block P2MR rows are 97-99 (control c1, leaf 0xc0, success/failure/failure) and 109-110 (control c3, leaf
  0xc2, P-521, both success). The SHRINCS rows are 100 (stateful valid), 101 (stateless valid), 102 (invalid SHRINCS signature), all with a 33-byte control block starting c3 (depth 1); row 103 is depth 2. In bip-tapscript-c2/test-vectors.json rows 95-96 are the same two 1-byte c3 P-521 successes and SHRINCS rows 86-88 have 33-byte control blocks. p2mr_spending.json''s only depth-0 spend is input 3 of group 0 (lines 163-187, leafVersion 192, control block c1, success) and invalidSpending p2mr_spend_depth_zero_missing_signature (lines 1598-1609, control block c1, error missing signature); no BIP 360 vector leaf has leafVersion 194 (0xc2) or control byte c3, and the construction files use only leaf versions 192 and 250 with c1/fb control blocks. Commands: python3 census.py, python3 inline parsers over the three BIP 360 JSON files, git hash-object, nl -ba/sed.'
finder_confidence: 0.97
prior_art: 'GRV-124416 established that pq_script_assets.json rows 109 and 110 are the two depth-zero 0xc2 successes and that no row spends a depth-zero 0xc2 leaf with a failing script, and left follow-ups on adding such a row and on the BIP 360 vector files; it treated the gap as general to 0xc2 leaves and did not distinguish key types or parse the BIP 360 vectors. This check extends that census by parsing all three BIP 360 vector files and by separating leaf key type and depth: rows 109 and 110 (and bip-tapscript-c2 rows 95 and 96) are P-521 leaves, while every SHRINCS row (100-103, and 86-89 in bip-tapscript-c2) is at depth 1 or 2, so no depth-0 SHRINCS vector exists for either a valid spend or an invalid signature. GRV-119733 counted the 16 P2MR rows in bip-tapscript-c2 and its one-byte c3 rows 95-96; FND-194563 named those two as p521leaf and p521nofn; FND-193974 checked structural rejections in bip-tapscript-c2; GRV-121774 and GRV-124579 counted control-block sizes; none isolates the
  missing depth-0 SHRINCS pair.'
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 3080-3142
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L3080-L3142
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 3274-3316
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L3274-L3316
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/pq_script_assets_tests.cpp
  blob: be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c
  lines: 94-110
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L94-L110
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 2240-2251
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2240-L2251
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360.mediawiki
  blob: 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b
  lines: 229-231
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360.mediawiki#L229-L231
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/common/tests/data/p2mr_spending.json
  blob: 77330a1c33e163eb81d6321660c29fd069db3720
  lines: 163-187
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_spending.json#L163-L187
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/common/tests/data/p2mr_spending.json
  blob: 77330a1c33e163eb81d6321660c29fd069db3720
  lines: 1598-1609
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_spending.json#L1598-L1609
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/common/tests/data/p2mr_construction.json
  blob: f6da2c5480d89a756e1a36249998e7344ba110bd
  lines: 34-53
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_construction.json#L34-L53
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 88-98
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L88-L98
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/common/tests/data/p2mr_pqc_construction.json
  blob: 06f626f6c15fe071830d74df609248efe8288850
  lines: 1-252
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_pqc_construction.json#L1-L252
links:
- type: about
  target: SPC-hashstone-bip360-p2mr
- type: cites
  target: GRV-124416
- type: cites
  target: GRV-119733
- type: cites
  target: GRV-121774
- type: cites
  target: GRV-124579
- type: cites
  target: FND-194563
- type: cites
  target: FND-193974
---

# No depth-0 P2MR 0xc2 SHRINCS spend vector covers valid and invalid-signature cases

## What the text says

BIP 360, lines 229 to 231, requires a P2MR control block of 1 + 32m bytes and reads the leaf version as control[0] & 0xfe with bit 0 set. The interpreter runs leaves at every depth (interpreter source, lines 2250 to 2251). The asset test replays each row and checks outcome and error string (asset test source, lines 94 to 110).

## The issue

This concerns test data, not SHRINCS. In src/test/data/pq_script_assets.json, the only P2MR rows with a 1-byte 0xc3 control block are rows 109 and 110 (lines 3274 to 3316); both are P-521 leaves expecting success. SHRINCS rows 100 to 102 (lines 3080 to 3142), including the invalid-signature row, use a 33-byte control block at depth 1. The BIP 360 vectors contain no 0xc2 leaf: their only depth-0 spends are 0xc0 CHECKSIG rows with control block c1, one success and one missing-signature failure (p2mr_spending.json, lines 163 to 187 and 1598 to 1609).

## Does it matter

An implementation that skips SHRINCS checks or mishandles 0xc2 only at depth 0 passes every pinned case. The depth-0 0xc2 rows pin control-block size, masking and P-521 execution, but no valid SHRINCS spend or invalid-signature rejection at depth 0.

## What would fix it

Add two depth-0 P2MR 0xc2 SHRINCS rows with a 1-byte control block c3: one valid spend expecting success and one altered signature expecting Invalid SHRINCS signature. Add them to the asset file and generator.

## Words I introduce

None.

# LSE-232737 — Depth-0 0xc2 vector in shared asset tests

## Outcome

Finding, type `vector-gap`, claimed severity `informational`.

Question: is there a published depth-0 P2MR `0xc2` spend vector (1-byte control block `0xc3`, so leaf version `0xc2`) in `src/test/data/pq_script_assets.json` or the BIP 360 vectors that covers both a valid SHRINCS spend and an invalid-signature rejection?

Answer: **no**. The two depth-0 `0xc2` P2MR rows in `pq_script_assets.json` are P-521 leaves and both succeed. All SHRINCS rows (stateful, stateless, invalid signature) are depth 1 with a 33-byte control block. The BIP 360 vectors contain no `0xc2` leaf at all; their depth-0 spends are `0xc0` CHECKSIG rows with control block `c1`.

## Pinned inputs used

Pins are those in `sources.txt`:

- `PIN-EXT-ext-hashstone-rest` (`bitcoin-hashstone/bitcoin`, `b469e9c9409301429f46a1fbeda005df702e7ca0`):
  - `src/test/data/pq_script_assets.json` — blob `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44`
  - `src/test/pq_script_assets_tests` (C++ source, extension `cpp`) — blob `be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c`
  - `src/script/interpreter` (C++ source, extension `cpp`) — blob `49112ff94aa1f95e4c4afdda35a0b3d1d7162330`
- `PIN-EXT-ext-hashstone-bips` (`bitcoin-hashstone/bips`, `621d3bb8e3ccf8643a1313177a997361cb538d52`):
  - `bip-0360.mediawiki` — blob `7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b`
  - `bip-0360/ref-impl/common/tests/data/p2mr_spending.json` — blob `77330a1c33e163eb81d6321660c29fd069db3720`
  - `bip-0360/ref-impl/common/tests/data/p2mr_construction.json` — blob `f6da2c5480d89a756e1a36249998e7344ba110bd`
  - `bip-0360/ref-impl/common/tests/data/p2mr_pqc_construction.json` — blob `06f626f6c15fe071830d74df609248efe8288850`
  - `bip-tapscript-c2/test-vectors.json` — blob `0a57e3e2c891f327d31691cf13b0a9de43875a3f` (checked separately as the other published `0xc2` corpus)

Blobs were recomputed with `git hash-object` (no git maintenance commands).

## Rules and enforcement cited

- `bip-0360.mediawiki:229-231`: control block length is `1 + 32*m` for `m` in `0..128`; `v = c[0] & 0xfe`; bit 0 of `c[0]` must be 1. `m = 0` is the depth-0 / one-leaf tree case and has a 1-byte control block.
- `src/script/interpreter` (C++ source, extension `cpp`), lines 2240-2251: checks control block size, checks `control[0] & 1`, hashes the leaf with `control[0] & TAPROOT_LEAF_MASK`, and calls `ExecuteTapleaf` for leaves at every depth (comment at 2250-2251).
- `src/test/pq_script_assets_tests` (C++ source, extension `cpp`), lines 94-110: replays every asset row through `Verify`, expects success/failure and, for failures, the exact `ScriptErrorString`.

## Census results

Method: `census.py` (in this directory) parses the JSON, extracts the spent prevout scriptPubKey and witness from each transaction, identifies P2MR spends as witness v2 with a 32-byte program, strips an optional final annex (`0x50` prefix), takes the last remaining witness item as control block, and computes leaf version as `control[0] & 0xfe` and depth as `(len(control)-1)/32` when structurally valid.

### `src/test/data/pq_script_assets.json` (168 rows, 36 P2MR)

Relevant rows (row indices are 0-based):

| row | comment | outcome | control | leaf version | depth | leaf keys |
|---:|---|---|---|---:|---:|---|
| 97 | `p2mr/leaf: 2-of-2 of secp256k1 keys` | success | `c1` (1 byte) | `0xc0` | 0 | secp256k1 |
| 98 | `p2mr/leaf: empty signatures leave 0` | failure | `c1` (1 byte) | `0xc0` | 0 | secp256k1 |
| 99 | `p2mr/leaf: invalid signature` | failure | `c1` (1 byte) | `0xc0` | 0 | secp256k1 |
| 100 | `p2mr/shrincs: SHRINCS key, stateful signature` | success | `c3` (33 bytes) | `0xc2` | 1 | SHRINCS (48 bytes) |
| 101 | `p2mr/shrincs: SHRINCS key, stateless signature (5777 bytes)` | success | `c3` (33 bytes) | `0xc2` | 1 | SHRINCS (48 bytes) |
| 102 | `p2mr/shrincs: SHRINCS key, invalid signature` | failure | `c3` (33 bytes) | `0xc2` | 1 | SHRINCS (48 bytes) |
| 109 | `p2mr/p521leaf: 2-of-2 of P-521 and secp256k1 keys in a single leaf` | success | `c3` (1 byte) | `0xc2` | 0 | P-521 (66 bytes) + secp256k1 |
| 110 | `p2mr/p521nofn: 2-of-2 of P-521 keys in a single leaf fits the budget` | success | `c3` (1 byte) | `0xc2` | 0 | two P-521 keys (66 bytes) |

Line ranges in the pinned file:

- rows 100-102: lines `3080-3142`
- rows 109-110: lines `3274-3316`

Thus the only depth-0 `0xc2` rows are 109 and 110, and both are P-521 successes. There is no depth-0 SHRINCS row and no failing depth-0 `0xc2` row of any key type.

### `bip-tapscript-c2/test-vectors.json` (200 rows, 16 P2MR, checked separately)

- rows 95-96 are the same two depth-0 1-byte `c3` P-521 success rows (`p521leaf`, `p521nofn`), at file lines 97-98;
- SHRINCS rows 86-88 use a 33-byte control block at depth 1, at file lines 88-90.

So the other published `0xc2` corpus also lacks a depth-0 SHRINCS row.

### BIP 360 vectors

- `p2mr_spending.json`:
  - Group 0 input 3, lines 163-187: `leafVersion` 192 (`0xc0`), `controlBlock` `c1` (1 byte), success; comment at line 187: `depth-0 CHECKSIG leaf: Script executes and verifies a SIGHASH_DEFAULT signature`.
  - `p2mr_spend_depth_zero_missing_signature`, lines 1598-1609: `controlBlock` `c1`, expected error `missing signature`; comment says the former depth-zero auto-success witness must now execute the CHECKSIG leaf and fails without a signature.
  - All leaf entries parsed from this file have leaf version 192 or 250; none have `0xc2` (194) or control byte `c3`.
- `p2mr_construction.json`: single-leaf vector (`p2mr_single_leaf_script_tree`, lines 34-53) has `leafVersion` 192 and a `c1` control block; other leaves are version 250.
- `p2mr_pqc_construction.json`: all leaves are version 192 or 250 (no `0xc2`), and single-leaf control blocks are `c1`.

## Why it matters (informational)

The depth-0 `0xc2` boundary is partly pinned by rows 109-110: they exercise a 1-byte control block, bit-0 masking, and leaf execution for P-521 leaves. What is not pinned is any SHRINCS key at depth 0, nor any invalid-signature rejection of a depth-0 `0xc2` leaf (P-521 or SHRINCS). A verifier that skips SHRINCS verification, or otherwise special-cases depth-0 `0xc2` leaves, passes every pinned case. No consensus bug in the pinned implementation is claimed: `src/script/interpreter` (C++ source), lines 2240-2251 already runs every leaf at every depth.

## Suggested fix

Add two shared asset rows (and mirror them into the BIP 360/c2 vector corpus if those are kept in sync) with a 1-byte control block `c3` and leaf version `0xc2`:

1. depth-0 valid SHRINCS spend expecting success (stateful; optionally a second row for stateless);
2. depth-0 SHRINCS spend with an altered signature expecting `Invalid SHRINCS signature`.

## Prior art and how this differs

- `GRV-124416` established that `pq_script_assets.json` rows 109 and 110 are the two depth-zero `0xc2` successes and that no row spends a depth-zero `0xc2` leaf with a failing script, and left follow-ups on adding such a row and on the BIP 360 vector files; it treated the gap as general to `0xc2` leaves and did not distinguish key types or parse the BIP 360 vectors.
- `GRV-119733` counted the 16 P2MR rows in `bip-tapscript-c2` and its one-byte `c3` rows 95-96; `FND-194563` named those two as `p521leaf` and `p521nofn`; `FND-193974` checked structural rejections in `bip-tapscript-c2`; `GRV-121774` and `GRV-124579` counted control-block sizes. None isolates the missing depth-0 SHRINCS valid/invalid pair.

This check extends the census to the BIP 360 spending/construction vectors and to leaf key type and depth, and finds no depth-0 SHRINCS vector at either outcome.

## Reproduction notes

- `python3 census.py` parses `pq_script_assets.json` and `bip-tapscript-c2/test-vectors.json` and prints row indices, controls, leaf versions, depths, and script shapes.
- Inline Python parsers over the three BIP 360 JSON files enumerated every leaf version and control block; all were `192`/`250` with `c1`/`fb` controls.
- No contributor code was compiled or run; all checks are static reads of the pinned files.


## Script census.py

```python
#!/usr/bin/env python3
"""Census of P2MR rows in the pinned shared asset and BIP 360/c2 vector files."""
import json

REST = 'pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0'
BIPS = 'pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52'
PQA = REST + '/src/test/data/pq_script_assets.json'
C2 = BIPS + '/bip-tapscript-c2/test-vectors.json'


def read_compact(b, o):
    v = b[o]
    if v < 253:
        return v, o + 1
    if v == 253:
        return int.from_bytes(b[o + 1:o + 3], 'little'), o + 3
    if v == 254:
        return int.from_bytes(b[o + 1:o + 5], 'little'), o + 5
    return int.from_bytes(b[o + 1:o + 9], 'little'), o + 9


def parse_prevout(hexstr):
    b = bytes.fromhex(hexstr)
    o = 8
    sl, o = read_compact(b, o)
    return b[o:o + sl]


def script_ops(script):
    out = []
    i = 0
    while i < len(script):
        op = script[i]
        i += 1
        if 1 <= op <= 75:
            out.append(len(script[i:i + op]))
            i += op
        elif op == 0:
            out.append(0)
        elif op == 0x4c:
            n = script[i]; i += 1; out.append(n); i += n
        elif op == 0x4d:
            n = int.from_bytes(script[i:i + 2], 'little'); i += 2; out.append(n); i += n
        elif op == 0x4e:
            n = int.from_bytes(script[i:i + 4], 'little'); i += 4; out.append(n); i += n
        else:
            out.append('OP%02x' % op)
    return out


def analyze(e):
    """Return (control_len, control_byte, leaf_version, depth, script_ops, comment, outcome)
    for a P2MR row, else None."""
    ix = e.get('index', 0)
    prevs = e.get('prevouts', [])
    if ix >= len(prevs):
        return None
    spk = parse_prevout(prevs[ix])
    if not (len(spk) == 34 and spk[0] == 0x52 and spk[1] == 0x20):
        return None
    success = 'success' in e
    spend = e['success'] if success else e['failure']
    wit = [bytes.fromhex(x) for x in spend['witness']]
    w = wit
    if len(w) >= 3 and w[-1][:1] == b'\x50':
        w = w[:-1]
    if len(w) < 2:
        return (None, None, None, None, None, e.get('comment', ''), success)
    script, ctrl = w[-2], w[-1]
    lv = (ctrl[0] & 0xfe) if ctrl else None
    depth = ((len(ctrl) - 1) // 32) if ctrl and (len(ctrl) - 1) % 32 == 0 else None
    return (len(ctrl), ctrl[0] if ctrl else None, lv, depth, script_ops(script),
            e.get('comment', ''), success)


def census(path):
    rows = json.load(open(path))
    out = []
    for idx, e in enumerate(rows):
        a = analyze(e)
        if a is not None:
            out.append((idx,) + a)
    return len(rows), out


if __name__ == '__main__':
    for label, path in [('pq_script_assets', PQA), ('bip-tapscript-c2', C2)]:
        n, p2 = census(path)
        lvs = {}
        for row in p2:
            lv = row[3]
            key = hex(lv) if lv is not None else 'none'
            lvs[key] = lvs.get(key, 0) + 1
        print(f'{label}: total={n} p2mr={len(p2)} leaf_versions={lvs}')
        for row in p2:
            idx, clen, cbyte, lv, depth, ops, comment, ok = row
            if lv == 0xc2 or (clen == 1):
                print(f'  row {idx}: ctrl_len={clen} ctrl0={hex(cbyte) if cbyte is not None else None} '
                      f'lv={hex(lv) if lv is not None else None} depth={depth} '
                      f'ops={ops} outcome={"success" if ok else "failure"} comment={comment}')
```
