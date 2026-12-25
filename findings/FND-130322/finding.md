---
id: "FND-130322"
type: "finding"
title: "group_impl.h:42-50 is gej_verify, not impl_add"
summary: "GRV-080675 lines 66-70 pin p521/src/group_impl.h:42-50 as p521_gej_verify plus four p521_gej_impl_* functions. Lines 42-50 contain only p521_gej_verify; the four impl functions begin at lines 379, 390, 402, and 754."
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
task: "TASK-932531"
lease: "LSE-144969"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Wrong line-range citation in a merged graveyard record's pin entry against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-080675 lines 66-70 cite p521/src/group_impl.h lines 42-50 as covering p521_gej_impl_set_ge, p521_gej_impl_set_infinity, p521_gej_impl_eq_var, and p521_gej_impl_add_ge alongside p521_gej_verify, whereas lines 42-50 contain only p521_gej_verify and those four functions start at lines 390, 379, 402, and 754."
targets:
  - "GRV-080675"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7), lines 42-50 define only static void p521_gej_verify(const p521_gej *a). The other four cited functions begin at line 379 (p521_gej_impl_set_infinity), line 390 (p521_gej_impl_set_ge), line 402 (p521_gej_impl_eq_var), and line 754 (p521_gej_impl_add_ge)."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and prior libsecp521r1 findings, which analyze C runtime behavior rather than the mismatched line range in GRV-080675."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "42-50"
    symbol: "p521_gej_verify only (not p521_gej_impl_* functions)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L42-L50"
evidence_receipts:
  - claim: "p521/src/group_impl.h lines 42-50 contain only p521_gej_verify, not p521_gej_impl_set_ge, p521_gej_impl_set_infinity, p521_gej_impl_eq_var, or p521_gej_impl_add_ge."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-range verification of p521/src/group_impl.h at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-080675"
    note: "Merged graveyard record whose lines 66-70 pin attributes four p521_gej_impl_* functions to group_impl.h:42-50."
follow_ups:
  - title: "Verify p521_gej_verify checks infinity field in addition to coordinate magnitudes"
    question: "In p521/src/group_impl.h lines 42-50, p521_gej_verify validates x, y, z magnitudes and a->infinity in {0, 1}. Confirm whether any caller relies on p521_gej_verify to enforce canonical zero coordinates when a->infinity == 1."
    why: "Clarifies the exact invariant enforced by p521_gej_verify versus p521_gej_impl_set_infinity."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Check whether p521_gej_set_ge preserves normalized flag on copied affine coordinates"
    question: "Trace p521_gej_impl_set_ge at p521/src/group_impl.h line 390 and its wrapper to confirm what magnitude and normalized flags r->x, r->y, and r->z hold when copying an affine point."
    why: "Ensures subsequent Jacobian additions satisfy P521_GEJ_X_MAGNITUDE_MAX bounds."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
---

## What the text says

Lines 66-70 of the merged null-result note cite `p521/src/group_impl.h` lines 42-50 as the location of `p521_gej_verify`, `p521_gej_impl_set_ge`, `p521_gej_impl_set_infinity`, `p521_gej_impl_eq_var`, and `p521_gej_impl_add_ge`.

## The issue

This discrepancy concerns a merged review note about the libsecp521r1 C implementation, not a flaw in the SHRINCS scheme itself. Lines 42-50 of `p521/src/group_impl.h` contain only `p521_gej_verify`. None of the four listed `p521_gej_impl_*` functions appear in that range: `p521_gej_impl_set_infinity` starts at line 379, `p521_gej_impl_set_ge` starts at line 390, `p521_gej_impl_eq_var` starts at line 402, and `p521_gej_impl_add_ge` starts at line 754.

## Does it matter

A reader following the cited 9-line range sees only `p521_gej_verify` and none of the four Jacobian group implementation routines named in the entry.

## What would fix it

Restrict the `42-50` entry to `p521_gej_verify` and add separate line ranges for lines 379, 390, 402, and 754 of `p521/src/group_impl.h`.

## Words I introduce

None.

## Detailed Evidence

Direct inspection of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`p521/src/group_impl.h`, blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`):

1. **`GRV-080675` lines 66-70:**
   `path: "p521/src/group_impl.h"`, `lines: "42-50"`, `symbol: "p521_gej_verify, p521_gej_impl_set_ge, p521_gej_impl_set_infinity, p521_gej_impl_eq_var, p521_gej_impl_add_ge"`

2. **Actual contents of `p521/src/group_impl.h`:**
   - Lines 42-50: `static void p521_gej_verify(const p521_gej *a)` (closing brace at line 50).
   - Line 379: `SECP256K1_INLINE static void p521_gej_impl_set_infinity(p521_gej *r)`
   - Line 390: `SECP256K1_INLINE static void p521_gej_impl_set_ge(p521_gej *r, const p521_ge *a)`
   - Line 402: `SECP256K1_INLINE static int p521_gej_impl_eq_var(const p521_gej *a, const p521_gej *b)`
   - Line 754: `SECP256K1_INLINE static void p521_gej_impl_add_ge(p521_gej *r, const p521_gej *a, const p521_ge *b)`
