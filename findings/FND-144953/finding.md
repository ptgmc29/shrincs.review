---
id: "FND-144953"
type: "finding"
title: "P2MR dust null result omits prior finding and Taproot directionality"
summary: "Refutes GRV-091950's 'No defect' conclusion at PIN-R4-net-node (d8b78453): GetDustThreshold prices P2MR at 330 sat (67 vB), whereas every standard signature-locked P2MR spend exceeds 67 vB (101/201/1508 vB -> 432/732/4653 sat), already documented in FND-000712."
authors: [12143774]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-938129"
lease: "LSE-165227"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: this discrepancy record refutes merged null-result GRV-091950 (confirming MIS-002912) by showing its 'No defect' conclusion overlooks the already-recorded policy discrepancy in FND-000712 and the directional difference between Taproot and P2MR under GetDustThreshold's own dust definition."
claim: "Merged null-result record GRV-091950 (TASK-112674, subject SPC-net-node-p2mr-standardness) concludes 'No defect' for GetDustThreshold's 67-vbyte P2WPKH input estimate on P2MR outputs by analogizing P2MR to P2WSH and Taproot and citing the opaque Merkle root. That conclusion contradicts the pinned code at PIN-R4-net-node (commit d8b78453361927175ce9c3c4465bd9294659f26a) and omits existing finding FND-000712. In src/policy/policy.cpp:29-32, GetDustThreshold defines dust as an output whose spend fee exceeds its value, and lines 50-58 explicitly justify keeping the 67-vbyte P2WPKH estimate for SegWit v1 Taproot because Taproot's minimum key-path satisfaction (~57.5 vB, 58 vB ceiling, 303 sat) is smaller than 67 vB (so 67 vB errs conservatively). By contrast, P2MR has no key path, and depth-0 single-leaf trees (1-byte control block) bypass script execution as anyone-can-spend and are non-standard (src/script/interpreter.cpp:2270-2277; doc/p2mr-pqc.md:57-59). Every standard signature-locked P2MR spend therefore requires a control block of at least 33 bytes and exceeds 67 vB: dual clean-room serialization gives 401 WU / 101 vB (432 sat) for a P-521 ECC leaf (0xc4), 803 WU / 201 vB (732 sat) for a minimum stateful SHRINCS leaf (0xc2, 548+1 B sig), and 6032 WU / 1508 vB (4653 sat) for a stateless SHRINCS leaf (0xc2, 5777+1 B sig) at DUST_RELAY_TX_FEE = 3000 sat/kvB (src/policy/policy.h:68), versus the 330 sat threshold ((43 + 67) * 3) enforced by IsDust (src/policy/policy.cpp:66-69). While an opaque Merkle root explains why leaf-exact pricing is unavailable at output creation, it does not make 330 sat satisfy the stated dust rule for signature-locked P2MR outputs; GRV-091950 should have identified FND-000712 instead of recording an unconditional 'No defect' null result."
targets:
  - "GRV-091950"
  - "SPC-net-node-p2mr-standardness"
assumptions:
  - "Static read-only inspection of merged records graveyard/GRV-091950.md and findings/FND-000712/finding.md and pinned shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R4-net-node); no repository or contributor code was compiled or executed."
  - "Default dust relay feerate DUST_RELAY_TX_FEE = 3000 sat/kvB (src/policy/policy.h:68), WITNESS_SCALE_FACTOR = 4, and standard single-signature two-leaf P2MR spends (control block 33 bytes, no annex)."
evidence: "Two independent clean-room stdlib python3 -I computations (Engine A: byte-level CTxOut, CTxIn, and CScriptWitness serialization with CompactSize framing; Engine B: closed-form weight arithmetic from pinned constants in src/policy/policy.cpp, src/policy/policy.h, src/crypto/shrincs.h, src/crypto/p521.h, and src/script/interpreter.h) produced exact bit-for-bit agreement on every size and threshold: 43-byte P2MR CTxOut, 67-vB policy input estimate (32+4+1+(107//4)+4) yielding 330 sat at 3000 sat/kvB; Taproot key-path input 230 WU = 58 vB ceil (57 vB floor) -> 303 sat (300 sat floor), strictly below 330 sat; P2MR P-521 ECC leaf (132 B sig, 68 B script, 33 B control, 237 B witness) 401 WU = 101 vB ceil (100 vB floor) -> 432 sat (429 sat floor); P2MR minimum stateful SHRINCS leaf (549 B sig including mandatory non-default hashtype byte at interpreter.cpp:1936-1939, 51 B script, 33 B control, 639 B witness) 803 WU = 201 vB ceil (200 vB floor) -> 732 sat (729 sat floor); P2MR stateless SHRINCS leaf (5778 B sig, 51 B script, 33 B control, 5868 B witness) 6032 WU = 1508 vB exact -> 4653 sat. All three spends satisfy P2MR standardness checks at src/policy/policy.cpp:321-341 and src/script/interpreter.h:295."
finder_confidence: 0.99
prior_art: "Confirms MIS-002912 against merged null result GRV-091950; consistent with already-merged finding FND-000712 (which documents the underlying P2MR dust underpricing discrepancy on SPC-net-node-p2mr-standardness and COD-net-node-p2mr-output-policy). Verified zero prior findings targeting GRV-091950 or MIS-002912 on upstream/main."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/policy/policy.cpp"
    blob: "5b73ce16ea5c0997fbb3f04a478d46bb83a5b9b1"
    lines: "27-69"
    symbol: "GetDustThreshold and IsDust (dust rule, Taproot note, 67-vB branch)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.cpp#L27-L69"
  - pin: "PIN-R4-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "63-68"
    symbol: "DUST_RELAY_TX_FEE (3000 sat/kvB)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L63-L68"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/shrincs.h"
    blob: "16941605aee7d1070b8108bc58901f2144aadc83"
    lines: "23-31"
    symbol: "PUBKEY_SIZE, STATEFUL_SIGNATURE_SIZE_MIN, STATELESS_SIGNATURE_SIZE"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.h#L23-L31"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2258-2292"
    symbol: "VerifyWitnessProgram P2MR control-block and depth-0 check"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2258-L2292"
evidence_receipts:
  - claim: "src/policy/policy.cpp:27-69 defines dust by spend-fee > value (L29-32), notes 67 vB is conservative for Taproot key-path spends (L50-53), and applies 32+4+1+(107/4)+4 = 67 vB to every witness program (L55-58), yielding 330 sat for a 43-byte P2MR CTxOut."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static inspection at commit d8b78453361927175ce9c3c4465bd9294659f26a; verified arithmetic via dual clean-room python3 -I scripts."
  - claim: "src/policy/policy.h:63-68 sets DUST_RELAY_TX_FEE = 3000 sat/kvB."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Direct inspection of pinned header."
  - claim: "src/crypto/shrincs.h:23-31 defines PUBKEY_SIZE = 48, STATEFUL_SIGNATURE_SIZE_MIN = 548, and STATELESS_SIGNATURE_SIZE = 5777, producing 201 vB (732 sat) and 1508 vB (4653 sat) P2MR inputs with the mandatory hashtype byte (interpreter.cpp:1936-1939)."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Dual clean-room python3 -I byte-level and closed-form calculations."
  - claim: "src/script/interpreter.cpp:2258-2292 requires a 1+32m control block and treats depth-0 (m=0, 1 byte) as anyone-can-spend and non-standard, so every standard signature-locked P2MR spend has m>=1 (control block >= 33 bytes) and exceeds 67 vB (min 101 vB / 432 sat for P-521 ECC)."
    pin_index: 3
    method: "derivation"
    result: "supports"
    limitations: "Static inspection of interpreter.cpp:2258-2292 and doc/p2mr-pqc.md:44-66,212-217 plus dual clean-room python3 -I weight calculation."
links:
  - type: "cites"
    target: "GRV-091950"
    note: "Refutes GRV-091950's 'No defect' conclusion on TASK-112674 (confirming MIS-002912)."
  - type: "about"
    target: "SPC-net-node-p2mr-standardness"
    note: "Required graveyard subject link for GRV-091950."
  - type: "cites"
    target: "FND-000712"
    note: "Existing finding documenting the P2MR dust-threshold underpricing discrepancy at PIN-R1-net-node / PIN-R4-net-node (commit d8b78453)."
follow_ups: []
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

The prior null-result record checks why `GetDustThreshold` (`src/policy/policy.cpp:46-64`) underestimates the spend cost of stateless SHRINCS P2MR outputs (`src/crypto/shrincs.h:29`). It concludes `"No defect"`, arguing that `GetDustThreshold` intentionally applies the same 67-vbyte P2WPKH input estimate to every witness program (including P2WSH, Taproot, and P2MR) because the spending script is hidden behind a 32-byte hash at output creation.

## The issue

That unconditional `"No defect"` conclusion contradicts the node's own dust rule in `src/policy/policy.cpp:29-58` and omits an earlier accepted finding on the same code. Lines 29-32 define dust as an output whose spend fee exceeds its value, and lines 50-53 keep the 67-vbyte estimate for Taproot only because Taproot's minimum key-path spend (`58` vB / `303` sat) is smaller than 67 vB. P2MR has no key path, and depth-0 single-leaf trees are non-standard anyone-can-spend (`src/script/interpreter.cpp:2270-2277`). Every standard signature-locked P2MR spend therefore requires at least a 33-byte control block and exceeds 67 vB: `101` vB (`432` sat) for P-521 ECC, `201` vB (`732` sat) for minimum stateful SHRINCS, and `1508` vB (`4653` sat) for stateless SHRINCS, versus the `330` sat threshold enforced by `IsDust`.

## Does it matter

Yes for record accuracy (informational severity): marking a documented relay-policy discrepancy as `"No defect"` without citing the prior finding can mislead readers into treating P2MR's 330-sat floor as consistent with Taproot's conservative margin.

## What would fix it

Replace the unconditional `"No defect"` conclusion with an already-known reference to the prior P2MR dust finding and note the Taproot-vs-P2MR spend-size directionality.

## Words I introduce

- **anti-conservative**: an estimate that errs below the true spend cost (allowing uneconomic outputs to pass `IsDust`), the opposite direction from Taproot's key-path margin.

## Detailed verification against pinned source (`d8b78453361927175ce9c3c4465bd9294659f26a`)

1. **Stated dust rule and Taproot directionality (`src/policy/policy.cpp:27-69`, `src/policy/policy.h:63-68`):**
   - `GetDustThreshold` states at lines 29-32: *"If you'd pay more in fees than the value of the output to spend something, then we consider it dust."*
   - Lines 50-53 explicitly explain why the 67-vbyte P2WPKH input estimate (`32 + 4 + 1 + (107 / WITNESS_SCALE_FACTOR) + 4 = 67` at line 58) was kept for SegWit v1 Taproot: *"For Segwit v1 Taproot outputs the minimum satisfaction is lower (a single BIP340 signature) but this computation was kept to not further reduce the dust level."* That choice is conservative for Taproot (`230 WU = 58 vB` ceiling / `57 vB` floor -> `303 sat` / `300 sat`, strictly below `330 sat`).
   - For a 34-byte P2MR `scriptPubKey` (`OP_2 PUSH32 <32-byte root>`), `GetSerializeSize(txout) = 8 + 1 + 34 = 43` bytes, so `GetDustThreshold` returns `(43 + 67) * 3000 / 1000 = 330 sat`, and `IsDust` (`policy.cpp:66-69`) treats any P2MR output `>= 330 sat` as non-dust.

2. **Every standard signature-locked P2MR spend exceeds 67 vB (`src/script/interpreter.cpp:1936-1943,2258-2292`, `src/script/interpreter.h:288-319`, `src/crypto/shrincs.h:23-31`, `src/crypto/p521.h:28-32`, `doc/p2mr-pqc.md:44-66,212-217`):**
   - P2MR has no key-path spend (`doc/p2mr-pqc.md:44-66`).
   - A depth-0 tree (`m = 0`, 1-byte control block) does not execute the leaf script — it is anyone-can-spend and rejected as non-standard (`interpreter.cpp:2270-2277`, `doc/p2mr-pqc.md:57-59`).
   - Every standard signature-locked P2MR spend therefore requires `m >= 1` (control block `>= 33` bytes) and a script leaf (`0xc4` ECC or `0xc2` PQC):
     - **P-521 ECC leaf (`0xc4`):** 132-byte `SIGHASH_DEFAULT` signature (`p521.h:32`, `interpreter.h:301-302`), 68-byte script (`<push66> <66B pk> OP_CHECKSIG`), 33-byte control block.
     - **Minimum stateful SHRINCS leaf (`0xc2`):** 548-byte signature (`shrincs.h:26`) + 1 mandatory non-default hashtype byte (`interpreter.cpp:1936-1939`) = 549 bytes, 51-byte script (`<push49> <0x01 || 48B pk> OP_CHECKSIG`, `interpreter.h:289,292`), 33-byte control block.
     - **Stateless SHRINCS leaf (`0xc2`):** 5777-byte signature (`shrincs.h:29`) + 1 mandatory hashtype byte = 5778 bytes, 51-byte script, 33-byte control block.
   - All three spends satisfy P2MR standardness checks (`src/policy/policy.cpp:321-341`, `src/script/interpreter.h:295` `MAX_P2MR_PQC_SCRIPT_ELEMENT_SIZE = 6000`).

3. **Dual independent clean-room `python3 -I` verification:**
   Engine A (explicit byte-level `CTxOut`/`CTxIn`/`CScriptWitness` serialization with Bitcoin `CompactSize`) and Engine B (independent closed-form formula decomposition from pinned constants) matched identically across every case (`41` non-witness input bytes, `43`-byte P2MR `CTxOut`, `DUST_RELAY_TX_FEE = 3000 sat/kvB`):

   | Spend type | Witness bytes | Weight (WU) | Input vB (ceil / floor) | Dust at 3000 sat/kvB (ceil / floor) | vs 330 sat policy |
   |---|---:|---:|---:|---:|---|
   | Taproot key-path (`64 B` sig) | 66 | 230 | 58 / 57 | 303 / 300 sat | Below 330 (conservative) |
   | P2MR P-521 ECC leaf (`0xc4`) | 237 | 401 | 101 / 100 | 432 / 429 sat | Above 330 (underpriced) |
   | P2MR min stateful SHRINCS (`0xc2`) | 639 | 803 | 201 / 200 | 732 / 729 sat | Above 330 (underpriced) |
   | P2MR stateless SHRINCS (`0xc2`) | 5868 | 6032 | 1508 / 1508 | 4653 / 4653 sat | Above 330 (underpriced) |

4. **Prior finding `FND-000712` omitted by `GRV-091950`:**
   - `FND-000712` already documents this exact discrepancy (`330 sat` vs `432 / 732 / 4653 sat`) on commit `d8b78453361927175ce9c3c4465bd9294659f26a` and target `SPC-net-node-p2mr-standardness`.
   - `GRV-091950` cites only `FND-004666` and records `reason_code: "claim-survived"` ("No defect") without citing or refuting `FND-000712`. While the opaque Merkle root explains why leaf-specific pricing is not available at output creation, it does not make `330 sat` satisfy `policy.cpp:29-32` for signature-locked P2MR outputs.
