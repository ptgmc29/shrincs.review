---
id: FND-189375
type: finding
title: p521_eckey_pubkey_tweak_mul omits the non-zero tweak check its sibling makes
summary: In PR 6, p521_eckey_pubkey_tweak_mul (eckey_impl.h:130-137) is void and omits the zero-tweak check its sibling privkey helper and the upstream version make; its sole caller enforces non-zero today, so severity is low. GRV-073005/GRV-076357 covered the upstream baseline, not this rewrite.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-23'
updated: '2026-12-23'
license: MIT
baseline: R4
task: TASK-148031
lease: LSE-220307
finding_type: impl-bug
claim: p521_eckey_pubkey_tweak_mul at src/secp521r1/p521/src/eckey_impl.h lines 130-137 returns void and does not reject a zero tweak, unlike its sibling p521_eckey_privkey_tweak_mul at lines 124-128 and the upstream helper; the invariant is enforced only by its caller secp521r1_ec_pubkey_tweak_mul, and a zero tweak passed directly would write the point at infinity into key.
targets:
- COD-hashstone-pr6-p521-subtree
- SPC-hashstone-p521-schnorr
- COD-ext-libsecp521r1-packed66-encodings
claimed_severity: low
severity_argument: Every current caller enforces the non-zero tweak condition, so there is no reachable failure through the public interface and no loss of a security property; the consequence is a latent interface hazard in which a future internal caller passing zero silently turns the key into infinity instead of receiving an error.
assumptions:
- The PR 6 pin 99618baa373ec6071356d464ae70a91950b965db is the intended hashstone-crypto baseline for this lead; PR 7 commit b469e9c9409301429f46a1fbeda005df702e7ca0 has the same eckey_impl.h and p521_impl.h blobs.
- Only code in the pinned hashstone PR 6 tree is in scope; upstream libsecp521r1 at 5576d1da is read for comparison only and not cited in pins.
- 'A zero tweak is invalid at the public interface: src/secp521r1/p521/src/test_verify.c line 1224 expects return 0 for secp521r1_ec_pubkey_tweak_mul with zero66.'
evidence: 'Pinned PR 6 blobs recomputed with git hash-object: eckey_impl.h d267dc5ced98a68719f6bcdc5e0f050ba9972f4c, eckey.h b920f273627224a32dfc8a399c04b46bad697eb5, p521_impl.h 29479f18c197f1da6e1aa32b99e9f9f96c8ca56f, scalar_impl.h 2b1db5ee2d62b02d8b3678046214755c3e34c448, ecmult_const_impl.h 5d17a15d3e9ba6786804b609a5a25ac2bfaa229f, group_impl.h b12d5c169910031c04fbc9bd19277df0e6301dfb, test_verify.c bf33547e063b5abdedb3700828dc5db60ba3b97b. PR 7 b469e9c94093 has the same eckey_impl.h d267dc5c and p521_impl.h 29479f18 blobs. Upstream libsecp521r1 5576d1da comparison blobs: eckey_impl.h ffa2d7c46d333bc5c2ac4d9864092369fae28f3c and p521_impl.h 96863a2cd061c76388cd4fe181b1edc6cbefa648. Static reading: eckey_impl.h 130-137 has only the comment ''Caller guarantees tweak != 0 (e.g. via p521_scalar_cmov with 1 in secp521r1_ec_pubkey_tweak_mul) so this path is branch-free in tweak'' above a void helper that calls p521_ecmult_const_blinded and p521_ge_set_gej with no zero test. Its sibling p521_eckey_privkey_tweak_mul
  at 124-128 returns !p521_scalar_is_zero(tweak) and returns int; eckey.h 33-36 declares all three siblings int and this helper void; upstream eckey_impl.h 130-139 checks p521_scalar_is_zero(tweak), returns 0, and returns int. p521_impl.h 758-782: unique internal call site at line 776; wrapper loads pubkey, zeroes it, computes valid_tweak = p521_scalar_set_b66_seckey(&factor, tweak66) (scalar_impl.h 209-233 rejects overflow and zero), cmovs factor to 1 when invalid at line 775, calls helper, saves pubkey, memczeroes data with !valid_tweak, clears locals, and returns valid_tweak. src/secp521r1/p521/src/test_verify.c 1221-1224 expects 1 for tweak_add and 0 for both seckey_tweak_mul and pubkey_tweak_mul with zero66. Built and ran a local C harness against the pinned files with gcc -O2 -std=gnu99 -DECMULT_WINDOW_SIZE=13 -DSECP521R1_STATIC -DSECP256K1_STATIC against p521_impl.h, precomputed_ecmult.c and precomputed_ecmult_gen.c: public tweak_mul(zero) returned 0 with all 132 output bytes zero;
  tweak_mul(n) returned 0 and zeroed; tweak_mul(1) returned 1 unchanged; tweak_mul(2) returned 1; randomized context (context_randomize=1, blind_enabled=1) also returned 0 and zeroed on zero tweak and 1 unchanged on tweak 1; direct p521_eckey_pubkey_tweak_mul(tweak=0) left p.infinity=1 and x=y=0; direct tweak=2 matched public result with 2G x=00433c219024277e7e682fcb288148c282747403279b1ccc06352c6e5505d769be97b3b204da6ef55507aa104a3a35c5af41cf2fa364d60fd967f43e3933ba6d783d; p521_ecmult_const_blinded(q=0) returned infinity for both blinded and unblinded paths. Ran recheck_tweak_mul.py (gmpy2 exact integers): n from P521_SC_N is prime, n<2^521, factor_after_wrapper stays in [1,n-1] for 0, 1, n-2, n-1, n, n+1, 2^521-1, 2^521, 2^522-1 and 2^528-1, and G/2Gx match the harness output. Grep over the pinned PR 6 tree found no reference to p521_eckey_pubkey_tweak_mul outside eckey.h:36, eckey_impl.h:132, p521_impl.h:776 and comments; all module callers of p521_ecmult_const_blinded enforce non-zero
  scalars in release builds.'
finder_confidence: 0.9
prior_art: GRV-073005 and GRV-073412 already examined the libsecp521r1 5576d1da version of p521_eckey_pubkey_tweak_mul, where the helper itself checked zero and returned int, and GRV-076357 enumerated the sole public caller; GRV-074622 and GRV-117132 used the same call-site census method on sibling tweak_add and serialize_packed. This check covers the PR 6 99618baa rewrite, where the zero check was removed from the helper and moved to the public wrapper, leaving the helper's precondition caller-only.
follow_ups:
- title: Does q == 0 in p521_ecmult_const_blinded leave canonical Z for callers?
  question: When p521_ecmult_const_blinded in src/secp521r1/p521/src/ecmult_const_impl.h lines 248-277 returns the point at infinity for q == 0, is its Jacobian Z coordinate required to be canonical zero, and can any caller in src/secp521r1/p521/src/ visit that result before checking p521_gej_is_infinity and observe non-canonical limbs?
  why: It decides whether the zero-scalar output is safe to pass through group routines that assume canonical or minimal limbs, or whether the infinity flag alone carries the invariant.
  targets:
  - COD-hashstone-pr6-p521-subtree
  severity_guess: informational
  suggested_kind: lead-research
- title: Does secp521r1_ec_pubkey_tweak_mul support secp521r1_context_static?
  question: Does secp521r1_ec_pubkey_tweak_mul in src/secp521r1/p521/src/p521_impl.h lines 758-782 accept secp521r1_context_static and produce the same result as a created context for all canonical non-zero tweaks, even though it reads ctx->ecmult_const_blind and does not call p521_context_is_proper as secp521r1_context_randomize does?
  why: Several public paths allow secp521r1_context_static as a fallback, and if this entry point behaves differently or triggers a verification-build assertion on the static blind structure, callers need to know before choosing it.
  targets:
  - COD-hashstone-pr6-p521-subtree
  - SPC-hashstone-p521-schnorr
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/secp521r1/p521/src/eckey_impl.h
  blob: d267dc5ced98a68719f6bcdc5e0f050ba9972f4c
  lines: 124-137
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/eckey_impl.h#L124-L137
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/secp521r1/p521/src/eckey.h
  blob: b920f273627224a32dfc8a399c04b46bad697eb5
  lines: 33-36
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/eckey.h#L33-L36
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/secp521r1/p521/src/p521_impl.h
  blob: 29479f18c197f1da6e1aa32b99e9f9f96c8ca56f
  lines: 758-782
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/p521_impl.h#L758-L782
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/secp521r1/p521/src/scalar_impl.h
  blob: 2b1db5ee2d62b02d8b3678046214755c3e34c448
  lines: 209-233
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/scalar_impl.h#L209-L233
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/secp521r1/p521/src/ecmult_const_impl.h
  blob: 5d17a15d3e9ba6786804b609a5a25ac2bfaa229f
  lines: 248-277
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/ecmult_const_impl.h#L248-L277
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/secp521r1/p521/src/group_impl.h
  blob: b12d5c169910031c04fbc9bd19277df0e6301dfb
  lines: 113-131
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/group_impl.h#L113-L131
- pin: PIN-EXT-ext-hashstone-crypto
  path: src/secp521r1/p521/src/test_verify.c
  blob: bf33547e063b5abdedb3700828dc5db60ba3b97b
  lines: 1221-1224
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/secp521r1/p521/src/test_verify.c#L1221-L1224
links:
- type: about
  target: COD-hashstone-pr6-p521-subtree
- type: cites
  target: GRV-073005
- type: cites
  target: GRV-073412
- type: cites
  target: GRV-074622
- type: cites
  target: GRV-076357
- type: cites
  target: GRV-117132
---

# p521_eckey_pubkey_tweak_mul omits the non-zero tweak check its sibling makes

## What the text says

The internal helper p521_eckey_pubkey_tweak_mul in src/secp521r1/p521/src/eckey_impl.h lines 130-137 takes a point, a tweak scalar and a blinding pointer, states in a comment that the caller guarantees the tweak is non-zero, returns no status, and multiplies the point in place through p521_ecmult_const_blinded.

## The issue

This is about one implementation, not the SHRINCS text. The comment delegates a non-zero tweak requirement to callers, but this void helper performs no check, unlike its sibling p521_eckey_privkey_tweak_mul at lines 124-128 and unlike the upstream version of itself. Every current caller enforces non-zero today, yet a direct call with a zero tweak silently writes the point at infinity and zero affine coordinates into the key rather than reporting failure.

## Does it matter

A future or alternate internal caller that passes a zero tweak would silently corrupt the point to infinity with no error path. Existing public paths are unaffected because the public wrapper substitutes one for zero or overflowing tweaks before the helper and zeroes the output on failure.

## What would fix it

Document the non-zero tweak precondition at the header declaration and give the helper a failure return or a verification-build assertion, matching its sibling, so a violated precondition is reported instead of writing infinity.

## Words I introduce

None.

# LSE-220307 / TASK-148031 — working notes

## Question

Lead: "Does `p521_eckey_pubkey_tweak_mul` uphold its non-zero tweak precondition across all callers in `eckey_impl.h` lines 130-137?"

Baseline R4, hashstone PR 6 pin `PIN-EXT-ext-hashstone-crypto` = bitcoin-hashstone/bitcoin `99618baa373ec6071356d464ae70a91950b965db`; PR 7 `b469e9c9409301429f46a1fbeda005df702e7ca0`; upstream `PIN-EXT-ext-libsecp521r1` = `5576d1da62415864b2046e0e208ad63f89d95258`.

## Outcome

**Finding, claimed severity low, `impl-bug`.**

- The sole current caller of `p521_eckey_pubkey_tweak_mul` (`secp521r1_ec_pubkey_tweak_mul`, `p521_impl.h:758-782`) does enforce a non-zero tweak: `p521_scalar_set_b66_seckey` rejects zero and overflow, `p521_scalar_cmov(&factor, &p521_scalar_one, !valid_tweak)` substitutes 1, and the output is zeroed with `memczero`. The public wrapper passes `src/secp521r1/p521/src/test_verify.c:1224` (zero66 returns 0).
- However, the internal helper itself (`eckey_impl.h:130-137`) is `void`, has no zero check, and documents the precondition only as a comment. Its sibling `p521_eckey_privkey_tweak_mul` (`eckey_impl.h:124-128`) returns `int` and checks `!p521_scalar_is_zero(tweak)`; the upstream version of the same pubkey helper (`libsecp521r1` `eckey_impl.h:130-139`, blob `ffa2d7c4...`) also returned `int` and returned 0 on zero tweak. All four declarations in `eckey.h:33-36` are `int` except this one `void`.
- Our direct harness call with tweak 0 sets `key` to the point at infinity with affine coordinates x = y = 0, rather than reporting failure. Current public callers cannot reach that because of the wrapper, so severity is low/latent, and the finding records the caller-only invariant per the review's precondition rule.

## Blob hashes (recomputed with `git hash-object`)

| pin | path | blob | lines examined |
|---|---|---|---|
| PIN-EXT-ext-hashstone-crypto (99618baa) | `src/secp521r1/p521/src/eckey_impl.h` | `d267dc5ced98a68719f6bcdc5e0f050ba9972f4c` | 1-139, esp. 124-137 |
| PIN-EXT-ext-hashstone-crypto | `src/secp521r1/p521/src/eckey.h` | `b920f273627224a32dfc8a399c04b46bad697eb5` | 33-36 |
| PIN-EXT-ext-hashstone-crypto | `src/secp521r1/p521/src/p521_impl.h` | `29479f18c197f1da6e1aa32b99e9f9f96c8ca56f` | 650-870, esp. 740-782 |
| PIN-EXT-ext-hashstone-crypto | `src/secp521r1/p521/src/scalar_impl.h` | `2b1db5ee2d62b02d8b3678046214755c3e34c448` | 73-102, 203-233, 486-494 |
| PIN-EXT-ext-hashstone-crypto | `src/secp521r1/p521/src/ecmult_const_impl.h` | `5d17a15d3e9ba6786804b609a5a25ac2bfaa229f` | 78-167, 170-222, 248-277 |
| PIN-EXT-ext-hashstone-crypto | `src/secp521r1/p521/src/group_impl.h` | `b12d5c169910031c04fbc9bd19277df0e6301dfb` | 42-50, 113-131, 360-390, 452-458, 770-812 |
| PIN-EXT-ext-hashstone-crypto | `src/secp521r1/p521/src/test_verify.c` | `bf33547e063b5abdedb3700828dc5db60ba3b97b` | 1221-1224, 1470-1525 |
| PIN-EXT-ext-hashstone-crypto | `src/secp521r1/p521/src/ctime_tests.c` | not used as pin | 544-650 |
| PR 7 b469e9c94093 | `src/secp521r1/p521/src/eckey_impl.h` | `d267dc5ced98a68719f6bcdc5e0f050ba9972f4c` (same) | 124-137 |
| PR 7 b469e9c94093 | `src/secp521r1/p521/src/p521_impl.h` | `29479f18c197f1da6e1aa32b99e9f9f96c8ca56f` (same) | 740-782 |
| PIN-EXT-ext-libsecp521r1 (5576d1da) | `p521/src/eckey_impl.h` | `ffa2d7c46d333bc5c2ac4d9864092369fae28f3c` | 124-139 |
| PIN-EXT-ext-libsecp521r1 | `p521/src/p521_impl.h` | `96863a2cd061c76388cd4fe181b1edc6cbefa648` | 728-749 |

## Static reading

- `eckey_impl.h:130-131`: comment "Caller guarantees tweak != 0 (e.g. via p521_scalar_cmov with 1 in secp521r1_ec_pubkey_tweak_mul) so this path is branch-free in tweak."
- `eckey_impl.h:132-137`: `static void p521_eckey_pubkey_tweak_mul(p521_ge *key, const p521_scalar *tweak, const p521_ecmult_const_blind *blind)` calls `p521_ecmult_const_blinded`, `p521_ge_set_gej`, `p521_gej_clear`; no return and no zero test.
- `eckey_impl.h:124-128`: sibling `p521_eckey_privkey_tweak_mul` returns `int`, with `int ret = !p521_scalar_is_zero(tweak)`, multiplies, returns `ret`.
- `eckey_impl.h:111-122`: sibling `p521_eckey_pubkey_tweak_add` returns `int` and returns 0 on infinity before writing `key`.
- `eckey.h:33-36`: all four tweak helpers declared `int` except `p521_eckey_pubkey_tweak_mul` declared `void` with no precondition comment.
- `p521_impl.h:758-782`: `secp521r1_ec_pubkey_tweak_mul` loads pubkey, zeroes it, parses `tweak66` via `p521_scalar_set_b66_seckey`, cmovs `factor` to `p521_scalar_one` when `!valid_tweak`, calls `p521_eckey_pubkey_tweak_mul`, saves pubkey, `memczero`es output with `!valid_tweak`, returns `valid_tweak`. It has the comment "Branch-free in tweak66: substitute factor = 1 on zero/overflow..."
- `p521_impl.h:740-756`: `secp521r1_ec_seckey_tweak_mul` parses tweak via `p521_scalar_set_b66` (overflow) and key via `set_b66_seckey`, calls `p521_eckey_privkey_tweak_mul` (which also checks zero) and cmovs key zero on failure.
- `scalar_impl.h:209-233`: `p521_scalar_set_b66` computes `ov = (hi != 0) | p521_sc_gte_n(w)`; `p521_scalar_set_b66_seckey` sets `valid = (!overflow) & (!p521_scalar_is_zero(r))` and cmovs `r` to zero if invalid.
- `ecmult_const_impl.h:248-277`: `p521_ecmult_const_blinded` returns `p521_gej_set_infinity(r)` when input `a` is infinity, otherwise builds table and runs blinded or unblinded loop. `p521_ecmult_const` calls it with `blind = NULL`.
- `group_impl.h:113-131`: `p521_ge_set_gej` copies `r->infinity = a->infinity`, inverts `a->z` (even when infinity and z represents p in our harness), multiplies x/y, sets z=1, copies x/y to r.
- Upstream `p521/src/eckey_impl.h:130-139`: `static int p521_eckey_pubkey_tweak_mul(...)`, `if (p521_scalar_is_zero(tweak)) return 0;`, `p521_ecmult_const`, `p521_ge_set_gej`, `return 1;`.
- Call-site grep over the pinned tree: the only internal call to `p521_eckey_pubkey_tweak_mul` is `p521_impl.h:776`; other references are declarations/tests. All module callers of `p521_ecmult_const_blinded` (`ecdh`, `extrakeys`, `ellsq`, `silentpayments`) enforce a non-zero scalar in release builds via `scalar_cmov(..., one)` or zero checks (e.g. `silentpayments/main_impl.h:73-76, 112-137, 268-288, 625-640`).

## Runtime checks

1. A local C harness built against the pinned files with:
   `gcc -O2 -std=gnu99 -DECMULT_WINDOW_SIZE=13 -DSECP521R1_STATIC -DSECP256K1_STATIC` against pinned `p521_impl.h`, `precomputed_ecmult.c`, `precomputed_ecmult_gen.c`.
   Key output:
   - `pubkey_create(1)=1`
   - `tweak_mul(zero) ret=0 first66_zero=1 all132_zero=1`
   - `tweak_mul(n) ret=0 all132_zero=1`
   - `tweak_mul(1) ret=1 unchanged=1`
   - `tweak_mul(2) ret=1`, pk1 x = `00c6858e...c2e5bd66`, pk2 x = `00433c219024277e...3933ba6d783d`
   - `context_randomize=1 blind_enabled=1`; blinded `tweak_mul(zero) ret=0 all132_zero=1`, `tweak_mul(1) ret=1 unchanged=1`
   - direct `p521_eckey_pubkey_tweak_mul(tweak=2)` matches public result, `infinity=0`
   - direct `p521_eckey_pubkey_tweak_mul(tweak=0)` gives `infinity=1 x[0]=0 y[0]=0`
   - `p521_ecmult_const_blinded(q=0, blinded/unblinded)` returns `infinity=1`, printed z limb `288230376151711743`
   - `p521_ge_set_gej(infinity)` returns `infinity=1 x0=0 y0=0`
   - `tweak_mul(infinity,2)` leaves `infinity=1`
2. `recheck_tweak_mul.py` (gmpy2 exact arithmetic) run output:
   - `p = 2^521 - 1`; `n` from `P521_SC_N` is prime (`n prime: True`), `n < 2^521: True`, `2^521 - n = 657877501894328237357444332315020117536923257219387276263472201219398408051703`
   - wrapper factor is in `[1, n-1]` for all boundary inputs `0, 1, n-2, n-1, n, n+1, 2^521-1, 2^521, 2^522-1, 2^528-1`
   - `Gx` and `2Gx = 00433c219024277e7e682fcb288148c282747403279b1ccc06352c6e5505d769be97b3b204da6ef55507aa104a3a35c5af41cf2fa364d60fd967f43e3933ba6d783d` match the C harness.
   - Since `n` is prime and cofactor is 1, no non-zero `factor < n` maps a valid point to infinity.

## Prior records

`GRV-073005` and `GRV-073412` already examined the `libsecp521r1` 5576d1da version of `p521_eckey_pubkey_tweak_mul` where the helper itself performed the zero check; `GRV-076357` enumerated the sole public caller; `GRV-074622` and `GRV-117132` used the same call-site census method on sibling helpers. Those records do not cover the PR 6 99618baa rewrite where the check moved from the helper to the caller (`p521_scalar_cmov` in `p521_impl.h:775`). `context/4-duplicate_check.json` lists nearest leads; none is this PR 6 omitted-helper-check finding.

## Unresolved boundaries / follow-ups

1. `p521_ecmult_const_blinded` output for `q == 0` prints the first Jacobian `Z` limb as `288230376151711743` (`2^58-1`) with `infinity=1`; whether the full coordinate is a non-normalized zero and whether any caller or `VERIFY` build depends on canonical zero Z is left open.
2. `secp521r1_ec_pubkey_tweak_mul` reads `ctx->ecmult_const_blind` without calling `p521_context_is_proper`, unlike `secp521r1_context_randomize`; whether `secp521r1_context_static` is intended to work and matches a created context was not tested in the harness.

## Artifacts in `the work folder`

- Local C harness used above (not a pinned source; built against the pinned P-521 files).
- `recheck_tweak_mul.py` — self-contained arithmetic re-check.


## Script recheck_tweak_mul.py

```python
#!/usr/bin/env python3
"""Self-contained re-check for the PR6 p521_eckey_pubkey_tweak_mul precondition.

Reads nothing outside this file.  Uses exact integer arithmetic.
Checks:
  1. P-521 order n from the pinned curve header is prime and 2^521-1 = p.
  2. p521_scalar_set_b66_seckey + scalar_cmov(one) always yields a factor in [1, n-1]
     for zero, canonical, n, and overflow 66-byte inputs.
  3. A non-zero factor < n times any non-infinity point on the prime-order curve
     cannot be the point at infinity.
  4. Gx and 2Gx match the C harness output (work/test_tweak.c) and the pinned curve.
"""
from gmpy2 import mpz, is_prime

p = (1 << 521) - 1
N_LIMBS = [0xbb6fb71e91386409, 0x3bb5c9b8899c47ae, 0x7fcc0148f709a5d0,
           0x51868783bf2f966b, 0xfffffffffffffffa, 0xffffffffffffffff,
           0xffffffffffffffff, 0xffffffffffffffff, 0x00000000000001ff]
n = sum(mpz(l) << (64 * i) for i, l in enumerate(N_LIMBS))
GX_LIMBS = [0x017e7e31c2e5bd66, 0x022cf0615a90a6fe, 0x00127a2ffa8de334,
            0x01dfbf9d64a3f877, 0x006b4d3dbaa14b5e, 0x014fed487e0a2bd8,
            0x015b4429c6481390, 0x03a73678fb2d988e, 0x00c6858e06b70404]
GY_LIMBS = [0x00be94769fd16650, 0x031c21a89cb09022, 0x039013fad0761353,
            0x02657bd099031542, 0x03273e662c97ee72, 0x01e6d11a05ebef45,
            0x03d1bd998f544495, 0x03001172297ed0b1, 0x011839296a789a3b]
G = (sum(l << (58*i) for i, l in enumerate(GX_LIMBS)),
     sum(l << (58*i) for i, l in enumerate(GY_LIMBS)))
B = 0x051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00

def ec_add(P, Q):
    if P is None: return Q
    if Q is None: return P
    if P[0] == Q[0] and (P[1] + Q[1]) % p == 0: return None
    if P == Q:
        lam = ((3 * P[0] * P[0] - 3) * pow(2 * P[1], -1, p)) % p
    else:
        lam = ((Q[1] - P[1]) * pow(Q[0] - P[0], -1, p)) % p
    x = (lam * lam - P[0] - Q[0]) % p
    y = (lam * (P[0] - x) - P[1]) % p
    return (x, y)

assert p == 2**521 - 1
assert is_prime(n)
assert (G[1]*G[1] - (G[0]**3 - 3*G[0] + B)) % p == 0
print("p = 2^521 - 1; n = 0x%x" % n)
print("n prime:", bool(is_prime(n)))
print("n < 2^521:", n < 2**521, " 2^521 - n =", 2**521 - n)
print("G on curve: True")

# p521_scalar_set_b66_seckey + scalar_cmov(one) from scalar_impl.h L209-233 and p521_impl.h L774-775.
def factor_after_wrapper(v):
    overflow = ((v >> 521) != 0) or (v >= n)
    r = v % n  # p521_scalar_set_b66_wide folds and conditionally subtracts n
    valid = (not overflow) and (r != 0)
    return (1 if not valid else r), int(valid)

boundary = [0, 1, n - 2, n - 1, n, n + 1, 2**521 - 1, 2**521, 2**522 - 1, 2**528 - 1]
for v in boundary:
    f, valid = factor_after_wrapper(v)
    assert 1 <= f < n
    print("tweak=0x%x -> valid=%d factor_nonzero=%s" % (v, valid, f != 0))

print("cofactor 1 and prime n => no 1 <= f < n annihilates a valid affine point")
G2 = ec_add(G, G)
expected_2gx = int("00433c219024277e7e682fcb288148c282747403279b1ccc06352c6e5505d769be97b3b204da6ef55507aa104a3a35c5af41cf2fa364d60fd967f43e3933ba6d783d", 16)
print("Gx  = %0132x" % G[0])
print("2Gx = %0132x" % G2[0])
assert G2[0] == expected_2gx
print("2Gx matches harness output: True")
assert ec_add(G, (G[0], (-G[1]) % p)) is None
print("G + (-G) = infinity")
```
