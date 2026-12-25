---
id: "FND-136473"
type: "finding"
title: "SafeGCD header audit pins modinv64.h:33-38 instead of p521_modinv64_var"
summary: "An archived libsecp521r1 audit pins p521/src/modinv64.h lines 33-38 as p521_modinv64_var, but p521_modinv64_var does not appear anywhere in lines 33-38; p521_modinv64_var actually appears at line 39."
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
task: "TASK-098804"
lease: "LSE-151708"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-080644 pins p521/src/modinv64.h lines 33-38 with symbol p521_modinv64_var, but p521_modinv64_var does not appear anywhere in lines 33-38 (actual location in p521/src/modinv64.h is line 39)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-080644"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64.h"
    blob: "337f36c8a2b6692e135dc8a0981f33034a2a8e04"
    lines: "39-41"
    symbol: "p521_modinv64_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64.h#L39-L41"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-080644"
    note: "Archived null-result record pinning p521/src/modinv64.h lines 33-38 to p521_modinv64_var, which does not appear in that range."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In p521/src/modinv64.h (blob 337f36c8a2b6692e135dc8a0981f33034a2a8e04), lines 33-38 contain zero occurrences of p521_modinv64_var; p521_modinv64_var actually appears at line 39 (static void p521_modinv64_var(p521_modinv64_signed62 *x, const p521_modinv64_modinfo *modinfo);)."
prior_art: "Checked upstream/main findings (including FND-106430, FND-106428, FND-106146, and FND-107468), graveyard records, and GitHub pull requests; those records address different issues and no existing finding or PR reports the wrong line span 33-38 for p521_modinv64_var in GRV-080644."
severity_argument: "Informational record discrepancy: p521/src/modinv64.h compiles normally with p521_modinv64_var at line 39, so there is no library defect, only a wrong line span in the archived review record."
evidence_receipts:
  - claim: "p521/src/modinv64.h lines 33-38 contain 0 occurrences of p521_modinv64_var; p521_modinv64_var appears at line 39."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Fix GRV-080644 modinv64.h:33-38 wrong line span for p521_modinv64_var"
    question: "Confirm that updating GRV-080644 pins[2] (modinv64.h lines 33-38) to point to the actual p521_modinv64_var lines (39-41) resolves the mismatched pin span in GRV-080644."
    why: "Ensures GRV-080644 pins point to the lines where p521_modinv64_var actually appears in p521/src/modinv64.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Confirm TASK-098804 cumulative 32-bit limb overflow in p521_fe_impl_add"
    question: "Confirm for TASK-098804 whether cumulative 32-bit limb overflow can occur in p521_fe_impl_add."
    why: "Documents resolution of the carrier task question TASK-098804."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of variable-time 64-bit SafeGCD declaration, the third source reference pins `p521/src/modinv64.h` lines 33-38 with symbol `p521_modinv64_var`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. `p521/src/modinv64.h` lines 33-38 do not contain `p521_modinv64_var` at all: they cover the preceding doc comment block (lines 33-38) ending before `p521_modinv64_var` is declared. In `p521/src/modinv64.h`, `p521_modinv64_var` actually appears at lines 39-41 (where `static void p521_modinv64_var` is declared at line 39).

## Does it matter

Impact is informational only. The C library builds and runs normally, but pointing the source pin to the wrong line range breaks automated verification and misdirects readers following the permalink.

## What would fix it

Update the third source reference line span in the archived review record from lines 33-38 to lines 39-41 (where `p521_modinv64_var` actually appears).

## Words I introduce

None. All terms come directly from `p521/src/modinv64.h` and the cited review record.

## Detailed Verification

- Record checked: `GRV-080644` (`graveyard/GRV-080644.md` on `upstream/main`).
- Repository checked: `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`.
- `p521/src/modinv64.h` lines 33-38 contain 0 matches for `p521_modinv64_var`.
- `p521/src/modinv64.h` line 39: `static void p521_modinv64_var(p521_modinv64_signed62 *x, const p521_modinv64_modinfo *modinfo);`.
