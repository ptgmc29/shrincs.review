---
id: FND-198616
type: finding
title: Pinned 0xc2 vectors omit a P2MR no-argument spend and an empty-stack cleanstack row
summary: Both files have valid two-element-witness 0xc2 Taproot rows and invalid no-argument rows, but no P2MR 0xc2 row has an empty initial stack. The only two-element P2MR success row is leaf 0xc4; the only cleanstack row (node 114) is leaf 0xc0 with 999 initial elements and leaves 999.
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
task: TASK-953701
lease: LSE-232474
finding_type: vector-gap
claim: The two pinned vector files contain valid and invalid no-argument 0xc2 P2TR rows but no no-argument 0xc2 P2MR row, and neither file has an empty-final-stack failure carrying the cleanstack error. The only cleanstack-labelled row is pq_script_assets.json row 114, a P2MR leaf-version-0xc0 spend with 999 initial elements whose script leaves 999 elements, so an implementation that requires one initial P2MR argument or reports the false/empty top error for an empty stack would pass every row.
targets:
- SPC-hashstone-tapscript-c2
- COD-hashstone-pr7-tapscript-c2
claimed_severity: informational
assumptions:
- A two-element witness means exactly script and control block after removing an optional annex (a trailing witness item whose first byte is 0x50); initial stack count is the number of items left after removing script, control block, and annex.
- Row indices are zero-based positions in each top-level JSON array; output type is read from prevouts[0] after the 8-byte amount and length byte (0x51 P2TR, 0x52 P2MR), and leaf version is control[0] & 0xfe.
- The P2MR two-element success row in pq_script_assets.json row 89 has leaf version 0xc4, not 0xc2, so it does not satisfy the question's 0xc2 condition.
- Static JSON reading only; no node, test binary, or vector runner was built or executed.
evidence: 'At PIN-EXT-ext-hashstone-bips (bitcoin-hashstone/bips 621d3bb8): bip-tapscript-c2.md (blob 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59) L95-103, L114-120, L493-518; bip-tapscript-c2/test-vectors.json (blob 0a57e3e2c891f327d31691cf13b0a9de43875a3f): row 68 c2/push_max at L70, row 69 c2/push_over at L71, row 70 c2/push4 at L72, row 72 c2/push_only at L74, row 74 c2/success_d2 at L76, row 75 c2/multisig at L77, row 151 c2/unexec_max at L153; rows 68, 70, 72, 74, 151 are valid two-element-witness 0xc2 P2TR spends (row 74 is OP_SUCCESS210, row 151 leaves OP_1 as its single true result); rows 69 and 75 are invalid no-argument 0xc2 P2TR spends; the 16 P2MR rows are at L88-98 and L197-201 and all have 1 to 3 initial arguments. At PIN-EXT-ext-hashstone-rest (bitcoin-hashstone/bitcoin b469e9c9): src/test/data/pq_script_assets.json (blob bbd10b27dfb115ee1d99ebb7a78e48ca36281e44): row 68 comment L1448, row 69 L1467, row 70 L1487, row 72 L1526, row 74 L1565, row 75 L1584 (same no-argument P2TR
  rows); row 89 comment L2856 is a two-element success but leaf version 0xc4; P2MR 0xc2 rows 100-110 all have 1 or 2 initial arguments; row 114 comment L5388 and error L6398 is the only cleanstack-labelled row in either file, a P2MR leaf-version-0xc0 spend with 999 initial elements whose script leaves 999 elements. Ran python3 check_vectors.py (output check_vectors.out): it parsed all 200 and 168 rows and printed the no-argument rows, cleanstack rows, and all P2MR rows summarized above.'
finder_confidence: 0.97
prior_art: GRV-119733 counted the 16 p2mr/ rows in test-vectors.json (all 0xc2 leaves) and 36 P2MR rows in pq_script_assets.json but did not measure initial-stack size; this check adds the witness split and shows all 16 BIP P2MR rows and all 11 node P2MR 0xc2 rows carry at least one argument, while the sole two-element P2MR success row (node row 89) is leaf 0xc4. GRV-123374 derived the empty-initial-stack and empty-final-stack rules; this check finds those semantics untested by either corpus. GRV-124723 recorded node row 114 as the P2MR c0 cleanstack row with 999 initial elements; this check confirms it is the only cleanstack-labelled row in either file and that it leaves 999 elements, not an empty stack. GRV-124492 recorded P2MR rows 195 and 196 having empty stack items; those rows still carry 2 or 3 initial arguments, so none is a no-argument row.
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 95-103
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L95-L103
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 114-120
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L114-L120
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 493-518
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L493-L518
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 70-77
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L70-L77
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 88-98
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L88-L98
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 152-153
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L152-L153
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 197-201
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L197-L201
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 1448-1584
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1448-L1584
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 2850-2865
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L2850-L2865
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 3087-3208
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L3087-L3208
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 5382-6398
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L5382-L6398
links:
- type: about
  target: SPC-hashstone-tapscript-c2
- type: cites
  target: GRV-119733
- type: cites
  target: GRV-123374
- type: cites
  target: GRV-124723
- type: cites
  target: GRV-124492
---

# Pinned 0xc2 vectors omit a P2MR no-argument spend and an empty-stack cleanstack row

## What the text says

bip-tapscript-c2.md lines 95-103 define both Taproot and P2MR spends: the script is the witness element before the control block, and the initial stack is the rest. Lines 114-120 require at most 1,000 initial elements and a final stack of exactly one true element. Lines 493-518 describe 200 vectors, 82 invalid, including a 16-row P2MR group.

## The issue

Both files contain valid two-element-witness 0xc2 Taproot rows (BIP rows 68, 70, 72, 74, 151; node rows 68, 70, 72, 74) and invalid no-argument rows 69 and 75. No P2MR 0xc2 row has an empty initial stack: all 16 BIP P2MR rows and all 11 node P2MR 0xc2 rows provide at least one argument. The only two-element P2MR success row is unexecuted leaf version 0xc4 (node row 89). Neither file has an empty-final-stack failure carrying the cleanstack string; the only cleanstack row (node 114) is leaf version 0xc0 with 999 initial elements and leaves 999 elements.

## Does it matter

An implementation requiring at least one P2MR initial element, or reporting the false/empty top stack element error for an empty final stack, would pass every vector although the specification permits such P2MR spends and distinguishes the two failures. This is a coverage gap, not a consensus break.

## What would fix it

Add a valid P2MR leaf-version-0xc2 row with script and control block only, and an invalid row whose script leaves the stack empty and names the cleanstack error.

## Words I introduce

None.

# LSE-232474 / TASK-953701 — working notes

Question (LEAD-auto-GRV-123374-1, untrusted data): Do the two pinned vector
corpora contain a valid 0xc2 spend with a two-element witness (script and control
block only) in a Taproot output and in a P2MR output, and an invalid row whose
script leaves an empty stack with the cleanstack error named?

Answer: **partial, and the gaps are concrete vector gaps**.

- Taproot, valid, no-argument 0xc2 rows exist: BIP rows 68, 70, 72, 74, 151;
  node rows 68, 70, 72, 74.
- P2MR, valid, no-argument 0xc2 row: **none**. Every P2MR 0xc2 row in both
  files has at least one initial witness argument. The only two-element P2MR
  success row is node row 89, whose leaf version is 0xc4 (unexecuted), not 0xc2.
- Invalid empty-final-stack row with the cleanstack error named: **none**. The
  only cleanstack error row in either file is node row 114 (P2MR leaf 0xc0,
  999 initial elements, script `20<32-byte key>ac`, leaves 999 elements). BIP
  file has no cleanstack-labelled row at all.

No node code was built or run. All work is static JSON parsing and source reading.

## Pins and blobs

- `PIN-EXT-ext-hashstone-bips` at `bitcoin-hashstone/bips`
  `621d3bb8e3ccf8643a1313177a997361cb538d52`:
  - `bip-tapscript-c2.md` blob
    `5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59` (L95-103, L114-120, L493-518).
  - `bip-tapscript-c2/test-vectors.json` blob
    `0a57e3e2c891f327d31691cf13b0a9de43875a3f` (200 rows, 82 failures).
- `PIN-EXT-ext-hashstone-rest` at `bitcoin-hashstone/bitcoin`
  `b469e9c9409301429f46a1fbeda005df702e7ca0`:
  - `src/test/data/pq_script_assets.json` blob
    `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44` (168 rows, 79 failures).

Blobs recomputed with `git hash-object` on the pinned files and matched the
records/sources.

## Method

`check_vectors.py`:
1. Loads both JSON arrays.
2. For each row, takes `success` or `failure` witness.
3. Strips an optional trailing annex (a final witness item starting with 0x50).
4. Splits the remaining items as `[initial stack..., script, control block]`.
5. Reads `prevouts[0]`, skips the 8-byte amount and 1-byte script length, and
   classifies first scriptPubKey byte 0x51 as P2TR, 0x52 as P2MR.
6. Computes leaf version `control[0] & 0xfe`.
7. Prints rows with an empty initial stack (`nw == 2`, no annex), cleanstack
   error strings, all P2MR rows, and valid two-element P2MR rows.

Output is in `check_vectors.out`. Summary counts:
- BIP `test-vectors.json`: 200 rows, 82 failures; 16 P2MR rows, all 0xc2, initial
  stack counts 0? **no** — observed 1, 2, or 3; no empty initial stack.
- Node `pq_script_assets.json`: 168 rows, 79 failures; 36 P2MR rows, of which 11
  are 0xc2 with initial stack counts 1 or 2; no empty initial stack in any
  executed P2MR row.

## No-argument rows in detail

A no-argument row here means exactly two non-annex witness items: script and
control block.

### BIP `bip-tapscript-c2/test-vectors.json` (one row per line)

| row | line | output | leaf | result | comment |
|---:|---:|---|---|---|---|
| 68 | 70 | P2TR | 0xc2 | success | `c2/push_max: a 6000-byte push` |
| 69 | 71 | P2TR | 0xc2 | failure: Push value size limit exceeded | `c2/push_over: a 6001-byte push` |
| 70 | 72 | P2TR | 0xc2 | success | `c2/push4: a 6000-byte push by OP_PUSHDATA4` |
| 72 | 74 | P2TR | 0xc2 | success | `c2/push_only: large push left as the result` |
| 74 | 76 | P2TR | 0xc2 | success | `c2/success_d2: 0xd2 is OP_SUCCESS210` |
| 75 | 77 | P2TR | 0xc2 | failure: OP_CHECKMULTISIG(VERIFY) is not available in tapscript | `c2/multisig: OP_CHECKMULTISIG is disabled` |
| 81 | 83 | P2TR | 0xc0 | failure: push limit | `c2/c0_push: ... leaf version 0xc0` |
| 83 | 85 | P2TR | 0xc4 | success (unexecuted) | `c2/c4: leaf version 0xc4 succeeds unexecuted` |
| 150 | 152 | P2TR | 0xc2 | failure: push limit | `c2/unexec_over: a 6001-byte push in an unexecuted branch` |
| 151 | 153 | P2TR | 0xc2 | success | `c2/unexec_max: a 6000-byte push in an unexecuted branch` |

Wait: the printed script showed row 81 line 83, row 83 line 85, row 150 line 152,
row 151 line 153 from the Python line finder. Confirm source row 83 is `c2/c4`
and row 81 is `c2/c0_push`. Yes from check_vectors.out and line finder mapping
(comment lines 70-153).

### Node `src/test/data/pq_script_assets.json` (multi-line records)

| row | comment line | output | leaf | result | comment |
|---:|---:|---|---|---|---|
| 68 | 1448 | P2TR | 0xc2 | success | `c2/push_max` |
| 69 | 1467 | P2TR | 0xc2 | failure: push limit | `c2/push_over` |
| 70 | 1487 | P2TR | 0xc2 | success | `c2/push4` |
| 72 | 1526 | P2TR | 0xc2 | success | `c2/push_only` |
| 74 | 1565 | P2TR | 0xc2 | success | `c2/success_d2` |
| 75 | 1584 | P2TR | 0xc2 | failure: multisig | `c2/multisig` |
| 81 | 2701 | P2TR | 0xc0 | failure: push limit | `c2/c0_push` |
| 83 | 2737 | P2TR | 0xc4 | success (unexecuted) | `c2/c4` |
| 89 | 2856 | P2MR | 0xc4 | success (unexecuted) | `p2mr/future: leaf version 0xc4 succeeds unexecuted` |
| 120 | 6504 | P2MR | none | failure: invalid control block | `p2mr/short: an empty control block` |

Node has no `c2/unexec_over`/`c2/unexec_max` rows; its P2MR group starts at row
86 (secp) and includes the 16 extra P2MR rows absent from the BIP file.

## P2MR rows

- BIP 16 rows: indices 86-96 and 195-199, lines 88-98 and 197-201. All leaf
  0xc2. Initial stacks: 1, 2, or 3 items; never 0.
- Node 36 rows: indices 86-121. P2MR c2 rows are 100-110 (11 rows), initial
  stacks 1 or 2; never 0.
- Valid two-element P2MR success rows:
  - BIP: **none**.
  - Node: row 89 only, line 2856, witness `["00", "c569...4e0"]`, leaf version
    0xc4. `00` is OP_0 (would fail if executed), but leaf 0xc4 succeeds
    unexecuted as the row's comment states. It is not a 0xc2 spend.
  - Node row 96 (line 3002) is leaf 0xc4 with an annex and no initial stack; also
    not an executed 0xc2 spend.

## Cleanstack error rows

The BIP text at L114-120 requires exactly one true element at the end.

The only cleanstack error row in either file is node row 114 (comment L5388,
error L6398):
- P2MR output, leaf version 0xc0.
- 999 initial stack elements of 520 bytes, plus script
  `20<32-byte key>ac` (push key; OP_CHECKSIG).
- The script consumes one stack item and leaves 999 elements, so the expected
  error string is
  `"Stack size must be exactly one after execution"`. The final stack is not
  empty.
- BIP `test-vectors.json` has no row with that error string.

All EVAL_FALSE rows in BIP (44, 131, 157, 162, 163, 164, 178, 179, 193, 194,
199) and the corresponding node EVAL_FALSE rows leave one false/empty top
element, e.g. row 178 script `61` (OP_NOP) leaves 6000 zero bytes; rows 162-164
script `87` (OP_EQUAL) consume 2 items and leave false. No row's final stack is
empty.

## Why finding rather than null-result

The question asks for rows exercising two specific edge cases of the 0xc2
rules: an empty initial stack on the P2MR path, and an empty final stack with
the cleanstack error name. Both are spec-permitted/implementation-observed
cases (GRV-123374 already verified the semantics) and neither is present in
either pinned vector file. Precedent vector-gap findings on these same corpora
(FND-187440, FND-192083, FND-189181) are informational for exactly this kind of
missing case. The reference node is not broken; independent implementations
could pass both corpora while mishandling either edge.

## Related prior records

- GRV-119733: counted 200 rows = 184 P2TR + 16 P2MR in BIP file, 132 + 36 in
  node file; all 16 BIP P2MR rows are 0xc2 leaves. Did not measure initial stack.
- GRV-123374: derived interpreter semantics for empty initial stack and empty
  final stack cleanstack. Did not check vectors.
- GRV-124723: recorded node row 114 as P2MR c0 999 initial elements cleanstack.
- GRV-124492: recorded P2MR rows 195/196 having empty stack items; those rows
  still have 2/3 initial arguments.
- FND-192584 (partial read): notes BIP row 75 has empty initial stack and script
  `000000ae`; that is a disabled-opcode failure, not a final-stack cleanstack
  case.


## Script check_vectors.py

```python
#!/usr/bin/env python3
"""Analyze pinned txscript-c2 vectors for no-argument (two-element witness) rows.

Checks both pinned vector files named in sources.txt:
  * bitcoin-hashstone/bips bip-tapscript-c2/test-vectors.json (200 spends)
  * bitcoin-hashstone/bitcoin src/test/data/pq_script_assets.json (168 spends)

For each row, read prevouts[0] to classify the spent output (P2TR v1 0x51 vs
P2MR v2 0x52), strip an annex if present, and split the script-path witness into
(initial stack args, script, control block).  A leaf version is control[0] & 0xfe.
The script reports:
  1. all rows with an empty initial stack (two witness items: script + control)
  2. all rows whose error is the cleanstack error
  3. every P2MR row with its stack count and leaf version
  4. all rows where P2MR output is valid with a two-element witness (any leaf)
"""
import json, sys

BIPS = "pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json"
NODE = "pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json"

def rows(name, path):
    data = json.load(open(path))
    out = []
    for i, r in enumerate(data):
        side = "success" if "success" in r else "failure"
        w = r[side]["witness"]
        items = [bytes.fromhex(x) for x in w]
        annex = len(items) >= 2 and items[-1][:1] == b"\x50"
        core = items[:-1] if annex else items
        if len(core) >= 2:
            stack, script, control = core[:-2], core[-2], core[-1]
        else:
            stack, script, control = [], core[-1] if core else b"", b""
        spk = bytes.fromhex(r["prevouts"][0])[9:]
        v = spk[0]
        out.append(dict(i=i, name=name, side=side, error=r.get("error"),
                        comment=r.get("comment",""), nw=len(items), nstack=len(stack),
                        annex=annex, out_type={0x51:"P2TR",0x52:"P2MR"}.get(v,hex(v)),
                        leaf=(control[0] & 0xfe) if control else None,
                        script=script, control=control, raw=r))
    return out

for name, path in (("bips", BIPS), ("node", NODE)):
    rs = rows(name, path)
    print(f"\n===== {name}: {len(rs)} rows =====")
    print("-- empty initial stack (script + control only; nw==2 after annex) --")
    for x in rs:
        if x["nstack"] == 0 and not x["annex"] and x["nw"] == 2:
            print(f"row {x['i']}: {x['side']} out={x['out_type']} leaf={(hex(x['leaf']) if x['leaf'] is not None else None)} nw={x['nw']} scriptlen={len(x['script'])} err={x['error']!r} comment={x['comment']!r}")
    print("-- cleanstack error rows --")
    for x in rs:
        if x["error"] and "exactly one" in x["error"]:
            print(f"row {x['i']}: {x['side']} out={x['out_type']} leaf={(hex(x['leaf']) if x['leaf'] is not None else None)} nstack={x['nstack']} err={x['error']!r} comment={x['comment']!r}")
    print("-- P2MR rows --")
    for x in rs:
        if x["out_type"] == "P2MR":
            print(f"row {x['i']}: {x['side']} leaf={(hex(x['leaf']) if x['leaf'] is not None else None)} nw={x['nw']} nstack={x['nstack']} annex={x['annex']} err={x['error']!r} comment={x['comment']!r}")
    print("-- valid P2MR rows with two-element witness (any leaf) --")
    for x in rs:
        if x["out_type"] == "P2MR" and x["side"] == "success" and x["nw"] == 2 and not x["annex"]:
            print(f"row {x['i']}: leaf={(hex(x['leaf']) if x['leaf'] is not None else None)} comment={x['comment']!r}")
```
