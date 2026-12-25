---
id: "FND-134834"
type: "finding"
title: "WIDEMUL_INT64 and WIDEMUL_INT128 do not exist; src/util.h uses SECP256K1_WIDEMUL_*"
summary: "A merged review note cites WIDEMUL_INT64 and WIDEMUL_INT128 for src/util.h L315-344. Neither standalone macro exists in libsecp521r1; src/util.h defines SECP256K1_WIDEMUL_INT64 and SECP256K1_WIDEMUL_INT128."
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
task: "TASK-101885"
lease: "LSE-149879"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective symbol, macro, or path discrepancy in a merged graveyard record against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-081798 lines 73-74 refer to standalone macros WIDEMUL_INT64 and WIDEMUL_INT128 when describing src/util.h lines 315-344, whereas neither standalone macro exists in libsecp521r1; src/util.h defines SECP256K1_WIDEMUL_INT64 and SECP256K1_WIDEMUL_INT128."
targets:
  - "GRV-081798"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "A repository-wide search for standalone WIDEMUL_INT64 or WIDEMUL_INT128 at rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches. In src/util.h (blob 3a8797debe09271ebc3a9519e16d6a8fba2d48c3), lines 315-344 define SECP256K1_WIDEMUL_INT64 and SECP256K1_WIDEMUL_INT128."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and GRV-081798, which verify carry-propagation fallback selection rather than the nonexistent unprefixed WIDEMUL_INT64/WIDEMUL_INT128 macro names in GRV-081798."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "315-344"
    symbol: "SECP256K1_WIDEMUL_INT64 / SECP256K1_WIDEMUL_INT128 selection"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L315-L344"
evidence_receipts:
  - claim: "No standalone WIDEMUL_INT64 or WIDEMUL_INT128 macros exist in libsecp521r1; src/util.h lines 315-344 use SECP256K1_WIDEMUL_INT64 and SECP256K1_WIDEMUL_INT128."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository-wide verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-081798"
    note: "Merged graveyard record citing nonexistent unprefixed WIDEMUL_INT64 and WIDEMUL_INT128 at lines 73-74."
follow_ups:
  - title: "Check whether src/util.h selects SECP256K1_INT128_STRUCT when USE_FORCE_WIDEMUL_INT128_STRUCT is set"
    question: "In src/util.h lines 315-344, verify USE_FORCE_WIDEMUL_INT128_STRUCT sets both SECP256K1_WIDEMUL_INT128 and SECP256K1_INT128_STRUCT without defining SECP256K1_INT128_NATIVE."
    why: "Confirms exact macro output under USE_FORCE_WIDEMUL_INT128_STRUCT."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
  - title: "Check whether p521/src/scalar_impl.h carry fallback compiles identically under INT64 and INT128_STRUCT"
    question: "In p521/src/scalar_impl.h lines 45-70, verify the #else carry fallback runs whenever SECP256K1_WIDEMUL_INT128 and SECP256K1_INT128_NATIVE are not both defined."
    why: "Confirms fallback parity across non-native widemul configurations."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
---

## What the text says

Lines 73 and 74 of the merged null-result note describe `src/util.h` lines 315 to 344 using the names `WIDEMUL_INT64` and `WIDEMUL_INT128`.

## The issue

This discrepancy concerns a merged review note about the libsecp521r1 C implementation, not a flaw in the SHRINCS scheme itself. Neither `WIDEMUL_INT64` nor `WIDEMUL_INT128` exists as a standalone preprocessor macro anywhere in libsecp521r1. Lines 315 to 344 of `src/util.h` define `SECP256K1_WIDEMUL_INT64` and `SECP256K1_WIDEMUL_INT128`.

## Does it matter

Citing unprefixed `WIDEMUL_INT64` and `WIDEMUL_INT128` macro names breaks exact-symbol search and compiler `-D` flag reproduction when verifying carry-fallback selection.

## What would fix it

Replace `WIDEMUL_INT64` and `WIDEMUL_INT128` on lines 73 and 74 of the record with `SECP256K1_WIDEMUL_INT64` and `SECP256K1_WIDEMUL_INT128`.

## Words I introduce

None.

## Detailed Evidence

Direct inspection of `GRV-081798` against `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. **`GRV-081798` lines 73-74:**
   - Line 73: `#else, WIDEMUL_INT64, i.e. 32-bit targets such as i686`
   - Line 74: `WIDEMUL_INT128 is set with INT128_STRUCT rather than INT128_NATIVE`

2. **Actual source in `src/util.h` (blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`):**
   - `git grep -n '\bWIDEMUL_INT64\b\|\bWIDEMUL_INT128\b'` returns zero matches across the repository.
   - Lines 315-344 define `SECP256K1_WIDEMUL_INT64` and `SECP256K1_WIDEMUL_INT128`.
