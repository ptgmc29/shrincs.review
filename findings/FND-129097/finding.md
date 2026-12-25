---
id: "FND-129097"
type: "finding"
title: "Field set_bytes_mod audit cites nonexistent test_fe and run_ctime_tests functions"
summary: "An archived libsecp521r1 audit labels p521/src/tests.c lines 101-125 as test_fe and p521/src/ctime_tests.c lines 73-90 as run_ctime_tests; neither exists in the repository (actual functions: run_field_tests and run_field_scalar_group_ctime_tests)."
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
task: "TASK-087026"
lease: "LSE-143741"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-076428 labels p521/src/tests.c lines 101-125 as test_fe and p521/src/ctime_tests.c lines 73-90 as run_ctime_tests (0 occurrences each); those lines reside inside run_field_tests (starts line 44) and run_field_scalar_group_ctime_tests (starts line 60)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "GRV-076428"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "44-125"
    symbol: "run_field_tests"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L44-L125"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "60-90"
    symbol: "run_field_scalar_group_ctime_tests"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L60-L90"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-076428"
    note: "Archived null-result record attributing tests.c lines 101-125 and ctime_tests.c lines 73-90 to nonexistent functions test_fe and run_ctime_tests."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of test_fe and run_ctime_tests. Lines 101-125 of p521/src/tests.c sit inside static void run_field_tests(void) (starts line 44), and lines 73-90 of p521/src/ctime_tests.c sit inside static void run_field_scalar_group_ctime_tests(void) (starts line 60)."
prior_art: "Checked upstream/main findings (including FND-106428 on COD-ext-libsecp521r1-packed66-encodings and COD-ext-libsecp521r1-schnorr-nonces-protections), graveyard records, and GitHub pull requests; FND-106428 addresses a different issue and no existing finding or PR reports these nonexistent symbols in GRV-076428."
severity_argument: "Informational record discrepancy: the field boundary tests in run_field_tests and run_field_scalar_group_ctime_tests execute normally, so there is no library defect, only nonexistent function names in the archived review record."
evidence_receipts:
  - claim: "p521/src/tests.c lines 101-125 sit inside run_field_tests (starts line 44); test_fe has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "p521/src/ctime_tests.c lines 73-90 sit inside run_field_scalar_group_ctime_tests (starts line 60); run_ctime_tests has 0 occurrences."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-076428 pin symbol fix from test_fe and run_ctime_tests to actual test functions"
    question: "Confirm that replacing test_fe with run_field_tests and run_ctime_tests with run_field_scalar_group_ctime_tests fixes every pin symbol in GRV-076428."
    why: "Ensures GRV-076428 pins resolve cleanly against tests.c and ctime_tests.c."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify whether p521_eckey_pubkey_serialize line 93 ever serializes secret points"
    question: "In p521/src/eckey_impl.h lines 91-95, confirm that P521_PUBKEY_MODE_COMPRESSED is only reached for public or already-declassified points, making the ternary 0x03 : 0x02 selection non-secret."
    why: "Confirms constant-time classification for SEC1 compressed public key serialization."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of `p521_fe_set_bytes_mod` callers, the ninth source reference (lines 75-80) labels `p521/src/tests.c` lines 101-125 as `test_fe boundary checks for p521_fe_set_bytes_mod`, and the tenth source reference (lines 81-86) labels `p521/src/ctime_tests.c` lines 73-90 as `run_ctime_tests field parsing checks`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. Neither `test_fe` nor `run_ctime_tests` exists anywhere in the repository. Lines 101-125 of `p521/src/tests.c` reside inside `static void run_field_tests(void)` (starting at line 44), and lines 73-90 of `p521/src/ctime_tests.c` reside inside `static void run_field_scalar_group_ctime_tests(void)` (starting at line 60).

## Does it matter

Impact is informational only. Both test functions compile and exercise `p521_fe_set_bytes_mod` as intended, so runtime behavior is unaffected, but the nonexistent function names break automated symbol lookups against the pinned source tree.

## What would fix it

Replace `test_fe` with `run_field_tests` in the ninth source reference and `run_ctime_tests` with `run_field_scalar_group_ctime_tests` in the tenth source reference of the archived review record.

## Words I introduce

None. All terms come directly from `p521/src/tests.c`, `p521/src/ctime_tests.c`, and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-087026` (Ternary `0x03 : 0x02` at `p521/src/eckey_impl.h:93`)

Inspecting `p521/src/eckey_impl.h` lines 82-95 confirms:

- `p521_eckey_pubkey_serialize` already invokes variable-time `p521_fe_normalize_var` on `elem->x` and `elem->y` at lines 86-87 before line 93's `p521_fe_is_odd(&elem->y) ? 0x03 : 0x02`.
- All callers of `p521_eckey_pubkey_serialize` pass public or already-declassified public keys (such as `secp521r1_ec_pubkey_serialize`), never secret or un-declassified points, so the parity byte itself is public output and the ternary selection introduces no secret-dependent timing leak.

### 2. Objective Discrepancy in `GRV-076428`

In `graveyard/GRV-076428.md`:
- `pins[8]` (lines 75-80): `path: "p521/src/tests.c"`, `lines: "101-125"`, `symbol: "test_fe boundary checks for p521_fe_set_bytes_mod"`
- `pins[9]` (lines 81-86): `path: "p521/src/ctime_tests.c"`, `lines: "73-90"`, `symbol: "run_ctime_tests field parsing checks"`

Word-boundary searches (`git grep -w test_fe` and `git grep -w run_ctime_tests`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` return **0** occurrences for both symbols. Lines 101-125 of `p521/src/tests.c` sit inside `run_field_tests`, and lines 73-90 of `p521/src/ctime_tests.c` sit inside `run_field_scalar_group_ctime_tests`.
