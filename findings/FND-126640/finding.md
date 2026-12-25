---
id: "FND-126640"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "Production P-521 builds allow EXHAUSTIVE_TEST_ORDER and zeroed tables"
summary: "Neither libsecp521r1 sources nor precompute_ecmult.c reject EXHAUSTIVE_TEST_ORDER. Setting 7, 17, or 61 builds libsecp521r1.a on synthetic small-order off-curve groups with zeroed tables while selftest passes, and precompute_ecmult emits 100% off-curve points into #else."
authors: [61910634]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-098216"
lease: "LSE-140224"
targets: ["IMP-ext-libsecp521r1"]
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/p521_exhaustive_groups.h"
    blob: "82c891fe0b1266e7ca4f6e94e6197c7c9c3818aa"
    lines: "1-66"
    symbol: "P521_EXHAUSTIVE_B_LIMBS"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/p521_exhaustive_groups.h#L1-L66"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "16-31"
    symbol: "p521_ge_const_g"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L16-L31"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "89-118"
    symbol: "p521_selftest_passes"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L89-L118"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precompute_ecmult.c"
    blob: "fe7c86a5d47240c88d9cd3b3a5b08fa818bf9795"
    lines: "50-89"
    symbol: "main"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precompute_ecmult.c#L50-L89"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult.h"
    blob: "f794041dc536b4eb3ca79ae065e309f26ed501a2"
    lines: "17-44"
    symbol: "WINDOW_G"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult.h#L17-L44"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult_gen.h"
    blob: "11994fbe8a6c6aaf3ad96d3bd1933de944f7db44"
    lines: "17-42"
    symbol: "p521_ecmult_gen_prec_table"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult_gen.h#L17-L42"
sources:
  - url: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/secp521r1.c"
    accessed: "2026-12-19"
  - url: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_compute_table_impl.h#L16-L49"
    accessed: "2026-12-19"
  - url: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/Makefile#L69-L93"
    accessed: "2026-12-19"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-109911"
    note: "Accepted sibling build-guard omission tying checked-in generator tables to COMB_BLOCKS and COMB_TEETH; this finding covers the missing guard blocking EXHAUSTIVE_TEST_ORDER from production library builds, selftest, and precompute_ecmult output."
claim: "At rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, neither library sources (p521/src/secp521r1.c, p521/src/p521_impl.h, p521/src/group_impl.h, p521/src/curves/p521_exhaustive_groups.h) nor the table generator p521/src/precompute_ecmult.c reject defining EXHAUSTIVE_TEST_ORDER in non-test builds, and p521/Makefile lines 69-93 forward CFLAGS directly into libsecp521r1.a and precompute_ecmult. Defining EXHAUSTIVE_TEST_ORDER to 7, 17, or 61 (1) silently replaces p521_const_b and p521_ge_const_g with synthetic small-order curves whose generators are 100% off NIST P-521, (2) still passes p521_selftest_passes (p521_impl.h:89-118) because line 117 checks p521_ge_const_g against the substituted p521_const_b, (3) leaves mutable BSS-zeroed arrays p521_pre_g, p521_pre_g_261, and p521_ecmult_gen_prec_table unpopulated in secp521r1_context_preallocated_create (p521_impl.h:148-185), and (4) allows precompute_ecmult (even under -DVERIFY, Makefile:82) to compute 4, 8, or 16 finite non-infinity off-curve points (2^261 mod n = 1, 15, 33; zero infinities), exit 0, and write them into the #else production branch of src/precomputed_ecmult.c for valid WINDOW_G values 3, 4, or 5 (all inside 2..24)."
severity_argument: "Low per policy/severity.yaml: this is a build-time misuse hazard requiring an operator or CI configuration to pass EXHAUSTIVE_TEST_ORDER=7, 17, or 61 during a production library build or table regeneration. It is above informational because the library compiles without error, passes its own runtime selftest on a tiny 7-, 17-, or 61-element subgroup with zeroed precomputed tables, and precompute_ecmult exits 0 while emitting 100% off-curve points into the #else production section for valid window sizes."
assumptions:
  - "Static read-only inspection and clean-room Python 3 stdlib simulation at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream C code or Makefile targets were compiled or executed (protocol F2)."
  - "A caller or build system compiles libsecp521r1.a or precompute_ecmult with -DEXHAUSTIVE_TEST_ORDER=7, 17, or 61 in CFLAGS or CPPFLAGS."
evidence: "Verified git blob SHA-1s for p521_exhaustive_groups.h (82c891fe), group_impl.h (e4879a33), p521_impl.h (96863a2c), secp521r1.c (6b26ba3e), precompute_ecmult.c (fe7c86a5), precomputed_ecmult.h (f794041d), precomputed_ecmult_gen.h (11994fbe), ecmult_compute_table_impl.h (6640e86d), and p521/Makefile (a0e3f492). Clean-room Python simulation over F_(2^521 - 1) confirmed order-7 (quadratic twist, b_ex = -b_P521 mod p, WINDOW_G=3, 4 pts, 2^261 mod 7 = 1), order-17 (CM D=-187, WINDOW_G=4, 8 pts, 2^261 mod 17 = 15), and order-61 (CM D=-187, WINDOW_G=5, 16 pts, 2^261 mod 61 = 33) all yield 0 infinities, 0 points on NIST P-521, and non-zero curve residuals (b_ex - b_P521) mod p, while precompute_ecmult.c has zero preprocessor guards referencing EXHAUSTIVE_TEST_ORDER or #error."
finder_confidence: 0.96
prior_art: "Checked live MCP duplicate_check (two phrasing variants), local findings/, and 100 latest open PRs on shrincsnet/shrincs.review. Distinct from FND-109911 (COMB_BLOCKS/COMB_TEETH mismatch in checked-in generator table) and FND-114181 (unchecked fprintf/fclose in precompute_ecmult_gen). No existing finding or open PR covers the missing compile-time guard blocking EXHAUSTIVE_TEST_ORDER from production library builds, selftest, and precompute_ecmult output."
follow_ups:
  - title: "Do CMake and autotools builds reject EXHAUSTIVE_TEST_ORDER when compiling shared libsecp521r1?"
    question: "Does any build script in rbitcoin-org/libsecp521r1 outside p521/Makefile block EXHAUSTIVE_TEST_ORDER from compiling libsecp521r1.so or libsecp521r1.a?"
    why: "Integrators using CMake or autotools may inherit debug or test compiler flags into release artifacts if no top-level build rule rejects the exhaustive-test macro."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "low"
  - title: "Does secp521r1_selftest verify P-521 generator coordinates against NIST constants instead of p521_const_b?"
    question: "Does p521_selftest_passes in p521_impl.h check p521_ge_const_g against a fixed digest or NIST P-521 b constant, or only against the active p521_const_b macro?"
    why: "Validating the generator against a hardcoded curve equation check catches substituted group constants regardless of how the build was configured."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
---

# Production P-521 builds allow EXHAUSTIVE_TEST_ORDER and zeroed tables

## What the text says

The library ships small-order test curves for exhaustive unit tests with orders seven, seventeen, and sixty-one. The library build rules and table generator pass environment compiler flags through directly, and a startup self-test checks whether the active generator sits on the active curve.

## The issue

Nothing prevents the exhaustive-test macro from being defined during a production build or table regeneration. Setting it to seven, seventeen, or sixty-one switches the curve constant and generator to tiny synthetic groups off NIST P-521. The self-test still passes because it compares the swapped generator against the swapped constant, while context setup never fills the mutable test-mode lookup tables, leaving them zeroed. Separately, the table generator lacks any guard rejecting the macro and writes synthetic off-curve points into the production branch.

## Does it matter

If a build pipeline leaks the test flag into compiler options, the archive compiles cleanly and passes its self-test on a trivial subgroup with empty lookup tables. Running the table generator with the macro overwrites the table source with points off NIST P-521, and production builds with window sizes three, four, or five accept those matching array lengths without any warning.

## What would fix it

Require an explicit test-runner macro before allowing the exhaustive-test header and group substitution. Add a compile-time error to the table generator when the test macro is set, emit a window-size check inside the generated production branch, and check the generator against fixed NIST P-521 constants in the self-test.

## Words I introduce

- **small-order test curve**: a synthetic elliptic curve over the same base field whose generator cycles through only seven, seventeen, or sixty-one points instead of the NIST P-521 prime order.
- **mutable lookup table**: a non-constant global array declared for test-mode builds that starts filled with zeros unless explicitly populated by the test runner.

---

## Technical analysis and evidence

All source files were inspected read-only at `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`) with recomputed git blob SHA-1 digests, and verified via clean-room Python 3 stdlib simulation (no upstream C code or Makefile targets were compiled or executed, protocol F2).

### 1. Missing compile-time guard across library, group header, and build rules

- `p521/src/curves/p521_exhaustive_groups.h` (blob `82c891fe0b1266e7ca4f6e94e6197c7c9c3818aa`, lines 1-66) defines `P521_EXHAUSTIVE_B_LIMBS`, `P521_EXHAUSTIVE_GX_LIMBS`, and `P521_EXHAUSTIVE_GY_LIMBS` for `EXHAUSTIVE_TEST_ORDER` equal to `7`, `17`, or `61`. It has no outer test-harness-only guard.
- `p521/src/group_impl.h` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`, lines 16-31) includes `curves/p521_exhaustive_groups.h` whenever `EXHAUSTIVE_TEST_ORDER` is defined and replaces `p521_const_b` and `p521_ge_const_g`.
- `p521/src/secp521r1.c` (blob `6b26ba3e853d80ac7edbd0381e8336998f962657`) and `p521/src/p521_impl.h` (blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`) contain zero `#error` guards rejecting `EXHAUSTIVE_TEST_ORDER`.
- `p521/Makefile` (blob `a0e3f492f5a80a22a5de44123c8a248932a84c53`, lines 69-93) passes `$(CFLAGS)` and `$(CPPFLAGS)` straight into `libsecp521r1.a`, `precompute_ecmult`, and `precompute_ecmult_gen` without stripping or rejecting `EXHAUSTIVE_TEST_ORDER`.

### 2. Self-test passes on small-order curves while lookup tables stay zeroed

- `p521_selftest_passes()` (`p521/src/p521_impl.h:89-118`) checks `memcmp`, SHA-512 of `"abc"`, SHAKE256 of `""`, and `p521_ge_is_valid_var(&p521_ge_const_g)` at line 117. It compares the active `p521_ge_const_g` against the active `p521_const_b`, never against fixed NIST P-521 constants or order.
- Under `EXHAUSTIVE_TEST_ORDER`, `p521/src/precomputed_ecmult.h` (blob `f794041dc536b4eb3ca79ae065e309f26ed501a2`, lines 37-38) and `p521/src/precomputed_ecmult_gen.h` (blob `11994fbe8a6c6aaf3ad96d3bd1933de944f7db44`, line 27) declare mutable non-`const` global arrays (`p521_pre_g`, `p521_pre_g_261`, `p521_ecmult_gen_prec_table`).
- Searching `p521/src/p521_impl.h` finds zero calls to `p521_ecmult_compute_two_tables` or `p521_ecmult_gen_compute_table` inside `secp521r1_context_preallocated_create()` (lines 148-185) or anywhere else in the library; only `tests_exhaustive_order_impl.h:378-379` populates them. Thus a library build with `EXHAUSTIVE_TEST_ORDER` leaves all three global tables zero-filled in BSS.

### 3. `precompute_ecmult.c` emits 100% off-curve points into the `#else` production branch

- `p521/src/precompute_ecmult.c` (blob `fe7c86a5d47240c88d9cd3b3a5b08fa818bf9795`, lines 50-89) contains zero preprocessor directives referencing `EXHAUSTIVE_TEST_ORDER` or `#error`; its sole mention is the emitted string literal at line 76 (`"#if defined(EXHAUSTIVE_TEST_ORDER)\n"`).
- Lines 79-83 unconditionally write the tables computed from `p521_ge_const_g` (`ecmult_compute_table_impl.h:16-49`, blob `6640e86d8f7bdee746e77399f99fdd5e7e4e4776`) into the `#else` (production) branch of the output file, and `precomputed_ecmult.h:20` permits any `ECMULT_WINDOW_SIZE` in `2..24`.
- Clean-room Python 3 stdlib verification over `F_(2^521 - 1)` confirmed for all three orders (cross-checking both `9x58` and `21x25` limb tables):

| `EXHAUSTIVE_TEST_ORDER` | `WINDOW_G` | `table_size` | Total pts | `2^261 mod n` | Infinities hit | Points on NIST P-521 | Curve relationship |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `7` | `3` | `2` | `4` | `1` | `0` | `0` | Quadratic twist (`b_ex == -b_P521 mod p`) |
| `17` | `4` | `4` | `8` | `15` | `0` | `0` | CM `D = -187` (`b_ex != b_P521`) |
| `61` | `5` | `8` | `16` | `33` | `0` | `0` | CM `D = -187` (`b_ex != b_P521`) |

Because every generated odd multiple is finite (`0` infinities), `p521_ge_to_storage` never trips `VERIFY_CHECK(!a->infinity)` even under `-DVERIFY` (`Makefile:82`), and `precompute_ecmult` exits `0`. Every emitted coordinate pair has non-zero NIST P-521 curve residual `(b_ex - b_P521) mod p`.
