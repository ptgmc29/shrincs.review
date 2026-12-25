---
id: "FND-133511"
type: "finding"
title: "Field-storage normalization audit cites nonexistent unprefixed from_storage"
summary: "An archived libsecp521r1 audit labels p521/src/ecmult_impl.h lines 109-119 with 'p521_ecmult_table_get_ge_storage (from_storage consumer, p521_pre_g / p521_pre_g_261)'; from_storage does not exist in the repository (actual: p521_ge_from_storage)."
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
task: "TASK-097946"
lease: "LSE-148354"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-080500 labels p521/src/ecmult_impl.h lines 109-119 with nonexistent unprefixed identifier from_storage (0 occurrences in the repository); line 114 calls p521_ge_from_storage."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-080500"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "109-119"
    symbol: "p521_ge_from_storage"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L109-L119"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-080500"
    note: "Archived null-result record attributing ecmult_impl.h line 114 to nonexistent unprefixed name from_storage."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of from_storage. In p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04), line 114 calls p521_ge_from_storage."
prior_art: "Checked upstream/main findings (including FND-106430, FND-106428, FND-106146, and FND-107468), graveyard records, and GitHub pull requests; those records address different issues and no existing finding or PR reports the nonexistent unprefixed symbol from_storage in GRV-080500."
severity_argument: "Informational record discrepancy: p521_ge_from_storage compiles and executes normally inside ecmult_impl.h, so there is no library defect, only an omitted p521_ge_ prefix in the archived review record."
evidence_receipts:
  - claim: "p521/src/ecmult_impl.h line 114 calls p521_ge_from_storage; from_storage has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Update GRV-080500 ecmult_impl.h:109-119 pin to p521_ge_from_storage"
    question: "Confirm that updating GRV-080500 pins[7] (ecmult_impl.h lines 109-119) from from_storage to p521_ge_from_storage resolves the unprefixed name in GRV-080500."
    why: "Ensures GRV-080500 pins resolve cleanly against p521/src/ecmult_impl.h lines 109-119."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Confirm TASK-097946 invalid adaptor_point zeroing at L291"
    question: "Confirm for TASK-097946 that an invalid adaptor_point at line 291 returns 0 with a zeroed output buffer."
    why: "Documents resolution of the carrier task question TASK-097946."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of field-storage normalization and precomputed table reads, the eighth source reference labels `p521/src/ecmult_impl.h` lines 109-119 with `p521_ecmult_table_get_ge_storage (from_storage consumer, p521_pre_g / p521_pre_g_261)`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The unprefixed identifier `from_storage` does not exist anywhere in the repository. At line 114 of `p521/src/ecmult_impl.h`, the source calls `p521_ge_from_storage`.

## Does it matter

Impact is informational only. `p521_ge_from_storage` compiles and executes normally, so library behavior is unaffected, but the nonexistent unprefixed name `from_storage` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `from_storage` with `p521_ge_from_storage` in the eighth source reference of the archived review record.

## Words I introduce

None. All terms come directly from `p521/src/ecmult_impl.h` and the cited review record.

## Detailed Verification

- Record checked: `GRV-080500` (`graveyard/GRV-080500.md` on `upstream/main`).
- Repository checked: `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`.
- `git grep -w from_storage` returns 0 matches across the entire repository.
- `p521/src/ecmult_impl.h` line 114: `p521_ge_from_storage(r, &pre[(n - 1) >> 1]);`.
