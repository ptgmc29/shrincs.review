---
id: "FND-138334"
type: "finding"
title: "VERIFY_CHECK lives at src/util.h L168-172 and p521_fe_sqr_inner starts at L123"
summary: "A merged null-result record cites src/util.h lines 85-96 for ASSERT_INT_CONST_AND_DO and VERIFY_CHECK, and secp521r1_field_mul.h lines 85-90 for p521_fe_mul_inner/p521_fe_sqr_inner. VERIFY_CHECK is 73 lines later at L168-172, and p521_fe_sqr_inner starts 33 lines later at L123."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-107271"
lease: "LSE-155012"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational: purely factual source line-range discrepancies in a merged audit record; libsecp521r1 point doubling arithmetic is unaffected."
claim: "The audited null-result record pins src/util.h lines 85-96 for ASSERT_INT_CONST_AND_DO and VERIFY_CHECK (VERIFY_CHECK is defined at lines 168-172) and pins p521/src/curves/secp521r1_field_mul.h lines 85-90 for p521_fe_mul_inner/p521_fe_sqr_inner (p521_fe_sqr_inner starts at line 123)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-073630"
assumptions:
  - "Pinned upstream commit rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258 is the authoritative reference for PIN-EXT-ext-libsecp521r1."
evidence: "Direct line-by-line read of pinned blobs in rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258 and merged records on upstream/main; inline citations and verification included below."
finder_confidence: 0.99
prior_art: "Prior finding FND-108185 covers COD-ext-libsecp521r1-scalar-group-ecmult; this finding differs by documenting two misplaced source line spans in merged point-doubling record GRV-073630."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "168-172"
    symbol: "VERIFY_CHECK macro definition"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L168-L172"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "85-155"
    symbol: "9x58 p521_fe_mul_inner (L89-121) and p521_fe_sqr_inner (L123-155)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L85-L155"
evidence_receipts:
  - claim: "In src/util.h, lines 85-96 define only ASSERT_INT_CONST_AND_DO while VERIFY_CHECK is defined at lines 168-172; in secp521r1_field_mul.h, lines 85-90 end at the second line of p521_fe_mul_inner while p521_fe_sqr_inner does not begin until line 123."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-by-line inspection of pinned src/util.h and secp521r1_field_mul.h at commit 5576d1da; no upstream code executed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-073630"
    note: "Merged point-doubling null-result record with misplaced src/util.h (L85-96) and secp521r1_field_mul.h (L85-90) pins."
  - type: "cites"
    target: "FND-108185"
    note: "Prior finding on COD-ext-libsecp521r1-scalar-group-ecmult checked for non-overlap."
follow_ups:
  - title: "Does p521_gej_impl_double_var preserve identical field magnitude bounds to constant-time double?"
    question: "In p521/src/group_impl.h lines 458-525, does p521_gej_impl_double_var invoke p521_fe_sub2 with the exact same m = 1 magnitude argument and intermediate bounds as p521_gej_impl_double?"
    why: "Divergent magnitude bounds in the variable-time doubling variant could trigger VERIFY failures or limb underflow."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does ASSERT_INT_CONST_AND_DO in src/util.h L89-93 reject non-constant m arguments in C89 builds?"
    question: "In src/util.h lines 89-93, does the sizeof array trick in ASSERT_INT_CONST_AND_DO compile cleanly under strict C89 -pedantic without VLA warnings when called from p521_fe_sub and p521_fe_sub2?"
    why: "Ensuring the compile-time constant guard works under C89 confirms magnitude arguments cannot silently become runtime variables."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record on P-521 Jacobian point doubling cites `src/util.h` lines 85-96 for `ASSERT_INT_CONST_AND_DO` and `VERIFY_CHECK`, and cites `p521/src/curves/secp521r1_field_mul.h` lines 85-90 for the invariant comment, `p521_fe_mul_inner`, and `p521_fe_sqr_inner`.

## The issue

This concerns a merged libsecp521r1 audit record, not the SHRINCS scheme. Both cited line spans omit key symbols they name. In `src/util.h`, lines 85-96 define only `ASSERT_INT_CONST_AND_DO` (lines 89-93); `VERIFY_CHECK` does not appear anywhere in lines 85-96 and is defined 73 lines later at lines 168-172. In `p521/src/curves/secp521r1_field_mul.h`, lines 85-90 stop after just the signature and first line of `p521_fe_mul_inner` (which runs lines 89-121), while `p521_fe_sqr_inner` does not even begin until line 123 (33 lines past the cited span).

## Does it matter

Reviewers following either citation land well before `VERIFY_CHECK` and `p521_fe_sqr_inner`, breaking direct line-level traceability. The point-doubling code itself is unaffected.

## What would fix it

Add `src/util.h` lines 168-172 for `VERIFY_CHECK` and widen the `secp521r1_field_mul.h` citation to cover `p521_fe_mul_inner` (lines 89-121) and `p521_fe_sqr_inner` (lines 123-155).

## Words I introduce

None.

## Detailed technical verification

1. **Audited record (`graveyard/GRV-073630.md`, blob `fee8adb4f058f30ed4f33f1d2b9279746000574c`, lines 98-109):**
   - Pin 7: `p521/src/curves/secp521r1_field_mul.h`, `lines: "85-90"`, `symbol: "invariant comment and p521_fe_mul_inner/p521_fe_sqr_inner (9x58)"`.
   - Pin 8: `src/util.h`, `lines: "85-96"`, `symbol: "ASSERT_INT_CONST_AND_DO, VERIFY_CHECK"`.
2. **Actual source locations at commit `5576d1da62415864b2046e0e208ad63f89d95258`:**
   - `src/util.h` (blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`): `ASSERT_INT_CONST_AND_DO` is at L89-93; `VERIFY_CHECK` is defined 73 lines later at L168-172 (`#ifdef VERIFY / #define VERIFY_CHECK CHECK / #else / #define VERIFY_CHECK(cond) / #endif`).
   - `p521/src/curves/secp521r1_field_mul.h` (blob `4a66ff6175dba981248e69ecb83a2524588b5e70`): L85-90 contain only the invariant comment (L85-87), `#if defined(SECP256K1_INT128_NATIVE)` (L88), and the first two lines of `p521_fe_mul_inner` (L89-90); `p521_fe_mul_inner` finishes at L121 and `p521_fe_sqr_inner` begins at L123.
3. **Conclusion:** Both pins in `GRV-073630` stop far short of the symbols they claim to cover.
