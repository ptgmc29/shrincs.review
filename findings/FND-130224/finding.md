---
id: "FND-130224"
type: "finding"
title: "wNAF recoding review wrongly equates HALF_N to 2^520 - 1 and cites line 72 of 71-line secp521r1.h"
summary: "An archived libsecp521r1 review repeats three times that HALF_N equals 2^520 - 1 and cites p521/src/curves/secp521r1.h lines 50-72, but P521_SC_HALF_N = (n-1)/2 is strictly smaller than 2^520 - 1 by a 258-bit offset and the file ends at line 71."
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
task: "TASK-100995"
lease: "LSE-144858"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-084821 asserts three times (lines 49, 131, and 201) that HALF_N = 2^520 - 1 and cites p521/src/curves/secp521r1.h lines 50-72 (line 31); in the pinned header, P521_SC_HALF_N = (n - 1) / 2 is strictly less than 2^520 - 1 by a 258-bit offset so 2^520 - 1 is a high scalar, and secp521r1.h has only 71 lines."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "GRV-084821"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "59-71"
    symbol: "P521_SC_HALF_N"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L59-L71"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "28-34"
    symbol: "SECP256K1_WIDEMUL_INT64"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field.h#L28-L34"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25.h"
    blob: "7df9ca939b4d3f6d0ea38cefe04d568396827117"
    lines: "12-14"
    symbol: "P521_FE_M, P521_FE_TOPM"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25.h#L12-L14"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58.h"
    blob: "f674335c7fd63473cfa05f61854f4f1e20b59d88"
    lines: "12-14"
    symbol: "P521_FE_M, P521_FE_TOPM"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58.h#L12-L14"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-084821"
    note: "Archived null-result record equating HALF_N to 2^520 - 1 three times and citing p521/src/curves/secp521r1.h lines 50-72 in a 71-line file."
  - type: "cites"
    target: "GRV-071149"
    note: "Prior libsecp521r1 field/SafeGCD review record."
  - type: "cites"
    target: "FND-107468"
    note: "Prior finding on COD-ext-libsecp521r1-field-safegcd; this record addresses an independent mathematical and line-range discrepancy in GRV-084821 plus field.h mask dispatch."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Clean-room Python integer arithmetic on P521_SC_N and P521_SC_HALF_N from p521/src/curves/secp521r1.h line 62 and line 65 proves (2^520 - 1) - P521_SC_HALF_N = 0x2d73cbc3e206834ca4019ff5b847b2d17e2251b23bb31dc28a2482470b763cdfb (258 bits), so 2^520 - 1 > P521_SC_HALF_N; direct line count confirms secp521r1.h has 71 lines. Separately, field.h lines 28-34 dispatch P521_FE_M/P521_FE_TOPM to field_21x25.h (0x01ffffffUL, 0x001fffffUL) under INT64 and field_9x58.h (0x03ffffffffffffffULL, 0x01ffffffffffffffULL) under INT128."
prior_art: "Checked upstream/main findings and graveyard records (including FND-107468 and GRV-071149) plus MCP duplicate_check; no existing finding reports GRV-084821's false HALF_N = 2^520 - 1 identity or out-of-bounds line 72 citation in secp521r1.h."
severity_argument: "Informational record discrepancy: libsecp521r1 defines P521_SC_HALF_N accurately as (n - 1) / 2 in secp521r1.h line 65, so there is no library bug, only repeated mathematical error and an out-of-bounds line reference in GRV-084821."
evidence_receipts:
  - claim: "P521_SC_HALF_N = (n - 1) / 2 in p521/src/curves/secp521r1.h line 65 is strictly less than 2^520 - 1 by 0x2d73cbc3e206834ca4019ff5b847b2d17e2251b23bb31dc28a2482470b763cdfb, and secp521r1.h ends at line 71."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "p521/src/field.h lines 28-34 select field_21x25.h (P521_FE_M = 0x01ffffffUL, P521_FE_TOPM = 0x001fffffUL) under SECP256K1_WIDEMUL_INT64 and field_9x58.h (0x03ffffffffffffffULL, 0x01ffffffffffffffULL) under SECP256K1_WIDEMUL_INT128."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static header inspection at commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Does field_21x25 weak normalization keep limbs within P521_FE_M and P521_FE_TOPM?"
    question: "In p521/src/field_21x25_impl.h, verify whether p521_fe_normalize_weak keeps every limb bounded by P521_FE_M (25 bits) and P521_FE_TOPM (21 bits) after folding top-limb carry back into limb 0."
    why: "Confirms the 21x25 weak-normalization carry fold cannot overflow downstream multiplication or squaring inputs."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_scalar_is_high compare all nine limbs against P521_SC_HALF_N accurately?"
    question: "In p521/src/scalar_impl.h, audit p521_scalar_is_high for scalars whose top four 64-bit limbs equal 2^520 - 1 while limbs 0 through 4 bracket P521_SC_HALF_N (such as HALF_N, HALF_N + 1, and 2^520 - 1)."
    why: "Because the top four words of P521_SC_HALF_N match 2^520 - 1 while words 0 through 4 are strictly smaller, any comparison error in the lower five words would misclassify scalars in that interval."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` review titled "Null result: wNAF recoding in p521_ecmult guards carry into bit 521; wnaf[521] never written, exit carry 0", the text equates `HALF_N` to `2^520 - 1` three times (lines 49, 131, and 201), citing `p521/src/curves/secp521r1.h` line 65. It also states at line 31 that it read `p521/src/curves/secp521r1.h` lines 50 through 72.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library or the SHRINCS scheme. First, the P-521 curve order `n` is strictly less than `2^521 - 1`, so `P521_SC_HALF_N = (n - 1) / 2` is strictly smaller than `2^520 - 1` by a 258-bit offset; `2^520 - 1` is actually a high scalar that gets negated. Second, `p521/src/curves/secp521r1.h` ends at line 71, so line 72 does not exist.

## Does it matter

Impact is informational only for the library itself, which defines `P521_SC_HALF_N` accurately. However, reusing `s = 2^520 - 1` as an unnegated `HALF_N` test boundary misclassifies a high scalar, and citing line 72 breaks automated line-range lookups.

## What would fix it

Replace the three `HALF_N = 2^520 - 1` claims with `(n - 1) / 2` from `p521/src/curves/secp521r1.h` line 65 (noting `HALF_N < 2^520 - 1`), and change lines 50-72 to lines 50-71.

## Words I introduce

None.

## Detailed Technical Verification

### 1. Answer to Assigned Task (`TASK-100995`)

`TASK-100995` asks whether `p521/src/field.h` defines `P521_FE_M = 0x1ffffff` and `P521_FE_TOPM = 0x1fffff` for 521 bits.

At `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`:
- `p521/src/field.h` (`blob=efe0d041af7df28dacd3845e060377612aa9033d`, lines 28-34) dispatches by wide-multiplication macro:
  - Under `SECP256K1_WIDEMUL_INT64`, it includes `field_21x25.h` (`blob=7df9ca939b4d3f6d0ea38cefe04d568396827117`), where lines 13-14 define `P521_FE_M = 0x01ffffffUL` (25 bits) and `P521_FE_TOPM = 0x001fffffUL` (21 bits; `20 * 25 + 21 = 521`).
  - Under `SECP256K1_WIDEMUL_INT128`, it includes `field_9x58.h` (`blob=f674335c7fd63473cfa05f61854f4f1e20b59d88`), where lines 13-14 define `P521_FE_M = 0x03ffffffffffffffULL` (58 bits) and `P521_FE_TOPM = 0x01ffffffffffffffULL` (57 bits; `8 * 58 + 57 = 521`).

### 2. Objective Discrepancies in `graveyard/GRV-084821.md`

#### A. False Mathematical Identity `HALF_N = 2^520 - 1` (Three Occurrences)

`graveyard/GRV-084821.md` repeats `HALF_N = 2^520 - 1` at:
- Line 49 (`reusable_parts`): `is strict (a > HALF_N = 2^520 - 1), so after L146-149 the recoded s <= 2^520 - 1`
- Line 131 (`follow_ups[0].question`): `s = HALF_N = 2^520-1, s = HALF_N+1, s = n-1`
- Line 201 (`## Reusable parts`): `- HALF_N = 2^520 - 1 (secp521r1.h L65, top word 0xff)`

In `p521/src/curves/secp521r1.h` (`blob=76a696973965b6a16b1ebf3c4aab824aba6760aa`), lines 62 and 65 define:
```c
#define P521_SC_N      {0xbb6fb71e91386409ULL, 0x3bb5c9b8899c47aeULL, 0x7fcc0148f709a5d0ULL, 0x51868783bf2f966bULL, 0xfffffffffffffffaULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL, 0x00000000000001ffULL}
#define P521_SC_HALF_N {0x5db7db8f489c3204ULL, 0x1ddae4dc44ce23d7ULL, 0xbfe600a47b84d2e8ULL, 0x28c343c1df97cb35ULL, 0xfffffffffffffffdULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL, 0xffffffffffffffffULL, 0x00000000000000ffULL} /* (n - 1) / 2 */
```

Clean-room Python verification (`python3 -I`):
```python
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
HALF_N = (N - 1) // 2
POW520_M1 = (1 << 520) - 1
assert HALF_N == 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffd28c343c1df97cb35bfe600a47b84d2e81ddae4dc44ce23d75db7db8f489c3204
assert POW520_M1 - HALF_N == 0x2d73cbc3e206834ca4019ff5b847b2d17e2251b23bb31dc28a2482470b763cdfb
assert (POW520_M1 - HALF_N).bit_length() == 258
assert POW520_M1 > HALF_N
```
Because `2^520 - 1 > P521_SC_HALF_N`, `p521_scalar_is_high(2^520 - 1)` evaluates to `1` (high), so `2^520 - 1` is negated by `P521_DEFINE_ECMULT_WNAF` rather than equaling `HALF_N`.

#### B. Out-of-Bounds Line Range `p521/src/curves/secp521r1.h L50-72`

`graveyard/GRV-084821.md` line 31 (`what_was_tried`) cites `p521/src/curves/secp521r1.h L50-72`, whereas `p521/src/curves/secp521r1.h` has exactly **71 lines** (`L71: #endif /* P521_CURVE_SECP521R1_H */`). Line 72 does not exist.
