---
id: "FND-138825"
type: "finding"
title: "Archived p521_mul64 audit follow-up cites nonexistent symbol p521_sc_mul_raw at scalar_impl.h:128-150"
summary: "In graveyard/GRV-079830.md, follow_ups[1] (lines 62-64) asks to verify carry propagation in a nonexistent function named p521_sc_mul_raw at p521/src/scalar_impl.h:128-150; lines 128-149 actually define the generic helper p521_mul_acc(acc, acc_len, a, an, b, bn), and line 150 is blank."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-107268"
lease: "LSE-155536"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Purely archival metadata and follow-up discrepancy in a merged null-result record: naming a nonexistent function misdirects future reviewers auditing scalar schoolbook multiplication, without altering libsecp521r1 runtime behavior."
claim: "graveyard/GRV-079830.md follow_ups[1] (lines 62-64) cites a nonexistent function p521_sc_mul_raw at p521/src/scalar_impl.h:128-150, whereas lines 128-149 define the generic multiply-accumulate helper p521_mul_acc and p521_sc_mul_raw does not exist anywhere in rbitcoin-org/libsecp521r1@5576d1da."
assumptions:
  - "Evaluated strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and merged graveyard/GRV-079830.md on upstream/main."
evidence: "Static inspection of p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d) lines 128-150 and repository-wide symbol search compared against graveyard/GRV-079830.md lines 62-64."
finder_confidence: 0.99
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "128-149"
    symbol: "p521_mul_acc"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L128-L149"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-079830"
    note: "Subject archived null-result record whose second follow-up cites nonexistent function p521_sc_mul_raw."
  - type: "cites"
    target: "FND-108185"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult."
prior_art: "Checked prior merged findings on COD-ext-libsecp521r1-scalar-group-ecmult (including FND-108185) and open pull requests; none report the nonexistent p521_sc_mul_raw symbol in GRV-079830."
evidence_receipts:
  - claim: "p521/src/scalar_impl.h lines 128-149 define static void p521_mul_acc (line 130) with line 150 blank, and zero occurrences of p521_sc_mul_raw exist anywhere in the pinned repository."
    method: "source"
    pin_index: 0
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
follow_ups:
  - title: "Audit p521_mul_acc carry propagation and acc_len >= an + bn precondition across all scalar_impl.h callers"
    question: "In p521/src/scalar_impl.h lines 130-149, verify that every caller of p521_mul_acc zeroes or bounds acc so the final VERIFY_CHECK(carry == 0) at line 147 cannot fail for worst-case 9-limb scalar operands."
    why: "Replaces the nonexistent p521_sc_mul_raw follow-up with the actual p521_mul_acc helper defined at lines 130-149."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit p521_u64_add3 carry-out computation inside p521_mul_acc inner loop at scalar_impl.h:137-144"
    question: "In p521/src/scalar_impl.h lines 130-149, verify that p521_u64_add3 produces exact sum and carry-out in {0, 1} so carry = hi + cout at line 139 never overflows uint64_t even when a[i] = b[j] = UINT64_MAX."
    why: "Verifies the exact carry-propagation invariant inside the real p521_mul_acc inner loop."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived null-result audit of `p521_mul64` pointer invariants in `libsecp521r1` includes a second follow-up titled `"Verify p521_sc_mul_raw carry propagation across all 18 output limbs without overflow"`, pointing to `p521/src/scalar_impl.h`, lines 128-150.

## The issue

This discrepancy is about an archived `libsecp521r1` review record, not the SHRINCS scheme itself. No function or macro named `p521_sc_mul_raw` exists anywhere in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`. Lines 128-149 of `p521/src/scalar_impl.h` define `static void p521_mul_acc(uint64_t *acc, int acc_len, const uint64_t *a, int an, const uint64_t *b, int bn)` (with line 150 blank), a generic variable-length multiply-accumulate helper rather than a fixed 18-limb function named `p521_sc_mul_raw`.

## Does it matter

The runtime library code is unaffected, so the impact is informational. However, naming a nonexistent symbol in a follow-up prompt misdirects reviewers searching the scalar source for the schoolbook multiplication helper.

## What would fix it

Update the second follow-up in the archived record to name `p521_mul_acc` and cite `p521/src/scalar_impl.h`, lines 128-149.

## Words I introduce

None.

## Detailed verification

### 1. Exact statements in `graveyard/GRV-079830.md`

- Lines 62-64 (`follow_ups[1]`):
  - `title: "Verify p521_sc_mul_raw carry propagation across all 18 output limbs without overflow"`
  - `question: "In p521/src/scalar_impl.h lines 128-150, verify that nested accumulation of p521_mul64 products into the 18-limb product array handles dual carries without losing a carry bit."`

### 2. Ground truth in `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`

- Searching the entire pinned repository yields zero occurrences of `p521_sc_mul_raw`.
- `p521/src/scalar_impl.h` (blob `8278df4baf268279963cdadd4825db7f699ccb2d`), lines 128-150:
  ```c
  128: /* Constant-time schoolbook multiply-accumulate: acc[0..an+bn-1] += a[0..an-1] * b[0..bn-1].
  129:  * Caller must zero acc before calling (or preload it with an addend). */
  130: static void p521_mul_acc(uint64_t *acc, int acc_len, const uint64_t *a, int an, const uint64_t *b, int bn) {
  ...
  147:         VERIFY_CHECK(carry == 0);
  148:     }
  149: }
  150:
  ```

### 3. Reproducible static check

```sh
git grep -n "p521_sc_mul_raw" p521/
# -> (0 matches)
nl -ba p521/src/scalar_impl.h | sed -n '128,150p'
# -> line 130 defines p521_mul_acc; line 149 closes it; line 150 is blank
```
