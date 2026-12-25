---
id: FND-193148
type: finding
title: No test or benchmark times repeated OP_EQUALVERIFY on two distinct 6,000-byte items
summary: The cited tree's only 0xc2 benchmark has no equality opcode, its committed vectors and functional leaves compare no two separate 6,000-byte items, and its large-item unit test reaches such compares only in an untimed random loop. The two-bytes-per-compare worst case is untested and untimed.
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
task: TASK-950174
lease: LSE-225341
finding_type: vector-gap
claim: At bitcoin-hashstone/bitcoin b469e9c94093 (PR 7), no test or benchmark exercises repeated OP_EQUALVERIFY on two separately stored, equal 6,000-byte witness items, and none measures validation time for that comparison. The only 0xc2 benchmark has no equality opcode; PR 7's fixed vectors and functional leaves compare no two separate large items; the large-item unit test reaches such comparisons only in its untimed random_scripts loop.
targets:
- COD-hashstone-pr7-shared-stack
- SPC-hashstone-tapscript-c2
claimed_severity: informational
assumptions:
- Test or benchmark means a committed test or benchmark in the pinned PR 7 Bitcoin tree; the separate pinned bips test-vectors.json is compared only to show what PR 7 omits.
- Two distinct 6,000-byte witness items means two separately stored witness elements with equal bytes, not one item copied by an opcode.
- Repeated OP_EQUALVERIFY means a script loop such as OP_2DUP OP_EQUALVERIFY (two script bytes per 6,000-byte comparison) run many times, not a single comparison.
- The src/bench framework is the only mechanism measuring validation latency; functional and unit tests assert results or weight, not elapsed time.
- The pinned files were read statically; no contributor code was compiled or executed.
evidence: 'Blob hashes (git hash-object at the pinned commits): bip-tapscript-c2.md 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59; bip-tapscript-c2/test-vectors.json 0a57e3e2c891f327d31691cf13b0a9de43875a3f; src/bench/verify_script 8afa79841bbbee59b591ac992f548c1df090f091; test/functional/feature_tapscript_c2.py 7663202485a39eaaca42a053ce382aa869c32def; test/functional/feature_p2mr.py c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0; test/functional/feature_p521_tapscript.py 1c7121fdd89c2baf8be839a70de4957ffcd21a39; test/functional/feature_taproot.py b41792a60133fc4e964afec5553de601e759f343; src/test/data/pq_script_assets.json bbd10b27dfb115ee1d99ebb7a78e48ca36281e44; src/test/pq_script_assets_tests be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c; src/test/large_stack_item_tests 4f3797fbca5c7a3d8903924486b6bd93447bdbe3; src/script/interpreter 49112ff94aa1f95e4c4afdda35a0b3d1d7162330. Read src/bench/verify_script 134-164: VerifyScriptLargeItem builds 100 rounds of OP_DUP <hash> OP_DROP plus OP_IFDUP, then OP_DROP
  OP_1 (lines 137-144), with one witness item of MAX_TAPSCRIPT_C2_ELEMENT_SIZE zero bytes (line 150); no OP_EQUAL or OP_EQUALVERIFY appears, and bench.unit runs VerifyScript (lines 151-157). grep over src/bench found no other TAPSCRIPT_C2, MAX_TAPSCRIPT_C2_ELEMENT_SIZE, or OP_IFDUP use; other OP_EQUAL bench hits are small output scripts. Read test/functional/feature_tapscript_c2.py 282-302: equality leaves are hash (600-byte item hashed then compared with OP_SHA256 to a 32-byte digest), size (OP_SIZE result compared with LARGE), dup (OP_DUP OP_EQUAL, a copy of one item), and push_max (OP_SIZE result compared with MAX_ELEMENT); none has two separate large elements. budget() at lines 228-230 computes 50 plus serialized witness size for the sigops budget, not elapsed time; no chrono, timing, or benchmark call occurs in the file. Read feature_p2mr.py 305-317: c2_drop tests one 6,000-byte item with OP_DROP OP_1; feature_p521_tapscript.py and feature_taproot.py have no 0xc2 large-pair equality
  leaves or timing. Read src/test/data/pq_script_assets.json (168 entries) with scan_coverage.py, which parses every success/failure witness stack and disassembles the tapscript leaf: equality opcodes occur in exactly five entries, lines 998-1016 (c2/hash: 600-byte item vs 32-byte SHA256), 1018-1036 (c2/size: 600-byte item size vs small integer), 1211-1229 (c2/dup: one 600-byte item duplicated), 1380-1398 (c2/dup: one 6,000-byte item duplicated), and 1441-1458 (c2/push_max: 6,000-byte push checked by OP_SIZE against an integer). No entry has two separately stored 6,000-byte items with equality. src/test/pq_script_assets_tests 75-118 runs each entry through Verify with flag combinations and checks return/error only, with no clock. Read src/test/large_stack_item_tests: Compare lines 100-116 appends OP_SIZE and OP_SHA256 checks whose OP_EQUALVERIFY operands are a small size or 32-byte hash, never two large items; repeated_hashes lines 122-158 builds two distinct 6,000-byte items but only hashes
  them; truth_values copies one item; random_scripts lines 162-206 includes OP_EQUAL, OP_EQUALVERIFY, and size 6000 independently in 3,000 random scripts, compares VerifyScript with EvalScript, and never times anything (no chrono or clock call in the file). For comparison, bip-tapscript-c2/test-vectors.json lines 163-168 has c2/equal and c2/equalverify entries with two separate equal 6,000-byte witness items, but its script is a single OP_EQUAL or OP_EQUALVERIFY (not repeated), it is not in PR 7''s pq_script_assets.json, and no vector file records validation time. Saved scan output in scan_coverage.out.'
finder_confidence: 0.94
prior_art: FND-192584 is a related 0xc2 vector/test gap on pairing a 6,001-byte item with OP_CHECKMULTISIG(VERIFY), but it does not address large-item equality timing. FND-190063 established that PR 7's pq_script_assets.json and feature_tapscript_c2.py compare no two separately stored elements above 520 bytes and that only the randomized test reaches that branch; it did not examine benchmarks, repeated OP_EQUALVERIFY, or validation time. GRV-120030 established that VerifyScriptLargeItem has no OP_EQUAL and that the unit tests cover OP_EQUAL only for correctness, but its own limitations note that functional tests were not searched for timing harnesses, and it did not address the repeated two-script-bytes-per-compare loop. GRV-120675 established the ~12 GB/block distinct-equal bound and asked this follow-up. This check covers the full PR 7 test and benchmark corpus, including functional leaves, fixed vectors, and the random unit test, and finds no timed repeated comparison.
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 139-140
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L139-L140
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 257-274
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L257-L274
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 401-404
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L401-L404
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 537-552
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L537-L552
- pin: PIN-EXT-ext-hashstone-rest
  path: src/bench/verify_script.cpp
  blob: 8afa79841bbbee59b591ac992f548c1df090f091
  lines: 134-164
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/bench/verify_script.cpp#L134-L164
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 228-230
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L228-L230
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 282-302
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L282-L302
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 305-317
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L305-L317
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 998-1016
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L998-L1016
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 1018-1036
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1018-L1036
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 1211-1229
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1211-L1229
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 1380-1398
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1380-L1398
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 1441-1458
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1441-L1458
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/pq_script_assets_tests.cpp
  blob: be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c
  lines: 75-118
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L75-L118
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/large_stack_item_tests.cpp
  blob: 4f3797fbca5c7a3d8903924486b6bd93447bdbe3
  lines: 100-116
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/large_stack_item_tests.cpp#L100-L116
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/large_stack_item_tests.cpp
  blob: 4f3797fbca5c7a3d8903924486b6bd93447bdbe3
  lines: 122-158
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/large_stack_item_tests.cpp#L122-L158
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/large_stack_item_tests.cpp
  blob: 4f3797fbca5c7a3d8903924486b6bd93447bdbe3
  lines: 162-206
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/large_stack_item_tests.cpp#L162-L206
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 163-168
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L163-L168
links:
- type: about
  target: COD-hashstone-pr7-shared-stack
- type: cites
  target: FND-192584
- type: cites
  target: FND-190063
- type: cites
  target: GRV-120030
- type: cites
  target: GRV-120675
---

# No test or benchmark times repeated OP_EQUALVERIFY on two distinct 6,000-byte items

## What the text says

bip-tapscript-c2.md lines 139-140 say OP_EQUAL and OP_EQUALVERIFY compare elements up to 6,000 bytes. Lines 401-404 say equal elements that are not copies compare every byte, up to about 14 GB in a block; lines 269-270 recommend a vectorized comparison. The timing table at lines 537-552 has no OP_EQUAL row. src/bench/verify_script, lines 134-164, times a hashing script with no equality opcode.

## The issue

The cited Bitcoin tree contains no test or benchmark that repeats OP_EQUALVERIFY on two separately stored, equal 6,000-byte witness items and measures validation time. Functional equality leaves compare a hash result, a size value, or a copy (test/functional/feature_tapscript_c2.py lines 282-302); fixed vectors compare no two separate large items; the large-item unit test reaches such comparisons only in its untimed random loop (src/test/large_stack_item_tests lines 162-206).

## Does it matter

The expensive path is an implementation assumption, not a consensus rule (bip-tapscript-c2.md lines 259-274). Without a fixed timing regression, a change that loses the copy identity shortcut or vectorized comparison could pass every test while making the two-script-bytes-per-compare script a multi-second block.

## What would fix it

Add a benchmark in src/bench/verify_script with two separately stored, equal 6,000-byte witness items and a script repeating OP_2DUP OP_EQUALVERIFY, two script bytes per comparison, up to the block weight limit; report validation time and bytes compared. Add a fixed test executing the same loop and asserting its result.

## Words I introduce

Separately stored: two witness elements with their own byte arrays, not one element copied by an opcode. Copy identity shortcut: the equality fast path that answers true when two stack items share one underlying data object. Large-pair comparison: OP_EQUAL or OP_EQUALVERIFY on two separately stored bytes objects larger than 520 bytes.

# LSE-225341 working report

## Lead

`LEAD-auto-GRV-120675-2` (follow-up of `GRV-120675`, TASK-950174, baseline R4)

Question: Does the pinned PR 7 tree contain a test or benchmark exercising repeated
`OP_EQUALVERIFY` on two distinct 6,000-byte witness items, measuring validation time
against the 2-script-bytes-per-compare bound?

## Outcome

Finding, `vector-gap`, informational. The pinned PR 7 tree has no test or benchmark
that repeats `OP_EQUALVERIFY` on two separately stored, equal 6,000-byte witness items
and measures validation time for that comparison.

The two already-adjacent records do not answer this exact question together as a
single record:

- `FND-190063` reports that PR 7's `pq_script_assets.json` and
  `feature_tapscript_c2.py` compare no two separate elements above 520 bytes, and that
  only the randomized `random_scripts` loop reaches the byte-comparison branch. It does
  not inspect benchmarks, repeated `OP_EQUALVERIFY`, or validation timing.
- `GRV-120030` reports that `VerifyScriptLargeItem` contains no `OP_EQUAL` and times
  neither truthy `OP_IFDUP` nor `OP_EQUAL` on non-shared large items; its limitations
  say functional tests and fuzz targets were not searched for timing harnesses. It does
  not inspect the repeated `OP_2DUP OP_EQUALVERIFY` loop or the 2-script-bytes
  accounting.
- `FND-192584` is a different 0xc2 vector gap (6,001-byte item paired with
  `OP_CHECKMULTISIG(VERIFY)`), not large-item equality timing.

## Pinned facts checked

Blob hashes were recomputed with `git hash-object` on the pinned files.

### Specification

`bip-tapscript-c2.md` (blob `5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59`):

- lines 139-140: `OP_EQUAL` and `OP_EQUALVERIFY` compare elements up to 6,000 bytes.
- lines 257-274: implementation assumption; copied elements are shared, each result is
  computed once, and separate elements are compared with a vectorized comparison rather
  than byte by byte. It is not a consensus rule.
- lines 401-404: `OP_EQUAL` on two equal elements that are not copies compares every
  byte, up to about 14 GB in a block, taking a fraction of a second with a vectorized
  comparison and several seconds with a byte-by-byte one.
- lines 537-552: timing table for large-item scripts; rows cover hash opcodes,
  `OP_VERIFY`, `OP_IFDUP` on zeros, and `OP_3DUP`; no `OP_EQUAL` row.

### Benchmarks

`src/bench/verify_script` (C++ source) (blob `8afa79841bbbee59b591ac992f548c1df090f091`),
lines 134-164:

- `VerifyScriptLargeItem` builds 100 rounds of
  `OP_DUP <hash> OP_DROP` followed by `OP_IFDUP`, then `OP_DROP OP_1`
  (lines 137-144).
- Its witness has one item of `MAX_TAPSCRIPT_C2_ELEMENT_SIZE` zero bytes, the script,
  and the control block (lines 149-150).
- There is no `OP_EQUAL` or `OP_EQUALVERIFY` anywhere in the script. The benchmark times
  `VerifyScript` on that hashing script (lines 151-157).
- A search over `src/bench` found no other use of `TAPSCRIPT_C2`,
  `MAX_TAPSCRIPT_C2_ELEMENT_SIZE`, or `OP_IFDUP`. Other `OP_EQUAL` hits in `src/bench`
  are small-integer output scripts in unrelated benchmarks.

### Functional tests

`test/functional/feature_tapscript_c2.py` (blob
`7663202485a39eaaca42a053ce382aa869c32def`):

- lines 228-230: `budget()` is `50 + serialized witness size`, used for the sigops
  validation-weight budget; it is not elapsed validation time.
- lines 282-302: equality leaves are:
  - `hash`: `OP_SHA256` of `big`, then `OP_EQUAL` against the 32-byte digest;
  - `size`: `OP_SIZE` result compared with `LARGE` (600);
  - `dup`: `OP_DUP OP_EQUAL`, a copy of one item (identity shortcut);
  - `push_max`: `OP_SIZE` result compared with `MAX_ELEMENT` (6000).
- None compares two separately stored large items. The file has no chrono, benchmark,
  or elapsed-time call.

`test/functional/feature_p2mr.py` (blob
`c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0`), lines 305-317: the 0xc2 large-item leaf
`c2_drop` is `OP_DROP OP_1` tested with one 6,000-byte item; no equality, no timing.

`test/functional/feature_p521_tapscript.py` (blob
`1c7121fdd89c2baf8be839a70de4957ffcd21a39`) and
`test/functional/feature_taproot.py` (blob
`b41792a60133fc4e964afec5553de601e759f343`): no 0xc2 repeated large-pair equality leaf
and no timing measurement. Repeated checks in these files are signature checks, not
`OP_EQUALVERIFY` on large items.

### Committed PR 7 vectors

`src/test/data/pq_script_assets.json` (blob
`bbd10b27dfb115ee1d99ebb7a78e48ca36281e44`), 168 entries.

`scan_coverage.py` parses every `success` and `failure` witness stack
and disassembles the leaf script (including PUSHDATA lengths). Output saved in
`scan_coverage.out`.

Equality opcodes occur in exactly five entries:

| lines | comment | equality operands |
| --- | --- | --- |
| 998-1016 | `c2/hash: hash with a 600-byte element` | 600-byte item vs 32-byte SHA256 digest |
| 1018-1036 | `c2/size: size with a 600-byte element` | `OP_SIZE` value vs small integer |
| 1211-1229 | `c2/dup: dup with a 600-byte element` | one 600-byte item duplicated |
| 1380-1398 | `c2/dup: dup of a 6000-byte element` | one 6,000-byte item duplicated |
| 1441-1458 | `c2/push_max: a 6000-byte push` | `OP_SIZE` value vs small integer |

No entry has two separately stored 6,000-byte items with equality. There are no
`c2/equal` or `c2/equalverify` entries in this PR 7 file.

`src/test/pq_script_assets_tests` (C++ source) (blob
`be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c`), lines 75-118: runs each JSON entry
through `Verify` with flag combinations and checks success/error only; no clock.

For contrast, the separate BIP repository file `bip-tapscript-c2/test-vectors.json`
(blob `0a57e3e2c891f327d31691cf13b0a9de43875a3f`), lines 163-168, has `c2/equal` and
`c2/equalverify` entries with two separate equal 6,000-byte witness items. The
`c2/equalverify` script is one `OP_EQUALVERIFY` (not repeated), those entries are not in
PR 7's `pq_script_assets.json`, and no vector records validation time.

### Unit tests

`src/test/large_stack_item_tests` (C++ source) (blob
`4f3797fbca5c7a3d8903924486b6bd93447bdbe3`):

- `Compare`, lines 100-116. For a successful script, the appended check is
  `OP_SIZE <size> OP_EQUALVERIFY OP_SHA256 <hash> OP_EQUALVERIFY` per result item.
  The `OP_EQUALVERIFY` operands are an `OP_SIZE` integer or a 32-byte hash, never two
  large items.
- `repeated_hashes`, lines 122-158, constructs two distinct 6,000-byte items
  (`valtype(size, 1)` and `valtype(size, 2)` at line 126) but only hashes them and
  compares the hashes; it performs no large-pair equality.
- `truth_values`, lines 142-158, copies one item with `OP_IFDUP`/`OP_DUP`.
- `random_scripts`, lines 162-206, includes `OP_EQUAL`, `OP_EQUALVERIFY`, and size 6000
  as independent random choices across 3,000 scripts. This can reach distinct large
  comparisons by chance, but it is a differential correctness loop against `EvalScript`
  and has no timing calls. No chrono/clock call appears in the file.

## What was tried / where verification stopped

- Read the pinned PR 7 benchmark, functional tests, committed vectors, vector runner,
  and large-stack-item unit test; also the specification and BIP vector file.
- Ran a read-only Python scan over the PR 7 and BIP vector JSON, disassembling leaf
  scripts and measuring witness-element sizes.
- Did not compile or run contributor code; all conclusions are from pinned source text
  and the read-only Python scan.
- Verification is static. The presence of a timing harness in generated build output or
  an uncommitted local file is outside the pinned tree and was not checked.

## Files written

- `answer.json`
- `report.md`
- `scan_coverage.py`
- `scan_coverage.out`


## Script scan_coverage.py

```python
#!/usr/bin/env python3
import json, re, pathlib

TREE = pathlib.Path('pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0')
BIPS = pathlib.Path('pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52')

def parse_ops(script: bytes):
    """Yield (offset, opcode, push_data_or_None), decode pushes."""
    i=0
    while i < len(script):
        off=i
        op=script[i]; i+=1
        if 0 <= op <= 75:
            n=op
        elif op == 0x4c:
            if i>=len(script): break
            n=script[i]; i+=1
        elif op == 0x4d:
            if i+2>len(script): break
            n=int.from_bytes(script[i:i+2],'little'); i+=2
        elif op == 0x4e:
            if i+4>len(script): break
            n=int.from_bytes(script[i:i+4],'little'); i+=4
        else:
            yield off,op,None
            continue
        if i+n>len(script):
            yield off,op,None
            break
        yield off,op,script[i:i+n]
        i+=n

from collections import Counter

def scan_vectors(path, label):
    d=json.load(open(path))
    rows=[]
    for idx,e in enumerate(d):
        for kind in ('success','failure'):
            if kind not in e: continue
            stack=[bytes.fromhex(x) for x in e[kind].get('witness',[])]
            if len(stack)<2: continue
            script=stack[-2]
            ops=list(parse_ops(script))
            eq=[(o,op) for o,op,_ in ops if op in (0x87,0x88)]
            wpops=[p for _,op,p in ops if p is not None]
            # witness stack args excluding script and control block
            args=stack[:-2]
            large=[len(a) for a in args if len(a)>520]
            large6000=[len(a) for a in args if len(a)>=6000]
            if eq or len(large6000)>=2:
                rows.append(dict(idx=idx,kind=kind,comment=e.get('comment'),
                    eq=len(eq),eqv=sum(1 for _,op in eq if op==0x88),
                    args=[len(a) for a in args],
                    push_sizes=[len(p) for p in wpops],
                    script_hex=script.hex()))
    print(f'=== {label} entries={len(d)} flagged={len(rows)} ===')
    for r in rows:
        print(f"idx={r['idx']:3} {r['kind']:7} eq={r['eq']} eqv={r['eqv']} args={r['args']} pushes={r['push_sizes']} comment={r['comment']}")
        print(f"    script={r['script_hex']}")
    return d,rows

d,rows=scan_vectors(TREE/'src/test/data/pq_script_assets.json','PR7 pq_script_assets.json')
# Entries with >=2 6000-byte stack args
for idx,e in enumerate(d):
    for kind in ('success','failure'):
        if kind not in e: continue
        stack=[bytes.fromhex(x) for x in e[kind].get('witness',[])]
        if len(stack)<2: continue
        args=stack[:-2]
        if sum(1 for a in args if len(a)>=6000)>=2:
            print('TWO_LARGE', idx, kind, e.get('comment'), [len(a) for a in args], stack[-2].hex())

if (BIPS/'bip-tapscript-c2/test-vectors.json').exists():
    scan_vectors(BIPS/'bip-tapscript-c2/test-vectors.json','BIP repo test-vectors.json')
```
