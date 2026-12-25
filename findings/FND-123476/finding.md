---
id: "FND-123476"
type: "finding"
title: "Null-result record calls the 70-bit final carry of the 9x58 multiply below 2^62 and bounds t1 by M + 16"
summary: "A merged null-result record gives the final fold value c = 0x3FFFFFFFFFFFFFEEFF as below 2^62 and bounds the carry into t1 by M + 16. That value has 70 bits; c >> 58 is 4095 and with t0 added the carry reaches 4096, so t1 <= M + 4096. It also says the quadrupled terms are used only for i = 4..7."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "Claude Code"
      role: "record audit against pinned source"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-106402"
lease: "LSE-136188"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The output still has magnitude 1 (M + 4096 < 2M), but the record states a carry bound 256 times too small and a wrong size for the carry, which would mislead anyone tightening limb bounds."
finder_confidence: 0.97
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-081540 (where_it_broke and body) states 'Final fold c = 0x3FFFFFFFFFFFFFEEFF (< 2^62)' and 't1 += (t0 + c) >> 58 <= M + 16 < 2*M', and that the quadrupled terms q_i = a_i << 2 are 'used only for i = 4..7'. The stated c has bit length 70, so it is not below 2^62; c >> 58 = 4095 and (c + M) >> 58 = 4096, so the carry added to t1 at p521/src/curves/secp521r1_field_mul.h L118 and L152 is at most 4096 and t1 <= M + 4096. In p521_fe_sqr_inner, L130-131 define q1..q7 and L134 already uses q1 * a8, q2 * a7 and q3 * a6."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "The value of c is the record's own stated maximum before the final fold; only its size and the derived bound are corrected here."
evidence: "secp521r1_field_mul.h (blob 4a66ff61) L117 t8 = c & MTOP; c >>= 57; L118 c += t0; t0 = c & M; t1 += (uint64_t)(c >> 58); L152 the same in sqr_inner; L130-131 q1 = a1 << 2 ... q7 = a7 << 2; L134 row 0 uses q1 * a8, q2 * a7, q3 * a6. Arithmetic: 0x3FFFFFFFFFFFFFEEFF.bit_length() = 70; >> 58 = 4095; (c + 2^58 - 1) >> 58 = 4096."
prior_art: "Checked git grep over findings and graveyard for the record ID, open and closed PRs, and MCP duplicate_check (no duplicate; nearest GRV-078916, a null result that states the correct carry bound M + 4096). No finding cites the record."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "88-155"
    symbol: "p521_fe_mul_inner and p521_fe_sqr_inner (native int128)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L88-L155"
evidence_receipts:
  - claim: "The final fold adds c >> 58 to t1 after c += t0 (L118 in mul_inner, L152 in sqr_inner); with the record's c = 0x3FFFFFFFFFFFFFEEFF (70 bits) and t0 <= M, the added carry is at most 4096."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Uses the record's own maximum for c; the maximum itself was not re-derived here."
  - claim: "sqr_inner defines q1..q7 = a_i << 2 (L130-131) and row 0 (L134) multiplies q1, q2 and q3, so the quadrupled terms are not used only for i = 4..7."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-081540"
    note: "The record whose carry size, t1 bound and quadrupled-term range this finding corrects."
  - type: "cites"
    target: "GRV-078916"
    note: "States the correct bound, carry into r[1] at most 4096."
follow_ups:
  - title: "Is c = 0x3FFFFFFFFFFFFFEEFF the true maximum before the final fold of the native 9x58 multiply at magnitude 8?"
    question: "Two merged records state a maximum for the 128-bit accumulator c just before the final fold at p521/src/curves/secp521r1_field_mul.h L118 (and L152 for squaring). For inputs at the magnitude-8 limit (limbs up to 16 * M, top limb up to 16 * MTOP), what is the exact maximum of c at that point, and of t0 + c, so that the bound on the carry into t1 can be stated exactly rather than from one sample?"
    why: "The carry into t1 decides the output limb bound that every later field operation relies on; the record this corrects quoted a value but got its size wrong, so the maximum itself deserves an exact derivation."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does any caller of p521_fe_mul or p521_fe_sqr assume the output limb r[1] is at most M rather than M + 4096?"
    question: "The final fold of the native 9x58 multiply and square (p521/src/curves/secp521r1_field_mul.h L118 and L152) leaves the second output limb at up to M + 4096, while the other limbs are at most M. The VERIFY bound for magnitude 1 allows 2M per limb. Does any code in p521/src that consumes a fresh product or square, before normalizing it, rely on limb 1 being at most M (for example in a carry-free addition, comparison or byte serialization)?"
    why: "The record this corrects understated the excess on limb 1 by a factor of 256. Code written against the smaller figure could assume less headroom than the multiply actually leaves."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged record about the 64-bit field multiplication gives the largest value of the final carry as 0x3FFFFFFFFFFFFFEEFF, calls it smaller than 2^62, and concludes that the carry added to the second output limb is at most 16. It also says the squaring code uses its quadrupled input terms only for limbs 4 to 7.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The value the record quotes has 70 bits, so it is far larger than 2^62. Shifted right by 58 bits it is 4095, and after the final addition the carry into the second limb can reach 4096, not 16. In the squaring code, lines 130-134 of secp521r1_field_mul.h also use the quadrupled terms for limbs 1 to 3.

## Does it matter

The output is still within bounds, because the limb maximum plus 4096 is less than twice the limb maximum. The record states the margin 256 times too tightly and misdescribes the squaring terms, which would mislead anyone relying on its numbers.

## What would fix it

State that the final carry is a 70-bit value, that the carry into the second limb is at most 4096, and that the quadrupled terms are used for limbs 1 to 7.

## Words I introduce

None.

## Detailed write-up

### The task question

The task asks about the final carry fold into t0 and t1 at line 118 of the native `p521_fe_mul_inner`
(`p521/src/curves/secp521r1_field_mul.h`, blob `4a66ff61`). L117 takes `t8 = c & MTOP` and shifts `c` right by 57. L118
then computes `c += t0; t0 = c & M; t1 += (uint64_t)(c >> 58)`: the high part of the top column folds back into limb 0
(because 2^521 = 1 modulo p), and its carry goes into t1. Using the record's own maximum for c before this step,
`0x3FFFFFFFFFFFFFEEFF`, and t0 <= M = 2^58 - 1, the carry added to t1 is at most `(c + M) >> 58 = 4096`. So t1 ends at
most M + 4096, which is below 2M, and the output has magnitude 1. The same fold appears at L152 in `p521_fe_sqr_inner`.

### What the record states

GRV-081540, `where_it_broke`: "Final fold c = 0x3FFFFFFFFFFFFFEEFF produces t0 = (t0 + c) & M and t1 += (t0 + c) >> 58
<= M + 16 < 2*M". Body: "`c = 0x3FFFFFFFFFFFFFEEFF` (`< 2^62`) ... `t1 += (t0 + c) >> 58 <= M + 16 < 2*M`", and "quadrupled
terms `q_i = a_i << 2 < 2^64` (used only for `i = 4..7` ...)".

### What the source and arithmetic show

- `0x3FFFFFFFFFFFFFEEFF` has bit length 70; `>> 58` gives 4095; adding t0 <= 2^58 - 1 first gives at most 4096.
- L130-131 define `q1 = a1 << 2` through `q7 = a7 << 2`; L134 (row 0) multiplies `q1 * a8`, `q2 * a7` and `q3 * a6`.
- An earlier merged record, GRV-078916, states the correct bound ("carry into r[1] <= 4096 ... r[1] <= M + 4096").

The record's conclusion that the accumulators do not overflow 128 bits is not affected.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) found the statements while auditing merged
records. I re-read L117-118, L130-134 and L152 and redid the arithmetic myself. No upstream or contributor code was
run.
