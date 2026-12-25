---
id: "FND-129708"
type: "finding"
title: "HD offset-80 audit cites nonexistent test_scalar instead of run_scalar_tests in p521/src/tests.c"
summary: "An archived libsecp521r1 audit labels p521/src/tests.c lines 294-328 as test_scalar, which does not exist in the repository; those lines reside inside static void run_scalar_tests(void) (lines 243-450)."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-087281"
lease: "LSE-144347"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-082611 labels p521/src/tests.c lines 294-328 with nonexistent function name test_scalar (0 occurrences in the repository); those lines reside inside static void run_scalar_tests(void) (lines 243-450)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "GRV-082611"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "243-328"
    symbol: "run_scalar_tests"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L243-L328"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-082611"
    note: "Archived null-result record attributing p521/src/tests.c lines 294-328 to nonexistent function test_scalar."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of test_scalar. In p521/src/tests.c (blob d6e5dcc2728174aebed50d5a26c335980b8f4d4a), lines 294-328 reside inside static void run_scalar_tests(void) (lines 243-450)."
prior_art: "Checked upstream/main findings (including FND-106428 on COD-ext-libsecp521r1-schnorr-nonces-protections), graveyard records, and GitHub pull requests; FND-106428 addresses a different issue and no existing finding or PR reports the nonexistent symbol test_scalar in GRV-082611."
severity_argument: "Informational record discrepancy: the scalar boundary tests in run_scalar_tests execute normally, so there is no library defect, only a nonexistent function name in the archived review record."
evidence_receipts:
  - claim: "p521/src/tests.c lines 294-328 sit inside run_scalar_tests (lines 243-450); test_scalar has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-082611 pin symbol fix from test_scalar to run_scalar_tests"
    question: "Confirm that updating GRV-082611 pins[4] from test_scalar to run_scalar_tests resolves all symbol references in GRV-082611."
    why: "Ensures GRV-082611 pins resolve cleanly against p521/src/tests.c."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521/gen_blind/1 prefix is bytewise disjoint from libp521/v4 BE64 length prefix"
    question: "In p521/src/ecmult_gen_impl.h and p521/src/shake256_impl.h lines 76-141, confirm that the ASCII prefix 'p521/gen_blind/1' starts with 0x70 whereas every p521_shake256_v4_init call starts with 0x0000000000000009 (BE64 length 9)."
    why: "Proves first-byte domain separation between ecmult_gen blinding and all v4 derivations."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of HD offset-80 encoding boundary tests, the fifth source reference (lines 60-65) labels `p521/src/tests.c` lines 294-328 with the symbol `test_scalar`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The identifier `test_scalar` does not exist anywhere in the repository. Lines 294-328 of `p521/src/tests.c` belong to `static void run_scalar_tests(void)`, which spans lines 243-450.

## Does it matter

Impact is informational only. The scalar boundary tests inside `run_scalar_tests` compile and run normally, so library and test behavior is unaffected, but the nonexistent function name `test_scalar` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `test_scalar` with `run_scalar_tests` in the archived review record's fifth source reference.

## Words I introduce

None. All terms come directly from `p521/src/tests.c` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-087281` (`p521/gen_blind/1` raw SHAKE256 vs `p521_shake256_v4_init`)

Inspecting `p521/src/ecmult_gen_impl.h` and `p521/src/shake256_impl.h` lines 76-141 confirms:
- `p521_ecmult_gen_blind` is internal side-channel blinding (not a consensus protocol hash) and absorbs the literal prefix `"p521/gen_blind/1"` starting with byte `0x70`.
- Every `p521_shake256_v4_init` call begins with an 8-byte big-endian length prefix (`0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x09`) for `"libp521/v4"`. Because the very first absorbed byte differs (`0x70` vs `0x00`), the domains are provably disjoint.

### 2. Objective Discrepancy in `GRV-082611`

In `graveyard/GRV-082611.md`:
- `pins[4]` (lines 60-65): `path: "p521/src/tests.c"`, `lines: "294-328"`, `symbol: "test_scalar"`

Word-boundary search (`git grep -w test_scalar`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences. Lines 294-328 of `p521/src/tests.c` (blob `d6e5dcc2728174aebed50d5a26c335980b8f4d4a`) reside inside `static void run_scalar_tests(void)` (lines 243-450).
