---
id: "FND-138857"
type: "finding"
finding_type: "discrepancy"
title: "Archived decompression audit cites p521_fe_negate at group_impl.h L299"
summary: "An archived P-521 decompression audit asks 'Does p521_fe_negate at group_impl.h L299 leave r->y at magnitude 2?'. At commit 5576d1da, p521/src/group_impl.h line 299 is the parity branch condition 'if (p521_fe_is_odd(&r->y) != (odd != 0))', while p521_fe_negate(&r->y, &r->y, 1) is line 300."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective -1 line-number error in archived record GRV-073483 line 145 (citing p521_fe_negate at group_impl.h L299 instead of L300); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099514"
lease: "LSE-155567"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-073483 line 145 cites 'p521_fe_negate at group_impl.h L299', whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 p521/src/group_impl.h line 299 is 'if (p521_fe_is_odd(&r->y) != (odd != 0)) {' and the call 'p521_fe_negate(&r->y, &r->y, 1);' is on line 300."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-073483.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) has L299 '    if (p521_fe_is_odd(&r->y) != (odd != 0)) {' and L300 '        p521_fe_negate(&r->y, &r->y, 1);', contradicting GRV-073483 L145 ('p521_fe_negate at group_impl.h L299'). Inline answer to TASK-099514: yes, in p521/src/field_21x25_impl.h:235-241 (blob 0ba766e7357c1d18aebd5e841677ca7de5f9924e), p521_fe_impl_sub2_unchecked reads and writes each limb i independently ('r->n[i] = a->n[i] + c - (b->n[i] << 1);' for i=0..19 at L239 and i=20 at L240) with no cross-limb dependencies, so all aliasing combinations (r == a, r == b, a == b, r == a == b) are safe."
prior_art: "GRV-073483 audited y = 0 rejection during decompression on COD-ext-libsecp521r1-packed66-encodings; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 by documenting GRV-073483 line 145 citing p521_fe_negate at group_impl.h L299 instead of L300. Checked merged findings, GitHub PR search for GRV-073483 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "298-302"
    symbol: "p521_ge_impl_set_xo_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L298-L302"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "235-241"
    symbol: "p521_fe_impl_sub2_unchecked"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L235-L241"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-073483"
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
  - title: "Does p521_fe_impl_sub_unchecked L227-233 also preserve safety under all aliasing combinations r == a == b?"
    question: "In p521/src/field_21x25_impl.h lines 227-233, does the per-limb loop r->n[i] = a->n[i] + c - b->n[i] make r == a, r == b, a == b, and r == a == b aliasing completely safe?"
    why: "Confirms matching pointer-aliasing safety for 21x25 p521_fe_impl_sub_unchecked."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_ge_impl_set_xo_var L298-301 normalize y before parity check and conditional negate at L300?"
    question: "In p521/src/group_impl.h lines 298-301, does p521_ge_impl_set_xo_var call p521_fe_normalize_var(&r->y) at L298 before testing p521_fe_is_odd(&r->y) at L299 and negating at L300?"
    why: "Verifies exact line locations and normalization preconditions of decompression parity adjustment."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived decompression audit asks in its follow-up title: "Does `p521_fe_negate` at `group_impl.h` L299 leave `r->y` at magnitude 2, and do decompressed-point consumers accept that?"

## The issue

In `p521/src/group_impl.h` at the pinned commit, line 299 is the parity branch condition `if (p521_fe_is_odd(&r->y) != (odd != 0)) {`, not the `p521_fe_negate` call. The actual call `p521_fe_negate(&r->y, &r->y, 1);` is one line lower on line 300.

## Does it matter

Impact is informational only. The behavior of `p521_ge_impl_set_xo_var` and the magnitude-2 question are unaffected, but citing line 299 for `p521_fe_negate` is off by one line.

## What would fix it

Update `group_impl.h L299` to `p521/src/group_impl.h L300`.

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-073483.md` line 145 (`Does p521_fe_negate at group_impl.h L299 leave r->y at magnitude 2...`).
2. Verified `p521/src/group_impl.h` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`) at commit `5576d1da62415864b2046e0e208ad63f89d95258`: L299 is `if (p521_fe_is_odd(&r->y) != (odd != 0)) {` and L300 is `p521_fe_negate(&r->y, &r->y, 1);`.
3. Checked `git grep GRV-073483 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-073483` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
4. Inline answer to `TASK-099514`: Yes. In `p521/src/field_21x25_impl.h` lines 235–241 (blob `0ba766e7357c1d18aebd5e841677ca7de5f9924e`), `p521_fe_impl_sub2_unchecked` computes each limb `i` independently (`r->n[i] = a->n[i] + c - (b->n[i] << 1);` for `i = 0..19` at L239 and `i = 20` at L240) with zero cross-limb reads, so all aliasing combinations (`r == a`, `r == b`, `a == b`, `r == a == b`) are safe.
