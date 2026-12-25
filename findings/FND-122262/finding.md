---
id: "FND-122262"
type: "finding"
title: "First normalize pass can add up to 63 to the top limb, not the at most +1 a merged record states"
summary: "A merged null-result record says the first normalize carry pass adds at most +1 to the top limb (9x58: t8 <= 2^57). At 5576d1da a legal magnitude-32 input makes the library's own pass produce t8 = 2^57 + 62 (9x58) and t[20] = 2^21 + 62 (21x25): a carry of 63. Safety still holds."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-099006"
lease: "LSE-134591"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete error in a merged record's stated carry mechanism that can mislead an implementer reasoning about top-limb headroom. No runtime defect: the code checks the looser bound (t8 >> 58) == 0 and (t[20] >> 22) == 0, which hold."
finder_confidence: 0.98
targets:
  - "GRV-081380"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-081380 (summary: 'bounding post-fold carry into top limb to <= 1'; where_it_broke: 'produces at most a single carry (+1) into t_top'; body: 'carry ripple into t8 adds at most 1, so t8 <= P521_FE_TOPM + 1 = 2^57', and the same '+1' for t[20]) misstates the first-pass carry into the top limb. At commit 5576d1da the input n[0..7] = 64M, n[8] = TOPM, which is within the magnitude-32 contract of p521_fe_impl_verify, gives a post-pass top limb of 2^57 + 62 in the 9x58 pass (the same pass in normalize, normalize_var and normalize_weak). The 21x25 input n[0..19] = 64M, n[20] = TOPM gives t[20] = 2^21 + 62. Each is a carry of 63 into the top limb."
assumptions:
  - "Magnitude-32 limits are d[i] <= 64M and d[top] <= 64*TOPM per p521_fe_impl_verify (field_9x58_impl.h L19-26; the 21x25 verify is analogous)."
  - "p521_fe_impl_normalize_weak runs the same first pass as normalize and normalize_var (9x58 L87-97 vs L49-58 and L108-117) and stores the top limb without the final mask, so it exposes the post-pass value. Only the pinned library's own source was compiled and run, from a local clone at 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "A harness built from the pinned source with -DVERIFY, ASan and UBSan (evidence/pass1_9x58.c, evidence/pass1_21x25.c) ran the real p521_fe_normalize_weak, p521_fe_normalize and p521_fe_normalize_var. 9x58: extreme input gives t8 = 2^57 + 62; over 1,000,002 magnitude-32 inputs the largest post-pass t8 was 2^57 + 62 and the largest carry from t7 was 63, and normalize matched normalize_var everywhere. 21x25 (-DUSE_FORCE_WIDEMUL_INT64): t[20] = 2^21 + 62. Output: evidence/output.txt."
prior_art: "Corrects merged GRV-081380 (answering TASK-094292). Consistent with GRV-076906, whose static first-pass bound p + 63*2^464 already implies carries up to 63, and with GRV-078031 (t0 reaches UINT64_MAX at magnitude 32). Distinct from FND-108872 (21x25 mul/sqr scratch clearing). No FND targets GRV-081380. The same correction is noted, as a side result, in this author's null result GRV-081950 (TASK-086114, open PR), which answers a different question."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "19-137"
    symbol: "p521_fe_impl_verify; first pass in p521_fe_impl_normalize (L49-61), p521_fe_impl_normalize_weak (L84-101), p521_fe_impl_normalize_var (L108-119)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L19-L137"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "41-80"
    symbol: "21x25 p521_fe_impl_normalize (first pass L46-55) and p521_fe_impl_normalize_weak"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L41-L80"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58.h"
    blob: "f674335c7fd63473cfa05f61854f4f1e20b59d88"
    lines: "12-14"
    symbol: "P521_FE_M, P521_FE_TOPM (9x58)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58.h#L12-L14"
evidence_receipts:
  - claim: "In the 9x58 build the library's own first pass gives t8 = 2^57 + 62 for n[0..7] = 64M, n[8] = TOPM (magnitude 32), i.e. a carry of 63 into the top limb."
    pin_index: 0
    method: "runner"
    result: "contradicts"
    limitations: "Own harness on the pinned source (local build, VERIFY, ASan, UBSan); the post-pass value is read through p521_fe_normalize_weak, which runs the same pass."
    evidence_path: "findings/FND-122262/evidence/output.txt"
  - claim: "In the 21x25 build the same construction gives t[20] = 2^21 + 62."
    pin_index: 1
    method: "runner"
    result: "contradicts"
    limitations: "One extreme input in the INT64 build; no random sweep in that backend."
    evidence_path: "findings/FND-122262/evidence/pass1_21x25.c"
  - claim: "The code's own checks, (t8 >> 58) == 0 and (t[20] >> 22) == 0, hold for these inputs, so no runtime defect follows."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "VERIFY build; release builds compile the checks out but run the same arithmetic."
    evidence_path: "findings/FND-122262/evidence/pass1_9x58.c"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-081380"
  - type: "cites"
    target: "GRV-076906"
  - type: "cites"
    target: "GRV-078031"
  - type: "cites"
    target: "FND-108872"
follow_ups:
  - title: "Do p521_fe_normalizes_to_zero and _var classify 0 and p correctly when the first-pass top limb reaches 2^57 + 62?"
    question: "At magnitude 32 the first carry pass can leave the top limb at 2^57 + 62 (9x58) or 2^21 + 62 (21x25). p521_fe_impl_normalizes_to_zero and normalizes_to_zero_var run a similar pass and then test for 0 and p. For inputs equal to 0 or p in value but built at that extreme (n[0..7] = 64M, n[8] = TOPM plus adjustments), do both functions return 1 exactly when value mod p == 0, in both backends?"
    why: "Zero tests feed point-at-infinity and equality decisions. They are the other consumers of this first pass, and the worst case has not been tested there."
    targets: ["COD-ext-libsecp521r1-field-safegcd", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Is any 21x25 first-pass step at zero headroom at magnitude 32, as t0 is in 9x58?"
    question: "In 9x58, pass 1 brings t0 to exactly 2^64 - 1 at magnitude 32. In 21x25, t[0] + x reaches at most 64*(2^25 - 1) + 63 = 2^31 - 1 in a uint32_t. Which 21x25 normalize, normalize_weak or normalizes_to_zero step has the least headroom at magnitude 32, and is any exactly at 2^32 - 1?"
    why: "The two backends have different word sizes and headroom. Finding the tightest 21x25 step tells maintainers where a future magnitude increase would first wrap in 32-bit builds."
    targets: ["COD-ext-libsecp521r1-field-safegcd", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An earlier null-result record on `libsecp521r1` says that when the field
code folds the bits above the top limb back into the bottom limb and
ripples the carries upward, at most one extra unit reaches the top limb.
For the 64-bit build it concludes that the top limb is then at most
`2^57`, and it says the same for the 32-bit build.

## The issue

This is a discrepancy in an earlier record, not a defect in the library.
For inputs that are not yet reduced, which the library explicitly allows,
each lower limb can hold up to 64 times its normal size. Each carry passed
upward can then be as large as 63. An allowed input of that kind makes the
library's own first pass leave the top limb at `2^57 + 62` in the 64-bit
build and at `2^21 + 62` in the 32-bit build, so the carry into the top
limb is 63, not at most 1.

## Does it matter

The code stays correct. It checks only that the top limb stays below
twice the stated bound, which holds. The record's mechanism is still
wrong: a reader who trusts the "+1" bound could tighten that check, or
reason about headroom with it, and break reduction for high-magnitude
inputs.

## What would fix it

State that the first pass can add up to 63 to the top limb at the maximum
allowed magnitude, giving `2^57 + 62` (64-bit) and `2^21 + 62` (32-bit),
and that safety rests on the checked bound below `2^58` and `2^22`.

## Words I introduce

- Magnitude: the library's measure of how far a field element's limbs may
  exceed their reduced size; at magnitude 32 each lower limb may be up to
  64 times the limb mask.
- First pass: the fold-and-carry loop at the start of the normalize
  functions.

---

## Detailed verification

### 1. Direct answer to TASK-099006

Yes, the 7 bits above `P521_FE_TOPM` in `n[8]` (`field_9x58.h` L13-14) are
enough. The verify contract caps the top limb at `64 * TOPM < 2^63`, which
fits `uint64_t` with one bit to spare. The fold takes at most 63 from bits
57 and up, and after the first pass the top limb is at most `2^57 + 62`,
below the `2^58` that L61 and L119 check. The 21x25 top limb has 11 bits of
room and ends at most at `2^21 + 62`, below the checked `2^22`.

### 2. The false statements in the earlier record

- Summary: "bounding post-fold carry into top limb to <= 1".
- where_it_broke: "Folding x = t_top >> top_bits into t0 and rippling carries
  produces at most a single carry (+1) into t_top".
- Body (9x58): "carry ripple into `t8` adds at most `1`, so
  `t8 <= P521_FE_TOPM + 1 = 2^57`"; body (21x25): "carry ripple adds at most
  `1` into `t[20]`".

### 3. Measurement (pinned source, VERIFY, ASan, UBSan)

```
extreme A (n[0..7]=64M, n[8]=TOPM): t8 after pass 1 = 2^57 + 62
max t8 after pass 1 = 2^57 + 62 (bound 2^58 - 1 holds: 1); max carry from t7 into t8 = 63; normalize vs normalize_var limb mismatches = 0
21x25 extreme (n[0..19]=64M, n[20]=TOPM): t[20] after pass 1 = 2^21 + 62; (t[20] >> 22) == 0: 1; normalize == normalize_var: 1
```

The 9x58 sweep covered 1,000,002 magnitude-32 inputs. The full output is
in `evidence/output.txt`.
