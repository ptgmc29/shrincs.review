---
id: "FND-133471"
type: "finding"
title: "Co-Z doubling review cites nonexistent path p521/src/secp521r1_field_mul.h"
summary: "An archived libsecp521r1 review of p521_coz_dblu_ge cites p521/src/secp521r1_field_mul.h at line 75, but no file exists at that path in the repository; the generated field multiplication header lives at p521/src/curves/secp521r1_field_mul.h."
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
task: "TASK-109353"
lease: "LSE-148314"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-082880 line 75 cites nonexistent path p521/src/secp521r1_field_mul.h (no file exists there in rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258); the actual path is p521/src/curves/secp521r1_field_mul.h."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "GRV-082880"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "1-20"
    symbol: "p521_fe_mul_inner"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L1-L20"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/tools/verify_safegcd_bound.py"
    blob: "314f1ed124e9ed2fd16ec68c6d66b9140badcbf4"
    lines: "4-18"
    symbol: "verify_safegcd_bound.py"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/tools/verify_safegcd_bound.py#L4-L18"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/doc/safegcd_p521.md"
    blob: "175cbd880d20c29d753d9c7a4c4cbc34a64b5f4e"
    lines: "120-146"
    symbol: "Theorems 4-7"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/doc/safegcd_p521.md#L120-L146"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-082880"
    note: "Archived null-result record citing nonexistent path p521/src/secp521r1_field_mul.h at line 75."
  - type: "cites"
    target: "FND-107468"
    note: "Prior finding on COD-ext-libsecp521r1-field-safegcd; this record reports nonexistent p521/src/secp521r1_field_mul.h in GRV-082880 and confirms verify_safegcd_bound.py satisfies Theorems 1-5 finite obligations."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "File-tree check of rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258 confirms p521/src/secp521r1_field_mul.h does not exist, contradicting GRV-082880 line 75; the actual header is p521/src/curves/secp521r1_field_mul.h (blob 4a66ff6175dba981248e69ecb83a2524588b5e70). On the task question, verify_safegcd_bound.py machine-checks the exact rational preconditions 2*alpha > 1 (Theorem 5), 2*alpha^2 >= 1 (Theorem 4), the convex-hull inclusions for Theorems 1-2, and input domain scaling for Theorems 6-7, satisfying all finite assumptions of Theorems 1-5 in safegcd_p521.md."
prior_art: "Checked upstream/main findings (including FND-107468), open/merged PRs, and MCP duplicate_check; no prior finding reports GRV-082880's nonexistent p521/src/secp521r1_field_mul.h path citation."
severity_argument: "Informational record discrepancy: both verify_safegcd_bound.py and p521/src/curves/secp521r1_field_mul.h have no defect here; the issue is solely omitting the curves/ directory in the path cited at GRV-082880 line 75."
evidence_receipts:
  - claim: "p521/src/secp521r1_field_mul.h does not exist; the actual file is p521/src/curves/secp521r1_field_mul.h."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "verify_safegcd_bound.py checks 2*alpha > 1, 2*alpha^2 >= 1, and all finite hull-inclusion obligations matching Theorems 1-5 in safegcd_p521.md."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of verify_safegcd_bound.py and safegcd_p521.md."
follow_ups:
  - title: "Verify verify_safegcd_bound.py checks every extreme vertex of P_pos and P_neg under all M_* maps"
    question: "In p521/tools/verify_safegcd_bound.py lines 160-290, confirm that the polygon-inclusion predicate checks every vertex of P_pos and P_neg against every half-plane of the target polygon without missing degenerate collinear edges."
    why: "Validates the exact computational geometry check underlying Theorems 1-2."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_coz_dblu_ge output magnitudes match P521_FE_VERIFY limits in ecmult_impl.h"
    question: "In p521/src/ecmult_impl.h lines 262-296, confirm that every output coordinate of p521_coz_dblu_ge satisfies downstream magnitude bounds for both 9x58 and 21x25 builds."
    why: "Extends GRV-082880's t1 magnitude check to all output coordinates of Co-Z doubling."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` review titled "Null result: p521_coz_dblu_ge L286/L291 subtrahends have mag 1; t1 has mag 3 (<= 8) safe for fe_mul", line 75 states that the audit inspected "both `9x58`/`21x25` multiplication kernels in `p521/src/secp521r1_field_mul.h`".

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library or the SHRINCS scheme. No file exists at `p521/src/secp521r1_field_mul.h` in `rbitcoin-org/libsecp521r1`; the generated multiplication header is located at `p521/src/curves/secp521r1_field_mul.h`.

## Does it matter

Impact is informational only. Both `p521/src/curves/secp521r1_field_mul.h` and the finite proof obligations in `verify_safegcd_bound.py` are sound with no library defect, but omitting the `curves/` directory breaks path-based lookups on the archived review.

## What would fix it

Replace `p521/src/secp521r1_field_mul.h` at line 75 of the archived review with `p521/src/curves/secp521r1_field_mul.h`.

## Words I introduce

None.

## Detailed verification

### 1. Nonexistent path in `GRV-082880`

1. `graveyard/GRV-082880.md` line 75 reads: `...and both 9x58/21x25 multiplication kernels in p521/src/secp521r1_field_mul.h at...`
2. File-tree check at `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`:
   - `p521/src/secp521r1_field_mul.h`: does not exist (`os.path.exists == False`).
   - `p521/src/curves/secp521r1_field_mul.h` (`blob 4a66ff6175dba981248e69ecb83a2524588b5e70`): exists and holds both the 21x25 (`INT64`) and 9x58 (`INT128`) multiplication kernels.

### 2. Task question verification (`TASK-109353`)

In `p521/tools/verify_safegcd_bound.py` (`blob 314f1ed124e9ed2fd16ec68c6d66b9140badcbf4`, lines 4-18 and 121-158) cross-checked against `p521/doc/safegcd_p521.md:120-146` (`blob 175cbd880d20c29d753d9c7a4c4cbc34a64b5f4e`), the script uses exact Python `int` and `Fraction` arithmetic (zero floating-point) to verify every finite assumption of Theorems 1-5: `2 * alpha > 1` (Theorem 5), `2 * alpha^2 >= 1` (Theorem 4 negative-delta), exact hull inclusions under all transition matrices `M_pos_d`, `M_neg_a/b`, `M_32_d`, `M_m32_a/b`, `M_m52_a/b` (Theorems 1-2), and the symbolic `Hd` identity spot-checks for negative `delta`, connecting cleanly to the algebraic induction in Theorems 3-5.
