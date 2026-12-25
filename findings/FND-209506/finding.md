---
id: "FND-209506"
type: "finding"
title: "No direct comb bit-position coverage test in libsecp521r1 for default or override geometries"
summary: "Neither p521/src/tests.c nor p521/src/tests_exhaustive.c (nor any other p521 test or CI script) directly enumerates bit_pos reads or asserts each index in [0, COMB_BITS - 1] is read once, for default 11x6x8 or any COMB_BLOCKS/COMB_TEETH override; 7 padding bits and 2 active pairs are unseparated."
authors: [200764]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-959237"
lease: "LSE-245239"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Rated informational under policy/severity.yaml: the comb bit-position bijection onto [0, COMB_BITS - 1] holds in the pinned implementation (GRV-099495, GRV-076510), so no runtime cryptographic defect exists at commit 5576d1da. This is a concrete, reproducible test-coverage gap: no test directly asserts once-per-bit coverage or exercises non-default COMB_BLOCKS/COMB_TEETH overrides, black-box multiplication vectors leave upper padding bits [521..527] universally unobservable (and bits [3..7], [5..7], [6..7] unobservable under EXHAUSTIVE_TEST_ORDER 7, 17, 61), and two active bit pairs (19, 382) and (440, 443) stay identical across all 145 checked scalars in full-order tests_exhaustive.c."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, neither p521/src/tests.c nor p521/src/tests_exhaustive.c (including its EXHAUSTIVE_TEST_ORDER branch p521/src/tests_exhaustive_order_impl.h), nor any other p521 test file or build/CI script, contains a test that directly enumerates p521_ecmult_gen comb bit_pos reads or asserts that every index in [0, COMB_BITS - 1] is read exactly once, either for the default 11x6x8 geometry or for any non-default COMB_BLOCKS/COMB_TEETH override. p521/src/tests.c does not include ecmult_gen or call p521_ecmult_gen at all. Full-order p521/src/tests_exhaustive.c exercises p521_ecmult_gen only as a black-box multiplier on 145 distinct checked scalars (0, +/-1..+/-64, and 16 fixed-seed 521-bit scalars, all under unblinded default scalar_offset), which structurally cannot detect any indexing mutation within padding bits [521..527] (always 0 for every scalar d < n < 2^521, also unobservable in test_verify.c) and fails to detect single-position duplicate/skip mutations on two active bit pairs (382 -> 19 and 443 -> 440) that take identical bit values across all 145 scalars."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Inspected rbitcoin-org/libsecp521r1 read-only at commit 5576d1da62415864b2046e0e208ad63f89d95258; all 8 distinct files cited in pins: (9 pin entries) were hash-checked against PIN-EXT-ext-libsecp521r1, and non-manifest files (p521/src/test_link.c, p521/Makefile, p521/ci/*, .github/workflows/*) were hash-checked via git hash-object at the same commit."
  - "Indirect public-API tests in p521/src/test_verify.c (randomized with seed32 = 0x37^32), p521/src/test_link.c, p521/src/ctime_tests.c, and p521/fuzz/fuzz_p521.c exercise p521_ecmult_gen on additional blinded scalars and catch active-bit mutations such as (382 -> 19) and (443 -> 440) (empirically confirmed: test_verify exits 1 on both), but still cannot catch padding-bit [521..527] bijection violations (test_verify exits 0 on 527 -> 521) or test non-default COMB_BLOCKS/COMB_TEETH overrides."
  - "Under EXHAUSTIVE_TEST_ORDER (7, 17, 61), p521/src/precomputed_ecmult_gen.h lines 20-26 undefine external COMB_BLOCKS/COMB_TEETH and force 2x2x2 (COMB_BITS = 8), so upper bits [3..7] (order 7), [5..7] (order 17), and [6..7] (order 61) remain identically 0 (empirically confirmed: all three order builds exit 0 under mutation 7 -> 6)."
evidence: "Static inventory across all 7 p521 test/fuzz files, p521/Makefile, all 6 p521/ci/* scripts, and .github/workflows/* at commit 5576d1da62415864b2046e0e208ad63f89d95258, independently verified by Python arithmetic checks and compiled C harnesses linked against the pinned p521 headers and committed tables (gcc -O2). Confirmed: (1) all 8 distinct files in pins: match PIN-EXT-ext-libsecp521r1 blob hashes; (2) p521/src/tests.c (662 lines) has 0 occurrences of p521_ecmult_gen, COMB_*, bit_pos, comb_off, or recoded; (3) full-order p521/src/tests_exhaustive.c (322 lines) calls p521_ecmult_gen only at L75 (k=2..12 setup), L193 (1..64), L202 (-1..-64), L214 (0), and L262 (16 fixed-seed scalars) — 145 distinct checked scalars — with 0 COMB_*/bit_pos/comb_off/recoded references; (4) p521/src/tests_exhaustive_order_impl.h (414 lines) references COMB_BLOCKS/COMB_TEETH/COMB_SPACING only at L379 (table build for forced 2x2x2) and calls p521_ecmult_gen at L159; (5) test_verify.c, ctime_tests.c, test_link.c, fuzz_p521.c, p521/Makefile, p521/ci/*, and .github/workflows/* have 0 direct comb bit-position tests and pass 0 non-default COMB_BLOCKS/COMB_TEETH overrides to p521; (6) compiled C inspection of recoded[] across all 145 scalars in tests_exhaustive.c confirms bits 521..527 are always 0 and active pairs (19, 382) and (440, 443) have identical bit columns; (7) running the real compiled tests_exhaustive binary with bit_pos mutated 527 -> 521, 382 -> 19, or 443 -> 440 exits 0 (0/145 mismatches), whereas matched control 382 -> 20 aborts (rc=-6, 8/145 mismatches) and input witnesses gn = 2^382 and gn = 2^443 immediately fail on 382 -> 19 and 443 -> 440; (8) running the real compiled test_verify binary exits 0 under 527 -> 521 and exits 1 under 382 -> 19, 443 -> 440, and 382 -> 20; (9) running EXHAUSTIVE_TEST_ORDER={7,17,61} exits 0 for all three orders under 7 -> 6, while matched control 5 -> 4 exits 0 for order 7 (both padding) and exits 1 for orders 17 and 61."
finder_confidence: 0.99
prior_art: "Directly answers terminal follow-up LEAD-auto-GRV-099495-1 raised in GRV-099495. GRV-099495, GRV-076510, GRV-074561, and GRV-112025 proved that p521_ecmult_gen's bit_pos progression is a bijection onto [0, COMB_BITS - 1] and stays within recoded[] for positive COMB_BLOCKS/COMB_TEETH; none audited whether p521 test suites directly assert that bijection. Distinct from FND-180024 and FND-109911 (missing #if/#error COMB_* geometry guard in precomputed_ecmult_gen.c), FND-115705 (missing independent all-entry verification of the 352 precomputed table entries against reference.py), and FND-185583 / FND-185579 (CI matrix ECMULTWINDOW/ECMULTGENKB rows bypassing p521/ci/ci.sh); this finding specifically audits all p521 test suites for direct bit_pos enumeration and proves both universal padding-bit unobservability and active-bit collisions ((19, 382) and (440, 443)) in tests_exhaustive.c."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "47-106"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult_gen.h"
    blob: "11994fbe8a6c6aaf3ad96d3bd1933de944f7db44"
    lines: "17-41"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "1-20"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive.c"
    blob: "a4103913247912650e4b8c754f15e8a5b29041a9"
    lines: "181-266"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "152-162"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "375-386"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "1075-1101"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "160-200"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "59-80"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-099495"
    note: "Parent null-result record that proved the bit_pos bijection onto [0, COMB_BITS - 1] and raised follow-up LEAD-auto-GRV-099495-1 answered here."
  - type: "cites"
    target: "GRV-076510"
    note: "Prior proof of the COMB_BITS definitional identity and bit-position bijection for positive COMB_BLOCKS/COMB_TEETH."
  - type: "cites"
    target: "GRV-074561"
    note: "Prior proof of the bit_pos <= COMB_BITS - 1 upper bound at the read site."
  - type: "cites"
    target: "GRV-112025"
    note: "Prior verification that recoded[] reads remain in bounds and that the 18-word fill bound truncates only zero words."
  - type: "cites"
    target: "FND-180024"
    note: "Established that p521/src/precomputed_ecmult_gen.c lacks a COMB_* geometry guard; this finding audits test assertions for comb bit-position coverage."
  - type: "cites"
    target: "FND-185583"
    note: "Established that CI matrix ECMULTGENKB overrides bypass p521/ci/ci.sh; this finding audits direct bit-position coverage tests across all test suites."
  - type: "cites"
    target: "FND-115705"
    note: "Covered lack of independent all-entry verification of the 352 precomputed comb table points; distinct from bit_pos read-index coverage."
---

## What the text says

In rbitcoin-org/libsecp521r1 at commit 5576d1da, p521_ecmult_gen resets bit_pos to comb_off on each pass and advances it by COMB_SPACING per tooth across COMB_BLOCKS and COMB_TEETH (p521/src/ecmult_gen_impl.h lines 68-80). For positive comb geometries, those reads visit every bit index in [0, COMB_BITS - 1] exactly once.

## The issue

This concerns the P-521 reference library test suite, not the SHRINCS protocol. Neither p521/src/tests.c nor p521/src/tests_exhaustive.c (including its small-order header) directly enumerates comb read positions or asserts that each index in [0, COMB_BITS - 1] is read once, for the default 11x6x8 layout or for any non-default COMB_BLOCKS or COMB_TEETH override.

## Does it matter

The once-per-bit coverage holds in the current source, so there is no runtime defect. However, black-box multiplication checks cannot catch every indexing regression: padding bits 521-527 of recoded are always zero for every scalar, and across all 145 checked scalars in tests_exhaustive.c, two active bit pairs (19 with 382, and 440 with 443) stay identical. No test or build script exercises non-default COMB_BLOCKS or COMB_TEETH overrides.

## What would fix it

Add a unit test that enumerates the comb pass, block, and tooth loop over [0, COMB_BITS - 1] to assert exact once-per-bit coverage for the default 11x6x8 geometry, the 2x2x2 small-order layout, and representative COMB_BLOCKS and COMB_TEETH overrides.

## Words I introduce

- **padding bits**: bit positions in `recoded` at or above the 521-bit scalar width (`521..527` in the default `11x6x8` layout, or upper zero bits above the subgroup order in small-order exhaustive builds) that are always zero for every reduced scalar.

## Detailed Analysis (`LEAD-auto-GRV-099495-1`)

### 1. Direct Answer

**No.** At `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`), neither `p521/src/tests.c` nor `p521/src/tests_exhaustive.c` (nor its `EXHAUSTIVE_TEST_ORDER` branch `p521/src/tests_exhaustive_order_impl.h`, nor any other `p521` test, fuzz, or CI script) contains a test that directly enumerates the comb read positions (`bit_pos`) or asserts that each index in `[0, COMB_BITS - 1]` is read exactly once — neither for the default `11x6x8` geometry nor for any non-default `COMB_BLOCKS`/`COMB_TEETH` override.

### 2. Complete Inventory of Test Files and Build/CI Scripts

Every test/fuzz file and build/CI driver under `p521/` (plus `.github/workflows/{ci.yml,p521-bench.yml}` and root `src/tests*.c`) was audited for occurrences of `COMB_BLOCKS`, `COMB_TEETH`, `COMB_RANGE`, `COMB_SPACING`, `COMB_BITS`, `COMB_POINTS`, `comb_off`, `bit_pos`, `recoded`, `p521_ecmult_gen`, `p521_ecmult_gen_prec_table`, `p521_ecmult_gen_compute_table`, `p521_ecmult_gen_scalar_diff`, `ecmult_gen_impl`, and `precomputed_ecmult_gen`:

| File | Blob SHA-1 (`git hash-object`) | In `PIN-EXT-ext-libsecp521r1`? | Lines | Direct `bit_pos` enumeration? | `p521_ecmult_gen` / `COMB_*` usage | Non-default `COMB_*` override tested? |
|---|---|---|---|---|---|---|
| `p521/src/tests.c` | `d6e5dcc2728174aebed50d5a26c335980b8f4d4a` | Yes | 662 | **No** (0 hits) | Includes only `field_impl.h`, `scalar_impl.h`, `group_impl.h` (L12-14); runs `run_field_tests`, `run_scalar_tests`, `run_group_tests` (L656-658). Never includes `ecmult_gen_impl.h` or calls `p521_ecmult_gen`. | **No** |
| `p521/src/tests_exhaustive.c` (default branch) | `a4103913247912650e4b8c754f15e8a5b29041a9` | Yes | 322 | **No** (0 `COMB_*`/`bit_pos` hits) | Calls `p521_ecmult_gen` black-box only: L75 (`k = 2..12` setup in `test_ecmult_multi_scratch`), L193 (`1..64`), L202 (`-1..-64 mod n`), L214 (`0`), L262 (16 fixed-seed 521-bit scalars). | **No** |
| `p521/src/tests_exhaustive_order_impl.h` (`EXHAUSTIVE_TEST_ORDER`) | `f66c556771aa63c1215aeb5dbdfcb329b3af4a5f` | Yes | 414 | **No** | L379 builds the small-order table with `p521_ecmult_gen_compute_table(..., COMB_BLOCKS, COMB_TEETH, COMB_SPACING)` using forced `2x2x2` (`precomputed_ecmult_gen.h:20-26`, which `#undef`s external `COMB_BLOCKS`/`COMB_TEETH`); L159 calls `p521_ecmult_gen` black-box over `a in [0, ORDER - 1]`. | **No** (`#undef` blocks overrides) |
| `p521/src/test_verify.c` | `1fb434483a53abc660fb0ad4d2fd02f4a6713806` | Yes | 1101 | **No** (0 hits) | Exercises `p521_ecmult_gen` only indirectly via public APIs (`secp521r1_ec_pubkey_create`, signing, etc.) with randomized blinding (`seed32 = 0x37^32`, L1085-1086). | **No** |
| `p521/src/ctime_tests.c` | `ae2df246c225fc0d39776ca1858ed25c598b32b4` | Yes | 550 | **No** (0 hits) | Exercises `p521_ecmult_gen` only indirectly via public APIs under Valgrind/MSan. | **No** |
| `p521/src/test_link.c` | `06b0a6cead789f288753fcdb4ea46b87d66526b3` | No | 174 | **No** (0 hits) | Public-API co-inclusion, RFC 6979 A.2.7, packed66/SEC1, and tweak smoke tests only. | **No** |
| `p521/fuzz/fuzz_p521.c` | `6c75db8d26b8f794849b686633cebd1f22950f40` | Yes | 315 | **No** (0 hits) | Public-API fuzz harnesses only. | **No** |
| `p521/Makefile` + `p521/ci/{ci.sh,check_fuzz_exhaustive.sh,check_repro.sh,ci_win.bat,gcp_ci.py,gcp_worker.py}` + `.github/workflows/{ci.yml,p521-bench.yml}` | `a0e3f492...` (`Makefile`, 190L) et al. | No | 1,972 (`p521/Makefile` + `p521/ci/*`) | **No** | Builds only default `11x6x8` (`src/precomputed_ecmult_gen.c`) and `EXHAUSTIVE_TEST_ORDER={7,17,61}` (`2x2x2`); passes `-DECMULT_WINDOW_SIZE` and `-DP521_WINDOW_A`, never `-DCOMB_BLOCKS` or `-DCOMB_TEETH` to `p521` (as also documented for CI matrix `ECMULTGENKB` in `FND-185583`). | **No** |

### 3. Why Black-Box Multiplication Checks Do Not Fully Guard the Bijection

We independently verified the exact bit values of `recoded[17]` consumed by `p521_ecmult_gen` across all **145 distinct checked scalars** in full-order `p521/src/tests_exhaustive.c` (`0`, `±1..±64`, and the 16 fixed-seed 521-bit scalars from `seed = {0x52, 0x11, 0xaa, ...}`, where `test_ecmult_multi_scratch` at L75 repeats `k = 2..12` already in `1..64`; all run under the unblinded default `scalar_offset = (2^528 - 1)/2 - 1 (mod n)` because `tests_exhaustive.c:178` creates `ctx` with `SECP521R1_CONTEXT_NONE` and never calls `secp521r1_context_randomize`). Both an independent Python script and a compiled C harness linked directly against the pinned `p521` headers and committed tables (`gcc -O2`) confirmed:

1. **Universal unobservability of upper padding bits (`[521..527]` at full order; `[3..7]`, `[5..7]`, `[6..7]` at small orders):**
   - Because `d = (gn + scalar_offset) mod n` satisfies `0 <= d < n < 2^521` (`P521_SC_BITS = 521`, `p521/src/curves/secp521r1.h:59-62`), bits `521..527` of `recoded[]` are identically `0` for **every** scalar `gn` and **every** blinding offset `scalar_offset`.
   - Any indexing regression that maps a padding bit to another padding bit (for example reading `bit_pos = 521` twice and skipping `527`) produces identical table lookups for every valid scalar under any blinding seed.
   - Under `EXHAUSTIVE_TEST_ORDER` (`7`, `17`, `61`), `p521/src/precomputed_ecmult_gen.h:20-26` forces `2x2x2` (`COMB_BITS = 8`), and `p521/src/scalar_low_impl.h:38-45` keeps `d < EXHAUSTIVE_TEST_ORDER`, so bits `[3..7]` (order 7), `[5..7]` (order 17), and `[6..7]` (order 61) are identically `0` across all inputs.

2. **Two active bit pairs unseparated across all 145 checked scalars in `tests_exhaustive.c`:**
   - Across the 145 × 528 bit matrix of `recoded[]` values evaluated by full-order `tests_exhaustive.c`:
     - Bits `521..527` are constant `0` (0 constant-`1` columns).
     - Exactly two distinct active bit pairs in `[0, 520]` have **identical** 145-bit columns: **`(19, 382)`** and **`(440, 443)`** (and two pairs are exact complements: `(39, 291)` and `(139, 322)`).
   - Consequently, any single-position duplicate/skip mutation that replaces `bit_pos == 382` with `19` (or `19 -> 382`), or `bit_pos == 443` with `440` (or `440 -> 443`), yields **0/145 mismatches** in full-order `tests_exhaustive.c`, whereas input witnesses `gn = 2^382` and `gn = 2^443` immediately separate those pairs (`d_bit[382] = 1 != d_bit[19] = 0`; `d_bit[443] = 1 != d_bit[440] = 0`) and fail.

### 4. Compiled End-to-End Mutation Verification (with Matched Controls)

Compiling the actual pinned `p521/src/tests_exhaustive.c`, `p521/src/test_verify.c`, and `EXHAUSTIVE_TEST_ORDER={7,17,61}` binaries (`gcc -O2`) against single-line `bit_pos` mutations in a temporary copy of `p521/src/ecmult_gen_impl.h:75` (never modifying the read-only checkout) yielded:

| Mutation at `ecmult_gen_impl.h:75` | 145-scalar mismatch count | `tests_exhaustive` exit code | `test_verify` exit code | Notes |
|---|---|---|---|---|
| `527 -> 521` (padding -> padding) | `0 / 145` | **`0` (PASS)** | **`0` (PASS)** | Universally unobservable by any black-box scalar multiplication test |
| `382 -> 19` (active collision pair) | `0 / 145` | **`0` (PASS)** | `1` (FAIL) | Missed by `tests_exhaustive`; caught by `test_verify` (randomized blinding) and witness `gn = 2^382` |
| `443 -> 440` (active collision pair) | `0 / 145` | **`0` (PASS)** | `1` (FAIL) | Missed by `tests_exhaustive`; caught by `test_verify` and witness `gn = 2^443` |
| `382 -> 20` (matched control) | `8 / 145` | `-6` (ABORT) | `1` (FAIL) | Immediately caught by both suites |

For the `EXHAUSTIVE_TEST_ORDER` builds (`2x2x2`, `COMB_BITS = 8`, `-DVERIFY`):

| Mutation at `ecmult_gen_impl.h:75` | `ORDER=7` exit code | `ORDER=17` exit code | `ORDER=61` exit code | Notes |
|---|---|---|---|---|
| `7 -> 6` (padding -> padding) | **`0` (PASS)** | **`0` (PASS)** | **`0` (PASS)** | Both bits 6 and 7 are always 0 for `d < 61 < 2^6` |
| `5 -> 4` (matched control) | `0` (PASS — both padding for `d < 7`) | `1` (FAIL) | `1` (FAIL) | Caught as soon as bit 4 becomes active (`order >= 17`) |

### 5. Recommended Remediation

Add a lightweight deterministic unit test (for example in `p521/src/tests_exhaustive.c` and/or a small geometry check in `p521/src/tests.c`) that executes the exact `comb_off` / `block` / `tooth` loop progression and asserts a `seen[COMB_BITS]` hit count of `1` for every index `0 <= idx < COMB_BITS` (with `0` out-of-range accesses) across:
1. the active build's `(COMB_BLOCKS, COMB_TEETH, COMB_SPACING, COMB_BITS)` (covering default `11x6x8` and small-order `2x2x2`), and
2. representative positive `(COMB_BLOCKS, COMB_TEETH)` override tuples (`1x1`, `2x5`, `12x6`, `11x7`, `43x6`), paired with a CI build step that regenerates and tests at least one non-default comb geometry.
