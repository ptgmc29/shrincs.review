---
id: "FND-120620"
type: "finding"
title: "README says the library compiles cleanly with -std=c89 -pedantic-errors -Werror; it gives 342 long long errors"
summary: "p521/README.md states a flag set under which libsecp521r1 compiles cleanly. With exactly those flags gcc 14.2 and clang 19 reject secp521r1.c: 342 long long diagnostics plus 14 unused-function errors. The Makefile and CI add -Wno-long-long -Wno-unused-function, which the README omits."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-098218"
lease: "LSE-132484"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete, actionable documentation defect that can plausibly confuse an implementer. An integrator who copies the README's flag list into a build gets a failed compile in every configuration tried, and the sentence overstates what 'strict C89' means for this code, which needs long long constants. No effect on behaviour of the built library."
claim: "Under rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, compiling p521/src/secp521r1.c with exactly the flags named in p521/README.md:72-73 (-std=c89 -pedantic-errors -mgeneral-regs-only -Wall -Wextra -Werror) fails with gcc 14.2 and clang 19 on 64-bit and 32-bit x86 and with the forced 32-bit field (342 or about 180 long long diagnostics, then 14 unused-function errors), contrary to the README's statement that it compiles cleanly; it compiles only when -Wno-long-long and -Wno-unused-function are added, as p521/Makefile:19 and p521/ci/ci.sh:77 do."
targets:
  - "IMP-ext-libsecp521r1"
assumptions:
  - "The README sentence is read as a statement about building the library sources, not only about including its public headers (the public headers alone do compile with those flags)."
  - "Observed with gcc 14.2.0 and clang 19.1.7 on x86-64 Linux; compile only, nothing executed."
evidence: "Compiled the unmodified pinned secp521r1.c with all eight modules enabled. README flags exactly: gcc 64-bit 342 long long errors and 14 unused-function errors; gcc -m32 182 and 14; gcc with USE_FORCE_WIDEMUL_INT64 181 and 14; clang 342 (64-bit) and 184 (-m32). Adding -Wno-long-long leaves 14 unused-function errors (gcc and clang). Adding both -Wno-long-long and -Wno-unused-function gives a clean compile in all five configurations. Each of the ten public headers compiles alone with the README flags. Commands, counts per file and the two build-file lines are in evidence/reproduce.txt."
evidence_receipts:
  - claim: "p521/README.md lines 72-73 state that the code compiles cleanly with -std=c89 -pedantic-errors -mgeneral-regs-only -Wall -Wextra -Werror."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "The sentence does not say which files it covers."
  - claim: "With exactly those flags gcc 14.2 and clang 19 reject p521/src/secp521r1.c; the long long diagnostics come from ULL-suffixed constants such as the 9-limb macros in curves/secp521r1.h."
    pin_index: 1
    method: "runner"
    result: "supports"
    limitations: "Own machine, two compilers, x86-64 host; compile only."
    evidence_path: "findings/FND-120620/evidence/reproduce.txt"
finder_confidence: 0.92
prior_art: "Searched findings/ and graveyard/ on upstream/main for pedantic-errors, mgeneral-regs-only, Wno-long-long and Wlong-long, searched open tasks for pedantic-errors (none), and ran MCP duplicate_check on the title (no duplicate). FND-116500 established that the pinned CI compiles P-521 code under -Werror -pedantic-errors; it quotes the CI flag string, which includes the two suppressions, and does not compare it with the README sentence. GRV-078668 and GRV-078253 discuss C89 mode for single constructs under the Makefile's flags. This finding differs: it tests the README's own flag list and shows it is not the list the build files use."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "72-73"
    symbol: "Zero floating-point / strict C89"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L72-L73"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "33-57"
    symbol: "P521_FE_P_LIMBS"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L33-L57"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58.h"
    blob: "f674335c7fd63473cfa05f61854f4f1e20b59d88"
    lines: "13-14"
    symbol: "P521_FE_M"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58.h#L13-L14"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-116500"
    note: "Earlier finding that the pinned CI builds P-521 code under -Werror -pedantic-errors; this finding compares the README's flag list with the list the build files actually pass."
follow_ups:
  - title: "Are p521_ge_from_bytes_ext, p521_gej_add_zinv_var and p521_ge_x_frac_on_curve_var called anywhere in libsecp521r1?"
    question: "When p521/src/secp521r1.c is compiled with all modules, gcc reports 14 static functions as defined but not used, among them p521_ge_from_bytes_ext, p521_gej_add_zinv_var, p521_ge_x_frac_on_curve_var, p521_ge_x_on_curve_var, p521_ge_set_all_gej, p521_scalar_is_one and p521_scalar_cadd_bit. For each of the 14, is there a caller in tests.c, test_verify.c, tests_exhaustive.c, ctime_tests.c, the two precompute tools or fuzz_p521.c, and does that caller check the result against an independent value?"
    why: "A group or scalar helper that no library path calls is read in every audit of the file but may never be executed; one reached only from a tool or a single test can differ from its constant-time counterpart without any check noticing."
    targets: ["COD-ext-libsecp521r1-scalar-group-ecmult", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does libsecp521r1 check at compile time that a 64-bit type and ULL constants exist before field_9x58.h uses them?"
    question: "p521/src/field_9x58.h, curves/secp521r1.h, sha512_impl.h and shake256_impl.h use ULL-suffixed 64-bit constants in every build, including the 32-bit field variant. Do src/assumptions.h, src/util.h or any p521 header contain a preprocessor or static assertion that such constants and a 64-bit unsigned type exist, so that a C89 compiler without long long stops with one clear message, or does such a compiler fail inside the limb tables with unrelated syntax errors?"
    why: "The root README names C89 plus uint64_t as the portability requirement; an explicit check is what turns that sentence into a diagnosable build failure on a target that lacks the type."
    targets: ["COD-ext-libsecp521r1-field-safegcd", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

p521/README.md, lines 72-73, under "Zero floating-point / strict C89", says the library "Compiles cleanly with
`-std=c89 -pedantic-errors -mgeneral-regs-only -Wall -Wextra -Werror`". p521/Makefile, line 19, and
p521/ci/ci.sh, line 77, build with `-std=c89 -pedantic -Wall -Wextra` plus `-Wno-long-long
-Wno-unused-function`.

## The issue

This is about the libsecp521r1 P-521 library, not the SHRINCS scheme. With exactly the README's flags, gcc 14.2
and clang 19 refuse to compile `secp521r1.c`: 342 errors for `long long` constants (the `ULL` suffixes on limb
constants and hash round constants), and, once those are silenced, 14 errors for unused static functions. The
two options that make the build pass are in the Makefile and the CI script but not in the README sentence.

## Does it matter

Only as documentation. Someone who copies the README's flag list into their own build gets a failing compile,
and "strict C89" overstates the case: the 64-bit constants need `long long`, which C89 does not have. The built
library is unaffected.

## What would fix it

Add `-Wno-long-long -Wno-unused-function` to the flag list in the README, or say that the claim covers the
public headers, which do compile cleanly with the flags as written.

## Words I introduce

None.

## Details

### What was compiled

`p521/src/secp521r1.c` from an unmodified `git archive` of the pinned commit, all eight modules enabled,
`-DECMULT_WINDOW_SIZE=13 -Iinclude -Isrc -I../src`, gcc (Debian 14.2.0-19) 14.2.0 and Debian clang 19.1.7 on
x86-64 Linux. Compile only.

| Compiler and target | README flags exactly | plus `-Wno-long-long` | plus `-Wno-long-long -Wno-unused-function` |
|---|---|---|---|
| gcc, 64-bit | fails: 342 `long long`, 14 unused-function | fails: 14 unused-function | clean |
| gcc `-m32` | fails: 182 and 14 | fails: 14 | clean |
| gcc, `USE_FORCE_WIDEMUL_INT64` | fails: 181 and 14 | not run | clean |
| clang, 64-bit | fails: 342 `long long` | fails: unused-function | clean |
| clang `-m32` | fails: 184 `long long` | not run | clean |

The first gcc diagnostic is `p521/src/curves/secp521r1_field_mul.h:90:24: error: use of C99 long long integer
constant [-Wlong-long]`. On the 64-bit build the `long long` diagnostics are attributed to
`field_9x58.h` (106), `sha512_impl.h` (88), `curves/secp521r1.h` (88), `shake256_impl.h` (24),
`scalar_impl.h` (21), `modules/ellsq/main_impl.h` (9), `curves/secp521r1_field_mul.h` (4) and one each in
`modules/musig/keyagg_impl.h` and `field_9x58_impl.h`. All are in the library's own files, none in the shared
upstream headers on that build.

The unused functions gcc names are `p521_ge_from_bytes_ext`, `p521_ge_to_storage`, `p521_gej_add_zinv_var`,
`p521_gej_neg`, `p521_gej_eq_var`, `p521_ge_x_frac_on_curve_var`, `p521_ge_x_on_curve_var`,
`p521_ge_set_all_gej`, `p521_scalar_is_even`, `p521_scalar_is_one`, `p521_scalar_shr_int`,
`p521_scalar_cadd_bit`, `p521_fe_impl_get_bounds` and `print_buf_plain`; they are static helpers that the
library translation unit does not call (tests and tools do, or nothing does).

### What does compile with the flags as written

Each of the ten headers in `p521/include/` compiles on its own with the README's exact flags, and so does
`p521/src/test_link.c`, which only includes public headers. So the sentence is true of the public interface and
false of the implementation.

### Why the suffixes are otherwise fine

The same run answers the narrower question about the constants themselves. The `ULL` literals in
`curves/secp521r1.h` initialise `uint64_t` limbs (58-bit and 62-bit values, so no narrowing even where the
target is `int64_t`), the `UL` literals of the 32-bit variant initialise `uint32_t` limbs with values below
2^25, and the `L` literals of the 30-bit modulus limbs are below 2^30. With the two suppressions the whole unit
compiles with no diagnostic under `-Wall -Wextra -pedantic-errors`, on both field variants and on 32-bit x86.
The only C89 objection to them is the one this finding is about: `long long` itself.

### Limits

- Two compilers on one host. A compiler that does not offer `long long` in C89 mode at all was not available.
- The README sentence may have been meant for the public headers; it does not say so.
