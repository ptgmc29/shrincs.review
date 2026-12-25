---
id: "FND-122733"
type: "finding"
title: "Null-result record swaps the 32-bit and 64-bit branches of secp521r1_field_mul.h and names an unused macro"
summary: "A merged null-result record says secp521r1_field_mul.h holds its 32-bit multiply kernels under #else and its 64-bit ones under #if defined(SECP256K1_WIDEMUL_INT128). At 5576d1da the file tests SECP256K1_WIDEMUL_INT64 first, for the 32-bit kernels, and puts the 64-bit kernels under #else."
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
task: "TASK-106354"
lease: "LSE-135260"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The header's dispatch is correct; the record describes it with the branches reversed and with a macro the file does not use, which misleads anyone checking which kernel a build compiles."
finder_confidence: 0.97
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-081889 (where_it_broke) says the include guard of p521/src/curves/secp521r1_field_mul.h encloses 'both the 32-bit (#else) and 64-bit (#if defined(SECP256K1_WIDEMUL_INT128)) definitions' of p521_fe_mul_inner and p521_fe_sqr_inner. At 5576d1da the file opens with #if defined(SECP256K1_WIDEMUL_INT64) at L5, under which the 32-bit uint32_t kernels sit (L6-83); the 64-bit uint64_t kernels are under #else at L84, split by #if defined(SECP256K1_INT128_NATIVE) at L88 and #else /* SECP256K1_INT128_STRUCT */ at L156. SECP256K1_WIDEMUL_INT128 does not appear in the file."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
evidence: "p521/src/curves/secp521r1_field_mul.h (blob 4a66ff61): L2-3 guard, L5 #if defined(SECP256K1_WIDEMUL_INT64), L6 static void p521_fe_mul_inner(uint32_t *r, ...), L84 #else, L88 #if defined(SECP256K1_INT128_NATIVE), L89 p521_fe_mul_inner(uint64_t *r, ...), L156 #else /* SECP256K1_INT128_STRUCT */, L336-337 #endif, L339 guard #endif; zero occurrences of SECP256K1_WIDEMUL_INT128. The generator agrees: p521/tools/gen_curve.py L446-450 emits #if defined(SECP256K1_WIDEMUL_INT64), emit_mul32(), #else, emit_mul64()."
prior_art: "Checked git grep over findings and graveyard for the record ID, open and closed PRs, and MCP duplicate_check (no duplicate; nearest TASK-094624, a done question about the SECP256K1_WIDEMUL_INT64 dispatch, not a correction). No finding cites the record."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "1-90"
    symbol: "include guard and the SECP256K1_WIDEMUL_INT64 / else dispatch"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L1-L90"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "28-34"
    symbol: "field layout selection"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field.h#L28-L34"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "315-340"
    symbol: "SECP256K1_WIDEMUL_INT128 / SECP256K1_WIDEMUL_INT64 selection"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L315-L340"
evidence_receipts:
  - claim: "secp521r1_field_mul.h tests SECP256K1_WIDEMUL_INT64 at L5 for the uint32_t kernels and puts the uint64_t kernels under #else at L84 (native int128 at L88, struct at L156); SECP256K1_WIDEMUL_INT128 occurs nowhere in the file."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "field.h selects field_9x58.h under SECP256K1_WIDEMUL_INT128 and field_21x25.h under SECP256K1_WIDEMUL_INT64, and util.h defines exactly one of the two, so the kernel branch always matches the field layout."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of field.h and the vendored util.h at the pinned commit."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-081889"
    note: "The record whose description of the preprocessor branches this finding corrects."
follow_ups:
  - title: "Does the 32-bit kernel section of secp521r1_field_mul.h state its accumulator headroom, as L85-87 does for 64-bit?"
    question: "p521/src/curves/secp521r1_field_mul.h L85-87 records, for the 64-bit kernels, that at input magnitude 8 the worst accumulator row reaches 15 * 2^124, 93.75% of 2^128, and warns not to widen limbs or magnitudes without re-deriving check_bounds(). Does the 32-bit (SECP256K1_WIDEMUL_INT64) section at L5-83 carry an equivalent statement of its uint64_t accumulator headroom, and does the stated figure match the actual worst case for 21x25 limbs at magnitude 8?"
    why: "The 32-bit kernels use 64-bit accumulators with far less obvious margins. A header that documents the headroom for one backend only leaves the other without the warning that protects it from later changes."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does the ci_win.bat forced-int64 build (L75-76) run test_verify and the exhaustive tests, or only tests.c?"
    question: "p521/ci/ci_win.bat L73-77 builds and runs only src/tests.c with /DUSE_FORCE_WIDEMUL_INT64 /DVERIFY, which selects the 21x25 field and the 32-bit kernels of p521/src/curves/secp521r1_field_mul.h. Is the 21x25 configuration exercised by test_verify (Schnorr, keys, HD, Silent Payments) or the exhaustive tests anywhere in the pinned Windows or Linux CI, or only by the core field and scalar tests?"
    why: "The 32-bit kernels feed every higher-level operation on 32-bit and int64-forced builds. If only tests.c runs them, signature and key-handling paths on that configuration are tested only on platforms that select it by default."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged record about the include guard of the field-multiply header says the guard encloses the 32-bit multiply code in the header's else branch and the 64-bit multiply code in a branch that tests a 128-bit wide-multiply setting.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The header p521/src/curves/secp521r1_field_mul.h does the reverse. Line 5 tests the 64-bit wide-multiply setting (SECP256K1_WIDEMUL_INT64), and the 32-bit kernels follow it. The 64-bit kernels sit in the else branch from line 84, split between native and struct 128-bit arithmetic. The 128-bit setting the record names does not appear in the file at all.

## Does it matter

The header and the build are correct: the kernel branch always matches the field layout chosen in field.h. The record misdescribes which code a build compiles, so a reader checking a configuration against it would look in the wrong branch.

## What would fix it

Say that the 32-bit kernels are under the line 5 test of SECP256K1_WIDEMUL_INT64 and the 64-bit kernels are under the else branch at line 84.

## Words I introduce

None.

## Detailed write-up

### The task question: dispatch between SECP256K1_WIDEMUL_INT64 and the 9x58 fallback

- Vendored `src/util.h` (blob `3a8797de`, L315-340) defines exactly one of `SECP256K1_WIDEMUL_INT128` and
  `SECP256K1_WIDEMUL_INT64`: INT128 when forced, or by default when a native 128-bit type exists (also setting
  `SECP256K1_INT128_NATIVE`), or on 64-bit MSVC through int128_struct; INT64 when forced or as the last resort.
- `p521/src/field.h` (blob `efe0d041`, L28-34) includes `field_9x58.h` under INT128 and `field_21x25.h` under INT64, and
  stops with `#error` otherwise.
- `p521/src/curves/secp521r1_field_mul.h` (blob `4a66ff61`) is included by both `field_9x58_impl.h` (L16) and
  `field_21x25_impl.h` (L14). It compiles the `uint32_t` kernels when INT64 is defined (L5-83) and the `uint64_t` kernels
  otherwise (L84-337).

Because util.h defines exactly one of the two macros, the field layout and the kernel branch always agree: INT64
selects the 21x25 layout and the 32-bit kernels, and INT128 selects the 9x58 layout and the 64-bit kernels. The answer
to the task is that the dispatch is consistent.

### What the record states

GRV-081889 says the guard encloses "both the 32-bit (#else) and 64-bit (#if defined(SECP256K1_WIDEMUL_INT128))
definitions of static p521_fe_mul_inner and static p521_fe_sqr_inner". The source has the opposite arrangement:
INT64 is tested first and the 64-bit kernels are in the `#else`. `SECP256K1_WIDEMUL_INT128` occurs zero times in the
file. The generator agrees with the source (`p521/tools/gen_curve.py` L446-450 emits `#if defined(SECP256K1_WIDEMUL_INT64)`,
`emit_mul32()`, `#else`, `emit_mul64()`). The record's conclusion about the include guard (unique, enclosing the whole
file at L2-3 and L339) is not affected.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) found the swapped description while auditing
merged records. I re-checked the header's conditional lines, the macro count, field.h and util.h myself. No upstream
or contributor code was run.
