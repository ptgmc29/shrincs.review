---
id: "FND-133788"
type: "finding"
title: "Scalar order-check audit cites nonexistent unprefixed gte_n"
summary: "An archived libsecp521r1 audit labels p521/src/scalar_impl.h lines 72-81 with 'p521_sc_gte_n 9-word borrow comparison against p521_sc_n'; gte_n does not exist in the repository (actual: p521_sc_gte_n)."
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
task: "TASK-098005"
lease: "LSE-148631"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-079662 labels p521/src/scalar_impl.h lines 72-81 with nonexistent unprefixed identifier gte_n (0 occurrences in the repository); line 73 defines p521_sc_gte_n."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "GRV-079662"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "72-81"
    symbol: "p521_sc_gte_n"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L72-L81"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-079662"
    note: "Archived null-result record attributing scalar_impl.h line 73 to nonexistent unprefixed name gte_n."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of gte_n. In p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d), line 73 defines p521_sc_gte_n."
prior_art: "Checked upstream/main findings (including FND-106430, FND-106428, FND-106146, and FND-107468), graveyard records, and GitHub pull requests; those records address different issues and no existing finding or PR reports the nonexistent unprefixed symbol gte_n in GRV-079662."
severity_argument: "Informational record discrepancy: p521_sc_gte_n compiles and executes normally inside scalar_impl.h, so there is no library defect, only an omitted p521_sc_ prefix in the archived review record."
evidence_receipts:
  - claim: "p521/src/scalar_impl.h line 73 defines p521_sc_gte_n; gte_n has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Update GRV-079662 scalar_impl.h:72-81 pin to p521_sc_gte_n"
    question: "Confirm that updating GRV-079662 pins[1] (scalar_impl.h lines 72-81) from gte_n to p521_sc_gte_n resolves the unprefixed name in GRV-079662."
    why: "Ensures GRV-079662 pins resolve cleanly against p521/src/scalar_impl.h lines 72-81."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Confirm TASK-098005 scalar s bounds and parity-bit rejection"
    question: "Confirm for TASK-098005 that scalar s bounds and parity-bit rejection hold on the vector input."
    why: "Documents resolution of the carrier task question TASK-098005."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of scalar order-bound comparison and reduction, the second source reference labels `p521/src/scalar_impl.h` lines 72-81 with a symbol description referencing `gte_n`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The unprefixed identifier `gte_n` does not exist anywhere in the repository. At line 73 of `p521/src/scalar_impl.h`, the source defines `p521_sc_gte_n`.

## Does it matter

Impact is informational only. `p521_sc_gte_n` compiles and executes normally, so library behavior is unaffected, but the nonexistent unprefixed name `gte_n` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `gte_n` with `p521_sc_gte_n` in the second source reference of the archived review record.

## Words I introduce

None. All terms come directly from `p521/src/scalar_impl.h` and the cited review record.

## Detailed Verification

- Record checked: `GRV-079662` (`graveyard/GRV-079662.md` on `upstream/main`).
- Repository checked: `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`.
- `git grep -w gte_n` returns 0 matches across the entire repository.
- `p521/src/scalar_impl.h` line 73: `static int p521_sc_gte_n(const uint64_t *a) {`.
