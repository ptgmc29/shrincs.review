---
id: "FND-124009"
type: "finding"
title: "Audit record puts Co-Z collision indices one step late: loop step j compares 2P with (2j - 1)P, not (2j - 3)P"
summary: "A merged null-result record says p521_coz_odd_multiples_build compares 2P with (2j-3)P and that orders 7, 17, 61 first collide at j = 4, 9, 31 (opposite) and 6, 11, 33 (equal). The loop compares 2P with (2j-1)P: the first collision is j = 3, 8, 30, and the equal case is never reached."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "screened merged records for candidate errors"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-102024"
lease: "LSE-137129"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml (definitions.informational): a concrete, actionable test-coverage documentation defect. GRV-082341 offers its congruences and j table as reusable parts for choosing a test configuration that forces the x-collision exit of p521_coz_zaddu; with its numbers a reader would pick the wrong window for order 7 and would also aim for an equal-point collision that this loop can never produce. No runtime defect in libsecp521r1 is claimed."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_coz_odd_multiples_build (p521/src/ecmult_impl.h:336-355) sets d_xy = 2P and xy_out[0] = P at a common Z (L343) and, for j = 1..n-1, calls p521_coz_zaddu(&xy_out[j], &d_xy, &h_chain[j], &d_xy, &xy_out[j-1]) (L348), so step j compares the x of 2P with the x of xy_out[j-1] = (2j-1)P and writes xy_out[j] = (2j+1)P. Merged GRV-082341 states that step j compares 2P with (2j-3)P, derives the conditions 2j = 5 and 2j = 1 (mod q), and tabulates first equal-point indices j = 6, 11, 33 and first opposite-point indices j = 4, 9, 31 for orders 7, 17, 61. The correct conditions are 2j = 3 and 2j = -1 (mod q), giving opposite-point indices j = 3, 8, 30; because (q - 1)/2 < (q + 3)/2 the opposite-point exit always fires first, so the equal-point case (j = 5, 10, 32) is never reached by this loop. The record's conclusion that the pinned windows (3, 4, 5) reach neither case still holds."
targets:
  - "GRV-082341"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Static read-only inspection of graveyard/GRV-082341.md on upstream/main and of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream or contributor code was compiled or executed."
  - "Exhaustive test orders map to WINDOW_A 3, 4, 5 for orders 7, 17, 61 (ecmult_impl.h:18-25) and the loop runs j = 1..n-1 with n = 2^(WINDOW_A - 2)."
evidence: "Own python3 -I model of p521_coz_dblu_ge (ecmult_impl.h:262-296), p521_coz_zaddu (L302-331) and the loop (L343-352), with exact integers mod p = 2^521 - 1 and affine reference arithmetic. (1) On the real P-521 generator, for every j = 1..63, xy_out[j-1] maps to (2j - 1)G, d_xy maps to 2G and xy_out[j] maps to (2j + 1)G at the running common Z; no collision occurs. (2) On the three exhaustive curves, with b, Gx, Gy decoded from the 9x58 limb constants in p521/src/curves/p521_exhaustive_groups.h (each generator checked on-curve and of exact order q), running the loop without a window limit gives the first h == 0 exit at j = 3 (q = 7), j = 8 (q = 17) and j = 30 (q = 61), each with xy_out[j-1] = -2P. GRV-082341's table says 4, 9 and 31 for the opposite case."
finder_confidence: 0.98
prior_art: "Answers TASK-102024 and corrects merged GRV-082341 (answering TASK-106806). GRV-078739 already shows d_xy stays 2P at the current common Z after each ZADDU step and GRV-077203 explains why xy_out[j-1] is left at the older Z; this finding extends them with the full induction for xy_out[j] = (2j+1)P checked on the real generator and on all three exhaustive curves, and with the exact first-collision indices. Checked git grep for GRV-082341 under findings/ on upstream/main (no match), GitHub PR search for GRV-082341 in shrincsnet/shrincs.review (only PR 99272, which added the record) and MCP duplicate_check (duplicate: false, nearest similarity 0.176)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "336-355"
    symbol: "p521_coz_odd_multiples_build"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L336-L355"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "259-331"
    symbol: "p521_coz_dblu_ge, p521_coz_zaddu"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L259-L331"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "18-36"
    symbol: "WINDOW_A per EXHAUSTIVE_TEST_ORDER, ECMULT_TABLE_SIZE_A"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L18-L36"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/p521_exhaustive_groups.h"
    blob: "82c891fe0b1266e7ca4f6e94e6197c7c9c3818aa"
    lines: "8-60"
    symbol: "P521_EXHAUSTIVE_B_LIMBS, P521_EXHAUSTIVE_GX_LIMBS, P521_EXHAUSTIVE_GY_LIMBS"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/p521_exhaustive_groups.h#L8-L60"
evidence_receipts:
  - claim: "Step j of the loop at ecmult_impl.h:347-352 compares 2P with xy_out[j-1] = (2j-1)P and stores (2j+1)P; checked for j = 1..63 on the P-521 generator."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Own Python model of the source text with exact modular integers; the C code was not compiled or run."
  - claim: "On the order 7, 17 and 61 test curves the first h == 0 exit is at j = 3, 8, 30, each with xy_out[j-1] = -2P."
    pin_index: 3
    method: "derivation"
    result: "supports"
    limitations: "Curve constants decoded from the 9x58 (INT128) limb set only; the 21x25 set was not decoded."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-082341"
    note: "Merged null-result record whose formula (2j - 3)P, congruences and j table are each off by one step."
  - type: "cites"
    target: "GRV-078739"
    note: "Prior null result that d_xy stays 2P at the current common Z; this finding adds the xy_out[j] induction and collision indices."
  - type: "cites"
    target: "GRV-077203"
    note: "Prior null result on why xy_out[j-1] is not rescaled; consistent with this finding."
follow_ups:
  - title: "Can p521_coz_odd_multiples_build ever reach the equal-point h == 0 exit of p521_coz_zaddu for an odd group order?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_coz_odd_multiples_build (p521/src/ecmult_impl.h:336-355) compares 2P with (2j - 1)P at step j, so for a point of odd order q an opposite-point collision occurs at j = (q - 1)/2 and an equal-point collision would need j = (q + 3)/2. Is it true for every caller (both builds in p521_ecmult_verify_antipa) that the equal-point branch can never be the first to fire, and does any test or comment in the tree rely on that branch being reachable?"
    why: "If the equal-point branch is unreachable, coverage plans and fallback tests aimed at it test nothing; if some caller can reach it first, the fallback in the Antipa verifier must handle it."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_coz_dblu_ge return the correct 2P when the input x is 1 or p - 1, so that alpha = 3(x - 1)(x + 1) is zero?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_coz_dblu_ge (p521/src/ecmult_impl.h:262-296) computes the tangent numerator as alpha = 3(x - 1)(x + 1). On P-521 both x = 1 and x = p - 1 are x-coordinates of valid points. For those inputs alpha is zero; do the outputs at lines 275-292 still give 2P and P at the common Z = 2y on both field backends, and does any test reach this input?"
    why: "Both values are valid public-key or nonce-point x-coordinates that a verifier can be handed, and a zero intermediate is the kind of input where a doubling formula's magnitude or normalization assumptions are least exercised."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result audit record on the libsecp521r1 odd-multiples builder states that at loop step j the builder compares 2P with (2j − 3)P. From that it derives the conditions 2j ≡ 5 and 2j ≡ 1 (mod q) and tabulates the first indices for the test orders 7, 17 and 61: j = 6, 11, 33 for equal points and j = 4, 9, 31 for opposite points.

## The issue

This concerns an audit record on the libsecp521r1 P-521 library, not the SHRINCS scheme or a library defect. In p521/src/ecmult_impl.h, lines 343-352, step j adds 2P to the previous entry, which holds (2j − 1)P, not (2j − 3)P; the record's own "compared multiples" column (1P, 3P, 5P) agrees. The conditions are 2j ≡ 3 and 2j ≡ −1 (mod q), so every index is one too high: opposite points first meet at j = 3, 8, 30. Because the opposite case always comes first, the loop stops before the equal case could occur.

## Does it matter

The record's conclusion that the shipped windows reach neither case still holds, but it offers its table for choosing a test that forces the collision exit: for order 7 it implies window 5 is needed, whereas window 4 already reaches it, and it targets an equal-point case that cannot happen.

## What would fix it

Replace (2j − 3)P with (2j − 1)P, use the conditions 2j ≡ 3 and 2j ≡ −1 (mod q), list opposite-point indices 3, 8, 30, and note that the equal-point case is never reached.

## Words I introduce

None.

## Verification

### 1. Answer to TASK-102024

Yes. At `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, induction on j over `p521/src/ecmult_impl.h:343-352`:

- **Base (L343).** `p521_coz_dblu_ge(&d_xy, &xy_out[0], &z_acc, p)` takes affine P = (x, y, 1) and returns d_xy = 2P and xy_out[0] = P at the common Z = 2y: lines 283-289 give x1p = 4xy² = x·(2y)² and y1p = 8y⁴ = y·(2y)³, and lines 268-278, 286-292 are the a = −3 doubling scaled to the same Z. L344 rejects Z = 0 (y = 0).
- **Step (L348).** Assume d_xy = 2P and xy_out[j−1] = (2j−1)P share the common Z_j. `p521_coz_zaddu(sum, p1_upd, h, p1 = d_xy, p2 = xy_out[j−1])` (L302-331) returns 0 if X(p2) = X(p1) (L306-309); otherwise it sets Z_{j+1} = Z_j·h with h = X2 − X1, writes p1_upd = (X1·h², Y1·h³) = 2P at Z_{j+1} (L312, L320-321, L328) and sum = p1 + p2 = 2P + (2j−1)P = (2j+1)P at Z_{j+1} (L311-325, L327). L351 multiplies z_acc by h. Hence d_xy = 2P and xy_out[j] = (2j+1)P share Z_{j+1}, which is the hypothesis for step j + 1.
- **Consequence.** Step j compares X(2P) with X((2j−1)P) at a shared Z, which is zero exactly when (2j−1)P = ±2P, i.e. 2j ≡ 3 (equal) or 2j ≡ −1 (opposite) modulo the order q of P.

The model in section 3 checks this numerically on the real P-521 generator for j = 1..63 (the default `WINDOW_A` 6 uses j = 1..15) and finds no collision, as expected for prime n.

### 2. The exact discrepancy in GRV-082341

`graveyard/GRV-082341.md` (answering `TASK-106806`, created 2026-12-19):

- **What was tried:** "The builder compares `2P` with `(2j-3)P` for `j = 1 ... n-1` … Equality requires `2j ≡ 5 mod q`, and the opposite case requires `2j ≡ 1 mod q`."
- **What was found (table):** order 7 → equality j 6, opposite j 4; order 17 → 11, 9; order 61 → 33, 31. The same table's "Compared multiples" column lists `1P`, `1P, 3P, 5P` and `1P ... 13P`, which are (2j−1)P for j = 1..n−1, so the record contradicts itself.
- **Reusable parts:** "equality first requires `j = 6, 11, 33`, and the opposite case first requires `j = 4, 9, 31`."

Corrected values:

| Order q | WINDOW_A (L18-25) | Loop j range | First opposite j ((q−1)/2) | Equal j ((q+3)/2) | Record says (equal, opposite) |
|---:|---:|---|---:|---:|---|
| 7 | 3 | 1 | 3 | 5 (never reached) | 6, 4 |
| 17 | 4 | 1..3 | 8 | 10 (never reached) | 11, 9 |
| 61 | 5 | 1..7 | 30 | 32 (never reached) | 33, 31 |

The smallest table size n = 2^(WINDOW_A−2) that reaches the opposite case is n > 3 (window 4) for order 7, n > 8 (window 6) for order 17 and n > 30 (window 7) for order 61. Using the record's index 4 for order 7 would imply window 5. Because (q−1)/2 < (q+3)/2 for every odd q, the loop always returns at the opposite case first, so the equal-point condition never fires in this function.

### 3. Model

Own `python3 -I` script (not committed; about 90 lines) that reproduces `p521_coz_dblu_ge`, `p521_coz_zaddu` and the loop line by line with exact integers modulo p = 2^521 − 1, maps each Co-Z pair to affine coordinates with the tracked Z, and compares with independent affine double-and-add:

- P-521 generator (on-curve check with the standard b): all invariants hold for j = 1..63; no h = 0 exit.
- Exhaustive curves: b, Gx and Gy decoded from the `SECP256K1_WIDEMUL_INT128` (9 × 58-bit limb) constants of each `EXHAUSTIVE_TEST_ORDER` block in `p521/src/curves/p521_exhaustive_groups.h`; each generator is on y² = x³ − 3x + b and has exact order q. Output:
  - order 7: first h = 0 exit at j = 3, xy_out[j−1] = −2P (pinned window runs only j = 1);
  - order 17: j = 8, −2P (pinned window runs j = 1..3);
  - order 61: j = 30, −2P (pinned window runs j = 1..7).

The candidate was first flagged by a screening subagent (same model) that was given the merged records and the pinned source; I re-derived the indexing from the source, wrote the model above myself and agree with it. Nothing upstream was compiled or run.
