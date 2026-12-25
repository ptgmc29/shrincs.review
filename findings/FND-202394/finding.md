---
id: FND-202394
type: finding
title: 0xc2 CHECKSIGVERIFY has no 49-byte unknown-key or 0-byte empty-key vector
summary: No pinned 0xc2 vector, functional test or fuzz target pairs a 49-byte unknown-key or 0-byte empty-key push with OP_CHECKSIGVERIFY; every VERIFY fixture uses 32-, 33-, 48- or 66-byte keys, and empty signatures under VERIFY are tested only with 48-byte SHRINCS keys.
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
task: TASK-957108
lease: LSE-237209
finding_type: vector-gap
claim: In the pinned hashstone 0xc2 test data, no vector, functional test or fuzz target executes OP_CHECKSIGVERIFY with a 49-byte unknown-type key or a 0-byte empty key, so the rejection of an unknown key with an empty signature and of an empty key under VERIFY is not pinned by any fixture. The specification requires an unknown non-zero key type to be unsatisfied only for an empty signature and satisfied otherwise, and an empty key to fail immediately.
targets:
- COD-hashstone-pr6-shared-vectors
- SPC-hashstone-tapscript-c2
claimed_severity: informational
assumptions:
- 'A 0xc2 leaf is identified by control byte leaf-version bits: control[0] & 0xfe == 0xc2, including parity variants c2 and c3.'
- Only files listed in sources.txt are treated as pinned; src/test/data/script_tests.json was read at the same commit (blob 0b378376) as corroboration but is not listed in sources.txt.
- The error field in the BIP test vectors is the Bitcoin Core rejection reason, not a requirement of the BIP text (bip-tapscript-c2.md lines 498-504).
evidence: 'Blob hashes checked with git hash-object: interpreter.cpp 49112ff9; script_error.cpp ccb6010a; pq_script_assets.json bbd10b27; pq_script_assets_tests.cpp be665dc9; feature_tapscript_c2.py 76632024; script_assets.py 7b5e89f5; script_tests.cpp c5e716ea; fuzz/script.cpp 51bfc94d; fuzz/script_flags.cpp 1fcdfc0d; fuzz/script_interpreter.cpp 61e3dded; large_stack_item_tests.cpp 4f3797fb; bip-tapscript-c2.md 5d3b3e86; bip-tapscript-c2/test-vectors.json 0a57e3e2. Script census2.py (output census2.out) decoded every witness row (strips 0x50 annex, requires control[0]&0xfe==0xc2) and every script push in both test-vector JSON files. pq_script_assets.json: 168 rows, 136 c2 leaves; push-key counts (key bytes: CHECKSIG/VERIFY/ADD) 0: 2/0/0; 32: 2/1/2; 48: 37/2/5; 49: 3/0/1; 66: 41/2/5; stack-supplied: 9/314/1. Rows 26-31 lines 548-667 are the 49-byte unknown and 0-byte empty keys, all CHECKSIG or CHECKSIGADD; rows 41-42 lines 878-918 are c2/verify with a 48-byte key; rows 37-40 lines 780-870
  are drain leaves whose stack key is 33 bytes; the 314 stack VERIFYs are those drain leaves plus 66-byte P-521 leaves. BIP test-vectors.json: 200 rows, 193 c2 leaves; counts 0: 2/0/0; 32: 9/1/2; 48: 50/2/12; 49: 3/0/1; 66: 42/2/12; stack: 9/314/1; lines 28-33 hold the 49-byte/empty-key rows (CHECKSIG/CHECKSIGADD), lines 43-44 hold c2/verify with a 48-byte key. feature_tapscript_c2.py lines 240-280: unknown is 49 bytes (L243), key33 is 33 bytes (L244); verify is [a.pk, OP_CHECKSIGVERIFY, OP_1] with 48-byte a.pk (L268); hybrid uses 32-byte xpk and 48-byte a.pk (L271); unknown/unknown_false/unknown_relay use CHECKSIG (L272/275/277); unknownadd uses CHECKSIGADD (L278); empty_key uses CHECKSIG (L280); drain uses key33 under VERIFY (L255). Attempts L384-391 test unknown/empty only under CHECKSIG/CHECKSIGADD; L425-427 test verify with the 48-byte key; attempt L192-200 asserts the exact submitblock error. script_tests.cpp has no TAPSCRIPT_C2 token; CHECKSIGVERIFY appears only in the error-name
  table (L71); auto control blocks use TAPROOT_LEAF_TAPSCRIPT at L948-950; 0xc2 appears only in compute_tapleaf hash equality at L1729. Fuzz: script_flags.cpp L27-78 calls VerifyScript at L62/L74 with assertions only ret==(serror==OK) at L63/L75 and flag monotonicity at L77; no fixed c2 vector or expected error. script.cpp L108-126 calls CountWitnessSigOps only. script_interpreter.cpp L31/L39 use SigVersion::BASE/WITNESS_V0 only. large_stack_item_tests.cpp L25-115 compares VerifyScript on a 0xc2 leaf with EvalScript using the same EvalChecksigTapscript; random_scripts L162-206 includes size 0 and OP_CHECKSIGVERIFY but SIZES L173 has no 49, and it has no expected-error oracle. Expected behaviour from bip-tapscript-c2.md L179-202 and interpreter.cpp L368-424/L1171-1193: 0-byte key fails at L398-399 with SCRIPT_ERR_TAPSCRIPT_EMPTY_PUBKEY; 49-byte key + empty sig sets success=false at L381 and returns true, so VERIFY sets SCRIPT_ERR_CHECKSIGVERIFY at L1191; 49-byte key + non-empty sig charges
  50 and returns satisfied via unknown branch L412-421. Supplementary: src/test/data/script_tests.json at the same pin (blob 0b378376, not in sources.txt) has 1346 rows and none mentions TAPSCRIPT_C2 or P2MR. No node or contributor code was built or run. Wrong implementations this catalog catches: (a) a verifier that in the OP_CHECKSIGVERIFY path returns satisfied for an unknown 49-byte key with an empty signature instead of unsatisfied; the existing 49-byte empty-signature row c2/unknown_false is OP_CHECKSIG followed by OP_NOT, so a CHECKSIG-correct, VERIFY-buggy implementation passes it; (b) a verifier whose VERIFY path skips the empty-key guard or treats 0 bytes as unknown; both existing empty-key rows use OP_CHECKSIG; (c) a verifier whose VERIFY path rejects a non-empty signature with a 49-byte unknown key; existing positive 49-byte rows use CHECKSIG and CHECKSIGADD only. Existing c2/verify rows (48-byte SHRINCS) catch only generic VERIFY handling for that key type, and drain rows exercise
  a 33-byte stack key under VERIFY only for budget/success; none reaches 49-byte or 0-byte dispatch under VERIFY.'
finder_confidence: 0.97
prior_art: 'GRV-120746 parsed pq_script_assets.json and found its two empty-key vectors (lines 634-667) use OP_CHECKSIG only, with no empty key under VERIFY or ADD; it left the functional test, 49-byte unknown key, script_tests, fuzz target and BIP vectors open, and its second follow-up asks whether feature_tapscript_c2.py has empty-key cases for the other opcodes. This check answers that follow-up and adds the 49-byte key: feature_tapscript_c2.py has only leaf empty_key ([empty] OP_CHECKSIG, L280) and attempts L390-391; VERIFY is leaf verify ([48-byte key] OP_CHECKSIGVERIFY OP_1, L268) with attempts L426-427 and drain leaves using key33 (33 bytes, L244-255). GRV-119855 established that feature_tapscript_c2.py has no non-empty invalid signature under OP_CHECKSIGVERIFY for a 48-byte key and noted drain VERIFY uses key33; it did not count 49-byte or 0-byte keys. GRV-130860 showed the interop runs execute no 0xc2 leaf and its PR7 fixture table has none for length 0 or 49 under CHECKSIGVERIFY,
  but did not examine feature_tapscript_c2.py, script_tests, the fuzz targets or the BIP test-vectors. GRV-122067 modelled empty-key ordering across all three opcodes and recorded vector coverage only under CHECKSIG (citing GRV-120746); it made no functional/fuzz coverage claim. New here: exact census of both JSON corpora for key lengths 0 and 49 under VERIFY, plus feature_tapscript_c2.py, script_tests.cpp and the three fuzz targets; this also covers the empty-signature unknown-key CHECKSIGVERIFY path.'
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 172-223
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L172-L223
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 491-520
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L491-L520
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 28-33
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L28-L33
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 39-44
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L39-L44
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 368-424
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L368-L424
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1171-1193
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1171-L1193
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1906-1928
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1906-L1928
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/script_error.cpp
  blob: ccb6010a032cfc3b628d8ee3006440aa6297dcc0
  lines: 24-25
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script_error.cpp#L24-L25
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/script_error.cpp
  blob: ccb6010a032cfc3b628d8ee3006440aa6297dcc0
  lines: 80-81
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script_error.cpp#L80-L81
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/script_error.cpp
  blob: ccb6010a032cfc3b628d8ee3006440aa6297dcc0
  lines: 120-127
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script_error.cpp#L120-L127
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 548-667
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L548-L667
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 780-918
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L780-L918
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/pq_script_assets_tests.cpp
  blob: be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c
  lines: 94-112
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L94-L112
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 192-200
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L192-L200
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 240-280
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L240-L280
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 384-391
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L384-L391
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 425-427
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L425-L427
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/test_framework/script_assets.py
  blob: 7b5e89f587166e6d18f88e87361232c4c09f8173
  lines: 16-21
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/test_framework/script_assets.py#L16-L21
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/script_tests.cpp
  blob: c5e716eabb322c20ac170a89c7de72d31771cde7
  lines: '71'
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/script_tests.cpp#L71
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/script_tests.cpp
  blob: c5e716eabb322c20ac170a89c7de72d31771cde7
  lines: 948-950
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/script_tests.cpp#L948-L950
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/script_tests.cpp
  blob: c5e716eabb322c20ac170a89c7de72d31771cde7
  lines: 1722-1730
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/script_tests.cpp#L1722-L1730
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/fuzz/script_flags.cpp
  blob: 1fcdfc0d34a814581c0d49e1ea99a4f4c874c0e3
  lines: 27-78
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/fuzz/script_flags.cpp#L27-L78
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/fuzz/script.cpp
  blob: 51bfc94dce4e3c87840b2809eb6475ebad8e6598
  lines: 108-126
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/fuzz/script.cpp#L108-L126
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/fuzz/script_interpreter.cpp
  blob: 61e3ddedc964fecc14a6772af2749d6b3fcd7d21
  lines: 19-47
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/fuzz/script_interpreter.cpp#L19-L47
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/large_stack_item_tests.cpp
  blob: 4f3797fbca5c7a3d8903924486b6bd93447bdbe3
  lines: 25-115
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/large_stack_item_tests.cpp#L25-L115
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/large_stack_item_tests.cpp
  blob: 4f3797fbca5c7a3d8903924486b6bd93447bdbe3
  lines: 162-206
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/large_stack_item_tests.cpp#L162-L206
links:
- type: about
  target: COD-hashstone-pr6-shared-vectors
- type: cites
  target: GRV-120746
- type: cites
  target: GRV-119855
- type: cites
  target: GRV-122067
- type: cites
  target: GRV-130860
---

# 0xc2 CHECKSIGVERIFY has no 49-byte unknown-key or 0-byte empty-key vector

## What the text says

The 0xc2 specification says OP_CHECKSIGVERIFY fails the script when the signature check returns unsatisfied, and says the check fails first on an empty public key, returns unsatisfied on an empty signature without examining the key further, and otherwise returns satisfied for an unknown key type of non-zero length (bip-tapscript-c2.md, lines 179-202).

## The issue

No pinned 0xc2 test runs a 49-byte unknown-type key or a 0-byte empty key through OP_CHECKSIGVERIFY. The shared fixture and the BIP test vectors pair both lengths only with OP_CHECKSIG or OP_CHECKSIGADD; VERIFY rows use 32-, 48- or 66-byte keys, the functional test's VERIFY cases use a SHRINCS key or a 33-byte drain key, the script unit test has no 0xc2 execution case, and the generic fuzz target only compares two runs of the same verifier.

## Does it matter

A verifier that mis-handles the unknown-key or empty-key rule only under OP_CHECKSIGVERIFY would pass every existing row: the 49-byte empty-signature row is tested only under OP_CHECKSIG, the empty-key rows only under OP_CHECKSIG, and the VERIFY empty-signature rows only with 48- or 66-byte keys. The exact CHECKSIGVERIFY error is a Core reporting choice, not a specification requirement; rejection is the required outcome.

## What would fix it

Add 0xc2 rows for a 49-byte key under OP_CHECKSIGVERIFY with a non-empty signature (satisfied, continues) and an empty signature (fails, Core reports the CHECKSIGVERIFY error), plus a 0-byte key with empty and non-empty signatures (fails with Empty public key in tapscript), to the shared fixture and BIP test vectors.

## Words I introduce

None.

# Working notes — LSE-237209 / LEAD-auto-GRV-130860-1

## Question

Does any hashstone test run a 0xc2 unknown-type (49-byte) or empty (0-byte) key through
`OP_CHECKSIGVERIFY`, including the empty-signature `CHECKSIGVERIFY` error? Named sources:
`script_tests`, `feature_tapscript_c2.py`, the fuzz target. Also checked the shared fixture
`pq_script_assets.json` and the BIP `test-vectors.json`.

## Answer

**No.** No pinned hashstone vector, functional test or fuzz target pushes a 49-byte unknown
key or a 0-byte empty key directly into `OP_CHECKSIGVERIFY` in a 0xc2 leaf, and no test
executes that combination through a stack-supplied key either. Every `OP_CHECKSIGVERIFY`
fixture uses 32-, 33-, 48- or 66-byte keys. This is a fixture coverage gap (`vector-gap`),
not a present consensus divergence.

## Pins and blobs (checked with `git hash-object`)

Repository pin `PIN-EXT-ext-hashstone-rest` at `b469e9c9409301429f46a1fbeda005df702e7ca0`:

| path | blob |
|---|---|
| `src/script/interpreter.cpp` | `49112ff94aa1f95e4c4afdda35a0b3d1d7162330` |
| `src/script/script_error.cpp` | `ccb6010a032cfc3b628d8ee3006440aa6297dcc0` |
| `src/test/data/pq_script_assets.json` | `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44` |
| `src/test/pq_script_assets_tests.cpp` | `be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c` |
| `src/test/script_tests.cpp` | `c5e716eabb322c20ac170a89c7de72d31771cde7` |
| `src/test/fuzz/script.cpp` | `51bfc94dce4e3c87840b2809eb6475ebad8e6598` |
| `src/test/fuzz/script_flags.cpp` | `1fcdfc0d34a814581c0d49e1ea99a4f4c874c0e3` |
| `src/test/fuzz/script_interpreter.cpp` | `61e3ddedc964fecc14a6772af2749d6b3fcd7d21` |
| `src/test/large_stack_item_tests.cpp` | `4f3797fbca5c7a3d8903924486b6bd93447bdbe3` |
| `test/functional/feature_tapscript_c2.py` | `7663202485a39eaaca42a053ce382aa869c32def` |
| `test/functional/test_framework/script_assets.py` | `7b5e89f587166e6d18f88e87361232c4c09f8173` |

Repository pin `PIN-EXT-ext-hashstone-bips` at `621d3bb8e3ccf8643a1313177a997361cb538d52`:

| path | blob |
|---|---|
| `bip-tapscript-c2.md` | `5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59` |
| `bip-tapscript-c2/test-vectors.json` | `0a57e3e2c891f327d31691cf13b0a9de43875a3f` |

Supplementary, not listed in `sources.txt`: `src/test/data/script_tests.json` in the pin
working tree has blob `0b378376bce1b971650bcbfbdfa1031b16084029`.

Commands run:

```sh
cd pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0
git hash-object src/script/interpreter.cpp src/test/data/pq_script_assets.json ... # as table
cd pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52
git hash-object bip-tapscript-c2.md bip-tapscript-c2/test-vectors.json
python3 census2.py > census2.out
```

`census2.py` decodes every witness row (strips a `0x50` annex, requires control byte
`control[0] & 0xfe == 0xc2`), decodes script pushes (`0x00`, `0x01-0x4b`, `0x4c/4d/4e`), and
tallies the key length pushed immediately before `OP_CHECKSIG`, `OP_CHECKSIGVERIFY` or
`OP_CHECKSIGADD`. Keys supplied from the witness stack are counted separately.

## Required behaviour

`bip-tapscript-c2.md` lines 172-223 (`5d3b3e86`):

- Lines 179-183, opcode table: `OP_CHECKSIGVERIFY` takes `sig pk`; if the signature check
  returns *unsatisfied*, the script fails.
- Lines 190-202, signature check steps:
  1. if `pk` is the empty vector, the script fails;
  2. if `sig` is the empty vector, return *unsatisfied*, nothing charged, `pk` not examined
     further;
  3. decrement sigops budget (50 for any other key size);
  4. if `pk` is of unknown type, return *satisfied*.
- Therefore:
  - 49-byte unknown key + non-empty sig: satisfied; `OP_CHECKSIGVERIFY` continues.
  - 49-byte unknown key + empty sig: unsatisfied (step 2 before step 4); script fails.
  - 0-byte key + either sig: script fails at step 1; `pk` never reaches the unknown-type
    rule.

Core implementation `src/script/interpreter.cpp` (`49112ff9`):

- `EvalChecksigTapscript` L368-424: `success = !sig.empty()` L381; weight block L382-397;
  empty key L398-399 (`SCRIPT_ERR_TAPSCRIPT_EMPTY_PUBKEY`); 32/48/66 branches L400-411;
  unknown branch L412-421 (policy `DISCOURAGE_UPGRADABLE_PUBKEYTYPE` L418-419).
- `EvalChecksig` L431-445 routes both `TAPSCRIPT` and `TAPSCRIPT_C2` there.
- `OP_CHECKSIG`/`OP_CHECKSIGVERIFY` L1171-1193 call `EvalChecksig` at L1182; the VERIFY
  failure branch sets `SCRIPT_ERR_CHECKSIGVERIFY` at L1191.
- `OP_CHECKSIGADD` L1195-1215 calls the same helper at L1209.

Thus for 49-byte key + empty sig, `EvalChecksig` returns true with `success == false`, and
the `OP_CHECKSIGVERIFY` branch at L1191 reports `"Script failed an OP_CHECKSIGVERIFY
operation"` (`src/script/script_error.cpp` L24-25, blob `ccb6010a`). For a 0-byte key, the
error is `SCRIPT_ERR_TAPSCRIPT_EMPTY_PUBKEY` at L398-399, not the VERIFY error.

The exact error string is a Bitcoin Core reporting detail: the BIP table only says the
script fails (`bip-tapscript-c2.md` L182), and L498-504 says the vector `error` field is the
reason an invalid spend fails in Bitcoin Core. The required outcome is rejection.

## Census results

### Shared fixture `src/test/data/pq_script_assets.json` (`bbd10b27`)

168 rows total; 136 rows have a 0xc2 leaf (control byte leaf-version bits `c2`, including
parity variants `c3`). Relevant push-key counts (`census2.out`):

| key bytes | `OP_CHECKSIG` | `OP_CHECKSIGVERIFY` | `OP_CHECKSIGADD` |
|---:|---:|---:|---:|
| 0 | 2 | **0** | 0 |
| 32 | 2 | 1 | 2 |
| 48 | 37 | 2 | 5 |
| 49 | 3 | **0** | 1 |
| 66 | 41 | 2 | 5 |
| stack-supplied | 9 | 314 | 1 |

None of the 314 stack-supplied VERIFY rows uses a 0-byte or 49-byte key. They are the
budget-drain leaves (`key33`, a 33-byte key, plus a final 48-byte SHRINCS key) and the
P-521 reuse/budget leaves (66-byte key). Details:

- Rows 26-31, lines 548-667: `c2/unknown` (49-byte key, CHECKSIG), `c2/unknown_relay`
  (49-byte CHECKSIG), `c2/unknown_false` (49-byte CHECKSIG + NOT with empty sig),
  `c2/unknownadd` (49-byte CHECKSIGADD), `c2/empty_key` two rows (0-byte key, CHECKSIG,
  empty and non-empty sig, error `Empty public key in tapscript`).
- Rows 37-40, lines 780-870: `c2/mix_stateful` and `c2/mix_stateless` drain leaves
  (`OP_2DUP OP_CHECKSIGVERIFY` repeated, then a SHRINCS check); key on stack is 33 bytes.
- Rows 41-42, lines 878-918: `c2/verify` valid and empty signature, 48-byte SHRINCS key.
- Row 22 `c2/under_verify` (script `ad51`): VERIFY with one stack item, stack underflow.
- Rows 142-143: P-521 VERIFY rows, 66-byte key; rows 157-162: P-521 66-byte key.

### BIP `bip-tapscript-c2/test-vectors.json` (`0a57e3e2`)

200 rows total; 193 have a 0xc2 leaf. Relevant push-key counts:

| key bytes | `OP_CHECKSIG` | `OP_CHECKSIGVERIFY` | `OP_CHECKSIGADD` |
|---:|---:|---:|---:|
| 0 | 2 | **0** | 0 |
| 32 | 9 | 1 | 2 |
| 48 | 50 | 2 | 12 |
| 49 | 3 | **0** | 1 |
| 66 | 42 | 2 | 12 |
| stack-supplied | 9 | 314 | 1 |

Lines 28-33: 49-byte `unknown`, `unknown_relay`, `unknown_false`, `unknownadd`, and two
empty-key rows; all CHECKSIG or CHECKSIGADD. Lines 39-42: drain budget rows (33-byte stack
key). Lines 43-44: `c2/verify` valid and empty signature, 48-byte SHRINCS key. Again no
0/49 under VERIFY.

### `test/functional/feature_tapscript_c2.py` (`76632024`)

- Lines 240-280 build the leaves. `unknown = 0x01 || a.pk` (49 bytes) at L243; `key33` (33
  bytes) at L244.
- `drain()` L248-261: `[OP_2DROP] + [OP_2DUP, OP_CHECKSIGVERIFY]*n + [OP_CHECKSIGVERIFY,
  a.pk, OP_CHECKSIG]`; stack uses `key33` and a 48-byte `a.pk`.
- Leaves L265-280: `verify` = `[a.pk, OP_CHECKSIGVERIFY, OP_1]` (48-byte key, L268);
  `hybrid` = `[xpk, OP_CHECKSIGVERIFY, a.pk, OP_CHECKSIG]` (32- and 48-byte keys, L271);
  `unknown` (49-byte, CHECKSIG, L272); `unknown_false` (49-byte, CHECKSIG, L275);
  `unknown_relay` (49-byte, CHECKSIG, L277); `unknownadd` (OP_0, 49-byte key,
  OP_CHECKSIGADD, L278); `empty_key` = `[b"", OP_CHECKSIG]` (L280).
- Attempts: L384-391 test the unknown/empty leaves with CHECKSIG/CHECKSIGADD only; L425-427
  test `verify` valid/empty signature with the 48-byte key; L379 tests `under_verify` stack
  underflow with no key.
- `attempt` L192-200 asserts the exact script error string in `submitblock` (`f"({err})" in
  res`) and writes the row via `dump.add`, so `pq_script_assets_tests.cpp` L94-112 checks the
  same exact error for dumped rows.
- No leaf and no attempt pushes a 49-byte or 0-byte key into VERIFY, and no attempt expects
  VERIFY error for such a key.

### `src/test/script_tests.cpp` (`c5e716ea`)

- No `TAPSCRIPT_C2` token in the file.
- `SCRIPT_ERR_CHECKSIGVERIFY` appears only in the error-name table at L71.
- Auto-generated taproot control blocks use `TAPROOT_LEAF_TAPSCRIPT` (0xc0) at L948-950.
- `0xc2` appears only in `compute_tapleaf` at L1722-1730 (hash equality, no execution).
- There is no fixed 0xc2 leaf execution test.
- Supplementary (not in `sources.txt`): `src/test/data/script_tests.json` at the same pin
  (blob `0b378376`) has zero rows whose flags include `TAPSCRIPT_C2` or `P2MR`.

### Fuzz targets and large-stack tests

- `src/test/fuzz/script_flags.cpp` (`1fcdfc0d`) L27-78: the only pinned fuzz target that calls
  `VerifyScript` with a fuzzed transaction, prevout, witness and flags (L62, L74). It has no
  fixed 0xc2 fixture and no expected-error oracle; assertions at L63 and L75 only check
  `ret == (serror == OK)`, and L77 checks monotonicity under adding/removing fuzz flags.
- `src/test/fuzz/script.cpp` (`51bfc94d`) L108-126: constructs a witness and calls
  `CountWitnessSigOps`, not `VerifyScript`; no c2 vector.
- `src/test/fuzz/script_interpreter.cpp` (`61e3dded`) L19-47: `SignatureHash` only with
  `SigVersion::BASE` or `SigVersion::WITNESS_V0` (L31, L39); no 0xc2 execution.
- `src/test/large_stack_item_tests.cpp` (`4f3797fb`): `FLAGS` includes
  `SCRIPT_VERIFY_TAPSCRIPT_C2` (L32-33), `Spend` builds a P2MR 0xc2 leaf and runs
  `VerifyScript` (L58-68); `Reference` runs `EvalScript` with `SigVersion::TAPSCRIPT_C2`
  (L71-80); `Compare` asserts both results match (L96-115). `random_scripts` L162-206 has
  `SIZES[]{0, 1, 1, 2, 32, 48, 520, 521, 1000, 6000, 6001}` (L173), so it includes size 0
  but not 49, and `OTHER_OPS` includes `OP_CHECKSIGVERIFY` (L171). It can randomly generate
  an empty-key VERIFY case, but has no expected-value oracle and compares two paths that
  call the same `EvalChecksigTapscript`; it cannot catch a missing expected error and cannot
  exercise a 49-byte key at all.

## Gap analysis

Missing cases in all named pinned sources:

1. 49-byte unknown key + non-empty signature under `OP_CHECKSIGVERIFY` in a 0xc2 leaf
   (expected: satisfied, script continues / pushes nothing).
2. 49-byte unknown key + empty signature under `OP_CHECKSIGVERIFY` (expected: script fails;
   Core reports `SCRIPT_ERR_CHECKSIGVERIFY`).
3. 0-byte empty key + empty and non-empty signature under `OP_CHECKSIGVERIFY` (expected:
   script fails; Core reports `SCRIPT_ERR_TAPSCRIPT_EMPTY_PUBKEY`).

What wrong implementation would these catch, and why do existing tests miss it? A verifier
that shares the signature check for all three opcodes but has a VERIFY-specific bug:
returning satisfied for an unknown key with an empty signature under VERIFY, skipping the
empty-key guard in the VERIFY branch, or treating an empty key as an unknown type under
VERIFY. Existing 49-byte empty-signature and 0-byte-key rows are both under CHECKSIG
(`unknown_false`, `empty_key`), and the only VERIFY empty-signature rows use 48-byte or
66-byte keys (`c2/verify`, P-521 verify). Such a VERIFY-only regression would not fail any
existing row. The shared Core helper is why no defect exists today; it is not test coverage.

The exact `CHECKSIGVERIFY` error string is not required by the BIP, so the primary gap is the
missing pass/fail rows; the error field check is a secondary Core-fixture assertion.

## Prior records

- **GRV-120746** (`pq_script_assets.json` empty key): found the two empty-key vectors
  (lines 634-667) use CHECKSIG only, none under VERIFY/ADD; left functional tests, 49-byte
  keys, script_tests, fuzz and BIP vectors open; its follow-up #2 asks whether
  `feature_tapscript_c2.py` has empty-key cases for the other opcodes. This check answers it
  and adds the 49-byte unknown key.
- **GRV-119855**: `feature_tapscript_c2.py` has no non-empty invalid SHRINCS signature under
  VERIFY for a 48-byte key; drain VERIFY uses `key33`. It does not count 49/0 keys.
- **GRV-122067**: established empty-key ordering across all three opcodes by model and noted
  vector coverage only under CHECKSIG (citing GRV-120746); no functional/fuzz coverage
  claim.
- **GRV-130860** (parent): interop runs execute no 0xc2 leaf; its PR7 fixture table has no
  length 0 or 49 under CHECKSIGVERIFY; did not examine `feature_tapscript_c2.py`,
  `script_tests`, fuzz targets or BIP vectors. This record closes those named gaps.

## Limits

Static reading and witness decoding only; no node, test binary or contributor code was
built or run. `census2.py` classifies a key only when it is the push immediately before the
opcode; stack-supplied keys are flagged separately and inspected by row (drain key33 and
P-521 66-byte keys). `script_tests.json` is not listed in `sources.txt` and is treated as
supplementary. The BIP vector JSON is one entry per line, so line numbers point to entries,
not fields.


## Script census2.py

```python
#!/usr/bin/env python3
import json, hashlib
from collections import Counter, defaultdict

def decode_ops(script):
    ops=[]; i=0
    while i < len(script):
        op=script[i]
        if op == 0:
            ops.append(('push',0,b'',i)); i+=1
        elif 1 <= op <= 0x4b:
            n=op
            if i+1+n > len(script): ops.append(('bad',None,script[i:],i)); break
            ops.append(('push',n,script[i+1:i+1+n],i)); i+=1+n
        elif op == 0x4c:
            if i+2 > len(script): ops.append(('bad',None,script[i:],i)); break
            n=script[i+1]
            if i+2+n > len(script): ops.append(('bad',None,script[i:],i)); break
            ops.append(('push',n,script[i+2:i+2+n],i)); i+=2+n
        elif op == 0x4d:
            if i+3 > len(script): ops.append(('bad',None,script[i:],i)); break
            n=int.from_bytes(script[i+1:i+3],'little')
            if i+3+n > len(script): ops.append(('bad',None,script[i:],i)); break
            ops.append(('push',n,script[i+3:i+3+n],i)); i+=3+n
        elif op == 0x4e:
            if i+5 > len(script): ops.append(('bad',None,script[i:],i)); break
            n=int.from_bytes(script[i+1:i+5],'little')
            if i+5+n > len(script): ops.append(('bad',None,script[i:],i)); break
            ops.append(('push',n,script[i+5:i+5+n],i)); i+=5+n
        else:
            ops.append(('op',op,None,i)); i+=1
    return ops

OP={0xac:'CHECKSIG',0xad:'CHECKSIGVERIFY',0xba:'CHECKSIGADD'}

def parse_witness(wit):
    w=[bytes.fromhex(x) for x in wit]
    if len(w)>=2 and w[-1] and w[-1][0]==0x50: w=w[:-1]
    if len(w)<2: return None
    control, script = w[-1], w[-2]
    if not control or (control[0]&0xfe)!=0xc2: return None
    return script, control, w[:-2]

def rows_of(path):
    d=json.load(open(path))
    tests=d if isinstance(d,list) else (d.get('tests') or d.get('vectors') or [])
    out=[]
    for i,t in enumerate(tests):
        if not isinstance(t,dict): continue
        spend=None
        for key in ('success','failure'):
            if key in t and isinstance(t[key],dict) and 'witness' in t[key]:
                spend=t[key]; status=key; break
        if spend is None and 'witness' in t:
            spend=t; status='?'
        if spend is None: continue
        p=parse_witness(spend['witness'])
        if p is None: continue
        out.append((i,t,status,p,spend))
    return out, len(tests)

def analyze(name,path):
    rows,total=rows_of(path)
    data=open(path,'rb').read(); blob=hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
    print(f'=== {name} total={total} c2rows={len(rows)} blob={blob} ===')
    tab=Counter(); verify_rows=[]; zero49=[]
    for i,t,status,(script,control,init),spend in rows:
        ops=decode_ops(script)
        for j,(typ,val,data,pos) in enumerate(ops):
            if typ=='op' and val in OP:
                opname=OP[val]
                if j>0 and ops[j-1][0]=='push':
                    klen=ops[j-1][1]; src='push'
                else:
                    klen=None; src='stack'
                tab[(klen,opname,src)]+=1
                if opname=='CHECKSIGVERIFY':
                    verify_rows.append((i,t.get('comment'),status,t.get('error'),klen,src,script.hex()[:80],t.get('flags')))
                if klen in (0,49):
                    zero49.append((i,t.get('comment'),opname,klen,src,status,t.get('error')))
    print('push-key table (klen,op,src)->count:')
    for k,v in sorted(tab.items(), key=lambda x:(str(x[0][0]),x[0][1],x[0][2])): print(' ',k,v)
    print('VERIFY rows unique by (row, klen, src):')
    seen=set()
    for r in verify_rows:
        key=(r[0],r[4],r[5])
        if key in seen: continue
        seen.add(key)
        print(' ',r)
    print('0/49 key hits unique rows:')
    for z in zero49:
        print(' ',z)
    print()

analyze('PQ','pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json')
analyze('BIP','pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json')
```
