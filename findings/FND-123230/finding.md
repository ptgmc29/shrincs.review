---
id: "FND-123230"
type: "finding"
title: "Field storage review cites nonexistent test function names in p521/src/tests.c instead of run_field_tests"
summary: "An archived libsecp521r1 field-storage review labels p521/src/tests.c lines 101-124 as p521_fe_test_boundary_checks and lines 164-179 as p521_fe_storage_round_trip_test, neither of which exists; both are sections inside run_field_tests."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-096498"
lease: "LSE-135927"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-079672 labels p521/src/tests.c lines 101-124 with nonexistent symbol p521_fe_test_boundary_checks and lines 164-179 with nonexistent symbol p521_fe_storage_round_trip_test; both ranges are inline sections inside static void run_field_tests(void) (line 44)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "GRV-079672"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "44-179"
    symbol: "run_field_tests"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L44-L179"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58.h"
    blob: "f674335c7fd63473cfa05f61854f4f1e20b59d88"
    lines: "12-38"
    symbol: "p521_fe, p521_fe_storage, P521_FE_STORAGE_CONST"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58.h#L12-L38"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25.h"
    blob: "7df9ca939b4d3f6d0ea38cefe04d568396827117"
    lines: "12-34"
    symbol: "p521_fe, p521_fe_storage, P521_FE_STORAGE_CONST"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25.h#L12-L34"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-079672"
    note: "Archived null-result record attributing p521/src/tests.c lines 101-124 and 164-179 to nonexistent functions p521_fe_test_boundary_checks and p521_fe_storage_round_trip_test."
  - type: "cites"
    target: "GRV-071149"
    note: "Prior libsecp521r1 field/SafeGCD review record."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of p521_fe_test_boundary_checks or p521_fe_storage_round_trip_test. In p521/src/tests.c (blob d6e5dcc2728174aebed50d5a26c335980b8f4d4a), both lines 101-124 and lines 164-179 are numbered inline blocks inside static void run_field_tests(void) starting at line 44. Separately, field_9x58.h and field_21x25.h expose identical p521_fe, p521_fe_storage, and P521_FE_STORAGE_CONST contracts."
prior_art: "Checked upstream/main findings and graveyard records plus MCP duplicate_check; no existing finding reports the two nonexistent test function names in GRV-079672."
severity_argument: "Informational record discrepancy: both field representation headers uphold identical p521_fe contracts and run_field_tests exercises boundary and storage round-trip checks properly, so there is no code defect, only two invented symbol names in the archived review record."
evidence_receipts:
  - claim: "p521/src/tests.c lines 101-124 and 164-179 are inline sections inside run_field_tests (line 44); neither p521_fe_test_boundary_checks nor p521_fe_storage_round_trip_test exists in the repository."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "p521/src/field_9x58.h and p521/src/field_21x25.h both define P521_FE_M, P521_FE_TOPM, p521_fe, p521_fe_storage, and 17-word P521_FE_STORAGE_CONST under identical guard P521_FIELD_REPR_H."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static header comparison at commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Does P521_FE_STORAGE_CONST in field_9x58.h mask bits above bit 520 if w16 exceeds 0x1ff?"
    question: "In p521/src/field_9x58.h lines 26-36 and p521/src/field_21x25.h lines 25-32, P521_FE_STORAGE_CONST packs 17 uint32_t words directly into p521_fe_storage without masking w16. Verify whether all precomputed table generators and constant initializers guarantee w16 <= 0x1ff and canonical < 2^521 - 1 across both backends."
    why: "Ensures static p521_fe_storage constants cannot introduce non-canonical top bits on either limb backend."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do field_9x58.h and field_21x25.h enforce identical alignment when p521_fe_storage is cast or copied?"
    question: "p521/src/field_9x58.h defines p521_fe_storage with uint64_t n[9] (72 bytes, 8-byte aligned) while p521/src/field_21x25.h uses uint32_t n[17] (68 bytes, 4-byte aligned). Verify whether any serialization or precomputed-table code assumes a fixed sizeof(p521_fe_storage) across backends."
    why: "Confirms portability between 9x58 and 21x25 storage representations."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` field-storage review record (`p521/src/field_21x25_impl.h` storage round-trip audit), the second source reference (lines 41-44) labels `p521/src/tests.c` lines 101-124 with the symbol `p521_fe_test_boundary_checks`, and the third source reference (lines 47-50) labels `p521/src/tests.c` lines 164-179 with the symbol `p521_fe_storage_round_trip_test`.

## The issue

This finding is about the archived `libsecp521r1` field-storage review record, not a bug in the C library. Neither `p521_fe_test_boundary_checks` nor `p521_fe_storage_round_trip_test` exists anywhere in the repository. Both cited line ranges in `p521/src/tests.c` are inline numbered comment sections (`/* 2. ... */` and `/* 4. ... */`) inside `static void run_field_tests(void)`, which starts at line 44.

## Does it matter

Impact is informational only. Both `field_9x58.h` and `field_21x25.h` uphold identical `p521_fe` contracts and `run_field_tests` executes those checks properly, but citing invented C function names breaks symbol lookups and misrepresents the test structure.

## What would fix it

Replace both invented symbol names in the archived review record's second and third source references with `run_field_tests` (noting sections 2 and 4).

## Words I introduce

None. All terms come directly from `p521/src/tests.c`, `p521/src/field_9x58.h`, `p521/src/field_21x25.h`, and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-096498` (Identical `p521_fe` Contracts Across `field_9x58.h` and `field_21x25.h`)

Comparing `p521/src/field_9x58.h` (lines 1-38, blob `f674335c7fd63473cfa05f61854f4f1e20b59d88`) and `p521/src/field_21x25.h` (lines 1-34, blob `7df9ca939b4d3f6d0ea38cefe04d568396827117`) confirms **yes**:

- Both use the same include guard `P521_FIELD_REPR_H` (lines 6-7) and include `<stdint.h>` and `"curves/secp521r1.h"` (lines 9-10).
- Both define `P521_FE_M` and `P521_FE_TOPM` covering `p = 2^521 - 1` (`8*58 + 57 = 521` in `field_9x58.h:12-14`, `20*25 + 21 = 521` in `field_21x25.h:12-14`).
- Both define `typedef struct { <limb_t> n[P521_FE_N]; P521_FE_VERIFY_FIELDS } p521_fe;` (lines 16-19) and `typedef struct { <limb_t> n[P521_FE_WORDS]; } p521_fe_storage;` (lines 21-23).
- Both define the portable 17-argument `P521_FE_STORAGE_CONST(w16..w0)` macro (`field_9x58.h:26-36`, `field_21x25.h:26-32`) accepting little-endian `uint32_t` words `w0..w16` so shared precomputed tables compile identically under either backend.

### 2. Two Objective Discrepancies in `GRV-079672`

In `graveyard/GRV-079672.md`:
- `pins[1]` (lines 41-44): `path: "p521/src/tests.c"`, `lines: 101-124`, `symbol: "p521_fe_test_boundary_checks"`
- `pins[2]` (lines 47-50): `path: "p521/src/tests.c"`, `lines: 164-179`, `symbol: "p521_fe_storage_round_trip_test"`

Word-boundary search across the entire pinned repository finds **0** occurrences of `p521_fe_test_boundary_checks` and **0** occurrences of `p521_fe_storage_round_trip_test`. In `p521/src/tests.c`, both line ranges sit inside `static void run_field_tests(void)` (line 44):
- Line 101: `/* 2. Boundary / overflow checks for set_bytes_limit and set_bytes_mod. */`
- Line 164: `/* 4. Randomized algebraic identities + storage + cmov + sqrt/is_square. */`
