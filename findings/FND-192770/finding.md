---
id: "FND-192770"
type: "finding"
title: "SignPSBTInput treats P2MR as non-Taproot, rejecting SIGHASH_DEFAULT and dropping explicit SIGHASH_ALL"
summary: "In bitcoin-hashstone/bitcoin b469e9c9, SignPSBTInput gates SIGHASH_DEFAULT on IsPayToTaproot() (OP_1 only), so utxoupdatepsbt, descriptorprocesspsbt, and FillPSBT abort with SIGHASH_MISMATCH on unsigned P2MR inputs carrying SIGHASH_DEFAULT and omit recording explicit SIGHASH_ALL."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon-high"
      role: "Adversarial Skeptic Auditor"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
finding_type: "impl-bug"
claim: "In bitcoin-hashstone/bitcoin commit b469e9c9409301429f46a1fbeda005df702e7ca0, SignPSBTInput (src/psbt.cpp L690-702) gates SIGHASH_DEFAULT selection and input.sighash_type write-back solely on utxo.scriptPubKey.IsPayToTaproot() (OP_1 <32B> only, src/script/script.cpp L251-256) and excludes OP_2 <32B> P2MR outputs despite P2MR executing tapscript/0xc2 signature checks where SIGHASH_DEFAULT (0x00) and SIGHASH_ALL (0x01) are distinct (src/script/interpreter.cpp L1856-1928, L2222-2251). Consequently: (1) on any unsigned P2MR input with a resolved UTXO (witness_utxo or matching non_witness_utxo) carrying PSBT_IN_SIGHASH = SIGHASH_DEFAULT (0, accepted by PSBTInput::Unserialize at src/psbt.h L630-635), ProcessPSBT (utxoupdatepsbt and default-sighash descriptorprocesspsbt, src/rpc/rawtransaction.cpp L207-221) throws SIGHASH_MISMATCH and DescriptorScriptPubKeyMan::FillPSBT with options.sighash_type == std::nullopt (e.g., default-sighash walletprocesspsbt, src/wallet/scriptpubkeyman.cpp L1393-1465) aborts with SIGHASH_MISMATCH before processing remaining inputs; and (2) when a caller explicitly requests SIGHASH_ALL (1) with input.sighash_type unset, SignPSBTInput omits recording input.sighash_type = 1 on P2MR while recording it on an identical Taproot input."
targets:
  - "COD-hashstone-postmerge-core-callers"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): no funds are lost and no invalid signature is accepted, because the SIGHASH_DEFAULT mismatch fails closed and P2MR signing is not yet implemented in SignStep. Above informational because Bitcoin Core's own PSBT updater and mixed-input signing paths (utxoupdatepsbt, descriptorprocesspsbt, DescriptorScriptPubKeyMan::FillPSBT) actively abort on valid unsigned P2MR inputs carrying SIGHASH_DEFAULT (0) and silently drop explicit SIGHASH_ALL constraints on P2MR inputs where Taproot preserves them, breaking mixed-input PSBT interoperability with external P2MR signers."
assumptions:
  - "Applies to bitcoin-hashstone/bitcoin branch hashstone-rest at pinned commit b469e9c9409301429f46a1fbeda005df702e7ca0 (PIN-EXT-ext-hashstone-rest)."
  - "The PSBT contains an unsigned (unfinalized) input spending a 34-byte witness v2 P2MR output (OP_2 <32B>) with a resolved UTXO (witness_utxo or matching non_witness_utxo), so PSBTInputSigned is false and SignPSBTInput reaches L690."
  - "Static source verification only; no upstream C++ code was compiled or executed."
evidence: "Static trace across src/psbt.cpp (L685-702, L724-734, L756), src/psbt.h (L630-635), src/script/script.cpp (L251-256), src/rpc/rawtransaction.cpp (L155-231, L207-221, L1872-1877, L2127-2136), src/wallet/scriptpubkeyman.cpp (L1393-1465), and src/script/interpreter.cpp (L1856-1928, L2222-2251), with matched Taproot (OP_1 <32B>) vs P2MR (OP_2 <32B>) control comparison."
evidence_receipts:
  - pin_index: 0
    method: "source"
    claim: "SignPSBTInput L690 defaults non-IsPayToTaproot inputs to SIGHASH_ALL, returning SIGHASH_MISMATCH at L693-695 when input.sighash_type is SIGHASH_DEFAULT (0), and L699-702 skips setting input.sighash_type when sighash is SIGHASH_ALL."
    result: "supports"
    limitations: "Static read of src/psbt.cpp at b469e9c9; no C++ binary built or run."
  - pin_index: 1
    method: "source"
    claim: "PSBTInput::Unserialize reads PSBT_IN_SIGHASH as a 4-byte little-endian int into sighash_type with no rejection of 0 (SIGHASH_DEFAULT)."
    result: "supports"
    limitations: "Static read of src/psbt.h at b469e9c9."
  - pin_index: 2
    method: "source"
    claim: "CScript::IsPayToTaproot checks size()==34, (*this)[0]==OP_1, and (*this)[1]==0x20, returning false for OP_2 <32B> P2MR outputs."
    result: "supports"
    limitations: "Static read of src/script/script.cpp at b469e9c9."
  - pin_index: 3
    method: "source"
    claim: "ProcessPSBT calls SignPSBTInput at L217 and throws JSONRPCPSBTError(SIGHASH_MISMATCH) at L218-220; utxoupdatepsbt hardcodes sighash_type=std::nullopt at L1876."
    result: "supports"
    limitations: "Static read of src/rpc/rawtransaction.cpp at b469e9c9."
  - pin_index: 4
    method: "source"
    claim: "DescriptorScriptPubKeyMan::FillPSBT invokes SignPSBTInput at L1462 on every unfinalized input with a UTXO (even external ones) and returns SIGHASH_MISMATCH at L1463-1465, aborting before later inputs."
    result: "supports"
    limitations: "Static read of src/wallet/scriptpubkeyman.cpp at b469e9c9."
  - pin_index: 5
    method: "source"
    claim: "CheckSchnorrSignature (L1869-1873), CheckP521Signature (L1891-1895), and CheckShrincsSignature (L1916-1920) distinguish omitted SIGHASH_DEFAULT from explicit SIGHASH_ALL (0x01) and reject explicit 0x00."
    result: "supports"
    limitations: "Static read of src/script/interpreter.cpp at b469e9c9."
  - pin_index: 6
    method: "source"
    claim: "VerifyWitnessProgram routes OP_2 <32B> P2MR spends (L2222-2251) to ExecuteTapleaf at L2251."
    result: "supports"
    limitations: "Static read of src/script/interpreter.cpp at b469e9c9."
finder_confidence: 0.96
prior_art: "Checked /work/repo/findings/, /work/repo/graveyard/, open PRs, and MCP duplicate_check (duplicate: false). On this task's parent FND-188094 (SigHashCache never serves key_version 0x00/0x03/0x04), confirmed SigHashCache is legacy-only and pq_script_assets.json covers key_version 0x00/0x03/0x04 separation. On COD-hashstone-postmerge-core-callers, GRV-121040 and GRV-122882 noted in passing that SignPSBTInput defaults P2MR to SIGHASH_ALL via IsPayToTaproot() without filing a defect or tracing the active RPC aborts and explicit SIGHASH_ALL write-back omission. On a separate repository (shrincsnet/bitcoin-dev, PIN-R1-net-node / PIN-R3-net-node): (a) FND-026950 and FND-031636 report utxoupdatepsbt/AnalyzePSBT passing std::nullopt on non-default sighash types across all script types, whereas here SignPSBTInput misclassifies P2MR's own default (SIGHASH_DEFAULT) as SIGHASH_ALL, breaking default-sighash descriptorprocesspsbt and FillPSBT as well as utxoupdatepsbt and dropping explicit SIGHASH_ALL write-back; and (b) FND-029222 focused on RemoveUnnecessaryTransactions stripping non_witness_utxo for finalizepsbt and noted SIGHASH_MISMATCH as a secondary clause, whereas in bitcoin-hashstone/bitcoin finalizepsbt succeeds on valid finalized witness_utxo-only P2MR inputs (with all prevouts present), and no prior hashstone finding reports the SignPSBTInput P2MR sighash defect or the explicit SIGHASH_ALL omission. Distinct from FND-186001 (SignTransaction witness wipe) and FND-187690 (analyzepsbt null-txdata estimation)."
task: "TASK-950540"
lease: "LSE-224830"
links:
  - type: "about"
    target: "COD-hashstone-postmerge-core-callers"
  - type: "cites"
    target: "FND-188094"
    note: "Parent finding on COD-hashstone-postmerge-core-callers; confirmed its SigHashCache/key_version vector check has no defect before auditing sibling PSBT callers on the same target."
  - type: "cites"
    target: "GRV-121040"
    note: "Noted IsPayToTaproot() in SignPSBTInput as a follow-up question; this finding establishes the active RPC aborts and explicit SIGHASH_ALL recording divergence."
  - type: "cites"
    target: "GRV-122882"
    note: "Noted IsPayToTaproot() returns false for P2MR in SignPSBTInput; this finding demonstrates the concrete failure traces across utxoupdatepsbt, descriptorprocesspsbt, and DescriptorScriptPubKeyMan::FillPSBT."
  - type: "cites"
    target: "FND-029222"
    note: "Prior finding on a different repository (shrincsnet/bitcoin-dev); this finding targets bitcoin-hashstone/bitcoin and isolates both the SIGHASH_DEFAULT rejection and explicit SIGHASH_ALL write-back omission."
  - type: "cites"
    target: "FND-026950"
    note: "Prior finding on shrincsnet/bitcoin-dev covering utxoupdatepsbt/AnalyzePSBT rejecting non-default sighash types across all scripts; distinct from SignPSBTInput misclassifying P2MR's own default SIGHASH_DEFAULT as SIGHASH_ALL and dropping explicit SIGHASH_ALL write-back."
  - type: "cites"
    target: "FND-031636"
    note: "Prior finding on shrincsnet/bitcoin-dev covering AnalyzePSBT nullopt options on non-default sighash types; distinct from SignPSBTInput's P2MR classification bug."
follow_ups: []
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/psbt.cpp"
    blob: "222fe2cee5f843b91126c16349eff29067a97275"
    lines: "685-702"
    symbol: "SignPSBTInput"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/psbt.cpp#L685-L702"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/psbt.h"
    blob: "6d72b0b0d7ba8875efec77efe75470689d824c5b"
    lines: "630-635"
    symbol: "PSBTInput::Unserialize PSBT_IN_SIGHASH"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/psbt.h#L630-L635"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/script.cpp"
    blob: "a23b3433484458fd0d57a14415bee5b0669fd0fb"
    lines: "251-256"
    symbol: "CScript::IsPayToTaproot"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script.cpp#L251-L256"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/rpc/rawtransaction.cpp"
    blob: "99bd3d53dcaa91a3995955e45705e059dbcf73a6"
    lines: "207-221"
    symbol: "ProcessPSBT"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/rpc/rawtransaction.cpp#L207-L221"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/wallet/scriptpubkeyman.cpp"
    blob: "20353960ef64df7b00be7ffa6457f899d717b1f4"
    lines: "1393-1465"
    symbol: "DescriptorScriptPubKeyMan::FillPSBT"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/wallet/scriptpubkeyman.cpp#L1393-L1465"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "1856-1928"
    symbol: "CheckSchnorrSignature CheckP521Signature CheckShrincsSignature"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1856-L1928"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2222-2251"
    symbol: "VerifyWitnessProgram P2MR branch"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2222-L2251"
---

## What the text says

In `src/psbt.cpp` (lines 685–702), `SignPSBTInput` chooses `SIGHASH_DEFAULT` as the default sighash type only when `utxo.scriptPubKey.IsPayToTaproot()` is true, and `SIGHASH_ALL` otherwise. Using the same check, it writes an explicit `SIGHASH_ALL` into `input.sighash_type` only for Taproot, noting that non-Taproot signing aliases `SIGHASH_DEFAULT` to `SIGHASH_ALL`. Meanwhile, `src/script/interpreter.cpp` (lines 1856–1928 and 2222–2251) executes Pay-to-Merkle-Root (P2MR) witness version 2 spends through `ExecuteTapleaf`, where `SIGHASH_DEFAULT` and explicit `SIGHASH_ALL` are distinct encodings.

## The issue

This issue is in the Bitcoin Core PSBT integration for Pay-to-Merkle-Root (P2MR) outputs, not in the SHRINCS signature scheme itself. Because `CScript::IsPayToTaproot()` (`src/script/script.cpp`, lines 251–256) matches only witness version 1 (`OP_1`), `SignPSBTInput` treats witness version 2 P2MR outputs (`OP_2`) as non-Taproot. An unsigned P2MR input carrying `input.sighash_type = SIGHASH_DEFAULT` therefore fails with `SIGHASH_MISMATCH`, and requesting explicit `SIGHASH_ALL` leaves `input.sighash_type` unset on P2MR while setting it on Taproot.

## Does it matter

No funds are at risk and no invalid signature is accepted, because mismatches fail closed. However, default-sighash `descriptorprocesspsbt`, `DescriptorScriptPubKeyMan::FillPSBT`, and `utxoupdatepsbt` (which offers no `sighashtype` argument) abort on mixed PSBTs containing an unsigned P2MR input marked `SIGHASH_DEFAULT`, blocking UTXO updates and sibling-input signing. Requesting explicit `SIGHASH_ALL` also omits the constraint for external P2MR signers.

## What would fix it

Add a helper for witness version 2 P2MR (`OP_2` followed by 32 bytes) and include it alongside `IsPayToTaproot()` in both branches of `SignPSBTInput` (`src/psbt.cpp`, lines 690 and 699).

## Words I introduce

None.

---

## Detailed technical analysis

### 1. Root cause in `SignPSBTInput` (`src/psbt.cpp` L685–702)

In `bitcoin-hashstone/bitcoin` at `b469e9c9409301429f46a1fbeda005df702e7ca0`:

```cpp
// src/psbt.cpp L690-702
int sighash{options.sighash_type.value_or(utxo.scriptPubKey.IsPayToTaproot() ? SIGHASH_DEFAULT : SIGHASH_ALL)};

if (input.sighash_type && input.sighash_type != sighash) {
    return util::Unexpected{PSBTError::SIGHASH_MISMATCH};
}
if (utxo.scriptPubKey.IsPayToTaproot() ? sighash != SIGHASH_DEFAULT :
                                        (sighash != SIGHASH_DEFAULT && sighash != SIGHASH_ALL)) {
    input.sighash_type = sighash;
}
```

`CScript::IsPayToTaproot()` (`src/script/script.cpp` L251–256) checks:

```cpp
return (this->size() == 34 &&
        (*this)[0] == OP_1 &&
        (*this)[1] == 0x20);
```

A BIP 360 P2MR output is `OP_2 <32B>` (`0x52 0x20 <32B>`), so `IsPayToTaproot()` returns `false`. Yet in `src/script/interpreter.cpp` L2222–2251, `VerifyWitnessProgram` routes `witversion == 2 && program.size() == WITNESS_V2_P2MR_SIZE` to `ExecuteTapleaf` (L2251), where all three signature checkers — `CheckSchnorrSignature` (L1869–1873), `CheckP521Signature` (L1891–1895), and `CheckShrincsSignature` (L1916–1920) — treat an omitted trailing byte as `SIGHASH_DEFAULT` (`0x00`), reject an explicit trailing `0x00`, and treat an explicit trailing `0x01` as `SIGHASH_ALL`. Unlike legacy and SegWit v0 scripts, `SIGHASH_DEFAULT` and `SIGHASH_ALL` do **not** alias on P2MR.

`PSBTInput::Unserialize` (`src/psbt.h` L630–635) reads `PSBT_IN_SIGHASH` as a 4-byte little-endian `int` directly into `sighash_type` with no rejection of `0` (`SIGHASH_DEFAULT`), matching BIP 371.

### 2. Concrete failure traces with matched controls

#### Trace A: `SIGHASH_DEFAULT` on an unsigned P2MR input aborts PSBT update and mixed-input signing

**Input:** A mixed PSBT with input 0 spending an external unsigned P2MR output (`OP_2 <32B>`, with `witness_utxo` or matching `non_witness_utxo` present and `PSBT_IN_SIGHASH = 0` / `SIGHASH_DEFAULT`) and input 1 spending a wallet/descriptor P2WPKH or P2TR output.

1. **`utxoupdatepsbt`** (`src/rpc/rawtransaction.cpp` L1872–1877): calls `ProcessPSBT(..., /*sighash_type=*/std::nullopt, /*finalize=*/false)`. `utxoupdatepsbt` exposes no `sighashtype` parameter, so callers cannot work around this on `utxoupdatepsbt`.
   - `ProcessPSBT` (`src/rpc/rawtransaction.cpp` L155–231; signing loop L207–221) skips finalized inputs (`PSBTInputSigned`, L208–210) and calls `SignPSBTInput` at L217 with `options.sighash_type = std::nullopt`.
   - At input 0, `SignPSBTInput` L690 evaluates `IsPayToTaproot() == false`, setting `sighash = SIGHASH_ALL (1)`.
   - L693–695 compares `*input.sighash_type (0) != sighash (1)` and returns `PSBTError::SIGHASH_MISMATCH`.
   - `ProcessPSBT` L218–220 checks `sign_result.error() == common::PSBTError::SIGHASH_MISMATCH` and throws `JSONRPCPSBTError(SIGHASH_MISMATCH)`, aborting the RPC before returning the updated PSBT.
2. **`descriptorprocesspsbt`** (`src/rpc/rawtransaction.cpp` L2127–2136) with omitted `sighashtype`: passes `sighash_type = std::nullopt` to `ProcessPSBT`, hitting the exact same `JSONRPCPSBTError(SIGHASH_MISMATCH)` abort before signing input 1 (explicitly passing `sighashtype = "DEFAULT"` avoids this abort on `descriptorprocesspsbt`, but not on `utxoupdatepsbt`).
3. **`DescriptorScriptPubKeyMan::FillPSBT`** (`src/wallet/scriptpubkeyman.cpp` L1393–1465) with `options.sighash_type == std::nullopt` (e.g., default-sighash `walletprocesspsbt`): loops over all unfinalized inputs that carry a UTXO, calls `SignPSBTInput` at L1462 (even when `script_keys` is null for an external input), and at L1463–1465 returns `PSBTError::SIGHASH_MISMATCH` immediately (only `PSBTError::INCOMPLETE` is ignored), aborting before reaching input 1 (explicitly passing `sighashtype = "DEFAULT"` avoids this abort).

**Matched control:** Replace input 0's `OP_2 <32B>` scriptPubKey with an unsolvable external Taproot `OP_1 <32B>` scriptPubKey keeping `PSBT_IN_SIGHASH = 0` (`SIGHASH_DEFAULT`) identical. `IsPayToTaproot()` returns `true`, L690 picks `sighash = SIGHASH_DEFAULT (0)`, L693–695 passes (`0 == 0`), `SignPSBTInput` returns `PSBTError::INCOMPLETE` (ignored by both `ProcessPSBT` L218 and `FillPSBT` L1463), and all three callers succeed and proceed to input 1.

#### Trace B: Explicit `SIGHASH_ALL` is dropped on P2MR while recorded on Taproot

**Input:** An unsigned P2MR input (`OP_2 <32B>`, resolved UTXO, `input.sighash_type` unset) processed by `descriptorprocesspsbt` or `DescriptorScriptPubKeyMan::FillPSBT` with explicit `sighashtype = "ALL"` (`options.sighash_type = SIGHASH_ALL = 1`).

- `SignPSBTInput` L699–702 runs **before** `ProduceSignature` (L727 / L730) and the `INCOMPLETE` return (L733 / L756), and `FromSignatureData` (`src/psbt.cpp` L353–418) does not modify `sighash_type`:
  - For P2MR (`IsPayToTaproot() == false`): `(1 != 0 && 1 != 1)` is `false`, so `input.sighash_type` remains `std::nullopt`.
  - **Matched control** (identical unsolvable external Taproot `OP_1 <32B>` input): `IsPayToTaproot() == true`, `1 != 0` is `true`, so `input.sighash_type = 1` is written into the PSBT and persists across the ignored `INCOMPLETE` return so downstream signers know to sign with explicit `SIGHASH_ALL`.

### 3. Note on parent follow-up question (`FND-188094`)

Before auditing sibling callers on `COD-hashstone-postmerge-core-callers`, we verified the parent question regarding published vectors for `FND-188094` (`SigHashCache` never serving `key_version` `0x00`/`0x03`/`0x04`): `SignatureHashSchnorr` (`src/script/interpreter.cpp` L1603–1688) takes no `SigHashCache` parameter (`SigHashCache` is used only in legacy `SignatureHash` L1722–1799), and `src/test/data/pq_script_assets.json` already contains published vectors covering `key_version` separation (`c2/single: signature over key_version 0` at L317, `p521/tapscript: signature over key_version 0` at L6770, `p521/tapscript: signature over key_version 0x01` at L6791). That question has no defect; the defect above was found in the same target's PSBT caller (`src/psbt.cpp` / `src/rpc/rawtransaction.cpp` / `src/wallet/scriptpubkeyman.cpp`).
