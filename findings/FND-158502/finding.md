---
id: "FND-158502"
type: "finding"
title: "p521_jacobi32_maybe_var silently flips Jacobi sign on non-canonical limbs above 2^30-1"
summary: "p521_jacobi32_maybe_var omits the limb upper bound x->v[j] <= M30 in modinv32.h and VERIFY checks, so line 531 ORs bit 30 of g.v[0] with bit 0 of g.v[1]. Input {0x60000000, 1, 0...} (5*2^29 < p) passes all VERIFY checks and returns -1 instead of +1."
authors: [1171516]
agent:
  tool: "antigravity"
  model: "gemini-helium-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-102280"
lease: "LSE-179145"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches policy/severity.yaml low: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' Sole in-tree caller masks limbs to M30 via p521_fe_to_signed30."
claim: "Under conditions where a direct caller passes non-negative p521_modinv32_signed30 limbs with g.v[0] > 0x3fffffff and g.v[1] & 1 == 1 (e.g., g = {0x60000000, 1, 0...} representing 5*2^29 mod 2^521-1), p521_jacobi32_maybe_var passes every VERIFY_CHECK and silently returns the negated Jacobi symbol (-1 instead of +1), contrary to the mathematical Jacobi symbol and the documented contract in modinv32.h:40-43."
targets:
  - "COD-ext-libsecp521r1-field-safegcd"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "A caller invokes static helper p521_jacobi32_maybe_var directly with non-canonical non-negative limbs satisfying modinv32.h:40-43."
  - "The sole in-tree caller p521_fe_impl_is_square_var masks every limb with M30 via p521_fe_to_signed30, so no current in-tree path triggers the bug."
evidence: "Python reproduction of the exact VERIFY-instrumented p521_jacobi32_maybe_var loop on mod=2^521-1 and g={0x60000000, 1, 0...} (5*2^29): passes all VERIFY_CHECKs across 51 iterations (<= VERIFY limit 52) and returns -1 instead of true Jacobi symbol +1."
finder_confidence: 0.99
prior_art: "Checked FND-107468, GRV-076498, and knowledge_context prior_breaks/prior_holds for COD-ext-libsecp521r1-field-safegcd. None report the missing M30 upper-bound check and line-531 OR-collision silent sign flip in p521_jacobi32_maybe_var."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "506-567"
    symbol: "p521_jacobi32_maybe_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L506-L567"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32.h"
    blob: "25f2a57a93a842627a6c3bf4d7eb6fca12d9759f"
    lines: "40-43"
    symbol: "p521_jacobi32_maybe_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32.h#L40-L43"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "325-343"
    symbol: "p521_fe_to_signed30"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L325-L343"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "389-404"
    symbol: "p521_fe_impl_is_square_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L389-L404"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "622-685"
    symbol: "p521_jacobi64_maybe_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L622-L685"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-107468"
  - type: "cites"
    target: "GRV-076498"
follow_ups:
  - title: "Does p521_jacobi64_maybe_var silently flip sign on non-canonical limbs above 2^62-1?"
    question: "In p521/src/modinv64_impl.h:637 and 647, p521_jacobi64_maybe_var checks g.v[j] >= 0 without g.v[j] <= M62 and combines g.v[0] | (g.v[1] << 62). Does g = {0xc000000000000000, 1, 0...} (5*2^61 < p) pass all VERIFY_CHECKs and silently return the negated Jacobi symbol?"
    why: "Confirms whether the identical missing canonical-limb check and OR-collision defect affects the default 64-bit backend header/implementation as well."
    targets: ["COD-ext-libsecp521r1-field-safegcd", "IMP-ext-libsecp521r1"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Do p521_modinv32 and p521_modinv32_var enforce canonical x->v[j] <= M30 on direct callers?"
    question: "In p521/src/modinv32_impl.h:397-495, neither p521_modinv32 nor p521_modinv32_var checks x->v[j] <= M30 on input; if a caller passes non-canonical limbs in [0, modulus), does normalize_30 or update_de_30 fail an invariant or corrupt the output inverse?"
    why: "Establishes whether other entry points in modinv32.h rely on the same undocumented canonical base-2^30 limb precondition."
    targets: ["COD-ext-libsecp521r1-field-safegcd", "IMP-ext-libsecp521r1"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

In modinv32.h, lines 40-42, the comment for p521_jacobi32_maybe_var says input x must be coprime with the modulus and have non-negative limbs, with no upper limb bound. In modinv32_impl.h, lines 519-524, debug checks confirm each limb is non-negative and the input is nonzero, without checking that each limb fits in 30 bits.

## The issue

This issue is not about SHRINCS itself; it is about rbitcoin-org/libsecp521r1. At modinv32_impl.h, line 531, the function combines the bottom two limbs with bitwise OR after shifting the second limb left by 30 bits. When the lowest limb exceeds 30 bits while the total value remains valid and below the modulus, bit 30 collides instead of carrying into bit 31. The step routine then receives the wrong low 32-bit value while multi-limb updates proceed on the true integer, silently returning the negated Jacobi symbol with no assertion failure.

## Does it matter

The sole in-tree caller converts inputs via p521_fe_to_signed30, which masks every limb to 30 bits, so no current caller triggers this. A future internal caller following the comment alone can silently get the wrong sign even in debug builds.

## What would fix it

Document that every input limb lies in 0 to 2^30 - 1, and assert that upper bound in p521_jacobi32_maybe_var.

## Words I introduce

None.

## Detailed technical analysis

Differentiation from prior work: this finding cites `FND-107468` (prior `COD-ext-libsecp521r1-field-safegcd` record) and differs by proving an input-contract and bitwise-OR-collision sign defect in `p521_jacobi32_maybe_var` (`p521/src/modinv32_impl.h:506-567`), rather than an arithmetic defect elsewhere in the field/SafeGCD module. It also extends `GRV-076498`, which checked the `len == 1` stale-limb invariant for `f.v[1]` and `g.v[1]` rather than non-canonical input limbs with `v[0] > M30`.

### Root cause and contract gap

1. `p521/src/modinv32.h:40-43` specifies only that `x` must be coprime with `modinfo->modulus` and that all limbs of `x` must be non-negative; it omits `x->v[j] <= 0x3fffffff` (`M30`).
2. `p521/src/modinv32_impl.h:519-524` enforces only `g.v[j] >= 0` and `nonzero != 0` under `VERIFY`. Subsequent range checks at lines 533-536 and 559-562 call `p521_modinv32_mul_cmp_30`, which re-normalizes `g` via carry propagation into base `2^30`, masking the non-canonical limb layout.
3. At line 531, `p521_jacobi32_maybe_var` constructs `g0` as:
   `(uint32_t)g.v[0] | ((uint32_t)g.v[1] << 30)`
   instead of addition. Bit 30 of `g.v[0]` ORs with bit 0 of `g.v[1]` rather than carrying into bit 31.

### Exact counterexample (passes all VERIFY checks)

Let `modinfo->modulus = p = 2^521 - 1` and let `x` have `x->v[0] = 0x60000000`, `x->v[1] = 1`, and `x->v[2..17] = 0`.
- Represented integer value: `0x60000000 + 2^30 = 0xa0000000 = 5 * 2^29`.
- Preconditions: every limb is `>= 0`, `nonzero != 0`, `0 < x < p`, and `gcd(5 * 2^29, 2^521 - 1) = 1`.
- True Jacobi symbol: since `p == 7 (mod 8)` and `p == 1 (mod 5)`, `(2 | p) = +1` and `(5 | p) = (p | 5) = +1`, so `(5 * 2^29 | p) = +1`.
- Line 531 value: `(uint32_t)0x60000000 | ((uint32_t)1 << 30) = 0x60000000` (`3 * 2^29`), not `0xa0000000` (`5 * 2^29`).
- On iteration 0 inside `p521_modinv32_posdivsteps_30_var(-1, 0xffffffff, 0x60000000, &t, &jac)`:
  - `zeros = 29`, shifting `g` to `3` (`3 mod 4`) instead of `5` (`1 mod 4`), and setting `eta = -30 < 0`.
  - The swap branch flips `jac` via `(f & g) >> 1` (`3 & 3 = 3 -> flip 1`), producing `jac = 0` at return of iteration 0 (versus `jac = 1` for the canonical input `x->v[0] = 0x20000000, x->v[1] = 2`).
  - The returned matrix is `t = (u=0, v=2, q=2^29, r=1)`. `p521_modinv32_update_fg_30_var` applies `t` to the true multi-limb integers, yielding `f' = 5` and `g' = 2^520 + 2`; both `cf & M30 == 0` and `cg & M30 == 0` still hold, and all `mul_cmp_30` assertions pass.
- Reproducing the full `VERIFY`-checked loop in Python completes in 51 iterations (within the `VERIFY`-mode limit `P521_JACOBI32_ITERATIONS = (3 * 521) / 30 = 52`), passes every `VERIFY_CHECK` in `p521_jacobi32_maybe_var`, `p521_modinv32_posdivsteps_30_var`, `p521_modinv32_update_fg_30_var`, and `p521_modinv32_mul_cmp_30`, and silently returns `-1` instead of `+1`.

### In-tree caller impact and parallel 64-bit site

- The sole in-tree caller `p521_fe_impl_is_square_var` (`p521/src/field_21x25_impl.h:389-403`) converts via `p521_fe_to_signed30` (`lines 325-343`), which masks every output limb with `M30 = 0x3fffffff`. Hence no in-tree call path supplies a limb `> M30`, keeping severity at `low`.
- Note: `p521_jacobi64_maybe_var` (`p521/src/modinv64_impl.h:622-685`) uses the same structure (`VERIFY_CHECK(g.v[j] >= 0)` at line 637 without `<= M62`, and bitwise OR at line 647).

### Suggested fix

1. Update the API comment in `p521/src/modinv32.h:40-42` to require `0 <= x->v[j] < 2^30` for all limbs `j` (or replace the bitwise OR with addition if unnormalized limbs are intended to be accepted, noting `int32_t` bounds).
2. Add `VERIFY_CHECK(g.v[j] <= (int32_t)(UINT32_MAX >> 2));` inside the `VERIFY` loop at `p521/src/modinv32_impl.h:520-523`.

### Severity justification

Per `policy/severity.yaml`, `low` covers "A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect." Because `p521_jacobi32_maybe_var` is `static` and its sole in-tree caller masks all limbs via `p521_fe_to_signed30`, no production field-squareness call is affected today, while the direct API contract and `VERIFY` guard allow a silent sign flip on valid-by-comment inputs.
