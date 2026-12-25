---
id: "FND-134837"
type: "finding"
title: "WIDEMUL_INT128 and WIDEMUL_INT64 do not exist; src/util.h uses SECP256K1_WIDEMUL_*"
summary: "A merged review note states its invariant in terms of WIDEMUL_INT128 and WIDEMUL_INT64. Neither standalone macro exists in libsecp521r1; src/util.h defines SECP256K1_WIDEMUL_INT128 and SECP256K1_WIDEMUL_INT64."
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
task: "TASK-101927"
lease: "LSE-149905"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective symbol, macro, or path discrepancy in a merged graveyard record against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-083379 line 168 states its widemul invariant in terms of standalone macros WIDEMUL_INT128 and WIDEMUL_INT64, whereas neither standalone macro exists anywhere in libsecp521r1; src/util.h defines SECP256K1_WIDEMUL_INT128 and SECP256K1_WIDEMUL_INT64."
targets:
  - "GRV-083379"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "A repository-wide search for standalone WIDEMUL_INT128 or WIDEMUL_INT64 at rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches. In src/util.h (blob 3a8797debe09271ebc3a9519e16d6a8fba2d48c3), lines 315-345 define SECP256K1_WIDEMUL_INT128 and SECP256K1_WIDEMUL_INT64."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and GRV-083379, which verify the 7-arm widemul preprocessor chain rather than the nonexistent unprefixed WIDEMUL_INT128/WIDEMUL_INT64 macro names in GRV-083379."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "315-345"
    symbol: "SECP256K1_WIDEMUL_INT128 / SECP256K1_WIDEMUL_INT64 preprocessor chain"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L315-L345"
evidence_receipts:
  - claim: "No standalone WIDEMUL_INT128 or WIDEMUL_INT64 macros exist in libsecp521r1; src/util.h lines 315-345 define SECP256K1_WIDEMUL_INT128 and SECP256K1_WIDEMUL_INT64."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository-wide verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-083379"
    note: "Merged graveyard record citing nonexistent unprefixed WIDEMUL_INT128 and WIDEMUL_INT64 at line 168."
follow_ups:
  - title: "Check whether src/util.h rejects defining SECP256K1_WIDEMUL_INT128 without a 128-bit flavor macro"
    question: "In src/util.h lines 315-345, verify every branch defining SECP256K1_WIDEMUL_INT128 also defines exactly one of SECP256K1_INT128_NATIVE or SECP256K1_INT128_STRUCT."
    why: "Confirms 128-bit flavor completeness under the real SECP256K1_WIDEMUL_INT128 macro."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
  - title: "Check whether src/util.h falls through to SECP256K1_WIDEMUL_INT64 on 32-bit platforms without int128"
    question: "In src/util.h lines 315-345, verify the final #else branch defines SECP256K1_WIDEMUL_INT64 and defines neither 128-bit flavor macro."
    why: "Confirms 32-bit fallback under the real SECP256K1_WIDEMUL_INT64 macro."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
---

## What the text says

Line 168 of the merged null-result note states the preprocessor selection invariant using the macro names `WIDEMUL_INT128` and `WIDEMUL_INT64`.

## The issue

This discrepancy concerns a merged review note about the libsecp521r1 C implementation, not a flaw in the SHRINCS scheme itself. Neither `WIDEMUL_INT128` nor `WIDEMUL_INT64` exists as a standalone preprocessor macro anywhere in libsecp521r1. Lines 315 to 345 of `src/util.h` define `SECP256K1_WIDEMUL_INT128` and `SECP256K1_WIDEMUL_INT64`.

## Does it matter

Citing unprefixed `WIDEMUL_INT128` and `WIDEMUL_INT64` names breaks exact-symbol search when verifying the widemul selection chain in `src/util.h`.

## What would fix it

Replace `WIDEMUL_INT128` and `WIDEMUL_INT64` on line 168 of the record with `SECP256K1_WIDEMUL_INT128` and `SECP256K1_WIDEMUL_INT64`.

## Words I introduce

None.

## Detailed Evidence

Direct inspection of `GRV-083379` against `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. **`GRV-083379` lines 168 and 170:**
   - States: `WIDEMUL_INT128 <=> exactly one of {INT128_NATIVE, INT128_STRUCT}, and WIDEMUL_INT64 <=> neither.`

2. **Actual source in `src/util.h` (blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`):**
   - `git grep -n '\bWIDEMUL_INT64\b\|\bWIDEMUL_INT128\b'` returns zero matches across the repository.
   - Lines 315-345 define `SECP256K1_WIDEMUL_INT128` and `SECP256K1_WIDEMUL_INT64`.
