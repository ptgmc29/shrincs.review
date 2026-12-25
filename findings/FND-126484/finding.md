---
id: "FND-126484"
type: "finding"
title: "Record says every p521 unit compiling the inverse code includes assumptions.h; the field benchmark does not"
summary: "A merged null-result record says all p521 translation units that compile modinv64_impl.h include assumptions.h first, so its signed-shift checks cover every one. p521/perf/fe_bench_one.c, built as fe_bench_p521.o by make all, includes field_impl.h (and so modinv64_impl.h) without assumptions.h."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "Claude Code"
      role: "record audit against pinned source"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-100803"
lease: "LSE-140067"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a false coverage claim in a merged record (that the compile-time shift checks run in every unit that compiles the inverse code); the uncovered unit is a benchmark, not the library, so shipped code is unaffected, but the record's 'every p521 TU' statement is wrong."
finder_confidence: 0.9
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-083772's title says assumptions.h:72 'enforces negative int64_t arithmetic right shift across all p521 TUs', its where_it_broke (4) says 'all 6 p521 TUs compiling modinv64_impl.h include assumptions.h prior to field/scalar headers', and its reusable_parts says the assertion runs 'in every p521 translation unit before modinv64_impl.h'. p521/perf/fe_bench_one.c, compiled without BENCH_UPSTREAM as fe_bench_p521.o (p521/Makefile L165-166), includes bench_timer.h (L8) and p521's field_impl.h (L23); field_impl.h includes field_9x58_impl.h, which includes modinv64_impl.h (L13). Neither file includes assumptions.h, and fe_bench is in the Makefile's all target (L44). git grep finds '#include \"assumptions.h\"' under p521 only in p521_impl.h L16, tests.c L10, precompute_ecmult.c L10 and precompute_ecmult_gen.c L10."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git rev-parse; no upstream code was compiled or run."
  - "The include chain is read from the source; the Makefile's P521INC (include, src and the repository src directory) resolves field_impl.h to p521/src/field_impl.h for this unit."
evidence: "p521/perf/fe_bench_one.c (outside the pin manifest; cited by path): L8 '#include \"bench_timer.h\"', L9 '#ifdef BENCH_UPSTREAM', L22 '#else', L23 '#include \"field_impl.h\"'. bench_timer.h includes only stdint.h, stdio.h, stdlib.h, windows.h or time.h. p521/Makefile (outside the manifest): L44 'all: ... $(B)/fe_bench', L165-166 fe_bench_p521.o from perf/fe_bench_one.c with $(P521INC) and no BENCH_UPSTREAM. field_impl.h (blob 9f6f1c1b) L14 includes field_9x58_impl.h; field_9x58_impl.h (blob 9add48b4) L13 includes modinv64_impl.h. src/util.h (blob 3a8797de) does not include assumptions.h."
prior_art: "Checked git grep over findings and graveyard for the record ID, gh pr list --state all and MCP duplicate_check. FND-125532 corrects a different statement in the same record (a follow-up about an x-only API that does not exist); FND-108311 is a prior finding on this target's SafeGCD code. This finding corrects the record's claim about which build units the shift assertions cover."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/assumptions.h"
    blob: "c87c74c9cf29e0708b29fd649cf1f818e436b625"
    lines: "66-75"
    symbol: "signed right-shift STATIC_ASSERTs"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/assumptions.h#L66-L75"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "10-16"
    symbol: "include of modinv64_impl.h"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L10-L16"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "88-125"
    symbol: "p521_modinv64_normalize_62 signed shifts >> 63 and >> 62"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L88-L125"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "16-19"
    symbol: "library unit includes assumptions.h before field_impl.h"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L16-L19"
evidence_receipts:
  - claim: "assumptions.h holds the int64 signed right-shift STATIC_ASSERT; it only takes effect in units that include it."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The 64-bit field implementation pulls in modinv64_impl.h, so any unit including field_impl.h compiles the inverse code."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "normalize_62 relies on sign-extending >> 63 and >> 62 on negative int64 values."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The library unit includes assumptions.h before field_impl.h, so the shipped library is covered."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "fe_bench_one.c and the Makefile are outside the pin manifest and are cited by path in the body."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-083772"
    note: "The record whose build-unit coverage claim this finding corrects."
  - type: "cites"
    target: "FND-108311"
    note: "Prior finding on this target's SafeGCD code."
follow_ups:
  - title: "Do ctime_tests.c, tests_exhaustive.c and the fuzz harness include assumptions.h before the p521 inverse code?"
    question: "Besides the library unit (p521_impl.h L16), tests.c and the two precompute programs, which p521 build units compile modinv64_impl.h or modinv32_impl.h: ctime_tests.c, tests_exhaustive.c (both arms), test_verify.c, p521/fuzz/fuzz_p521.c and the verify benchmark? For each, is src/assumptions.h included (directly or via p521_impl.h) before field_impl.h or scalar_impl.h, so that the signed-shift assertions are checked wherever the inverse code is built?"
    why: "The record counted six units and missed at least one; a complete list shows whether any test or fuzz build of the inverse code skips the shift assertions."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does the fuzz_p521 build compile with -DVERIFY, so magnitude and range VERIFY_CHECKs run while fuzzing?"
    question: "p521/Makefile builds $(B)/fuzz_p521 from fuzz/fuzz_p521.c, src/secp521r1.c and the precomputed tables with -fsanitize=address,undefined and -DSECP521R1_STATIC -DFUZZ_STANDALONE, but the rule shown does not add -DVERIFY. Is VERIFY defined for that build by any other route (fuzz_p521.c itself, CFLAGS in ci/check_fuzz_exhaustive.sh), so that the field magnitude bounds, scalar range checks and normalize postconditions are checked on fuzzed inputs?"
    why: "Many invariants in this library are VERIFY_CHECKs only; a fuzz build without VERIFY exercises the code but cannot notice a broken magnitude or range invariant unless it also crashes."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the 64-bit inverse code in libsecp521r1 says that every p521 build unit that compiles that code first includes assumptions.h. That header holds compile-time checks that right shifts of negative signed numbers keep the sign, so the record concludes the checks cover all such units.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The field benchmark, p521/perf/fe_bench_one.c, is built for P-521 as fe_bench_p521.o (Makefile, lines 165-166) by the default target (line 44). It includes p521's field_impl.h (line 23), which pulls in field_9x58_impl.h and then modinv64_impl.h. Neither it nor its timer header includes assumptions.h. Under p521, only p521_impl.h, tests.c and the two precompute programs include it.

## Does it matter

The shipped library is unaffected: its unit includes assumptions.h first (p521_impl.h, line 16). The record's claim that every unit is covered is false for the benchmark.

## What would fix it

Restrict the claim to the library, tests and precompute programs, or note that the field benchmark compiles the inverse code without the checks.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-083772 (merged):
- Title: "assumptions.h:72 enforces negative int64_t arithmetic right shift across all p521 TUs".
- where_it_broke (4): "all 6 p521 TUs compiling modinv64_impl.h include assumptions.h prior to field/scalar
  headers".
- reusable_parts: "in every p521 translation unit before modinv64_impl.h".

### What the source has

- **The benchmark unit.** `p521/perf/fe_bench_one.c` at the pinned commit (outside the pin manifest, cited by path):
  - L8: `#include "bench_timer.h"`.
  - L9-11: `#ifdef BENCH_UPSTREAM`, then upstream `int128_impl.h` and `field_impl.h`.
  - L22-23: `#else`, then `#include "field_impl.h"`.
- **The timer header.** `p521/perf/bench_timer.h` includes only `<stdint.h>`, `<stdio.h>`, `<stdlib.h>`, and
  `<windows.h>` or `<time.h>`.
- **How it is built.** `p521/Makefile`:
  - L44: `all: $(B)/libsecp521r1.a $(TESTS) $(B)/verify_bench $(B)/fe_bench`.
  - L165-166: `fe_bench_p521.o` from `perf/fe_bench_one.c` with `$(P521INC)` (include, `src` and the repository `src` directory), with
    `-DBENCH_TAG=p521` and without `BENCH_UPSTREAM`.
- **The include chain.**
  - `p521/src/field_impl.h` (blob `9f6f1c1b`) L14 includes `field_9x58_impl.h`.
  - `p521/src/field_9x58_impl.h` (blob `9add48b4`) L10-16 include `checkmem.h`, `util.h`, `field.h`,
    `modinv64_impl.h`, `int128.h`, `int128_impl.h` and the curve kernel.
  - `src/util.h` (blob `3a8797de`) includes only `checkmem.h` and system headers.
- **Who includes `assumptions.h`.** `git grep 'assumptions.h'` under p521 finds the include only in `p521_impl.h` L16,
  `tests.c` L10, `precompute_ecmult.c` L10 and `precompute_ecmult_gen.c` L10. It also finds one comment in
  `modinv64_impl.h` L109.

So the p521 benchmark unit compiles `p521_modinv64_normalize_62` and its sign-extending shifts (`modinv64_impl.h`
L111, L113, L118, L122, L125) without the `STATIC_ASSERT`s of `src/assumptions.h` L66-75.

### The task question

The task asks whether compiler flags and `assumptions.h` guarantee arithmetic right shift for `>> 63` and `>> 62`.
- **Library and tests.** For the library (`secp521r1.c` via `p521_impl.h`), `tests.c` and the precompute programs,
  `assumptions.h` L72 asserts at compile time that `int64_t` right shift sign-extends. A compiler that did otherwise
  would fail the build. No compiler flag is needed.
- **Benchmark.** For `fe_bench_p521.o` there is no such check. The shifts would still sign-extend on mainstream
  compilers, but nothing in that unit enforces it.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the unit while auditing merged
records. I traced the include chain and the Makefile rule myself. No upstream or contributor code was run.
