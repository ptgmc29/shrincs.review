---
id: "FND-121100"
type: "finding"
title: "p521_scalar_inverse in scalar_low_impl.h clobbers aliased input *x via *r = 0"
summary: "Under EXHAUSTIVE_TEST_ORDER, p521_scalar_inverse (p521/src/scalar_low_impl.h:168-180, called by p521_scalar_inverse_var at L182-184) sets *r = 0 before reading *x, so r == x clobbers every nonzero scalar to 0 and vacuously passes VERIFY_CHECK at L178, diverging from aliasing-safe scalar_impl.h."
authors: [251908455]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-094535"
lease: "LSE-133127"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml: concrete aliasing bug in the EXHAUSTIVE_TEST_ORDER scalar backend (p521/src/scalar_low_impl.h:168-184) that silently zeroes every nonzero input when r == x and defeats its own VERIFY_CHECK postcondition at L178, diverging from production scalar_impl.h (which is aliasing-safe); no production runtime impact because production builds use scalar_impl.h and current in-tree exhaustive test callers pass distinct pointers."
claim: "At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, production p521_scalar_inverse and p521_scalar_inverse_var (p521/src/scalar_impl.h:383-400 in 64-bit, L466-483 in 32-bit) copy *x into a local p521_modinv64_signed62 / p521_modinv32_signed30 before writing *r, making r == x safe and producing identical outputs for all a in [0, n - 1] (including 0 -> 0, 1 -> 1, n - 1 -> n - 1). In contrast, under EXHAUSTIVE_TEST_ORDER, p521_scalar_inverse at p521/src/scalar_low_impl.h:168-180 (and p521_scalar_inverse_var at L182-184, which delegates to it) writes *r = 0 at line 171 before reading *x in the loop condition (i * (*x)) % EXHAUSTIVE_TEST_ORDER == 1 at line 173. When r == x, line 171 overwrites *x with 0, causing every nonzero scalar x in [1, EXHAUSTIVE_TEST_ORDER - 1] (6/6 nonzero inputs for order 7, 16/16 for order 17, 60/60 for order 61) to silently evaluate to 0 and causing VERIFY_CHECK(*x == 0 || *r != 0) at line 178 to pass vacuously because *x was clobbered to 0. All other scalar operations in scalar_low_impl.h (p521_scalar_negate L128, p521_scalar_mul L154, p521_scalar_half L188) read their inputs before storing *r."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and clean-room Python 3 simulation; no upstream C code was compiled or executed."
  - "p521/src/scalar.h:39-40 declares p521_scalar_inverse(p521_scalar *r, const p521_scalar *a) and p521_scalar_inverse_var(p521_scalar *r, const p521_scalar *a) without restrict or non-aliasing preconditions, matching libsecp256k1 and production scalar_impl.h."
evidence: "Direct inspection and exact git blob SHA-1 verification of p521/src/scalar_low_impl.h (blob f8f7771f2433ba5a622a35dcaa225e986225c1fe, L168-184), p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d, L383-400, 466-483), and p521/src/scalar.h (blob 164c97e260fc3186ec65b413963686a74d06971b, L39-40), plus clean-room Python 3 simulation across all three supported EXHAUSTIVE_TEST_ORDER values (7, 17, 61): 6/6, 16/16, and 60/60 nonzero scalars are silently zeroed when r == x and pass line 178's VERIFY_CHECK(*x == 0 || *r != 0)."
finder_confidence: 0.99
prior_art: "Extends FND-108185 (COD-ext-libsecp521r1-scalar-group-ecmult) and FND-107698 (IMP-ext-libsecp521r1) by auditing output parity and r == a aliasing across both production scalar_impl.h and exhaustive scalar_low_impl.h backends. Checked GitHub PR search for scalar_low_impl and MCP duplicate_check (duplicate: false, max similarity 0.357): zero prior findings report this aliasing bug."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_low_impl.h"
    blob: "f8f7771f2433ba5a622a35dcaa225e986225c1fe"
    lines: "168-184"
    symbol: "p521_scalar_inverse, p521_scalar_inverse_var"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "383-400"
    symbol: "p521_scalar_inverse, p521_scalar_inverse_var (64-bit)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "466-483"
    symbol: "p521_scalar_inverse, p521_scalar_inverse_var (32-bit)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar.h"
    blob: "164c97e260fc3186ec65b413963686a74d06971b"
    lines: "39-40"
    symbol: "p521_scalar_inverse, p521_scalar_inverse_var declarations"
evidence_receipts:
  - claim: "p521/src/scalar_low_impl.h:171 writes *r = 0 before line 173 reads *x, so r == x clobbers *x to 0 for all nonzero scalars and passes line 178 VERIFY_CHECK(*x == 0 || *r != 0) vacuously."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Read-only static inspection, SHA-1 blob verification, and clean-room Python 3 simulation across orders 7, 17, and 61; no upstream C code executed."
  - claim: "Production p521/src/scalar_impl.h (L383-400 and L466-483) reads *x into a local signed62/signed30 struct before writing *r, upholding r == x aliasing safety."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Read-only static inspection and SHA-1 blob verification; no upstream C code executed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-108185"
    note: "Prior scalar-group-ecmult finding; this finding documents an in-place aliasing bug specific to scalar_low_impl.h p521_scalar_inverse."
  - type: "cites"
    target: "FND-107698"
    note: "Prior libsecp521r1 finding; this check establishes aliasing divergence between scalar_impl.h and scalar_low_impl.h."
follow_ups:
  - title: "Are all other scalar_low_impl.h binary/unary ops safe when r aliases a or b?"
    question: "In p521/src/scalar_low_impl.h, inspect p521_scalar_add, p521_scalar_mul, p521_scalar_negate, p521_scalar_half, and p521_scalar_split_g to verify whether any other low-order scalar routine writes to *r before finishing all reads from aliased input pointers."
    why: "Confirms whether p521_scalar_inverse is the sole aliasing hazard in the exhaustive-test scalar backend."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does tests.c or tests_exhaustive_order_impl.h test in-place p521_scalar_inverse(&a, &a)?"
    question: "In p521/src/tests.c and p521/src/tests_exhaustive_order_impl.h, verify whether any unit or exhaustive test invokes p521_scalar_inverse or p521_scalar_inverse_var with r == a, explaining why the scalar_low_impl.h aliasing bug is undetected in check-exhaustive-orders."
    why: "Identifies the exact test-coverage gap that allowed the r == x clobbering bug in scalar_low_impl.h to pass CI."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The scalar interface declares constant-time and variable-time modular inversion functions taking an output pointer and an input pointer without prohibiting pointer aliasing. In the production 64-bit and 32-bit implementations, both functions copy the input scalar into a local working buffer before writing the result, so calling them in place with the same pointer for input and output behaves identically to passing distinct pointers.

## The issue

In the small-order exhaustive-test scalar backend, modular inversion writes zero into the output pointer before entering the search loop that reads the input pointer. Because the variable-time wrapper delegates directly to this same function, calling either inversion routine in place with the same input and output pointer immediately overwrites the input with zero. Every nonzero scalar therefore evaluates to zero instead of its modular inverse, and the trailing debug assertion that checks whether the input was zero or the output is nonzero passes silently because the input itself was zeroed.

## Does it matter

Production builds are unaffected because they compile the full-width backend, and current in-tree exhaustive tests pass distinct pointers. However, the bug breaks the shared scalar aliasing contract under exhaustive-test builds, silently corrupting any future in-place caller or test while defeating its own debug guard.

## What would fix it

Read the input scalar into a local variable before clearing the output pointer, and use that local copy inside both the search loop and the trailing debug check.

## Words I introduce

- **Pointer aliasing**: Passing the same memory address for both an input parameter and an output parameter of a function (in-place operation).

## Detailed technical analysis

1. **Production parity and aliasing safety (`p521/src/scalar_impl.h:383-400`, `L466-483`, blob `8278df4baf268279963cdadd4825db7f699ccb2d`):**
   - Both 64-bit (`p521_scalar_to_signed62` -> `p521_modinv64` / `p521_modinv64_var` -> `p521_scalar_from_signed62`) and 32-bit (`p521_scalar_to_signed30` -> `p521_modinv32` / `p521_modinv32_var` -> `p521_scalar_from_signed30`) production implementations completely copy `*x` into stack-local `s` before modifying `*r`, so `r == x` is safe by construction.
   - Across `a in [0, n - 1]`, both `p521_modinv64` (`p521/src/modinv64_impl.h:491-534`) and `p521_modinv64_var` (`L537-590`) initialize `d = 0, e = 1, f = n, g = a` and end with `p521_modinv64_normalize_62(&d, f.v[8], modinfo)`: for `a = 0`, `g` stays `0`, `d` stays `0`, `f` stays `n > 0`, returning `0`; for `a in [1, n - 1]`, `n` is prime so both return the unique `a^-1 mod n` in `[1, n - 1]` (`1 -> 1`, `n - 1 -> n - 1`).
2. **Concrete aliasing defect under `EXHAUSTIVE_TEST_ORDER` (`p521/src/scalar_low_impl.h:168-184`, blob `f8f7771f2433ba5a622a35dcaa225e986225c1fe`):**
   - `L171`: `*r = 0;` executes before reading `*x` at `L173` (`if ((i * (*x)) % EXHAUSTIVE_TEST_ORDER == 1)`).
   - When `r == x`, `*x` becomes `0` at `L171`, so `(i * (*x)) % EXHAUSTIVE_TEST_ORDER == 0` for every `i in [1, EXHAUSTIVE_TEST_ORDER - 1]`.
   - `L178`: `VERIFY_CHECK(*x == 0 || *r != 0);` then observes `*x == 0` and passes silently even under `-DVERIFY`.
   - `p521_scalar_inverse_var` (`L182-184`) calls `p521_scalar_inverse(r, x)`, inheriting the identical defect.
   - Clean-room Python 3 simulation across all three configured orders confirms: `6/6` nonzero scalars clobbered for order `7`, `16/16` for order `17`, and `60/60` for order `61`, all passing `L178`.
   - Fix: save `uint32_t xv = *x;` before `*r = 0;` and reference `xv` at lines 173 and 178.
