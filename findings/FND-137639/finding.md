---
id: "FND-137639"
type: "finding"
finding_type: "discrepancy"
title: "Archived y-parity audit shifts p521_ge_impl_set_xo_var lines in group_impl.h by -5"
summary: "An archived y-parity audit cites p521/src/group_impl.h:285-298 in summary, analysis, and evidence with p521_fe_sqrt at L289, p521_fe_normalize_var at L293, p521_fe_is_odd at L294, and p521_fe_negate at L295. At commit 5576d1da, those lines are L294, L298, L299, and L300 (5 lines later)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective -5 line-number shift repeated across summary, where_it_broke, and body in archived record GRV-084272 (lines 5, 73, 96, 101, 103); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099039"
lease: "LSE-153832"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-packed66-encodings"
claim: "GRV-084272 lines 5, 73, 96, 101, and 103 place p521_ge_impl_set_xo_var at p521/src/group_impl.h:285-298 with p521_fe_sqrt at line 289, p521_fe_normalize_var at line 293, p521_fe_is_odd at line 294, and p521_fe_negate at line 295, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 p521_ge_impl_set_xo_var spans lines 290-303 with line 289 blank, p521_fe_sqrt at line 294, p521_fe_normalize_var at line 298, p521_fe_is_odd at line 299, and p521_fe_negate at line 300."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-084272.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) has L289 blank, p521_ge_impl_set_xo_var at L290-303, p521_fe_sqrt at L294, p521_fe_normalize_var at L298, p521_fe_is_odd at L299, and p521_fe_negate at L300; GRV-084272 cites L285-298 and L289/293/294/295. Inline answer to TASK-099039: yes, in field_9x58.h:26-36 ((uint64_t)(w_odd) << 32) discards bits above bit 31 of any >32-bit odd argument (and field_21x25.h:26-32 casts to uint32_t), though all shipped precomputed table invocations emit 32-bit uint32_t literals."
prior_art: "GRV-084272 audited y-parity normalization order on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-packed66-encodings finding FND-106209 by documenting GRV-084272 shifting all p521_ge_impl_set_xo_var line numbers by -5 in group_impl.h. Checked merged findings, GitHub PR search for GRV-084272 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "290-303"
    symbol: "p521_ge_impl_set_xo_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L290-L303"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-084272"
  - type: "cites"
    target: "FND-106209"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Verify p521_ge_impl_set_xo_var at group_impl.h:290-303 normalizes y before is_odd"
    question: "Does p521_ge_impl_set_xo_var at p521/src/group_impl.h:290-303 call p521_fe_normalize_var at L298 before p521_fe_is_odd at L299?"
    why: "Verifies the exact line numbers L298-L299 in the corrected function range."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_ge_impl_set_xo_var at group_impl.h:294-301 negates y with magnitude 1"
    question: "Does p521_ge_impl_set_xo_var at p521/src/group_impl.h:300 negate normalized y with magnitude parameter 1?"
    why: "Confirms the conditional negation line L300 and magnitude argument."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived y-parity audit repeatedly locates `p521_ge_impl_set_xo_var` at `p521/src/group_impl.h` lines 285–298, placing `p521_fe_sqrt` at line 289, `p521_fe_normalize_var` at line 293, `p521_fe_is_odd` at line 294, and `p521_fe_negate` at line 295.

## The issue

This is a consistent 5-line offset error in the archived audit note, not a bug in the C library. At the pinned commit, `p521_ge_impl_set_xo_var` actually spans lines 290–303: line 289 is blank, line 293 calls `p521_curve_rhs`, `p521_fe_sqrt` is on line 294, `p521_fe_normalize_var` is on line 298, `p521_fe_is_odd` is on line 299, and `p521_fe_negate` is on line 300.

## Does it matter

Impact is informational only. Normalization still occurs immediately before the parity test, so decompression behavior is unaffected, but every line citation to `p521_ge_impl_set_xo_var` in the archived record points five lines too early (landing on a blank line or different statements).

## What would fix it

Update the function range from `285-298` to `290-303` and shift the individual line references in the summary, analysis, and evidence from `289`, `293`, `294`, `295` to `294`, `298`, `299`, `300`.

## Words I introduce

None.

## Verification

1. **Archived record (`GRV-084272`, lines 5, 73, 96, 101, 103):** Cites `group_impl.h:285-298` with `p521_fe_sqrt` at line 289, `p521_fe_normalize_var` at line 293, `p521_fe_is_odd` at line 294, and `p521_fe_negate` at line 295.
2. **Pinned source (`p521/src/group_impl.h` at `5576d1da62415864b2046e0e208ad63f89d95258`, blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`):** Line 289 is blank; `p521_ge_impl_set_xo_var` spans lines 290–303 with `p521_curve_rhs` at L293, `p521_fe_sqrt` at L294, `p521_fe_normalize_var` at L298, `p521_fe_is_odd` at L299, and `p521_fe_negate` at L300.
3. **Inline answer to `TASK-099039`:** Yes, in theory. In `p521/src/field_9x58.h:26-36`, `P521_FE_STORAGE_CONST` shifts odd arguments via `((uint64_t)(w1) << 32)` (discarding bits 32..63 of any >32-bit `w1..w15`), and `p521/src/field_21x25.h:26-32` casts every argument to `(uint32_t)`. However, all shipped invocations (`precomputed_ecmult.c`, `precomputed_ecmult_gen.c`) are generated from `uint32_t` words and pass strictly 32-bit `0x...U` literals.
