---
id: "FND-172515"
type: "finding"
title: "p521_fe_equal leaves secret-derived field difference na uncleared on stack"
summary: "In libsecp521r1@5576d1da, p521_fe_equal (field_impl.h:25-35) computes 4p - a + b in local p521_fe na and returns without p521_fe_clear(&na). secp521r1_adaptor_extract (L323) calls it on secret check_T and public T, leaving na unzeroed after check_T is cleared."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon-high"
      role: "adversarial skeptic"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-938472"
lease: "LSE-196702"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Rated low under policy/severity.yaml (severity-4: "A deviation with no plausible
  path to a broken property; defence-in-depth suggestions"). Reading stale stack
  memory requires a separate memory-disclosure primitive such as a crash dump or
  uninitialized-stack read, actual stack persistence depends on compiler inlining
  and stack-slot allocation, and recovering a scrubbed coordinate of
  check_T = t_eff * G from residual na and public T does not directly solve the
  discrete logarithm for t_eff. It sits above informational because p521/README.md
  (lines 74-75) states that secret temporaries are explicitly wiped via
  secp256k1_memclear_explicit, secp521r1_adaptor_extract explicitly calls
  p521_ge_clear(&check_T) and p521_ge_clear(&T) at lines 326-327 while zeroing
  adaptor_secret66 on failure at line 331, p521_fe_impl_normalizes_to_zero in the
  21x25 backend explicitly scrubs its own local t[21] at field_21x25_impl.h:127,
  and p521_fe_equal passes address-taken &na (72 B in 9x58 release, 84 B in 21x25
  release) without calling p521_fe_clear(&na). Prior sibling stack-scrubbing
  omissions in libsecp521r1 (FND-108185, FND-108510, FND-116770, FND-139320,
  FND-169900, FND-171642) were rated low.
claim: >-
  This finding concerns rbitcoin-org/libsecp521r1 at commit
  5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1), not the
  SHRINCS specification. In p521/src/field_impl.h (lines 25-35), the constant-time
  field equality helper p521_fe_equal(const p521_fe *a, const p521_fe *b) declares
  a local p521_fe na (72 bytes in 9x58 release / 80 bytes under VERIFY; 84 bytes
  in 21x25 release / 92 bytes under VERIFY), computes na = (4*p - a) + b via
  p521_fe_negate(&na, a, 1) and p521_fe_add(&na, b), passes &na to
  p521_fe_normalizes_to_zero(&na), and returns directly without calling
  p521_fe_clear(&na) (defined four lines above at field_impl.h:21-23). In the
  21x25 backend, p521_fe_impl_normalizes_to_zero (field_21x25_impl.h:111-130)
  explicitly clears its own internal limb copy t[21] with
  secp256k1_memclear_explicit at line 127, yet its caller p521_fe_equal omits any
  wipe of na. In production, secp521r1_adaptor_extract
  (p521/src/modules/schnorrsig/main_impl.h:276-338) treats sig132, presig132,
  t = s - z, t_eff, check_Tj, and check_T = t_eff * G as secret (explicitly
  tainted in p521/src/ctime_tests.c:254-267 for both matching and mismatched
  adaptor points), invokes two p521_fe_equal calls at line 323
  (`ok &= p521_fe_equal(&check_T.x, &T.x) & p521_fe_equal(&check_T.y, &T.y);`),
  and then explicitly scrubs t_eff, check_Tj, check_T, and T at lines 324-327
  (plus adaptor_secret66 on failure at line 331 and s, z, t at lines 334-336).
  Because na is never cleared at the source level, whenever the compiler
  materializes na in stack memory (rather than fully inlining
  p521_fe_impl_normalizes_to_zero and eliminating na via SROA), residual stack
  memory retains the unreduced limbs na = 4*p - check_T.coord + T.coord for at
  least one coordinate (72 B on 9x58 / 84 B on 21x25 if callee-frame or slot
  reuse overwrites the first disjoint-lifetime call, or 144 B / 168 B if both
  calls receive separate slots). Combined with the caller-supplied public
  adaptor_point T, each surviving na algebraically recovers the corresponding
  scrubbed canonical coordinate check_T.coord = 4*p + T.coord - na bit-for-bit
  (fixing check_T up to +-y from x alone, or up to three curve points from y
  alone), and for T != G and t != 1 distinguishes scalar-overflow / zero-t
  rejections (where line 316 substitutes t_eff = 1, yielding check_T = G) from
  mismatched-point rejections (check_T = t * G) even though both return 0 with
  zeroed adaptor_secret66.
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and clean-room stdlib python3 -I algebraic verification; no upstream or contributor C code was compiled or executed."
  - "Observing residual stack memory after secp521r1_adaptor_extract returns requires a separate local memory-disclosure mechanism (such as a crash dump, core image, or uninitialized-stack read in a subsequent call)."
  - "Because p521_fe_equal is SECP256K1_INLINE and p521_fe_impl_normalizes_to_zero is a same-translation-unit static function without a noinline attribute, aggressive inlining and SROA may keep limbs in registers (9x58) or fold directly into t[21] (21x25, cleared at line 127), and disjoint-lifetime slot/frame reuse between the two line-323 calls may leave one coordinate's na (72 B / 84 B) rather than both (144 B / 168 B). The defect is the source-level omission of p521_fe_clear(&na)."
  - "All other in-scope production callers of p521_fe_equal (group_impl.h:348, 360, 362, 410, 415, 429) operate on public or already-declassified points (such as adaptor_presign line 172 after declassifying R at line 171); this finding relies strictly on the secret-tainted secp521r1_adaptor_extract path at schnorrsig/main_impl.h:323."
evidence: >-
  Static source inspection with git hash-object verification against
  PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and
  clean-room python3 -I verification (findings/FND-172515/evidence/verify_fe_equal_residue.py,
  findings/FND-172515/evidence/results.txt):
  (1) p521/src/field_impl.h (blob 9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46) lines
  21-35: p521_fe_clear is defined at L21-23 via secp256k1_memclear_explicit(a,
  sizeof(p521_fe)), while p521_fe_equal at L25-35 declares p521_fe na, runs
  p521_fe_negate(&na, a, 1) (L32) and p521_fe_add(&na, b) (L33), and directly
  returns p521_fe_normalizes_to_zero(&na) (L34) without calling p521_fe_clear(&na).
  (2) p521/src/field_9x58.h (blob f674335c7fd63473cfa05f61854f4f1e20b59d88) L16-19
  and p521/src/field_21x25.h (blob 7df9ca939b4d3f6d0ea38cefe04d568396827117) L16-19:
  sizeof(p521_fe) is 72 B (9 x uint64_t) on 9x58 release and 84 B (21 x uint32_t)
  on 21x25 release (+8 B under VERIFY).
  (3) p521/src/field_9x58_impl.h (blob 9add48b40288726187fb58d64249f0a3587b246b)
  L139-157, L286-294, L324-329 and p521/src/field_21x25_impl.h (blob
  0ba766e7357c1d18aebd5e841677ca7de5f9924e) L111-130, L219-225, L249-252:
  negate_unchecked(m=1) sets k = 4 so na = 4*p - a + b (limb range [3*M, 5*M],
  no wrap); p521_fe_impl_normalizes_to_zero takes const p521_fe *r without
  modifying na, and on 21x25 explicitly scrubs t[21] at L127.
  (4) p521/src/modules/schnorrsig/main_impl.h (blob
  1388b9f9aba2f0ae14d5b561a090cee6b1fba50e) L276-338: secp521r1_adaptor_extract
  computes t = s - z (L305-309) and check_T = t_eff * G (L314-318), normalizes
  check_T and T (L319-322), calls p521_fe_equal(&check_T.x, &T.x) and
  p521_fe_equal(&check_T.y, &T.y) at L323, and explicitly scrubs t_eff, check_Tj,
  check_T, and T at L324-327 plus s, z, t at L334-336.
  (5) p521/src/ctime_tests.c (blob ae2df246c225fc0d39776ca1858ed25c598b32b4)
  L254-267: taints adap_sig and presig as secret for both matching (ret == 1) and
  mismatched adaptor point (ret == 0) calls to secp521r1_adaptor_extract.
  (6) p521/README.md (blob 7a31248104e815790ffd60f8a6753c8530e94a42) L74-75:
  documents explicit stack scrubbing of secret temporaries via
  secp256k1_memclear_explicit.
  (7) Clean-room python3 -I verification reproduces exact 9x58 and 21x25 na limbs
  for mismatched (check_T = 2*G vs T = G), matching (check_T = T = 2*G -> na = 4*p),
  and overflow/zero-t (t_eff = 1 -> check_T = G vs T = 2*G) cases, demonstrating
  exact bit-for-bit algebraic recovery of each check_T coordinate from (na, T).
  (8) Direct answer to TASK-938472 / LEAD-auto-FND-119191-1: p521/src/field_21x25_impl.h
  L380-387 confirms p521_fe_impl_inv_var omits secp256k1_memclear_explicit on tmp
  (84 B) and s (72 B) identically to 9x58 L417-424, and exhaustive grep of all
  p521_fe_inv_var call sites confirms zero additional 32-bit-only callers beyond
  the shared paths already tracked by FND-119191, FND-140960, and GRV-110200.
finder_confidence: 0.98
prior_art: >-
  Checked local findings, graveyard records, open PRs, and MCP duplicate_check
  (duplicate: false). GRV-081203 audited p521_fe_equal at schnorrsig/main_impl.h:323
  for constant-time control flow and {0, 1} return domain and raised unresolved
  follow-up LEAD-auto-GRV-081203-1 asking whether local na stays unscrubbed on the
  stack; no prior finding or graveyard answers it. FND-119191 (which raised
  TASK-938472 / LEAD-auto-FND-119191-1), FND-140960, and GRV-110200 already cover
  the variable-time p521_fe_impl_inv_var / p521_modinv32_var secret-path and stack
  scrubbing issues on 21x25; this finding answers that lead in the write-up and
  reports the distinct, previously unreported p521_fe_equal na scrubbing omission
  on the same field target. Distinct from sibling low stack-scrubbing findings
  FND-108185, FND-108510, FND-116770, FND-139320, FND-169900, and FND-171642
  (different functions and variables).
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "21-35"
    symbol: "p521_fe_clear and p521_fe_equal"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L21-L35"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "111-130"
    symbol: "p521_fe_impl_normalizes_to_zero (21x25)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L111-L130"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "139-157"
    symbol: "p521_fe_impl_normalizes_to_zero (9x58)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L139-L157"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "276-338"
    symbol: "secp521r1_adaptor_extract"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L276-L338"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "252-269"
    symbol: "secp521r1_adaptor_extract constant-time test"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L252-L269"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "74-75"
    symbol: "Explicit stack scrubbing guarantee"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L74-L75"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "369-387"
    symbol: "p521_fe_impl_inv and p521_fe_impl_inv_var (21x25)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L369-L387"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "FND-119191"
    note: "Raised TASK-938472 / LEAD-auto-FND-119191-1 on 21x25 p521_fe_impl_inv_var; this finding answers that lead and reports the distinct unscrubbed p521_fe na local in p521_fe_equal."
  - type: "cites"
    target: "GRV-081203"
    note: "Verified constant-time {0, 1} return behavior of p521_fe_equal at schnorrsig/main_impl.h:323 and asked whether local na remains unscrubbed; this finding confirms the omission and demonstrates exact recovery of each check_T coordinate from (na, T)."
  - type: "cites"
    target: "GRV-110200"
    note: "Documented the 21x25 p521_fe_impl_inv_var / p521_modinv32_var stack-clearing omission; confirms no separate finding is warranted for inv_var alone."
  - type: "cites"
    target: "FND-171642"
    note: "Sibling low stack-scrubbing omission on scalar volatile flags in the same secp521r1_adaptor_extract path."
---

## What the text says

The P-521 reference library states that secret temporaries are explicitly wiped with a compiler-barrier clear before returning. In Schnorr adaptor extraction, the implementation computes the candidate point in constant time, compares both coordinates against the supplied adaptor point, and explicitly wipes the candidate point and scalars before returning. In the 32-bit field backend, the zero-normalization helper also wipes its own local limb buffer.

## The issue

The shared constant-time field equality helper computes the unreduced difference between its operands in a local field-element structure, passes its address to the zero-normalization helper, and returns without wiping that local structure. During adaptor extraction, any build that materializes this temporary on the stack leaves the unreduced difference uncleared for at least one coordinate, or both if separate stack slots are allocated.

## Does it matter

On a mismatched adaptor point or scalar-overflow fallback, adaptor extraction zeroes its output and scrubs its points, yet a surviving stack difference still equals four times the prime minus a candidate coordinate plus the public coordinate. Combined with local memory disclosure and the public point, subtracting those limbs recovers the scrubbed coordinate bit-for-bit and can distinguish overflow rejections from point mismatches. Because this requires separate stack disclosure and depends on compiler optimization, it is a low-severity defense-in-depth deviation.

## What would fix it

Save the zero-normalization boolean locally, explicitly wipe the local difference structure, and then return the saved boolean.

## Words I introduce

None.

## Detailed write-up

### 1. Missing stack wipe in `p521_fe_equal` (`p521/src/field_impl.h:25-35`)

At `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`), `p521/src/field_impl.h` (blob `9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46`) defines `p521_fe_clear` at lines `21-23` as a direct wrapper around `secp256k1_memclear_explicit(a, sizeof(p521_fe))`, and immediately defines `p521_fe_equal` at lines `25-35`:

- Line `26`: declares `p521_fe na;` (`72` bytes in `9x58` release builds from `uint64_t n[9]` in `p521/src/field_9x58.h:16-19`; `84` bytes in `21x25` release builds from `uint32_t n[21]` in `p521/src/field_21x25.h:16-19`; `+8` bytes under `VERIFY`).
- Line `32`: calls `p521_fe_negate(&na, a, 1)`, which sets `k = 2 * (1 + 1) = 4` (`field_9x58_impl.h:287-293`, `field_21x25_impl.h:220-224`) so `na.n[i] = 4 * M - a->n[i]` on lower limbs and `4 * TOPM - a->n[top]` on the top limb (value `4p - a`).
- Line `33`: calls `p521_fe_add(&na, b)`, yielding `na.n[i] = 4 * M - a->n[i] + b->n[i]` (range `[3*M, 5*M]`, no integer wrap) and `na.n[top] = 4 * TOPM - a->n[top] + b->n[top]` (unreduced integer value `4p - a + b`).
- Line `34`: executes `return p521_fe_normalizes_to_zero(&na);`, returning immediately without invoking `p521_fe_clear(&na)`.

On both field backends, `p521_fe_impl_normalizes_to_zero` is declared `static int` (without `SECP256K1_INLINE`, though also without a `noinline` attribute) taking `const p521_fe *r` (`p521/src/field_9x58_impl.h:139-157`, `p521/src/field_21x25_impl.h:111-130`) and does not modify `*r`. In `field_21x25_impl.h:127`, `p521_fe_impl_normalizes_to_zero` explicitly calls `secp256k1_memclear_explicit(t, sizeof(t))` on its internal `uint32_t t[21]` buffer, confirming that this primitive is intended to avoid leaving field-element copies on the stack—yet its caller `p521_fe_equal` omits any source-level wipe of `na`. While aggressive compiler inlining plus SROA could register-promote `na` on `9x58` or fold it into `t[21]` on `21x25`, any build that materializes `&na` on the stack leaves `na` unzeroed.

### 2. Reachability from secret-tainted `secp521r1_adaptor_extract`

In `p521/src/modules/schnorrsig/main_impl.h` (blob `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e`, lines `276-338`), `secp521r1_adaptor_extract` computes `t = s - z` (lines `305-309`), conditionally replaces `t_eff` with `1` when `!ok` (line `316`), computes `check_T = t_eff * G` in constant time (`p521_ecmult_gen` + `p521_ge_set_gej`, lines `317-318`), normalizes `check_T.x`, `check_T.y`, `T.x`, and `T.y` (lines `319-322`), and evaluates at line `323`:

```c
ok &= p521_fe_equal(&check_T.x, &T.x) & p521_fe_equal(&check_T.y, &T.y);
```

Lines `324-327` then explicitly scrub `t_eff`, `check_Tj`, `check_T`, and `T`, line `331` zeroes `adaptor_secret66` via `secp256k1_memczero` when `!ok`, and lines `334-336` scrub `s`, `z`, and `t`. `p521/src/ctime_tests.c` (blob `ae2df246c225fc0d39776ca1858ed25c598b32b4`, lines `254-267`) explicitly marks `adap_sig` and `presig` secret for both matching (`ret == 1`) and mismatched (`ret == 0`) adaptor points; neither `check_T` nor `t` is declassified.

Because the two `p521_fe_equal` calls at line `323` are non-nested with disjoint lifetimes (and unspecified bitwise-`&` evaluation order), callee-frame reuse or stack-slot coloring may reuse a single `na` slot (`72` bytes on `9x58`, `84` bytes on `21x25`), leaving the second-evaluated coordinate's `na` intact; if separate stack slots are allocated, both `na_x` and `na_y` (`144` bytes on `9x58`, `168` bytes on `21x25`) persist simultaneously. For each surviving coordinate `coord` in `{x, y}`:

- `na.n[i] = 4*M - check_T.coord.n[i] + T.coord.n[i]` (top limb `4*TOPM - check_T.coord.n[top] + T.coord.n[top]`)

Given the caller-supplied public `adaptor_point` `T = (T.x, T.y)`, every canonical limb of `check_T.coord` is recovered directly:

- `check_T.coord.n[i] = 4*M + T.coord.n[i] - na.n[i]` (top limb `4*TOPM + T.coord.n[top] - na.n[top]`)

Recovering `check_T.x` alone determines `check_T` up to `±y` on NIST P-521; recovering `check_T.y` alone restricts `check_T.x` to at most three roots of `x^3 - 3x + b - y^2 = 0 (mod p)`. Moreover, for any `T != G` and `t != 1`, recovering either coordinate distinguishes scalar-overflow / zero-`t` rejection (line `316` substitutes `t_eff = 1`, so `check_T = G`) from mismatched-point rejection (`check_T = t * G`) even though both return `0` with zeroed `adaptor_secret66`.

Clean-room `python3 -I` verification (`findings/FND-172515/evidence/verify_fe_equal_residue.py`, recorded in `findings/FND-172515/evidence/results.txt`) confirms exact limb-for-limb and integer recovery on both `9x58` and `21x25` for:
1. Mismatched adaptor point (`check_T = 2*G`, public `T = G`): recovers exact `check_T.x` and `check_T.y` (`9x58` `na_x[0] = 0x114044fe08784525`, `na_x[8] = 0x883496c7692dc82`; `21x25` `na_x[0] = 0x8784525`, `na_x[20] = 0x883492`).
2. Matching adaptor point (`check_T = T = 2*G`): `na` equals exact `4*p` (`4*M` on lower limbs, `4*TOPM` on top limb).
3. Scalar-overflow or zero-difference rejection (`ok == 0` at line `309`, so line `316` sets `t_eff = 1` and `check_T = G` against public `T = 2*G`): recovers exact `G = (Gx, Gy)` on both `x` and `y`.

### 3. Exhaustive check of other `p521_fe_equal` callers

Every other in-scope caller of `p521_fe_equal` operates on public or already-declassified inputs:
- `p521/src/group_impl.h` lines `348` (`p521_ge_impl_is_valid_var`), `360`/`362` (`p521_ge_impl_eq_var`), `410`/`415` (`p521_gej_impl_eq_var`), and `429` (`p521_gej_impl_eq_x_var`) are variable-time public-point helpers; in `secp521r1_adaptor_presign` (`schnorrsig/main_impl.h:172`), `R` is explicitly declassified at line `171` before calling `p521_ge_eq_var(&R, &T)`.
- `p521/src/field_impl.h:55` (and `#ifdef VERIFY` line `61`) inside `p521_fe_sqrt` is called in scope only by `p521_ge_set_xo_var` (`group_impl.h:294`) and `p521_fe_impl_is_square_var` (`field_9x58_impl.h:438`, `field_21x25_impl.h:401`), which are public-key/verification helpers.

### 4. Direct answer to `TASK-938472` (`LEAD-auto-FND-119191-1`)

Static inspection of `p521/src/field_21x25_impl.h` (blob `0ba766e7357c1d18aebd5e841677ca7de5f9924e`, lines `369-387`) answers both halves of `LEAD-auto-FND-119191-1`:
1. **Identical `memclear` omission:** Yes. While constant-time `p521_fe_impl_inv` (lines `369-378`) clears `s` (`72` B) and `tmp` (`84` B) via `secp256k1_memclear_explicit` at lines `376-377`, variable-time `p521_fe_impl_inv_var` (lines `380-387`) omits both clears identically to the `9x58` implementation (`p521/src/field_9x58_impl.h:417-424`).
2. **No additional 32-bit-only secret callers:** Exhaustive search across `p521/src/` shows `p521_fe_inv_var` is dispatched uniformly via `p521/src/field.h:73` / `p521/src/field_impl.h:317-325` with zero `#if defined(SECP256K1_WIDEMUL_INT64)`-guarded callers; all in-scope production call sites (`group_impl.h:138, 208`; `ecmult_impl.h:212, 426, 434, 441, 447, 454, 622`) are backend-agnostic. The secret-tweak paths reaching `p521_fe_impl_inv_var` on `21x25` (Silent Payments `t_k` and label batch, plus static-context `secp521r1_keypair_tweak_add`) are already documented in `FND-119191`, `FND-140960`, and `GRV-110200`.

### 5. Remediation

In `p521/src/field_impl.h:25-35`, capture the return value and scrub `na` before returning:

```c
SECP256K1_INLINE static int p521_fe_equal(const p521_fe *a, const p521_fe *b) {
    p521_fe na;
    int ret;
    P521_FE_VERIFY(a);
    P521_FE_VERIFY(b);
    P521_FE_VERIFY_MAGNITUDE(a, 1);
    P521_FE_VERIFY_MAGNITUDE(b, 30);

    p521_fe_negate(&na, a, 1);
    p521_fe_add(&na, b);
    ret = p521_fe_normalizes_to_zero(&na);
    p521_fe_clear(&na);
    return ret;
}
```
