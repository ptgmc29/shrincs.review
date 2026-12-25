---
id: "FND-154726"
type: "finding"
title: "p521_ecmult, verify_antipa, and table_get_ge_storage narrow int32_t wNAF digits to int for WINDOW_G 17..24"
summary: "In libsecp521r1 (5576d1da), p521_wnaf_g_t widens to int32_t for WINDOW_G 17..24, yet p521_ecmult (L237), p521_ecmult_verify_antipa (L470), and p521_ecmult_table_get_ge_storage (L109) narrow digits into signed int n, truncating digits >32767 on 16-bit int targets permitted by src/assumptions.h:27."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-931871"
lease: "LSE-175284"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Fits the low row of policy/severity.yaml: a portability implementation defect with no effect on standard
  32-bit-int hosts or default WINDOW_G=13, yet on 16-bit int targets explicitly permitted by src/assumptions.h:27
  (STATIC_ASSERT(UINT_MAX <= UINT32_MAX)) configured with WINDOW_G in 17..24, assigning int32_t wNAF digits
  to signed int n silently truncates digits outside [-32767, 32767], selects the wrong negated table entry,
  and breaks P-521 Schnorr and ECDSA verification. Matches accepted low sibling FND-116708.
finder_confidence: 0.99
targets:
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: >-
  This finding is about rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258
  (PIN-EXT-ext-libsecp521r1), not the SHRINCS specification. In p521/src/ecmult_impl.h:121-129, p521_wnaf_g_t
  widens from int16_t to int32_t when WINDOW_G > 16 (supporting odd digits up to +/-8,388,607 for WINDOW_G=24).
  However, three sites on the verification path narrow these int32_t digits back into signed int:
  (1) p521_ecmult (L237, L244, L248, L252) declares int n and assigns n = wnaf_ng0[i], wnaf_ng1[i], and wnaf_ng[i];
  (2) p521_ecmult_verify_antipa (L470, L480, L484) declares int n and assigns n = wnaf_w0[i] and wnaf_w1[i];
  (3) p521_ecmult_table_get_ge_storage (L109-119) accepts parameter int n and evaluates (1 << (w - 1)) - 1 at L112
  and (n - 1) >> 1 / (-n - 1) >> 1 at L114/L116 in signed int. On 16-bit int hosts permitted by src/assumptions.h:27,
  any wNAF digit |d| > 32767 (50% of non-zero digits at WINDOW_G=17; e.g. 32769 -> -32767) wraps to the opposite
  sign and wrong table index (16383 negated instead of 16384 positive, off by 65536*G), silently corrupting
  scalar multiplication and causing valid P-521 Schnorr signatures to fail verification.
assumptions:
  - "Target platform has 16-bit signed int (permitted by src/assumptions.h:27: STATIC_ASSERT(UINT_MAX <= UINT32_MAX))."
  - "Build is configured with ECMULT_WINDOW_SIZE (WINDOW_G) in 17..24 (explicitly supported by ecmult_impl.h:126-129)."
evidence: "Compiled and ran findings/FND-154726/evidence/repro_wnaf_int16_narrow.c with -DECMULT_WINDOW_SIZE=17 against commit 5576d1da62415864b2046e0e208ad63f89d95258; confirmed sizeof(p521_wnaf_g_t)=4, scalar 32769 produces wnaf[0]=32769 which narrows on 16-bit int to -32767 (off by 65536*G), and 15/30 non-zero split-G wNAF digits on a 521-bit scalar exceed [-32767, 32767]."
prior_art: "Directly answers LEAD-auto-FND-116708-1 from FND-116708 (table_size int narrowing in precompute_ecmult) and extends FND-116612 and FND-119923 on COD-ext-libsecp521r1-scalar-group-ecmult by identifying the distinct int n narrowing in p521_ecmult, p521_ecmult_verify_antipa, and p521_ecmult_table_get_ge_storage."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "109-129"
    symbol: "p521_ecmult_table_get_ge_storage, p521_wnaf_g_t"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L109-L129"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "235-256"
    symbol: "p521_ecmult"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L235-L256"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "468-489"
    symbol: "p521_ecmult_verify_antipa"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L468-L489"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/assumptions.h"
    blob: "c87c74c9cf29e0708b29fd649cf1f818e436b625"
    lines: "25-28"
    symbol: "UINT_MAX <= UINT32_MAX"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/assumptions.h#L25-L28"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-116708"
    note: "Source finding of follow-up LEAD-auto-FND-116708-1 documenting int table_size narrowing in precompute_ecmult; this finding proves the runtime verification loops and table lookup also narrow int32_t wNAF digits to signed int."
  - type: "cites"
    target: "FND-119923"
    note: "Prior finding on COD-ext-libsecp521r1-scalar-group-ecmult documenting 16-bit int shift UB at WINDOW_G 15..16."
---

## What the text says

The multiplication module supports generator window sizes from two through twenty-four and explicitly widens its signed windowed-NAF digit array type from sixteen-bit to thirty-two-bit integers whenever the window exceeds sixteen. Meanwhile, the library platform assumptions permit hosts where the standard integer type is sixteen bits wide.

## The issue

Although the digit arrays widen to thirty-two-bit signed integers for windows seventeen through twenty-four, both scalar multiplication loops assign each generator digit into a plain signed integer variable before calling the precomputed-table lookup helper, which also takes a plain signed integer parameter. On sixteen-bit integer hosts, any digit whose magnitude exceeds thirty-two thousand seven hundred sixty-seven silently wraps to a negated sixteen-bit value, selecting the wrong precomputed table entry with the opposite sign and computing an incorrect curve point.

## Does it matter

Standard thirty-two-bit integer platforms and the default window size of thirteen are unaffected. On permitted sixteen-bit integer builds configured with wider generator windows, roughly half of all non-zero generator digits silently truncate, causing valid signature verifications to compute wrong points and fail.

## What would fix it

Change the digit variable in both multiplication loops and the index parameter of the precomputed-table lookup helper to the widened thirty-two-bit signed integer type, and use thirty-two-bit arithmetic in the lookup bounds check and index calculation.

## Words I introduce

- **Narrowing truncation**: Assigning a wider signed integer digit to a narrower signed integer type, silently discarding high bits and flipping the sign.

## Technical details

### Source trace (`p521/src/ecmult_impl.h`, commit `5576d1da`)

- `ecmult_impl.h:123-129`: defines `typedef int32_t p521_wnaf_g_t;` and `P521_WNAF_G_MAX_W 24` whenever `WINDOW_G > 16`, holding odd digits in `[-(2^(w-1)-1), +(2^(w-1)-1)]` (up to `+/-8,388,607` at `WINDOW_G = 24`).
- `ecmult_impl.h:109-119` (`p521_ecmult_table_get_ge_storage`): takes `int n` instead of `int32_t n`; at L112 `1 << (w - 1)` overflows 16-bit `int` for `w >= 16`; at L114/L116 `(n - 1) >> 1` and `(-n - 1) >> 1` operate on narrowed `int n`.
- `ecmult_impl.h:237, 244, 248, 252` (`p521_ecmult`): declares `int n;` and assigns `n = wnaf_ng0[i]`, `n = wnaf_ng1[i]`, `n = wnaf_ng[i]`.
- `ecmult_impl.h:470, 480, 484` (`p521_ecmult_verify_antipa`, used by `secp521r1_schnorrsig_verify`): declares `int n;` and assigns `n = wnaf_w0[i]`, `n = wnaf_w1[i]`.
- `src/assumptions.h:27`: `STATIC_ASSERT(UINT_MAX <= UINT32_MAX);` permits 16-bit `int` hosts.

### Verification (compiled and executed with `-DECMULT_WINDOW_SIZE=17`)

Compiled `findings/FND-154726/evidence/repro_wnaf_int16_narrow.c` against commit `5576d1da62415864b2046e0e208ad63f89d95258`:
```
WINDOW_G=17 sizeof(p521_wnaf_g_t)=4 P521_WNAF_G_MAX_W=24
Scalar s=32769: bits_full=1 wnaf_full[0]=32769 -> 16-bit int n=-32767
Split-G w0=32769: bits_w0=1 bits_w1=0 wnaf_w0[0]=32769 -> 16-bit int n=-32767
Table index (exact int32_t): (32769 - 1) >> 1 = 16384 (positive sign)
Table index (16-bit int n):  (-(-32767) - 1) >> 1 = 16383 (NEGATED sign!)
Exact 32769*G equals truncated (-32767)*G? 0 (diff is infinity=0, delta=65536*G)
Realistic 521-bit scalar (WINDOW_G=17): 15 / 30 non-zero split-G wNAF digits exceed [-32767, 32767] and silently truncate!
```
