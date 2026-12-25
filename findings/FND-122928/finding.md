---
id: "FND-122928"
type: "finding"
title: "Null-result record says the fuzz CI script's VERIFY builds are never linked or run; it runs check-tests"
summary: "A merged null-result record calls the -DVERIFY builds in p521/ci/check_fuzz_exhaustive.sh lines 19-28 compile-only gates that are never linked or run. At 5576d1da lines 22, 25 and 28 run make check-tests with -DVERIFY, which links the library and runs all seven test binaries."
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
task: "TASK-088682"
lease: "LSE-135572"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record's census of which build routes define VERIFY places three linked and executed test builds in a compile-only category, so a reader would undercount where VERIFY_CHECK actually runs."
finder_confidence: 0.96
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-081790 states that p521/ci/check_fuzz_exhaustive.sh:19-28 'compiles build/secp521r1.o with -DVERIFY only as a -Werror/-Wframe-larger-than compile gate that is never linked or run', and its table lists the script as 'compile-only ... never linked or run'. At 5576d1da, lines 22, 25 and 28 of that script run make -C p521 CFLAGS=\"-O2 ... -DVERIFY -Werror\" check-tests, and p521/Makefile L170-177 defines check-tests to depend on the test binaries and libsecp521r1.a and to run test_core, test_core_verify, test_verify, test_verify_verify, test_exhaustive, test_exhaustive_verify and test_link. Only lines 21, 24 and 27 are compile-only object builds."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code or script was run."
  - "make passes the command-line CFLAGS to every compile rule of p521/Makefile, so the library and test objects of check-tests are built with -DVERIFY."
evidence: "p521/ci/check_fuzz_exhaustive.sh (blob 4ebf6cce, outside the pin manifest, read at the pinned commit): L21, L24, L27 build build/secp521r1.o with -DVERIFY and -Wframe-larger-than; L22, L25, L28 run 'make -C p521 CFLAGS=\"-O2 [-DUSE_FORCE_WIDEMUL_INT64] -DP521_WINDOW_A=4|2 -DVERIFY -Werror\" check-tests'. p521/Makefile (blob a0e3f492, outside the pin manifest): L170 check-tests: $(TESTS) $(B)/libsecp521r1.a, L171-177 run the seven test binaries."
prior_art: "Checked git grep over findings and graveyard for the record ID, open and closed PRs, and MCP duplicate_check (no duplicate; nearest is an open follow-up asking whether the script passes -DVERIFY, not a correction). No finding cites the record. FND-108216 and FND-106428 concern other code on this target."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "89-103"
    symbol: "p521_sc_csub_n"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L89-L103"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "155-172"
    symbol: "CHECK and VERIFY_CHECK"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L155-L172"
evidence_receipts:
  - claim: "p521_sc_csub_n declares vcond, mask, borrow and i with initializers at L90-94 and only then states VERIFY_CHECK(cond == 0 || cond == 1) at L95; the library compiles with -std=c89 -pedantic (Makefile L19), where declarations must precede statements."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading; the C89 reason for the order is inferred from the language rule and the build flags."
  - claim: "VERIFY_CHECK expands to CHECK (an abort-on-false test) only when VERIFY is defined, and to nothing otherwise (util.h L168-172)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the vendored header at the pinned commit."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-081790"
    note: "The record whose description of check_fuzz_exhaustive.sh this finding corrects."
  - type: "cites"
    target: "FND-108216"
    note: "Prior finding on this target about a different part of the library."
follow_ups:
  - title: "Does any test build that defines VERIFY run p521_sc_csub_n with a flag computed from a secret, under a memory checker?"
    question: "p521/ci/check_fuzz_exhaustive.sh L22, L25 and L28 run make check-tests with -DVERIFY, so VERIFY_CHECK(cond == 0 || cond == 1) at p521/src/scalar_impl.h L95 executes there as a branch on cond. Is any of those runs, or any other VERIFY build, also run under valgrind or another tool that would flag a branch on secret data, and do the test binaries pass a secret-derived flag to p521_sc_csub_n?"
    why: "The record this corrects relied on VERIFY builds never running; since they do run as tests, the remaining question is whether any of them combines VERIFY with constant-time instrumentation, which would report the branch."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Are all VERIFY_CHECKs placed after declarations in libsecp521r1 inert in non-VERIFY builds, as in p521_sc_csub_n?"
    question: "In p521_sc_csub_n (p521/src/scalar_impl.h L89-103) the VERIFY_CHECK follows the declarations because the library is C89 (Makefile L19, -std=c89 -pedantic). Do any VERIFY_CHECK arguments in p521/src read volatile variables or call functions with side effects, so that their presence or absence (VERIFY defined or not) changes the values the surrounding code computes?"
    why: "A VERIFY_CHECK whose argument has a side effect would make VERIFY and non-VERIFY builds compute different results, so test runs with VERIFY would not test the shipped behaviour."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged record that lists every build route defining the debug-check switch says the fuzz-and-exhaustive CI script, p521/ci/check_fuzz_exhaustive.sh lines 19-28, only compiles the library with that switch as a warnings gate, and that those builds are never linked or run.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. Lines 22, 25 and 28 of that script run the make target check-tests with the debug-check switch set. In p521/Makefile lines 170-177 that target builds the library and the tests with those flags and runs all seven test programs. Only lines 21, 24 and 27 are compile-only.

## Does it matter

The library is unchanged by this. The record's list of where debug checks actually execute is wrong: three linked and executed test builds are filed as compile-only, so anyone reasoning from that list undercounts where the checks run.

## What would fix it

List lines 22, 25 and 28 as linked and executed test runs of check-tests with the debug switch, and keep only lines 21, 24 and 27 as compile-only gates.

## Words I introduce

Debug-check switch: the VERIFY preprocessor macro, which turns VERIFY_CHECK assertions on.

## Detailed write-up

### The task question

The task asks why `VERIFY_CHECK(cond == 0 || cond == 1)` in `p521_sc_csub_n` (`p521/src/scalar_impl.h`, blob
`8278df4b`, L89-103) comes after the lines that compute `vcond` and `mask`. Lines 90-94 are declarations with
initializers: `volatile int vcond = cond;`, `uint64_t mask = -(uint64_t)vcond;`, `uint64_t borrow = 0;` and `int i;`.
The library is compiled as C89 (`p521/Makefile` L19 and `p521/ci/ci.sh` L77: `-std=c89 -pedantic`), where all
declarations of a block must precede its first statement. `VERIFY_CHECK` expands to the statement `CHECK(...)` under
`VERIFY` (vendored `src/util.h`, blob `3a8797de`, L168-170), so it can only come after the declarations. It reads
`cond`, not the volatile copy, and has no side effects, so its position does not change the mask. Without `VERIFY` it
expands to nothing (L171-172).

### What the record states

GRV-081790, `where_it_broke`: "check_fuzz_exhaustive.sh:19-28 compiles build/secp521r1.o with -DVERIFY only as a
-Werror/-Wframe-larger-than compile gate that is never linked or run". Its table repeats "compile-only
`-Werror`/`-Wframe-larger-than` checks; never linked or run".

### What the source shows

- `p521/ci/check_fuzz_exhaustive.sh` (blob `4ebf6cce`, outside the pin manifest, read at the pinned commit):
  L21, L24 and L27 build `build/secp521r1.o` with `-DVERIFY` and a frame-size warning (compile-only). L22, L25 and L28
  run `make -C p521 CFLAGS="-O2 ... -DVERIFY -Werror" check-tests` for three configurations (default, forced int64,
  `P521_WINDOW_A=2`).
- `p521/Makefile` (blob `a0e3f492`, outside the pin manifest): L170 `check-tests: $(TESTS) $(B)/libsecp521r1.a`, and
  L171-177 run `test_core`, `test_core_verify`, `test_verify`, `test_verify_verify`, `test_exhaustive`,
  `test_exhaustive_verify` and `test_link`.

The record's conclusion, that no shipped or constant-time-instrumented binary branches on the flag, is not
affected: these are functional test builds.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) found the misdescribed script lines while
auditing merged records. I re-read the script, the Makefile target, `p521_sc_csub_n` and the `VERIFY_CHECK` definition
myself. No upstream code or script was run.
