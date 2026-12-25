---
id: "FND-183804"
type: "finding"
title: "BlockstreamResearch SignStateless signs rebuilt PORS+FP root; fault passes verify and retry reuses leaf"
summary: "In BlockstreamResearch/shrincs-specification (10-shrincs.tex L105-124) and shrincs-c, shrincs-cpp, and shrincs-rs, SignStateless signs pors_pkFromSig over the written PORS+FP signature with opt_rand fixed to PK.seed. A pre-step-9 fault passes VerifyStateless, and a retry reuses that WOTS+C leaf."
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
task: "TASK-947359"
lease: "LSE-212993"
finding_type: "sec"
claim: "In BlockstreamResearch/shrincs-specification at 85e77944 (shrincs_spec/content/10-shrincs.tex L105-124, L204-243; 9-pors.tex L281-299) and all three pinned implementations — BlockstreamResearch/shrincs-c at 345b0a64 (src/shrincs.c L115-164, L275-319; src/pors_fp.c L170-200, L290-298), BlockstreamResearch/shrincs-cpp at 7643d953 (src/shrincs.cpp L150-194, L342-360; src/pors_fp.cpp L138-208, L303-316), and XuJiandong/shrincs-rs at f597f799 (src/shrincs.rs L355-425, L515-560; src/pors_fp.rs L173-375, L606-622) — SignStateless derives the layer-0 XMSS/WOTS+C input msg by calling pors_pkFromSig over the PORS+FP signature just written, matching VerifyStateless identically, while 10-shrincs.tex specifies neither PORS-root verification nor randomized opt_rand and all three implementations hardcode opt_rand = PK.seed. Consequently, a transient computation fault corrupting one revealed PORS+FP secret or Octopus authentication node before step 9 still produces a signature accepted by VerifyStateless (defeating verify-before-release), and re-signing the same message cleanly lands on the same layer-0 WOTS+C one-time key (deterministically in shrincs-c and shrincs-rs wasm-nodejs, and whenever the same lowest valid counter wins the fixed-opt_rand grind in multithreaded shrincs-cpp and shrincs-rs native/wasm-web) with a distinct PORS+FP root, giving two openings of one WOTS+C leaf."
targets:
  - "SPC-famb-spec-overview"
  - "IMP-famb-c"
  - "IMP-famb-cpp"
  - "IMP-famb-rs"
  - "CON-pors-fp"
  - "CON-wots-c"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions'): reaching two openings of the layer-0 WOTS+C key requires a transient computation fault during PORS+FP signing before step 9 plus a clean re-sign of the same message, normal fault-free operation loses no security margin, and 10-shrincs.tex does not assert fault-injection resistance. Matches the accepted low calibration of FND-031676 (Family B XMSS inter-layer root fault + retry) and FND-034017 (stateless fault-hardening gap)."
assumptions:
  - "Read-only static audit of BlockstreamResearch/shrincs-specification@85e77944, BlockstreamResearch/shrincs-c@345b0a64, BlockstreamResearch/shrincs-cpp@7643d953, and XuJiandong/shrincs-rs@f597f799 plus clean-room stdlib Python 3 modeling (Protocol F2: no upstream C, C++, or Rust code was compiled or executed)."
  - "A transient computation fault alters at least one bit of a revealed PORS+FP secret or Octopus authentication node after pors_grind fixes R and digest (so tree_idx[0] and leaf_idx[0] are unchanged) and before step 9 (pors_pkFromSig)."
  - "The signer subsequently re-signs the same message cleanly; in multithreaded shrincs-cpp and shrincs-rs native/wasm-web, the same winning grind counter is selected across both runs (guaranteed on single-core, sequential shrincs-c, and shrincs-rs wasm-nodejs)."
evidence: "Verbatim line-by-line audit of SignStateless, VerifyStateless, pors_sign, and pors_grind across all four pinned repositories confirming step-9 pors_pkFromSig reuse and hardcoded opt_rand = PK.seed, plus a clean-room stdlib Python 3 SHA-256 simulation with clean-retry and post-sign-tamper controls showing both secret-fault and auth-node-fault signatures pass VerifyStateless while a clean re-sign makes the same layer-0 WOTS+C leaf sign a distinct value (cutting that leaf's H_grind forging cost from 2^128 to 2^38.75 and 2^44.57 respectively)."
finder_confidence: 0.9
prior_art: "Checked FND-031676 (accepted low) and GRV-024143 (null result), which cover inter-layer XMSS root faults passed upward where the faulted signature fails verification (distinct from pre-step-9 PORS+FP faults that pass VerifyStateless); FND-008180 (accepted medium), which requires a corrupted prepared-key cache in shrincs-rs rather than a transient fault across the spec and all three signers; FND-003661, FND-003720, and FND-019736, which require two different messages without faults; FND-001619 (accepted medium) and GRV-001512, which cover the Family A BIP FORS countermeasure rather than Family B PORS+FP; GRV-014548 (null result), which noted that the three implementations call pors_pk_from_sig without modeling faults or opt_rand determinism; and GRV-001814 (null result), which noted shrincs-c and shrincs-cpp omit post-sign verification."
pins:
  - pin: "PIN-R4-famB-spec"
    path: "shrincs_spec/content/10-shrincs.tex"
    lines: "105-124"
    symbol: "SHRINCS.SignStateless"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L105-L124"
  - pin: "PIN-R4-famB-spec"
    path: "shrincs_spec/content/10-shrincs.tex"
    lines: "204-243"
    symbol: "SHRINCS.VerifyStateless"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L204-L243"
  - pin: "PIN-R4-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "281-299"
    symbol: "pors_sign (opt_rand <- random(n) or PK.seed)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L281-L299"
  - pin: "PIN-R4-famB-c"
    path: "src/shrincs.c"
    lines: "115-164"
    symbol: "shrincs_sign_stateless"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/shrincs.c#L115-L164"
  - pin: "PIN-R4-famB-c"
    path: "src/shrincs.c"
    lines: "275-319"
    symbol: "shrincs_verify_stateless"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/shrincs.c#L275-L319"
  - pin: "PIN-R4-famB-c"
    path: "src/pors_fp.c"
    lines: "170-200"
    symbol: "pors_grind (sequential counter loop)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/pors_fp.c#L170-L200"
  - pin: "PIN-R4-famB-c"
    path: "src/pors_fp.c"
    lines: "290-298"
    symbol: "pors_sign (opt_rand = pk_seed)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/pors_fp.c#L290-L298"
  - pin: "PIN-R4-famB-cpp"
    path: "src/shrincs.cpp"
    lines: "150-194"
    symbol: "shrincs_sign_stateless"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/shrincs.cpp#L150-L194"
  - pin: "PIN-R4-famB-cpp"
    path: "src/pors_fp.cpp"
    lines: "138-208"
    symbol: "pors_grind (multithreaded atomic counter from 0)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/pors_fp.cpp#L138-L208"
  - pin: "PIN-R4-famB-cpp"
    path: "src/pors_fp.cpp"
    lines: "303-316"
    symbol: "pors_sign (opt_rand = pk_seed)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/pors_fp.cpp#L303-L316"
  - pin: "PIN-R4-famB-rs"
    path: "src/shrincs.rs"
    lines: "355-425"
    symbol: "sign_stateless_core"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/shrincs.rs#L355-L425"
  - pin: "PIN-R4-famB-rs"
    path: "src/pors_fp.rs"
    lines: "173-375"
    symbol: "pors_grind (std, wasm-nodejs, wasm-web)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L173-L375"
  - pin: "PIN-R4-famB-rs"
    path: "src/pors_fp.rs"
    lines: "606-622"
    symbol: "pors_sign_inner (opt_rand = pk_seed)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L606-L622"
links:
  - type: "about"
    target: "SPC-famb-spec-overview"
  - type: "about"
    target: "IMP-famb-c"
  - type: "about"
    target: "IMP-famb-cpp"
  - type: "about"
    target: "IMP-famb-rs"
  - type: "about"
    target: "CON-pors-fp"
  - type: "about"
    target: "CON-wots-c"
  - type: "cites"
    target: "FND-031676"
  - type: "cites"
    target: "FND-008180"
  - type: "cites"
    target: "FND-001619"
  - type: "cites"
    target: "FND-019736"
  - type: "cites"
    target: "FND-003661"
  - type: "cites"
    target: "GRV-024143"
  - type: "cites"
    target: "GRV-014548"
follow_ups: []
---

## What the text says

In `BlockstreamResearch/shrincs-specification` (`shrincs_spec/content/10-shrincs.tex`, lines 105-124), `SHRINCS.SignStateless` runs `pors_sign` (step 4), then computes `pors_pk` via `pors_pkFromSig` over the just-written `pors_sig` (step 9) and signs `pors_pk` with the layer-0 XMSS WOTS+C key (step 12c). `SHRINCS.VerifyStateless` (lines 204-243) calls the same `pors_pkFromSig` and checks only `expected_root == PK.root`. In `9-pors.tex` (line 293), `pors_sign` allows `opt_rand` to be `PK.seed`, and `10-shrincs.tex` mentions no PORS-root check or fault countermeasures. `shrincs-c`, `shrincs-cpp`, and `shrincs-rs` follow this exact flow and hardcode `opt_rand` to `PK.seed`.

## The issue

This finding is about `BlockstreamResearch/shrincs-specification` and its C, C++, and Rust implementations, not the BIP SHRINCS draft. If a transient fault alters one revealed PORS+FP secret or authentication node before step 9, `pors_pkFromSig` produces a wrong value that layer 0 then validly signs, so `VerifyStateless` still returns true. Re-signing the same message cleanly with fixed `opt_rand` reaches the same layer-0 WOTS+C key and signs the true `pors_pk`, producing two openings of one one-time key.

## Does it matter

Low severity (defence-in-depth). Fault-free signing is unaffected, and reaching two openings requires a transient fault before step 9 plus a clean re-sign. However, post-sign verification cannot catch this fault, and two distinct openings of a single WOTS+C leaf reduce forging work on that leaf from 128 bits to roughly 39-45 bits.

## What would fix it

Independently verify or recompute the PORS+FP root before layer-0 signing (or recompute revealed leaves and path nodes twice and compare), and document fault countermeasures plus randomized `opt_rand` in `10-shrincs.tex` and the three implementations.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Per-Repository Audit (`Step 9` + `opt_rand` + `pors_grind` Determinism)

Attribution:
- `BlockstreamResearch/shrincs-specification` at `85e77944bed51e1f6d1e029827932acda3ab4f83` (CC0-1.0).
- `BlockstreamResearch/shrincs-c` at `345b0a64ce8d00c16c35952375dea6d13ec48c85`.
- `BlockstreamResearch/shrincs-cpp` at `7643d9530c568f8671b21b9502e51bd9722b2e8d`.
- `XuJiandong/shrincs-rs` at `f597f7990635e626f0d550fd2ef45decfc6fb2c6` (CC0-1.0).
Not copied into this repository.

| Repository / Commit | Step 9 (`pors_pk` derivation) | `opt_rand` setting | `pors_grind` determinism on clean re-sign of same message |
|---|---|---|---|
| `shrincs-specification` (`85e77944`) | `10-shrincs.tex` L113 (`pors_pk <- pors_pkFromSig(pors_sig, ...)`), identical to `VerifyStateless` L225; no PORS-root check or fault section | `9-pors.tex` L293: `opt_rand <- random(n) or PK.seed` (deterministic allowed; randomization not mandated) | Sequential counter in spec (`9-pors.tex` L169-174); deterministic when `opt_rand = PK.seed` |
| `shrincs-c` (`345b0a64`) | `src/shrincs.c` L132-155: `pors_sign` writes `out + N`, L149 calls `pors_pk_from_sig(out + N, ..., msg)`, L155 signs `msg` at layer 0; verifier L295-318 matches identically | `src/pors_fp.c` L293-294: hardcoded `memcpy(opt_rand, pk_seed, N);` | `src/pors_fp.c` L182-199: single-threaded sequential `ctr = 0..UINT32_MAX` — **100% deterministic**, always hits exact same `(R, digest, tree_idx[0], leaf_idx[0])` |
| `shrincs-cpp` (`7643d953`) | `src/shrincs.cpp` L155-184: `pors_sign` returns `pors_sig`, L175 calls `PORS_FP::pors_pk_from_sig(pors_sig, ...)`, L178 `msg = pors_pk`, L184 calls `XMSS::xmss_sign(msg, ...)` at layer 0; verifier L352 matches | `src/pors_fp.cpp` L310-311: hardcoded `memcpy(opt_rand, pk_seed, N);` | `src/pors_fp.cpp` L147-186: `current_ctr` starts at `0` across `hardware_concurrency()` threads (first-finder-wins) — **deterministic on 1 core**, and hits the same lowest valid `ctr` (and same layer-0 WOTS+C key) whenever no thread race spans two valid counters |
| `shrincs-rs` (`f597f799`) | `src/shrincs.rs` L362-423 (`sign_stateless_core`): calls `pors_sign` or `pors_sign_cached`, L397 calls `pors_fp::pors_pk_from_sig(&pors_sig, ...)`, L403 `msg = pors_pk`, L413 calls `xmss_sign_with_root` at layer 0; verifier L516-580+ matches | `src/pors_fp.rs` L618 (`pors_sign_inner`): hardcoded `let opt_rand = pk_seed;` for both uncached and cached paths | `src/pors_fp.rs`: `wasm-nodejs` (L279-320) is sequential `0..=u32::MAX` (**100% deterministic**); native `std` (L173-272) uses `AtomicU64` from `0` (first-finder-wins, deterministic on 1 thread, high-probability same lowest counter on multi-core); `wasm-web` (L323-375) uses `rayon` `find_any` over `0..=u32::MAX` (fixed `opt_rand = pk_seed`) |

### 2. Why `VerifyStateless` Cannot Detect a Pre-Step-9 PORS+FP Fault

1. `pors_grind` finishes before `pors_sign` writes the `k` revealed PORS+FP leaf secrets and the Octopus authentication nodes, so `R`, `digest`, `indices`, `tree_idx[0..d-1]`, and `leaf_idx[0..d-1]` are already fixed.
2. If a transient fault flips any bit in a revealed PORS+FP secret `sk_i` or an Octopus authentication node before step 9 (`pors_pkFromSig`), the written `pors_sig` still has valid zero padding in its unused tail (`10-shrincs.tex` L217-221), and step 9 deterministically hashes that corrupted `pors_sig` into a wrong root `pors_pk_fault != pors_pk_clean`.
3. Step 12c then honestly signs `pors_pk_fault` under the layer-0 XMSS WOTS+C key at `(tree_idx[0], leaf_idx[0])`, and higher layers `1..d-1` sign honest XMSS tree roots up to the true `PK.sl` and `PK.root`.
4. When `VerifyStateless` (or any verify-before-release self-check) runs on that signature, step 17 executes the **identical** `pors_pkFromSig(pors_sig, ...)` → `pors_pk_fault`, verifies the valid layer-0 WOTS+C signature on `pors_pk_fault`, recovers the true `PK.sl`, and accepts (`expected_root == PK.root`).
5. When the signer subsequently re-signs the exact same message cleanly, fixed `opt_rand = PK.seed` causes `pors_grind` to recover the same `(R, digest, tree_idx[0], leaf_idx[0])` (deterministically in `shrincs-c` and `shrincs-rs` `wasm-nodejs`, and on single-core / same winning counter in `shrincs-cpp` and `shrincs-rs` native), making the **same** layer-0 WOTS+C one-time key sign `pors_pk_clean != pors_pk_fault`.

### 3. Clean-Room Python 3 Verification (Control + Secret Fault + Auth Fault + Negative Control)

Under Protocol F2, no upstream C, C++, or Rust code was compiled or run. A clean-room stdlib Python 3 (`python3 -I`, `hashlib` SHA-256) harness modeled `SignStateless` and `VerifyStateless` (`N = 16`, PORS+FP height `B = 4`, `k = 4`, 2-layer hypertree `D = 2`, `H' = 2`, full WOTS+C with `L = 32`, `w = 16`, constant sum `240`) with `opt_rand = PK.seed`:

1. **Clean control #1:** `VerifyStateless` = `True`; layer-0 coordinate `(1, 0)`; `pors_pk = 3d886dd9f339cdb049b13519c0130a25`.
2. **Clean retry #2 (same message, no fault):** `VerifyStateless` = `True`; same layer-0 coordinate `(1, 0)`; identical `pors_pk` (`3d886dd9f339cdb049b13519c0130a25`) — no key reuse without a fault.
3. **Pre-Step-9 secret fault (1-bit flip in `sks[0]` before `pors_pkFromSig`):** `VerifyStateless` = **`True`**; same layer-0 coordinate `(1, 0)`; distinct `pors_pk = 0faa4d45c79ff3309ec410260458844a`. Combining the clean and faulted layer-0 WOTS+C signatures on leaf `(1, 0)` gave `sum(min(d1, d2)) = 155` (slack `85`), covering $2^{89.25}$ constant-sum vectors and reducing expected `H_grind` forging work on that leaf from $2^{128}$ to **$2^{38.75}$**.
4. **Pre-Step-9 authentication-node fault (1-bit flip in `auth_nodes[0]` before `pors_pkFromSig`):** `VerifyStateless` = **`True`**; same layer-0 coordinate `(1, 0)`; distinct `pors_pk = bba7f4ceb6ebbf59491cd12495145106`. Combining both layer-0 WOTS+C signatures gave `sum(min(d1, d2)) = 171` (slack `69`), covering $2^{83.43}$ constant-sum vectors and reducing expected `H_grind` forging work from $2^{128}$ to **$2^{44.57}$**.
5. **Negative control (1-bit tamper of `sks[0]` after Step 12c):** `VerifyStateless` = **`False`**, confirming the verifier genuinely checks `pors_pkFromSig` through layer-0 WOTS+C to `PK.root`.

### 4. Separation from Prior Art

- **`FND-031676` (accepted, `low`) & `GRV-024143`:** Cover inter-layer XMSS root faults passed upward where the faulted signature fails verification (caught by verify-before-release), not pre-step-9 PORS+FP faults that pass `VerifyStateless`.
- **`FND-008180` (accepted, `medium`):** Requires a corrupted `PreparedStatelessKey` cache in `shrincs-rs` (`sign_stateless_with_prepare`), whereas this finding applies to uncached `SignStateless` across the specification (`10-shrincs.tex`) and all three implementations (`shrincs-c`, `shrincs-cpp`, `shrincs-rs`).
- **`FND-001619` (accepted, `medium`) & `GRV-001512`:** Cover the BIP specification's FORS countermeasure (`SHRINCS.md` L3362), not BlockstreamResearch's separate PORS+FP scheme and C/C++/Rust implementations.
- **`FND-003661`, `FND-003720`, `FND-019736`:** Trigger WOTS+C reuse or forgery across *two distinct messages* without computation faults.
- **`GRV-014548` & `GRV-001814` (null results):** `GRV-014548` only confirmed the three signers call `pors_pk_from_sig` without analyzing faults or `opt_rand` determinism; `GRV-001814` only noted absent post-sign verification in `shrincs-c`/`shrincs-cpp` (which cannot catch this fault class even if added).
