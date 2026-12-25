---
id: "FND-131175"
type: "finding"
title: "SECP521R1_RESTRICT is fake; uses SECP256K1"
summary: "GRV-085445 line 95 claims no SHAKE256 declaration uses SECP521R1_RESTRICT. No macro named SECP521R1_RESTRICT exists anywhere in libsecp521r1; the library's restrict macro in src/util.h is SECP256K1_RESTRICT."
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
task: "TASK-931799"
lease: "LSE-145994"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Nonexistent C macro name cited in a merged graveyard record against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-085445 line 95 checks for a nonexistent macro SECP521R1_RESTRICT, whereas no SECP521R1_RESTRICT macro exists anywhere in libsecp521r1; the restrict qualifier macro defined in src/util.h and used in p521/src/ is SECP256K1_RESTRICT."
targets:
  - "GRV-085445"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "A repository-wide search for SECP521R1_RESTRICT at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches. The restrict qualifier macro is SECP256K1_RESTRICT, defined in src/util.h (blob 3a8797debe09271ebc3a9519e16d6a8fba2d48c3) and used across p521/src/ (for example p521/src/field_impl.h line 37)."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and prior libsecp521r1 findings, which analyze C runtime behavior rather than the nonexistent SECP521R1_RESTRICT macro in GRV-085445."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "199-212"
    symbol: "SECP256K1_RESTRICT (no SECP521R1_RESTRICT exists)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L199-L212"
evidence_receipts:
  - claim: "SECP521R1_RESTRICT does not exist anywhere in libsecp521r1; src/util.h defines SECP256K1_RESTRICT."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository-wide macro search at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-085445"
    note: "Merged graveyard record citing nonexistent macro SECP521R1_RESTRICT at line 95."
follow_ups:
  - title: "Verify p521_shake256_write and squeeze alias safety when input overlaps output"
    question: "Inspect p521_shake256_write and p521_shake256_squeeze in p521/src/shake256_impl.h to confirm whether overlapping caller buffers or aliasing with the sponge state can corrupt output."
    why: "Clarifies pointer-aliasing safety of SHAKE256 routines that omit SECP256K1_RESTRICT."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - title: "Check whether SECP256K1_RESTRICT is applied to any p521 public API pointers"
    question: "Audit all uses of SECP256K1_RESTRICT in p521/src/ and p521/include/ to verify every restricted pointer pair cannot legally alias when called through the public secp521r1 API."
    why: "Ensures aliasing callers cannot trigger undefined behavior through internal SECP256K1_RESTRICT helpers."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
---

## What the text says

Line 95 of the merged null-result note states that no SHAKE256 declaration on the inspected paths uses `SECP521R1_RESTRICT` or `restrict`.

## The issue

This discrepancy concerns a merged review note about the libsecp521r1 C implementation, not a flaw in the SHRINCS scheme itself. No macro named `SECP521R1_RESTRICT` exists anywhere in the libsecp521r1 repository. The library's restrict qualifier macro is `SECP256K1_RESTRICT` (defined in `src/util.h` and used in `p521/src/` headers such as `p521/src/field_impl.h` line 37).

## Does it matter

Searching for a nonexistent `SECP521R1_RESTRICT` macro name would miss actual `SECP256K1_RESTRICT` pointer-aliasing annotations in `p521/src/`.

## What would fix it

Replace `SECP521R1_RESTRICT` on line 95 of the record with `SECP256K1_RESTRICT`.

## Words I introduce

None.

## Detailed Evidence

Direct inspection of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. **`GRV-085445` line 95:**
   `No SHAKE256 declaration on the inspected paths uses SECP521R1_RESTRICT or restrict`

2. **Actual source macro in `src/util.h` (blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`):**
   - `git grep -w SECP521R1_RESTRICT` returns zero matches across the entire repository.
   - `src/util.h` defines `SECP256K1_RESTRICT`, which is used by `p521/src/` helpers (for example `p521_fe_sqrt` at `p521/src/field_impl.h` line 37).
