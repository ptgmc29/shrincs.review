---
id: "FND-135571"
type: "finding"
finding_type: "discrepancy"
title: "Archived carry-bound audit title cites nonexistent field_mul.h"
summary: "The title of an archived carry-bound audit (line 4) cites field_mul.h L118. At commit 5576d1da, no file named field_mul.h exists anywhere in rbitcoin-org/libsecp521r1; the pinned file is p521/src/curves/secp521r1_field_mul.h."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-filename error in archived record GRV-076672 line 4 (title cites field_mul.h L118 instead of p521/src/curves/secp521r1_field_mul.h); no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098261"
lease: "LSE-150798"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-076672 line 4 (title) cites field_mul.h L118, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 no file named field_mul.h exists anywhere in rbitcoin-org/libsecp521r1; the actual pinned header containing c += t0 and t1 += (uint64_t)(c >> 58) at line 118 is p521/src/curves/secp521r1_field_mul.h."
assumptions:
  - "Read-only file-list and source inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-076672.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, git ls-files matches zero files named field_mul.h; line 118 (c += t0; t0 = (uint64_t)c & M; t1 += (uint64_t)(c >> 58);) lives in p521/src/curves/secp521r1_field_mul.h (blob 4a66ff6175dba981248e69ecb83a2524588b5e70). Inline note on TASK-098261: in p521/src/curves/p521_exhaustive_groups.h:8-60, EXHAUSTIVE_TEST_ORDER == 7, 17, 61 only selects compile-time test-curve limb constants; constant-time multipliers p521_ecmult_const and p521_ecmult_gen run fixed-iteration loops without secret-dependent early exits."
prior_art: "GRV-076672 audited the 9x58 p521_fe_mul_inner carry fold at line 118 on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 by documenting GRV-076672 line 4's nonexistent field_mul.h filename. Checked merged findings, GitHub PR search for GRV-076672 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "116-119"
    symbol: "p521_fe_mul_inner"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L116-L119"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-076672"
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
  - title: "Verify 9x58 squaring carry c >> 58 bound at p521/src/curves/secp521r1_field_mul.h:118"
    question: "Does the 9x58 p521_fe_sqr_inner fold at p521/src/curves/secp521r1_field_mul.h:150-153 satisfy the same c >> 58 <= 4096 carry bound verified for p521_fe_mul_inner at line 118?"
    why: "Checks whether the squaring path shares the exact carry headroom established for multiplication under the real secp521r1_field_mul.h path."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521/tools/gen_curve.py reproduces p521/src/curves/secp521r1_field_mul.h without drift"
    question: "Does running p521/tools/gen_curve.py reproduce p521/src/curves/secp521r1_field_mul.h (blob 4a66ff61) byte-for-byte including the line 118 fold?"
    why: "Confirms that the generated field multiplication header has no manual edits relative to its generator script."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Line 4 (the `title` field) of an archived carry-bound audit states that `c += t0` and `t1 += (c >> 58)` at `field_mul.h L118` are strictly overflow-free.

## The issue

At the pinned commit, no file named `field_mul.h` exists anywhere in `rbitcoin-org/libsecp521r1` (zero matches). Line 118 (`c += t0; t0 = (uint64_t)c & M; t1 += (uint64_t)(c >> 58);`) actually resides in `p521/src/curves/secp521r1_field_mul.h`.

## Does it matter

Citing a nonexistent header filename in a record title breaks direct file lookup and automated path indexing. The underlying C arithmetic is unaffected.

## What would fix it

Update line 4 (`title`) of the archived record to cite `secp521r1_field_mul.h L118` (or `p521/src/curves/secp521r1_field_mul.h L118`) instead of `field_mul.h L118`.

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` inspection (`5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/curves/secp521r1_field_mul.h` blob `4a66ff6175dba981248e69ecb83a2524588b5e70`):**
   - Repository file search for `field_mul.h` returns 0 matches; the sole matching header is `p521/src/curves/secp521r1_field_mul.h`.
   - `p521/src/curves/secp521r1_field_mul.h` L118: `c += t0; t0 = (uint64_t)c & M; t1 += (uint64_t)(c >> 58);`.
   - `graveyard/GRV-076672.md` L4: `title: "Null result: c += t0 and t1 += (c >> 58) at field_mul.h L118 are strictly overflow-free with c >> 58 <= 4096"`.
2. **Inline answer to `TASK-098261`:** In `p521/src/curves/p521_exhaustive_groups.h:8-60`, `EXHAUSTIVE_TEST_ORDER == 7, 17, 61` only selects compile-time curve limb macros; constant-time scalar multipliers (`p521_ecmult_const` and `p521_ecmult_gen`) run fixed-iteration loops without secret-dependent early exits.
