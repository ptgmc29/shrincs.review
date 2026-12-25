---
id: "FND-138291"
type: "finding"
finding_type: "discrepancy"
title: "Archived set_all_gej_var audit shifts group_impl.h L207-216 lines by +2"
summary: "An archived batch-inversion audit cites p521/src/group_impl.h L209 for the all-infinity early return, L210 for p521_fe_inv_var, and L215-218 for the backward pass. At commit 5576d1da, L209 is blank; those statements are two lines earlier at L207, L208, and L213-216."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective +2 line-number shift landing on blank line 209 and wrong lines 210 and 215-218 in archived record GRV-074973 (lines 45 and 92-93); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099264"
lease: "LSE-154940"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-074973 lines 45 and 92-93 place the all-infinity return at p521/src/group_impl.h L209, the inversion p521_fe_inv_var at L210, and the backward-pass updates at L215-218, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 L207 is 'if (last_i == SIZE_MAX) return;', L208 is 'p521_fe_inv_var(&u, &r[last_i].x);', L209 is blank, L210 is 'i = last_i;', and the backward-pass updates are at L213-216."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-074973.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) has L207 'if (last_i == SIZE_MAX) return;', L208 'p521_fe_inv_var(&u, &r[last_i].x);', L209 blank, L210 'i = last_i;', and L213-216 the finite-entry backward loop, contradicting GRV-074973 L45 and L92-93. Inline answer to TASK-099264: p521_scalar_inverse (p521/src/scalar_impl.h:383-391 for 64-bit, L466-474 for 32-bit, blob 8278df4baf268279963cdadd4825db7f699ccb2d) does not use a Fermat a^(n-2) addition chain; it computes exact a^-1 mod n (mapping 0 to 0) in constant time via SafeGCD (p521_modinv64 or p521_modinv32 against p521_const_modinfo_scalar)."
prior_art: "GRV-074973 audited leading-infinity handling in p521_ge_impl_set_all_gej_var on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-130272 by documenting GRV-074973 lines 45 and 92-93 shifting group_impl.h lines 207, 208, and 213-216 by +2 (landing on blank line 209). Checked merged findings, GitHub PR search for GRV-074973 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "206-218"
    symbol: "p521_ge_impl_set_all_gej_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L206-L218"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-074973"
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
  - title: "Does p521_scalar_inverse use SafeGCD modinv64/modinv32 rather than a Fermat addition chain?"
    question: "In p521/src/scalar_impl.h lines 383-391 (64-bit) and 466-474 (32-bit), does p521_scalar_inverse delegate exclusively to p521_modinv64/p521_modinv32 and map 0 to 0 cleanly?"
    why: "Confirms the SafeGCD inversion path and zero-input behavior across both backends."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_ge_impl_set_all_gej_var L210-226 leave infinity outputs untouched as infinity?"
    question: "In p521/src/group_impl.h lines 210-226, after line 208 inverts the product of finite z coordinates, does the backward pass and final p521_ge_set_gej_zinv loop set r[i].infinity = 1 for every infinite a[i] while recovering exact a[i].z^-1 for finite entries?"
    why: "Verifies the backward pass and final conversion using the corrected line numbers."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived batch-inversion audit places the all-infinity early return of `p521_ge_impl_set_all_gej_var` at `p521/src/group_impl.h` line 209, the single field inversion at line 210, and the backward-pass updates at lines 215–218.

## The issue

All three references in the archived note are shifted forward by two lines. At the pinned commit, `if (last_i == SIZE_MAX) return;` is on line 207, `p521_fe_inv_var(&u, &r[last_i].x);` is on line 208, line 209 is blank, line 210 is `i = last_i;`, and the finite-entry backward-pass updates are on lines 213–216.

## Does it matter

Impact is informational only. Montgomery batch inversion handles all-infinity and leading-infinity inputs as described, so library behavior is unaffected, but the archived citations land on a blank line and adjacent statements two lines too late.

## What would fix it

Shift the line references in the archived analysis and body from `L209`, `L210`, and `L215-218` to `L207`, `L208`, and `L213-216`.

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-074973.md` lines 45 (`The all-infinity case returns at L209 before any inversion.`) and 92–93 (`u is the inverse of the product of z over finite entries only (L210); all-infinity returns earlier (L209). 3. Backward pass. Updates fire only for finite a[i] (L215-218)`).
2. Verified `p521/src/group_impl.h` lines 207–216 at commit `5576d1da62415864b2046e0e208ad63f89d95258` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`): line 207 is `if (last_i == SIZE_MAX) return;`, line 208 is `p521_fe_inv_var(&u, &r[last_i].x);`, line 209 is blank, line 210 is `i = last_i;`, and lines 213–216 execute the finite-entry backward updates.
3. Checked `git grep GRV-074973 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-074973` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
4. Inline answer to `TASK-099264`: `p521_scalar_inverse` (`p521/src/scalar_impl.h` lines 383–391 for 64-bit, lines 466–474 for 32-bit, blob `8278df4baf268279963cdadd4825db7f699ccb2d`) does not use an `a^(n - 2)` addition chain; it delegates to constant-time SafeGCD (`p521_modinv64` or `p521_modinv32` with `p521_const_modinfo_scalar`), computing exact `a^-1 mod n` for all nonzero `a` and `0` for `a == 0`.
