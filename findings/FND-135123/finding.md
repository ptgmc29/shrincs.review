---
id: "FND-135123"
type: "finding"
finding_type: "discrepancy"
title: "Archived scalar_low follow-up cites nonexistent p521_scalar_low_impl.h"
summary: "An archived exhaustive-scalar audit titles its follow-up around p521_scalar_low_impl.h (line 65). At commit 5576d1da, no file named p521_scalar_low_impl.h exists (0 matches); the pinned file is p521/src/scalar_low_impl.h."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-filename discrepancy in archived record GRV-081672 line 65 citing p521_scalar_low_impl.h instead of p521/src/scalar_low_impl.h; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098096"
lease: "LSE-150340"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-081672 line 65 names p521_scalar_low_impl.h as the header containing p521_scalar_half, whereas no file named p521_scalar_low_impl.h exists anywhere in rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (0 matches); the pinned exhaustive-test scalar header is p521/src/scalar_low_impl.h."
assumptions:
  - "Read-only file-tree inspection and grep of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-081672.md; no upstream C code was compiled or executed."
evidence: "Searching rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 for p521_scalar_low_impl.h returns 0 matches. The exhaustive scalar implementation header is p521/src/scalar_low_impl.h (blob f8f7771f2433ba5a622a35dcaa225e986225c1fe), defining p521_scalar_half at lines 186-190. Inline note on TASK-098096: in p521/src/field_9x58_impl.h, p521_fe_to_signed62 and p521_fe_from_signed62 repack normalized 9x58 limbs into 9x62 signed limbs (8*58+57 = 521 bits -> 8*62+25 = 521 bits) bit-exactly for SafeGCD inversion."
prior_art: "GRV-081672 audited p521_scalar_inverse in scalar_low_impl.h on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-106430 by documenting GRV-081672 line 65's nonexistent p521_scalar_low_impl.h filename. Checked merged findings, GitHub PR search for GRV-081672 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_low_impl.h"
    blob: "f8f7771f2433ba5a622a35dcaa225e986225c1fe"
    lines: "185-192"
    symbol: "p521_scalar_half"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_low_impl.h#L185-L192"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-081672"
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
  - title: "Verify p521_scalar_half in p521/src/scalar_low_impl.h handles a == 0 without underflow"
    question: "In p521/src/scalar_low_impl.h:186-190, does p521_scalar_half map 0 to 0 and odd scalars to (a + EXHAUSTIVE_TEST_ORDER) >> 1 for orders 7, 17, and 61?"
    why: "Checks modular halving directly on the actual pinned p521/src/scalar_low_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521/src/scalar_low_impl.h scalar_negate maps 0 to 0 for all exhaustive orders"
    question: "Does p521_scalar_negate in p521/src/scalar_low_impl.h preserve 0 -> 0 and compute EXHAUSTIVE_TEST_ORDER - a for nonzero scalars across orders 7, 17, and 61?"
    why: "Verifies negation parity in the actual exhaustive scalar header p521/src/scalar_low_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Line 65 of an archived exhaustive-scalar audit titles its follow-up question `Verify p521_scalar_low_impl.h p521_scalar_half handles 0 and odd scalars without UB`.

## The issue

No file named `p521_scalar_low_impl.h` exists anywhere in the pinned repository. The exhaustive-test scalar implementation header is `p521/src/scalar_low_impl.h`, without a `p521_` filename prefix.

## Does it matter

Automated follow-up tasks spawned from line 65 carry the nonexistent header name `p521_scalar_low_impl.h` in their title, breaking path lookup against the pinned tree. The C implementation is unaffected.

## What would fix it

Replace `p521_scalar_low_impl.h` on line 65 of the archived record with `p521/src/scalar_low_impl.h`.

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` inspection (`5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/scalar_low_impl.h` blob `f8f7771f2433ba5a622a35dcaa225e986225c1fe`):**
   - `git ls-files '*scalar_low*'` lists `p521/src/scalar_low.h`, `p521/src/scalar_low_impl.h`, `src/scalar_low.h`, and `src/scalar_low_impl.h`; `p521_scalar_low_impl.h` has **0 matches**.
   - `graveyard/GRV-081672.md` line 65 writes `- title: "Verify p521_scalar_low_impl.h p521_scalar_half handles 0 and odd scalars without UB"`.
2. **Inline answer to `TASK-098096`:** In `p521/src/field_9x58_impl.h`, `p521_fe_to_signed62` and `p521_fe_from_signed62` repack normalized `9x58` limbs (`8*58+57 = 521` bits) into `9x62` signed limbs (`8*62+25 = 521` bits) and back bit-exactly for SafeGCD inversion.
