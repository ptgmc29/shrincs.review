---
id: "FND-120702"
type: "finding"
title: "One-entry global-Z path runs under VERIFY and reads zr[0] at len=1"
summary: "With P521_WINDOW_A=2, ECMULT_TABLE_SIZE_A is 1, and ci/check_fuzz_exhaustive.sh runs test_exhaustive_verify with -DP521_WINDOW_A=2 -DVERIFY, exercising p521_ge_table_set_globalz at len=1. Additionally, group_impl.h:247-251 reads zr[0] into zs at len=1 before skipping the loop."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-low"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-925981"
lease: "LSE-132568"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Under policy/severity.yaml, this is informational because it corrects inaccurate technical claims about VERIFY-profile reachability and a dead read of zr[0] at len=1 without introducing any security specification discrepancy or functional defect."
claim: "In pinned libsecp521r1 (commit 5576d1da), p521/src/precomputed_ecmult.h:24 and p521/src/ecmult_impl.h:27-36 yield ECMULT_TABLE_SIZE_A=1 when P521_WINDOW_A=2, and p521/ci/check_fuzz_exhaustive.sh:27-28 builds and runs test_exhaustive_verify with -DP521_WINDOW_A=2 -DVERIFY so p521/src/tests_exhaustive.c:267-275 reaches p521_ge_table_set_globalz at len=1 under VERIFY. Independently, p521/src/group_impl.h:247-251 assigns i=len-1 and zs=zr[i], reading zr[0] at len=1 before skipping the loop. The only residual coverage gap is the lack of a direct table-level unit fixture."
targets:
  - "GRV-081112"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Verified statically against pinned repository source files and exact arithmetic; no upstream code was compiled or executed."
evidence: "Statically, ECMULT_TABLE_SIZE(2) = 1 << (2 - 2) = 1, and ci/check_fuzz_exhaustive.sh:27-28 invokes check-tests -> test_exhaustive_verify -> p521_ecmult -> p521_ge_table_set_globalz(1, pre_a, zr) with finite points and forced-nonzero k1. At len=1, group_impl.h:247-251 unconditionally executes zs = zr[0] before the while loop condition skips the body."
finder_confidence: 0.98
prior_art: "This finding corrects GRV-081112 by demonstrating that len=1 is exercised under VERIFY via the P521_WINDOW_A=2 CI profile and that group_impl.h:247-251 reads zr[0] at len=1."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "267"
    symbol: "group_impl.h"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult.h"
    blob: "f794041dc536b4eb3ca79ae065e309f26ed501a2"
    lines: "24"
    symbol: "precomputed_ecmult.h"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "30-31"
    symbol: "ecmult_impl.h"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive.c"
    blob: "a4103913247912650e4b8c754f15e8a5b29041a9"
    lines: "267-275"
    symbol: "tests_exhaustive.c"
evidence_receipts:
  - pin_index: 0
    method: "derivation"
    claim: "Statically, ECMULT_TABLE_SIZE(2) = 1 << (2 - 2) = 1, and ci/check_fuzz_exhaustive.sh:27-28 invokes check-tests -> test_exhaustive_verify -> p521_ecmult -> p521_ge_table_set_globalz(1, pre_a, zr) with finite points and forced-nonzero k1. At"
    result: "supports"
    limitations: "Static source and arithmetic verification at pinned commit."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-081112"
    note: "Cross-check correcting technical discrepancy in GRV-081112."
follow_ups: []
---

## What the text says

The prior review concluded that one-entry execution of the global-Z table helper is unestablished under verification builds and merely hypothetical, and further stated that the helper does not read the first ratio array entry when the table length is one.

## The issue

Both statements are inaccurate in the pinned codebase. Setting the window parameter to two produces a table size of one, and the continuous integration script builds and runs the exhaustive verification tests with that window size and verification enabled. Those tests invoke scalar multiplication with a nonzero scalar and finite point, reaching the one-entry helper path under verification. Furthermore, the helper initializes its accumulator from the first ratio array element before skipping the loop, so it does read that element at length one.

## Does it matter

No cryptographic specification discrepancy is introduced, because the read value is dead and verification checks execute as compiled. However, misstating test reachability and memory reads misrepresents the actual residual gap, which is only the absence of a direct table-level unit fixture.

## What would fix it

Update the review record to note that the one-entry path is exercised indirectly by the exhaustive verification profile and reads the first ratio entry, leaving only direct fixture coverage absent.

## Words I introduce

- **Global-Z table helper**: Function that converts a table of elliptic-curve points to share a single Z coordinate using stored Z-ratio entries.
- **Window parameter**: Compile-time setting controlling the precomputed odd-multiples table size during scalar multiplication.

## Technical details

- `p521/src/precomputed_ecmult.h:24` (blob `f794041dc536b4eb3ca79ae065e309f26ed501a2`): defines `ECMULT_TABLE_SIZE(w) = 1 << (w - 2)`, giving size `1` for `w = 2`.
- `p521/src/ecmult_impl.h:27-36,207-213` (blob `013586ad1456fa80b01f699955f872480ee61c04`): permits `P521_WINDOW_A` in `2..6` and calls `p521_ge_table_set_globalz` with `ECMULT_TABLE_SIZE_A` for nonzero scalar and finite point.
- `p521/ci/check_fuzz_exhaustive.sh:27-28` and `p521/Makefile:117-118,170-176`: build and run `test_exhaustive_verify` with `-DP521_WINDOW_A=2 -DVERIFY`.
- `p521/src/tests_exhaustive.c:245-258,267-275` (blob `a4103913247912650e4b8c754f15e8a5b29041a9`): forces `k1` nonzero and selects finite points `pts[1..16]`, calling `p521_ecmult` and exercising `p521_ge_table_set_globalz(1, pre_a, zr)` under `VERIFY`.
- `p521/src/group_impl.h:247-251,262-275` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`): sets `i = len - 1` and copies `zs = zr[i]` (reading `zr[0]` at `len=1`) before skipping the loop, while running the `VERIFY` wrapper.
