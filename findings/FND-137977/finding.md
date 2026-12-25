---
id: "FND-137977"
type: "finding"
title: "Scalar high-part buffer record misstates extrakeys finding as build-time ladder switch"
summary: "A merged null-result record on p521/src/scalar_impl.h lines 289-320 describes its cited extrakeys finding as a build-time switch silently selecting a variable-time ladder. That finding actually reports a runtime static-context check falling back to variable-time Strauss wNAF."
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
task: "TASK-107408"
lease: "LSE-154181"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational: purely factual mischaracterization of a cited prior finding in a merged audit record; libsecp521r1 scalar multiplication buffers are unaffected."
claim: "The audited scalar_impl.h lines 289-320 null-result record describes FND-106428 as a build-time switch silently selecting a variable-time ladder on secret data, whereas FND-106428 reports a runtime secp521r1_context_static check falling back to variable-time Strauss wNAF."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "GRV-083560"
assumptions:
  - "Pinned upstream commit rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258 is the authoritative reference for PIN-EXT-ext-libsecp521r1."
evidence: "Direct line-by-line read of pinned blobs in rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258 and merged records on upstream/main; inline citations and verification included below."
finder_confidence: 0.99
prior_art: "Prior finding FND-106428 (on COD-ext-libsecp521r1-packed66-encodings and secp521r1_keypair_tweak_add) is cited for context; this finding differs by documenting the false build-time switch and ladder description of FND-106428 inside merged record GRV-083560."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "289-320"
    symbol: "high-part buffer loops in scalar reduction"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L289-L320"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "99-115"
    symbol: "secp521r1_keypair_tweak_add runtime context check"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L99-L115"
evidence_receipts:
  - claim: "secp521r1_keypair_tweak_add at p521/src/modules/extrakeys/main_impl.h line 100 performs a runtime p521_ecmult_gen_context_is_built check falling back to Strauss wNAF (not a build-time switch or ladder), contradicting GRV-083560 lines 40-41."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of merged FND-106428, GRV-083560, and pinned extrakeys/main_impl.h at commit 5576d1da; no upstream code executed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-083560"
    note: "Merged scalar_impl.h null-result record whose citation note at lines 40-41 mischaracterizes FND-106428."
  - type: "cites"
    target: "FND-106428"
    note: "Cited finding whose actual subject is runtime secp521r1_context_static fallback to variable-time Strauss wNAF."
follow_ups:
  - title: "Do scalar reduction temporary buffers in scalar_impl.h lines 289-320 get wiped after use?"
    question: "In p521/src/scalar_impl.h lines 289-320, are the unzeroed stack-allocated high-part arrays cleared before returning so secret scalar products do not linger on the stack?"
    why: "Unwiped stack temporaries inside scalar multiplication can leave secret signing intermediates in stack memory."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_scalar_mul_512 initialize every output limb before accumulation?"
    question: "In p521/src/scalar_impl.h, do all callers of accumulating limb-multiply helpers zero their destination arrays before invoking them?"
    why: "Calling an accumulating helper on an uninitialized buffer would silently corrupt scalar products with stack garbage."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record auditing the two high-part buffer loops in `p521/src/scalar_impl.h` lines 289-320 cites an earlier libsecp521r1 finding and states that it found a build-time switch silently selecting a variable-time ladder on secret data.

## The issue

This concerns a merged libsecp521r1 audit record, not the SHRINCS scheme. The cited earlier finding involves neither a build-time switch nor a variable-time ladder. It reports a runtime check (`p521_ecmult_gen_context_is_built` at `p521/src/modules/extrakeys/main_impl.h` line 100) where `secp521r1_keypair_tweak_add` accepts `secp521r1_context_static` and silently falls back to variable-time Strauss wNAF (`p521_ecmult` / `p521_ecmult_wnaf_g`) and variable-time field inversion on the secret tweak.

## Does it matter

The inaccurate citation note misrepresents both the trigger (runtime context flag vs build-time switch) and the algorithm (Strauss wNAF vs ladder) of the linked finding. The scalar reduction loops themselves are unaffected.

## What would fix it

Update the citation note to accurately describe the runtime static-context Strauss wNAF fallback, or remove the unrelated citation.

## Words I introduce

None.

## Detailed technical verification

1. **Audited record (`graveyard/GRV-083560.md`, blob `e5d3fd7cc6513634568d83439936955cd0466f1d`, lines 39-41):**
   - `target: "FND-106428"`
   - `note: "Found that a build-time switch silently selected a variable-time ladder on secret data, where a property held only under a condition a reader would not check..."`
2. **Actual contents of `findings/FND-106428/finding.md` (blob `be687653a5ab1bfa0a1d3fa5279097f030eabbb2`, lines 4-5):**
   - Reports runtime `secp521r1_context_static` acceptance in `secp521r1_keypair_tweak_add` (`p521/src/modules/extrakeys/main_impl.h:100`) falling back to variable-time Strauss wNAF (`p521_ecmult`) and variable-time field inversion.
3. **Conclusion:** Neither 'build-time switch' nor 'variable-time ladder' matches `FND-106428` or the pinned C code.
