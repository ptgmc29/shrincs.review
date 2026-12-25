---
id: "FND-131555"
type: "finding"
title: "Null-result record cites lines 60-75 of curves/secp521r1.h past 71-line EOF"
summary: "TASK-089724: p521_ge_impl_set_all_gej_var L223 skips every infinity entry set at L197 before set_gej_zinv. Merged GRV-083607 pins p521/src/curves/secp521r1.h lines 60-75 (L86-90), 4 lines past EOF (the pinned file has 71 lines)."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-089724"
lease: "LSE-146401"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects an out-of-bounds line range citation past EOF in merged GRV-083607 without alleging a defect in libsecp521r1."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_ge_impl_set_all_gej_var (p521/src/group_impl.h:190-227) checks if (!a[i].infinity) at line 223 before calling p521_ge_set_gej_zinv at line 224, skipping every infinity entry set at line 197. Merged GRV-083607 pins p521/src/curves/secp521r1.h with lines 60-75 and permalink #L60-L75 (frontmatter lines 86-90), which exceeds the file length by 4 lines: blob 76a696973965b6a16b1ebf3c4aab824aba6760aa has exactly 71 lines ending with #endif on line 71."
targets:
  - "GRV-083607"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Static read-only inspection of graveyard/GRV-083607.md on upstream/main and manifest-pinned blobs of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository C code was compiled or executed."
evidence: "Static read of p521/src/group_impl.h:195-226 confirms L223 skips every infinity entry from L197. Exact line count of p521/src/curves/secp521r1.h (blob 76a696973965b6a16b1ebf3c4aab824aba6760aa) is 71 lines, so GRV-083607 lines 60-75 (#L60-L75) runs 4 lines past EOF."
finder_confidence: 0.99
prior_art: "Answers TASK-089724 and corrects merged GRV-083607 (2026-12-20). Extends prior COD-ext-libsecp521r1-scalar-group-ecmult work (FND-106430). Verified via git grep on upstream/main findings/, GitHub PR search for GRV-083607, and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "190-227"
    symbol: "p521_ge_impl_set_all_gej_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L190-L227"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "59-71"
    symbol: "P521_SC_BITS through #endif EOF at line 71"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L59-L71"
evidence_receipts:
  - claim: "p521_ge_impl_set_all_gej_var checks if (!a[i].infinity) at L223 before calling p521_ge_set_gej_zinv at L224, skipping every infinity entry set at L197."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read of manifest-pinned blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7; no code executed."
  - claim: "p521/src/curves/secp521r1.h has exactly 71 lines ending at line 71, so lines 60-75 in GRV-083607 exceed EOF by 4 lines."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static line-count verification of manifest-pinned blob 76a696973965b6a16b1ebf3c4aab824aba6760aa; no code built or run."
links:
  - type: "cites"
    target: "GRV-083607"
    note: "Target merged graveyard record corrected by this discrepancy"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-106430"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult"
follow_ups:
  - title: "Does P521_WNAF_HALF_LEN equal 265 cover worst-case split scalar bit lengths in ecmult_impl.h?"
    question: "In p521/src/curves/secp521r1.h line 69 and p521/src/ecmult_impl.h, verify that P521_WNAF_HALF_LEN = 265 exceeds the maximum bit length produced by 2D Antipa Half-GCD scalar splitting for all valid P-521 scalars."
    why: "Confirms wNAF recoding buffers cannot overflow during Antipa split verification."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does P521_SC_NC in curves/secp521r1.h equal exact 2^521 minus NIST P-521 group order n across all five words?"
    question: "In p521/src/curves/secp521r1.h lines 62-64, verify mathematically that the five 64-bit limbs of P521_SC_NC equal 2^521 - P521_SC_N exactly with no borrow or limb error."
    why: "Confirms scalar modular reduction constants match the exact NIST P-521 group order."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `p521/src/group_impl.h` lines 190-227, `p521_ge_impl_set_all_gej_var` sets `r[i]` to infinity at line 197 whenever `a[i].infinity` is true, and then checks `if (!a[i].infinity)` at line 223 before calling `p521_ge_set_gej_zinv`. Separately, an earlier review note on `p521_ecmult_multi_var` cites `p521/src/curves/secp521r1.h` lines 60-75 at lines 86-90.

## The issue

This report is about that earlier review note on `libsecp521r1`, not a bug in the C library. First, line 223 of `p521_ge_impl_set_all_gej_var` skips every infinity entry marked at line 197 because `a` is `const` and the condition matches line 196. Second, `p521/src/curves/secp521r1.h` has only 71 lines total, ending at `#endif` on line 71, so citing lines 60-75 runs four lines past the end of the file.

## Does it matter

Yes, for citation accuracy. An out-of-bounds line range `#L60-L75` on a 71-line header cannot be resolved cleanly against the source file and breaks automated range checks.

## What would fix it

Change the cited line range and link fragment for `p521/src/curves/secp521r1.h` in lines 88-90 of the review note from `60-75` to `60-71` (or `59-70` for the scalar macros).

## Words I introduce

None.

## Detailed Analysis

### 1. Answer to TASK-089724 (`p521_ge_impl_set_all_gej_var` infinity skipping)
- In `p521/src/group_impl.h:190-227` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`):
  - Loop 1 (`L195-206`): for `a[i].infinity`, calls `p521_ge_set_infinity(&r[i])` (`L197`); otherwise multiplies `a[i].z` into the running product and updates `last_i = i`.
  - Early exit (`L207`): if all entries are infinity (`last_i == SIZE_MAX`), returns immediately.
  - Loop 2 (`L211-218`): backward Montgomery inversion skips `a[i].infinity` (`L213`).
  - Loop 3 (`L222-226`): checks `if (!a[i].infinity)` at `L223` before `p521_ge_set_gej_zinv(&r[i], &a[i], &r[i].x)` (`L224`). Since `a` is `const p521_gej *a`, every infinity entry set at `L197` is guaranteed to be skipped at `L223`.

### 2. Discrepancy in Merged `GRV-083607`
- `GRV-083607` frontmatter `pins` (lines 86-90) cites `p521/src/curves/secp521r1.h` with `lines: "60-75"` and permalink `#L60-L75`.
- Manifest-pinned `p521/src/curves/secp521r1.h` (blob `76a696973965b6a16b1ebf3c4aab824aba6760aa`) has exactly **71 lines** (lines 60-69 define `P521_SC_BYTES`..`P521_WNAF_HALF_LEN`, line 70 is blank, line 71 is `#endif /* P521_CURVE_SECP521R1_H */`). Lines 72-75 do not exist.
