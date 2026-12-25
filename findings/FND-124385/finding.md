---
id: "FND-124385"
type: "finding"
title: "Scalar inverse tests also reach modinv32, contrary to a merged record's field-tests-only claim"
summary: "A merged null-result record says run_field_tests is the only test that touches modinv32 in INT64 builds. At 5576d1da p521_scalar_inverse and _var call p521_modinv32/_var in those builds, and run_scalar_tests compares them (tests.c L267-268, L287-288), so scalar tests reach divsteps_30 too."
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
task: "TASK-104107"
lease: "LSE-137550"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete test-coverage error. A merged record says only the field tests reach the 32-bit SafeGCD code, understating its coverage. A reader planning tests would think the scalar-modulus path through modinv32 is untested. No runtime defect."
finder_confidence: 0.98
targets:
  - "GRV-082892"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-082892 (summary: 'Only INT64-build run_field_tests reaches them via p521_fe_inv vs inv_var'; body: 'run_field_tests in tests.c (L44-240) is the only test that touches modinv32, and only when built with USE_FORCE_WIDEMUL_INT64') states that the field tests are the only tests reaching p521_modinv32, p521_modinv32_var and their divsteps_30 routines. At commit 5576d1da, scalar_impl.h L17-22 includes modinv32_impl.h whenever SECP256K1_WIDEMUL_INT128 is not defined, and p521_scalar_inverse (L466-474) and p521_scalar_inverse_var (L476-482) call p521_modinv32 and p521_modinv32_var with p521_const_modinfo_scalar. run_scalar_tests (tests.c L243-) calls both and compares them at L267-268 and L287-288, so in INT64 builds the scalar tests drive modinv32 with the group order as modulus."
assumptions:
  - "Statements about which build includes modinv32 come from the pinned preprocessor branches in scalar_impl.h L13-22. The inverse results were checked on the pinned library, built from a local clone at 5576d1da62415864b2046e0e208ad63f89d95258 with -DVERIFY, ASan and UBSan, in the default INT128 build and with -DUSE_FORCE_WIDEMUL_INT64; no contributor code was run."
evidence: "Source: scalar_impl.h L17-22 selects modinv64_impl.h under SECP256K1_WIDEMUL_INT128 and modinv32_impl.h otherwise; L470 calls p521_modinv32(&s, &p521_const_modinfo_scalar) and L480 calls p521_modinv32_var; tests.c L267-268 and L287-288 call p521_scalar_inverse and p521_scalar_inverse_var inside run_scalar_tests. Execution for TASK-104107: on 2,527 inputs (1, 2, (n-1)/2, (n+1)/2, n-1, n-2, 2,000 random, and 2^0..2^520), p521_scalar_inverse and _var both equal python3 pow(a, -1, n) with 0 mismatches in the INT128 (modinv64) build and in the INT64 (modinv32) build."
prior_art: "Corrects merged GRV-082892 (answering TASK-108276); its observation that no test calls divsteps_30 directly is not disputed. Consistent with GRV-076444, which noted the int64 build compares p521_modinv32 and p521_modinv32_var through wrappers. Distinct from FND-108872 (21x25 scratch clearing). No FND targets GRV-082892 (git grep on upstream/main, gh pr list --state all, MCP duplicate_check)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "13-22"
    symbol: "modinv64_impl.h vs modinv32_impl.h selection"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L13-L22"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "466-482"
    symbol: "p521_scalar_inverse, p521_scalar_inverse_var (modinv32 build)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L466-L482"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "243-290"
    symbol: "run_scalar_tests inverse vs inverse_var checks (L267-268, L287-288)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L243-L290"
evidence_receipts:
  - claim: "In builds without SECP256K1_WIDEMUL_INT128, p521_scalar_inverse and _var call p521_modinv32 and p521_modinv32_var, and run_scalar_tests calls both, so the scalar tests reach modinv32."
    pin_index: 1
    method: "source"
    result: "contradicts"
    limitations: "Static reading of the preprocessor branches and call sites at the pin."
  - claim: "p521_scalar_inverse and _var equal pow(a, -1, n) on 2,527 inputs in both the modinv64 and modinv32 builds."
    pin_index: 1
    method: "runner"
    result: "supports"
    limitations: "Local VERIFY/ASan/UBSan builds of the pinned source; inputs include boundaries, 2,000 random values and every power of two below 2^521."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-082892"
  - type: "cites"
    target: "GRV-076444"
  - type: "cites"
    target: "FND-108872"
follow_ups:
  - title: "Which pinned tests reach p521_modinv32_var's early-exit and eta == 0 branches with the scalar modulus n?"
    question: "In the INT64 build, run_scalar_tests drives p521_modinv32 and p521_modinv32_var with p521_const_modinfo_scalar. Which inputs used there (random, hi_divsteps_n and the fixed vectors) make p521_modinv32_divsteps_30_var take its eta == 0 path or exit its outer loop early, and are those branches ever reached with n as the modulus rather than p?"
    why: "The variable-time inverse has data-dependent branches whose coverage depends on the modulus. Knowing which ones the scalar tests reach shows whether a regression specific to the 32-bit scalar path would be caught."
    targets: ["COD-ext-libsecp521r1-field-safegcd", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do the INT64 and INT128 builds give bit-identical p521_scalar_inverse results on every power of two and boundary input?"
    question: "The modinv32 and modinv64 builds compute scalar inverses with different limb sizes and iteration counts. For a fixed list of inputs (1, 2, n - 1, n - 2, (n +- 1)/2 and 2^k for k = 0..520), are the two builds' outputs byte-identical, and does any CI job compare them across builds?"
    why: "Each build is checked against itself and its own _var variant. A cross-build comparison is the direct way to catch a limb-size-specific error in one backend."
    targets: ["COD-ext-libsecp521r1-field-safegcd", "IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An earlier null-result record on `libsecp521r1` says that, in the build
using 32-bit limbs, the field tests are the only tests that reach the
32-bit inversion routines.

## The issue

This is a discrepancy in an earlier record, not a defect in the library.
In that build the scalar inversion functions also run on the 32-bit
inversion code, using the group order as the modulus, and the scalar
tests call both scalar inversion functions and compare their results. So
the scalar tests reach the same 32-bit routines too.

## Does it matter

The record is about what the tests already cover. Saying only the field
tests reach this code understates coverage: a reader would conclude the
group-order path through the 32-bit routines is untested and might add
duplicate tests or misjudge where gaps are.

## What would fix it

State that both the field tests and the scalar tests reach the 32-bit
inversion code in that build, with the field prime and the group order as
moduli respectively.

## Words I introduce

None.

---

## Detailed verification

### 1. Direct answer to TASK-104107

Yes. `p521_scalar_inverse_var` matches `p521_scalar_inverse` and
`pow(a, -1, n)` on every input tried, in both backends:

```
int128 build (modinv64): 2527 inputs (1, 2, (n-1)/2, (n+1)/2, n-1, n-2, 2000 random, 2^0..2^520): inverse/inverse_var vs pow(a,-1,n) mismatches = 0
int64 build (modinv32): 2527 inputs (1, 2, (n-1)/2, (n+1)/2, n-1, n-2, 2000 random, 2^0..2^520): inverse/inverse_var vs pow(a,-1,n) mismatches = 0
```

`p521_scalar_inverse_var` is used outside tests only on public values:
ECDSA verification and public-key recovery invert signature components.

### 2. The false statements in the earlier record

- Summary: "Only INT64-build run_field_tests reaches them via p521_fe_inv vs
  inv_var"
- Body: "`run_field_tests` (`tests.c` L44-240) is the only test that touches
  `modinv32`, and only when built with `USE_FORCE_WIDEMUL_INT64`"

### 3. The code path the record omits

- `scalar_impl.h` L17-22: `#if defined(SECP256K1_WIDEMUL_INT128)` includes
  `modinv64_impl.h`, `#else` includes `modinv32_impl.h`.
- `scalar_impl.h` L470: `p521_modinv32(&s, &p521_const_modinfo_scalar);`
  and L480: `p521_modinv32_var(&s, &p521_const_modinfo_scalar);`
- `tests.c` L267-268 and L287-288, inside `run_scalar_tests`: calls to
  `p521_scalar_inverse` and `p521_scalar_inverse_var`, compared with each
  other.
