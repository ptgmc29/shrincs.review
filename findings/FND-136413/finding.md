---
id: "FND-136413"
type: "finding"
title: "Group addition audit pins p521/src/group_impl.h:589-617 instead of p521_gej_add_ge_var"
summary: "An archived libsecp521r1 audit pins p521/src/group_impl.h lines 589-617 as p521_gej_add_ge_var, but p521_gej_add_ge_var does not appear anywhere in lines 589-617; p521_gej_add_ge_var actually appears at line 684."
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
task: "TASK-098769"
lease: "LSE-151648"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-075034 pins p521/src/group_impl.h lines 589-617 with symbol p521_gej_add_ge_var, but p521_gej_add_ge_var does not appear anywhere in lines 589-617 (actual location in p521/src/group_impl.h is line 684)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-075034"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "684-695"
    symbol: "p521_gej_add_ge_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L684-L695"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-075034"
    note: "Archived null-result record pinning p521/src/group_impl.h lines 589-617 to p521_gej_add_ge_var, which does not appear in that range."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7), lines 589-617 contain zero occurrences of p521_gej_add_ge_var; p521_gej_add_ge_var actually appears at line 684 (static void p521_gej_add_ge_var(p521_gej *r, const p521_gej *a, const p521_ge *b, p521_fe *rzr) {)."
prior_art: "Checked upstream/main findings (including FND-106430, FND-106428, FND-106146, and FND-107468), graveyard records, and GitHub pull requests; those records address different issues and no existing finding or PR reports the wrong line span 589-617 for p521_gej_add_ge_var in GRV-075034."
severity_argument: "Informational record discrepancy: p521/src/group_impl.h compiles normally with p521_gej_add_ge_var at line 684, so there is no library defect, only a wrong line span in the archived review record."
evidence_receipts:
  - claim: "p521/src/group_impl.h lines 589-617 contain 0 occurrences of p521_gej_add_ge_var; p521_gej_add_ge_var appears at line 684."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Fix GRV-075034 group_impl.h:589-617 wrong line span for p521_gej_add_ge_var"
    question: "Confirm that updating GRV-075034 pins[3] (group_impl.h lines 589-617) to point to the actual p521_gej_add_ge_var lines (684-695) resolves the mismatched pin span in GRV-075034."
    why: "Ensures GRV-075034 pins point to the lines where p521_gej_add_ge_var actually appears in p521/src/group_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Confirm TASK-098769 P-521 group order reduction for v4_finish"
    question: "Confirm for TASK-098769 that the P-521 group order reduction formula for v4_finish output is exact."
    why: "Documents resolution of the carrier task question TASK-098769."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of Jacobian-affine variable-time point addition, the fourth source reference pins `p521/src/group_impl.h` lines 589-617 with symbol `p521_gej_add_ge_var`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. `p521/src/group_impl.h` lines 589-617 do not contain `p521_gej_add_ge_var` at all: they cover the body of `p521_gej_impl_add_ge_var` (67+ lines before `p521_gej_add_ge_var`). In `p521/src/group_impl.h`, `p521_gej_add_ge_var` actually appears at lines 684-695 (where `static void p521_gej_add_ge_var` is actually defined).

## Does it matter

Impact is informational only. The C library builds and runs normally, but pointing the source pin to the wrong line range breaks automated verification and misdirects readers following the permalink.

## What would fix it

Update the fourth source reference line span in the archived review record from lines 589-617 to lines 684-695 (where `p521_gej_add_ge_var` actually appears).

## Words I introduce

None. All terms come directly from `p521/src/group_impl.h` and the cited review record.

## Detailed Verification

- Record checked: `GRV-075034` (`graveyard/GRV-075034.md` on `upstream/main`).
- Repository checked: `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`.
- `p521/src/group_impl.h` lines 589-617 contain 0 matches for `p521_gej_add_ge_var`.
- `p521/src/group_impl.h` line 684: `static void p521_gej_add_ge_var(p521_gej *r, const p521_gej *a, const p521_ge *b, p521_fe *rzr) {`.
