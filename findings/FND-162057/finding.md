---
id: "FND-162057"
type: "finding"
title: "bdk-dev P2MR and SHRINCS signer return types omit the sighash type each signature commits to"
summary: "In bdk-dev (88a2202a), sign_p521, sign_pqc, sign_psbt, sign_psbt_input, and sign_mux_schnorr all omit TapSighashType from their return values (P2mrSigned, ShrincsSigned, (usize, XOnlyPublicKey)) and docs, so callers checking receipts cannot distinguish SIGHASH_NONE/SINGLE/ANYONECANPAY from All."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
created: "2026-12-21T14:09:57Z"
updated: "2026-12-21T14:09:57Z"
license: "MIT"
baseline: "R4"
task: "TASK-940877"
lease: "LSE-183573"
finding_type: "discrepancy"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (and accepted low precedent FND-092967 on P2mrSpend/MuxSpend): none of the five P2MR or 0xc2 mux signing entry points reports the committed TapSighashType in its return type or doc comments, so a caller auditing signing receipts cannot distinguish SIGHASH_NONE, SIGHASH_SINGLE, or ANYONECANPAY from SIGHASH_ALL/Default without reparsing PSBT proprietary fields or tap_script_sigs."
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab, all five P2MR and 0xc2 mux PSBT signing entry points read the input sighash type from psbt_sighash_type (src/shrincs/sighash.rs:108-122) — with sign_pqc remapping Default to All via pqc_sighash_type (src/p2mr/mod.rs:371-376) — and discard that TapSighashType when constructing their return values: sign_p521 (src/p2mr/mod.rs:314-367) and sign_pqc (L400-474) return Vec<P2mrSigned> whose struct fields (L238-251) are only input_index, leaf_hash, key, shrincs, and size; ShrincsSigner::sign_psbt (src/shrincs/signer.rs:275-285) and sign_psbt_input (L288-363) return Vec<ShrincsSigned> whose fields (L96-105) are only input_index, leaf_hash, kind, and size; and sign_mux_schnorr (L396-472) returns Vec<(usize, XOnlyPublicKey)>. None of the five functions' doc comments or struct comments documents or exposes which sighash type each added signature commits to, and size cannot distinguish All (0x01), None (0x02), Single (0x03), or ANYONECANPAY (0x81-0x83) — nor can sign_pqc's size distinguish Default from 0x82 because pqc_sighash_type always appends a trailing sighash byte."
targets:
  - "COD-net-wallet-p2mr-ecc"
  - "COD-net-wallet-psbt"
assumptions:
  - "Caller invokes sign_p521, sign_pqc, ShrincsSigner::sign_psbt, sign_psbt_input, or sign_mux_schnorr on a third-party PSBT and inspects the returned receipt vector to verify what was signed."
  - "Static source inspection at shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab; no code was compiled or executed."
evidence: "Static inspection of shrincsnet/bdk-dev@88a2202a87c4cce92db474c5c0c4997ada2d4cab blobs: src/p2mr/mod.rs (12f14541) L236-251 (P2mrSigned fields), L299-367 (sign_p521 docs & L353-359 push), L369-474 (pqc_sighash_type, sign_pqc docs & L460-466 push); src/shrincs/signer.rs (bd2512d3) L94-105 (ShrincsSigned fields), L271-363 (sign_psbt/sign_psbt_input docs & L352-357 push), L385-472 (sign_mux_schnorr docs & L467 push); src/shrincs/sighash.rs (7ae0056f) L107-122 (psbt_sighash_type)."
finder_confidence: 0.98
prior_art: "Directly answers ASK-012806 (TASK-940877). Extends FND-003947 (medium: signers accept any taproot sighash type without policy restriction) and parallels FND-092967 (low: post-finalization P2mrSpend and MuxSpend omit per-signature sighash types) by auditing all five signing return types (P2mrSigned, ShrincsSigned, (usize, XOnlyPublicKey)) and their doc comments. Also cites GRV-094938 (confirmed P2mrSigned::size includes the trailing sighash byte without distinguishing non-default sighash types). No prior finding covers signer return receipts omitting sighash_type."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "236-474"
    symbol: "P2mrSigned, sign_p521, pqc_sighash_type, sign_pqc"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L236-L474"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "94-472"
    symbol: "ShrincsSigned, ShrincsSigner::sign_psbt, sign_psbt_input, sign_mux_schnorr"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L94-L472"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/sighash.rs"
    blob: "7ae0056f1f21b005f37f6477382342f3b8c001c3"
    lines: "107-122"
    symbol: "psbt_sighash_type"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/sighash.rs#L107-L122"
evidence_receipts:
  - claim: "P2mrSigned (src/p2mr/mod.rs:238-251) exposes only input_index, leaf_hash, key, shrincs, and size; sign_p521 (L353-359) and sign_pqc (L460-466) discard sighash_type, and pqc_sighash_type (L371-376) maps Default to All so size is identical across all sighash types."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static source inspection of blob 12f14541 at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab."
  - claim: "ShrincsSigned (src/shrincs/signer.rs:96-105) exposes only input_index, leaf_hash, kind, and size (L352-357), and sign_mux_schnorr (L396-472) returns Vec<(usize, XOnlyPublicKey)> (L467); none of the doc comments mentions committed sighash types."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static source inspection of blob bd2512d3 at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab."
  - claim: "psbt_sighash_type (src/shrincs/sighash.rs:108-122) returns TapSighashType::Default when input.sighash_type is None and otherwise accepts any valid taproot sighash type set on the PSBT input."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static source inspection of blob 7ae0056f at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab."
links:
  - type: "about"
    target: "COD-net-wallet-p2mr-ecc"
  - type: "about"
    target: "COD-net-wallet-psbt"
  - type: "cites"
    target: "FND-003947"
    note: "Shows these signers accept any taproot sighash type without policy restriction; this finding documents that their return types and docs also omit the committed sighash type."
  - type: "cites"
    target: "FND-092967"
    note: "Parallel low finding showing post-finalization P2mrSpend and MuxSpend omit per-signature sighash types."
  - type: "cites"
    target: "GRV-094938"
    note: "Confirmed P2mrSigned::size includes the trailing sighash byte without distinguishing non-default sighash types."
follow_ups: []
---

## What the text says

In `src/p2mr/mod.rs` (lines 236-474) and `src/shrincs/signer.rs` (lines 94-472), `sign_p521`, `sign_pqc`, `ShrincsSigner::sign_psbt`, `sign_psbt_input`, and `sign_mux_schnorr` each resolve the input's taproot sighash type via `psbt_sighash_type` (`src/shrincs/sighash.rs`, lines 107-122) and return a summary vector of the signatures added to the PSBT.

## The issue

This finding is about `bdk-dev`'s PSBT signing API rather than the SHRINCS signature scheme itself. None of the five signing functions reports the committed `TapSighashType` in its return value or doc comments. `P2mrSigned` exposes only `input_index`, `leaf_hash`, `key`, `shrincs`, and `size`; `ShrincsSigned` exposes only `input_index`, `leaf_hash`, `kind`, and `size`; and `sign_mux_schnorr` returns only `(usize, XOnlyPublicKey)` pairs.

## Does it matter

A caller reviewing signing receipts for an untrusted PSBT cannot tell whether a signature committed to `SIGHASH_DEFAULT`/`SIGHASH_ALL` or to a permissive type such as `SIGHASH_NONE`, `SIGHASH_SINGLE`, or `ANYONECANPAY`. Even `size` cannot distinguish any non-default sighash types (all append one trailing byte), and in `sign_pqc`, `pqc_sighash_type` maps `Default` to `All`, making `Default` and `SIGHASH_NONE|ANYONECANPAY` identical in `size`. Detecting an unwanted sighash type therefore requires reparsing raw PSBT fields.

## What would fix it

Add a `pub sighash_type: TapSighashType` field to `P2mrSigned` and `ShrincsSigned`, return a structured receipt including `sighash_type` from `sign_mux_schnorr`, and document in each signer's rustdoc that the effective committed sighash type is returned.

## Words I introduce

None.

---

## Detailed Audit (Answer to ASK-012806)

At `shrincsnet/bdk-dev` commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`:

| Entry point | File & lines (blob) | Return type | `sighash_type` in return? | Doc comment mentions sighash type? | Can `size` distinguish `None`/`Single`/`AnyoneCanPay` from `Default`/`All`? |
| --- | --- | --- | --- | --- | --- |
| `p2mr::sign_p521` | `src/p2mr/mod.rs:314-367` (`12f14541`) | `Result<Vec<P2mrSigned>, SighashError>` | No (`L238-251`, `L353-359`) | No (`L299-313`) | Distinguishes `Default` vs non-default only; cannot distinguish `All (0x01)` from `None (0x02)`, `Single (0x03)`, or `AnyoneCanPay (0x81-0x83)`. |
| `p2mr::sign_pqc` | `src/p2mr/mod.rs:400-474` (`12f14541`) | `Result<Vec<P2mrSigned>, SignError<S::Error>>` | No (`L238-251`, `L460-466`) | No (`L378-399`) | No: `pqc_sighash_type` (`L371-376`) maps `Default -> All`, so every sighash type appends 1 byte and yields the exact same `size`. |
| `ShrincsSigner::sign_psbt` | `src/shrincs/signer.rs:275-285` (`bd2512d3`) | `Result<Vec<ShrincsSigned>, SignError<S::Error>>` | No (`L96-105`) | No (`L271-274`) | Same as `sign_psbt_input` below. |
| `ShrincsSigner::sign_psbt_input` | `src/shrincs/signer.rs:288-363` (`bd2512d3`) | `Result<Vec<ShrincsSigned>, SignError<S::Error>>` | No (`L96-105`, `L352-357`) | No (`L287`) | Distinguishes `Default` vs non-default only; cannot distinguish `0x01` from `0x02`, `0x03`, or `0x81-0x83`. |
| `sign_mux_schnorr` | `src/shrincs/signer.rs:396-472` (`bd2512d3`) | `Result<Vec<(usize, XOnlyPublicKey)>, MuxSchnorrSignError<K::Error>>` | No (`L467`) | No (`L385-395`) | No `size` field at all (even though `L462-465` stores `sighash_type` inside `psbt.inputs[input_index].tap_script_sigs`). |

### Key source details

1. **`src/shrincs/sighash.rs:107-122` (`7ae0056f`)**: `psbt_sighash_type` returns `Ok(TapSighashType::Default)` when `input.sighash_type` is `None` and otherwise returns `ty.taproot_hash_ty()` for any valid taproot sighash type set on the PSBT input.
2. **`P2mrSigned` (`src/p2mr/mod.rs:236-251`)**: struct fields are `input_index`, `leaf_hash`, `key`, `shrincs`, and `size`. Its doc comment mentions `"its sighash type byte, if any"` only in connection with `size`, never exposing the sighash value itself. Both `sign_p521` (L353-359) and `sign_pqc` (L460-466) drop the local `sighash_type` variable after computing the signature bytes.
3. **`ShrincsSigned` (`src/shrincs/signer.rs:94-105`)**: struct fields are `input_index`, `leaf_hash`, `kind`, and `size`. `sign_psbt_input` (L349-357) appends `sighash_type as u8` for non-default types and drops `sighash_type` when constructing `ShrincsSigned`.
4. **`sign_mux_schnorr` (`src/shrincs/signer.rs:396-472`)**: inserts `taproot::Signature { signature, sighash_type }` into `tap_script_sigs` (L460-466) and pushes only `(input_index, *xonly)` into `signed` (L467).
5. **Relation to prior work**: `FND-003947` (accepted `medium`) established that these signers honor arbitrary PSBT sighash types without policy checks; `FND-092967` (accepted `low`) established that post-finalization verifiers (`P2mrSpend` / `MuxSpend`) discard per-signature sighash types. This finding establishes the complementary gap on the **signing** return receipts (`P2mrSigned`, `ShrincsSigned`, `(usize, XOnlyPublicKey)`) and their rustdoc comments.
