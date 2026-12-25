---
id: "FND-137337"
type: "finding"
finding_type: "discrepancy"
title: "Archived magnitude audit shifts group.h macro lines to 35-39 and 37-39 omitting L34 and L36"
summary: "An archived magnitude-bound audit cites p521/src/group.h lines 35-39 in pins[0] for all five GE/GEJ_MAGNITUDE_MAX macros and lines 37-39 in summary/prose for P521_GEJ_X/Y/Z_MAGNITUDE_MAX. At commit 5576d1da, those macros sit at lines 34-38 (omitting GE_X at L34 and GEJ_X at L36; L39 is blank)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective +1 line-number shift across summary, prose, and pins[0] in archived record GRV-078262 (lines 5, 26, 31, 48-53) omitting P521_GE_X_MAGNITUDE_MAX (L34) and P521_GEJ_X_MAGNITUDE_MAX (L36); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098925"
lease: "LSE-153455"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-078262 cites p521/src/group.h lines 35-39 in pins[0] (L48-53, permalink #L35-L39) and what_was_tried (L26) for P521_GE_X/Y_MAGNITUDE_MAX and P521_GEJ_X/Y/Z_MAGNITUDE_MAX, and cites group.h:37-39 in summary (L5) and where_it_broke (L31) for P521_GEJ_X/Y/Z_MAGNITUDE_MAX, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 the five macros sit at lines 34-38 (GE_X at L34, GE_Y at L35, GEJ_X at L36, GEJ_Y at L37, GEJ_Z at L38) and line 39 is blank, omitting GE_X from 35-39 and GEJ_X from 37-39."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-078262.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/group.h (blob ea63f532c92c0a352832d950a1f1f738dd79a781) defines P521_GE_X_MAGNITUDE_MAX at L34, GE_Y at L35, GEJ_X at L36, GEJ_Y at L37, GEJ_Z at L38, with L39 blank; GRV-078262 cites L35-39 and L37-39. Inline answer to TASK-098925: verified; p521/src/modinv32_impl.h:10-11 includes modinv32.h (which includes curves/secp521r1.h) and util.h (resolving to src/util.h), supplying VERIFY_CHECK, secp256k1_ctz32_var, and secp256k1_memclear_explicit."
prior_art: "GRV-078262 audited Jacobian magnitude limits on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-106430 by documenting GRV-078262 shifting group.h macro lines down by one to 35-39 and 37-39 (omitting L34 and L36). Checked merged findings, GitHub PR search for GRV-078262 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group.h"
    blob: "ea63f532c92c0a352832d950a1f1f738dd79a781"
    lines: "34-38"
    symbol: "P521_GE_X_MAGNITUDE_MAX, P521_GE_Y_MAGNITUDE_MAX, P521_GEJ_X_MAGNITUDE_MAX, P521_GEJ_Y_MAGNITUDE_MAX, P521_GEJ_Z_MAGNITUDE_MAX"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group.h#L34-L38"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-078262"
  - type: "cites"
    target: "FND-106430"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Verify P521_GE_X_MAGNITUDE_MAX at group.h:34 matches P521_GE_VERIFY checks"
    question: "Does P521_GE_VERIFY at group_impl.h:37 enforce P521_GE_X_MAGNITUDE_MAX (group.h:34) on all affine inputs?"
    why: "Audits the affine X magnitude macro at line 34 omitted from the archived pin."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify P521_GEJ_X_MAGNITUDE_MAX at group.h:36 matches P521_GEJ_VERIFY checks"
    question: "Does P521_GEJ_VERIFY at group_impl.h:46 enforce P521_GEJ_X_MAGNITUDE_MAX (group.h:36) on all Jacobian inputs?"
    why: "Audits the Jacobian X magnitude macro at line 36 omitted from the archived summary/prose range."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived magnitude-bounds audit cites `p521/src/group.h` lines 35–39 in its first source pin (and prose) for all five `P521_GE_X/Y_MAGNITUDE_MAX` and `P521_GEJ_X/Y/Z_MAGNITUDE_MAX` macros, and cites `group.h:37-39` in its summary and analysis for `P521_GEJ_X/Y/Z_MAGNITUDE_MAX`.

## The issue

This is a consistent +1 line-number shift in the archived audit note, not a bug in the C library. At the pinned commit, the five macros occupy lines 34–38 (`P521_GE_X_MAGNITUDE_MAX` at line 34, `P521_GE_Y_MAGNITUDE_MAX` at line 35, `P521_GEJ_X_MAGNITUDE_MAX` at line 36, `P521_GEJ_Y_MAGNITUDE_MAX` at line 37, and `P521_GEJ_Z_MAGNITUDE_MAX` at line 38), while line 39 is blank. Consequently, the pinned range `35-39` omits `P521_GE_X_MAGNITUDE_MAX` (line 34) and the summary/prose range `37-39` omits `P521_GEJ_X_MAGNITUDE_MAX` (line 36).

## Does it matter

Impact is informational only. All five magnitude constants have the stated values (4, 3, 4, 4, 1) and work as intended, but the shifted line numbers omit the X-coordinate bounds from their cited ranges and point at a blank line 39.

## What would fix it

Correct `35-39` to `34-38` in the first source pin and prose, and correct `37-39` to `36-38` in the summary and analysis.

## Words I introduce

None.

## Verification

1. **Archived record (`GRV-078262`):** Lines 5 and 31 cite `group.h:37-39` for `P521_GEJ_X/Y/Z_MAGNITUDE_MAX`; line 26 and `pins[0]` (lines 48–53, permalink `#L35-L39`) cite `35-39` for `P521_GE_X/Y_MAGNITUDE_MAX, P521_GEJ_X/Y/Z_MAGNITUDE_MAX`.
2. **Pinned source (`p521/src/group.h` at `5576d1da62415864b2046e0e208ad63f89d95258`, blob `ea63f532c92c0a352832d950a1f1f738dd79a781`):** Line 34 defines `P521_GE_X_MAGNITUDE_MAX`, line 35 `P521_GE_Y_MAGNITUDE_MAX`, line 36 `P521_GEJ_X_MAGNITUDE_MAX`, line 37 `P521_GEJ_Y_MAGNITUDE_MAX`, line 38 `P521_GEJ_Z_MAGNITUDE_MAX`, and line 39 is blank.
3. **Inline answer to `TASK-098925`:** Verified. `p521/src/modinv32_impl.h:10-11` includes `"modinv32.h"` (which brings in `curves/secp521r1.h` constants) and `"util.h"` (resolved via the top-level `src/` include path to `src/util.h`), providing `VERIFY_CHECK`, `secp256k1_ctz32_var`, `secp256k1_memclear_explicit`, and fixed-width integer helpers with no missing symbols.
