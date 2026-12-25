---
id: "FND-133514"
type: "finding"
title: "Field multiplication aliasing audit cites nonexistent unprefixed mul_inner"
summary: "An archived libsecp521r1 audit labels p521/src/curves/secp521r1_field_mul.h lines 89-120 with '9x58 native mul_inner loads a/b then writes r at L119-120'; mul_inner does not exist in the repository (actual: p521_fe_mul_inner)."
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
task: "TASK-097948"
lease: "LSE-148357"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-080472 labels p521/src/curves/secp521r1_field_mul.h lines 89-120 with nonexistent unprefixed identifier mul_inner (0 occurrences in the repository); line 89 defines p521_fe_mul_inner."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "GRV-080472"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "89-120"
    symbol: "p521_fe_mul_inner"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L89-L120"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-080472"
    note: "Archived null-result record attributing secp521r1_field_mul.h line 89 to nonexistent unprefixed name mul_inner."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of mul_inner. In p521/src/curves/secp521r1_field_mul.h (blob 4a66ff6175dba981248e69ecb83a2524588b5e70), line 89 defines p521_fe_mul_inner."
prior_art: "Checked upstream/main findings (including FND-106430, FND-106428, FND-106146, and FND-107468), graveyard records, and GitHub pull requests; those records address different issues and no existing finding or PR reports the nonexistent unprefixed symbol mul_inner in GRV-080472."
severity_argument: "Informational record discrepancy: p521_fe_mul_inner compiles and executes normally inside secp521r1_field_mul.h, so there is no library defect, only an omitted p521_fe_ prefix in the archived review record."
evidence_receipts:
  - claim: "p521/src/curves/secp521r1_field_mul.h line 89 defines p521_fe_mul_inner; mul_inner has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Update GRV-080472 secp521r1_field_mul.h:89-120 pin to p521_fe_mul_inner"
    question: "Confirm that updating GRV-080472 pins[3] (secp521r1_field_mul.h lines 89-120) from mul_inner to p521_fe_mul_inner resolves the unprefixed name in GRV-080472."
    why: "Ensures GRV-080472 pins resolve cleanly against p521/src/curves/secp521r1_field_mul.h lines 89-120."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Confirm TASK-097948 error precedence between L291 and L302"
    question: "Confirm for TASK-097948 that error precedence between lines 291 and 302 is consistent across invalid inputs."
    why: "Documents resolution of the carrier task question TASK-097948."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of field multiplication pointer aliasing, the fourth source reference labels `p521/src/curves/secp521r1_field_mul.h` lines 89-120 with `9x58 native mul_inner loads a/b then writes r at L119-120`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The unprefixed identifier `mul_inner` does not exist anywhere in the repository. At line 89 of `p521/src/curves/secp521r1_field_mul.h`, the source defines `p521_fe_mul_inner`.

## Does it matter

Impact is informational only. `p521_fe_mul_inner` compiles and executes normally, so library behavior is unaffected, but the nonexistent unprefixed name `mul_inner` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `mul_inner` with `p521_fe_mul_inner` in the fourth source reference of the archived review record.

## Words I introduce

None. All terms come directly from `p521/src/curves/secp521r1_field_mul.h` and the cited review record.

## Detailed Verification

- Record checked: `GRV-080472` (`graveyard/GRV-080472.md` on `upstream/main`).
- Repository checked: `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`.
- `git grep -w mul_inner` returns 0 matches across the entire repository.
- `p521/src/curves/secp521r1_field_mul.h` line 89: `static SECP256K1_INLINE void p521_fe_mul_inner(uint64_t *r, const uint64_t *a, const uint64_t *b) {`.
