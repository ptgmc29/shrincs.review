---
id: "FND-137651"
type: "finding"
finding_type: "discrepancy"
title: "Archived field-vector audit labels tests.c L51-103 as nonexistent test_p521_fe"
summary: "The second source pin in an archived field-vector audit labels p521/src/tests.c lines 51-103 with symbol test_p521_fe ground-truth vector loop. At commit 5576d1da, test_p521_fe has zero occurrences in the repository; lines 51-103 reside inside static void run_field_tests(void) (lines 44-241)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent C function name in archived record GRV-084723 lines 36-40 (labels tests.c:51-103 as test_p521_fe instead of run_field_tests); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099054"
lease: "LSE-153844"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-084723 lines 36-40 (pins[1]) label p521/src/tests.c lines 51-103 with nonexistent symbol test_p521_fe (0 occurrences anywhere in rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258); lines 51-103 actually reside inside static void run_field_tests(void) (lines 44-241)."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-084723.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, git grep test_p521_fe returns 0 matches across the entire repository; p521/src/tests.c (blob d6e5dcc2728174aebed50d5a26c335980b8f4d4a) L51-103 sit inside static void run_field_tests(void) (L44-241). Inline answer to TASK-099054: yes, constant-time nonce-derived scalar/point paths (p521_ecmult_gen, p521_ecmult_const, p521_fe_normalize, p521_fe_cmov) never branch on magnitude, which exists solely under #ifdef VERIFY for assertion checks."
prior_art: "GRV-084723 audited fe_vecs[0] zero/one helper checks on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 by documenting GRV-084723 pins[1] citing nonexistent function test_p521_fe instead of run_field_tests. Checked merged findings, GitHub PR search for GRV-084723 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "44-103"
    symbol: "run_field_tests"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L44-L103"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-084723"
  - type: "cites"
    target: "FND-107468"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Verify run_field_tests at tests.c:51-103 covers all p521_fe_vecs ground-truth entries"
    question: "Does run_field_tests at p521/src/tests.c:51-103 iterate over every entry in p521_fe_vecs?"
    why: "Audits the actual ground-truth vector loop inside run_field_tests."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify run_field_tests at tests.c:44-241 tests both 9x58 and 21x25 field ops identically"
    question: "Does run_field_tests at p521/src/tests.c:44-241 avoid backend-conditional skips across field operations?"
    why: "Confirms uniform coverage across both field backends in run_field_tests."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The second source pin in an archived field-vector audit labels `p521/src/tests.c` lines 51–103 with the symbol `test_p521_fe ground-truth vector loop`.

## The issue

This is a fabricated function name in the archived audit note, not a bug in the C library. At the pinned commit, the identifier `test_p521_fe` does not exist anywhere in the repository (zero matches across all files). Lines 51–103 of `p521/src/tests.c` belong to `static void run_field_tests(void)`, which starts at line 44.

## Does it matter

Impact is informational only. The field vector test loop inside `run_field_tests` executes as written, but attributing lines 51–103 to nonexistent `test_p521_fe` breaks symbol lookups against the pinned source tree.

## What would fix it

Replace `test_p521_fe` with `run_field_tests` in the second source pin's symbol field.

## Words I introduce

None.

## Verification

1. **Archived record (`GRV-084723`, lines 36–40):** `pins[1]` records `path: "p521/src/tests.c"`, `blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"`, `lines: "51-103"`, `symbol: "test_p521_fe ground-truth vector loop"`.
2. **Pinned source (`rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`):** `git grep test_p521_fe` returns zero matches; `p521/src/tests.c` line 44 defines `static void run_field_tests(void)` enclosing the `p521_fe_vecs` loop at lines 51–103.
3. **Inline answer to `TASK-099054`:** Yes. In `libsecp521r1`, the `magnitude` field is defined only under `#ifdef VERIFY` (`p521/src/field.h:20-26`) and is checked solely inside `VERIFY_CHECK` macros, never by runtime control-flow branches; constant-time nonce-derived scalar/point operations (`p521_ecmult_gen`, `p521_ecmult_const`, `p521_fe_normalize`, `p521_fe_cmov`, `p521_scalar_cmov`) execute fixed-shape code paths independent of secret values.
