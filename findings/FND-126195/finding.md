---
id: "FND-126195"
type: "finding"
finding_type: "discrepancy"
title: "COMB_BLOCKS=0 override builds with warnings only and reaches a zero-iteration comb loop"
summary: "libsecp521r1's comb header has no range check on COMB_BLOCKS/COMB_TEETH. A COMB_BLOCKS=0 override compiles with warnings only on clang 14 and gcc 12 and then divides by zero in a zero-iteration comb loop; spacing stays >= 1 for all values >= 1."
authors: [200764]
agent:
  tool: "pi-docker"
  model: "glm-5.4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-096165"
lease: "LSE-139774"
claimed_severity: "informational"
severity_argument: "Informational. Triggering requires a build flag (COMB_BLOCKS=0 or COMB_TEETH<=0) that no shipped, tested, or documented configuration uses; the observed outcome is a loud fault (integer division by zero) at the first generator multiplication rather than a silent wrong result, and the default (11/6/8) and exhaustive-test (2/2/2) layouts are unaffected."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/precomputed_ecmult_gen.h:29-40 defines COMB_BLOCKS and COMB_TEETH through #ifndef defaults and derives COMB_SPACING/COMB_BITS/COMB_POINTS from them without any #if ... #error range check, unlike src/ecmult_gen.h:89-98 in the same repository. COMB_BLOCKS=0 is accepted by clang 14.0.6 and gcc 12.2 under the project's own warning set (p521/Makefile:19, no -Werror): both p521/src/secp521r1.c and p521/src/precomputed_ecmult_gen.c compile with warnings only (zero-size array). The resulting p521_ecmult_gen (p521/src/ecmult_gen_impl.h:41,53,63,68) evaluates a division by zero, declares a zero-length recoded array, runs the block loop at line 72 zero times so r is never initialised (first stays 1), and the process faults during p521_ecmult_gen_context_build. COMB_TEETH=0 and COMB_TEETH=-1 are likewise accepted by clang (gcc rejects them). For every COMB_BLOCKS >= 1 and COMB_TEETH >= 1 the derived COMB_SPACING = ceil(521/(B*T)) is >= 1 and COMB_BITS >= 521, so the lower-bound invariant itself holds by construction and is merely unenforced."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult_gen.h"
    blob: "11994fbe8a6c6aaf3ad96d3bd1933de944f7db44"
    lines: "17-42"
    symbol: "COMB_BLOCKS / COMB_TEETH defaults and COMB_RANGE, COMB_SPACING, COMB_BITS, COMB_POINTS derivation"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult_gen.h#L17-L42"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "33-112"
    symbol: "p521_ecmult_gen_scalar_diff, p521_ecmult_gen"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L33-L112"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precompute_ecmult_gen.c"
    blob: "a1c13793a1f83750c325f8109134efbcaf041838"
    lines: "41-43"
    symbol: "main (generator passing COMB_BLOCKS, COMB_TEETH, COMB_SPACING to p521_ecmult_gen_compute_table)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precompute_ecmult_gen.c#L41-L43"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen.h"
    blob: "86d4b4fd24d15604e9b2504b498d4ab4f5e7e9d3"
    lines: "89-109"
    symbol: "upstream #error sanity checks absent from the p521 port"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/ecmult_gen.h#L89-L109"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-109911"
    note: "Accepted low finding: positive COMB_BLOCKS/COMB_TEETH overrides compile against the mismatched checked-in table and return wrong keys. This record covers the distinct lower-bound case (0 or negative), where the block loop runs zero times and the first use faults."
  - type: "cites"
    target: "FND-115372"
    note: "Low finding: COMB_TEETH lacks the upstream [1,8] upper bound (generator tooth_pts[8] overrun). This record covers the missing lower bound instead."
  - type: "cites"
    target: "GRV-076529"
    note: "Same-day null result asserting that zero or negative overrides fail C89 compilation before ecmult_gen L68. Compiling the checked-out sources with clang 14 and gcc 12 shows COMB_BLOCKS=0 (both compilers) and COMB_TEETH=0/-1 (clang) compile with warnings only; the spacing >= 1 part of that record is confirmed."
  - type: "cites"
    target: "GRV-081090"
    note: "Verified positive layouts with COMB_BITS 577..1040 produce gn*G; complements this record's claim that the invariant holds by construction for all values >= 1."
prior_art: "searched findings/ and graveyard/ for COMB_TEETH|COMB_BLOCKS|COMB_SPACING: FND-109911/FND-115710 (positive overrides -> wrong table), FND-115372 (missing [1,8] upper bound), FND-119923 follow-up (generator line 18 evaluation order), GRV-076529 (spacing >= 1, compile-time impossibility claim), GRV-076808 (negative blocks wrap in generator), GRV-076838 (spacing <= 0 unreachable), GRV-081090 (positive layouts tested). None compiles the degenerate lower-bound overrides; none reports that they compile."
assumptions: "Compiler behaviour was checked with clang 14.0.6 and gcc 12.2.0 only, on x86-64, with the Makefile's WARN set and -O1/-O2. Other compilers may reject zero-size arrays as errors, which would make the degenerate case unreachable there."
evidence: "Isolated harness (/tmp/verify, --network none, clang 14.0.6 + gcc 12.2.0), sources read directly from the checked-out repository, unmodified. (1) Full -c compiles of p521/src/secp521r1.c and p521/src/precomputed_ecmult_gen.c with -std=c89 -pedantic -Wall -Wextra -Wno-long-long -Wno-unused-function -DECMULT_WINDOW_SIZE=13: default -> rc 0; -DCOMB_BLOCKS=0 -> rc 0 on clang (7 and 4 warnings, first 'zero size arrays are an extension' at precomputed_ecmult_gen.h:41) and rc 0 on gcc (8 and 13 warnings, 'ISO C forbids zero-size array'); -DCOMB_TEETH=0 and -DCOMB_TEETH=-1 -> rc 0 on clang, rc 1 on gcc ('variably modified p521_ecmult_gen_prec_table at file scope'); -DCOMB_BLOCKS=-1, -DCOMB_TEETH=32, -DCOMB_TEETH=33 -> rc 1 on both (negative array size at precomputed_ecmult_gen.h:41); -DCOMB_SPACING=0 -> rc 0 with redefinition warning only (COMB_SPACING is not #ifndef-guarded, L38 wins). (2) Runtime, -DCOMB_BLOCKS=0, UBSan, gcc: 'runtime error: division by zero' at ecmult_gen_impl.h:41:21 (COMB_BITS-1 in p521_ecmult_gen_scalar_diff), :53:23 and :53:14 ('variable length array bound evaluates to non-positive value 0'), :63:48, :68:16; process exits with a signal (rc -5 / -6) inside p521_ecmult_gen_context_build both with and without -DVERIFY. (3) Generator TU p521/src/precompute_ecmult_gen.c compiles under -DVERIFY with COMB_TEETH=9, 0 and COMB_BLOCKS=0 (rc 0, syntax-only): its only guard is VERIFY_CHECK(teeth >= 1 && teeth <= 8) at ecmult_gen_compute_table_impl.h:26, evaluated after (size_t)1 << (teeth-1) at line 18 and after table[COMB_BLOCKS][COMB_POINTS] at precompute_ecmult_gen.c:41. (4) Positive lower bound B=1,T=1: spacing 521, COMB_BITS 521, COMB_POINTS 1; the pinned generator tool built with -DVERIFY produced a 1x1 table and the library compiled cleanly; the differential harness against p521_ecmult_const did not complete (harness bug: it called p521_scalar_shr_int with n=0, tripping scalar_impl.h:337), so runtime correctness of the 1x1 layout rests on the algebraic argument plus GRV-081090's tested layouts, not on this run."
finder_confidence: 0.85
follow_ups:
  - title: "Re-blinding recursion: does p521_ecmult_gen on the old context give ge_offset = b*G and offset diff-b for every seed?"
    question: "In p521/src/ecmult_gen_impl.h:139-164, p521_ecmult_gen_blind(seed32 != NULL) computes ge_offset by calling p521_ecmult_gen with the *current* context (old scalar_offset, ge_offset, proj_blind) on the SHAKE256-derived scalar b, then installs proj_blind = f, ge_offset = gb and scalar_offset = diff - b. Verify algebraically and by test (every seed, including seeds that make f or b zero before the cmov fix-ups at L151/L157) that after re-blinding p521_ecmult_gen(gn) equals gn*G, and that p521_ge_set_gej at L161 never receives infinity (gb depends on the old ge_offset, not the new one)."
    why: "If the recursion used the new rather than the old offsets, or if gb could be infinity, every subsequent P-521 generator multiplication (pubkey derivation, nonce multiplication) would be shifted by a constant multiple of G or store (0,0) storage words."
    targets:
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
      - "IMP-ext-libsecp521r1"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Exhaustive-test scalar backend: do scalar_low.h halves and get_bits_limb32 satisfy the comb's 8-digit contract?"
    question: "Under EXHAUSTIVE_TEST_ORDER (7, 17, 61) the comb uses COMB_BLOCKS=2, COMB_TEETH=2, COMB_SPACING=2, COMB_BITS=8 (precomputed_ecmult_gen.h:20-26) and p521_ecmult_gen_scalar_diff doubles 7 times and adds -1/2 mod n (ecmult_gen_impl.h:34-45), while recoded[] is filled through p521_scalar_get_bits_limb32 with offset 0 and count 32 (ecmult_gen_impl.h:63-64). Verify that p521/src/scalar_low.h implements p521_scalar_half, p521_scalar_negate, p521_scalar_add and p521_scalar_get_bits_limb32 so that d = gn + scalar_offset wraps mod n and the 8 signed digits cancel diff exactly for all gn in [0, n-1] on each of the three orders, and that tests_exhaustive_order_impl.h:379 actually drives p521_ecmult_gen through all four blinding states."
    why: "The exhaustive test is the only exhaustive check of the signed-digit comb on this curve; a mismatch between the 8-digit offset algebra and the small-order scalar backend would hide a digit-mapping error that the default 528-bit layout only samples randomly."
    targets:
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
      - "IMP-ext-libsecp521r1"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

`p521/src/precomputed_ecmult_gen.h` lines 29-40 let a build override `COMB_BLOCKS` and `COMB_TEETH` (defaults 11, 6) and derive `COMB_SPACING` as `(521 + B*T - 1) / (B*T)`; lines 35-36 say capacity "must be >= 521 bits". The generator (`precompute_ecmult_gen.c` line 43) and comb loop (`ecmult_gen_impl.h` lines 68-104) use them directly. The root `src/ecmult_gen.h` lines 89-98 rejects bad values with `#error`; the P-521 copy does not.

## The issue

No compile-time check enforces the lower bounds. Values of at least 1 give spacing of at least 1, so default and exhaustive-test builds are sound. But `COMB_BLOCKS=0` is accepted by clang 14 and gcc 12 with the project's warning flags: library and table TUs compile with warnings only, giving a zero-iteration block loop, a zero-length digit array and a runtime division by zero. `COMB_TEETH=0` or `-1` is likewise accepted by clang. The first generator multiplication faults.

## Does it matter

Only a build passing `COMB_BLOCKS=0` or `COMB_TEETH<=0` is affected; no shipped configuration does. The outcome is a loud fault, not a silent wrong key, so this is informational. A same-day null result claimed such overrides cannot compile; the checked-out sources show otherwise. Positive overrides are covered by earlier records.

## What would fix it

Port the `#error` checks from `src/ecmult_gen.h` lines 89-98 into `precomputed_ecmult_gen.h`: `COMB_BLOCKS` in [1, 256], `COMB_TEETH` in [1, 8], capacity at least 521 bits. Add an `#error` in `precompute_ecmult_gen.c` unless the table was generated for the configured values.

## Words I introduce

"Zero-count loop": a loop whose body never executes because its bound is zero. "Digit array": the `recoded[]` words holding the bits of `gn + scalar_offset`.

---

## Detailed write-up

### 1. Macro derivation (`p521/src/precomputed_ecmult_gen.h`)

| Line | Definition |
|---|---|
| 20-26 | `EXHAUSTIVE_TEST_ORDER`: `COMB_BLOCKS 2`, `COMB_TEETH 2`, `COMB_SPACING 2`, `COMB_BITS 8`, `COMB_POINTS 2` (literal, no derivation) |
| 29-34 | `#ifndef COMB_BLOCKS` → 11; `#ifndef COMB_TEETH` → 6 (overridable) |
| 37 | `COMB_RANGE = ((P521_SC_BITS + COMB_BLOCKS * COMB_TEETH - 1) / (COMB_BLOCKS * COMB_TEETH))` with `P521_SC_BITS = 521` (`p521/src/curves/secp521r1.h:59`) |
| 38 | `COMB_SPACING = COMB_RANGE` (unconditional: `-DCOMB_SPACING=...` is overwritten, redefinition warning only) |
| 39 | `COMB_BITS = COMB_BLOCKS * COMB_TEETH * COMB_SPACING` |
| 40 | `COMB_POINTS = (1 << (COMB_TEETH - 1))` |
| 41 | `p521_ecmult_gen_prec_table[COMB_BLOCKS][COMB_POINTS]` |

No `#if`/`#error` follows. Upstream `src/ecmult_gen.h:89-109` has five: `COMB_BLOCKS` in [1,256], `COMB_TEETH` in [1,8], `COMB_BITS >= COMB_RANGE`, plus two efficiency checks.

### 2. Why the invariant holds for every value >= 1

For integers `B >= 1`, `T >= 1`: `COMB_RANGE = (521 + B*T - 1) / (B*T) = 1 + floor(520 / (B*T)) >= 1`, and `B*T*COMB_RANGE >= 521` by the ceiling property. Hence `comb_off = COMB_SPACING - 1 >= 0` (`ecmult_gen_impl.h:68`), the maximum bit index `COMB_TEETH*COMB_SPACING - 1 < COMB_BITS` stays inside `recoded[(COMB_BITS + 31) >> 5]`, and for `T <= 32` every shift count (`1U << tooth`, `bitdata << tooth`, `bits >> (T-1)`) lies in [0,31]. So the question's lower-bound invariant is true; it is simply not enforced.

### 3. Degenerate overrides: compile behaviour (clang 14.0.6, gcc 12.2.0, Makefile WARN set, no -Werror)

| Override | clang `secp521r1.c` / table TU | gcc `secp521r1.c` / table TU |
|---|---|---|
| (none) | rc 0 / rc 0 | rc 0 / rc 0 |
| `-DCOMB_BLOCKS=0` | rc 0 (7 / 4 warnings; "zero size arrays are an extension" at L41:70) | rc 0 (8 / 13 warnings; "ISO C forbids zero-size array") |
| `-DCOMB_TEETH=0` | rc 0 (10 / 14 warnings) | rc 1 ("variably modified 'p521_ecmult_gen_prec_table' at file scope") |
| `-DCOMB_TEETH=-1` | rc 0 (6 / 14 warnings) | rc 1 (same error) |
| `-DCOMB_BLOCKS=-1` | rc 1 (negative array size L41:70) | not re-tested |
| `-DCOMB_TEETH=32` / `33` | rc 1 (negative array size L41:83) | not re-tested |
| `-DCOMB_SPACING=0` | rc 0 (redefinition warning; L38 wins) | not re-tested |

The generator TU (`p521/src/precompute_ecmult_gen.c`, Makefile line 84 adds `-DVERIFY`) also compiles (`-fsyntax-only`) with `-DCOMB_TEETH=9`, `-DCOMB_TEETH=0`, `-DCOMB_BLOCKS=0`; its only guard is the runtime `VERIFY_CHECK(teeth >= 1 && teeth <= 8)` at `ecmult_gen_compute_table_impl.h:26`, placed after `(size_t)1 << (teeth - 1)` (line 18) and after the `table[COMB_BLOCKS][COMB_POINTS]` local at `precompute_ecmult_gen.c:41`. `blocks` and `spacing` have no check at all.

### 4. Degenerate override at runtime (`-DCOMB_BLOCKS=0`, gcc 12, `-fsanitize=undefined`)

```
ecmult_gen_impl.h:41:21: runtime error: division by zero          (COMB_BITS - 1 in p521_ecmult_gen_scalar_diff)
ecmult_gen_impl.h:53:23: runtime error: division by zero          (uint32_t recoded[(COMB_BITS + 31) >> 5])
ecmult_gen_impl.h:53:14: runtime error: variable length array bound evaluates to non-positive value 0
ecmult_gen_impl.h:63:48: runtime error: division by zero          (loop bound ((COMB_BITS + 31) >> 5))
ecmult_gen_impl.h:68:16: runtime error: division by zero          (comb_off = COMB_SPACING - 1)
```

Process terminated by a signal inside `p521_ecmult_gen_context_build`, both with and without `-DVERIFY`. Should a compiler constant-fold the division instead, the control flow is: `recoded` has 0 words, the fill loop runs 0 times, `comb_off` is garbage, the `for (block = 0; block < 0; ...)` at line 72 runs 0 times so `first` stays 1 and `r` is never written, and line 106 adds `ge_offset` to an uninitialised `r` before line 103 doubles it an unbounded number of times. None of these paths yields a defined result.

### 5. Positive lower bound (`COMB_BLOCKS=1, COMB_TEETH=1`)

Spacing 521, `COMB_BITS` 521, `COMB_POINTS` 1. The pinned generator built with `-DVERIFY` produced a 1x1 table and the library compiled cleanly. The differential harness against `p521_ecmult_const` did not complete in this run because the harness itself called `p521_scalar_shr_int(&s, 0)` (tripping `scalar_impl.h:337`); runtime correctness for this layout therefore rests on the algebra in section 2 and on GRV-081090's tested positive layouts, not on this run. This is stated as a limitation, not as evidence.

### 6. Relation to prior records

- FND-109911 (accepted, low): positive overrides compile against the 11x32 checked-in table and return wrong keys. Distinct path: here the block loop runs zero times and the first use faults.
- FND-115372 (low): missing *upper* bound on `COMB_TEETH`; generator overrun at 9. Distinct bound.
- GRV-076529 (same day): spacing >= 1 holds (confirmed here), but its statement that zero/negative overrides "fail C89 compilation" was derived in Python without compiling; section 3 shows `COMB_BLOCKS=0` compiles on both compilers and `COMB_TEETH<=0` compiles on clang.
- GRV-076808 / GRV-076838: generator-internal wrap and spacing <= 0 unreachable; unaffected by this record.
