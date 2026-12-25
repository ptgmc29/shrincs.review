---
id: "FND-138949"
type: "finding"
title: "Archived scalar_inverse audit cites nonexistent p521_fe_inverse and misstates from_signed62/modinv64 lines"
summary: "In graveyard/GRV-086040.md, follow_ups[0] twice cites nonexistent symbol p521_fe_inverse (real symbol is p521_fe_inv at field_impl.h:306), and frontmatter cites from_signed62 as scalar_impl.h:372-380 (actual 368-381) and p521_modinv64 as modinv64_impl.h:491-535 (closes at 534; 535 is blank)."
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
task: "TASK-107258"
lease: "LSE-155655"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Purely archival metadata and line-citation discrepancy in a merged null-result record: naming a nonexistent field-inversion symbol and misstating function line bounds misleads follow-up reviewers without affecting libsecp521r1 runtime behavior."
claim: "graveyard/GRV-086040.md follow_ups[0] twice cites nonexistent symbol p521_fe_inverse (real API is p521_fe_inv at p521/src/field_impl.h:306-314), and its narrative cites p521_scalar_from_signed62 as lines 372-380 (actual 368-381, omitting the declaration and v0..v8 loads) and p521_modinv64 as lines 491-535 (closes at 534)."
assumptions:
  - "Evaluated strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and merged graveyard/GRV-086040.md on upstream/main."
evidence: "Static inspection of p521/src/field_impl.h (blob 9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46) lines 305-315, p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d) lines 368-381, and p521/src/modinv64_impl.h (blob b86d096474e36aac0f0ac0b19f8201af70af7ffb) lines 491-535."
finder_confidence: 0.99
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-field-safegcd"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "305-315"
    symbol: "p521_fe_inv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L305-L315"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "368-381"
    symbol: "p521_scalar_from_signed62"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L368-L381"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-086040"
    note: "Subject archived null-result record citing nonexistent p521_fe_inverse and misstating from_signed62 and modinv64 line bounds."
  - type: "cites"
    target: "FND-108185"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult."
  - type: "cites"
    target: "FND-107468"
    note: "Prior merged finding on COD-ext-libsecp521r1-field-safegcd."
prior_art: "Checked prior merged findings on COD-ext-libsecp521r1-scalar-group-ecmult (including FND-108185) and COD-ext-libsecp521r1-field-safegcd (including FND-107468) and open pull requests; none report the nonexistent p521_fe_inverse symbol and line-span errors in GRV-086040."
evidence_receipts:
  - claim: "p521/src/field_impl.h defines p521_fe_inv (lines 306-314) and p521_fe_impl_inv (line 305), with zero occurrences of p521_fe_inverse anywhere in rbitcoin-org/libsecp521r1@5576d1da."
    method: "source"
    pin_index: 0
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
  - claim: "p521_scalar_from_signed62 spans p521/src/scalar_impl.h:368-381 (not 372-380), and p521_modinv64 spans p521/src/modinv64_impl.h:491-534 (line 535 is blank)."
    method: "source"
    pin_index: 1
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
follow_ups:
  - title: "Audit p521_fe_inv delegation to p521_modinv64 and p521_modinv32 across both field backends"
    question: "In p521/src/field_impl.h (lines 305-315), field_9x58_impl.h (lines 406-416), and field_21x25_impl.h, verify that p521_fe_inv delegates exclusively to constant-time p521_modinv64 / p521_modinv32 and never calls _var."
    why: "Replaces the nonexistent p521_fe_inverse follow-up with the actual field inversion entrypoint p521_fe_inv."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit p521_scalar_from_signed62 limb reassembly and upper-bit bounds at scalar_impl.h:368-381"
    question: "In p521/src/scalar_impl.h lines 368-381, verify that p521_scalar_from_signed62 reconstructs all 521 scalar bits without sign-extension corruption when a->v[0..8] are normalized in [0, 2^62)."
    why: "Covers the full p521_scalar_from_signed62 body (lines 368-381) including the signed-to-unsigned limb casts at lines 369-371."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived null-result audit of `p521_scalar_inverse` includes a follow-up asking twice whether `p521_fe_inverse` is constant-time in both widths and delegates only to constant-time inversion entry points. In its summary of what was inspected, it also cites `from_signed62` as `p521/src/scalar_impl.h`, lines 372-380, and `p521_modinv64` as `p521/src/modinv64_impl.h`, lines 491-535.

## The issue

This discrepancy is about an archived `libsecp521r1` review record, not the SHRINCS scheme itself. In `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`, no symbol named `p521_fe_inverse` exists anywhere in the repository; the constant-time field inversion wrapper is `p521_fe_inv` (`p521/src/field_impl.h`, lines 306-314), delegating to `p521_fe_impl_inv`. Additionally, `p521_scalar_from_signed62` spans lines 368-381 of `p521/src/scalar_impl.h` (citing 372-380 omits the signature, the `int64_t`-to-`uint64_t` limb casts at lines 369-371, and the closing brace at line 381), and `p521_modinv64` closes at line 534 of `p521/src/modinv64_impl.h` (line 535 is blank).

## Does it matter

The runtime library code is unaffected, so the impact is informational. However, naming a nonexistent symbol in a follow-up question and misstating function bounds misdirects future reviewers checking field inversion and signed-limb unpacking.

## What would fix it

Replace `p521_fe_inverse` with `p521_fe_inv` in the follow-up, and update the line ranges in the archived record to `scalar_impl.h:368-381` for `p521_scalar_from_signed62` and `modinv64_impl.h:491-534` for `p521_modinv64`.

## Words I introduce

None.

## Detailed verification

### 1. Exact statements in `graveyard/GRV-086040.md`

- Lines 63-64 (`follow_ups[0]`):
  - `title: "p521_fe_inverse constant-time in both widths?"`
  - `question: "Does p521_fe_inverse delegate only to the constant-time modinv entry points, never _var?"`
- `what_was_tried`: `p521_modinv64 (modinv64_impl.h 491-535)`
- `where_it_broke`: `from_signed62 (372-380)`

### 2. Ground truth in `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`

1. **`p521/src/field_impl.h:305-314`**: zero occurrences of `p521_fe_inverse` in the repository; the real function is `p521_fe_inv` (lines 306-314) calling `p521_fe_impl_inv`.
2. **`p521/src/scalar_impl.h:368-381`**:
   ```c
   368: static void p521_scalar_from_signed62(p521_scalar *r, const p521_modinv64_signed62 *a) {
   369:     uint64_t v0 = (uint64_t)a->v[0], v1 = (uint64_t)a->v[1], v2 = (uint64_t)a->v[2];
   370:     uint64_t v3 = (uint64_t)a->v[3], v4 = (uint64_t)a->v[4], v5 = (uint64_t)a->v[5];
   371:     uint64_t v6 = (uint64_t)a->v[6], v7 = (uint64_t)a->v[7], v8 = (uint64_t)a->v[8];
   ...
   380:     r->d[8] =  v8 >> 16;
   381: }
   ```
3. **`p521/src/modinv64_impl.h:491-534`**: `p521_modinv64` closes at line 534; line 535 is blank.

### 3. Reproducible static check

```sh
git grep -n "p521_fe_inverse" p521/
# -> (0 matches)
nl -ba p521/src/field_impl.h | sed -n '305,315p'
nl -ba p521/src/scalar_impl.h | sed -n '368,381p'
nl -ba p521/src/modinv64_impl.h | sed -n '530,536p'
```
