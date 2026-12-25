---
id: "FND-130905"
type: "finding"
title: "p521_fe_impl_sub2 does not exist; real is p521_fe_impl_sub2_unchecked"
summary: "TASK-097446: p521_scalar_half_gcd (scalar_impl.h:747-881) returns 0 on e==0 without touching outputs and keeps sign_b in {0,1} via ^=1. Merged GRV-074807 L54 cites nonexistent p521_fe_impl_sub2 (real: p521_fe_impl_sub2_unchecked at field_9x58_impl.h:306, field_21x25_impl.h:235)."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097446"
lease: "LSE-145592"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects a nonexistent field-subtraction helper symbol name cited in merged GRV-074807 without alleging a defect in libsecp521r1."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_scalar_half_gcd (p521/src/scalar_impl.h:747-881) returns 0 immediately on zero input e (lines 755-757) without writing *u, *v, or *u_neg, and tracks sign_b strictly in {0, 1} (initialized to 0 at line 750, toggled only via ^= 1, verified via v*e == (sign_b ? -u : +u) mod n at lines 868-875, and written to *u_neg at line 878 only on success). Merged GRV-074807 follow_ups line 54 cites a nonexistent function p521_fe_impl_sub2; whole-word grep returns 0 matches, and both backends define p521_fe_impl_sub2_unchecked (p521/src/field_9x58_impl.h:306 and p521/src/field_21x25_impl.h:235)."
targets:
  - "GRV-074807"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Static read-only inspection of graveyard/GRV-074807.md on upstream/main and manifest-pinned blobs of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository C code was compiled or executed."
evidence: "Static read of scalar_impl.h:747-881 confirms early return 0 on e==0 and verified sign_b in {0,1}. Repo-wide whole-word git grep finds 0 matches for p521_fe_impl_sub2; field_9x58_impl.h:306 and field_21x25_impl.h:235 define p521_fe_impl_sub2_unchecked."
finder_confidence: 0.99
prior_art: "Answers TASK-097446 and corrects merged GRV-074807 (2026-12-18). Extends prior COD-ext-libsecp521r1-field-safegcd work (FND-107468). Verified via git grep on upstream/main findings/, GitHub PR search for GRV-074807, and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "747-758"
    symbol: "p521_scalar_half_gcd"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L747-L758"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "306-314"
    symbol: "p521_fe_impl_sub2_unchecked"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L306-L314"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "235-244"
    symbol: "p521_fe_impl_sub2_unchecked"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L235-L244"
evidence_receipts:
  - claim: "p521_scalar_half_gcd (scalar_impl.h:747-881) returns 0 on e==0 without mutating outputs and writes verified sign_b in {0,1} to *u_neg at line 878."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read of manifest-pinned blob 8278df4baf268279963cdadd4825db7f699ccb2d; no code built or run."
  - claim: "p521_fe_impl_sub2 has 0 whole-word matches; both backends define p521_fe_impl_sub2_unchecked (field_9x58_impl.h:306, field_21x25_impl.h:235)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read and repo-wide grep at commit 5576d1da62415864b2046e0e208ad63f89d95258; no code built or run."
links:
  - type: "cites"
    target: "GRV-074807"
    note: "Target merged graveyard record corrected by this discrepancy"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "FND-107468"
    note: "Prior merged finding on COD-ext-libsecp521r1-field-safegcd"
follow_ups:
  - title: "Does p521_fe_impl_sub2_unchecked in field_21x25_impl.h avoid 32-bit underflow at maximum magnitude m?"
    question: "In p521/src/field_21x25_impl.h lines 235-244, verify whether k = 2 * (2 * m + 1) and c = P521_FE_M * k stay free of 32-bit unsigned overflow and underflow for all permitted magnitudes m passed by p521_fe_sub2."
    why: "Confirms the 32-bit double-subtract helper cannot wrap unsigned limbs on Jacobian doubling paths."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_fe_impl_sub2_unchecked in field_9x58_impl.h preserve exact residue mod p when r aliases a or b?"
    question: "In p521/src/field_9x58_impl.h lines 306-314, verify whether limbwise computation r->n[i] = a->n[i] + c - (b->n[i] << 1) produces identical results when r == a or r == b."
    why: "In-place double subtraction is invoked directly as p521_fe_sub2(&r->x, &r->x, &beta, 1) during Jacobian doubling."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `p521/src/scalar_impl.h` lines 747-881, `p521_scalar_half_gcd` checks `p521_scalar_is_zero(e)` at line 755 and stores `sign_b` into `*u_neg` at line 878 after checking `v * e == (sign_b ? -u : +u) (mod n)`. Separately, an earlier review note on `p521_fe_half` asks in its follow-up question whether both 9x58 and 21x25 `p521_fe_impl_sub2` stay non-negative without underflow.

## The issue

This report is about that earlier review note on `libsecp521r1`, not a bug in the C library. First, `p521_scalar_half_gcd` returns `0` immediately on zero input without modifying its output pointers, and maintains `sign_b` strictly in `{0, 1}` via XOR toggles validated by the algebraic post-check before writing `*u_neg`. Second, no function named `p521_fe_impl_sub2` exists anywhere in `libsecp521r1`; both field backends define `p521_fe_impl_sub2_unchecked` (`p521/src/field_9x58_impl.h` line 306 and `p521/src/field_21x25_impl.h` line 235).

## Does it matter

Yes, for review accuracy. Naming a nonexistent symbol `p521_fe_impl_sub2` in the follow-up question breaks code lookup for the actual `p521_fe_impl_sub2_unchecked` implementations.

## What would fix it

Replace `p521_fe_impl_sub2` at line 54 of the review note with `p521_fe_impl_sub2_unchecked`.

## Words I introduce

None.

## Detailed Analysis

### 1. Answer to TASK-097446 (`p521_scalar_half_gcd` on `e == 0` and `u_neg` normalization)
- **Zero input (`scalar_impl.h:755-757`, blob `8278df4baf268279963cdadd4825db7f699ccb2d`):** `if (p521_scalar_is_zero(e)) { return 0; }` exits before modifying `*u`, `*v`, or `*u_neg`.
- **`u_neg` sign flag:** `int sign_b = 0;` (line 750) is toggled only by `sign_b ^= 1` (line 851), keeping `sign_b` strictly in `{0, 1}`. Lines 868-875 verify `v_cand * e == (sign_b ? -u_cand : +u_cand) (mod n)` before writing `*u`, `*v`, and `*u_neg = sign_b` (lines 876-878).

### 2. Discrepancy in Merged `GRV-074807`
- `GRV-074807` `follow_ups[0].question` (line 54) asks: `do both 9x58 and 21x25 p521_fe_impl_sub2 stay non-negative and within magnitude-4 limb bounds without underflow?`.
- Whole-word `git grep -w p521_fe_impl_sub2` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns 0 matches.
- Manifest-pinned `p521/src/field_9x58_impl.h:306` (blob `9add48b40288726187fb58d64249f0a3587b246b`) and `p521/src/field_21x25_impl.h:235` (blob `0ba766e7357c1d18aebd5e841677ca7de5f9924e`) define `SECP256K1_INLINE static void p521_fe_impl_sub2_unchecked(p521_fe *r, const p521_fe *a, const p521_fe *b, int m)`.
