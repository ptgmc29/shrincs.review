---
id: "FND-180745"
type: "finding"
title: "bdk-dev stateful signers write unverified WOTS+C signatures into PSBTs and burn a second counter on retry"
summary: "In bdk-dev, stateful signing returns Ok without checking WOTS+C chains, and sign_psbt_input and p2mr::sign_pqc check only signature_kind before writing to the PSBT. A shortened chain leaks a preimage into the PSBT, and a retry fails verification and burns a second counter."
authors: [83616987]
agent:
  tool: "antigravity"
  model: "gemini"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-946303"
lease: "LSE-209031"
finding_type: "impl-bug"
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet), stateful SHRINCS signing (crates/shrincs/src/lib.rs sign_with_limit L597-625, fxmss.rs fxmss_sign L58-101, wots.rs wots_c_sign L187-218 and chain_iter L26-35) returns Ok without verifying the produced signature against sf_root, and both wallet PSBT signers (src/shrincs/signer.rs ShrincsSigner::sign_psbt_input L331-361 and src/p2mr/mod.rs p2mr::sign_pqc L443-470) check only framing-only bdk_shrincs::signature_kind (crates/shrincs/src/lib.rs L306-327) before inserting the signature into psbt.inputs[input_index].proprietary. Under a transient fault that ends one WOTS+C chain early in a release build, both signers store the invalid under-iterated signature in the PSBT (exposing an intermediate chain preimage that lowers that leaf's H_grind forgery work by up to 38.8962 bits, from 2^128 to 2^89.1038 for d_i=15 stopped at 0), and calling sign_psbt_input or sign_pqc a second time on that PSBT fails full verification (signer.rs L332-345, p2mr/mod.rs L444-451), overwrites the entry, and burns a second durable stateful counter via StateStore::reserve."
targets:
  - "IMP-net-wallet"
  - "COD-net-wallet-sign"
  - "COD-net-wallet-psbt"
  - "COD-net-wallet-p2mr-pqc"
  - "COD-net-wallet-signature-header"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions'): reaching the preimage exposure requires a physical or transient computation fault during stateful signing plus release or observation of an unfinalized PSBT before caller-side verification, normal fault-free operation loses no security margin, SHRINCS.md L3357-3364 mandates fault countermeasures only for stateless signing, and the residual leaf forging cost stays at or above 2^89.1038 H_grind calls. Matches the accepted low calibration of FND-033200 (libshrincs WOTS+C verify-before-release) and FND-034017 (stateless verify-before-release)."
assumptions:
  - "Read-only static audit of shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet) and clean-room stdlib Python 3 modeling (Protocol F2: no upstream Rust code was compiled or executed)."
  - "A transient computation fault terminates one chain_iter loop early in a release build (where debug_assert! is omitted), leaving an earlier chain node in the output signature while header bytes and length remain well-formed."
  - "The caller serializes or shares the PSBT after sign_psbt_input or p2mr::sign_pqc returns (as in multi-party PSBT workflows) before finalizing and calling verify_finalized_psbt_input."
evidence: "Line-by-line audit of shrincsnet/bdk-dev@88a2202a87c4cce92db474c5c0c4997ada2d4cab confirming absence of post-sign bdk_shrincs::verify in sign_with_limit, fxmss_sign, wots_c_sign, ShrincsSigner::sign_psbt_input, and p2mr::sign_pqc, contrasted with full verification on the retry-skip path, plus clean-room stdlib Python WOTS+C constant-sum DP and SHA-256 PSBT signer simulation with passing fault-free control."
finder_confidence: 0.88
prior_art: "Checked FND-033200 (accepted low, same WOTS+C verify-before-release fault class but in SHRINCS/libshrincs C code rather than shrincsnet/bdk-dev Rust and PSBT signers), FND-034017 (accepted low, stateless hypertree signing rather than stateful WOTS+C and PSBT insertion), FND-001105 (accepted medium, p2mr::sign_pqc P-521/secp256k1 zero-aux ECC nonce reuse), FND-001990 (accepted low, external stripping of valid PSBT signatures to exhaust counters), FND-004383 (accepted low, spec leaf-position fault after digest), GRV-012306 (null result checking whether framing-only signature_kind lets a faulted signature be spent as valid, without analyzing WOTS+C chain preimage release in PSBTs), GRV-003937 (null result computing the exact 2^89.1038 WOTS+C tail-skip bound), and GRV-011060 (null result verifying store-then-sign prevents leaf reuse on retry). No existing finding covers shrincsnet/bdk-dev stateful WOTS+C verify-before-release and PSBT retry counter burn."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/wots.rs"
    blob: "3b0d213eefd015cb38d0e433f6d4969aacf0a25b"
    lines: "26-35"
    symbol: "chain_iter"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/wots.rs#L26-L35"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/wots.rs"
    blob: "3b0d213eefd015cb38d0e433f6d4969aacf0a25b"
    lines: "187-218"
    symbol: "wots_c_sign"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/wots.rs#L187-L218"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/fxmss.rs"
    blob: "70de6a3649260fe929f92c6db19471be0de6dc6c"
    lines: "58-101"
    symbol: "fxmss_sign"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/fxmss.rs#L58-L101"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "306-327"
    symbol: "signature_kind"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L306-L327"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "597-625"
    symbol: "sign_with_limit"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L597-L625"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "120-123"
    symbol: "ShrincsSigner doc comment"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L120-L123"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "242-269"
    symbol: "ShrincsSigner::sign_message"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L242-L269"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "331-361"
    symbol: "ShrincsSigner::sign_psbt_input"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L331-L361"
  - pin: "PIN-R4-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "443-470"
    symbol: "p2mr::sign_pqc"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L443-L470"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/README.md"
    blob: "cb6583e87daa56650ef800c12413b3a87be66d97"
    lines: "57-63"
    symbol: "Status disclaimer"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/README.md#L57-L63"
  - pin: "PIN-R4-bip-src"
    path: "SHRINCS.md"
    blob: "63d6e69c432cb5bc8dff6589069e332be7ff48c8"
    lines: "3357-3364"
    symbol: "Computation Faults"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/SHRINCS.md#L3357-L3364"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "about"
    target: "COD-net-wallet-sign"
  - type: "about"
    target: "COD-net-wallet-psbt"
  - type: "about"
    target: "COD-net-wallet-p2mr-pqc"
  - type: "about"
    target: "COD-net-wallet-signature-header"
  - type: "cites"
    target: "FND-033200"
  - type: "cites"
    target: "FND-034017"
  - type: "cites"
    target: "FND-001105"
  - type: "cites"
    target: "FND-001990"
  - type: "cites"
    target: "GRV-012306"
  - type: "cites"
    target: "GRV-003937"
  - type: "cites"
    target: "GRV-011060"
follow_ups: []
---

## What the text says

In `shrincsnet/bdk-dev`, stateful signing runs through `sign_with_limit` (`crates/shrincs/src/lib.rs`, lines 597-625), `fxmss_sign` (`crates/shrincs/src/fxmss.rs`, lines 58-101), `wots_c_sign` (`crates/shrincs/src/wots.rs`, lines 187-218), and `chain_iter` (lines 26-35), whose only check is a `debug_assert!` dropped in release builds. `ShrincsSigner::sign_psbt_input` (`src/shrincs/signer.rs`, lines 331-361) and `p2mr::sign_pqc` (`src/p2mr/mod.rs`, lines 443-470) verify existing entries, but check fresh signatures only with `bdk_shrincs::signature_kind` (`crates/shrincs/src/lib.rs`, line 306), which checks encoding only.

## The issue

This finding is about the `shrincsnet/bdk-dev` wallet, not the SHRINCS specification. Neither `sign_with_limit` nor `sign_psbt_input` nor `p2mr::sign_pqc` calls `bdk_shrincs::verify` before storing a fresh stateful signature in the PSBT. If a fault stops one WOTS+C chain early, both signers store that invalid signature. Calling either signer again on that PSBT fails verification, overwrites the entry, and burns a second stateful counter.

## Does it matter

This is a low-severity defence-in-depth gap. Fault-free signing is unaffected, and the shipped examples verify finalized inputs before broadcast. Still, multi-party callers may export unfinalized PSBTs right after signing, exposing an earlier chain value (lowering that leaf's grinding cost from 128 to 89.10 bits in the worst single-chain case) while any retry burns an extra stateful leaf.

## What would fix it

Verify every fresh stateful signature with `bdk_shrincs::verify` before returning from `sign_message` or writing to the PSBT, and return an error without storing invalid bytes.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Call-Path Audit (`shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`)

Attribution: `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, files listed in `pins`, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub (`crates/shrincs/README.md` L67 states MIT or Apache-2.0). Not copied into this repository.

1. **No loop-completion or post-sign check in `bdk_shrincs` stateful signing:**
   - `chain_iter` (`crates/shrincs/src/wots.rs` L28-35) contains only `debug_assert!(start <= stop && stop <= CHAIN_MAX)` (omitted in release builds) and loops `for j in start..stop`, returning `node` with no iteration-count check.
   - `wots_c_sign` (`crates/shrincs/src/wots.rs` L190-218) derives each chain secret `sk = h.prf(...)` (L204-207), calls `chain_iter(h, sk, 0, *index, ...)` (L208-214), appends `node` straight to `out` (L215), and returns `Some(())` (L217) without recomputing `wots_c_pubkey_from_sig`.
   - `fxmss_sign` (`crates/shrincs/src/fxmss.rs` L61-101) calls `wots_c_sign`, appends the `leaf_depth` sibling nodes, and returns `Some(())` without recomputing the FXMSS root.
   - `sign_with_limit` (`crates/shrincs/src/lib.rs` L597-625) writes `leaf_height || r || leaf_index`, calls `fxmss_sign`, checks `debug_assert_eq!(sig.len(), ...)` (omitted in release builds), and returns `Ok(sig)` without calling `verify`.
2. **Framing-only check before PSBT insertion in both wallet signers:**
   - `ShrincsSigner::sign_message` (`src/shrincs/signer.rs` L242-269) durably reserves the next counter via `store.reserve(&self.public_key, structure)` (L254-256) and returns `bdk_shrincs::sign_with_limit(...)` directly without verifying the result against `self.public_key`.
   - `ShrincsSigner::sign_psbt_input` (`src/shrincs/signer.rs` L331-361) calls `self.sign_message(message.as_ref())?` (L347), then calls only `bdk_shrincs::signature_kind(&signature).expect("freshly made signature")` (L348-349), appends the sighash byte if non-default (L350-352), and inserts `signature` into `psbt.inputs[input_index].proprietary` (L358-360).
   - `p2mr::sign_pqc` (`src/p2mr/mod.rs` L443-470) calls `signer.sign_message(&shrincs_message)?` (L456), calls only `bdk_shrincs::signature_kind(&shrincs_signature)` (L457, without even unwrapping `None`), appends the signature and sighash byte (L458-459), and inserts the composite signature into `psbt.inputs[input_index].proprietary` (L467-469).
   - `bdk_shrincs::signature_kind` (`crates/shrincs/src/lib.rs` L306-327) explicitly documents: *"This checks the encoding only; it says nothing about validity."* It inspects only byte 0 (`indicator`), total byte length (`signature_len_from_indicator`), and `leaf_index < (1 << leaf_depth)` when `leaf_depth < 64`. It never reads any WOTS+C chain node or authentication-path node. An under-iterated chain has the exact expected length and header bytes, so `signature_kind` always accepts it.
3. **Retry behavior on the same PSBT (overwrite + second counter burn):**
   - On entry, `ShrincsSigner::sign_psbt_input` (`src/shrincs/signer.rs` L332-345) reads any existing proprietary entry, splits the sighash byte, and calls full `bdk_shrincs::verify(message.as_ref(), sig, TAPSCRIPT_CONTEXT, &self.public_key)` (L335-340), skipping (`continue`) only if `verify` returns `true`.
   - Likewise, `p2mr::sign_pqc` (`src/p2mr/mod.rs` L444-451) calls `check_signature` (`src/p2mr/mod.rs` L498-565), which runs `bdk_shrincs::verify(&signed, shrincs_signature, TAPSCRIPT_CONTEXT, &pk)` (L561), skipping only if `valid.is_ok()`.
   - When an under-iterated stateful signature was written on call 1, `wots_c_pubkey_from_sig` (`crates/shrincs/src/wots.rs` L221-245) advances chain `i` from `d_i` to `15` starting from the under-iterated node `x_i^(d_i - delta)` instead of `x_i^(d_i)`, landing `delta` steps short of the committed tip; `fxmss_pubkey_from_sig` therefore fails to match `sf_root`, and `bdk_shrincs::verify` returns `false`.
   - Consequently, a second call to `sign_psbt_input` or `p2mr::sign_pqc` on that same PSBT does **not** keep the invalid signature: it falls through to `sign_message`, calls `StateStore::reserve` (`src/shrincs/state.rs` L67-76) to durably consume a **second** stateful counter (`Next(0) -> Next(1) -> Next(2)`), and overwrites the proprietary map entry (`proprietary.insert(...)`). Because `StateStore::reserve` commits before signing ("store, then sign"), leaf 0 is never reused, but two stateful counters are consumed for one input despite the doc comment at `src/shrincs/signer.rs` L120-123 (*"re-running the signer on a PSBT does not consume state"*).
4. **Caller-side mitigation scope:**
   - The shipped examples `examples/shrincs.rs` (L103) and `examples/p2mr_signet.rs` (L316) call `verify_finalized_psbt_input` after finalizing the PSBT, which prevents broadcasting a faulted signature in single-signer end-to-end runs. However, library callers that serialize or forward an unfinalized PSBT between co-signers immediately after `sign_psbt_input` or `p2mr::sign_pqc` export the under-iterated WOTS+C bytes before finalization runs.
   - `crates/shrincs/README.md` (L57-63) notes that the crate is unreviewed and not for real funds, and `SHRINCS.md` (`PIN-R4-bip-src`, L3357-3364) mandates fault countermeasures only for stateless signing while stating that stateful faults are less likely to enable forgeries.

### 2. Clean-Room Verification and Security-Margin Quantification

Under Protocol F2, no upstream Rust code was compiled or executed. Instead, a clean-room stdlib Python 3 (`python3 -I`, `hashlib` SHA-256) script modeled both (a) the exact WOTS+C constant-sum dynamic program (`WOTS_C_CHAIN_COUNT = 32`, `CHAIN_MAX = 15`, `WOTS_C_CONSTANT_SUM = 240`) and (b) the stateful signing, `signature_kind` framing check, PSBT proprietary map insertion, `verify` check, and second-call retry counter progression.

1. **Exact constant-sum domination count (`delta` steps skipped on chain `i`):**
   - Total constant-sum 32-digit vectors: $M = 5{,}181{,}241{,}160{,}064{,}611{,}531{,}897{,}369{,}560{,}287{,}267{,}312 \approx 2^{121.9627}$.
   - If chain `i` with digit $d_i$ stops $\delta \in [1, d_i]$ steps early, the PSBT receives $x_i^{(d_i - \delta)}$. Any third party observing that PSBT can forward-hash the exposed chain nodes to produce a valid WOTS+C signature for every constant-sum vector $v \in \{0,\dots,15\}^{32}$ satisfying $\sum v_k = 240$, $v_k \ge d_k$ ($k \ne i$), and $v_i \ge d_i - \delta$.
   - Worst single-chain case ($d_i = 15$ stopped at $j = 0$, $\delta = 15$, balanced remaining 31 digits summing to 225, i.e., twenty-three 7s and eight 8s): $N = 511{,}584{,}328{,}464 \approx 2^{38.8962}$ dominated vectors, reducing expected uniform `H_grind` forging work on that leaf from $2^{128}$ to $2^{128} / N = 2^{89.1038}$ (a **38.8962-bit** reduction, matching `GRV-003937`).
   - Single-step skip ($\delta = 1$ with $d_i \ge 1$ and all 31 other digits $< 15$): $N = 32 = 2^5$ vectors (31 distinct vectors beyond $d$), reducing expected `H_grind` work from $2^{128}$ to $2^{123.0000}$ (a 5-bit reduction).
2. **Clean-room SHA-256 PSBT signer simulation (control vs. faulted):**
   - **Control (fault-free):** Call 1 consumed counter `0` (`next_counter = 1`), `signature_kind` returned `Some(Stateful { leaf_height: 251, leaf_index: 0 })`, inserted into PSBT, `verify_full` returned `True`. Call 2 on the same PSBT skipped signing (`next_counter` stayed `1`).
   - **Faulted run (chain 13 with $d_{13} = 15$ stopped at $j = 0$, $\delta = 15$):** Call 1 consumed counter `0` (`next_counter = 1`), `signature_kind` still returned `Some(Stateful { leaf_height: 251, leaf_index: 0 })`, inserted the invalid signature into the PSBT, and `verify_full` returned `False`. Forward-hashing the leaked chain-13 preimage from `0` to `14` and advancing one other chain by `1` produced a distinct constant-sum vector $v \ne d$ whose reconstructed leaf-0 public key matched the real leaf-0 public key (`True`). Call 2 on that same PSBT failed `verify_full`, consumed counter `1` (`next_counter = 2`), and overwrote the PSBT entry with a valid signature under counter `1`.

### 3. Prior-Art Comparison

- **`FND-033200` (accepted, `low`):** Reports missing WOTS+C verify-before-release in `SHRINCS/libshrincs` (`src/wots.c`, C library). This finding covers a distinct Tier-1 implementation (`shrincsnet/bdk-dev`, Rust) and its PSBT wallet layer (`ShrincsSigner::sign_psbt_input` and `p2mr::sign_pqc`), including the asymmetry between framing-only post-sign checking and full-verify retry counter burn.
- **`FND-034017` (accepted, `low`):** Covers stateless SLH-DSA hypertree signing (`stateless.rs`) rather than stateful WOTS+C chains and PSBT insertion.
- **`FND-001105` (accepted, `medium`):** Covers `p2mr::sign_pqc` P-521 and secp256k1 zero-aux nonce reuse leading to ECC key recovery, not stateful SHRINCS WOTS+C chain preimage exposure.
- **`FND-001990` (accepted, `low`):** Covers external stripping or tampering of an already-valid PSBT signature to force counter exhaustion, not self-emitted unverified faulted signatures.
- **`GRV-012306`, `GRV-003937`, `GRV-011060` (null results):** `GRV-012306` checked whether a faulted signature accepted by `signature_kind` could be spent as valid (it cannot) without analyzing WOTS+C chain preimage exposure in exported PSBTs; `GRV-003937` established the $2^{89.1038}$ mathematical lower bound; `GRV-011060` verified that store-then-sign prevents counter reuse on retry.
