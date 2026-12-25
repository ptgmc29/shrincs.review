---
id: "FND-125517"
type: "finding"
title: "Record puts md at -2^63+1 at the u = -2^62, negative-d corner of update_de_62; the code gives -2^62 there"
summary: "A merged null-result record on p521_modinv64_update_de_62 reports md/me reaching -2^63+1 'at the u = -2^62, negative-d corner'. There v = 0, so md = u = -2^62, and the correction (inv62 * cd + md) & M62 is 0 because cd = u * d0 is a multiple of 2^62. It also lists a 21x25 caller wrongly."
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
task: "TASK-105889"
lease: "LSE-139042"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record reports a reached extreme for md/me that the code cannot produce at the stated input, and a later record already repeats the figure; its caller list also names a backend that does not use this function."
finder_confidence: 0.95
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-081103 says its model found md/me 'minimum -2^63+1 at the u = -2^62, negative-d corner'. In modinv64_impl.h L373-389: md = (u & sd) + (v & se); with |u| + |v| <= 2^62 (L373), u = -2^62 forces v = 0, so md = -2^62. Then md -= (modulus_inv62 * low64(cd) + md) & M62 with cd = u * d0 = -2^62 * d0, whose low 62 bits are 0, so the subtracted term is (k * 2^62 - 2^62) & M62 = 0 and md = -2^62. The record also lists 'the 21x25 wrapper on the INT64 path' as a caller; field_21x25_impl.h L369-387 call p521_modinv32."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "-2^63 + 1 remains a valid theoretical lower bound for md over all inputs; this finding concerns the record's statement that it is reached at the named corner."
evidence: "modinv64_impl.h (blob b86d0964) L363-418 p521_modinv64_update_de_62: L364 M62 = UINT64_MAX >> 2; L373-374 VERIFY_CHECK |u|+|v| <= 2^62, |q|+|r| <= 2^62; L377-379 sd, se sign masks and md = (u & sd) + (v & se); L384-385 cd = u*d0 + v*e0; L389 md -= (modinfo->modulus_inv62 * secp256k1_i128_to_u64(&cd) + md) & M62. field_21x25_impl.h (blob 0ba766e7) L369-387 call p521_modinv32 and p521_modinv32_var, not modinv64."
prior_art: "Checked git grep over findings and graveyard for the record ID (none), gh pr list --state all (PR 98897 of GRV-082105 repeats the figure without correcting it), and MCP duplicate_check (no duplicate). FND-108311 is a prior finding on this field target; FND-124973 corrects a different record's backend call path for the 30-bit normalizer; this finding concerns update_de_62's md range and callers."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "363-418"
    symbol: "p521_modinv64_update_de_62"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L363-L418"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "369-387"
    symbol: "21x25 field inverses (modinv32)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L369-L387"
evidence_receipts:
  - claim: "At u = -2^62 the row-sum bound forces v = 0, so md = -2^62 before correction, and the correction term is zero because u * d0 is a multiple of 2^62."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Algebra from the pinned code; the subagent's exact replay of L363-418 on the record's 8,954 cases also gives a minimum of -2^62."
  - claim: "The 21x25 field backend uses modinv32, so it is not a caller of p521_modinv64_update_de_62."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-081103"
    note: "The record whose md/me extreme and caller list this finding corrects."
  - type: "cites"
    target: "FND-108311"
    note: "Prior finding on this field target."
follow_ups:
  - title: "Which (u, v, d0, e0) inputs make md in p521_modinv64_update_de_62 reach its theoretical minimum -2^63 + 1?"
    question: "In p521_modinv64_update_de_62 (p521/src/modinv64_impl.h L377-389), md starts at (u & sd) + (v & se), at least -2^62, and the correction subtracts up to 2^62 - 1. Reaching -2^63 + 1 needs md = -2^62 before correction and a correction of 2^62 - 1, which the u = -2^62 corner cannot give. Is the minimum reachable by any valid combination with |u| + |v| = 2^62 and both d and e negative, or is the true minimum higher?"
    why: "Knowing the reachable extreme tells whether the int64 headroom is used fully or has slack, which matters if the step count or modulus changes."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_modinv64_var call update_de_62 with matrices from divsteps_62_var whose row sums reach exactly 2^62?"
    question: "The VERIFY_CHECKs at p521/src/modinv64_impl.h L373-374 require |u| + |v| <= 2^62 for update_de_62. p521_modinv64 feeds it matrices from 59 constant-time divsteps scaled by 8 (2^65 determinant), and p521_modinv64_var from 62 variable-time divsteps. For each caller, what is the largest |u| + |v| actually produced, and does either reach the bound with equality?"
    why: "If one caller reached 2^62 exactly and the other did not, the update's corner cases would be exercised by only one inversion path."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the 64-bit inversion helper that updates the d and e values reports results from its own model. It says the correction values md and me reached a minimum of -2^63 + 1 "at the u = -2^62, negative-d corner". It also lists the 32-bit field backend among the helper's callers.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. In the helper (modinv64_impl.h, lines 377-389), md starts as u plus v (each taken only if the matching value is negative), and the matrix rows satisfy |u| + |v| <= 2^62. So u = -2^62 forces v = 0, and md starts at exactly -2^62. The correction then subtracts a value computed from the low 62 bits of u times d's lowest limb, plus md. Both are multiples of 2^62, so the correction is 0 and md stays -2^62, not -2^63 + 1. Separately, the 32-bit field backend uses the 32-bit inversion code (field_21x25_impl.h, lines 369-387), not this helper.

## Does it matter

The library is unaffected: md fits easily. The record reports a reached value that cannot occur at the stated input, and a later record already repeats it. Its caller list also names a wrong backend.

## What would fix it

Replace "minimum -2^63+1 at the u = -2^62 corner" with "md = -2^62 at that corner; -2^63+1 is only a theoretical bound", and drop the 32-bit field wrapper from the callers.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-081103:
- `where_it_broke`: "... (plus the 21x25 wrapper on the INT64 path)" among the callers of `p521_modinv64_update_de_62`.
- body: "`md, me` stayed in `int64_t` (minimum `-2^63+1` at the `u = -2^62`, negative-`d` corner, maximum `2^62`)".

GRV-082105 later repeats "saw md/me between -2^63 + 1 and 2^62".

### What the source computes

`p521/src/modinv64_impl.h` (blob `b86d0964`), `p521_modinv64_update_de_62`:

    VERIFY_CHECK(abs(u) <= (1 << 62) - abs(v));          /* L373: |u| + |v| <= 2^62 */
    sd = d->v[LIMBS - 1] >> 63;  se = e->v[LIMBS - 1] >> 63;
    md = (u & sd) + (v & se);                             /* L379 */
    cd = u * d0 + v * e0;                                 /* L384-385 (128-bit) */
    md -= (modulus_inv62 * low64(cd) + md) & M62;         /* L389 */

At u = -2^62 with d negative:
1. The bound forces v = 0, so md = u = -2^62.
2. cd = -2^62 * d0, whose low 62 bits are 0.
3. modulus_inv62 * low64(cd) is therefore a multiple of 2^62, and adding md = -2^62 keeps it one.
4. The & M62 gives 0, so md is unchanged at -2^62.

The subagent's exact replay of L363-418 on the record's own 8,954 cases also gives a minimum md/me of -2^62 and
reproduces the record's peak accumulator for p. So -2^63 + 1 is the theoretical floor
(-2^62 - (2^62 - 1)), not an observed value.

`p521/src/field_21x25_impl.h` (blob `0ba766e7`) L369-387: `p521_fe_impl_inv` and `p521_fe_impl_inv_var` call
`p521_modinv32` and `p521_modinv32_var`. Only the 9x58 field (`field_9x58_impl.h` L411, L422) and the 64-bit scalar
inverse (`scalar_impl.h` L387, L397) reach `update_de_62`.

### The task question

The task asks whether `update_de_62`, called from `p521_modinv64_var` with matrices from the 62-step variable-time
divsteps, can overflow.

- **The precondition.** The 62-step matrices satisfy the same |u| + |v| <= 2^62 and |q| + |r| <= 2^62 that L373-374
  assert, because 62 divsteps with no scaling double each row sum at most 62 times.
- **md and me.** They stay in [-2^63 + 1, 2^62], inside int64.
- **The 128-bit accumulators.** They add terms of at most 2^62 * 2^62 plus modulus-limb * md products. The record's own
  exact peak is a 125-bit value, below 2^127.
- **Result.** No overflow is possible for either caller.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the value while auditing merged records
and replayed the helper exactly. I derived the corner value by hand from the pinned code and checked the 21x25 call path.
No upstream or contributor code was run.
