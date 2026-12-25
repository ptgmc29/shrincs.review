---
id: "FND-134419"
type: "finding"
finding_type: "discrepancy"
title: "Archived group note places p521_const_b in curves/secp521r1.h"
summary: "An archived affine-conversion audit cites p521_const_b in p521/src/curves/secp521r1.h:16,40 (line 91). At commit 5576d1da, p521_const_b has 0 matches in curves/secp521r1.h (L16,40 define P521_B_LIMBS); it is defined in group_impl.h:18,25."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective file-and-symbol misattribution in archived record GRV-083882 line 91 placing p521_const_b in p521/src/curves/secp521r1.h:16,40 instead of p521/src/group_impl.h:18,25; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097806"
lease: "LSE-149281"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-083882 line 91 cites p521_const_b in p521/src/curves/secp521r1.h:16,40, whereas p521_const_b has 0 occurrences in p521/src/curves/secp521r1.h at commit 5576d1da62415864b2046e0e208ad63f89d95258; lines 16 and 40 of p521/src/curves/secp521r1.h define macro P521_B_LIMBS, and p521_const_b is defined in p521/src/group_impl.h at lines 18 and 25."
assumptions:
  - "Read-only whole-word grep and source inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-083882.md; no upstream C code was compiled or executed."
evidence: "Running git grep -w p521_const_b -- p521/src/curves/secp521r1.h at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns 0 matches; lines 16 and 40 of p521/src/curves/secp521r1.h (blob 76a696973965b6a16b1ebf3c4aab824aba6760aa) define P521_B_LIMBS. The static const p521_fe p521_const_b definitions reside at p521/src/group_impl.h lines 18 and 25 (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7). Inline note on TASK-097806: Python exact limb decoding of p521/src/curves/secp521r1.h confirms P521_FE_ORDER_LIMBS + P521_FE_P_MINUS_ORDER_LIMBS == P521_FE_P_LIMBS == 2^521 - 1 in both 21x25 (L19+L20=L15) and 9x58 (L43+L44=L39)."
prior_art: "GRV-083882 audited p521_ge_impl_set_gej_zinv when zi == 0 on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-106430 by documenting GRV-083882 line 91's misattribution of p521_const_b to curves/secp521r1.h. Checked merged findings, GitHub PR search for GRV-083882 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "16-40"
    symbol: "P521_B_LIMBS"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L16-L40"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "16-28"
    symbol: "p521_const_b"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L16-L28"
links:
  - type: "about"
    target: "TASK-097806"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-083882"
  - type: "cites"
    target: "FND-106430"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Verify EXHAUSTIVE_TEST_ORDER macro selection for p521_const_b in group_impl.h"
    question: "Does p521/src/group_impl.h lines 16-28 select P521_EXHAUSTIVE_B_LIMBS only under EXHAUSTIVE_TEST_ORDER and P521_B_LIMBS in all production builds?"
    why: "Confirms the curve-constant macro wiring at the actual p521_const_b definition site in group_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify 21x25 and 9x58 P521_B_LIMBS macros in curves/secp521r1.h decode to identical NIST P-521 b"
    question: "Do P521_B_LIMBS at lines 16 and 40 of p521/src/curves/secp521r1.h reconstruct the exact same 521-bit NIST P-521 curve parameter b?"
    why: "Independently checks both limb-layout definitions of P521_B_LIMBS at the lines cited in curves/secp521r1.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Line 91 of an archived Jacobian-conversion record cites `p521_const_b` in `p521/src/curves/secp521r1.h:16,40` when explaining why `(0, 0)` does not lie on the curve.

## The issue

The identifier `p521_const_b` never appears in `p521/src/curves/secp521r1.h`. Lines 16 and 40 of that header define the limb-array macro `P521_B_LIMBS` for the 21x25 and 9x58 field backends, whereas `static const p521_fe p521_const_b` is defined in `p521/src/group_impl.h` at lines 18 and 25.

## Does it matter

Misattributing a C object to the curve-parameter macro header breaks direct symbol-to-file traceability for downstream reviewers checking where `p521_const_b` is initialized. The C code itself is unaffected.

## What would fix it

Change line 91 of the archived record to cite `P521_B_LIMBS` at `p521/src/curves/secp521r1.h:16,40` or `p521_const_b` at `p521/src/group_impl.h:18,25`.

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` inspection (`5576d1da62415864b2046e0e208ad63f89d95258`):**
   - `git grep -nw p521_const_b -- p521/src/curves/secp521r1.h` returns **0 matches**; lines 16 and 40 define `#define P521_B_LIMBS ...`.
   - `p521/src/group_impl.h` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`) defines `static const p521_fe p521_const_b` at lines 18 and 25.
   - `graveyard/GRV-083882.md` line 91 writes `p521_const_b in p521/src/curves/secp521r1.h:16,40`.
2. **Inline answer to `TASK-097806`:** Exact integer reconstruction of `p521/src/curves/secp521r1.h` confirms `P521_FE_ORDER_LIMBS + P521_FE_P_MINUS_ORDER_LIMBS == P521_FE_P_LIMBS == 2^521 - 1` for both `21x25` (L19+L20=L15) and `9x58` (L43+L44=L39).
