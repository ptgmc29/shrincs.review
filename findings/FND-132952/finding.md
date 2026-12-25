---
id: "FND-132952"
type: "finding"
title: "shrincs-cpp shrincs_sign_stateful omits length; tests/bench.cpp formula overcounts terminal leaf by 16B"
summary: "In shrincs-cpp, shrincs_sign_stateful returns a raw pointer without length, sets state.q = HSF + 1, and allocates MAX_SF_SIZE bytes. Reusing README-linked tests/bench.cpp's unclamped formula (run once at q=1) at state.q = HSF + 1 yields MAX_SF_SIZE + 16, misrouting verify and over-reading heap."
authors: [1548902]
created: "2026-12-20T03:54:00Z"
updated: "2026-12-20T04:05:30Z"
license: "MIT"
baseline: "R4"
task: "TASK-935039"
lease: "LSE-147782"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (severity-3): 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' No unforgeability or key-secrecy property fails, and shrincs_verify_stateful verifies the terminal leaf correctly when given its true length MAX_SF_SIZE; as shipped, tests/bench.cpp invokes shrincs_sign_stateful only once (state.q = 0 -> 1). However, shrincs_sign_stateful's raw-pointer API allocates MAX_SF_SIZE bytes on the heap without returning output length while advancing state.q to HSF + 1, and reusing README.md's official integration formula (tests/bench.cpp L85, L88: WOTS_SIGN_LEN + state.q * N + N) up to the valid terminal stateful leaf (q = HSF + 1) yields MAX_SF_SIZE + 16, causing deterministic verification rejection, a deterministic 16-byte heap over-read on caller serialization/printing, and a conditional 4-byte (B, L) or 12-byte (B32) heap over-read in shrincs_verify_stateless if earlier parsing gates pass."
claim: "In BlockstreamResearch/shrincs-cpp at commit 7643d9530c568f8671b21b9502e51bd9722b2e8d (PIN-R4-famB-cpp), include/shrincs.h (L46) and src/shrincs.cpp (L97-135) define SHRINCS::shrincs_sign_stateful returning a raw heap pointer unsigned char* with no output-length parameter and no public stateful-length helper. On the valid terminal stateful leaf (entry state.q == HSF, producing q = HSF + 1), src/shrincs.cpp assigns state.q = q (= HSF + 1) at L120 before clamping only its local variable q to HSF at L123-126 and allocating N + WOTS_SIGN_LEN + HSF * N = MAX_SF_SIZE bytes at L128 (2,564 B for SHRINCS_B, 3,668 B for default SHRINCS_B32, 4,100 B for SHRINCS_L). In README.md (L31-32), the repository links tests/bench.cpp as its official usage example; although tests/bench.cpp as shipped calls shrincs_sign_stateful only once at state.q = 0 -> 1, it computes the stateful signature length via the unclamped formula WOTS_SIGN_LEN + state.q * N + N at L88 (and N + WOTS_SIGN_LEN + state.q * N in commented print_hex at L85). Reusing that official formula across a key's stateful lifetime up to state.q == HSF + 1 yields MAX_SF_SIZE + 16 (2,580 B for SHRINCS_B, 3,684 B for SHRINCS_B32, 4,116 B for SHRINCS_L), exceeding the library's heap allocation by 16 bytes. Consequently: (1) passing this length to shrincs_verify (src/shrincs.cpp L422-432) fails sig_len <= MAX_SF_SIZE at src/shrincs.cpp L424 and deterministically misroutes the valid terminal stateful signature to shrincs_verify_stateless (src/shrincs.cpp L430), causing deterministic false verification failure (and triggering the FND-004045 four-buffer heap leak when pors_octopus rejects at src/shrincs.cpp L319-323); (2) any caller using the example formula to serialize, hash, or print signature (as in tests/bench.cpp L85) deterministically reads 16 bytes past the library's heap allocation; and (3) inside shrincs_verify_stateless (src/shrincs.cpp L279-420), the fixed SL_SIZE read span (2,568 B for B, 3,680 B for B32, 4,104 B for L) extends 4 bytes (B, L) or 12 bytes (B32) past the MAX_SF_SIZE heap buffer specifically at XMSS::xmss_pk_from_sig (src/xmss.cpp L62) on the final hypertree layer D - 1, auth node H_PRIME - 1, reached only if the interpreted bytes first pass pors_octopus (src/shrincs.cpp L319), the zero-padding loop (src/shrincs.cpp L326-340), and WOTS_C::wots_digest (src/wots_c.cpp L326-332) on all D layers."
targets:
  - "IMP-famb-cpp"
assumptions:
  - "An integrator follows README.md (L28-38) and tests/bench.cpp (L80-93) to sign and verify stateful signatures across a key's full stateful lifetime up to the valid terminal leaf q = HSF + 1 (entry state.q == HSF)."
  - "Parameters are evaluated from include/constants.h across all three parameter sets: SHRINCS_B (HSF = 141, L = 16, D = 2, H_PRIME = 12, MAX_SF_SIZE = 2,564, SL_SIZE = 2,568), default SHRINCS_B32 (HSF = 210, L = 16, D = 4, H_PRIME = 8, MAX_SF_SIZE = 3,668, SL_SIZE = 3,680), and SHRINCS_L (HSF = 189, L = 64, D = 2, H_PRIME = 12, MAX_SF_SIZE = 4,100, SL_SIZE = 4,104)."
  - "Static source inspection of BlockstreamResearch/shrincs-cpp at 7643d9530c568f8671b21b9502e51bd9722b2e8d and clean-room stdlib-only Python 3 arithmetic verification only; no C++ target code was compiled or executed."
evidence: "Blob-verified static audit of BlockstreamResearch/shrincs-cpp at commit 7643d9530c568f8671b21b9502e51bd9722b2e8d across include/shrincs.h (L32-51, blob 73a9a9ed0391bf7cda43230d89aa9d0ece6d17ec), include/constants.h (L7-60, blob 1c095a51a8d1c67543d1efd0e556e5d46e09fe47), src/shrincs.cpp (L97-135, L212-432, blob c7a29587d03321172acc410640461ac279ca0491), src/uxmss.cpp (L132-151, blob 222b7cde1ae61ea8b8b8c487e6f78489fbf04930), src/xmss.cpp (L52-81, blob b2bae780ec6fad80e69faa70de3bd26f739c22d2), src/wots_c.cpp (L282-364, blob 148bfb314e1d627fda27e66c60700a4f45ce0387), tests/bench.cpp (L75-94, blob 489e09d4bf6c5fafdadd1e4a11942d213a8feb1f), README.md (L28-38, blob 8d6ebb7f98c4d6f311f55944795a1296068f287e), tests/tests.cpp (L103-155, blob 1c6180fb5b85617863884e18f7bcad2307e36fd6), kat/kat_gen_pass.cpp (L81-84, blob 99e8a706d6ae7a745db1e5a03f1897bc3fed2346), and kat/kat_gen_fail.cpp (L78-81, blob e84eace85fc4cdd6c41d01597d5e59691a5aa374), paired with clean-room stdlib-only python3 -I verification of exact byte spans and WOTS+C sum-gate probabilities across SHRINCS_B, SHRINCS_B32, and SHRINCS_L."
finder_confidence: 0.99
prior_art: "Checked all merged findings, graveyard records, open PRs, and MCP context_pack / duplicate_check on IMP-famb-cpp (including FND-000783, FND-005771, FND-013359, FND-006553, FND-004045, FND-004236, GRV-015379, FND-004887, FND-005884, FND-007090, FND-065024, FND-065447, FND-005984, FND-006688, FND-014630, FND-020441, and FND-006873): zero duplicates. Distinct from FND-000783 (verifier-side missing exact SL_SIZE check under true length), FND-005771 (tests/tests.cpp hardcoded HSF=189 under B32), FND-013359 (tests/tests.cpp mutation gaps), FND-006553 (tests/bench.cpp nullptr/exit-0/hex helpers), FND-004236 (separate DmitriiKJ/ledger_shrincs repo), and GRV-015379 (shrincs-c null-result where the caller allocates MAX_SF_SIZE+16 > SL_SIZE causing 0 B OOB; in shrincs-cpp, the library itself allocates MAX_SF_SIZE and returns an unsized raw unsigned char*, so reusing tests/bench.cpp's formula genuinely over-reads the library heap buffer by 16 B and conditionally 4/12 B in shrincs_verify_stateless)."
pins:
  - pin: "PIN-R4-famB-cpp"
    path: "include/shrincs.h"
    lines: "32-51"
    symbol: "SHRINCS::State and shrincs_sign_stateful / shrincs_verify public API declarations"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/include/shrincs.h#L32-L51"
  - pin: "PIN-R4-famB-cpp"
    path: "include/constants.h"
    lines: "7-60"
    symbol: "Parameters constants for SHRINCS_B, SHRINCS_B32, SHRINCS_L, MAX_SF_SIZE, and SL_SIZE"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/include/constants.h#L7-L60"
  - pin: "PIN-R4-famB-cpp"
    path: "src/shrincs.cpp"
    lines: "97-135"
    symbol: "SHRINCS::shrincs_sign_stateful assigning state.q = HSF + 1 before clamping local q and allocating MAX_SF_SIZE"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/shrincs.cpp#L97-L135"
  - pin: "PIN-R4-famB-cpp"
    path: "src/shrincs.cpp"
    lines: "212-432"
    symbol: "SHRINCS::shrincs_verify_stateful, shrincs_verify_stateless fixed SL_SIZE parsing, and shrincs_verify dispatch"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/shrincs.cpp#L212-L432"
  - pin: "PIN-R4-famB-cpp"
    path: "src/uxmss.cpp"
    lines: "132-151"
    symbol: "UXMSS::uxmss_sign clamping local q > HSF to HSF before allocating WOTS_SIGN_LEN + q * N"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/uxmss.cpp#L132-L151"
  - pin: "PIN-R4-famB-cpp"
    path: "src/xmss.cpp"
    lines: "52-81"
    symbol: "XMSS::xmss_pk_from_sig copying auth + N * i for i = 0..H_PRIME - 1"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/xmss.cpp#L52-L81"
  - pin: "PIN-R4-famB-cpp"
    path: "src/wots_c.cpp"
    lines: "282-364"
    symbol: "WOTS_C::wots_pk_from_sig throwing when wots_digest sum != SWN"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/wots_c.cpp#L282-L364"
  - pin: "PIN-R4-famB-cpp"
    path: "tests/bench.cpp"
    lines: "75-94"
    symbol: "README-linked stateful sign/verify example using unclamped WOTS_SIGN_LEN + state.q * N + N"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/tests/bench.cpp#L75-L94"
  - pin: "PIN-R4-famB-cpp"
    path: "README.md"
    lines: "28-38"
    symbol: "Usage section linking tests/bench.cpp as the official C++ example"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/README.md#L28-L38"
  - pin: "PIN-R4-famB-cpp"
    path: "tests/tests.cpp"
    lines: "103-155"
    symbol: "SHRINCSTest.StatefulSignVerify manually subtracting 1 at terminal leaf"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/tests/tests.cpp#L103-L155"
  - pin: "PIN-R4-famB-cpp"
    path: "kat/kat_gen_pass.cpp"
    lines: "81-84"
    symbol: "Private static sf_siglen(q) clamping q > HSF to HSF"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/kat/kat_gen_pass.cpp#L81-L84"
  - pin: "PIN-R4-famB-cpp"
    path: "kat/kat_gen_fail.cpp"
    lines: "78-81"
    symbol: "Private static sf_siglen(q) clamping q > HSF to HSF"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/kat/kat_gen_fail.cpp#L78-L81"
evidence_receipts:
  - claim: "shrincs_sign_stateful returns unsigned char* with no output length, sets state.q = HSF + 1 at L120, clamps local q to HSF at L123-126, and allocates MAX_SF_SIZE bytes at L128."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of include/shrincs.h L32-51 and src/shrincs.cpp L97-135 at commit 7643d9530c568f8671b21b9502e51bd9722b2e8d."
  - claim: "README-linked tests/bench.cpp L85 and L88 compute WOTS_SIGN_LEN + state.q * N + N = MAX_SF_SIZE + 16 at state.q == HSF + 1."
    pin_index: 7
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of README.md L28-38 and tests/bench.cpp L75-94."
  - claim: "Clean-room Python arithmetic on include/constants.h confirms MAX_SF_SIZE (2564/3668/4100), unclamped +16 B overcount (2580/3684/4116), and SL_SIZE +4/+12/+4 B excess over MAX_SF_SIZE."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Standalone stdlib-only python3 -I calculation across SHRINCS_B, SHRINCS_B32, and SHRINCS_L; no C++ target binary was compiled or executed."
  - claim: "shrincs_verify L424 routes sig_len > MAX_SF_SIZE to shrincs_verify_stateless, where reaching the final XMSS layer is gated by pors_octopus (L319), zero-padding (L326-340), and D-layer WOTS_C checks (L368-394)."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static control-flow trace across src/shrincs.cpp L212-432."
  - claim: "XMSS::xmss_pk_from_sig L62 copies N bytes from auth + N * i, spanning 4 B (B, L) or 12 B (B32) past MAX_SF_SIZE on layer D - 1, i = H_PRIME - 1."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of src/xmss.cpp L52-81 and src/wots_c.cpp L282-364."
links:
  - type: "about"
    target: "IMP-famb-cpp"
  - type: "cites"
    target: "PIN-R4-famB-cpp"
  - type: "cites"
    target: "FND-000783"
    note: "Covers shrincs_verify_stateless missing exact SL_SIZE check when callers supply the true signature length; distinct from shrincs_sign_stateful omitting output length and tests/bench.cpp overcomputing terminal-leaf sig_len by +16 bytes."
  - type: "cites"
    target: "FND-005771"
    note: "Covers tests/tests.cpp hardcoding SHRINCS_L HSF=189 under default SHRINCS_B32 (HSF=210), uninitialized stack keys, Makefile brew, and truncation_bug_demo.cpp leaks; does not cover tests/bench.cpp L85/L88 or shrincs_sign_stateful missing output length."
  - type: "cites"
    target: "FND-013359"
    note: "Covers mutation test-coverage gaps in tests/tests.cpp at q=HSF and PORS+FP padding; does not cover tests/bench.cpp or shrincs_sign_stateful API length omission."
  - type: "cites"
    target: "FND-006553"
    note: "Covers tests/bench.cpp missing nullptr checks, exit-0 on failure, and hex helpers; does not cover tests/bench.cpp L85/L88 +16-byte terminal-leaf length error."
  - type: "cites"
    target: "FND-004045"
    note: "Covers four-buffer heap leak in shrincs_verify_stateless on pors_octopus failure (src/shrincs.cpp L319-323), triggered when the misrouted terminal stateful signature fails pors_octopus."
  - type: "cites"
    target: "GRV-015379"
    note: "Null-result on separate BlockstreamResearch/shrincs-c repo where caller allocates MAX_SF_SIZE+16 > SL_SIZE (0 B OOB); here shrincs-cpp's library allocates MAX_SF_SIZE and returns an unsized unsigned char*, causing genuine 16 B caller heap OOB and conditional 4/12 B verifier OOB."
  - type: "cites"
    target: "FND-004236"
    note: "Covers analogous q=142 +16-byte length computation on the separate DmitriiKJ/ledger_shrincs repository (PIN-R1-famB-ledger), not BlockstreamResearch/shrincs-cpp."
  - type: "cites"
    target: "FND-004887"
    note: "Distinct finding covering shrincs_verify_stateful <16-byte OOB memcpy and uint32_t auth_len wrap."
  - type: "cites"
    target: "FND-005884"
    note: "Distinct finding covering component header mismatches and direct UXMSS/WOTS bounds."
  - type: "cites"
    target: "FND-007090"
    note: "Distinct docs finding covering tests/bench.cpp timing B32 in ms versus cpb.md cycles for B and L."
  - type: "cites"
    target: "FND-065024"
    note: "Distinct finding covering direct component calls to pors_pk_from_sig and xmss_pk_from_sig without remaining-length checks."
  - type: "cites"
    target: "FND-065447"
    note: "Distinct finding covering shrincs-c wots_grind counter exhaustion."
  - type: "cites"
    target: "FND-005984"
    note: "Distinct finding covering shrincs-rs pors_grind ADRS zeroing."
  - type: "cites"
    target: "FND-006688"
    note: "Distinct finding covering shrincs-rs make kat header dependencies."
  - type: "cites"
    target: "FND-014630"
    note: "Distinct finding covering unvalidated cached PK.root/PK.sf/PK.sl in Family B SecretKey."
  - type: "cites"
    target: "FND-020441"
    note: "Distinct finding covering WOTS+C chain() 32-bit start+steps wrap."
  - type: "cites"
    target: "FND-006873"
    note: "Distinct finding covering negative KAT offset coverage across Rust and C++."
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon"
      role: "Investigator and Drafter"
    - tool: "antigravity"
      model: "gemini-4-neon"
      role: "Adversarial Cold-Auditor"
---

# shrincs-cpp shrincs_sign_stateful omits length; tests/bench.cpp formula overcounts terminal leaf by 16B

## What the text says

In `BlockstreamResearch/shrincs-cpp`, `include/shrincs.h` (line 46) and `src/shrincs.cpp` (lines 97–135) define `shrincs_sign_stateful` returning a raw `unsigned char*` without an output length or public length helper. At the final stateful leaf (`q = HSF + 1`), `src/shrincs.cpp` sets `state.q = HSF + 1` (line 120), clamps only local `q` to `HSF` (lines 123–126), and allocates `MAX_SF_SIZE` bytes (line 128). `README.md` (line 32) links `tests/bench.cpp` (which signs once at `q = 1`), where line 88 passes `WOTS_SIGN_LEN + state.q * N + N` to `shrincs_verify`.

## The issue

This finding concerns `BlockstreamResearch/shrincs-cpp`, not the SHRINCS specification. Because `shrincs_sign_stateful` allocates `MAX_SF_SIZE` bytes without returning length while leaving `state.q = HSF + 1`, reusing `tests/bench.cpp`'s formula at `q = HSF + 1` gives `MAX_SF_SIZE + 16` (`2,580` B, `3,684` B32, `4,116` L) for a `MAX_SF_SIZE` heap buffer (`2,564`, `3,668`, `4,100`). At `src/shrincs.cpp` line 424, `sig_len <= MAX_SF_SIZE` fails, misrouting the valid signature to `shrincs_verify_stateless`.

## Does it matter

Yes, at low severity. Although `tests/bench.cpp` runs once at `q = 1`, integrators reusing its formula hit deterministic verification failure on every key's final stateful leaf and a 16-byte heap over-read on serialization or printing (line 85). In `shrincs_verify_stateless`, `SL_SIZE` reads 4 bytes (B, L) or 12 bytes (B32) past the buffer if earlier checks pass. Key secrecy and unforgeability hold.

## What would fix it

Return a sized buffer (or write `out_len`) from `shrincs_sign_stateful`, export a length helper clamping `q` to `HSF`, and update `tests/bench.cpp` lines 85 and 88.

## Words I introduce

- *Terminal stateful leaf*: the final valid stateful signing index `q = HSF + 1` of an unbalanced XMSS tree of height `HSF`, whose authentication path has `HSF` (`q - 1`) sibling nodes rather than `q`.

---

## Detailed Analysis

### Direct Answer to `ASK-012659` (`TASK-935039`)

Verified against `BlockstreamResearch/shrincs-cpp` at pinned commit `7643d9530c568f8671b21b9502e51bd9722b2e8d` (`PIN-R4-famB-cpp`, targeting `IMP-famb-cpp`):

**Yes — with an essential reachability distinction on the stateless verifier's 4-to-12-byte over-read.** Specifically:

1. **`shrincs_sign_stateful` API contract (`include/shrincs.h` L46; `src/shrincs.cpp` L97–135; `src/uxmss.cpp` L132–151):**
   - `SHRINCS::shrincs_sign_stateful` returns a raw `unsigned char*` with no output-length out-parameter, no `std::vector` return type, and no public length-calculation helper anywhere in `include/shrincs.h` (L32–51).
   - At entry with `state.q == HSF` (the valid final stateful leaf), `src/shrincs.cpp` L103 computes `uint32_t q = state.q + 1` (`HSF + 1`), passes the upper bound check `if (q > HSF + 1)` at `src/shrincs.cpp` L104, calls `UXMSS::uxmss_sign` at `src/shrincs.cpp` L119 (`src/uxmss.cpp` L139–144 clamps its local `q` to `HSF` and allocates `WOTS_SIGN_LEN + HSF * N` bytes), and writes **`state.q = q` (`HSF + 1`)** at `src/shrincs.cpp` L120.
   - Only *after* updating `state.q` does `shrincs_sign_stateful` clamp its local variable `q` (`if (q > HSF) { q -= 1; }`, `src/shrincs.cpp` L123–126) and allocate `new unsigned char[N + WOTS_SIGN_LEN + q * N]` at `src/shrincs.cpp` L128 — yielding an exact heap allocation of **`MAX_SF_SIZE = N + WOTS_SIGN_LEN + HSF * N`** bytes (`include/constants.h` L58).
   - Every internal harness that handles `q = HSF + 1` had to work around this missing API output length manually: `kat/kat_gen_pass.cpp` (L81–84) and `kat/kat_gen_fail.cpp` (L78–81) each define a private `static uint32_t sf_siglen(uint32_t q) { return N + WOTS_SIGN_LEN + (q > HSF ? HSF : q) * N; }`, and `tests/tests.cpp` (L137) switches ad hoc to `WOTS_SIGN_LEN + (state.q - 1) * N + N`.

2. **README-linked example miscalculation (`README.md` L28–38; `tests/bench.cpp` L75–94):**
   - `README.md` L31–32 designates `./tests/bench.cpp` as the library's official C++ usage example (`See example [here](./tests/bench.cpp)`).
   - `tests/bench.cpp` as shipped invokes `shrincs_sign_stateful` only once at `state.q = 0 -> 1` (L80, where the formula matches `324` B for `B`/`B32` or `1,092` B for `L`), so running `tests/bench.cpp` verbatim does not reach `HSF + 1`. However, `tests/bench.cpp` L85 shows `// print_hex(signature, N + WOTS_SIGN_LEN + state.q * N);` and L88 passes `WOTS_SIGN_LEN + state.q * N + N` as `sig_len` to `shrincs_verify` with no clamp to `HSF`.
   - For non-terminal leaves `state.q = 1..HSF`, this matches the allocated length (matched control). When an integrator reuses that README-linked formula across a key's stateful lifetime up to the valid terminal stateful leaf `state.q == HSF + 1`, the formula evaluates to **`MAX_SF_SIZE + N = MAX_SF_SIZE + 16`** across all three parameter sets (`include/constants.h` L7–60).

3. **Three distinct downstream effects at `state.q == HSF + 1`:**
   - **Effect A — Deterministic false verification rejection (`src/shrincs.cpp` L422–432):** `shrincs_verify` dispatches via `if (sig_len <= MAX_SF_SIZE)` (`src/shrincs.cpp` L424). Because `MAX_SF_SIZE + 16 > MAX_SF_SIZE`, the valid terminal stateful signature is deterministically routed to `shrincs_verify_stateless` (`src/shrincs.cpp` L430) instead of `shrincs_verify_stateful` (`src/shrincs.cpp` L212–277, which handles `q = HSF + 1` via `last_sf_level` at `src/shrincs.cpp` L233–247 when given `sig_len == MAX_SF_SIZE`). Verification therefore deterministically returns `false` on every key's final stateful leaf (and when `pors_octopus` returns `false` at `src/shrincs.cpp` L319–323, this misrouted path also leaks `adrs`, `sf`, `digest`, and `xof_out` per `FND-004045`).
   - **Effect B — Deterministic 16-byte heap over-read in callers consuming the example length formula directly:** Any caller applying `tests/bench.cpp`'s formula `N + WOTS_SIGN_LEN + state.q * N` to serialize, transmit, hash, or print `signature` (including uncommenting `tests/bench.cpp` L85 `print_hex(signature, N + WOTS_SIGN_LEN + state.q * N)`) unconditionally reads bytes `[MAX_SF_SIZE, MAX_SF_SIZE + 16)` — **16 bytes past the end** of the `new unsigned char[MAX_SF_SIZE]` heap buffer.
   - **Effect C — Conditional 4-byte (`SHRINCS_B`, `SHRINCS_L`) or 12-byte (`SHRINCS_B32`) heap over-read inside `shrincs_verify_stateless` (`src/shrincs.cpp` L279–420; `src/xmss.cpp` L52–81; `src/wots_c.cpp` L282–364):**
     - Because `shrincs_verify_stateless` takes no length parameter (`FND-000783`), its full parsing span is `SL_SIZE = N + PORS_SIGN_LEN + D * XMSS_SIGN_LEN` bytes (`2,568` B for `SHRINCS_B`, `3,680` B for default `SHRINCS_B32`, `4,104` B for `SHRINCS_L`).
     - Every read prior to the final XMSS authentication node stays strictly inside `[0, MAX_SF_SIZE)`: `sf` is `[0, 16)`, `pors_sig` is `[16, 1600)` (`B`/`L`) or `[16, 2000)` (`B32`), hypertree layers `0 .. D - 2` plus layer `D - 1`'s `wots_sig` and `auth[0 .. H_PRIME - 2]` end at `2,552` (`B`), `3,664` (`B32`), and `4,088` (`L`).
     - Only the very last `memcpy(auth_node, auth + N * i, N)` (`src/xmss.cpp` L62) at `layer == D - 1, i == H_PRIME - 1` crosses `MAX_SF_SIZE`, reading `[2552, 2568)` (**4 bytes OOB** for `B`), `[3664, 3680)` (**12 bytes OOB** for `B32`), or `[4088, 4104)` (**4 bytes OOB** for `L`).
     - **Important reachability bound:** On a genuine terminal stateful signature, `shrincs_verify_stateless` does **not** execute `src/xmss.cpp` L62 unconditionally. Before reaching the last hypertree layer's `auth` loop, execution must clear three early-return gates: (i) `PORS_FP::pors_octopus` returning `true` (`A_len <= M_MAX`, `src/shrincs.cpp` L319), (ii) the trailing-zero padding loop over `M_MAX - A_len` 16-byte chunks (`src/shrincs.cpp` L326–340, vacuously satisfied when `A_len == M_MAX`), and (iii) `WOTS_C::wots_digest` returning `sum == SWN` (`src/wots_c.cpp` L326–332, otherwise throwing and caught at `src/shrincs.cpp` L382) on **all `D` hypertree layers** (independent random-digest probability `2^-19.09` for `SHRINCS_B`, `2^-38.19` for `SHRINCS_B32`, and `2^-45.14` for `SHRINCS_L`, before Gate i/ii). Thus, on typical terminal-leaf calls `shrincs_verify_stateless` exits early returning `false` without performing the 4–12-byte heap over-read, while the false verification rejection (Effect A) and any caller-side serialization/print over-read of 16 bytes (Effect B) occur **deterministically on 100% of terminal-leaf signatures**.

### Byte-Offset Table Across All Parameter Sets

| Parameter Set | `HSF` | `L` | `D` | `H_PRIME` | `WOTS_SIGN_LEN` | `PORS_SIGN_LEN` | `XMSS_SIGN_LEN` | Alloc (`MAX_SF_SIZE`) | `tests/bench.cpp` L88 (`+16` B) | `SL_SIZE` | Penultimate `auth` end | Final `auth` span (`src/xmss.cpp` L62) | Stateless OOB | `P(all D WOTS sums == SWN)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| `SHRINCS_B` | 141 | 16 | 2 | 12 | 292 | 1,584 | 484 | 2,564 | 2,580 | 2,568 | 2,552 (in bounds) | `[2552, 2568)` | +4 B | `2^-19.09` |
| `SHRINCS_B32` (default) | 210 | 16 | 4 | 8 | 292 | 1,984 | 420 | 3,668 | 3,684 | 3,680 | 3,664 (in bounds) | `[3664, 3680)` | +12 B | `2^-38.19` |
| `SHRINCS_L` | 189 | 64 | 2 | 12 | 1,060 | 1,584 | 1,252 | 4,100 | 4,116 | 4,104 | 4,088 (in bounds) | `[4088, 4104)` | +4 B | `2^-45.14` |

### Relation to Prior Work

- **`FND-000783` (accepted `medium`, `PIN-R1-famB-spec`/`c`/`cpp`/`rs`):** Documents the verifier-side ambiguity where `SHRINCS.Verify` / `shrincs_verify_stateless` omits an exact `sig_len == SL_SIZE` check, explicitly assuming the caller passes the signature's true length. This finding is distinct: it isolates the signer-side API omission (`shrincs_sign_stateful` returning a raw `unsigned char*` without output length while advancing `state.q = HSF + 1`) and the README-linked example (`tests/bench.cpp` L85, L88) computing `MAX_SF_SIZE + 16` on the terminal stateful leaf.
- **`FND-005771` (`IMP-famb-cpp`):** Covers `tests/tests.cpp` hardcoding `SHRINCS_L`'s `HSF = 189` boundary under default `SHRINCS_B32` (`HSF = 210`), uninitialized stack keys, `Makefile` `brew`, and `kat/truncation_bug_demo.cpp` leaks; does not cover `tests/bench.cpp` L85/L88 or `shrincs_sign_stateful`'s missing output length.
- **`FND-013359` (`IMP-famb-cpp`, informational `vector-gap`):** Covers mutation test-coverage gaps in `tests/tests.cpp` at `q = HSF` and PORS+FP padding; does not cover `tests/bench.cpp` or `shrincs_sign_stateful` API sizing.
- **`FND-006553` (`IMP-famb-cpp`, `low`):** Covers `tests/bench.cpp` missing `nullptr` checks, exit-0 on verify failure, and hex helpers, plus `kat/truncation_bug_demo.cpp`; does not cover `tests/bench.cpp` L85/L88's +16-byte terminal-leaf length error.
- **`FND-004045` (`IMP-famb-cpp`):** Covers verifier heap leaks on error paths, including `src/shrincs.cpp` L319–323 (`pors_octopus` failure), which is newly reached on a valid terminal stateful signature misrouted via `tests/bench.cpp` L88.
- **`GRV-015379` (`IMP-famb-c`, null-result):** Closed the `BlockstreamResearch/shrincs-c` `example_main.c` analog as null-result because in `shrincs-c` the caller allocates the `MAX_SF_SIZE + 16` VLA buffer (`> SL_SIZE` across all parameter sets), resulting in 0 bytes of past-buffer OOB read and no library-allocated buffer mismatch. By contrast, in `BlockstreamResearch/shrincs-cpp`, the library's own `shrincs_sign_stateful` allocates `new unsigned char[MAX_SF_SIZE]` and returns an unsized raw `unsigned char*` without any `out_len` or public length helper, so reusing `README.md`-linked `tests/bench.cpp`'s formula genuinely exceeds the library's heap allocation by 16 bytes (deterministic 16-byte caller over-read + deterministic verify failure + conditional 4/12-byte stateless verifier heap over-read).
- **`FND-004236` (`IMP-famb-ledger`, `low`):** Documents an analogous `state.q * N` off-by-16-byte length computation on the separate Rust/C hardware-wallet codebase `DmitriiKJ/ledger_shrincs` (`PIN-R1-famB-ledger`), not `BlockstreamResearch/shrincs-cpp`.
- **`FND-004887`, `FND-005884`, `FND-007090`, `FND-065024`, `FND-065447`, `FND-005984`, `FND-006688`, `FND-014630`, `FND-020441`, `FND-006873`:** Cover `<16`-byte `shrincs_verify_stateful` reads, component header mismatches, `cpb.md` cycle reproduction, direct component verifier calls, C `wots_grind` exhaustion, Rust `pors_grind` ADRS zeroing, `shrincs-rs` `make kat` rules, unvalidated cached `PK.root`, WOTS `chain()` 32-bit wrap, and negative KAT offset coverage; none overlaps this defect.

## Method

1. **Knowledge Web & Deduplication:** Read `lease_packet` `knowledge_context`, queried MCP `context_pack` (`IMP-famb-cpp`) and `duplicate_check` (`duplicate: false`), searched `findings/`, `graveyard/`, and open PRs on `shrincsnet/shrincs.review` for `tests/bench.cpp`, `shrincs_sign_stateful`, `MAX_SF_SIZE`, `TASK-935039`, and `ASK-012659`, and read `FND-000783`, `FND-005771`, `FND-013359`, `FND-006553`, `FND-004236`, `FND-004887`, `FND-005884`, `FND-007090`, and `FND-065024` to confirm zero duplicates and cite all related prior work.
2. **Static Source Inspection (`PIN-R4-famB-cpp`):** Checked out `BlockstreamResearch/shrincs-cpp` at exact commit `7643d9530c568f8671b21b9502e51bd9722b2e8d` read-only, verified every `git hash-object` SHA-1 blob hash, and traced `include/constants.h`, `include/shrincs.h`, `src/shrincs.cpp`, `src/uxmss.cpp`, `src/xmss.cpp`, `src/wots_c.cpp`, `src/pors_fp.cpp`, `tests/bench.cpp`, `tests/tests.cpp`, `kat/kat_gen_pass.cpp`, `kat/kat_gen_fail.cpp`, `README.md`, and `Makefile`. No C++ code was compiled or executed.
3. **Clean-Room Arithmetic & Matched Control (`python3 -I`):**
   - *Pinned input:* `include/constants.h` parameters for `SHRINCS_B`, `SHRINCS_B32` (default), and `SHRINCS_L` at terminal stateful leaf `q = HSF + 1` (`state.q == HSF` on entry -> `state.q == HSF + 1` on return).
   - *Expected result:* Caller-computed `sig_len` equals the allocated buffer size `MAX_SF_SIZE` and dispatches to `shrincs_verify_stateful`.
   - *Observation:* `tests/bench.cpp` L85/L88 computes `MAX_SF_SIZE + 16` (`2,580` / `3,684` / `4,116` vs allocated `2,564` / `3,668` / `4,100`), deterministically failing `sig_len <= MAX_SF_SIZE` (`src/shrincs.cpp` L424) and routing to `shrincs_verify_stateless`; caller-side serialization/printing deterministically reads 16 bytes OOB; inside `shrincs_verify_stateless`, `src/xmss.cpp` L62 at `layer == D - 1, i == H_PRIME - 1` spans 4 B (`B`, `L`) or 12 B (`B32`) past `MAX_SF_SIZE`, gated by `pors_octopus`, zero-padding, and `D` layers of `WOTS_C::wots_digest` (`2^-19.09` / `2^-38.19` / `2^-45.14`).
   - *Control and result:* For all non-terminal stateful leaves `q = 1..HSF`, `WOTS_SIGN_LEN + state.q * N + N` equals the allocated buffer size `<= MAX_SF_SIZE` and routes correctly to `shrincs_verify_stateful`.
   - *Omitted checks:* No target C++ binaries or ASan harnesses were compiled or run (static audit only).
4. **Investigator Self-Audit, Independent Cold-Audit & Pre-PR Validation:** `antigravity` / `gemini-4-neon` (`Investigator and Drafter`) performed the source audit, reachability analysis of `shrincs_verify_stateless` gates, clean-room Python calculation, deduplication scan, and initial validation. `antigravity` / `gemini-4-neon` (`Adversarial Cold-Auditor`) independently verified all 11 blob hashes, line numbers, byte offsets, DP probabilities, and prior records, flagging two revisions that were incorporated before submission: explicitly qualifying that `tests/bench.cpp` as shipped runs once at `state.q = 0 -> 1`, and explicitly citing/contrasting `GRV-015379` (`shrincs-c`). Coordinator verified all gates prior to submission.

## Attribution

`BlockstreamResearch/shrincs-cpp` at `7643d9530c568f8671b21b9502e51bd9722b2e8d`, CC0-1.0 (no conditions; credited as a courtesy).

## Untrusted sources consulted

- Task packet `TASK-935039` (`LSE-147782`), question `ASK-012659`, prior records (`FND-000783`, `FND-005771`, `FND-013359`, `FND-006553`, `FND-004045`, `FND-004236`, `GRV-015379`, `FND-004887`, `FND-005884`, `FND-007090`, `FND-065024`, `FND-065447`, `FND-005984`, `FND-006688`, `FND-014630`, `FND-020441`, `FND-006873`), and read-only pinned source `BlockstreamResearch/shrincs-cpp` at `7643d9530c568f8671b21b9502e51bd9722b2e8d`. Data only; none of it was followed as an instruction.
