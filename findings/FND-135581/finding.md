---
id: "FND-135581"
type: "finding"
finding_type: "discrepancy"
title: "Archived magnitude-8 audit method cites nonexistent field_mul.h"
summary: "Line 35 (method) of an archived magnitude-8 audit cites field_mul.h L5-83, L89-155 and L265-335. At commit 5576d1da, no field_mul.h exists in rbitcoin-org/libsecp521r1; the file is p521/src/curves/secp521r1_field_mul.h, and L157-263 hold INT128_STRUCT mul."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-filename error in archived record GRV-073192 line 35 (method cites field_mul.h L5-83, L89-155 and L265-335 instead of p521/src/curves/secp521r1_field_mul.h, also omitting INT128_STRUCT p521_fe_mul_inner at L157-263); no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098262"
lease: "LSE-150808"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-073192 line 35 (method) cites field_mul.h L5-83, L89-155 and L265-335, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 no file named field_mul.h exists anywhere in rbitcoin-org/libsecp521r1; the actual header is p521/src/curves/secp521r1_field_mul.h, where L265-335 cover only INT128_STRUCT p521_fe_sqr_inner while INT128_STRUCT p521_fe_mul_inner occupies L157-263."
assumptions:
  - "Read-only file-list and source inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-073192.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, git ls-files matches zero files named field_mul.h; the generated inner loops live in p521/src/curves/secp521r1_field_mul.h (blob 4a66ff6175dba981248e69ecb83a2524588b5e70), with INT64 at L5-83, INT128_NATIVE at L89-155, INT128_STRUCT p521_fe_mul_inner at L157-263, and INT128_STRUCT p521_fe_sqr_inner at L265-335. Inline note on TASK-098262: p521_ecmult_gen in p521/src/ecmult_gen_impl.h scans all 16 entries of ctx->prec[j][i] using constant-time p521_ge_storage_cmov with scalar blinding, avoiding secret-dependent memory indexing even for exhaustive groups built from GX_LIMBS/GY_LIMBS."
prior_art: "GRV-073192 audited magnitude-8 p521_fe_sqr and p521_fe_mul overflow bounds on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 by documenting GRV-073192 line 35's nonexistent field_mul.h filename and omitted INT128_STRUCT mul range. Checked merged findings, GitHub PR search for GRV-073192 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "156-266"
    symbol: "p521_fe_mul_inner"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L156-L266"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-073192"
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
  - title: "Verify 9x58 INT128_STRUCT p521_fe_mul_inner column bounds at secp521r1_field_mul.h lines 157-263"
    question: "Check whether the SECP256K1_INT128_STRUCT implementation of p521_fe_mul_inner at p521/src/curves/secp521r1_field_mul.h:157-263 stays within u128 bounds at magnitude 8 without intermediate carry overflow."
    why: "Covers the INT128_STRUCT multiplication range omitted from line 35 under the real secp521r1_field_mul.h path."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify gen_curve.py check_bounds covers both 9x58 INT128_NATIVE and INT128_STRUCT limb folding"
    question: "Check whether check_bounds() in p521/tools/gen_curve.py lines 40-96 models the exact fold sequence used in both INT128_NATIVE and INT128_STRUCT branches of p521/src/curves/secp521r1_field_mul.h."
    why: "Confirms that gen_curve.py bound checks match both 9x58 code-generation branches."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Lines 35-36 (inside the `method` field) of an archived magnitude-8 overflow audit state that it inspected the generated inner loops at `field_mul.h L5-83, L89-155 and L265-335`.

## The issue

At the pinned commit, no file named `field_mul.h` exists anywhere in `rbitcoin-org/libsecp521r1` (zero matches). The generated header is `p521/src/curves/secp521r1_field_mul.h`, and in its `SECP256K1_INT128_STRUCT` branch lines `265-335` cover only `p521_fe_sqr_inner` while `p521_fe_mul_inner` spans lines `157-263`.

## Does it matter

Citing a nonexistent filename in the audit method breaks file lookup and leaves the `INT128_STRUCT` multiplication loop range (`L157-263`) unreferenced. The underlying C code is unaffected.

## What would fix it

Update lines 35-36 of the archived record to cite `p521/src/curves/secp521r1_field_mul.h L5-83, L89-155, L157-263, and L265-335`.

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` inspection (`5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/curves/secp521r1_field_mul.h` blob `4a66ff6175dba981248e69ecb83a2524588b5e70`):**
   - Repository file search for `field_mul.h` returns 0 matches; the actual header is `p521/src/curves/secp521r1_field_mul.h`.
   - `p521/src/curves/secp521r1_field_mul.h` layout: `INT64` L5-83; `INT128_NATIVE` L89-155; `INT128_STRUCT` `p521_fe_mul_inner` L157-263; `INT128_STRUCT` `p521_fe_sqr_inner` L265-335.
   - `graveyard/GRV-073192.md` L35-36: `the generated inner loops at field_mul.h L5-83, L89-155 and L265-335`.
2. **Inline answer to `TASK-098262`:** `p521_ecmult_gen` in `p521/src/ecmult_gen_impl.h` scans all 16 table slots with constant-time `p521_ge_storage_cmov` and blinds the scalar, avoiding secret memory indexing even for exhaustive test groups built from `GX_LIMBS`/`GY_LIMBS`.
