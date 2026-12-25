---
id: "FND-138581"
type: "finding"
finding_type: "discrepancy"
title: "Archived group audit invents nonexistent affine cap P521_GE_Z_MAGNITUDE_MAX"
summary: "An archived P-521 group audit labels p521/src/group.h:34-38 as 'P521_GE_X/Y/Z and P521_GEJ_X/Y/Z_MAGNITUDE_MAX caps (4, 3, 1 and 4, 4, 1)'. At commit 5576d1da, affine p521_ge has no z field, P521_GE_Z_MAGNITUDE_MAX does not exist, and L34-38 defines only 5 macros (4, 3 and 4, 4, 1)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective factual error in archived record GRV-082232 line 43 inventing a nonexistent affine Z magnitude macro P521_GE_Z_MAGNITUDE_MAX (value 1) for p521/src/group.h:34-38; no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099409"
lease: "LSE-155293"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-082232 line 43 describes p521/src/group.h lines 34-38 as 'P521_GE_X/Y/Z and P521_GEJ_X/Y/Z_MAGNITUDE_MAX caps (4, 3, 1 and 4, 4, 1)', whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 affine p521_ge (group.h:13-17) has no z coordinate, P521_GE_Z_MAGNITUDE_MAX does not exist anywhere in the repo, and lines 34-38 define only five macros: P521_GE_X_MAGNITUDE_MAX (4), P521_GE_Y_MAGNITUDE_MAX (3), and P521_GEJ_X/Y/Z_MAGNITUDE_MAX (4, 4, 1)."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-082232.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/group.h (blob ea63f532c92c0a352832d950a1f1f738dd79a781) defines affine p521_ge with only x, y, and infinity (L13-17, no z member), and L34-38 defines only 5 macros (P521_GE_X_MAGNITUDE_MAX=4, P521_GE_Y_MAGNITUDE_MAX=3, P521_GEJ_X_MAGNITUDE_MAX=4, P521_GEJ_Y_MAGNITUDE_MAX=4, P521_GEJ_Z_MAGNITUDE_MAX=1); git grep P521_GE_Z returns 0 matches, contradicting GRV-082232 L43. Inline answer to TASK-099409: yes, in p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04), when n == 0 and inp_g_sc == NULL, p521_ecmult_multi_var takes L665 (n <= 1) into p521_ecmult_multi_simple_var (L494-522), which sets g_sc = NULL (L497), sets acc to infinity (L499), runs 0 loop iterations (L501), skips L516, writes *r = acc (L520), and returns 1 (L521)."
prior_art: "GRV-082232 audited magnitude caps across p521_ge_set_gej on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-130272 by documenting GRV-082232 line 43 inventing nonexistent affine Z cap P521_GE_Z_MAGNITUDE_MAX (1). Checked merged findings, GitHub PR search for GRV-082232 (0 open/merged discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group.h"
    blob: "ea63f532c92c0a352832d950a1f1f738dd79a781"
    lines: "13-38"
    symbol: "p521_ge and P521_GE/GEJ magnitude macros"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group.h#L13-L38"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "494-522"
    symbol: "p521_ecmult_multi_simple_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L494-L522"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-082232"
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
  - title: "Does p521_ecmult_multi_simple_var L497-518 fold inp_g_sc into first active point or run separately?"
    question: "In p521/src/ecmult_impl.h lines 497-521, when n == 0 and inp_g_sc is non-NULL and nonzero, does line 516-518 compute acc = inp_g_sc * G while n == 0 and inp_g_sc == NULL returns infinity?"
    why: "Confirms both generator-only and empty-input edge cases of p521_ecmult_multi_simple_var."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_ge_verify at group_impl.h L34-40 verify only x (<=4) and y (<=3) magnitudes on affine points?"
    question: "In p521/src/group_impl.h lines 34-40 and p521/src/group.h lines 13-17 and 34-35, does affine p521_ge omit a z field and check only P521_GE_X_MAGNITUDE_MAX (4) and P521_GE_Y_MAGNITUDE_MAX (3)?"
    why: "Verifies the exact affine coordinate invariant checked by p521_ge_verify."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived P-521 group-conversion audit labels its pin to `p521/src/group.h` lines 34–38 as "`P521_GE_X/Y/Z` and `P521_GEJ_X/Y/Z_MAGNITUDE_MAX` caps (4, 3, 1 and 4, 4, 1)."

## The issue

Affine point struct `p521_ge` (`p521/src/group.h:13-17`) has only `x`, `y`, and `infinity`—there is no `z` coordinate on an affine point, and no `P521_GE_Z_MAGNITUDE_MAX` macro exists anywhere in the pinned repository. Lines 34–38 of `p521/src/group.h` define only five macros, not six:
- Affine (`p521_ge`): `P521_GE_X_MAGNITUDE_MAX` = 4 (line 34) and `P521_GE_Y_MAGNITUDE_MAX` = 3 (line 35).
- Jacobian (`p521_gej`): `P521_GEJ_X_MAGNITUDE_MAX` = 4 (line 36), `P521_GEJ_Y_MAGNITUDE_MAX` = 4 (line 37), and `P521_GEJ_Z_MAGNITUDE_MAX` = 1 (line 38).

## Does it matter

Impact is informational only. The actual group verification bounds are unaffected, but stating a third affine cap (`P521_GE_Z_MAGNITUDE_MAX = 1`) misstates both the macro list at `p521/src/group.h:34-38` and the fields of `p521_ge`.

## What would fix it

Change the pin description from `P521_GE_X/Y/Z and P521_GEJ_X/Y/Z_MAGNITUDE_MAX caps (4, 3, 1 and 4, 4, 1)` to `P521_GE_X/Y and P521_GEJ_X/Y/Z_MAGNITUDE_MAX caps (4, 3 and 4, 4, 1)`.

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-082232.md` line 43 (`symbol: "P521_GE_X/Y/Z and P521_GEJ_X/Y/Z_MAGNITUDE_MAX caps (4, 3, 1 and 4, 4, 1)"`).
2. Verified `p521/src/group.h` (blob `ea63f532c92c0a352832d950a1f1f738dd79a781`) at commit `5576d1da62415864b2046e0e208ad63f89d95258`: L13–17 defines `p521_ge` with `{ p521_fe x; p521_fe y; int infinity; }` (no `z`), and L34–38 defines only 5 macros (`P521_GE_X/Y` = 4, 3 and `P521_GEJ_X/Y/Z` = 4, 4, 1).
3. Ran `git grep P521_GE_Z` on the pinned repo: 0 matches.
4. Checked `git grep GRV-082232 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-082232` (zero open or merged discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
5. Inline answer to `TASK-099409`: Yes. In `p521/src/ecmult_impl.h` (blob `013586ad1456fa80b01f699955f872480ee61c04`), when `n == 0` and `inp_g_sc == NULL`, `p521_ecmult_multi_var` enters `p521_ecmult_multi_simple_var` at L665–666, which sets `g_sc = NULL` (L497), sets `acc` to infinity (L499), runs zero loop iterations (L501), skips `if (g_sc != NULL)` (L516), assigns `*r = acc` (L520), and returns `1` (L521).
