---
id: "FND-152874"
type: "finding"
title: "wots_tw_pubkey_from_sig and wots_tw_sign omit signature and message length checks"
summary: "In impl/shrincs.py and bip-XXXX.md, wots_tw_sign and wots_tw_pubkey_from_sig never check len(message) == 16 or len(signature) == 560. Direct callers see 1-byte, 16-byte, and 18-byte messages collide to identical signatures, oversized signatures accepted, and truncated signatures silently hashed."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-111453"
lease: "LSE-173391"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml (a deviation with no plausible path to a broken property; defence-in-depth; edge-case non-interoperability with no security effect). Top-level slh_dsa_verify (L1671) checks total stateless signature length and feeds fixed 16-byte hash outputs from fors_pubkey_from_sig and xmss_pubkey_from_sig, so full SHRINCS unforgeability is unaffected. However, wots_tw_sign and wots_tw_pubkey_from_sig are standalone documented routines in the normative reference implementation and BIP draft; omitting runtime length checks causes direct callers to suffer silent cross-length message collisions via base_2b zero-padding/truncation, oversized signature acceptance, and silent hashing of truncated signature slices."
claim: "In SHRINCS/shrincs-bip impl/shrincs.py (commit aba7b302, blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b, L686-707, L754-824, byte-identical to bip-XXXX/impl/shrincs.py at SHRINCS/bips 7bfbd444) and bip-XXXX.md (L1412-1420, L1538-1553, L1579-1595), wots_tw_sign and wots_tw_pubkey_from_sig never validate len(message) == 16 or len(signature) == WOTS_TW_CHAINS_SIZE (560). Because base_2b zero-pads short inputs and ignores trailing bytes beyond 128 bits, direct calls collide 1-byte (0xab), 16-byte (0xab followed by fifteen 0x00 bytes), and 18-byte messages to identical 560-byte signatures and identical recovered public keys; furthermore, wots_tw_pubkey_from_sig recovers the exact valid public key on 564-byte oversized signatures and silently hashes empty or short slices on 0-byte and 559-byte signatures without raising an error."
targets:
  - "SPC-wots-tw"
  - "COD-bip-impl-r1-wots-tw"
assumptions:
  - "A caller invokes wots_tw_sign or wots_tw_pubkey_from_sig directly (as a standalone WOTS-TW component or unit test) outside slh_dsa_verify and xmss_pubkey_from_sig."
  - "The caller passes a wrong-length message (shorter or longer than 16 bytes) or a wrong-length signature (shorter or longer than 560 bytes)."
evidence: "Static inspection of impl/shrincs.py (L63-95, L686-707, L754-824) and bip-XXXX.md (L1412-1420, L1538-1553, L1579-1595), plus executable reproduction in findings/FND-152874/evidence/verify_wots_tw_len.py and recorded output in findings/FND-152874/evidence/poc_output.txt."
finder_confidence: 0.95
prior_art: "FND-002294 documented omitted seed and secret-key length checks in shrincs_keygen, shrincs_sign, and shrincs_pubkey_from_seckey without inspecting wots_tw_sign or wots_tw_pubkey_from_sig. FND-005110 (AppliedPQC/shrincs-rs) and FND-025761 (bitcoin-gsr/shrincs-gsr) targeted separate third-party repositories. FND-004647 and FND-006014 examined WOTS-TW checksum test vector coverage rather than missing runtime signature and message length checks in wots_tw_sign and wots_tw_pubkey_from_sig."
pins:
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "754-824"
    symbol: "wots_tw_sign, wots_tw_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L754-L824"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "686-707"
    symbol: "wots_tw_message_to_indexes"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L686-L707"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1538-1595"
    symbol: "wots_tw_sign, wots_tw_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1538-L1595"
evidence_receipts:
  - claim: "wots_tw_sign produces identical 560-byte signatures for 1-byte, 16-byte, and 18-byte messages; wots_tw_pubkey_from_sig accepts 564-byte oversized signatures, verifies 1-byte and 18-byte messages against the 16-byte signature, and hashes 0-byte and 559-byte signatures without raising."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Exercises direct component calls against pinned impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b); callers invoking top-level slh_dsa_verify are guarded by the 5,776-byte total signature length check."
    evidence_path: "findings/FND-152874/evidence/verify_wots_tw_len.py"
  - claim: "Recorded output of verify_wots_tw_len.py demonstrating cross-length message collisions, oversized signature acceptance, and silent truncated-slice hashing."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Deterministic Python 3 run against pinned commit aba7b302."
    evidence_path: "findings/FND-152874/evidence/poc_output.txt"
links:
  - type: "about"
    target: "SPC-wots-tw"
  - type: "about"
    target: "COD-bip-impl-r1-wots-tw"
  - type: "cites"
    target: "FND-002294"
    note: "Prior impl/shrincs.py length-validation finding covering keygen/sign/pubkey_from_seckey; this finding extends length-validation analysis to wots_tw_sign and wots_tw_pubkey_from_sig."
  - type: "cites"
    target: "FND-004647"
    note: "Prior SPC-wots-tw finding on checksum vector coverage; this finding addresses missing runtime signature and message length checks in WOTS-TW signing and verification."
  - type: "cites"
    target: "FND-025761"
    note: "Documented missing component-verifier length checks in bitcoin-gsr/shrincs-gsr; this finding establishes the defect in normative SHRINCS/shrincs-bip WOTS-TW routines."
follow_ups:
  - title: "Does shrincsnet/bitcoin-dev C++ WotsTwPubkeyFromSig enforce exact 560-byte signature and 16-byte message lengths?"
    question: "In shrincsnet/bitcoin-dev (commit d8b78453), does the C++ WOTS-TW public-key recovery helper require exact 560-byte signature and 16-byte message spans, or can direct callers pass truncated or oversized buffers?"
    why: "Verifying whether the C++ node helper enforces exact sizes at the component boundary prevents out-of-bounds reads or silent trailing-byte acceptance if called outside the top-level verifier."
    targets:
      - "COD-net-node-shrincs-wots-tw"
      - "COD-net-node-shrincs-verify"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does wots_tw_message_to_indexes_alt also zero-pad short messages without a length check?"
    question: "In SHRINCS/shrincs-bip impl/shrincs.py (commit aba7b302), does the alternative WOTS-TW checksum helper wots_tw_message_to_indexes_alt also omit len(message) == 16 validation and collide short or oversized messages identically to wots_tw_message_to_indexes?"
    why: "Ensuring both WOTS-TW message-encoding helpers enforce exact 16-byte input lengths keeps the primary and alternative reference formulations consistent."
    targets:
      - "COD-bip-impl-r1-wots-tw"
      - "SPC-wots-tw"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

In `impl/shrincs.py` (lines 686-707 and 754-824) and `bip-XXXX.md` (lines 1412-1420, 1538-1553, and 1579-1595), `wots_tw_sign` and `wots_tw_pubkey_from_sig` document `message` as a 16-byte input and `signature` as a `WOTS_TW_CHAINS_SIZE`-byte (560-byte) input. Both delegate message encoding to `wots_tw_message_to_indexes`, which calls `base_2b`.

## The issue

Neither `wots_tw_sign`, `wots_tw_pubkey_from_sig`, nor `wots_tw_message_to_indexes` checks `len(message) == 16` or `len(signature) == 560` at runtime. Because `base_2b` zero-pads short inputs and ignores trailing bytes past 128 bits, direct calls collide 1-byte, 16-byte, and 18-byte messages to identical signatures and recovered keys. Moreover, `wots_tw_pubkey_from_sig` accepts 564-byte oversized signatures and silently hashes empty or truncated inputs without raising.

## Does it matter

Top-level `slh_dsa_verify` checks the 5,776-byte total signature length and passes 16-byte hash outputs, so full SHRINCS unforgeability is unaffected. However, these functions are normative standalone algorithms in the BIP draft and reference implementation. Downstream implementations or component tests mirroring them directly will silently collide short or oversized messages and accept trailing bytes on WOTS-TW signatures.

## What would fix it

Add `assert len(message) == 16` in `wots_tw_message_to_indexes` (or at the start of `wots_tw_sign` and `wots_tw_pubkey_from_sig`) and `assert len(signature) == WOTS_TW_CHAINS_SIZE` in `wots_tw_pubkey_from_sig` in both `impl/shrincs.py` and `bip-XXXX.md`, matching `fxmss_pubkey_from_sig`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Code path in `impl/shrincs.py` and `bip-XXXX.md`

In `SHRINCS/shrincs-bip` at commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` (`impl/shrincs.py`, blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`, byte-identical to `bip-XXXX/impl/shrincs.py` at `SHRINCS/bips` `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`):

- `wots_tw_message_to_indexes` (`impl/shrincs.py` L686-707; `bip-XXXX.md` L1412-1420) calls `base_2b(message, WOTS_TW_CHAIN_BITS, WOTS_TW_CHAIN_COUNT1)` without checking `len(message) == 16`. `base_2b` (L63-95) explicitly zero-pads inputs shorter than 16 bytes (`x[j] if j < len(x) else 0`, L88) and stops after `32` 4-bit digits, ignoring any trailing bytes past byte 16.
- `wots_tw_sign` (`impl/shrincs.py` L754-788; `bip-XXXX.md` L1538-1553) and `wots_tw_pubkey_from_sig` (`impl/shrincs.py` L789-824; `bip-XXXX.md` L1579-1595) never assert `len(message) == 16` or `len(signature) == WOTS_TW_CHAINS_SIZE` (`560`).
- `wots_tw_pubkey_from_sig` slices `signature[i*16 : (i+1)*16]` for `i in range(35)` and feeds each slice to `wots_tw_chain_iter` -> `F` -> `T_sl`, none of which validates input byte lengths.

### 2. Concrete failure modes and reproduction

Running `python3 findings/FND-152874/evidence/verify_wots_tw_len.py` against pinned `impl/shrincs.py` produces (`findings/FND-152874/evidence/poc_output.txt`):

```text
blob=414ed01cf03ab909cc4c3e1e248b890a33d9b04b
WOTS_TW_CHAINS_SIZE=560 len(sig16)=560
sig_16B_equals_sig_1B=True
sig_16B_equals_sig_18B=True
verify_valid_560B=True
verify_oversized_564B=True
verify_short_1B_msg=True
verify_over_18B_msg=True
verify_empty_0B_sig_recovered=8e6419ba7ca83ee183acdb6f150fdb76
verify_short_559B_sig_recovered=308782d7ba810ae8c4ed70f4f8843456
```

Key observations:
1. **Cross-length message collisions:** `wots_tw_sign` produces byte-identical 560-byte signatures for 1-byte (`0xab`), 16-byte (`0xab` followed by fifteen `0x00` bytes), and 18-byte (`0xab`, fifteen `0x00` bytes, `0xffff`) messages, and `wots_tw_pubkey_from_sig` recovers the exact valid public key under all three messages.
2. **Oversized and truncated signatures:** `wots_tw_pubkey_from_sig` recovers the exact valid public key on a 564-byte signature with trailing bytes (`+deadbeef`), and returns deterministic 16-byte digests without raising an exception on 0-byte and 559-byte inputs by hashing empty/short slices through `F` and `T_sl`.

### 3. Relationship to prior findings

- `FND-002294` examined omitted seed and secret-key length checks in `shrincs_keygen`, `shrincs_sign`, and `shrincs_pubkey_from_seckey`, not `wots_tw_sign` or `wots_tw_pubkey_from_sig`.
- `FND-004647` and `FND-006014` examined WOTS-TW checksum test vector coverage rather than missing runtime length validation in `wots_tw_sign` and `wots_tw_pubkey_from_sig`.
- `FND-005110` (`AppliedPQC/shrincs-rs`) and `FND-025761` (`bitcoin-gsr/shrincs-gsr`) targeted separate third-party repositories rather than normative `SHRINCS/shrincs-bip` / `bip-XXXX.md`.
