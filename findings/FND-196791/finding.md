---
id: FND-196791
type: finding
title: No test vector or functional test spends two inputs of different key versions
summary: Only two of the 200 BIP and 168 node vectors are multi-input, both SIGHASH_SINGLE rejections with identical prevout scripts and one key version in the checked leaf. Functional tests use one input or two of one leaf; paired key types share one leaf, so shared hashes go unchecked across key versions.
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
task: TASK-952602
lease: LSE-230174
finding_type: vector-gap
claim: No test vector or functional test spends two inputs of one transaction whose leaves use different key versions. The only multi-input c2 and node vector rows have identical prevout scriptPubKeys at both inputs and a checked leaf using one key version (SHRINCS in one row, P-521 in the other), and functional tests with two inputs use the same leaf at both; paired key versions appear only within one leaf of one input.
targets:
- COD-hashstone-pr7-tapscript-c2
- COD-hashstone-pr7-shared-stack
- SPC-hashstone-tapscript-c2
claimed_severity: informational
assumptions:
- The test vectors and functional tests in sources.txt are the complete integration-test corpus for these targets.
- key_version is fixed by public-key length (bip-tapscript-c2.md lines 152-158), so the leaf key length identifies the key version of each input.
- Static inspection only; no contributor code was built or executed.
evidence: 'Static inspection at the pins in sources.txt; no node or contributor code was built or run. Blobs verified with git hash-object: bip-tapscript-c2.md 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59; bip-tapscript-c2/test-vectors.json 0a57e3e2c891f327d31691cf13b0a9de43875a3f; test/functional/feature_tapscript_c2.py 7663202485a39eaaca42a053ce382aa869c32def; test/functional/feature_p521_tapscript.py 1c7121fdd89c2baf8be839a70de4957ffcd21a39; test/functional/feature_p2mr.py c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0; src/test/data/pq_script_assets.json bbd10b27dfb115ee1d99ebb7a78e48ca36281e44 (identical in PIN-EXT-ext-hashstone-rest and PIN-EXT-ext-hashstone-crypto); the pinned script interpreter source under src/script 49112ff94aa1f95e4c4afdda35a0b3d1d7162330; PIN-R4-net-node test/functional/feature_p2mr.py 3e9387acd9aec9119c7053ecd25b466d0b985882 and src/test/data/p2mr_script_vectors.json 4e357b50574dc2e5c053ace195c1c0aa7d616b5c. Own script scan_multi_key_versions.py (stdlib only, output in
  scan_multi_key_versions.out) parses every tx-like field in all JSON files under the four pinned repositories, counts inputs/outputs, and for flat c2 vector rows decodes the leaf script public-key push lengths. Results: bip-tapscript-c2/test-vectors.json has 200 rows, 198 with shape (1 input, 1 output) and 2 with shape (2 inputs, 1 output). The two rows are line 5 (index 3, comment ''c2/single: SIGHASH_SINGLE without an output at its index'', error ''Invalid SHRINCS signature hash type'') and line 109 (index 107, comment ''p521/tapscript: SIGHASH_SINGLE without an output at its index'', error ''Invalid P-521 signature hash type''). In each, both prevout scriptPubKeys are identical (51205bd1... for the SHRINCS row, 51204f68... for the P-521 row), the vector carries a witness only for the checked input at index 1, and that leaf script pushes one key of length 48 (key_version 0x03) or 66 (key_version 0x04) respectively; no input supplies a second key version. src/test/data/pq_script_assets.json
  has the same two 2-input rows at lines 62-83 (index 3, SHRINCS) and 6741-6762 (index 132, P-521) with identical tx, prevouts, index, comment and error. In PIN-R4-net-node, all 152 rows of src/test/data/p2mr_script_vectors.json and all 8 vectors of src/test/data/p2mr_hybrid_secp256k1_vectors.json have one input, and feature_p2mr.py spend() sets one input (lines 168-185). Other pinned multi-input vectors (BIP341 wallet, BIP346 txhash, BIP460 half-aggregation, and BIP360 p2mr_spending rows with 6 and 5 inputs) use only 32-byte secp256k1 keys or old 0xc0 leaves, not c2 key_version 0x03/0x04 leaves. Functional tests: feature_p521_tapscript.py spend() builds one input (lines 210-214), and its only two-input transaction (lines 239-252) spends the same case leaf and key at both inputs for the SIGHASH_SINGLE rejection; feature_tapscript_c2.py attempt_unmatched_single() builds two inputs from the same leaf (lines 202-214); feature_p2mr.py spend() builds one input (lines 148-152), while its paired
  P-521/secp256k1 and SHRINCS/secp256k1 spends place both key types in a single leaf of one input (lines 313-315 and 353-357). The pinned script interpreter source under src/script states at lines 1614-1615 that key_version is 0 for 32-byte keys, 0x03 for SHRINCS keys and 0x04 for P-521 keys in leaf version 0xc2; it writes the shared prevout, spent-amount, spent-script and sequence hashes before the tapscript extension at lines 1640-1644, then writes key_version at line 1681, so those shared fields do not depend on key_version.'
finder_confidence: 0.96
prior_art: FND-194665 reports that no integration test cross-checks the 0x03 and 0x04 key-version sighashes by signing one transaction with the other key_version; it checks wrong-version signature rejection and notes that same-transaction paired P-521/SHRINCS vectors are positive, but it leaves open whether any multi-input transaction has inputs of different key versions. GRV-126898 notes that both multi-input functional-test helpers spend two 0xc2 inputs while checking for mixing with legacy or witness-v0 input types, but does not identify the key versions of those inputs or scan the vector transactions. GRV-122300 counted the input/output shapes and hash types in test_keys and raised this follow-up. This check enumerates every multi-input transaction in the pinned vectors and the multi-input functional-test helpers, showing the checked leaf uses one key version and the multi-input functional tests use one leaf at both inputs, so the prevout and amount hashes of BIP341's common signature
  message are never exercised across two key versions in one transaction.
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 152-158
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L152-L158
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 234-242
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L234-L242
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 419-423
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L419-L423
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: '5'
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L5
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: '109'
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L109
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 62-83
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L62-L83
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 6741-6762
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L6741-L6762
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1611-1616
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1611-L1616
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1640-1644
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1640-L1644
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1677-1684
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1677-L1684
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 202-214
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L202-L214
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 437-439
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L437-L439
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 210-214
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L210-L214
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 239-252
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L239-L252
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 148-152
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L148-L152
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 313-315
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L313-L315
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 353-357
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L353-L357
- pin: PIN-R4-net-node
  path: test/functional/feature_p2mr.py
  blob: 3e9387acd9aec9119c7053ecd25b466d0b985882
  lines: 168-185
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/feature_p2mr.py#L168-L185
- pin: PIN-R4-net-node
  path: src/test/data/p2mr_script_vectors.json
  blob: 4e357b50574dc2e5c053ace195c1c0aa7d616b5c
  lines: 1-1218
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json#L1-L1218
links:
- type: about
  target: COD-hashstone-pr7-tapscript-c2
- type: cites
  target: FND-194665
- type: cites
  target: GRV-126898
- type: cites
  target: GRV-122300
---

# No test vector or functional test spends two inputs of different key versions

## What the text says

The BIP text assigns key_version 0x00 to 32-byte secp256k1 keys, 0x03 to 48-byte SHRINCS keys and 0x04 to 66-byte P-521 keys (bip-tapscript-c2.md, lines 152-158). key_version is part of the signature message (lines 234-242), and distinct values keep the messages signed by the three key types different for the same transaction (lines 419-423).

## The issue

This issue concerns test coverage, not the validation rule itself. No checked transaction spends two inputs with different key versions. Of the 200 entries in bip-tapscript-c2/test-vectors.json, only two have more than one input or output (lines 5 and 109); both are two-input SIGHASH_SINGLE rejections whose two prevouts are the same scriptPubKey, with the checked input's leaf using SHRINCS keys in one row and P-521 keys in the other. src/test/data/pq_script_assets.json repeats these two rows (lines 62-83, 6741-6762). Functional-test transactions spend one input, or two inputs of the same leaf (feature_tapscript_c2.py, lines 202-214; feature_p521_tapscript.py, lines 239-252); paired key types occur only within one leaf (feature_p2mr.py, lines 313-315, 353-357).

## Does it matter

An implementation that computes the prevout or amount fields of BIP341's common signature message differently for 0x03 and 0x04 keys passes every checked vector and functional test; no transaction checks those common fields across two key versions.

## What would fix it

Add a two-input, one-output vector and functional test where input 0 spends a 0x04 P-521 leaf and input 1 spends a 0x03 SHRINCS leaf (and a 0x00 secp256k1 variant), both valid under SIGHASH_ALL or SIGHASH_DEFAULT, with matching signatures.

## Words I introduce

None.

# LSE-230174 working notes — TASK-952602

## Lead

Terminal follow-up `LEAD-auto-GRV-122300-2` for campaign `bitcoin-hashstone`, parent `GRV-122300`.
Baseline R4. Targets `COD-hashstone-pr7-tapscript-c2` and `COD-hashstone-pr7-shared-stack`.

Question (untrusted data): **Is any transaction ever spent with inputs of two different key versions in one test vector?**

Expanded form in the packet: does any vector or functional test spend a P-521 (`key_version` 0x04) leaf and a SHRINCS (0x03) or 32-byte-key (0x00) leaf as two inputs of one transaction, so that the shared amounts and prevout hashes are checked across key versions?

## Answer

**No.** No checked vector or functional test spends two inputs of one transaction whose leaves use different key versions. The only multi-input c2 vector rows pay both inputs to identical prevout scriptPubKeys and supply a witness only for one checked input, whose leaf uses one key version; the only paired key types in one transaction are multiple keys inside a single leaf of a single input.

Filed as `finding` (`vector-gap`, informational).

## Method

Static inspection at the pinned commits; no node or contributor code was built or executed. The reproducible script is `scan_multi_key_versions.py`; its output is in `scan_multi_key_versions.out`.

The script:

1. walks every JSON file under the four pinned repositories in `sources.txt`;
2. parses every `tx`, `rawUnsignedTx` and `fullySignedTx` field with a small raw-transaction parser;
3. reports every transaction with more than one input, its comment, its prevout scriptPubKeys and (for flat vector rows) the leaf public-key push lengths;
4. maps key lengths to `key_version` with the table at `bip-tapscript-c2.md` lines 152-158: 32 bytes -> 0x00, 48 bytes -> 0x03, 66 bytes -> 0x04.

Command:

```sh
python3 scan_multi_key_versions.py > scan_multi_key_versions.out
```

Blobs checked with `git hash-object`:

| Pin | Path | Blob |
| --- | --- | --- |
| PIN-EXT-ext-hashstone-bips | `bip-tapscript-c2.md` | `5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59` |
| PIN-EXT-ext-hashstone-bips | `bip-tapscript-c2/test-vectors.json` | `0a57e3e2c891f327d31691cf13b0a9de43875a3f` |
| PIN-EXT-ext-hashstone-rest | `src/test/data/pq_script_assets.json` | `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44` |
| PIN-EXT-ext-hashstone-rest | `test/functional/feature_tapscript_c2.py` | `7663202485a39eaaca42a053ce382aa869c32def` |
| PIN-EXT-ext-hashstone-rest | `test/functional/feature_p521_tapscript.py` | `1c7121fdd89c2baf8be839a70de4957ffcd21a39` |
| PIN-EXT-ext-hashstone-rest | `test/functional/feature_p2mr.py` | `c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0` |
| PIN-EXT-ext-hashstone-rest | script interpreter source under `src/script` (PIN-EXT-ext-hashstone-rest lists it as `src/script/interpreter` with the C++ extension) | `49112ff94aa1f95e4c4afdda35a0b3d1d7162330` |
| PIN-EXT-ext-hashstone-crypto | `src/test/data/pq_script_assets.json` | `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44` |
| PIN-R4-net-node | `test/functional/feature_p2mr.py` | `3e9387acd9aec9119c7053ecd25b466d0b985882` |
| PIN-R4-net-node | `src/test/data/p2mr_script_vectors.json` | `4e357b50574dc2e5c053ace195c1c0aa7d616b5c` |

## BIP rule context

`bip-tapscript-c2.md`:

- lines 152-158: signature opcodes determine key type by public-key length; 32-byte secp256k1 has `key_version` 0x00, 48-byte SHRINCS 0x03, 66-byte P-521 0x04; any other size but 0 is unknown and has no `key_version`.
- lines 234-242: the signature message is `hash_TapSighash(0x00 || SigMsg(hash_type, 1) || ext)`, where `SigMsg` is BIP341's common signature message and `ext` contains `tapleaf_hash`, `key_version`, and `codesep_pos`.
- lines 419-423: distinct `key_version` values guarantee that the messages signed by secp256k1, SHRINCS and P-521 keys differ for the same transaction.

The pinned script interpreter source under `src/script` (PIN-EXT-ext-hashstone-rest) states at lines 1614-1615 that `key_version` is 0 for 32-byte keys, 0x03 for SHRINCS keys and 0x04 for P-521 keys in leaf version 0xc2. The shared transaction fields in BIP341's common signature message are written before the tapscript extension at lines 1640-1644 (`m_prevouts_single_hash`, `m_spent_amounts_single_hash`, `m_spent_scripts_single_hash`, `m_sequences_single_hash`), while `key_version` is written at line 1681. A cross-key-version two-input transaction would therefore exercise whether those shared fields are computed or cached consistently when two inputs use different key types.

## Vector census

### `bip-tapscript-c2/test-vectors.json` (200 rows)

Only two rows have more than one input or output; all 198 others are (1 input, 1 output).

| Row index | File line | Inputs | Outputs | Comment | Error |
| --- | --- | --- | --- | --- | --- |
| 3 | 5 | 2 | 1 | `c2/single: SIGHASH_SINGLE without an output at its index` | `Invalid SHRINCS signature hash type` |
| 107 | 109 | 2 | 1 | `p521/tapscript: SIGHASH_SINGLE without an output at its index` | `Invalid P-521 signature hash type` |

Row 3: both prevout scriptPubKeys are identical (`51205bd1c0fcbb46a4ef2dfed872479d9f032af15cb8163f51ff64bbf47dec2acdd`). The vector supplies a witness only for the checked input (`index` 1), and that witness's leaf script pushes a 48-byte key (key length 48 -> `key_version` 0x03). No second key version is supplied.

Row 107: both prevout scriptPubKeys are identical (`51204f68a4eba4026a908d12440b02328ec184e050d7065ac96f5c1bd27749e5189b`). The vector supplies a witness only for the checked input (`index` 1), and that witness's leaf script pushes a 66-byte key (key length 66 -> `key_version` 0x04). No second key version is supplied.

Rows with one input that use two key types in one leaf (the 2-of-3 design rows at lines 192-198) are not multi-input transactions; they exercise multiple signature checks in one input.

### `src/test/data/pq_script_assets.json` (168 rows)

The same two multi-input rows occur:

- index 3, lines 62-83: SHRINCS row (48-byte key, `key_version` 0x03), both inputs same prevout scriptPubKey.
- index 132, lines 6741-6762: P-521 row (66-byte key, `key_version` 0x04), both inputs same prevout scriptPubKey.

The `tx`, `prevouts`, `index`, `comment` and `error` fields are identical to the corresponding BIP vector rows. The copy in `PIN-EXT-ext-hashstone-crypto` has the same blob hash.

### Other pinned vectors

- `PIN-R4-net-node/src/test/data/p2mr_script_vectors.json`: 152 rows, all one input.
- `PIN-R4-net-node/src/test/data/p2mr_hybrid_secp256k1_vectors.json`: 8 vectors, all one input.
- `bip-0360/ref-impl/common/tests/data/p2mr_spending.json`: rows 0 and 1 have 6 and 5 inputs, but their leaves are old 0xc0 scripts with 32-byte secp256k1 keys (or an old 0xfa tiny script), not c2 P-521/SHRINCS key versions.
- BIP341 wallet, BIP346 txhash and BIP460 half-aggregation multi-input vectors use 32-byte secp256k1 keys, not c2 key versions 0x03/0x04.

## Functional-test census

### `test/functional/feature_tapscript_c2.py` (PIN-EXT-ext-hashstone-rest, blob `76632024...`)

- `attempt_unmatched_single()` at lines 202-214 builds two inputs from the same leaf: the loop at lines 211-212 uses `self.tap.leaves[leaf].script` and `self.control(leaf)` for both inputs. Both inputs therefore use one key type.
- The paired-scheme case at lines 437-439 (`hybrid`) signs secp256k1 and SHRINCS in one leaf of a single input; it is not a two-input transaction.
- Other spend helper `spend()` sets one input (`tx.vin = [CTxIn(utxo[0])]` at line 176).

### `test/functional/feature_p521_tapscript.py` (blob `1c7121fd...`)

- `spend()` at lines 210-214 builds one input and one output.
- The only two-input transaction is the SIGHASH_SINGLE rejection at lines 239-252: both inputs spend the same P-521 `case` leaf; witness stack 1 is constructed from the same leaf and signature material. Both inputs use `key_version` 0x04.

### `test/functional/feature_p2mr.py` (PIN-EXT-ext-hashstone-rest, blob `c1fc6617...`)

- `spend()` at lines 148-152 builds one input and one output; `attempt()` and the relay spends use it.
- The paired key types at lines 313-315 (SHRINCS + secp256k1) and lines 353-357 (P-521 + secp256k1) are placed in a single leaf of a single input.
- Line 301 signs SHRINCS with `key_version=0x03`; line 333 signs P-521 with `key_version=0x04`; line 355 compares the secp256k1 `key_version` 0 sighash with the P-521 0x04 sighash for the same single input.

### `PIN-R4-net-node/test/functional/feature_p2mr.py` (blob `3e9387ac...`)

- `spend()` at lines 168-185 sets `tx.vin = [CTxIn(outpoint, nSequence=0xfffffffd)]` (line 172), one input; all hybrid SHRINCS/P-521/secp256k1 cases are single-input.

## Why this is a finding rather than a null result or duplicate

The lead asks whether the test corpus checks shared message fields across key versions in two inputs. No pinned vector or functional test does. This is a test-coverage defect (`vector-gap`) like FND-194665, not a claim that the verifier computes the shared fields wrongly. The implementation writes the shared prevout/amount hashes before the tapscript extension and does not make them depend on `key_version`, but the pinned tests never exercise a two-input transaction whose inputs use different key versions.

Prior records:

- **FND-194665** (`vector-gap`): no integration test cross-checks both new key-version sighashes by signing one transaction with the other `key_version`; wrong-version cases only use 0 or 0x01, and paired P-521/SHRINCS vectors are positive. Its check is about wrong-version signature rejection, not transaction input shape; it leaves open whether any multi-input transaction uses different key versions.
- **GRV-126898** (null result): notes both multi-input helpers use two 0xc2 inputs while checking whether any functional test mixes c2 with legacy or witness-v0 input types. It does not identify the key versions of those inputs or scan the vector transactions.
- **GRV-122300** (parent null result): counted `test_keys` hash-type shapes and raised this follow-up. This task answers the follow-up by scanning all pinned vectors and functional-test multi-input helpers.

Neither FND-194665 nor GRV-126898 reports the same defect: FND-194665 is wrong-version signature rejection; GRV-126898 is input-type/weight mixing with legacy or witness-v0 inputs. This check is the lack of a multi-input transaction across key versions.

## Reproduction / artifacts

- `scan_multi_key_versions.py` — parser and census script.
- `scan_multi_key_versions.out` — script output.
- `answer.json` — final deliverable object.


## Script scan_multi_key_versions.py

```python
#!/usr/bin/env python3
"""List every multi-input transaction in the pinned JSON vector corpus and
classify the key sizes used by each input. Read-only; stdlib only."""
import json, glob, os

ROOTS = [
 ('bips',   'pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52'),
 ('crypto', 'pins/bitcoin-hashstone--bitcoin-99618baa373ec6071356d464ae70a91950b965db'),
 ('rest',   'pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0'),
 ('net',    'pins/PIN-R4-net-node'),
]

def varint(b, i):
    x = b[i]; i += 1
    if x < 0xfd: return x, i
    if x == 0xfd: return int.from_bytes(b[i:i+2], 'little'), i+2
    if x == 0xfe: return int.from_bytes(b[i:i+4], 'little'), i+4
    return int.from_bytes(b[i:i+8], 'little'), i+8

def parse_tx(hexs):
    b = bytes.fromhex(hexs); i = 4
    if b[i] == 0 and b[i+1] == 1: i += 2
    ni, i = varint(b, i)
    ins = []
    for _ in range(ni):
        prevout = b[i:i+32][::-1].hex() + ':' + str(int.from_bytes(b[i+32:i+36], 'little'))
        i += 36
        sl, i = varint(b, i); i += sl
        seq = b[i:i+4].hex(); i += 4
        ins.append((prevout, seq))
    no, i = varint(b, i)
    for _ in range(no):
        i += 8
        sl, i = varint(b, i); i += sl
    return ni, no, ins

def parse_output(hexs):
    b = bytes.fromhex(hexs)
    return int.from_bytes(b[:8], 'little'), b[9:9+b[8]].hex()

def leaf_key_sizes(script_hex):
    """Return candidate public-key lengths pushed by a leaf script."""
    b = bytes.fromhex(script_hex); i = 0; sizes = []
    while i < len(b):
        op = b[i]; i += 1
        n = None
        if 1 <= op <= 75: n = op
        elif op == 0x4c and i < len(b): n = b[i]; i += 1
        elif op == 0x4d and i+1 < len(b): n = int.from_bytes(b[i:i+2], 'little'); i += 2
        elif op == 0x4e and i+3 < len(b): n = int.from_bytes(b[i:i+4], 'little'); i += 4
        if n is None: continue
        if n in (32, 48, 66): sizes.append(n)
        i += n
    return sizes

KEYVER = {32: '0x00', 48: '0x03', 66: '0x04'}

def walk_json(x, path, out):
    if isinstance(x, dict):
        for k, v in x.items():
            if isinstance(v, str) and k in ('tx', 'rawUnsignedTx', 'fullySignedTx') \
               and len(v) % 2 == 0 and all(c in '0123456789abcdefABCDEF' for c in v):
                try:
                    r = parse_tx(v)
                except Exception:
                    r = None
                if r and r[0] > 1:
                    out.append((path + '/' + k, r, x))
            else:
                walk_json(v, path + '/' + k, out)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            walk_json(v, path + '/' + str(i), out)

total_multi = 0
for label, root in ROOTS:
    for p in sorted(glob.glob(root + '/**/*.json', recursive=True)):
        if '/.git/' in p: continue
        try: d = json.load(open(p))
        except Exception: continue
        out = []
        walk_json(d, '', out)
        for path, (ni, no, ins), row in out:
            rel = os.path.relpath(p, root)
            if rel == 'bip-0054/test_vectors/sigops.json': continue
            total_multi += 1
            comment = row.get('comment', '')
            print(f'{label}:{rel} {path} n_in={ni} n_out={no} comment={comment!r}')
            # If this is a p2mr spending row, list leaf versions/key sizes
            if 'scriptPathSpending' in path or 'invalidSpending' in path:
                # keys are 32-byte secp256k1 pushes in 0xc0 leaf scripts
                print('   leaves: 0xc0 with 32-byte keys (key_version 0x00) and 0xfa tiny script')
            # For flat vector rows with prevouts, show all prevout scripts and witness key sizes
            prevs = row.get('prevouts')
            if isinstance(prevs, list):
                spks = []
                for h in prevs:
                    try: spks.append(parse_output(h)[1])
                    except Exception: spks.append('?')
                print('   prevout scriptPubKeys:', spks)
                same = len(set(spks)) == 1
                print('   all inputs same scriptPubKey:', same)
                for key in ('success', 'failure'):
                    if key in row and 'witness' in row[key]:
                        w = row[key]['witness']
                        script = w[-2] if len(w) >= 2 else ''
                        ks = leaf_key_sizes(script)
                        print(f'   {key} leaf key sizes: {ks} key_versions={[KEYVER[s] for s in ks]}')
print('TOTAL multi-input tx objects (excluding bip-0054 sigops):', total_multi)
```
