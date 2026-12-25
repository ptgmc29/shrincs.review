---
id: "FND-131265"
type: "finding"
finding_type: "discrepancy"
title: "Archived ecmult note cites past-EOF ecmult_impl.h:670-725 and nonexistent max_points"
summary: "An archived null-result note cites p521_ecmult_multi_var at ecmult_impl.h:670-725 and asks about variable max_points (line 54). At commit 5576d1da, ecmult_impl.h ends at line 695 (30 lines past EOF), p521_ecmult_multi_var starts at line 661, and the variable is max_chunk."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective 30-line past-EOF range citation (L670-725 on a 695-line file) combined with nonexistent identifier max_points at line 54 of archived review record GRV-081002; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-088614"
lease: "LSE-146104"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-081002 line 54 cites p521_ecmult_multi_var (ecmult_impl.h:670-725) and variable max_points, but in pinned rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (blob 013586ad1456fa80b01f699955f872480ee61c04), p521/src/ecmult_impl.h has only 695 lines (30 lines shorter than 725), p521_ecmult_multi_var spans lines 661-693, and no variable named max_points exists (0 matches; the local variable is max_chunk at lines 662, 669-670)."
assumptions:
  - "Static symbol search and line-count inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-081002.md; no upstream C code was compiled or executed."
evidence: "p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04) has exactly 695 lines; p521_ecmult_multi_var is defined at lines 661-693 and assigns size_t max_chunk = p521_strauss_max_points(...) at line 669, checking if (max_chunk < 2) at line 670; git grep -w max_points returns 0 matches across p521/src/. Answering TASK-088614: yes, p521_gej_set_ge (p521/src/group_impl.h:390-400, blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) sets r->infinity = a->infinity (0 for finite affine points), copies x and y, and calls p521_fe_set_int(&r->z, 1) at line 394, leaving r->z = 1 and r->infinity = 0 cleanly prior to p521_gej_rescale."
prior_art: "GRV-081002 audited multi-scalar scratch space on COD-ext-libsecp521r1-scalar-group-ecmult; differs from prior accepted finding FND-106430 on COD-ext-libsecp521r1-scalar-group-ecmult by refuting GRV-081002 line 54's past-EOF range and nonexistent max_points and answering TASK-088614. Checked merged findings, GitHub PR search for GRV-081002 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-081002"
    note: "Refutes past-EOF ecmult_impl.h:670-725 and nonexistent max_points at GRV-081002 line 54."
  - type: "cites"
    target: "FND-106430"
    note: "Prior accepted finding on COD-ext-libsecp521r1-scalar-group-ecmult; this finding addresses an unrelated discrepancy in GRV-081002."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "661-695"
    symbol: "p521_ecmult_multi_var and EOF at line 695"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "390-400"
    symbol: "p521_gej_impl_set_ge and p521_gej_set_ge"
follow_ups:
  - title: "Audit p521_ecmult_multi_var max_chunk < 2 fallback to p521_ecmult_multi_simple_var"
    question: "In p521/src/ecmult_impl.h:661-672, when p521_strauss_max_points returns 0 or 1, does max_chunk < 2 cleanly delegate to p521_ecmult_multi_simple_var without invoking p521_ecmult_strauss_batch?"
    why: "Directs multi-scalar fallback verification to the actual line range 661-672 and variable max_chunk."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Audit p521_gej_set_ge infinity propagation prior to p521_gej_rescale"
    question: "In p521/src/group_impl.h:390-400, when p521_gej_set_ge copies an affine point with a->infinity == 1, does p521_gej_rescale preserve infinity without dividing by zero?"
    why: "Covers the infinity edge case alongside finite affine inputs to p521_gej_set_ge."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

In an archived review note on multi-scalar multiplication in `rbitcoin-org/libsecp521r1`, line 54 asks: "In `p521_ecmult_multi_var` (`ecmult_impl.h:670-725`), does `max_points == 0` fall back to non-batched accumulation without calling `p521_ecmult_strauss_batch` with `chunk == 0`?"

## The issue

This discrepancy concerns a 30-line past-EOF range and nonexistent local variable name in the archived review note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. At commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/ecmult_impl.h` ends at **line 695** (so lines 696-725 do not exist), `p521_ecmult_multi_var` actually begins at line **661** (lines 661-693), and no identifier `max_points` exists anywhere in `p521/src/` (`0` matches). The actual variable is `max_chunk`, assigned from `p521_strauss_max_points(...)` at line 669 and checked via `if (max_chunk < 2)` at line 670.

## Does it matter

Automated line-range and symbol resolvers targeting `ecmult_impl.h:670-725` and `max_points` fail because lines 696-725 are past EOF and `max_points` does not exist, obscuring the actual fallback guard `max_chunk < 2` at line 670. The C code itself is unaffected.

## What would fix it

Update line 54 of the archived review note to cite `ecmult_impl.h:661-693` and replace `max_points == 0` with `max_chunk < 2`.

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-081002.md` line 54** states: `In p521_ecmult_multi_var (ecmult_impl.h:670-725), does max_points == 0 fall back to non-batched accumulation`.
- In `p521/src/ecmult_impl.h` (blob `013586ad1456fa80b01f699955f872480ee61c04`, **695 lines total**):
  - Line 661: `static int p521_ecmult_multi_var(...)`
  - Line 669-670: `max_chunk = p521_strauss_max_points(error_callback, scratch); if (max_chunk < 2) { ... }`
  - `git grep -w max_points p521/src/` returns **0 matches**.

## Task Answer (`TASK-088614`)

Yes. `p521_gej_set_ge` (`p521/src/group_impl.h:396-400`, blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`) delegates to `p521_gej_impl_set_ge` (lines 390-395), which sets `r->infinity = a->infinity` (`0` for any finite affine point), copies `r->x = a->x` and `r->y = a->y`, and initializes `r->z` via `p521_fe_set_int(&r->z, 1)` (magnitude 1, normalized 1), then checks `P521_GEJ_VERIFY(r)` at line 399. Thus `r->z = 1` and `r->infinity = 0` are cleanly initialized before `p521_gej_rescale`. No defect exists.
