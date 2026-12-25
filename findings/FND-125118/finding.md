---
id: "FND-125118"
type: "finding"
title: "Record's sub2 limb bounds at m = 15 assume a normalized first operand and reuse the low-limb minimum at top"
summary: "A merged null-result record bounds p521_fe_sub2_unchecked at m = 15 with a at magnitude 1: 21x25 low limbs at most 63M = 2,113,929,153, top limb in [67,108,862, 132,120,513], 9x58 low limbs below 63M. Magnitude-1 limbs may be 2M, so low limbs reach 64M and the top limb spans [2 TOPM, 64 TOPM]."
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
task: "TASK-104639"
lease: "LSE-138486"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record's wrap-margin figures for the fused double subtraction are offered as the reason no limb can wrap; the maximum is understated and the top-limb range is copied from the low limbs, so the stated margins are not the real ones."
finder_confidence: 0.96
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-082840 says that at m = 15 with a magnitude at most 1 and b magnitude 15, 21x25 low limbs reach at most 2,113,929,153, limb 20 stays between 67,108,862 and 132,120,513, and 9x58 low limbs stay 'below 63*(2^58-1)'. p521_fe_impl_verify allows magnitude-1 unnormalized limbs up to 2M (top 2 TOPM). With k = 62 the low-limb maximum is 2M + 62M = 64M (2,147,483,584 in 21x25; 2^64 - 64 in 9x58) and the top limb lies in [62 TOPM - 60 TOPM, 2 TOPM + 62 TOPM] = [4,194,302, 134,217,664] in 21x25."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "Operand limbs satisfy the VERIFY bound for their magnitude (2 * magnitude * M, top 2 * magnitude * TOPM, normalized 1 * M)."
evidence: "field_impl.h (blob 9f6f1c1b) L220-231 sub2 wrapper: m in [0, 15], b magnitude <= m, a->magnitude + 2m + 1 <= 32. field_21x25_impl.h (blob 0ba766e7) L235-240 and field_9x58_impl.h (blob 9add48b4) L306-314: k = 2(2m + 1), r->n[i] = a->n[i] + M*k - (b->n[i] << 1), top with TOPM*k. My python3 -I model at m = 15 (k = 62), a magnitude 1, b magnitude 15: 21x25 low [67,108,862, 2,147,483,584] = [2M, 64M], top [4,194,302, 134,217,664]; 9x58 low [2M, 64M] = up to 2^64 - 64, top [2 TOPM, 64 TOPM]. All within 32/64 bits and nonnegative."
prior_art: "Checked git grep over findings and graveyard for the record ID, gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate). FND-108311 is a prior finding on this field target; FND-125050 corrects a different record's limb bound that likewise used M instead of 2M for unnormalized magnitude-1 values."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "220-231"
    symbol: "p521_fe_sub2_unchecked wrapper checks"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L220-L231"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "15-25"
    symbol: "21x25 limb bound 2 * magnitude * M"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L15-L25"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "235-241"
    symbol: "21x25 p521_fe_impl_sub2_unchecked"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L235-L241"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "306-314"
    symbol: "9x58 p521_fe_impl_sub2_unchecked"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L306-L314"
evidence_receipts:
  - claim: "The wrapper requires m <= 15, b magnitude <= m and a->magnitude + 2m + 1 <= 32, so at m = 15 a must have magnitude at most 1."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob; VERIFY builds were not run."
  - claim: "A magnitude-1 unnormalized operand may have limbs up to 2M and top limb up to 2 TOPM."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the VERIFY bound."
  - claim: "At m = 15 the 21x25 low limbs range over [2M, 64M] and the top limb over [2 TOPM, 64 TOPM], all within 32 bits and nonnegative."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "My own python3 -I bound model; the C was not run."
  - claim: "The 9x58 low limbs reach 64M = 2^64 - 64, not below 63M, and stay within 64 bits."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "My own python3 -I bound model."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-082840"
    note: "The record whose sub2 limb bounds this finding corrects."
  - type: "cites"
    target: "FND-108311"
    note: "Prior finding on the same field target."
follow_ups:
  - title: "Does any caller reach the 9x58 sub2 low-limb maximum 2^64 - 64, which leaves only 63 of headroom?"
    question: "At m = 15 with a magnitude-1 unnormalized first operand, p521_fe_impl_sub2_unchecked (p521/src/field_9x58_impl.h L306-314) can produce a low limb of 64 * (2^58 - 1) = 2^64 - 64. Which callers of p521_fe_sub2 use m = 15, or any m with a->magnitude + 2m + 1 = 32, and can their a operand be unnormalized with limbs near 2M, so that only 63 values of headroom remain below 2^64?"
    why: "A limb that close to 2^64 leaves no room for any later addition before normalization; knowing whether a caller reaches it decides whether the wrapper's magnitude limit is tight in practice."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do the 21x25 sub2 limbs at 64M (just below 2^31) stay safe when a later p521_fe_add adds another operand?"
    question: "In the 21x25 backend a sub2 result at m = 15 can have low limbs of 64 * (2^25 - 1), about 2^31, and magnitude 32. The field add wrapper (p521/src/field_impl.h) refuses to add to a magnitude-32 value, but for smaller m the result plus a later addend could approach 2^32. For the actual callers of p521_fe_sub2, what is the largest limb value reached by the sub2 result plus the next p521_fe_add or p521_fe_add_int before normalization, and is it below 2^32?"
    why: "The 32-bit layout has the least headroom; chaining an add after a high-magnitude sub2 is where a 32-bit limb could first come close to wrapping."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the fused double-subtraction in the field code gives the extreme limb values at the largest allowed multiplier (m = 15), with the first operand at magnitude at most 1. For the 32-bit layout it gives low limbs of at most 2,113,929,153 and a top limb between 67,108,862 and 132,120,513. For the 64-bit layout it says low limbs stay below 63 times the limb mask.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The library allows a magnitude-1 value that is not fully normalized to have limbs up to twice the mask (field_21x25_impl.h, lines 15-25). The record assumed at most one mask.

- **Low limbs.** With the subtraction constant of 62 masks (lines 235-240), they reach 64 masks: 2,147,483,584 in the 32-bit layout, and 2^64 - 64 in the 64-bit layout, not below 63 masks.
- **Top limb.** It ranges from 2 to 64 times the top mask (4,194,302 to 134,217,664). The record's lower figure is the low-limb minimum.

## Does it matter

The library is unaffected: every value stays within 32 or 64 bits and is never negative. The record's margins are wrong, and in the 64-bit layout the true headroom is only 63.

## What would fix it

Replace the figures with low limbs in [2M, 64M] and the top limb in [2 TOPM, 64 TOPM] for both layouts.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-082840: "At the maximal valid `m=15`, `k=62`. For 21x25 low limbs, `P521_FE_M*k = 2,080,374,722` ... With `a` magnitude at
most 1 and `b` magnitude 15, the expression ... has a positive lower bound and a maximum of `2,113,929,153` ... For limb
20, `P521_FE_TOPM*k = 130,023,362`; the corresponding extreme values remain between `67,108,862` and `132,120,513`".
For 9x58: "With `m=15`, the largest low-limb expression is below `63*(2^58-1) < 2^64`".

### What the source has

- **Wrapper.** `p521/src/field_impl.h` (blob `9f6f1c1b`) L220-231: m in [0, 15], b magnitude <= m,
  a->magnitude + 2m + 1 <= 32, result magnitude a->magnitude + 2m + 1.
- **Limb bound.** `p521/src/field_21x25_impl.h` (blob `0ba766e7`) L15-25: limbs <= M * m', top <= TOPM * m', with
  m' = 1 if normalized, else 2 * magnitude.
- **The subtraction.** L235-240, `k = 2(2m + 1)`, `r->n[i] = a->n[i] + M*k - (b->n[i] << 1)`, top limb with TOPM * k.
  The 9x58 version (`field_9x58_impl.h`, blob `9add48b4`, L306-314) is the same with 64-bit limbs.

At m = 15 (k = 62), a magnitude 1 (limbs <= 2M) and b magnitude 15 (limbs <= 30M), from my `python3 -I` model:

| layout | quantity | record | correct |
|---|---|---|---|
| 21x25 | low limb max | 2,113,929,153 (63M) | 2,147,483,584 (64M) |
| 21x25 | low limb min | positive | 67,108,862 (2M) |
| 21x25 | top limb min | 67,108,862 | 4,194,302 (2 TOPM) |
| 21x25 | top limb max | 132,120,513 | 134,217,664 (64 TOPM) |
| 9x58 | low limb max | "below 63M" | 64M = 2^64 - 64 |

All values are nonnegative and below 2^32 (21x25) or 2^64 (9x58), so the record's no-wrap conclusion stands.

### The task question

The task asks whether the wrapper rejects a->magnitude >= 2 when m = 15, and whether a result of magnitude 32 bounds every
limb.

- **Rejection.** `VERIFY_CHECK(a->magnitude + 2 * m + 1 <= 32)` at L226 gives a->magnitude <= 1 for m = 15, so
  magnitude 2 or more fails the check in VERIFY builds.
- **Result bound.** The result's magnitude is 32, so its limb bound is 64M (top 64 TOPM). The maximum above is exactly
  64M and 64 TOPM, so the post-condition holds with equality. In release builds the wrapper checks are compiled out and
  the bound relies on callers.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the figures while auditing merged
records. I re-derived them from the pinned wrapper, limb bounds and subtraction bodies with my own `python3 -I` model. No
upstream or contributor code was run.
