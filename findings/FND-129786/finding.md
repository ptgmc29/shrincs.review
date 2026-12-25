---
id: "FND-129786"
type: "finding"
title: "Schnorr aux-nonce audit cites nonexistent ex_test_adaptor instead of ex_test_modules"
summary: "An archived libsecp521r1 audit labels p521/src/tests_exhaustive_order_impl.h lines 341-362 as ex_test_adaptor, which does not exist in the repository; those lines reside inside static void ex_test_modules(const secp521r1_context *ctx) (lines 242-366)."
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
task: "TASK-087299"
lease: "LSE-144422"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-083179 labels p521/src/tests_exhaustive_order_impl.h lines 341-362 with nonexistent function name ex_test_adaptor (0 occurrences in the repository); those lines reside inside static void ex_test_modules(const secp521r1_context *ctx) (lines 242-366)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-083179"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "242-366"
    symbol: "ex_test_modules"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L242-L366"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-083179"
    note: "Archived null-result record attributing p521/src/tests_exhaustive_order_impl.h lines 341-362 to nonexistent function ex_test_adaptor."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of ex_test_adaptor. In p521/src/tests_exhaustive_order_impl.h (blob f66c556771aa63c1215aeb5dbdfcb329b3af4a5f), lines 341-362 reside inside static void ex_test_modules(const secp521r1_context *ctx) (lines 242-366)."
prior_art: "Checked upstream/main findings (including FND-106146 on COD-ext-libsecp521r1-packed66-encodings), graveyard records, and GitHub pull requests; FND-106146 addresses a different issue and no existing finding or PR reports the nonexistent symbol ex_test_adaptor in GRV-083179."
severity_argument: "Informational record discrepancy: the exhaustive adaptor tests inside ex_test_modules execute normally, so there is no library defect, only a nonexistent function name in the archived review record."
evidence_receipts:
  - claim: "p521/src/tests_exhaustive_order_impl.h lines 341-362 sit inside ex_test_modules (lines 242-366); ex_test_adaptor has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-083179 pin symbol fix from ex_test_adaptor to ex_test_modules"
    question: "Confirm that updating GRV-083179 pins[2] from ex_test_adaptor to ex_test_modules resolves the symbol mismatch in GRV-083179."
    why: "Ensures GRV-083179 pins resolve cleanly against p521/src/tests_exhaustive_order_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify multi-block >= 136-byte SHAKE256 absorption is covered by test_verify.c vectors"
    question: "Since p521_selftest_passes (p521/src/p521_impl.h:97-115) checks single-block SHAKE256('', 32), confirm that p521/src/test_verify.c exercises multi-block >= 136-byte SHAKE256 absorption and squeezing."
    why: "Confirms multi-rate Keccak-f[1600] absorption coverage beyond the startup selftest."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of Schnorr auxiliary nonce test coverage, the third source reference (lines 46-51) labels `p521/src/tests_exhaustive_order_impl.h` lines 341-362 with the symbol `ex_test_adaptor`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The identifier `ex_test_adaptor` does not exist anywhere in the repository. Lines 341-362 of `p521/src/tests_exhaustive_order_impl.h` belong to `static void ex_test_modules(const secp521r1_context *ctx)`, which spans lines 242-366.

## Does it matter

Impact is informational only. The exhaustive adaptor tests inside `ex_test_modules` compile and run normally, so library and test behavior is unaffected, but the nonexistent function name `ex_test_adaptor` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `ex_test_adaptor` with `ex_test_modules` in the archived review record's third source reference.

## Words I introduce

None. All terms come directly from `p521/src/tests_exhaustive_order_impl.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-087299` (`shake256_empty` at `p521/src/p521_impl.h:97-115`)

Inspecting `p521/src/p521_impl.h` lines 97-115 confirms that `SHAKE256("", 32)` verifies the `0x1f` domain suffix at byte 0, the `0x80` pad bit at byte `135` (rate `136`), and the full 24-round Keccak-f[1600] permutation, matching the FIPS 202 empty-input digest (`46b9dd2b...`). Because it absorbs 0 bytes, it checks single-block finalization; multi-block (`>= 136`-byte) absorption is verified by the Roasbeef SHAKE256 vector suite rather than the startup selftest.

### 2. Objective Discrepancy in `GRV-083179`

In `graveyard/GRV-083179.md`:
- `pins[2]` (lines 46-51): `path: "p521/src/tests_exhaustive_order_impl.h"`, `lines: "341-362"`, `symbol: "ex_test_adaptor"`

Word-boundary search (`git grep -w ex_test_adaptor`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences. Lines 341-362 of `p521/src/tests_exhaustive_order_impl.h` (blob `f66c556771aa63c1215aeb5dbdfcb329b3af4a5f`) reside inside `static void ex_test_modules(const secp521r1_context *ctx)` (lines 242-366).
