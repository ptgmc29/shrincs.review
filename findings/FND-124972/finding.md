---
id: "FND-124972"
type: "finding"
title: "Record gives peak field magnitudes 9 in Co-Z doubling and 3 in Co-Z addition; the code reaches 10 and 4"
summary: "A merged null-result record says the largest intermediate magnitude is 9 in p521_coz_dblu_ge (L278) and 3 in p521_coz_zaddu (L318). p521_fe_sub sets magnitude a + m + 1 (field_impl.h L215), so L278 sub(x3, x3, t2, 8) on a squared x3 gives 10 and L318 sub(x3, d_fe, t2, 2) gives 4."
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
task: "TASK-102003"
lease: "LSE-138280"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record tests the counter-hypothesis that subtraction magnitudes could overflow and reports maxima that are each one too low, because it drops the + 1 that p521_fe_sub adds; a reader reusing its accounting would under-count magnitudes elsewhere."
finder_confidence: 0.98
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-082903 says 'max intermediate magnitude is 9 (dblu_ge:278) and 3 (zaddu:318)'. p521_fe_sub_unchecked sets r->magnitude = a->magnitude + m + 1 (field_impl.h L215). At ecmult_impl.h L275-278, x3 = sqr(alpha) has magnitude 1 and p521_fe_sub(&x3, &x3, &t2, 8) gives 1 + 8 + 1 = 10. At L315-318, d_fe = sqr(t1) has magnitude 1 and p521_fe_sub(&x3, &d_fe, &t2, 2) gives 1 + 2 + 1 = 4. Both stay within the limit of 32."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "p521_fe_sub(r, a, b, m) is the checked macro over p521_fe_sub_unchecked, so the magnitude rule of field_impl.h L208-218 applies."
evidence: "field_impl.h (blob 9f6f1c1b) L208-218 p521_fe_sub_unchecked: VERIFY_CHECK(a->magnitude + m + 1 <= 32); r->magnitude = a->magnitude + m + 1. L256-275 mul and sqr set magnitude 1; L134-139 add_int adds 1; L234-239 mul_int multiplies by a. ecmult_impl.h (blob 013586ad) L262-296 p521_coz_dblu_ge and L298-331 p521_coz_zaddu; my trace of every operation gives maxima 10 (L278) and 4 (L318)."
prior_art: "Checked git grep over findings and graveyard for the record ID, gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate; nearest GRV-075024 and the open TASK-102003, which this finding answers). FND-124168 corrects a different record about the same Co-Z table builder; this finding concerns the magnitude accounting."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "208-218"
    symbol: "p521_fe_sub_unchecked magnitude rule"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L208-L218"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "262-331"
    symbol: "p521_coz_dblu_ge and p521_coz_zaddu"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L262-L331"
evidence_receipts:
  - claim: "p521_fe_sub produces magnitude a + m + 1."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "Tracing every operation, p521_coz_dblu_ge peaks at magnitude 10 (L278) and p521_coz_zaddu at 4 (L318); every result is weakly normalized or produced by mul/sqr before reuse."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Hand trace of the pinned blob using the wrapper rules; VERIFY builds were not run."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-082903"
    note: "The record whose magnitude maxima this finding corrects."
  - type: "cites"
    target: "FND-124168"
    note: "Corrects a different record about the same Co-Z table builder."
follow_ups:
  - title: "Does p521_coz_odd_multiples_finish keep every p521_fe_mul input at magnitude 8 or below while unwinding the Z ratios?"
    question: "p521_coz_odd_multiples_finish (p521/src/ecmult_impl.h, after L352) multiplies stored x and y coordinates by products of h_chain values to bring all odd multiples to one affine Z. The Co-Z builders leave their outputs at magnitude 1, but the finish step combines them with further products and negations. Tracing each operation with the field wrapper rules, what is the largest magnitude passed to p521_fe_mul or p521_fe_sqr there, and is it within the limit of 8?"
    why: "The multiply precondition is magnitude 8; the finish step is the next place the Co-Z values are combined and has not been traced."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Is the a = -3 tangent alpha = 3(x - 1)(x + 1) in p521_coz_dblu_ge valid for every exhaustive-order curve?"
    question: "p521_coz_dblu_ge (p521/src/ecmult_impl.h L262-296) computes alpha = 3(x - 1)(x + 1) = 3x^2 - 3, the tangent numerator for a = -3. The exhaustive-order curves in p521/src/curves/p521_exhaustive_groups.h have their own b values. Do they all use a = -3, so the same Co-Z doubling is valid there, and does any compile-time or VERIFY check tie this helper to a = -3?"
    why: "A Co-Z doubling specialised to a = -3 gives wrong points on any curve with another a; the exhaustive builds are where a different curve could be introduced."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the Co-Z table builder checks whether field subtraction magnitudes could exceed their limit. It reports that the largest intermediate magnitude is 9 in the Co-Z doubling (ecmult_impl.h, line 278) and 3 in the Co-Z addition (line 318).

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The field subtraction routine sets the result's magnitude to the first operand's magnitude plus the bound argument plus one (field_impl.h, line 215).

- **Doubling.** At line 278 the first operand is a fresh square (magnitude 1) and the bound is 8, giving 10.
- **Addition.** At line 318 the first operand is a fresh square and the bound is 2, giving 4.

The record drops the "plus one" in both places.

## Does it matter

The library is unaffected: 10 and 4 are well under the limit of 32, and both values are reduced on the next line. The record's magnitude accounting is wrong, and the same mistake would under-count elsewhere.

## What would fix it

Replace 9 with 10 and 3 with 4, and state the rule: subtraction gives a + m + 1.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-082903, counter-hypotheses: "Could `p521_fe_sub` magnitude bounds overflow in `dblu_ge` or `zaddu`? Checked every
operation: max intermediate magnitude is 9 (`dblu_ge:278`) and 3 (`zaddu:318`), well below 32".

### The magnitude rules

`p521/src/field_impl.h` (blob `9f6f1c1b`):

| operation | resulting magnitude | lines |
|---|---|---|
| `p521_fe_sub(r, a, b, m)` | a + m + 1 | L208-218 |
| `p521_fe_mul`, `p521_fe_sqr` | 1 | L256-275 |
| `p521_fe_add_int(r, k)` | r + 1 | L134-139 |
| `p521_fe_mul_int(r, k)` | r * k | L234-239 |
| `p521_fe_normalize_weak` | 1 | |

### Trace of p521_coz_dblu_ge (ecmult_impl.h, blob 013586ad, L262-296)

| line | operation | magnitude |
|---|---|---|
| 266-267 | normalize_weak x, y | 1, 1 |
| 270 | t1 = x - 1 (m = 1) | 3 |
| 271-272 | t2 = x + 1 | 2 |
| 273-274 | alpha = 3 * t1 * t2 | 3 |
| 275 | x3 = alpha^2 | 1 |
| 276-277 | t2 = 8 * beta | 8 |
| **278** | **x3 = x3 - t2 (m = 8)** | **10** |
| 279 | normalize_weak x3 | 1 |
| 286 | t1 = x1p - x3 (m = 1) | 3 |
| 287 | y3 = alpha * t1 | 1 |
| 291 | y3 = y3 - y1p (m = 1) | 3 |
| 292 | normalize_weak y3 | 1 |

### Trace of p521_coz_zaddu (L298-331)

| line | operation | magnitude |
|---|---|---|
| 306 | h = p2.x - p1.x (m = 1) | 3 |
| 314 | t1 = p2.y - p1.y (m = 1) | 3 |
| 316-317 | t2 = b + c | 2 |
| **318** | **x3 = d - t2 (m = 2)** | **4** |
| 319 | normalize_weak x3 | 1 |
| 320, 322, 324 | other subtractions (m = 1) on magnitude-1 inputs | 3 |

### The task question

The task asks whether t1 and alpha stay within the multiply bound at L286-287 and whether y3 ends at magnitude 1.

- **Inputs to the multiply.** t1 = x1p - x3 with both inputs at magnitude 1 and m = 1 has magnitude 3, not 2 as the
  task assumes. alpha is 3.
- **Within bounds.** `p521_fe_mul` accepts up to magnitude 8, so both are fine.
- **Output.** y3 = alpha * t1 has magnitude 1. Subtracting y1p (m = 1) gives 3, and `p521_fe_normalize_weak` at L292
  brings y3 back to 1.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the maxima while auditing merged
records. I traced each operation in the pinned blobs by hand using the wrapper rules. No upstream or contributor code
was run.
