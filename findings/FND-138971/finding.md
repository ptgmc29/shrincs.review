---
id: "FND-138971"
type: "finding"
title: "scalar_impl.h:151-174 spans clear and bits_var"
summary: "GRV-086464 lines 33 and 135-138 cite p521/src/scalar_impl.h lines 151-174 as p521_scalar_get_bits_limb32, but lines 151-153 define p521_scalar_clear, lines 155-170 define p521_scalar_get_bits_limb32, and lines 172-174 define p521_scalar_get_bits_var."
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
task: "TASK-099565"
lease: "LSE-155677"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "A merged graveyard record cites p521/src/scalar_impl.h lines 151-174 as p521_scalar_get_bits_limb32, whereas lines 151-153 define p521_scalar_clear, lines 155-170 define p521_scalar_get_bits_limb32, and lines 172-174 define p521_scalar_get_bits_var; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-086464 lines 135-138 map p521/src/scalar_impl.h lines 151-174 to symbol 'p521_scalar_get_bits_limb32 returns unsigned int, count<=32, cast at line 169' (and line 33 also cites lines 151-174, contradicting line 181 citing 155-174), whereas lines 151-153 define p521_scalar_clear, lines 155-170 define p521_scalar_get_bits_limb32, and lines 172-174 define p521_scalar_get_bits_var."
targets:
  - "GRV-086464"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In GRV-086464, line 33 cites lines 151-174 and lines 135-138 map p521/src/scalar_impl.h lines 151-174 to 'p521_scalar_get_bits_limb32 returns unsigned int, count<=32, cast at line 169' (while line 181 cites 155-174). Direct inspection of p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d) shows p521_scalar_clear on lines 151-153, p521_scalar_get_bits_limb32 on lines 155-170, and p521_scalar_get_bits_var on lines 172-174."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and prior libsecp521r1 findings, which analyze C runtime behavior rather than the over-wide L151-174 citation in GRV-086464."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "151-174"
    symbol: "p521_scalar_clear (L151-153), p521_scalar_get_bits_limb32 (L155-170), p521_scalar_get_bits_var (L172-174)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L151-L174"
evidence_receipts:
  - claim: "In p521/src/scalar_impl.h, lines 151-153 define p521_scalar_clear, lines 155-170 define p521_scalar_get_bits_limb32, and lines 172-174 define p521_scalar_get_bits_var."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-range verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-086464"
    note: "Merged graveyard record mapping scalar_impl.h L151-174 to p521_scalar_get_bits_limb32 while spanning p521_scalar_clear (L151-153) and p521_scalar_get_bits_var (L172-174)."
follow_ups:
  - title: "Does p521_scalar_clear call secp256k1_memclear_explicit across all nine 64-bit limbs?"
    question: "In p521/src/scalar_impl.h lines 151-153, confirm that p521_scalar_clear zeroes the full sizeof(*r) scalar structure using secp256k1_memclear_explicit."
    why: "Checks the separate clearing function occupying lines 151-153."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Does p521_scalar_get_bits_limb32 mask output using (1ULL << count) - 1ULL safely?"
    question: "In p521/src/scalar_impl.h lines 155-170, confirm that the bitmask (1ULL << count) - 1ULL never triggers undefined shift behavior for any count permitted by VERIFY_CHECK."
    why: "Checks the bitmask shift inside the actual line 155-170 function."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
---

## What the text says

Line 33 and lines 135 to 138 of the merged null-result note cite `p521/src/scalar_impl.h` lines 151 to 174 under the symbol description `p521_scalar_get_bits_limb32 returns unsigned int, count<=32, cast at line 169`, while line 181 cites lines 155 to 174.

## The issue

This report is about a merged null-result note on the `rbitcoin-org/libsecp521r1` C library, not about the SHRINCS signature scheme. In `p521/src/scalar_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258`, lines 151 to 174 span three separate functions: `p521_scalar_clear` (lines 151 to 153), `p521_scalar_get_bits_limb32` (lines 155 to 170), and `p521_scalar_get_bits_var` (lines 172 to 174).

## Does it matter

The scalar bit-extraction C code is unaffected. However, starting the range at line 151 sweeps the unrelated memory-clearing function `p521_scalar_clear` (plus `p521_scalar_get_bits_var`) into a citation labeled only for `p521_scalar_get_bits_limb32`, and contradicts line 181 of the same note.

## What would fix it

Update lines 33 and 137 of the note to `155-170` for `p521_scalar_get_bits_limb32` (or `155-174` while naming both `p521_scalar_get_bits_limb32` and `p521_scalar_get_bits_var`).

## Words I introduce

None.

## Detailed verification

- **Record references (`GRV-086464`):**
  - Line 33: `lines 151-174`
  - Lines 135-138: `path: "p521/src/scalar_impl.h"`, `lines: "151-174"`, `symbol: "p521_scalar_get_bits_limb32 returns unsigned int, count<=32, cast at line 169"`
  - Line 181: `scalar_impl.h lines 155-174`
- **Source lines (`p521/src/scalar_impl.h`, blob `8278df4baf268279963cdadd4825db7f699ccb2d`):**
  - Lines 151-153: `p521_scalar_clear`
  - Lines 155-170: `p521_scalar_get_bits_limb32`
  - Lines 172-174: `p521_scalar_get_bits_var`
