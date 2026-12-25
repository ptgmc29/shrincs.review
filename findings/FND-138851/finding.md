---
id: "FND-138851"
type: "finding"
finding_type: "discrepancy"
title: "Archived split_g audit cites nonexistent public API secp521r1_ecmult"
summary: "An archived audit of p521_scalar_split_g asks whether 'any public API (for example secp521r1_ecmult or a verify path)' exposes aliased outputs. At commit 5576d1da, secp521r1_ecmult does not exist anywhere in libsecp521r1 (0 matches); p521_ecmult is a private static helper in p521/src/ecmult.h."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-API citation (secp521r1_ecmult) in archived record GRV-086353 line 88; no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099511"
lease: "LSE-155561"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-086353 line 88 cites 'any public API (for example secp521r1_ecmult or a verify path)', whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 no function named secp521r1_ecmult exists anywhere in rbitcoin-org/libsecp521r1 (0 matches); only the internal static function p521_ecmult exists (p521/src/ecmult.h:15)."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-086353.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, git grep secp521r1_ecmult returns 0 matches across the entire repository; p521/src/ecmult.h:15 (blob 122c2f78a136d48dc41e77c589f217bdfdd2a9a0) declares only internal 'static void p521_ecmult(...)', contradicting GRV-086353 L88. Inline answer to TASK-099511: no, in p521/src/field_21x25_impl.h:235-241 (blob 0ba766e7357c1d18aebd5e841677ca7de5f9924e), p521_fe_impl_sub2_unchecked cannot drop bit 31 in b->n[i] << 1 because wrapper p521_fe_sub2_unchecked (p521/src/field_impl.h:224-225, blob 9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46) caps m <= 15, so b->n[i] <= 2 * 15 * (2^25 - 1) = 30 * (2^25 - 1) < 2^30 and b->n[i] << 1 < 2^31 < 2^32."
prior_art: "GRV-086353 audited p521_scalar_split_g aliasing on COD-ext-libsecp521r1-scalar-group-ecmult; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 by documenting GRV-086353 line 88 citing nonexistent public API secp521r1_ecmult. Checked merged findings, GitHub PR search for GRV-086353 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult.h"
    blob: "122c2f78a136d48dc41e77c589f217bdfdd2a9a0"
    lines: "14-16"
    symbol: "p521_ecmult"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult.h#L14-L16"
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
    target: "GRV-086353"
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
  - title: "Does p521_fe_impl_sub2_unchecked L235-241 avoid uint32_t overflow in a->n[i] + c at max m == 15?"
    question: "In p521/src/field_21x25_impl.h lines 235-241, under field_impl.h L224-226 (m <= 15 and a->magnitude + 2*m + 1 <= 32), does a->n[i] + P521_FE_M * 2 * (2*m + 1) stay strictly below 2^32?"
    why: "Confirms upper uint32_t overflow safety for 21x25 sub2_unchecked across all legal magnitudes."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_scalar_split_g have only internal ecmult_impl.h callers and no public API exposure?"
    question: "In p521/include/ and p521/src/, is p521_ecmult strictly static internal (no secp521r1_ecmult public API), with p521_scalar_split_g called only at ecmult_impl.h L221 and L461 in production?"
    why: "Confirms the exact visibility and caller set of p521_ecmult and p521_scalar_split_g."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived `p521_scalar_split_g` aliasing audit asks in its follow-up question to "Check whether any public API (for example `secp521r1_ecmult` or a verify path) passes caller-controlled output pointers through to these calls."

## The issue

No function named `secp521r1_ecmult` exists anywhere in the pinned repository. Neither `p521/include/` nor `p521/src/` exposes a public `secp521r1_ecmult` API; the library only defines the internal `static void p521_ecmult(...)` helper (`p521/src/ecmult.h:15`), which is invoked internally by verification routines such as `secp521r1_ecdsa_verify` and `secp521r1_schnorrsig_verify`.

## Does it matter

Impact is informational only. The aliasing safety of `p521_scalar_split_g` is unaffected, but citing a nonexistent public function (`secp521r1_ecmult`) misdirects downstream auditors looking for public callers.

## What would fix it

Replace `secp521r1_ecmult` with actual public verification entry points that reach `p521_ecmult` (such as `secp521r1_ecdsa_verify` or `secp521r1_schnorrsig_verify`).

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-086353.md` line 88 (`Check whether any public API (for example secp521r1_ecmult or a verify path)...`).
2. Ran `git grep secp521r1_ecmult` on `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`: 0 matches.
3. Verified `p521/src/ecmult.h` line 15 (blob `122c2f78a136d48dc41e77c589f217bdfdd2a9a0`): declares only internal `static void p521_ecmult(...)`.
4. Checked `git grep GRV-086353 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-086353` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
5. Inline answer to `TASK-099511`: No. In `p521/src/field_21x25_impl.h` lines 235–241 (blob `0ba766e7357c1d18aebd5e841677ca7de5f9924e`), `p521_fe_sub2_unchecked` (`p521/src/field_impl.h:224-225`, blob `9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46`) enforces `m <= 15` and `P521_FE_VERIFY_MAGNITUDE(b, m)`, so `b->n[i] <= 2 * 15 * (2^25 - 1) = 30 * (2^25 - 1) < 2^30`. Shifting left by 1 gives `b->n[i] << 1 <= 60 * (2^25 - 1) < 2^31 < 2^32`, so bit 31 is never dropped.
