---
id: "FND-131432"
type: "finding"
title: "Scalar serialization audit cites nonexistent unprefixed scalar_get_b66"
summary: "An archived libsecp521r1 audit labels p521/src/scalar_impl.h lines 242-268 with 'scalar_get_b66 fixed layout and scalar_add conditional subtract'; scalar_get_b66 does not exist in the repository (actual: p521_scalar_get_b66)."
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
task: "TASK-088719"
lease: "LSE-146278"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-085364 labels p521/src/scalar_impl.h lines 242-268 with nonexistent unprefixed function name scalar_get_b66 (0 occurrences in the repository); line 242 defines p521_scalar_get_b66."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-085364"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "242-268"
    symbol: "p521_scalar_get_b66"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L242-L268"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-085364"
    note: "Archived null-result record attributing scalar_impl.h line 242 to nonexistent unprefixed name scalar_get_b66."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of scalar_get_b66. In p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d), line 242 defines p521_scalar_get_b66."
prior_art: "Checked upstream/main findings (including FND-106430, FND-106428, and FND-106146), graveyard records, and GitHub pull requests; those records address different issues and no existing finding or PR reports the nonexistent unprefixed symbol scalar_get_b66 in GRV-085364."
severity_argument: "Informational record discrepancy: p521_scalar_get_b66 compiles and executes normally, so there is no library defect, only an omitted p521_ prefix in the archived review record."
evidence_receipts:
  - claim: "p521/src/scalar_impl.h line 242 defines p521_scalar_get_b66; scalar_get_b66 has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-085364 pin symbol fix from scalar_get_b66 to p521_scalar_get_b66"
    question: "Confirm that updating GRV-085364 pins[0] from scalar_get_b66 to p521_scalar_get_b66 resolves the unprefixed symbol in GRV-085364."
    why: "Ensures GRV-085364 pins resolve cleanly against p521/src/scalar_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify sign >> 31 portability in p521_modinv32_normalize_30"
    question: "Confirm whether sign >> 31 at line 80 of p521_modinv32_normalize_30 is guaranteed to yield -1 for all negative signed 32-bit inputs on supported compilers."
    why: "Documents reliance on two's-complement arithmetic right shift in 32-bit SafeGCD normalization."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of scalar serialization and addition, the first source reference (lines 83-88) labels `p521/src/scalar_impl.h` lines 242-268 with `scalar_get_b66 fixed layout and scalar_add conditional subtract`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The unprefixed identifier `scalar_get_b66` does not exist anywhere in the repository. At line 242 of `p521/src/scalar_impl.h`, the function is defined as `p521_scalar_get_b66`.

## Does it matter

Impact is informational only. `p521_scalar_get_b66` compiles and executes normally, so library behavior is unaffected, but the nonexistent unprefixed name `scalar_get_b66` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `scalar_get_b66` with `p521_scalar_get_b66` (and `scalar_add` with `p521_scalar_add`) in the first source reference of the archived review record.

## Words I introduce

None. All terms come directly from `p521/src/scalar_impl.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-088719` (`sign >> 31` in `normalize_30`)

In `p521/src/modinv32_impl.h` line 80, right-shifting a negative signed `int32_t` (`sign >> 31`) is implementation-defined in C89/C99/C11 (guaranteed arithmetic shift in C23 and on all mainstream GCC/Clang/MSVC two's-complement targets, where it evaluates to `-1` for all negative values).

### 2. Objective Discrepancy in `GRV-085364`

In `graveyard/GRV-085364.md`:
- `pins[0]` (lines 83-88): `path: "p521/src/scalar_impl.h"`, `lines: "242-268"`, `symbol: "scalar_get_b66 fixed layout and scalar_add conditional subtract"`

Word-boundary search (`git grep -w scalar_get_b66`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences.
