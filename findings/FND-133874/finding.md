---
id: "FND-133874"
type: "finding"
title: "Scalar inversion audit cites nonexistent unprefixed from_signed62"
summary: "An archived libsecp521r1 audit labels p521/src/scalar_impl.h lines 354-484 with 'p521_scalar_inverse (64-bit & 32-bit), to/from_signed62, to/from_signed30'; from_signed62 does not exist in the repository (actual: p521_scalar_from_signed62)."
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
task: "TASK-098027"
lease: "LSE-148717"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-078890 labels p521/src/scalar_impl.h lines 354-484 with nonexistent unprefixed identifier from_signed62 (0 occurrences in the repository); line 368 defines p521_scalar_from_signed62."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-078890"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "354-484"
    symbol: "p521_scalar_from_signed62"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L354-L484"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-078890"
    note: "Archived null-result record attributing scalar_impl.h line 368 to nonexistent unprefixed name from_signed62."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of from_signed62. In p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d), line 368 defines p521_scalar_from_signed62."
prior_art: "Checked upstream/main findings (including FND-106430, FND-106428, FND-106146, and FND-107468), graveyard records, and GitHub pull requests; those records address different issues and no existing finding or PR reports the nonexistent unprefixed symbol from_signed62 in GRV-078890."
severity_argument: "Informational record discrepancy: p521_scalar_from_signed62 compiles and executes normally inside scalar_impl.h, so there is no library defect, only an omitted p521_scalar_ prefix in the archived review record."
evidence_receipts:
  - claim: "p521/src/scalar_impl.h line 368 defines p521_scalar_from_signed62; from_signed62 has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Update GRV-078890 scalar_impl.h:354-484 pin to p521_scalar_from_signed62"
    question: "Confirm that updating GRV-078890 pins[1] (scalar_impl.h lines 354-484) from from_signed62 to p521_scalar_from_signed62 resolves the unprefixed name in GRV-078890."
    why: "Ensures GRV-078890 pins resolve cleanly against p521/src/scalar_impl.h lines 354-484."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Confirm TASK-098027 0x40 seed-length framing in hd_master_input"
    question: "Confirm for TASK-098027 that seed-length framing (0x40) and boundary checks hold in hd_master_input."
    why: "Documents resolution of the carrier task question TASK-098027."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of SafeGCD signed62-to-scalar conversion, the second source reference labels `p521/src/scalar_impl.h` lines 354-484 with a symbol description referencing `from_signed62`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The unprefixed identifier `from_signed62` does not exist anywhere in the repository. At line 368 of `p521/src/scalar_impl.h`, the source defines `p521_scalar_from_signed62`.

## Does it matter

Impact is informational only. `p521_scalar_from_signed62` compiles and executes normally, so library behavior is unaffected, but the nonexistent unprefixed name `from_signed62` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `from_signed62` with `p521_scalar_from_signed62` in the second source reference of the archived review record.

## Words I introduce

None. All terms come directly from `p521/src/scalar_impl.h` and the cited review record.

## Detailed Verification

- Record checked: `GRV-078890` (`graveyard/GRV-078890.md` on `upstream/main`).
- Repository checked: `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`.
- `git grep -w from_signed62` returns 0 matches across the entire repository.
- `p521/src/scalar_impl.h` line 368: `static void p521_scalar_from_signed62(p521_scalar *r, const p521_modinv64_signed62 *a) {`.
