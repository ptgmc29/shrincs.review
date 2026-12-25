---
id: "FND-138293"
type: "finding"
finding_type: "discrepancy"
title: "Archived ray-scale audit cites assert best is not None at blank line 119"
summary: "An archived SafeGCD ray-scale audit states in its body that the 'best is not None' assertion sits at line 119 of p521/tools/verify_safegcd_bound.py. At commit 5576d1da, line 119 is a blank line after max_ray_scale ends at line 118; 'assert best is not None' is at line 117."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective 2-line citation error pointing to blank line 119 in archived record GRV-082722 line 93 (verify_safegcd_bound.py:119 vs actual line 117); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099250"
lease: "LSE-154945"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-082722 line 93 states that 'the best is not None assertion at line 119 enforces' at least one positive denominator in p521/tools/verify_safegcd_bound.py, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 line 119 is blank, line 118 is 'return best', and 'assert best is not None' is at line 117."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-082722.md; no upstream code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/tools/verify_safegcd_bound.py (blob 314f1ed124e9ed2fd16ec68c6d66b9140badcbf4) has line 117 'assert best is not None', line 118 'return best', and line 119 blank (between max_ray_scale and verify_invariant_hull_proof), contradicting GRV-082722 line 93. Inline answer to TASK-099250: in p521/src/scalar_impl.h:537-544 (blob 8278df4baf268279963cdadd4825db7f699ccb2d), p521_scalar_cond_negate enforces VERIFY_CHECK(flag == 0 || flag == 1) (L539, does not normalize arbitrary nonzero flags for cmov), computes neg=p521_scalar_negate(r) (handling 0 -> 0 cleanly), selects via p521_scalar_cmov, clears neg, and returns 2*(flag==0)-1 (+1 when flag==0, -1 when flag!=0)."
prior_art: "GRV-082722 audited max_ray_scale boundary predicates on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 and scalar finding FND-130272 by documenting GRV-082722 line 93 citing blank verify_safegcd_bound.py:119 instead of line 117. Checked merged findings, GitHub PR search for GRV-082722 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/tools/verify_safegcd_bound.py"
    blob: "314f1ed124e9ed2fd16ec68c6d66b9140badcbf4"
    lines: "115-120"
    symbol: "max_ray_scale"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/tools/verify_safegcd_bound.py#L115-L120"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-082722"
  - type: "cites"
    target: "FND-107468"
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
  - title: "Does p521_scalar_cond_negate L537-544 avoid data-dependent branches and always clear neg?"
    question: "In p521/src/scalar_impl.h lines 537-544, does p521_scalar_cond_negate unconditionally compute neg, select via p521_scalar_cmov, wipe neg with p521_scalar_clear, and return +1 for flag==0 and -1 for flag==1?"
    why: "Confirms constant-time negation and temporary-scalar clearing in p521_scalar_cond_negate."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does verify_safegcd_bound.py max_ray_scale L103-118 assert origin strictly inside poly on every edge?"
    question: "In p521/tools/verify_safegcd_bound.py lines 103-118, does assert rhs > 0 at line 111 guarantee every edge separates the origin strictly so denom > 0 yields strictly positive ray scales?"
    why: "Confirms the origin-interiority invariant inside the corrected max_ray_scale range."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived SafeGCD ray-scale audit states in its conclusion that `p521/tools/verify_safegcd_bound.py` enforces at least one positive denominator via "the `best is not None` assertion at line 119."

## The issue

At the pinned commit, `max_ray_scale` ends on line 118 (`return best`), and line 119 is a blank line separating `max_ray_scale` from `verify_invariant_hull_proof` (line 121). The `assert best is not None` statement is on line 117.

## Does it matter

Impact is informational only. The assertion is present and enforces the documented precondition, but the archived record points two lines past it onto a blank line outside the function.

## What would fix it

Update the line citation in the archived conclusion from `line 119` to `line 117`.

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-082722.md` line 93 (`which the best is not None assertion at line 119 enforces`).
2. Verified `p521/tools/verify_safegcd_bound.py` lines 115–121 at commit `5576d1da62415864b2046e0e208ad63f89d95258` (blob `314f1ed124e9ed2fd16ec68c6d66b9140badcbf4`): line 117 is `assert best is not None`, line 118 is `return best`, and line 119 is blank.
3. Checked `git grep GRV-082722 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-082722` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
4. Inline answer to `TASK-099250`: In `p521/src/scalar_impl.h` lines 537–544 (blob `8278df4baf268279963cdadd4825db7f699ccb2d`), `p521_scalar_cond_negate` requires binary `flag` via `VERIFY_CHECK(flag == 0 || flag == 1)` (line 539), calls `p521_scalar_negate(&neg, r)` (which maps `0` to `0`), selects with `p521_scalar_cmov`, clears `neg`, and returns `2 * (flag == 0) - 1` (`+1` for `flag == 0`, `-1` for `flag == 1`).
