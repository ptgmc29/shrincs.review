---
id: FND-195747
type: finding
title: Wallet PSBT verification reuses stale precomputed data after signer or UTXO mutation
summary: Wallet FillPSBT precomputes txdata, then runs signing managers (an external signer may replace the PSBT) and RemoveUnnecessaryTransactions (may clear non-witness UTXO), and finally verifies with the stale txdata; the 0xc2 digest is a hybrid.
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
task: TASK-951963
lease: LSE-228768
finding_type: impl-bug
claim: At bitcoin-hashstone/bitcoin PR7 b469e9c94093, CWallet::FillPSBT computes one PrecomputedTransactionData before calling ScriptPubKeyMan::FillPSBT and RemoveUnnecessaryTransactions, then passes that same object to PSBTInputSignedAndVerified after both have run. ExternalSigner::SignTransaction can replace psbtx during the manager loop and RemoveUnnecessaryTransactions can clear non_witness_utxo, so verification resolves the live unsigned transaction or spent output while reading commitments from the stale precomputation, yielding a hybrid 0xc2 digest that matches neither the original nor the final consistent state.
targets:
- COD-hashstone-pr7-tapscript-c2
- SPC-hashstone-tapscript-c2
claimed_severity: low
severity_argument: 'Low: a caller violates the PSBT verification helper''s precondition that the precomputed transaction data describes the current PSBT, so verification can accept a hybrid 0xc2 digest that no consistent state yields. The damage is bounded because walletprocesspsbt then recomputes txdata in FinalizeAndExtractPSBT and fails the CHECK_NONFATAL; no invalid transaction is broadcast and no SHRINCS or P-521 key material is exposed. An external signer can also supply changed unsigned fields, but fresh extraction rejects a signature that does not match the final state.'
assumptions:
- Static source reading at PIN-EXT-ext-hashstone-rest commit b469e9c9409301429f46a1fbeda005df702e7ca0; no node C++ was built or executed, and no contributor code was run.
- The wallet, external signer and spend implementation sources under src/wallet/ and src/ (wallet.cpp, external_signer.cpp, external_signer_scriptpubkeyman.cpp, spend.cpp) are present in the pinned tree but not enumerated in sources.txt; they are cited in evidence as text outside the pin's file list, as prior records did.
- A PSBT may carry both non_witness_utxo and witness_utxo, and no pinned check compares them; the external signer may return any decodable PSBT after only a fingerprint check.
evidence: 'Pinned blobs verified with git hash-object at pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0: the PSBT implementation (psbt.cpp under src/) blob 222fe2cee5f843b91126c16349eff29067a97275 (PSBTInput::GetUTXO L267-283 prefers non_witness_utxo then witness_utxo; PSBTInputSignedAndVerified L552-584 resolves live utxo at L558-572 and live GetUnsignedTx at L574-578 then passes them with the supplied txdata to VerifyScript at L580; PrecomputePSBTData L622-641 builds txdata from the current PSBT at L624-638; RemoveUnnecessaryTransactions L760-795 clears non_witness_utxo at L792-794 after checking only witness_utxo and sighash at L768-788); the script interpreter implementation (interpreter.cpp under src/script/) blob 49112ff94aa1f95e4c4afdda35a0b3d1d7162330 (SignatureHashSchnorr L1637-1648 serializes live tx version/locktime and cached prevouts/amounts/scripts/sequences/outputs); the raw transaction RPC implementation (rawtransaction.cpp under src/rpc/) blob 99bd3d53dcaa91a3995955e45705e059dbcf73a6
  (ProcessPSBT L201-217 precomputes then signs, L228-230 removes and returns; descriptorprocesspsbt L2138-2144 recomputes fresh before verify, contrasting with the wallet path); the wallet script key manager implementation (scriptpubkeyman.cpp under src/wallet/) blob 20353960ef64df7b00be7ffa6457f899d717b1f4 (DescriptorScriptPubKeyMan::FillPSBT L1393-1417 skips signed inputs, L1462-1465 passes the const txdata to SignPSBTInput); src/policy/policy.h 6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d (STANDARD flags include P2MR and TAPSCRIPT_C2). Non-pinned tree files at the same commit: the wallet implementation (wallet.cpp under src/wallet/) blob 253fce10619a2c0efaa8b65d8c396fbf1809faff L2022 PrecomputePSBTData, L2029-2033 ScriptPubKeyMan::FillPSBT loop, L2041 RemoveUnnecessaryTransactions, L2044-2047 final verification loop with the same &txdata; the external signer implementation (external_signer.cpp under src/) blob cb49cedc69c244c14d9b95d553b10f461eb3f4e2 L80-124 (fingerprint check, subprocess
  call, DecodeBase64PSBT, L124 psbtx = *signer_psbtx); the external signer script key manager implementation (external_signer_scriptpubkeyman.cpp under src/wallet/) blob 96f1ee6cfcc03e1ea1afb2aaea1aa0b100d34f39 L88-112 (FillPSBT calls SignTransaction at L108 and optional FinalizePSBT at L112); the wallet spend RPC implementation (spend.cpp under src/wallet/rpc/) blob 8ebe3adf55c299d4ff420776b81590a0cb2afde9 L1713-1726 (walletprocesspsbt returns complete from FillPSBT and then CHECK_NONFATAL(FinalizeAndExtractPSBT(psbtx, mtx))). Model: mutation_window.py (python3 -I) models both mutations and prints original, final-fresh and stale-hybrid digests; all four assertions that the hybrid differs from both consistent states pass (external signer: 116537ad..., ad5e5c81..., 27a5d18e...; removal: f42de26a..., 38b2d1bf..., 60f46095...). Commands: git hash-object on each listed file; nl -ba ranges; python3 -I mutation_window.py.'
finder_confidence: 0.93
prior_art: GRV-124713 enumerated PSBTInputSignedAndVerified/SignPSBTInput call sites and showed every wallet/RPC caller precomputes txdata first, but it classified only null versus non-null and did not check whether the PSBT changes after precomputation. GRV-121998 established the equal-input 0xc2 sighash identity and named the stale-txdata hybrid as a follow-up without auditing callers. FND-037255 reports RemoveUnnecessaryTransactions deleting authentic non_witness_utxo while retaining mismatched witness_utxo (including mentioning the CWallet::FillPSBT pattern and finalized inputs), and FND-031605 reports ExternalSigner::SignTransaction replacing psbtx without a transaction-id check or merge; neither records that the enclosing wallet fill call verifies the mutated PSBT against the pre-mutation precomputed data, which is the stale-data verification defect traced here. GRV-119717 and FND-195667 cover Init size consistency and FillPSBT initial UTXO attachment, not post-precompute mutation.
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: src/psbt.cpp
  blob: 222fe2cee5f843b91126c16349eff29067a97275
  lines: 267-283
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/psbt.cpp#L267-L283
- pin: PIN-EXT-ext-hashstone-rest
  path: src/psbt.cpp
  blob: 222fe2cee5f843b91126c16349eff29067a97275
  lines: 552-584
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/psbt.cpp#L552-L584
- pin: PIN-EXT-ext-hashstone-rest
  path: src/psbt.cpp
  blob: 222fe2cee5f843b91126c16349eff29067a97275
  lines: 622-641
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/psbt.cpp#L622-L641
- pin: PIN-EXT-ext-hashstone-rest
  path: src/psbt.cpp
  blob: 222fe2cee5f843b91126c16349eff29067a97275
  lines: 760-795
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/psbt.cpp#L760-L795
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1637-1648
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1637-L1648
- pin: PIN-EXT-ext-hashstone-rest
  path: src/rpc/rawtransaction.cpp
  blob: 99bd3d53dcaa91a3995955e45705e059dbcf73a6
  lines: 201-217
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/rpc/rawtransaction.cpp#L201-L217
- pin: PIN-EXT-ext-hashstone-rest
  path: src/rpc/rawtransaction.cpp
  blob: 99bd3d53dcaa91a3995955e45705e059dbcf73a6
  lines: 2138-2144
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/rpc/rawtransaction.cpp#L2138-L2144
- pin: PIN-EXT-ext-hashstone-rest
  path: src/wallet/scriptpubkeyman.cpp
  blob: 20353960ef64df7b00be7ffa6457f899d717b1f4
  lines: 1462-1465
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/wallet/scriptpubkeyman.cpp#L1462-L1465
- pin: PIN-EXT-ext-hashstone-rest
  path: src/policy/policy.h
  blob: 6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d
  lines: 102-118
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/policy/policy.h#L102-L118
links:
- type: about
  target: COD-hashstone-pr7-tapscript-c2
- type: cites
  target: GRV-124713
- type: cites
  target: GRV-121998
- type: cites
  target: FND-037255
- type: cites
  target: FND-031605
- type: cites
  target: GRV-119717
- type: cites
  target: FND-195667
---

# Wallet PSBT verification reuses stale precomputed data after signer or UTXO mutation

## What the text says

The PSBT verification helper and precomputation helper both read the current PSBT: verification takes the live unsigned transaction and spent output, while precomputation fills its cache from the current unsigned transaction and UTXO fields. The removal helper may clear a non-witness UTXO when a witness UTXO of version one or higher is present.

## The issue

This is an implementation defect, not a defect in the signature scheme. In the wallet fill path, the cache is built before signing managers and removal run, yet the same cache is used for final verification. An external signing manager can replace the PSBT, changing unsigned fields and UTXOs; removal can clear the non-witness UTXO, changing which UTXO verification reads when the two UTXO fields differ. Verification combines live fields or UTXO with stale commitments, producing a hybrid digest matching neither the original nor final consistent state.

## Does it matter

A crafted PSBT with differing UTXO fields, or one returned changed by an external signer, can be reported complete under that hybrid digest although no consistent precomputation accepts it. The wallet process call then fails its fresh extraction check, returning an internal error instead of a clean incomplete result; no invalid transaction is broadcast by that path.

## What would fix it

Recompute the cache from the current PSBT after signing managers and removal, before final verification. Also verify before removal or reject signer results that change unsigned fields or UTXOs, and compare both UTXO fields before clearing one.

## Words I introduce

hybrid digest: a signature digest formed from the live unsigned transaction fields or spent output of one PSBT state and the cached commitments of another.

# LSE-228768 working notes

Task: TASK-951963, follow-up LEAD-auto-GRV-121998-2.
Question: audit wallet FillPSBT, RPC and node PSBT flows at bitcoin-hashstone/bitcoin PR7
(b469e9c9409301429f46a1fbeda005df702e7ca0) for mutation of unsigned transaction fields or spent
outputs between `PrecomputePSBTData(psbt)` and `PSBTInputSignedAndVerified(psbt, i, &txdata)`,
producing a hybrid sighash.

## Outcome

`finding`, low severity (`finding_type: impl-bug`).
`CWallet::FillPSBT` builds one `PrecomputedTransactionData` at wallet.cpp L2022, passes it to
script-manager filling at L2029-2033, then calls `RemoveUnnecessaryTransactions` at L2041, and
finally calls `PSBTInputSignedAndVerified(..., &txdata)` at L2044-2047 with the same object.
Two operations in that window can change what the final verification reads:

1. `ExternalSigner::SignTransaction` (external_signer.cpp L80-124) decodes the signer PSBT and
   assigns `psbtx = *signer_psbtx` at L124. Called from
   `ExternalSignerScriptPubKeyMan::FillPSBT` (external_signer_scriptpubkeyman.cpp L88-112 at
   L108). This can change unsigned transaction fields (version, locktime, prevouts, sequences,
   outputs) and UTXOs.
2. `RemoveUnnecessaryTransactions` (psbt.cpp L760-795) clears `non_witness_utxo` at L792-794
   whenever all inputs have witness-version >= 1 `witness_utxo` and no ANYONECANPAY, without
   comparing `witness_utxo` to `non_witness_utxo->vout[prev_out]`.

After either, `PSBTInputSignedAndVerified` (psbt.cpp L552-584) resolves the **live** UTXO from
the current PSBT at L558-572 and live `GetUnsignedTx` at L574-578, but passes the stale `txdata`
to `VerifyScript` at L580. `SignatureHashSchnorr` (interpreter.cpp L1637-1648) takes live
version/locktime from the live tx and cached prevouts/amounts/scripts/sequences/outputs from
`txdata` (and live vout[in] under SIGHASH_SINGLE, live prevout/sequence under ANYONECANPAY).
Hence the verifier can compute a digest formed from two different PSBT states.

## Pinned lines checked

Pinned tree: `pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0`
(`PIN-EXT-ext-hashstone-rest`), blob hashes verified with `git hash-object`:

- the PSBT implementation (`psbt.cpp` under `src/`) blob `222fe2cee5f843b91126c16349eff29067a97275`:
  - L267-283 `PSBTInput::GetUTXO`: non_witness_utxo first (with prevout bounds and txid check), else
    witness_utxo.
  - L552-584 `PSBTInputSignedAndVerified`: live UTXO L558-572, live unsigned tx L574-578,
    `VerifyScript` L580 with supplied `txdata` and `MissingDataBehavior::FAIL`.
  - L622-641 `PrecomputePSBTData`: builds unsigned tx from current PSBT and all `GetUTXO` outputs
    (or empty vector), calls `Init(..., true)`.
  - L760-795 `RemoveUnnecessaryTransactions`: drops `non_witness_utxo` based only on witness_utxo
    being a witness program version >=1 and sighash type not ANYONECANPAY.
- the script interpreter implementation (`interpreter.cpp` under `src/script/`) blob `49112ff94aa1f95e4c4afdda35a0b3d1d7162330`:
  - L1637-1648: live tx version/locktime; cached hashes for non-ANYONECANPAY and outputs under ALL.
  - L1602-1623 also read: TAPSCRIPT/TAPSCRIPT_C2 share ext_flag 1; missing-data gate.
- the raw transaction RPC implementation (`rawtransaction.cpp` under `src/rpc/`) blob `99bd3d53dcaa91a3995955e45705e059dbcf73a6`:
  - L201-217 `ProcessPSBT`: precomputes, then signs unsigned inputs.
  - L228-230: runs `RemoveUnnecessaryTransactions` and returns; no later verify in this function.
  - L2138-2144 `descriptorprocesspsbt`: recomputes fresh `PrecomputePSBTData(psbtx)` after
    `ProcessPSBT` before verifying. This is a contrast: stale txdata after removal is not used there.
  - `utxoupdatepsbt` / `finalizepsbt`: finalization path uses fresh precompute in
    `FinalizePSBT` (psbt.cpp L797-815). `AnalyzePSBT` uses a by-value PSBT copy and no removal.
- the wallet script key manager implementation (`scriptpubkeyman.cpp` under `src/wallet/`) blob `20353960ef64df7b00be7ffa6457f899d717b1f4`:
  - L1393-1417 skips signed inputs and reads witness_utxo first only to select the signing provider.
  - L1462-1465 calls `SignPSBTInput(..., &txdata, ...)` with the FillPSBT parameter.
- `src/policy/policy.h` blob `6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d`:
  - L102-118 STANDARD flags include P2MR and TAPSCRIPT_C2, so PSBT verification runs 0xc2 checks.

## Files at the same commit not enumerated in sources.txt

Following the accepted prior-record practice (FND-037255 evidence; GRV-124713 where_it_broke),
these were read as text at the same PR7 commit and their blobs computed with `git hash-object`:

- the wallet implementation (`wallet.cpp` under `src/wallet/`) blob `253fce10619a2c0efaa8b65d8c396fbf1809faff`:
  - L2004-2020 attaches missing non_witness_utxo from mapWallet for unsigned inputs; **before**
    precompute.
  - L2022 `PrecomputePSBTData(psbtx)`.
  - L2029-2033 `for (ScriptPubKeyMan* spk_man : GetAllScriptPubKeyMans()) spk_man->FillPSBT(psbtx, txdata, ...)`.
  - L2041 `RemoveUnnecessaryTransactions(psbtx)`.
  - L2044-2047 complete loop calling `PSBTInputSignedAndVerified(psbtx, i, &txdata)` with the
    pre-loop/pre-removal txdata.
- the external signer implementation (`external_signer.cpp` under `src/`) blob `cb49cedc69c244c14d9b95d553b10f461eb3f4e2`:
  - L80-124: serializes psbt, checks fingerprint present among inputs, runs subprocess, decodes
    returned base64 PSBT, then L124 `psbtx = *signer_psbtx;` with no transaction-id comparison or
    merge.
- the external signer script key manager implementation (`external_signer_scriptpubkeyman.cpp` under `src/wallet/`) blob `96f1ee6cfcc03e1ea1afb2aaea1aa0b100d34f39`:
  - L88-112: when options.sign is true and not already signed, calls
    `signer->SignTransaction(psbt, failure_reason)` at L108; optionally `FinalizePSBT(psbt)` at L112.
    That finalization does recompute fresh txdata internally, but `CWallet::FillPSBT` afterwards
    still runs Remove and its final verify with the old txdata.
- the wallet spend RPC implementation (`spend.cpp` under `src/wallet/rpc/`) blob `8ebe3adf55c299d4ff420776b81590a0cb2afde9`:
  - `walletprocesspsbt` L1713 calls `FillPSBT(..., complete)`; L1723 if complete then
    `CHECK_NONFATAL(FinalizeAndExtractPSBT(psbtx, mtx))` at L1726. Fresh extraction recomputes
    txdata and rejects the hybrid, causing the nonfatal internal check.
  - `FinishTransaction` L121-128 overwrites complete with `FinalizeAndExtractPSBT`, so send commits
    only after a fresh check. `walletcreatefundedpsbt` L1182-1189 fills with sign=false and does
    not return complete.

## Why the hybrid follows

Path A (external signer replacement):
- Original PSBT state S0: tx T0, outputs U0. txdata D0 = commitments(T0, U0).
- Signer returns state S1: tx T1, outputs U1.
- Fill final verify uses live T1/U1 plus stale D0.
- Original-consistent digest would be digest(T0, U0, D0); final-consistent fresh digest would be
  digest(T1, U1, D1 = commitments(T1,U1)). Live T1 fields with D0 hashes differ from both.
- Model `mutation_window.py` prints:
  - original `116537ad68273cd3c87dd40df77b2d65352dd5e130ebbdb8ed519107d4753d70`
  - final fresh `ad5e5c81d23a8857f6f58360a6f918d9c7d62bee195992eac16460a65e03e81c`
  - stale hybrid `27a5d18e0794cdd2b44a7095dcc6d1276b00015e53f7c9818aa649fe1b7a5dfb`

Path B (RemoveUnnecessaryTransactions):
- Pre-remove state has non_witness_utxo A and witness_utxo B, A != B. Precompute uses A.
- Remove clears A; final verify's live UTXO is B (psbt.cpp L568-569), still passing txdata built
  from A.
- Verify runs B's script while spent amount/script hashes in the digest come from A. Fresh
  precompute on the final PSBT hashes B; before removal a consistent check with live A would hash
  A and run A. Hybrid differs from both.
- Model output:
  - before-strip consistent `f42de26a26c3354958ddb9c3e2550c3c496dca66569f3525a1c77ebd2c2ed4a6`
  - final fresh `38b2d1bf4efb5e60cf5073b0f75e5b73157a1125d50715f2687a2626fb494565`
  - stale hybrid `60f4609589c451f765a47d0d55835b043f24481077565ac3a817bff47555985d`

## Other flows checked

- `ProcessPSBT` (`rawtransaction.cpp` L155-231): precompute L201, sign loop L207-221, output
  metadata update L224-226, remove L228-230, return. No verification after mutation in this
  function; `descriptorprocesspsbt` recomputes fresh at L2140. `utxoupdatepsbt` only updates UTXOs
  and does not verify. `finalizepsbt` calls `FinalizeAndExtractPSBT`, which calls `FinalizePSBT`
  with fresh `PrecomputePSBTData` at psbt.cpp L804.
- `AnalyzePSBT` (`psbt.cpp` under `src/node/`, not pinned, read as text): takes `PartiallySignedTransaction`
  by value, precomputes at L35, verifies at L70/L75, and its size loop passes nullptr at L134; no
  caller mutation between precompute and verify in the pinned traces/required prior GRV-124713.
- `FinalizePSBT` (`psbt.cpp` L797-816): fresh precompute at L804, calls `SignPSBTInput` per input;
  no Remove inside. Its `SignPSBTInput` can write witness_utxo from txid-checked non_witness
  (same output used in precompute), safe when equal; external signer mutation happens before
  entering this fresh finalize, so this call itself uses matching new txdata.
- `feebumper::CreateRateBumpTransaction` (`feebumper.cpp` L200-235): builds tx and calls
  `txdata.Init(*tx, std::move(spent_outputs), true)` once; no mutation between Init and the
  TransactionSignatureChecker use at L233; not a PSBT path.
- `DescriptorScriptPubKeyMan::FillPSBT`: reads witness_utxo first only to choose provider; if it
  signs, `SignPSBTInput` early verification and signature creator use the txdata from the pre-loop
  PSBT and write witness_utxo from txid-checked utxo (same output used in precompute).
  Remove only changes effective UTXO when witness_utxo disagrees with non_witness_utxo; a non-final
  input is skipped from later? No, if a finalized input with disagreement is skipped by FillPSBT,
  then Remove change still triggers stale verify for that input.

## Prior / duplicate assessment

- Required prior records were read (FND-186932, FND-189921, FND-192584, FND-192724, FND-193056,
  FND-193687, GRV-119717, GRV-120466, GRV-124713, GRV-124849, GRV-126018). Relevant mandated one:
  GRV-124713 enumerated call sites and null vs non-null txdata but did not examine post-precompute
  mutation.
- Parent GRV-121998 established the equal-input 0xc2 sighash identity and explicitly left the
  mutation-after-precompute hybrid as a follow-up, not a demonstrated defect.
- FND-037255 already reports `RemoveUnnecessaryTransactions` stripping an authentic
  non_witness_utxo while retaining a mismatched witness_utxo, and mentions the CWallet FillPSBT
  pattern and already-finalized inputs. It does not report stale `PrecomputedTransactionData`
  being passed to final verification after the strip producing a hybrid digest.
- FND-031605 already reports `ExternalSigner::SignTransaction` replacing psbtx without checking
  transaction id or merging, and its reviews note committing paths re-finalize fresh. It does not
  report that `CWallet::FillPSBT` then verifies the replaced PSBT with the pre-replacement txdata.
- Therefore this is the next defect along at the verification contract, not an answer already
  given by one record. The fix differs too: recomputing txdata in `CWallet::FillPSBT` after
  managers/removal preserves the verification invariant even if signer replacement or removal
  behavior is changed separately.

## Limitations / decisive boundaries

- Static C++ read; no node binary was built or run. Model only demonstrates digest field
  composition, not real P-521/SHRINCS signature generation. A real hybrid witness would need the
  PSBT creator to sign the hybrid digest with the key committed by the live script (e.g. a P2MR
  witness leaf), which is outside the check.
- Actual exposure is bounded: `walletprocesspsbt` recomputes fresh in
  `FinalizeAndExtractPSBT` and hits `CHECK_NONFATAL` on the hybrid, and `send`'s
  `FinishTransaction` also re-finalizes fresh before commit. No invalid transaction was shown to be
  broadcast; severity kept low.
- `need-sources` was not used: the necessary files outside sources.txt exist in the pinned PR7
  tree and were readable as text, with exact blobs computed; the pinned files themselves establish
  the verification/removal/precompute contract.
- Re-check script kept at `mutation_window.py`; run with `python3 -I`.

## Solver note for follow-up record

No further follow-ups per terminal task instruction.


## Script mutation_window.py

```python
#!/usr/bin/env python3
"""Model the stale-txdata verification window in CWallet::FillPSBT at PR7.

Not contributor code. Reproduces only the field selection visible in
src/psbt.cpp (PrecomputePSBTData/GetUTXO, RemoveUnnecessaryTransactions,
PSBTInputSignedAndVerified) and src/script/interpreter.cpp
(SignatureHashSchnorr) and checks that a live/stale mixture yields a digest
equal to neither the original nor the final consistent state.

Run with: python3 -I mutation_window.py
"""
import hashlib
import json

def sha(b):
    return hashlib.sha256(b).hexdigest()

def h_u32(x):
    return x.to_bytes(4, "little")

def spent_hashes(utxos):
    amounts = b"".join(u["value"].to_bytes(8, "little", signed=True) for u in utxos)
    scripts = b"".join(bytes([len(u["script"])]) + u["script"] for u in utxos)
    return sha(amounts), sha(scripts)

def precompute(tx, utxos):
    # Simplified single-input commitments; the live fields (version, locktime,
    # tapleaf hash) are filled in by the checker, as in SignatureHashSchnorr.
    h_amounts, h_scripts = spent_hashes(utxos)
    return {
        "sha_prevouts": sha(tx["prevout"]),
        "sha_sequences": sha(h_u32(tx["sequence"])),
        "sha_outputs": sha(tx["outputs"].encode()),
        "sha_amounts": h_amounts,
        "sha_scriptpubkeys": h_scripts,
    }

def digest(tx_live, tapleaf_live, txdata):
    # The parts of the BIP341/0xc2 message that decide the three cases:
    # live version/locktime/tapleaf and the precomputed spent-data hashes.
    m = b"".join([
        h_u32(tx_live["version"]),
        h_u32(tx_live["locktime"]),
        bytes.fromhex(txdata["sha_prevouts"]),
        bytes.fromhex(txdata["sha_sequences"]),
        bytes.fromhex(txdata["sha_outputs"]),
        bytes.fromhex(txdata["sha_amounts"]),
        bytes.fromhex(txdata["sha_scriptpubkeys"]),
        bytes.fromhex(sha(tapleaf_live)),
    ])
    return sha(m)

def main():
    # Path A: ExternalSigner::SignTransaction replaces psbtx after
    # PrecomputePSBTData (wallet.cpp 2022 -> external_signer.cpp 124 ->
    # wallet.cpp 2046 verify).
    old_tx = {"version": 2, "locktime": 0, "prevout": b"\x01"*36,
              "sequence": 0xffffffff, "outputs": "old-output"}
    new_tx = {"version": 3, "locktime": 17, "prevout": b"\x02"*36,
              "sequence": 0xfffffffd, "outputs": "new-output"}
    old_utxos = [{"value": 10_0000_0000, "script": b"\x51" + b"A"*32}]
    new_utxos = [{"value": 1_0000_0000, "script": b"\x51" + b"B"*32}]
    leaf_old = b"leaf-old"
    leaf_new = b"leaf-new"

    td_old = precompute(old_tx, old_utxos)
    td_new = precompute(new_tx, new_utxos)
    d_original = digest(old_tx, leaf_old, td_old)
    d_final = digest(new_tx, leaf_new, td_new)
    d_stale_hybrid = digest(new_tx, leaf_new, td_old)  # live psbt, stale txdata

    # Path B: RemoveUnnecessaryTransactions clears non_witness_utxo after
    # PrecomputePSBTData; witness_utxo differs. GetUTXO used the non-witness
    # output at precompute time; live PSBTInputSignedAndVerified reads the
    # witness output after the strip, while still passing the old txdata.
    tx = {"version": 2, "locktime": 0, "prevout": b"\x03"*36,
          "sequence": 0xffffffff, "outputs": "same-output"}
    non_witness_utxo = [{"value": 10_0000_0000, "script": b"\x52" + b"C"*32}]
    witness_utxo = [{"value": 1_0000_0000, "script": b"\x52" + b"D"*32}]
    leaf_non_witness = b"leaf-C"
    leaf_witness = b"leaf-D"

    td_before_strip = precompute(tx, non_witness_utxo)
    td_fresh_after_strip = precompute(tx, witness_utxo)
    b_before = digest(tx, leaf_non_witness, td_before_strip)
    b_final = digest(tx, leaf_witness, td_fresh_after_strip)
    b_stale_hybrid = digest(tx, leaf_witness, td_before_strip)

    result = {
        "external_signer": {
            "original": d_original,
            "final_fresh": d_final,
            "stale_txdata_verify": d_stale_hybrid,
            "hybrid_differs_from_original": d_stale_hybrid != d_original,
            "hybrid_differs_from_final": d_stale_hybrid != d_final,
        },
        "remove_unnecessary_transactions": {
            "before_strip_consistent": b_before,
            "final_fresh": b_final,
            "stale_txdata_verify": b_stale_hybrid,
            "hybrid_differs_from_original": b_stale_hybrid != b_before,
            "hybrid_differs_from_final": b_stale_hybrid != b_final,
        },
    }
    print(json.dumps(result, indent=2))
    assert result["external_signer"]["hybrid_differs_from_original"]
    assert result["external_signer"]["hybrid_differs_from_final"]
    assert result["remove_unnecessary_transactions"]["hybrid_differs_from_original"]
    assert result["remove_unnecessary_transactions"]["hybrid_differs_from_final"]

if __name__ == "__main__":
    main()
```
