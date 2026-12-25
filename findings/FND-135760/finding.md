---
id: "FND-135760"
type: "finding"
title: "Point decompression audit cites nonexistent unprefixed is_odd"
summary: "An archived libsecp521r1 audit labels p521/src/group_impl.h lines 290-303 with 'p521_ge_impl_set_xo_var normalizing y before is_odd'; is_odd does not exist in the repository (actual: p521_fe_is_odd)."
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
task: "TASK-098465"
lease: "LSE-150990"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-076370 labels p521/src/group_impl.h lines 290-303 with nonexistent unprefixed identifier is_odd (0 occurrences in the repository); line 299 calls p521_fe_is_odd."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "GRV-076370"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "290-303"
    symbol: "p521_fe_is_odd"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L290-L303"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-076370"
    note: "Archived null-result record attributing group_impl.h line 299 to nonexistent unprefixed name is_odd."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of is_odd. In p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7), line 299 calls p521_fe_is_odd."
prior_art: "Checked upstream/main findings (including FND-106430, FND-106428, FND-106146, and FND-107468), graveyard records, and GitHub pull requests; those records address different issues and no existing finding or PR reports the nonexistent unprefixed symbol is_odd in GRV-076370."
severity_argument: "Informational record discrepancy: p521_fe_is_odd compiles and executes normally inside group_impl.h, so there is no library defect, only an omitted p521_fe_ prefix in the archived review record."
evidence_receipts:
  - claim: "p521/src/group_impl.h line 299 calls p521_fe_is_odd; is_odd has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Update GRV-076370 group_impl.h:290-303 pin to p521_fe_is_odd"
    question: "Confirm that updating GRV-076370 pins[0] (group_impl.h lines 290-303) from is_odd to p521_fe_is_odd resolves the unprefixed name in GRV-076370."
    why: "Ensures GRV-076370 pins resolve cleanly against p521/src/group_impl.h lines 290-303."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Confirm TASK-098465 2^261 split at L55 and L64 has zero modular bias"
    question: "Confirm for TASK-098465 that the 2^261 split at lines 55 and 64 preserves zero modular bias."
    why: "Documents resolution of the carrier task question TASK-098465."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of affine point decompression parity selection, the first source reference labels `p521/src/group_impl.h` lines 290-303 with a symbol description referencing `is_odd`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The unprefixed identifier `is_odd` does not exist anywhere in the repository. At line 299 of `p521/src/group_impl.h`, the source calls `p521_fe_is_odd`.

## Does it matter

Impact is informational only. `p521_fe_is_odd` compiles and executes normally, so library behavior is unaffected, but the nonexistent unprefixed name `is_odd` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `is_odd` with `p521_fe_is_odd` in the first source reference of the archived review record.

## Words I introduce

None. All terms come directly from `p521/src/group_impl.h` and the cited review record.

## Detailed Verification

- Record checked: `GRV-076370` (`graveyard/GRV-076370.md` on `upstream/main`).
- Repository checked: `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`.
- `git grep -w is_odd` returns 0 matches across the entire repository.
- `p521/src/group_impl.h` line 299: `if (p521_fe_is_odd(&r->y) != (odd != 0)) {`.
