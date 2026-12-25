---
id: "FND-137837"
type: "finding"
finding_type: "discrepancy"
title: "Archived comb-offset audit states COMB_BITS=525 and k_off=2*diff instead of 528"
summary: "An archived generator/const audit states COMB_BITS=525, diff=(2^525-1)/2 via 524 doublings, and claims ecmult_const k_off=2^525-1 matches 2*diff. At commit 5576d1da, default COMB_BITS is 11*6*8=528, diff=(2^528-1)/2 uses 527 doublings, and k_off=2^525-1 != 2*diff=2^528-1."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: objective constant and arithmetic misstatements in archived record GRV-071792 lines 6 and 29-30 (COMB_BITS=525 and k_off=2*diff vs actual COMB_BITS=528 and P521_CONST_BITS=525); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099127"
lease: "LSE-154037"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-071792 lines 6 and 29-30 state COMB_BITS=525, diff=(2^525-1)/2 via 524 doublings in p521_ecmult_gen_scalar_diff, and that p521_ecmult_const's k_off=2^525-1 matches diff*2, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 p521/src/precomputed_ecmult_gen.h:29-39 defines default COMB_BITS=11*6*8=528, p521_ecmult_gen_scalar_diff (ecmult_gen_impl.h:34-45) runs 527 doublings for diff=(2^528-1)/2, and ecmult_const_impl.h:34-38 defines P521_CONST_BITS=105*5=525 so k_off=2^525-1 does not equal 2*diff=2^528-1."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-071792.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/precomputed_ecmult_gen.h:29-39 (blob 11994fbe8a6c6aaf3ad96d3bd1933de944f7db44) defines COMB_BLOCKS=11, COMB_TEETH=6, COMB_SPACING=8, and COMB_BITS=528; p521/src/ecmult_gen_impl.h:34-45 (blob 4aff7f1cfacda0895129a00726ce293943824a68) loops i < COMB_BITS-1 (527 doublings) to compute diff=(2^528-1)/2; p521/src/ecmult_const_impl.h:34-38 (blob 9873ecf5e63834a4207bb501beac3e371c8aac2c) defines P521_CONST_BITS=105*5=525, contradicting GRV-071792 L6 and L29-30. Inline answer to TASK-099127: yes, in p521/tools/verify_safegcd_bound.py:133,146-147 (blob 314f1ed124e9ed2fd16ec68c6d66b9140badcbf4), M_m52_a=(inv_a2/2, inv_a2/16, 0, inv_a2/2) and M_m52_b=(inv_a2/2, -inv_a2/16, 0, inv_a2/2) carry exact Fraction inv_a2=alpha^-2 matching the L133 H_delta scaling ratio across the delta=-5/2 to -3/2 step."
prior_art: "GRV-071792 audited generator/const boundary cancellation on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-130272 by documenting GRV-071792 misstating default COMB_BITS as 525, doubling count as 524, and equating k_off with 2*diff. Checked merged findings, GitHub PR search for GRV-071792 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult_gen.h"
    blob: "11994fbe8a6c6aaf3ad96d3bd1933de944f7db44"
    lines: "29-41"
    symbol: "COMB_BITS"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult_gen.h#L29-L41"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "33-45"
    symbol: "p521_ecmult_gen_scalar_diff"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L33-L45"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "34-39"
    symbol: "P521_CONST_BITS"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L34-L39"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-071792"
  - type: "cites"
    target: "FND-130272"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Does verify_safegcd_bound.py convex_hull preserve exact Fraction collinearity filtering?"
    question: "In p521/tools/verify_safegcd_bound.py lines 46-67, does the monotone-chain convex_hull implementation using cross <= 0 discard interior collinear boundary points cleanly without dropping any extreme vertex?"
    why: "Confirms exact rational convex-hull vertex minimality used in the fixed-point loop."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_ecmult_gen_scalar_diff match Python (2^528-1)*inv(2) mod n for default COMB_BITS=528?"
    question: "In p521/src/ecmult_gen_impl.h lines 33-45 with default COMB_BITS=528 from p521/src/precomputed_ecmult_gen.h:39, does 527 doublings of 1 plus (-1/2) mod n equal (2^528 - 1) * 2^-1 mod n identically?"
    why: "Independently verifies the corrected 528-bit comb scalar-offset identity mod n."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived generator and constant-time scalar multiplication audit states in its summary and analysis that `COMB_BITS=525`, that `p521_ecmult_gen_scalar_diff` computes `diff = (2^525 - 1) / 2 = 2^524 - 1/2` via 524 doublings, and that the constant-time multiplier offset `k_off = 2^525 - 1` matches `diff * 2`.

## The issue

The archived note conflates the 525-bit width of `p521_ecmult_const` with the 528-bit width of `p521_ecmult_gen`. At the pinned commit, `p521/src/precomputed_ecmult_gen.h` lines 29–40 set default `COMB_BLOCKS = 11`, `COMB_TEETH = 6`, `COMB_SPACING = 8`, and `COMB_BITS = 11 * 6 * 8 = 528` (not 525). Consequently, `p521_ecmult_gen_scalar_diff` (`p521/src/ecmult_gen_impl.h` lines 33–45) executes `COMB_BITS - 1 = 527` doublings (not 524) to compute `diff = (2^528 - 1) / 2 = 2^527 - 1/2 (mod n)`. Meanwhile, `p521/src/ecmult_const_impl.h` lines 34–38 define `P521_CONST_GROUP_SIZE = 5`, `P521_CONST_GROUPS = 105`, and `P521_CONST_BITS = 525`, so `k_off = 2^525 - 1` does not equal `2 * diff = 2^528 - 1 (mod n)`.

## Does it matter

Impact is informational only. Each routine uses its own self-consistent bit width (528 for the generator comb, 525 for constant-time variable-base multiplication), so algebraic cancellation holds in both paths, but the archived summary records the wrong comb bit width, wrong loop iteration count, and a false equality between the two offsets.

## What would fix it

Update the generator comb parameters in the archived summary and analysis to `COMB_BITS = 528`, `527` doublings, and `diff = (2^528 - 1) / 2 = 2^527 - 1/2`, and remove the claim that `k_off = 2^525 - 1` equals `diff * 2`.

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-071792.md` lines 6 (`COMB_BITS=525: signed comb value = d-diff with diff=(2^525-1)/2=2^524-1/2`) and 29–30 (`gen diff=(2^525-1)/2 (line 34-45: double 524 + add -1/2); ... const k_off loop 525 doublings -1 = 2^525-1; matches diff*2`).
2. Verified `p521/src/precomputed_ecmult_gen.h` lines 29–40 at commit `5576d1da62415864b2046e0e208ad63f89d95258` (blob `11994fbe8a6c6aaf3ad96d3bd1933de944f7db44`): `COMB_BLOCKS = 11`, `COMB_TEETH = 6`, `COMB_SPACING = 8`, `COMB_BITS = 11 * 6 * 8 = 528`.
3. Verified `p521/src/ecmult_gen_impl.h` lines 33–45 (blob `4aff7f1cfacda0895129a00726ce293943824a68`): `for (i = 0; i < COMB_BITS - 1; ++i)` performs 527 doublings for `(2^528 - 1) / 2 (mod n)`.
4. Verified `p521/src/ecmult_const_impl.h` lines 34–38 (blob `9873ecf5e63834a4207bb501beac3e371c8aac2c`): `P521_CONST_GROUP_SIZE = 5`, `P521_CONST_GROUPS = 105`, `P521_CONST_BITS = 525`.
5. Checked `git grep GRV-071792 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-071792` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
6. Inline answer to `TASK-099127`: Yes. In `p521/tools/verify_safegcd_bound.py` lines 133 and 146–147 (blob `314f1ed124e9ed2fd16ec68c6d66b9140badcbf4`), `H_delta` scales as `alpha^(delta - 3/2)` for `delta <= -3/2`, so the step from `delta = -5/2` to `delta + 1 = -3/2` with contraction factor `alpha` carries `alpha^((-5/2 - 3/2) - (-3/2 - 3/2)) / alpha = alpha^-2 = inv_a2`, matching exact `Fraction` entries `M_m52_a = (inv_a2 / 2, inv_a2 / 16, Fraction(0), inv_a2 / 2)` and `M_m52_b = (inv_a2 / 2, -inv_a2 / 16, Fraction(0), inv_a2 / 2)`.
