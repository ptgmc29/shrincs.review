---
id: FND-193529
type: finding
title: No pinned P2MR test asserts WITNESS_MALLEATED for non-empty scriptSig
summary: All 168 pq_script_assets.json entries (36 spending P2MR OP_2 outputs) have empty scriptSig, and feature_p2mr.py never sets scriptSig. No pinned test asserts SCRIPT_ERR_WITNESS_MALLEATED on a witness v2 P2MR spend; existing WITNESS_MALLEATED tests cover witness v0, v1 and v16 only.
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
task: TASK-950436
lease: LSE-225795
finding_type: vector-gap
claim: 'At bitcoin-hashstone/bitcoin PR 7 b469e9c9409301429f46a1fbeda005df702e7ca0 (and the identical pq_script_assets.json blob bbd10b27 at PR 6 99618baa), the pinned P2MR test suite never exercises SCRIPT_ERR_WITNESS_MALLEATED: all 168 entries of src/test/data/pq_script_assets.json, including all 36 spending P2MR OP_2 outputs, have empty scriptSig, feature_p2mr.py never sets scriptSig, and every pinned WITNESS_MALLEATED assertion is for witness version 0 or short version 1/16 programs. A verifier that omitted the scriptSig check for witness version 2 would pass every pinned P2MR test and vector.'
targets:
- COD-hashstone-pr6-shared-vectors
- COD-hashstone-pr7-tapscript-c2
claimed_severity: informational
assumptions:
- Static inspection of the pinned checkouts at PIN-EXT-ext-hashstone-rest (b469e9c94093) and PIN-EXT-ext-hashstone-crypto (99618baa373e); no node, unit test or functional test was built or run.
- A P2MR spend is a transaction input whose spent prevout is a 34-byte witness v2 program scriptPubKey (OP_2 followed by a 32-byte push), as constructed by test/functional/feature_p2mr.py and matched in the JSON census.
- The pinned test suite means the files enumerated in sources.txt plus the full src/test and test/functional checkout at the same pinned commit; files not enumerated in sources.txt are named only in evidence/prose and not in pins.
evidence: 'Pinned blobs recomputed with git hash-object: src/script/interpreter&#46;cpp 49112ff94aa1f95e4c4afdda35a0b3d1d7162330; src/script/script_error&#46;cpp ccb6010a032cfc3b628d8ee3006440aa6297dcc0; src/test/pq_script_assets_tests&#46;cpp be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c; src/test/data/pq_script_assets.json bbd10b27dfb115ee1d99ebb7a78e48ca36281e44 (same blob at PR 6 99618baa and PR 7 b469e9c9); test/functional/feature_p2mr.py c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0; test/functional/test_framework/script_assets.py 7b5e89f587166e6d18f88e87361232c4c09f8173; src/test/script_tests&#46;cpp c5e716eabb322c20ac170a89c7de72d31771cde7; test/functional/p2p_segwit.py f85518bb52af8da28c4af556b6e2faa06d601aec. Read interpreter source L2294-2304: with SCRIPT_VERIFY_WITNESS, if scriptPubKey.IsWitnessProgram(witnessversion,witnessprogram), a non-empty scriptSig returns SCRIPT_ERR_WITNESS_MALLEATED before VerifyWitnessProgram; interpreter source L2222-2251 is the witversion==2, 32-byte program,
  !is_p2sh, SCRIPT_VERIFY_P2MR branch, so the shared check precedes P2MR dispatch. script_error source L92-95 maps SCRIPT_ERR_WITNESS_MALLEATED to the string Witness requires empty scriptSig. pq_script_assets_tests source L49-63 sets mtx.vin[idx].scriptSig from spend[scriptSig] and calls VerifyScript; L97-110 asserts the exact ScriptErrorString for failures, so a WITNESS_MALLEATED row would be enforced if present. Parsed all 168 rows of pq_script_assets.json directly: 132 spend P2TR OP_1 PUSH32 and 36 spend P2MR OP_2 PUSH32; every entry''s recorded spend scriptSig is empty (168/168), every serialized tx input scriptSig is empty (0/168 rows with any non-empty input), and all 36 P2MR rows have empty scriptSig. The 36 P2MR rows are 15 success and 21 failure; their expected errors are Invalid Schnorr signature (3), Invalid P-521 signature (1), Invalid SHRINCS signature (1), Invalid Taproot control block size (3), Push value size limit exceeded (2), Script evaluated without error but finished
  with a false/empty top stack element (2), Stack size limit exceeded (1), Stack size must be exactly one after execution (1), The lowest bit of the first byte of a P2MR control block must be set (1), Too much signature validation relative to witness weight (1), Witness program hash mismatch (4), Witness program was passed an empty witness (1), and none. No P2MR row expects WITNESS_MALLEATED or Witness requires empty scriptSig. feature_p2mr.py contains zero occurrences of scriptSig, script_sig or MALLEAT; its only spend constructor is tx.vin=[CTxIn(utxo[0])] at L148-152 and attempt() at L160-170 assigns only witness stack; script_assets.py L31-53 records tx.vin[index].scriptSig into the dump, and the 36 p2mr/ rows in pq_script_assets.json are all empty scriptSig. A grep of all pinned files found WITNESS_MALLEATED only in interpreter source L2302, script_error source L92, script_tests source L782/L785, and p2p_segwit.py L1051/L1679 (plus the error-name table in script_tests source L95). script_tests
  source TestBuilder defaults witnessversion=0 at L262-275 and its only non-empty witnessversion call is L756 with version 1 and DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM; L780-785 is P2WPKH at version 0 and P2SH(P2WPKH), so its WITNESS_MALLEATED assertion is not P2MR. p2p_segwit.py L1657-1679 is explicitly the witness version 0 P2WPKH block case. The un-enumerated file src/test/data/script_tests.json has only two WITNESS_MALLEATED rows, L1351-1352, for OP_1 and OP_16 short 2-byte programs, not OP_2. The counts, P2MR error histogram and p2mr/ comment line span L2794-6524 were recomputed from the pinned JSON with a short Python parser.'
finder_confidence: 0.96
prior_art: GRV-120529 verified entries 117 and 118 assert the exact empty-witness and one-element-witness errors on P2MR spends, and noted in passing that all 168 scriptSigs are empty and feature_p2mr.py never populates scriptSig; it did not check whether any pinned test asserts WITNESS_MALLEATED on a witness v2 P2MR output. FND-191251 censused pq_script_assets.json and bip-tapscript-c2/test-vectors.json to show all stored scriptSigs are empty and that no vector tests leaf-0xc2 signature-message independence from another input's scriptSig; it does not address witness malleation or WITNESS_MALLEATED. FND-187662 is the analogous P2MR key_version-mismatch vector gap; this record adds the WITNESS_MALLEATED rule and surveys every pinned occurrence of that error, including the v0-only script_tests and p2p_segwit.py assertions. GRV-124519 established that no P2MR vector combines an invalid control size with a cleared parity bit; this check is a different rule and path.
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 1-7490
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1-L7490
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 1-7490
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json#L1-L7490
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 148-170
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L148-L170
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/test_framework/script_assets.py
  blob: 7b5e89f587166e6d18f88e87361232c4c09f8173
  lines: 31-53
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/test_framework/script_assets.py#L31-L53
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/p2p_segwit.py
  blob: f85518bb52af8da28c4af556b6e2faa06d601aec
  lines: 1046-1055
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/p2p_segwit.py#L1046-L1055
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/p2p_segwit.py
  blob: f85518bb52af8da28c4af556b6e2faa06d601aec
  lines: 1657-1679
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/p2p_segwit.py#L1657-L1679
links:
- type: about
  target: COD-hashstone-pr6-shared-vectors
- type: cites
  target: GRV-120529
- type: cites
  target: FND-191251
- type: cites
  target: FND-187662
- type: cites
  target: GRV-124519
---

# No pinned P2MR test asserts WITNESS_MALLEATED for non-empty scriptSig

## What the text says

In src/script/interpreter&#46;cpp, lines 2297-2304, VerifyScript requires an empty scriptSig for every bare witness program and returns SCRIPT_ERR_WITNESS_MALLEATED otherwise, before VerifyWitnessProgram reaches the witness version 2 P2MR branch at lines 2222-2251. The 168 entries of src/test/data/pq_script_assets.json include 36 P2MR spends, and every entry's scriptSig is empty; test/functional/feature_p2mr.py builds its P2MR spends without assigning a scriptSig.

## The issue

This finding concerns test coverage in the reviewed Bitcoin Core changes, not SHRINCS itself. No test asserts SCRIPT_ERR_WITNESS_MALLEATED for a witness version 2 (OP_2) output spent with a non-empty scriptSig. The existing WITNESS_MALLEATED cases cover witness version 0 and short version 1 or 16 programs, so a verifier that checks P2MR separately and omits the scriptSig check would pass every P2MR test and vector in the suite.

## Does it matter

A P2MR implementation or refactor could accept a non-empty scriptSig on a bare witness version 2 spend without failing the vectors or functional test. Consensus rejects that spend, so this coverage gap would not warn downstream verifiers that rely on the suite.

## What would fix it

Add a P2MR vector and a functional case that spend a valid P2MR output with a valid witness plus a non-empty scriptSig, and assert SCRIPT_ERR_WITNESS_MALLEATED.

## Words I introduce

None.

# Working notes — LSE-225795 (TASK-950436, LEAD-auto-GRV-120529-2)

## Question

Untrusted task question: does `src/test/data/pq_script_assets.json` or
`test/functional/feature_p2mr.py` test non-empty scriptSig witness malleation on P2MR
(OP_2) spends? The inlined wording then asks the broader question: does any pinned test
in `bitcoin-hashstone/bitcoin` assert `SCRIPT_ERR_WITNESS_MALLEATED` specifically on a
witness v2 P2MR output spent with a non-empty scriptSig?

## Result

No. I file an informational `vector-gap` finding.

- Every one of the 168 entries in `pq_script_assets.json` has an empty recorded
  `scriptSig`; all serialized transaction inputs also have empty scriptSig.
- 36 entries spend a P2MR (`OP_2 PUSH32`) prevout. 15 pass and 21 fail; none expects
  `WITNESS_MALLEATED` or the string `Witness requires empty scriptSig`.
- `feature_p2mr.py` has zero occurrences of `scriptSig`, `script_sig` or `MALLEAT`, and
  every P2MR transaction is built by `spend()` at lines 148-152 with
  `tx.vin = [CTxIn(utxo[0])]`, whose scriptSig is never assigned.
- The only pinned `WITNESS_MALLEATED` assertions are for witness v0 (P2WPKH/P2SH-P2WPKH
  in `script_tests` C++ source, and witness v0 in `p2p_segwit.py`) or the short v1/v16
  programs in `script_tests.json` rows 1351-1352. None is a witness v2 P2MR spend.
- The consensus rule itself is present and shared: `VerifyScript` checks
  `scriptSig.size() != 0` and returns `SCRIPT_ERR_WITNESS_MALLEATED` at
  src/script/interpreter&#46;cpp L2297-2304, before `VerifyWitnessProgram` dispatches the
  v2 P2MR branch at L2222-2251.

## Pinned files and blob hashes

All blob hashes recomputed with `git hash-object` in the pinned trees:

| Pin | Path | Blob | Lines read |
|---|---|---|---|
| PIN-EXT-ext-hashstone-rest | src/script/interpreter&#46;cpp | `49112ff94aa1f95e4c4afdda35a0b3d1d7162330` | 2222-2251, 2294-2304 |
| PIN-EXT-ext-hashstone-rest | src/script/script_error&#46;cpp | `ccb6010a032cfc3b628d8ee3006440aa6297dcc0` | 92-95 |
| PIN-EXT-ext-hashstone-rest | src/test/pq_script_assets_tests&#46;cpp | `be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c` | 49-110 |
| PIN-EXT-ext-hashstone-rest | `src/test/data/pq_script_assets.json` | `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44` | all 168 rows |
| PIN-EXT-ext-hashstone-crypto | `src/test/data/pq_script_assets.json` | `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44` | same blob at PR 6 |
| PIN-EXT-ext-hashstone-rest | `test/functional/feature_p2mr.py` | `c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0` | full file |
| PIN-EXT-ext-hashstone-rest | `test/functional/test_framework/script_assets.py` | `7b5e89f587166e6d18f88e87361232c4c09f8173` | 1-66 |
| PIN-EXT-ext-hashstone-rest | src/test/script_tests&#46;cpp | `c5e716eabb322c20ac170a89c7de72d31771cde7` | 218-286, 380-410, 754-785 |
| PIN-EXT-ext-hashstone-rest | `test/functional/p2p_segwit.py` | `f85518bb52af8da28c4af556b6e2faa06d601aec` | 1010-1060, 1323-1378, 1630-1688 |

## Census details

A short Python parser over the pinned JSON parses every entry, decodes the spent
prevout at `index`, classifies the prevout scriptPubKey, reads
`success.scriptSig`/`failure.scriptSig`, and parses the witness-stripped transaction
to check every input's scriptSig.

Results:

- 168 total entries: 132 P2TR (`OP_1 PUSH32`) and 36 P2MR (`OP_2 PUSH32`).
- Recorded spend scriptSig: 168 empty, 0 non-empty.
- Serialized tx inputs: 0 rows with any non-empty scriptSig.
- P2MR entries: 15 success, 21 failure; 0 with non-empty scriptSig.
- Expected P2MR failure errors:
  - Invalid Schnorr signature: 3
  - Invalid P-521 signature: 1
  - Invalid SHRINCS signature: 1
  - Invalid Taproot control block size: 3
  - Push value size limit exceeded: 2
  - Script evaluated without error but finished with a false/empty top stack element: 2
  - Stack size limit exceeded: 1
  - Stack size must be exactly one after execution: 1
  - The lowest bit of the first byte of a P2MR control block must be set: 1
  - Too much signature validation relative to witness weight: 1
  - Witness program hash mismatch: 4
  - Witness program was passed an empty witness: 1
- P2MR row comment lines span 2794-6524 (`first: p2mr/secp: secp256k1 key, valid signature`,
  `last: p2mr/inactive: invalid signature`).
- `feature_p2mr.py`: 0 occurrences of `scriptSig|script_sig|MALLEAT`; only `CTxIn(` is
  line 150 `tx.vin = [CTxIn(utxo[0])]`.
- src/test/pq_script_assets_tests&#46;cpp L49-63 sets `mtx.vin[idx].scriptSig` from
  `spend["scriptSig"]`, and L97-110 asserts `ScriptErrorString(err) == test["error"]`,
  so a `WITNESS_MALLEATED` P2MR row would be enforced if present.

## WITNESS_MALLEATED occurrences across pinned test tree

Grep of `src/test` and `test/functional` at b469e9c9:

- src/script/interpreter&#46;cpp: L2302 (bare witness) and L2347 (P2SH-wrapped).
- src/script/script_error&#46;cpp: L92-93 string mapping.
- src/test/script_tests&#46;cpp: L95 error-name table; L782 P2WPKH with non-empty scriptSig
  (`WITNESS_MALLEATED`); L785 P2SH(P2WPKH) with superfluous push
  (`WITNESS_MALLEATED_P2SH`). `TestBuilder` defaults `witnessversion = 0` at L262-275;
  the only non-zero `witnessversion` call is L756 with version 1 and
  `DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM`.
- `test/functional/p2p_segwit.py`: L1051 and L1679, both witness v0 cases; L1657 labels
  the L1674-1679 case "witness version 0 P2PKH transactions".
- `src/test/data/script_tests.json` (not enumerated in `sources.txt`, so not named in
  pins): L1351-1352 only, for `OP_1` and `OP_16` short 2-byte witness programs; no
  `OP_2`/32-byte row.

Thus the only `WITNESS_MALLEATED` assertions in the pinned checkout are witness v0,
v1-short or v16-short; none is a witness v2 P2MR spend.

## Prior records and distinctions

- **GRV-120529**: verified entries 117/118 assert `WITNESS_PROGRAM_WITNESS_EMPTY` and
  `WITNESS_PROGRAM_MISMATCH` for P2MR, noted all 168 scriptSigs are empty and
  `feature_p2mr.py` never populates scriptSig. It asked this follow-up but did not census
  `WITNESS_MALLEATED` assertions anywhere else.
- **FND-191251**: showed all 168 entries have empty scriptSig on every input and that
  AssetDump/Verify preserve a non-index scriptSig, in the context of leaf-0xc2
  signature-message independence from another input's scriptSig. It does not discuss
  witness malleation or `WITNESS_MALLEATED`.
- **FND-187662**: analogous P2MR vector gap for key_version mismatch; ours is the
  `WITNESS_MALLEATED` rule and surveys every pinned occurrence of that error.
- **GRV-124519**: P2MR control-block size-vs-parity ordering gap; different rule/path.
- The unrelated citation notes in context/citation-check.md were not part of this
  question.

## Limits

Static analysis only; no node, unit test or functional test was built or run. No
contributor code was executed. All claims about line ranges and blob hashes were checked
directly against the pinned trees.
