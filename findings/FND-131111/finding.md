---
id: "FND-131111"
type: "finding"
finding_type: "discrepancy"
title: "Archived SHAKE256 pin maps shake256_impl.h:33-36 to p521_shake256_clear"
summary: "An archived null-result note pins p521/src/shake256_impl.h lines 33-36 as p521_shake256_clear. At commit 5576d1da, lines 35-36 define p521_rol64 (a 64-bit bit-rotate helper), whereas p521_shake256_clear is defined 82 lines later at line 118."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective wrong-function line-range pin at lines 53-58 of archived review record GRV-071623 pointing 82 lines away at p521_rol64 instead of p521_shake256_clear; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097565"
lease: "LSE-145933"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-071623 lines 53-58 pin p521/src/shake256_impl.h lines 33-36 with symbol p521_shake256_clear, but in pinned rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (blob c83552060c21676b6322ce9bc6d93e13d68b273c), lines 33-36 end the Keccak round-constant table and define p521_rol64, while p521_shake256_clear is defined 82 lines later at line 118."
assumptions:
  - "Static line-level inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-071623.md; no upstream C code was compiled or executed."
evidence: "In p521/src/shake256_impl.h (blob c83552060c21676b6322ce9bc6d93e13d68b273c), lines 35-36 define static SECP256K1_INLINE uint64_t p521_rol64(uint64_t x, unsigned int s), whereas static void p521_shake256_clear(p521_shake256 *st) is defined at line 118. Answering TASK-097565: yes, in p521/src/curves/secp521r1_field_mul.h:89-125 (blob 4a66ff6175dba981248e69ecb83a2524588b5e70), p521_fe_mul_inner copies all input limbs a[0..8] and b[0..8] into local const uint64_t scalars a0..a8 and b0..b8 at lines 92-95 and computes into local t0..t8 before writing to r[0..8] at the end, making r == a, r == b, and r == a == b completely alias-safe."
prior_art: "GRV-071623 audited SHAKE256 state wiping on IMP-ext-libsecp521r1; differs from prior accepted finding FND-107468 on COD-ext-libsecp521r1-field-safegcd by refuting GRV-071623 lines 53-58's wrong-function pin and answering TASK-097565. Checked merged findings, GitHub PR search for GRV-071623 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-071623"
    note: "Refutes wrong-function pin p521/src/shake256_impl.h:33-36 -> p521_shake256_clear at GRV-071623 lines 53-58."
  - type: "cites"
    target: "FND-107468"
    note: "Prior accepted finding on COD-ext-libsecp521r1-field-safegcd; this finding addresses an unrelated pin discrepancy in GRV-071623."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/shake256_impl.h"
    blob: "c83552060c21676b6322ce9bc6d93e13d68b273c"
    lines: "33-36"
    symbol: "p521_rol64 (actual code at L33-36, not p521_shake256_clear)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/shake256_impl.h"
    blob: "c83552060c21676b6322ce9bc6d93e13d68b273c"
    lines: "118-121"
    symbol: "p521_shake256_clear"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "89-105"
    symbol: "p521_fe_mul_inner local limb snapshots"
follow_ups:
  - title: "Audit p521_shake256_clear at shake256_impl.h:118 across all SHAKE256 callers"
    question: "Do all secret-bearing callers of p521_shake256 in p521/src invoke p521_shake256_clear (p521/src/shake256_impl.h:118) before returning on both success and error paths?"
    why: "Directs SHAKE256 state-clearing verification to the actual definition at line 118."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
  - title: "Audit p521_fe_mul_inner 32-bit 21x25 pointer aliasing when r aliases a or b"
    question: "In p521/src/curves/secp521r1_field_mul.h:6-36, does the 32-bit 21x25 p521_fe_mul_inner write into temporary array t[] before copying to r so r == a or r == b is safe?"
    why: "Extends pointer-aliasing verification from the 64-bit path to the 32-bit 21x25 lane."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

In an archived review note on SHAKE256 state clearing in `rbitcoin-org/libsecp521r1`, lines 53-58 pin `p521/src/shake256_impl.h` lines 33-36 under the symbol `p521_shake256_clear`.

## The issue

This discrepancy concerns a wrong-function line-range pin in the archived review note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. At commit `5576d1da62415864b2046e0e208ad63f89d95258`, lines 33-36 of `p521/src/shake256_impl.h` close the Keccak round-constant table and define the 64-bit rotation helper `p521_rol64`, NOT `p521_shake256_clear`. The actual `p521_shake256_clear` definition is 82 lines later at line 118.

## Does it matter

Reviewers or automated verification tools following `p521/src/shake256_impl.h#L33-L36` to inspect `p521_shake256_clear` land on an unrelated rotation helper (`p521_rol64`), breaking evidence traceability to the actual memory-clearing routine. The C code itself is unaffected.

## What would fix it

Update the line range and permalink at lines 56-58 of the archived review note from `33-36` to `118-121` (`#L118-L121`).

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-071623.md` lines 53-58** pin `p521/src/shake256_impl.h` `lines: "33-36"` with `symbol: "p521_shake256_clear"`.
- In `p521/src/shake256_impl.h` (blob `c83552060c21676b6322ce9bc6d93e13d68b273c`):
  - Lines 35-36: `static SECP256K1_INLINE uint64_t p521_rol64(uint64_t x, unsigned int s) { return (x << s) | (x >> (64U - s)); }`
  - Line 118: `static void p521_shake256_clear(p521_shake256 *st) {`

## Task Answer (`TASK-097565`)

Yes. In `p521/src/curves/secp521r1_field_mul.h:89-125` (blob `4a66ff6175dba981248e69ecb83a2524588b5e70`), the 64-bit `p521_fe_mul_inner` reads all 18 input limbs into local `const uint64_t` variables `a0..a8` and `b0..b8` at lines 92-95 before performing any arithmetic or writing to `r`, accumulates every output limb into local variables `t0..t8`, and writes `r[0..8]` only at the end. Therefore `r == a`, `r == b`, and `r == a == b` are completely alias-safe. No defect exists.
