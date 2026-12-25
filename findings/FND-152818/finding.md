---
id: "FND-152818"
type: "finding"
title: "wots_c_pubkey_from_sig omits signature length check and hashes empty inputs"
summary: "In impl/shrincs.py and bip-XXXX.md, wots_c_pubkey_from_sig omits a runtime check that len(signature) equals 514 bytes. Direct callers see oversized signatures accepted as valid, and empty, 1-byte, or 2-byte inputs collide to counter 0 and return a non-None 16-byte digest."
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
task: "TASK-112641"
lease: "LSE-173333"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml (a deviation with no plausible path to a broken property; defence-in-depth; edge-case non-interoperability with no security effect). Top-level shrincs_verify (L1956) and fxmss_pubkey_from_sig (L1347) enforce exact signature lengths before calling wots_c_pubkey_from_sig, so full SHRINCS unforgeability is preserved. However, wots_c_pubkey_from_sig is a standalone documented verification routine in the normative reference implementation and BIP draft that returns Optional[Bytes[16]], yet omits any runtime length check, silently accepting trailing bytes and collapsing 0-byte, 1-byte 0x00, and 2-byte 0x0000 to identical non-None 16-byte outputs whenever counter 0 meets constant-sum 240."
claim: "In SHRINCS/shrincs-bip impl/shrincs.py (commit aba7b302, blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b, L961-997, byte-identical to bip-XXXX/impl/shrincs.py at SHRINCS/bips 7bfbd444) and bip-XXXX.md (L1820-1842), wots_c_pubkey_from_sig never validates len(signature) == 2 + WOTS_C_CHAINS_SIZE (514). Because Bytes[514] is not enforced at runtime and from_bytes(signature[0:2]) evaluates to 0 on 0-byte, 1-byte 0x00, and 2-byte 0x0000, direct callers observe (1) valid 514-byte signatures with arbitrary trailing bytes recovering the exact valid public key, and (2) truncated 0-, 1-, 2-, and 513-byte inputs raising no exception and returning non-None 16-byte digests whenever counter 0 satisfies constant-sum 240 (with 0-, 1-, and 2-byte inputs producing identical outputs)."
targets:
  - "COD-bip-impl-fxmss-pubkey-from-sig"
  - "SPC-fxmss"
  - "SPC-wots-c"
assumptions:
  - "A caller invokes wots_c_pubkey_from_sig directly (such as a standalone WOTS+C library user or component test harness) without first checking len(signature) == 514 via fxmss_pubkey_from_sig or shrincs_verify."
  - "For the empty/1-byte/2-byte non-None collision case, the message digest satisfies constant-sum 240 at counter 0 (which occurs for roughly 1 in 12 digests)."
evidence: "Static inspection of impl/shrincs.py (L48-52, L961-997, L1347) and bip-XXXX.md (L1820-1842), plus executable reproduction in findings/FND-152818/evidence/verify_wots_c_len.py and recorded output in findings/FND-152818/evidence/poc_output.txt."
finder_confidence: 0.95
prior_art: "FND-002294 documented omitted seed and secret-key length checks in shrincs_keygen, shrincs_sign, and shrincs_pubkey_from_seckey in impl/shrincs.py without inspecting wots_c_pubkey_from_sig. FND-005110 (AppliedPQC/shrincs-rs) and FND-025761 (bitcoin-gsr/shrincs-gsr) documented missing length checks in separate third-party repositories. FND-000412 and FND-002809 examined WOTS+C constant-sum verification rather than signature byte-length validation in wots_c_pubkey_from_sig."
pins:
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "961-997"
    symbol: "wots_c_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L961-L997"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1820-1842"
    symbol: "wots_c_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1820-L1842"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "48-52"
    symbol: "from_bytes"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L48-L52"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1345-1350"
    symbol: "fxmss_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1345-L1350"
evidence_receipts:
  - claim: "Calling wots_c_pubkey_from_sig directly on a 518-byte signature with 4 trailing bytes recovers the exact valid public key, and calling it on 0-, 1-, 2-, and 513-byte inputs returns non-None 16-byte digests (with 0-, 1-, and 2-byte inputs returning identical digests)."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Exercises direct invocation of wots_c_pubkey_from_sig against pinned impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b); callers going through fxmss_pubkey_from_sig or shrincs_verify are guarded by earlier length checks."
    evidence_path: "findings/FND-152818/evidence/verify_wots_c_len.py"
  - claim: "Recorded output of verify_wots_c_len.py confirming oversized acceptance and identical non-None outputs on 0-, 1-, and 2-byte inputs."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Deterministic Python 3 run against pinned commit aba7b302."
    evidence_path: "findings/FND-152818/evidence/poc_output.txt"
links:
  - type: "about"
    target: "COD-bip-impl-fxmss-pubkey-from-sig"
  - type: "about"
    target: "SPC-fxmss"
  - type: "about"
    target: "SPC-wots-c"
  - type: "cites"
    target: "FND-002294"
    note: "Prior impl/shrincs.py length-validation finding covering keygen/sign/pubkey_from_seckey; this finding extends the analysis to standalone wots_c_pubkey_from_sig."
  - type: "cites"
    target: "FND-000412"
    note: "Prior SPC-wots-c finding on constant-sum enforcement; this finding addresses missing runtime byte-length validation in wots_c_pubkey_from_sig."
  - type: "cites"
    target: "FND-025761"
    note: "Documented missing component-verifier length checks in bitcoin-gsr/shrincs-gsr; this finding verifies the defect in normative SHRINCS/shrincs-bip wots_c_pubkey_from_sig."
follow_ups:
  - title: "Does shrincsnet/bitcoin-dev C++ WotsCPubkeyFromSig validate exact 514-byte input length?"
    question: "In shrincsnet/bitcoin-dev (commit d8b78453), does the C++ WOTS+C public-key recovery helper require an exact 514-byte span or fixed-size array, or can direct callers pass truncated or oversized buffers?"
    why: "Confirming whether the C++ node implementation uses fixed-size spans or runtime bounds guards ensures C++ callers cannot hit out-of-bounds reads if invoked outside the top-level verifier."
    targets:
      - "COD-net-node-shrincs-stateful"
      - "COD-net-node-shrincs-verify"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does wots_c_sign validate len(message_digest) == 32 and len(sk_seed) == 16 when invoked directly?"
    question: "In SHRINCS/shrincs-bip impl/shrincs.py (commit aba7b302), wots_c_sign and wots_c_pubkey_gen annotate message_digest: Bytes[32], sk_seed: Bytes[16], and pk_seed: Bytes[16] without runtime length assertions. What happens when a direct caller passes wrong-length digest or seed bytes?"
    why: "Checking whether WOTS+C signing and keygen helpers silently hash wrong-length digests or seeds completes component-level input validation on the stateful path."
    targets:
      - "COD-bip-impl-wots-c"
      - "SPC-wots-c"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

In `impl/shrincs.py` (lines 961-997) and `bip-XXXX.md` (lines 1820-1842), `wots_c_pubkey_from_sig` takes a `signature` documented as a `2 + WOTS_C_CHAINS_SIZE`-byte (514-byte) signature and returns either a 16-byte recovered public key or `None`. By contrast, its caller `fxmss_pubkey_from_sig` (`impl/shrincs.py`, line 1347) explicitly asserts the exact signature byte length before slicing.

## The issue

`wots_c_pubkey_from_sig` never checks `len(signature) == 2 + WOTS_C_CHAINS_SIZE` at runtime, and Python does not enforce the `Bytes[2 + WOTS_C_CHAINS_SIZE]` type annotation. When invoked directly, it returns the exact valid public key for a 514-byte signature with arbitrary trailing bytes appended. Worse, because `from_bytes(signature[0:2])` evaluates to `0` on `b""`, `b"0x00"`, and `b"0x000x00"`, whenever counter `0` satisfies constant-sum `240` it returns the same non-`None` 16-byte digest for empty, 1-byte, and 2-byte inputs without raising an error.

## Does it matter

Top-level `shrincs_verify` and `fxmss_pubkey_from_sig` enforce exact lengths before calling `wots_c_pubkey_from_sig`, so full SHRINCS unforgeability is unaffected. However, `wots_c_pubkey_from_sig` is specified as a standalone algorithm in the BIP draft and reference implementation. Downstream implementations or unit tests mirroring its code directly will accept malleated trailing bytes or silently hash empty slices instead of returning `None` on wrong-length inputs.

## What would fix it

Add `assert len(signature) == 2 + WOTS_C_CHAINS_SIZE` (or `if len(signature) != 2 + WOTS_C_CHAINS_SIZE: return None`) at the start of `wots_c_pubkey_from_sig` in `impl/shrincs.py` and `bip-XXXX.md`, matching `fxmss_pubkey_from_sig`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Code path in `impl/shrincs.py` and `bip-XXXX.md`

In `SHRINCS/shrincs-bip` at commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` (`impl/shrincs.py`, blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`, byte-identical to `bip-XXXX/impl/shrincs.py` at `SHRINCS/bips` `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`):

- `wots_c_pubkey_from_sig` (`impl/shrincs.py` L961-997; `bip-XXXX.md` L1820-1842) executes `counter = from_bytes(signature[0:2])` (L983), checks `wots_c_map_digest` (L984-988), and slices `signature[2+i*16 : 2+(i+1)*16]` for `i in range(32)` (L991-995) before calling `T_sf` (L997).
- `from_bytes(s)` (`impl/shrincs.py` L48-52) calls `int.from_bytes(s, "big")`, which returns `0` for `b""`, `b"0x00"`, and `b"0x000x00"` without checking `len(s) == 2`.
- Neither `wots_c_pubkey_from_sig`, `wots_c_chain_iter`, `F`, nor `T_sf` checks input byte lengths at runtime. By contrast, `fxmss_pubkey_from_sig` (`impl/shrincs.py` L1347) explicitly asserts `len(signature) == 2 + WOTS_C_CHAINS_SIZE + 16 * (FXMSS_HEIGHT - leaf_height)`.

### 2. Concrete failure modes and reproduction

Running `python3 findings/FND-152818/evidence/verify_wots_c_len.py` against pinned `impl/shrincs.py` produces (`findings/FND-152818/evidence/poc_output.txt`):

```text
blob=414ed01cf03ab909cc4c3e1e248b890a33d9b04b
counter0_digest_n=129 md0=32fd3d17d30d28a7f3fb9af2f119f5a8a437b512485b2a39525faf8e356d6ed8
expected_len=514 len(sig)=514 counter=0
valid_514B_matches_pk=True
oversized_518B_matches_pk=True
short_0B: non_none=True recovered=0938cbe4118a29bd3d27f9ea574b5db8
short_1B: non_none=True recovered=0938cbe4118a29bd3d27f9ea574b5db8
short_2B: non_none=True recovered=0938cbe4118a29bd3d27f9ea574b5db8
short_513B: non_none=True recovered=92c323dc4535bb2601216f50bcf06e25
empty_1B_2B_identical=True
```

Key observations:
1. **Oversized signatures (`518` bytes, `+deadbeef`):** `wots_c_pubkey_from_sig` silently ignores all bytes beyond offset `514` and recovers the exact valid 16-byte public key.
2. **Truncated and empty signatures (`0`, `1`, `2`, `513` bytes):** For `md0 = sha256(b"test-129")`, counter `0` satisfies constant-sum `240`. Because `from_bytes(b"") == from_bytes(b"0x00") == from_bytes(b"0x000x00") == 0` and Python slices past EOF return `b""`, all three inputs (`0`, `1`, and `2` bytes) pass `wots_c_map_digest`, hash 32 empty `b""` slices through `wots_c_chain_iter` and `T_sf`, and return the **exact same non-`None` 16-byte digest** `0938cbe4118a29bd3d27f9ea574b5db8` with no exception. A 513-byte signature likewise returns a non-`None` 16-byte digest (`92c323dc4535bb2601216f50bcf06e25`) by hashing a 15-byte final chain slice.

### 3. Relationship to prior findings

- `FND-002294` examined omitted length checks in `shrincs_keygen`, `shrincs_sign`, and `shrincs_pubkey_from_seckey`, not `wots_c_pubkey_from_sig`.
- `FND-005110` (`AppliedPQC/shrincs-rs`) and `FND-025761` (`bitcoin-gsr/shrincs-gsr`) targeted separate third-party implementations rather than normative `SHRINCS/shrincs-bip` / `bip-XXXX.md`.
- `FND-000412` and `FND-002809` analyzed WOTS+C constant-sum enforcement rather than signature byte-length checks in `wots_c_pubkey_from_sig`.
