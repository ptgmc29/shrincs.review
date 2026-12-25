---
id: "FND-138862"
type: "finding"
finding_type: "discrepancy"
title: "Archived caller inventory cites p521_ge_set_gej_zinv at group_impl.h:169"
summary: "An archived libsecp521r1 caller inventory states p521_ge_set_gej_zinv is called at group_impl.h:169 inside p521_ge_set_all_gej. At commit 5576d1da, p521/src/group_impl.h line 169 is the loop header 'for (i = 0; i < len; i++)', while p521_ge_set_gej_zinv(&r[i], &a[i], &r[i].x) is line 170."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective -1 line-number error in archived record GRV-083963 line 137 (citing group_impl.h:169 instead of line 170 for the p521_ge_set_gej_zinv call); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099517"
lease: "LSE-155571"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-083963 line 137 states 'p521_ge_set_gej_zinv is called at group_impl.h:169 (in the non-var p521_ge_set_all_gej)', whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 p521/src/group_impl.h line 169 is 'for (i = 0; i < len; i++) {' and the call 'p521_ge_set_gej_zinv(&r[i], &a[i], &r[i].x);' is on line 170."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-083963.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) has L169 '    for (i = 0; i < len; i++) {' and L170 '        p521_ge_set_gej_zinv(&r[i], &a[i], &r[i].x);', contradicting GRV-083963 L137 ('group_impl.h:169'). Inline answer to TASK-099517: no, in p521/src/field_21x25_impl.h:243-247 (blob 0ba766e7357c1d18aebd5e841677ca7de5f9924e), r->n[i] *= f cannot overflow uint32_t because wrapper p521_fe_mul_int_unchecked (p521/src/field_impl.h:234-242, blob 9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46) enforces a in [0, 32] (L236) and a * r->magnitude <= 32 (L237), bounding each product limb by 2 * 32 * (2^25 - 1) = 2^31 - 64 < 2^32."
prior_art: "GRV-083963 inventoried callers of p521_ge_set_gej_zinv on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 by documenting GRV-083963 line 137 citing group_impl.h:169 instead of line 170. Checked merged findings, GitHub PR search for GRV-083963 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "169-172"
    symbol: "p521_ge_impl_set_all_gej"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L169-L172"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "243-247"
    symbol: "p521_fe_impl_mul_int_unchecked"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L243-L247"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-083963"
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
  - title: "Does p521_fe_mul_int_unchecked L234-243 enforce r->magnitude * a <= 32 via VERIFY_CHECK?"
    question: "In p521/src/field_impl.h lines 234-243, does p521_fe_mul_int_unchecked guard a in [0, 32] and r->magnitude * a <= 32 so 21x25 r->n[i] *= f stays <= 2^31 - 64?"
    why: "Confirms the exact wrapper checks preventing uint32_t overflow in 21x25 scalar limb multiplication."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_ge_impl_set_all_gej L168-172 convert all len points via p521_ge_set_gej_zinv at L170?"
    question: "In p521/src/group_impl.h lines 163-173, after unwinding inverse z values into r[i].x, does the loop at L169-171 invoke p521_ge_set_gej_zinv(&r[i], &a[i], &r[i].x) at L170 for all len entries?"
    why: "Verifies the exact conversion loop and line number in p521_ge_impl_set_all_gej."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived caller inventory states that "`p521_ge_set_gej_zinv` is called at `group_impl.h:169` (in the non-var `p521_ge_set_all_gej`, which has no production caller)."

## The issue

In `p521/src/group_impl.h` at the pinned commit, line 169 is the loop header `for (i = 0; i < len; i++) {`, not the `p521_ge_set_gej_zinv` call. The actual call `p521_ge_set_gej_zinv(&r[i], &a[i], &r[i].x);` is one line lower on line 170 (inside `p521_ge_impl_set_all_gej`, wrapped by `p521_ge_set_all_gej` at line 174).

## Does it matter

Impact is informational only. The caller inventory conclusion is unaffected, but citing line 169 instead of line 170 is off by one line.

## What would fix it

Update `group_impl.h:169` to `p521/src/group_impl.h:170`.

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-083963.md` line 137 (`p521_ge_set_gej_zinv is called at group_impl.h:169`).
2. Verified `p521/src/group_impl.h` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`) at commit `5576d1da62415864b2046e0e208ad63f89d95258`: L169 is `for (i = 0; i < len; i++) {` and L170 is `p521_ge_set_gej_zinv(&r[i], &a[i], &r[i].x);`.
3. Checked `git grep GRV-083963 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-083963` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
4. Inline answer to `TASK-099517`: No. In `p521/src/field_21x25_impl.h` lines 243–247 (blob `0ba766e7357c1d18aebd5e841677ca7de5f9924e`), `r->n[i] *= f` cannot overflow `uint32_t` because `p521_fe_mul_int_unchecked` (`p521/src/field_impl.h:234-242`, blob `9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46`) enforces `a in [0, 32]` (L236) and `a * r->magnitude <= 32` (L237), keeping every product limb `<= 2 * 32 * (2^25 - 1) = 2^31 - 64 < 2^32`.
