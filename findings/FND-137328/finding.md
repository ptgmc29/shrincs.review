---
id: "FND-137328"
type: "finding"
finding_type: "discrepancy"
title: "Archived mul_int audit pins field.h L16-18 omitting P521_FE_VERIFY_FIELDS at L21-25"
summary: "The third source pin in an archived field mul_int audit cites p521/src/field.h lines 16-18 with symbol P521_FE_VERIFY_FIELDS. At commit 5576d1da, lines 16-18 are comment text; P521_FE_VERIFY_FIELDS is defined at lines 20-26 (lines 21-23 under VERIFY and line 25 in #else)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective source-pin line-range omission in archived record GRV-081303 lines 46-51 (pins field.h:16-18 comment text instead of P521_FE_VERIFY_FIELDS at L20-26); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098904"
lease: "LSE-153445"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-081303 lines 46-51 (pins[2]) pin p521/src/field.h lines 16-18 (and permalink #L16-L18) with symbol P521_FE_VERIFY_FIELDS, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 lines 16-18 are only a doc-comment describing magnitude and normalized, and P521_FE_VERIFY_FIELDS does not appear until lines 20-26 (#define P521_FE_VERIFY_FIELDS at L21-23 and L25)."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-081303.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/field.h (blob efe0d041af7df28dacd3845e060377612aa9033d) L16-18 are comment lines; P521_FE_VERIFY_FIELDS is defined at L20-26 (L21-23 and L25). GRV-081303 L46-51 pins L16-18. Inline answer to TASK-098904: verified; p521_modinv32_divsteps_30 (modinv32_impl.h:162-165) unconditionally initializes t->u, t->v, t->q, t->r, and every internal caller passes &t for a stack-local p521_modinv32_trans2x2."
prior_art: "GRV-081303 audited field mul_int test coverage on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 by documenting GRV-081303 pins[2] citing comment lines field.h:16-18 instead of P521_FE_VERIFY_FIELDS at L20-26. Checked merged findings, GitHub PR search for GRV-081303 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "20-26"
    symbol: "P521_FE_VERIFY_FIELDS"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field.h#L20-L26"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-081303"
  - type: "cites"
    target: "FND-107468"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Verify P521_FE_VERIFY_FIELDS at field.h:20-26 initializes magnitude and normalized fields"
    question: "Does P521_FE_VERIFY_FIELDS at p521/src/field.h:20-26 expand to magnitude and normalized only under VERIFY?"
    why: "Audits the actual macro definition lines omitted from the archived pin."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_fe_mul_int at field.h:107-108 rejects negative multipliers under VERIFY"
    question: "Does p521_fe_mul_int_unchecked at field_impl.h:234-242 verify multiplier bounds under VERIFY?"
    why: "Checks the companion field_impl.h guard referenced by the same audit."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The third source pin in an archived field integer-multiplication audit cites `p521/src/field.h` lines 16–18 with the symbol `P521_FE_VERIFY_FIELDS`.

## The issue

This is a line-range discrepancy in the archived audit note, not a bug in the C library. At the pinned commit, lines 16–18 of `p521/src/field.h` contain only a comment block describing `magnitude` and `normalized`. The `P521_FE_VERIFY_FIELDS` macro does not appear in lines 16–18; it is defined at lines 20–26 (specifically lines 21–23 under `#ifdef VERIFY` and line 25 in the `#else` arm).

## Does it matter

Impact is informational only. The `P521_FE_VERIFY_FIELDS` macro compiles as intended, but following the pinned range `16-18` or its permalink lands on comment text rather than the macro definition.

## What would fix it

Update the third source pin's line range and permalink anchor from `16-18` to `20-26` so it actually covers `P521_FE_VERIFY_FIELDS`.

## Words I introduce

None.

## Verification

1. **Archived record (`GRV-081303`, lines 46–51):** `pins[2]` records `path: p521/src/field.h`, `blob: efe0d041af7df28dacd3845e060377612aa9033d`, `lines: 16-18`, `symbol: P521_FE_VERIFY_FIELDS`, permalink `#L16-L18`.
2. **Pinned source (`p521/src/field.h` at `5576d1da62415864b2046e0e208ad63f89d95258`):** Lines 16–18 are comment text; `#ifdef VERIFY / #define P521_FE_VERIFY_FIELDS ... / #else / #define P521_FE_VERIFY_FIELDS / #endif` spans lines 20–26.
3. **Inline answer to `TASK-098904`:** Verified. In `p521/src/modinv32_impl.h:162-165`, `p521_modinv32_divsteps_30` unconditionally writes all four fields `t->u`, `t->v`, `t->q`, and `t->r` before returning, and every internal caller (`p521_modinv32` at L416, etc.) supplies `&t` for a stack-allocated `p521_modinv32_trans2x2`, satisfying the non-null precondition.
