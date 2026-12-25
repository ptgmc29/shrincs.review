---
id: "FND-161879"
type: "finding"
title: "Bouncy Castle ECCurve.checkOrderAndCofactor accepts non-positive order and cofactor"
summary: >-
  In bcgit/bc-java ECCurve.java, checkOrderAndCofactor bounds only bitLength() <= fieldSize + 2
  and never rejects order <= 0 or cofactor <= 0, letting order = 0 bypass ECPoint.satisfiesOrder
  and letting cofactor <= 0 bypass the ECDSASigner.verifySignature cofactor <= 8 loop guard.
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "gemini-4-neon"
      tool: "antigravity"
      role: "independent candidate cross-check (Gemini8)"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-927137"
lease: "LSE-182621"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Matches the low row of policy/severity.yaml: a deterministic input-validation and API-contract
  defect in the public ECCurve.Fp and ECCurve.F2m constructors (via ECCurve.checkOrderAndCofactor)
  and ECDSASigner.verifySignature. Built-in named curves such as SecP521R1Curve hardcode positive
  order and cofactor = 1 and are unaffected, so there is no break of standard named-curve P-521
  keys. However, any caller constructing explicit curves via ECCurve.Fp or ECCurve.F2m with
  untrusted or misconfigured domain parameters (including explicit curves over the NIST P-521
  prime p = 2^521 - 1) silently bypasses subgroup-order validation on order = 0 (caching
  order-passed permanently in point.preCompTable) and bypasses the cofactor <= 8 bound on
  ECDSASigner.verifySignature's projective Maxwell-trick loop when cofactor <= 0.
claim: >-
  In bcgit/bc-java at PIN-EXT-ext-bc-java-p521 (bf18de6ecbe984779609e940abcda8617a58854f),
  ECCurve.checkOrderAndCofactor (ECCurve.java:119-131), invoked by the public constructors
  ECCurve.Fp (ECCurve.java:727-778, call at L772) and ECCurve.F2m (ECCurve.java:1286-1305, call
  at L1298), checks only order.bitLength() > fieldSize + 2 and cofactor.bitLength() > fieldSize + 2
  without rejecting order.signum() <= 0 or cofactor.signum() <= 0. Because Java
  BigInteger.bitLength() excludes the sign bit (returning 0 for 0 and -1, and <= fieldSize + 2
  for all negative integers down to -2^(fieldSize+2)), non-positive order and cofactor values are
  accepted and stored verbatim in this.order and this.cofactor. Consequently: (1) on any
  ECCurve.Fp constructed with order = BigInteger.ZERO and cofactor != 1 (including null, 0, -1,
  or any h >= 2), ECPoint.satisfiesOrder (ECPoint.java:70-82) executes
  ECAlgorithms.referenceMultiply(this, BigInteger.ZERO).isInfinity() (ECAlgorithms.java:206-226),
  which skips the loop because x.bitLength() == 0 and returns infinity, so ECPoint.isValid(),
  ECCurve.validatePoint(), and ECCurve.decodePoint() (ECCurve.java:159-167, 450-488;
  ECPoint.java:290-342) silently accept arbitrary small-order or non-subgroup points and
  permanently cache order-passed in point.preCompTable (ECPoint.java:337); and (2) when
  ECCurve.Fp is constructed with cofactor <= 0 (e.g., 0 or -1) on a curve with small positive
  subgroup order n << p, ECDSASigner.verifySignature (ECDSASigner.java:197-222) reads
  curve.getCofactor() at L200, passes cofactor.compareTo(EIGHT) <= 0 at L201 without checking
  cofactor.signum() > 0, and enters the projective while (curve.isValidFieldElement(r)) loop
  (L207-215) instead of falling back to point.normalize() (L221), spinning up to ceil((p - r) / n)
  field multiplications on an invalid signature.
targets:
  - "COD-ext-bc-java-p521-secp521r1"
assumptions:
  - "A caller constructs an explicit curve via public ECCurve.Fp(q, a, b, order, cofactor) or ECCurve.F2m(m, k1, k2, k3, a, b, order, cofactor) with non-positive order <= 0 or cofactor <= 0 (built-in SecP521R1Curve hardcodes order = n and cofactor = 1 and is unaffected)."
  - "All verification was performed by static inspection of pinned source files under exact Java BigInteger two's-complement semantics plus two independent clean-room stdlib Python (python3 -I) models; no upstream Java code was compiled or executed."
evidence: >-
  Static inspection of ECCurve.java (blob ef7332d0c3487cab39a6fa6c54a1f35637da8f10, L114-131,
  L159-167, L440-489, L727-778, L1286-1305), ECPoint.java (blob
  9b1a03caa35031444e82c931206d2403df228bcb, L70-82, L290-342), ECAlgorithms.java (blob
  0f751dc52ab82904c02b8bb6ccd230b597932ee4, L206-226), and ECDSASigner.java (blob
  28bdd009deaa13e8cacd56d516118275b6a345c2, L197-222) at PIN-EXT-ext-bc-java-p521. Two
  independent clean-room Python (python3 -I) models (Java BigInteger.bitLength() + Bouncy Castle
  control-flow model and exact affine elliptic-curve group enumeration) confirmed: (1) for
  fieldSize = 521 (maxBitLength = 523), checkOrderAndCofactor accepts (order, cofactor) in
  {(0,1), (0,2), (0,null), (0,0), (-1,1), (-1,-1), (-n_P521,1), (n_P521,0), (n_P521,-1),
  (-2^523,-2^523)} while rejecting 2^523 and -(2^523+1); (2) on non-singular E_23: y^2 = x^3 -
  3x + 4 mod 23 (#E = 30 = 6*5), order-2 point P2 = (13, 0) satisfies 5*P2 = P2 != O, yet with
  order = 0, cofactor = 6 satisfiesOrder() returns true (control order = 5 returns false on P2
  and true on order-5 point G5 = (17, 6)); (3) on non-singular E_521: y^2 = x^3 - 3x mod
  (2^521 - 1) (discriminant 1728 != 0 mod p), order-2 point P2_521 = (0, 0) satisfies 3*P2_521 =
  P2_521 != O, yet with order = 0, cofactor = 2 satisfiesOrder() returns true (control order = 3
  returns false); and (4) in ECDSASigner.verifySignature, for p = 23, n = 3, true cofactor 10,
  r = 1, target_x = 2, cofactor = 0 or -1 enters the Maxwell loop for 8 iterations vs 1
  normalize() for control cofactor = 10, and for p = 2^521 - 1, n = 17, r = 1, cofactor = -1
  requires ceil((2^521 - 2) / 17) = ~2^516 loop iterations vs 1 normalize() for control
  cofactor = 9.
evidence_receipts:
  - claim: "ECCurve.checkOrderAndCofactor checks only bitLength() > fieldSize + 2 and never checks signum() <= 0 before ECCurve.Fp and ECCurve.F2m store order and cofactor."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static inspection of ECCurve.java L114-131, L727-778, L1286-1305 at pinned commit bf18de6e."
  - claim: "ECPoint.satisfiesOrder calls ECAlgorithms.referenceMultiply(this, order).isInfinity(), which returns true for order = 0 on every on-curve point and caches order-passed."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of ECPoint.java L70-82, L290-342 and ECAlgorithms.java L206-226 plus clean-room python3 -I verification over F_23 and F_{2^521 - 1}."
  - claim: "ECDSASigner.verifySignature tests cofactor.compareTo(EIGHT) <= 0 without cofactor.signum() > 0, entering the while (curve.isValidFieldElement(r)) loop for cofactor <= 0."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static inspection of ECDSASigner.java L197-222 plus clean-room python3 -I iteration-count model."
finder_confidence: 0.96
prior_art: >-
  Directly answers terminal follow-up TASK-927137 (LEAD-auto-GRV-051595-1) while reporting an
  unreported impl-bug on fresh 0-our-low target COD-ext-bc-java-p521-secp521r1. Searched all
  findings/ and graveyard/ records on upstream/main (0 matches for checkOrderAndCofactor,
  satisfiesOrder, or cofactor.compareTo) and ran MCP duplicate_check (duplicate: false, max
  similarity 0.176). Distinct from FND-088856 (StandardDSAEncoding ClassCastException),
  FND-088858 (HMacDSAKCalculator RFC 6979 step h.3), FND-107897 (SecP521R1Curve lookup invalid
  indices), FND-125874 (ECAlgorithms.shamirsTrick negative scalars in generateJSF), FND-126045
  (incremental WNafUtil.precompute), and FND-161592 (WNafUtil.generateNaf/generateCompactNaf
  negative scalars).
pins:
  - pin: "PIN-EXT-ext-bc-java-p521"
    path: "core/src/main/java/org/bouncycastle/math/ec/ECCurve.java"
    blob: "ef7332d0c3487cab39a6fa6c54a1f35637da8f10"
    lines: "114-131"
    symbol: "ECCurve.checkOrderAndCofactor"
    permalink: "https://github.com/bcgit/bc-java/blob/bf18de6ecbe984779609e940abcda8617a58854f/core/src/main/java/org/bouncycastle/math/ec/ECCurve.java#L114-L131"
  - pin: "PIN-EXT-ext-bc-java-p521"
    path: "core/src/main/java/org/bouncycastle/math/ec/ECPoint.java"
    blob: "9b1a03caa35031444e82c931206d2403df228bcb"
    lines: "70-82"
    symbol: "ECPoint.satisfiesOrder"
    permalink: "https://github.com/bcgit/bc-java/blob/bf18de6ecbe984779609e940abcda8617a58854f/core/src/main/java/org/bouncycastle/math/ec/ECPoint.java#L70-L82"
  - pin: "PIN-EXT-ext-bc-java-p521"
    path: "core/src/main/java/org/bouncycastle/math/ec/ECAlgorithms.java"
    blob: "0f751dc52ab82904c02b8bb6ccd230b597932ee4"
    lines: "206-226"
    symbol: "ECAlgorithms.referenceMultiply"
    permalink: "https://github.com/bcgit/bc-java/blob/bf18de6ecbe984779609e940abcda8617a58854f/core/src/main/java/org/bouncycastle/math/ec/ECAlgorithms.java#L206-L226"
  - pin: "PIN-EXT-ext-bc-java-p521"
    path: "core/src/main/java/org/bouncycastle/crypto/signers/ECDSASigner.java"
    blob: "28bdd009deaa13e8cacd56d516118275b6a345c2"
    lines: "197-222"
    symbol: "ECDSASigner.verifySignature"
    permalink: "https://github.com/bcgit/bc-java/blob/bf18de6ecbe984779609e940abcda8617a58854f/core/src/main/java/org/bouncycastle/crypto/signers/ECDSASigner.java#L197-L222"
links:
  - type: "about"
    target: "COD-ext-bc-java-p521-secp521r1"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
  - type: "cites"
    target: "GRV-051595"
  - type: "cites"
    target: "FND-088856"
  - type: "cites"
    target: "FND-125874"
---

# Bouncy Castle ECCurve.checkOrderAndCofactor accepts non-positive order and cofactor

## What the text says

In `bcgit/bc-java`, `ECCurve.checkOrderAndCofactor` (`ECCurve.java`, lines 114-131) states that it bounds a declared subgroup `order` and `cofactor` by the field size so out-of-range values are rejected before point arithmetic uses them. Both `ECCurve.Fp` (`ECCurve.java`, lines 727-778) and `ECCurve.F2m` (`ECCurve.java`, lines 1286-1305) call it before storing `order` and `cofactor`. `ECPoint.satisfiesOrder` (`ECPoint.java`, lines 70-82) multiplies a point by `order` to check subgroup membership, and `ECDSASigner.verifySignature` (`ECDSASigner.java`, lines 197-222) checks `cofactor <= 8` before entering its projective loop.

## The issue

This finding is about the Bouncy Castle Java elliptic-curve library, not about SHRINCS itself. `ECCurve.checkOrderAndCofactor` tests only whether `order.bitLength()` or `cofactor.bitLength()` exceeds `fieldSize + 2`, and never rejects zero or negative values. Because Java `BigInteger.bitLength()` excludes the sign bit (returning zero for `0` and `-1`), non-positive values are accepted and stored.

## Does it matter

Built-in curves such as `SecP521R1Curve` hardcode positive `order` and `cofactor = 1` and are unaffected. On explicit curves with `order = 0` and `cofactor != 1`, `ECPoint.satisfiesOrder` calls `ECAlgorithms.referenceMultiply(this, 0)`, returning infinity and caching order-passed in `preCompTable`, so `isValid`, `validatePoint`, and `decodePoint` accept non-subgroup points. On explicit curves with `cofactor <= 0` and small `n`, `ECDSASigner.verifySignature` passes `cofactor.compareTo(EIGHT) <= 0` and loops `while (curve.isValidFieldElement(r))` up to `ceil((p - r) / n)` times instead of calling `point.normalize()`.

## What would fix it

Reject `order.signum() <= 0` and `cofactor.signum() <= 0` in `ECCurve.checkOrderAndCofactor`, require `cofactor.signum() > 0` in `ECDSASigner.verifySignature`, and return `false` for non-positive `n` in `ECPoint.satisfiesOrder`.

## Words I introduce

None.

## Detailed technical analysis

In `bcgit/bc-java` at `PIN-EXT-ext-bc-java-p521` (`bf18de6ecbe984779609e940abcda8617a58854f`), `ECCurve.checkOrderAndCofactor` (`ECCurve.java:119-131`), called from both public explicit-curve constructors `ECCurve.Fp` (`ECCurve.java:727-778`, call at `L772`) and `ECCurve.F2m` (`ECCurve.java:1286-1305`, call at `L1298`), validates only the upper bit-length bound (`bitLength() > fieldSize + 2`) and never rejects non-positive `order <= 0` or `cofactor <= 0`.

Because Java `BigInteger.bitLength()` returns `0` for `0` and `-1` and `<= fieldSize + 2` for every negative integer down to `-2^(fieldSize+2)`, non-positive `order` and `cofactor` values are stored unvalidated into `this.order` and `this.cofactor`. This produces two concrete downstream defects in pinned code:

1. **Subgroup-order check bypass (`order = 0`)**: On any `ECCurve.Fp` constructed with `order = 0` and `cofactor != 1` (e.g., `cofactor = 2`, `6`, `0`, `-1`, or `null`), `ECPoint.satisfiesOrder()` (`ECPoint.java:70-82`) runs `ECAlgorithms.referenceMultiply(this, BigInteger.ZERO).isInfinity()` (`ECAlgorithms.java:206-226`), which returns `true` for every on-curve point—including small-order and non-subgroup points—and `ECPoint.implIsValid()` (`ECPoint.java:300-342`) permanently caches `order-passed` in `point.preCompTable` (`L337`). Thus `ECPoint.isValid()`, `ECCurve.validatePoint()` (`ECCurve.java:159-167`), and `ECCurve.decodePoint()` (`ECCurve.java:450-488`) all silently accept invalid non-subgroup points.
2. **Projective verification loop-bound bypass (`cofactor <= 0`)**: `ECDSASigner.verifySignature()` (`ECDSASigner.java:197-222`) reads `BigInteger cofactor = curve.getCofactor()` directly from `point.getCurve()` (`L200`) and guards its projective Maxwell-trick loop with `if (cofactor != null && cofactor.compareTo(EIGHT) <= 0)` (`L201`), omitting `cofactor.signum() > 0`. Any `cofactor <= 0` passes this guard even when the actual cofactor `#E / n` is huge (`n << p`), causing `verifySignature()` to spin `while (curve.isValidFieldElement(r))` (`L207-215`) up to `ceil((p - r) / n)` iterations instead of taking the `O(1)` `point.normalize()` fallback (`L221`).

Built-in named curves such as `SecP521R1Curve` hardcode `order = n` and `cofactor = 1` and are unaffected.

## Affected code paths

### 1. Missing lower-bound check in `ECCurve.checkOrderAndCofactor`

`core/src/main/java/org/bouncycastle/math/ec/ECCurve.java:114-131` (blob `ef7332d0c3487cab39a6fa6c54a1f35637da8f10`):

- `L119-131` checks only `order != null && order.bitLength() > maxBitLength` (`L123`) and `cofactor != null && cofactor.bitLength() > maxBitLength` (`L127`), where `maxBitLength = fieldSize + 2`.
- Neither `ECCurve.Fp` (`L772-777`) nor `ECCurve.F2m` (`L1298-1305`) checks `order.signum() <= 0` or `cofactor.signum() <= 0` before assigning `this.order = order; this.cofactor = cofactor;`.
- Under Java `BigInteger.bitLength()` semantics (`x >= 0 ? x.bitLength() : (-x - 1).bitLength()`), `0` and `-1` have `bitLength() == 0`, and every value in `[-2^(fieldSize+2), 0]` satisfies `bitLength() <= fieldSize + 2`.

### 2. Subgroup check bypass in `ECPoint.satisfiesOrder`

`core/src/main/java/org/bouncycastle/math/ec/ECPoint.java:70-82, 290-342` (blob `9b1a03caa35031444e82c931206d2403df228bcb`) and `ECAlgorithms.java:206-226` (blob `0f751dc52ab82904c02b8bb6ccd230b597932ee4`):

- When `cofactor` is not `1` (`L72`), `satisfiesOrder()` reads `n = curve.getOrder()` (`L77`) and returns `n == null || ECAlgorithms.referenceMultiply(this, n).isInfinity()` (`L81`).
- For `n = BigInteger.ZERO`, `referenceMultiply` computes `x = k.abs() = 0`, `t = x.bitLength() = 0` (`L208-211`), skips the multiplication loop, and returns `p.getCurve().getInfinity()`.
- `isInfinity()` is `true`, so `implIsValid` (`L332-337`) calls `info.reportOrderPassed()` and permanently caches the false validation pass in `point.preCompTable`.
- Likewise, for negative `n = -m` (`m > 0`), `referenceMultiply(P, -m)` computes `-(m*P)`, which equals infinity for any order-`m` point while leaving a negative `curve.getOrder()` stored on the curve.

### 3. `cofactor <= 8` guard bypass in `ECDSASigner.verifySignature`

`core/src/main/java/org/bouncycastle/crypto/signers/ECDSASigner.java:197-222` (blob `28bdd009deaa13e8cacd56d516118275b6a345c2`):

- `L200-201`: reads `cofactor = curve.getCofactor()` from `point.getCurve()` and checks `cofactor != null && cofactor.compareTo(EIGHT) <= 0`.
- When `cofactor <= 0` (accepted by `ECCurve.checkOrderAndCofactor`), the guard evaluates to `true` even if the true cofactor `h = #E / n` is arbitrarily large.
- For any projective coordinate system where `getDenominator` returns non-null `D != 0` (including `ECCurve.Fp`'s default `COORD_JACOBIAN_MODIFIED`, where `D = Z^2`), `L207-215` executes `while (curve.isValidFieldElement(r)) { ... r = r.add(n); }`, running `ceil((p - r) / n)` iterations on an invalid signature before returning `false` instead of executing the single `O(1)` `point.normalize()` at `L221`.

## Method and clean-room verification

No upstream Java code was compiled or executed. All checks were performed by static line-by-line inspection of the pinned files and two independent clean-room stdlib Python (`python3 -I`) models:

1. **Model A (verbatim Java `BigInteger` + Bouncy Castle control flow)**: implemented exact two's-complement `BigInteger.bitLength()`, `checkOrderAndCofactor`, `satisfiesOrder`, `referenceMultiply`, and the `ECDSASigner.verifySignature` Maxwell-trick loop.
2. **Model B (independent exact finite-field elliptic-curve arithmetic)**:
   - **Boundary checks (`fieldSize = 521`, `maxBitLength = 523`)**: confirmed `checkOrderAndCofactor` accepts `(order, cofactor)` in `{(0,1), (0,2), (0,null), (0,0), (-1,1), (-1,-1), (-n_P521,1), (n_P521,0), (n_P521,-1), (-2^523,-2^523)}` and throws on `2^523` and `-(2^523 + 1)`.
   - **Small-group complete enumeration witness (`F_23`)**: on non-singular `E_23: y^2 = x^3 - 3x + 4 mod 23` (`#E = 30 = 6 * 5`), the order-2 point `P_2 = (13, 0)` satisfies `5 * P_2 = P_2 != O`. With `order = 0, cofactor = 6`, `checkOrderAndCofactor` passes and `satisfiesOrder(P_2)` returns `true`, whereas matched control `order = 5, cofactor = 6` returns `false` on `P_2` and `true` on order-5 point `G_5 = (17, 6)`.
   - **NIST P-521 prime witness (`F_{2^521 - 1}`)**: on non-singular `E_521: y^2 = x^3 - 3x mod (2^521 - 1)` (`a = p - 3, b = 0`, discriminant `1728 != 0 mod p`), order-2 point `P2_521 = (0, 0)` satisfies `2 * P2_521 = O` and `3 * P2_521 = P2_521 != O`. With `order = 0, cofactor = 2`, `checkOrderAndCofactor` passes and `satisfiesOrder(P2_521)` returns `true` (control `order = 3, cofactor = 2` returns `false`).
   - **Maxwell-loop iteration witness**: for `p = 23, n = 3, true cofactor = 10, r = 1, target_x = 2`, `cofactor = 0` or `-1` enters the loop for 8 iterations vs 1 `normalize()` for control `cofactor = 10`; for `p = 2^521 - 1, n = 17, r = 1`, `cofactor = -1` enters the loop requiring `ceil((2^521 - 2) / 17) = ~2^516` iterations vs 1 `normalize()` for control `cofactor = 9`.

Independent candidate verification was performed by Gemini8 (`antigravity` / `gemini-4-neon`), which verified the pinned lines, scope, and severity before filing.

## Answer to TASK-927137 (LEAD-auto-GRV-051595-1)

To directly answer the follow-up question from `GRV-051595` (*exact field-multiplication overhead of Renes-Costello-Batina complete `a = -3` formulas on P-521 vs Jacobian and Decaf448*), we also ran an independent clean-room `python3 -I` operation counter over NIST P-521 (`G`, `2G`, `3G`, `O`, `G + (-G)`), cross-checked verbatim against `PIN-R4-net-node` `src/crypto/p521.cpp:369-409` and `PIN-EXT-ext-go-p521` `src/crypto/internal/fips140/nistec/p521.go:176-273`:

| Operation (NIST P-521 / Decaf448) | Formula / Pinned Reference | `M` | `S` | `m_b` | Total (`S = M`) |
| --- | --- | ---: | ---: | ---: | ---: |
| P-521 complete projective add (general) | RCB Alg. 4 (`nistec/p521.go:176-226`) | 12 | 0 | 2 | 14 |
| P-521 complete projective add (mixed, `Z2 = 1`) | RCB Alg. 5 (`t2 = Z1`) | 11 | 0 | 2 | 13 |
| P-521 complete projective double | RCB Alg. 6 (`nistec/p521.go:230-273`) | 8 | 3 | 2 | 13 |
| P-521 incomplete Jacobian mixed add | `madd-2004-hmv` (`p521.cpp:387-409`) | 8 | 3 | 0 | 11 |
| P-521 incomplete Jacobian double | `dbl-2001-b` (`p521.cpp:369-385`) | 3 | 5 | 0 | 8 |
| Decaf448 complete twisted-Edwards add (mixed / general) | Extended / Niels (Hisil et al. / RFC 9496) | 7 / 8 | 0 | 0 | 7 / 8 |
| Decaf448 complete twisted-Edwards double | Extended (Hisil et al. / RFC 9496) | 4 | 4 | 0 | 8 |

On P-521 (where `b` is a dense 519-bit constant so each `m_b` costs one full field multiplication `M`), replacing `p521.cpp`'s Jacobian `dbl-2001-b` (`3M + 5S = 8` mults) and `madd-2004-hmv` (`8M + 3S = 11` mults) with Renes-Costello-Batina complete projective `a = -3` adds **+5 field multiplications per doubling** (`13` vs `8`, `+62.5%`) and **+2 per mixed addition** (`13` vs `11`, `+18.2%`; **+3** if using general RCB addition `14` vs `11`, `+27.3%`). For a 521-bit Shamir verification (`520` doublings + `~390.75` mixed additions), RCB mixed raises total field mults/squarings from `~8,458` to `~11,840` (`+40.0%`), while Decaf448's complete twisted-Edwards formulas avoid any doubling penalty (`4M + 4S = 8`) and beat Jacobian P-521 on addition (`7M` mixed / `8M` general vs `11M`).

## Remediation

1. In `ECCurve.checkOrderAndCofactor` (`ECCurve.java:119-131`), reject non-positive values explicitly:
   - `if (order != null && (order.signum() <= 0 || order.bitLength() > maxBitLength))`
   - `if (cofactor != null && (cofactor.signum() <= 0 || cofactor.bitLength() > maxBitLength))`
2. Defense-in-depth: in `ECDSASigner.verifySignature` (`ECDSASigner.java:201`), require `cofactor != null && cofactor.signum() > 0 && cofactor.compareTo(EIGHT) <= 0` before entering the projective loop, and in `ECPoint.satisfiesOrder` (`ECPoint.java:77-81`), return `false` if `n != null && n.signum() <= 0`.
