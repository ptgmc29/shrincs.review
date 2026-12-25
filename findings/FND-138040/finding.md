---
id: "FND-138040"
type: "finding"
finding_type: "discrepancy"
title: "Archived infinity audit cites blank group_impl.h:564 and wrong r->z formula"
summary: "Follow-up 0 in an archived infinity-flag audit states that variable-time adds set r->z = a->z * h at group_impl.h L564, L667, and L726. At commit 5576d1da, group_impl.h line 564 is blank and line 563 sets r->z = a->z * t where t = h * b->z (line 561), not a->z * h."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective blank-line and formula error in archived record GRV-082613 line 88 (group_impl.h L564 and r->z = a->z * h vs actual L561-563 r->z = a->z * (h * b->z)); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097513"
lease: "LSE-154479"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-082613 line 88 (follow_ups[0].question) states 'The variable-time adds set r->z = a->z * h (group_impl.h L564, L667, L726)', whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 p521/src/group_impl.h line 564 is blank and p521_gej_impl_add_var computes t = h * b->z at line 561 and sets r->z = a->z * t at line 563 (not r->z = a->z * h)."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-082613.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) has line 561 'p521_fe_mul(&t, &h, &b->z);', line 563 'p521_fe_mul(&r->z, &a->z, &t);', and line 564 blank (while L667 and L726 in mixed/zinv adds set r->z = a->z * h), contradicting GRV-082613 line 88. Inline answer to TASK-097513: yes, in p521/src/curves/secp521r1.h:34-37 (blob 76a696973965b6a16b1ebf3c4aab824aba6760aa), the 64-bit branch defines P521_FE_N=9, P521_FE_R=58, P521_FE_TOP=57, and P521_FE_FOLD=2ULL, matching p521/src/field_9x58.h:12-17 (blob f674335c7fd63473cfa05f61854f4f1e20b59d88, uint64_t n[P521_FE_N], 8*58+57=521 bits, 2^522 mod p = 2) and all 9x58 field consumers."
prior_art: "GRV-082613 audited is_infinity flag/z invariants on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-130272 by documenting GRV-082613 line 88 citing blank group_impl.h:564 and omitting the b->z factor in p521_gej_impl_add_var's r->z update at lines 561-563. Checked merged findings, GitHub PR search for GRV-082613 (0 matching discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "560-565"
    symbol: "p521_gej_impl_add_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L560-L565"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-082613"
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
  - title: "Do 32-bit 21x25 field consumers match curves/secp521r1.h L10-14 P521_FE_N=21, R=25, TOP=21, FOLD=16?"
    question: "In p521/src/curves/secp521r1.h lines 10-14 and p521/src/field_21x25.h, do all 32-bit field consumers match P521_FE_N=21, P521_FE_R=25, P521_FE_TOP=21, and P521_FE_FOLD=16UL?"
    why: "Checks the symmetric 32-bit limb-parameter macros against all 21x25 consumers."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_gej_impl_add_var L561-563 preserve nonzero r->z whenever a->z, b->z, and h are nonzero?"
    question: "In p521/src/group_impl.h lines 560-563, after the h==0 early return at lines 550-558, does computing t = h * b->z and r->z = a->z * t guarantee r->z != 0 mod p for all finite non-equal inputs?"
    why: "Verifies the nonzero-Z invariant using the actual b->z factor in p521_gej_impl_add_var."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A follow-up question in an archived infinity-flag audit states that the variable-time Jacobian addition routines set `r->z = a->z * h` at `p521/src/group_impl.h` lines 564, 667, and 726.

## The issue

While lines 667 and 726 (in `p521_gej_impl_add_ge_var` and `p521_gej_impl_add_zinv_var`) do execute `p521_fe_mul(&r->z, &a->z, &h)`, the first reference in `p521_gej_impl_add_var` is wrong on both line number and formula. At the pinned commit, line 564 of `p521/src/group_impl.h` is blank, and lines 561–563 compute `t = h * b->z` (`p521_fe_mul(&t, &h, &b->z)`) followed by `r->z = a->z * t` (`p521_fe_mul(&r->z, &a->z, &t)` at line 563) — multiplying by both `h` and `b->z`, not `h` alone.

## Does it matter

Impact is informational only. The C implementation multiplies by `b->z` as required for full Jacobian-plus-Jacobian addition, so group arithmetic is unaffected, but the archived follow-up cites a blank line and omits the `b->z` factor (which is directly relevant to checking whether `r->z` can become zero).

## What would fix it

Update the archived follow-up question to distinguish `p521_gej_impl_add_var` (`group_impl.h` lines 561–563, setting `r->z = a->z * (h * b->z)`) from the mixed/zinv routines at lines 667 and 726 (`r->z = a->z * h`).

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-082613.md` line 88 (`The variable-time adds set r->z = a->z * h (group_impl.h L564, L667, L726)`).
2. Verified `p521/src/group_impl.h` lines 560–565, 665–668, and 725–727 at commit `5576d1da62415864b2046e0e208ad63f89d95258` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`): line 561 is `p521_fe_mul(&t, &h, &b->z);`, line 563 is `p521_fe_mul(&r->z, &a->z, &t);`, and line 564 is blank, while lines 667 and 726 are `p521_fe_mul(&r->z, &a->z, &h);`.
3. Checked `git grep GRV-082613 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-082613` (zero matching discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
4. Inline answer to `TASK-097513`: Yes. In `p521/src/curves/secp521r1.h` lines 34–37 (blob `76a696973965b6a16b1ebf3c4aab824aba6760aa`), the 64-bit `#else` branch defines `P521_FE_N = 9`, `P521_FE_R = 58`, `P521_FE_TOP = 57`, and `P521_FE_FOLD = 2ULL`, matching `p521/src/field_9x58.h` lines 12–17 (blob `f674335c7fd63473cfa05f61854f4f1e20b59d88`, `uint64_t n[P521_FE_N]`, 8×58 + 57 = 521 bits, masks `2^58 - 1` and `2^57 - 1`, and wrap factor `2^(522 - 521) = 2`) across all 64-bit field consumers.
