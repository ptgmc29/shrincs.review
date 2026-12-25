---
id: "FND-130666"
type: "finding"
title: "p521_ecmult_const_impl.h does not exist"
summary: "GRV-081775 line 66 cites p521_ecmult_const_impl.h. No file named p521_ecmult_const_impl.h exists anywhere in libsecp521r1; the actual header file is p521/src/ecmult_const_impl.h (without a p521_ prefix)."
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
task: "TASK-931490"
lease: "LSE-145367"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Nonexistent source filename cited in a merged graveyard record against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-081775 line 66 asks about p521_ecmult_const_impl.h, whereas no file with that name exists in libsecp521r1; the actual constant-time scalar multiplication file is p521/src/ecmult_const_impl.h."
targets:
  - "GRV-081775"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "No file or symbol named p521_ecmult_const_impl.h exists anywhere in rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258. The actual header is p521/src/ecmult_const_impl.h (blob 9873ecf5e63834a4207bb501beac3e371c8aac2c, 126 lines)."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and prior libsecp521r1 findings, which analyze C runtime behavior rather than the nonexistent p521_ecmult_const_impl.h filename in GRV-081775."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "1-20"
    symbol: "p521/src/ecmult_const_impl.h (not p521_ecmult_const_impl.h)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L1-L20"
evidence_receipts:
  - claim: "p521_ecmult_const_impl.h does not exist; the actual file is p521/src/ecmult_const_impl.h."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository tree verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-081775"
    note: "Merged graveyard record citing nonexistent filename p521_ecmult_const_impl.h at line 66."
follow_ups:
  - title: "Verify p521_ecmult_const handles scalar zero without secret-dependent branches"
    question: "Trace p521_ecmult_const in p521/src/ecmult_const_impl.h lines 60-126 for scalar zero to confirm no branch or table index depends on whether the secret scalar is zero."
    why: "Ensures constant-time execution of p521_ecmult_const across all reduced scalars including zero."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
---

## What the text says

Line 66 of the merged null-result note asks whether `p521_ecmult_const_impl.h` calls `p521_scalar_get_bits_limb32` with a fixed group width at most 32 on the secret recoded scalar.

## The issue

This discrepancy concerns a merged review note about the libsecp521r1 C implementation, not a flaw in the SHRINCS scheme itself. No file named `p521_ecmult_const_impl.h` exists anywhere in the libsecp521r1 repository. The actual header implementing constant-time scalar multiplication is `p521/src/ecmult_const_impl.h` (without a `p521_` prefix on the filename).

## Does it matter

Naming a nonexistent `p521_ecmult_const_impl.h` file breaks path lookups for follow-up constant-time audits targeting `p521/src/ecmult_const_impl.h`.

## What would fix it

Replace `p521_ecmult_const_impl.h` on line 66 of the record with `p521/src/ecmult_const_impl.h`.

## Words I introduce

None.

## Detailed Evidence

Direct inspection of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. **`GRV-081775` line 66:**
   `Does p521_ecmult_const_impl.h call p521_scalar_get_bits_limb32 with fixed group width <= 32 on secret recoded scalar s?`

2. **Actual repository tree:**
   - Zero files or references match `p521_ecmult_const_impl.h`.
   - The real header is `p521/src/ecmult_const_impl.h` (blob `9873ecf5e63834a4207bb501beac3e371c8aac2c`, 126 lines).
