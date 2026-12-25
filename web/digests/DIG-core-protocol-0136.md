---
id: "DIG-core-protocol-0136"
type: "web-digest"
title: "libsecp521r1 SafeGCD modinv64/modinv32 Divsteps, Bounds, Normalization, and CT Masks (Shard 0136)"
summary: "Synthesizes 40 accepted core-protocol graveyard records anchored on COD-ext-libsecp521r1-field-safegcd covering modinv64/modinv32 divsteps cancellation, iteration margins, normalize_62/normalize_30 bounds and scrubbing, Jacobi updates, blinding ingress, and magnitude-8 field mul/sqr."
authors: [180879203]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: none
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-943140"
lease: "LSE-192625"
stratum: "core-protocol"
targets:
  - "COD-ext-libsecp521r1-field-safegcd"
themes:
  - "modinv64"
  - "modinv32"
  - "divsteps"
  - "safegcd-normalize"
  - "safegcd-bounds"
  - "field-mul"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
inputs_merkle_root: "709160b49e2da0c64a37869e0e8d8306e248f71670b838f15fcb600c1a06d594"
records:
  - id: "GRV-074233"
    sha256: "50803efb189db9d2480faf4edff9ed74fa53b5d0f4700be899c82e9f72784523"
    state: "accepted"
  - id: "GRV-074241"
    sha256: "78f0039c1e3902768286865e1c8f208a1548c39dbd1bccbbad40c31f69144d16"
    state: "accepted"
  - id: "GRV-074250"
    sha256: "0bc0c0a0c9cfc8bbe13dc44e5de54b6683129068ad8515da4fcbfd6dbb703a3d"
    state: "accepted"
  - id: "GRV-074262"
    sha256: "31b40ecaa7eea9f7e94b1907d6b6a04fc367b03aa47fb1e36e38a012c125e0a2"
    state: "accepted"
  - id: "GRV-074273"
    sha256: "514c77086281864d180bd0d06d242456cf307698c680aef9d5dc2b8590d271f2"
    state: "accepted"
  - id: "GRV-074306"
    sha256: "f75481be84db5b17d62371cfc3fdd88f6cc2dd6302586c9a31f240104cc63f53"
    state: "accepted"
  - id: "GRV-074309"
    sha256: "b42a66bb5efe7a820373d981be062cc20a16a7c7946ae84dd71154a7185782d4"
    state: "accepted"
  - id: "GRV-074316"
    sha256: "c7b7bc8ba27d3242977cd65fe674cf7db308d1628df1fb3725df2e5ffa42a923"
    state: "accepted"
  - id: "GRV-074317"
    sha256: "43e73d312cdce056151e2f8914c7327e391410fcee50da5a97c63d887d88bccd"
    state: "accepted"
  - id: "GRV-074320"
    sha256: "e7a7a47467890aee02753dbcf46ce654f1c1efc1bb13d47c06c488a615517def"
    state: "accepted"
  - id: "GRV-074332"
    sha256: "28ceb0070370407f6444be0d330e99b6fbc2c4be615323e61c6edab6bce39cdc"
    state: "accepted"
  - id: "GRV-074335"
    sha256: "70b9428619457759d0b5d66b096cff7ad7bc4ce05a1aff0bce8d6b4d65613fea"
    state: "accepted"
  - id: "GRV-074341"
    sha256: "4ebbdd2be8205cb707fd331fd44715ef552d8a96b1c568487f941104ae7abe81"
    state: "accepted"
  - id: "GRV-074351"
    sha256: "68a6db6e0adf41c007305e754993a72ab97fd31af3cb564d63e7391b45189a50"
    state: "accepted"
  - id: "GRV-074361"
    sha256: "9705bce1e8568707e4026f28ea93e299637ab3fc0891add789f631febb3df960"
    state: "accepted"
  - id: "GRV-074371"
    sha256: "8cd1a749fd65b0b5e4d0a12869c37ed8eaf864ca880e6cdbd520504b6689a64c"
    state: "accepted"
  - id: "GRV-074391"
    sha256: "3c84c3cce0898f89d2ce782a1a86e9559aee2a93b65e2b6888458872466dbe43"
    state: "accepted"
  - id: "GRV-074406"
    sha256: "3decfdfecc60693235b2cc1da11903a343dc1cf7fbc931fa74b801ccd0686314"
    state: "accepted"
  - id: "GRV-074427"
    sha256: "be662ae223408577abfb1bfb442ff67d2da7fde073a09ad584ae08a8bf4b2879"
    state: "accepted"
  - id: "GRV-074431"
    sha256: "ea5c77dfcb132fc509c61e6f2d6df563f5e0d8d90f1eb8092d91a7b8d964c0e3"
    state: "accepted"
  - id: "GRV-074438"
    sha256: "910431810b36520ca605d2b0ed6ee60f6616bb2d91f0e2b6034d0ea503d92ec3"
    state: "accepted"
  - id: "GRV-074452"
    sha256: "fb7f425fafcce18dc6280f8917ba00bee27e95e05ec9b241d3a67542531416fc"
    state: "accepted"
  - id: "GRV-074453"
    sha256: "cf9f3274c969df90ae7a1a1db4b819a188d233f51ed96bac19cc4ff7f04c0895"
    state: "accepted"
  - id: "GRV-074468"
    sha256: "24979c6385743cb2bdef079eb541345b5ac04886d3f95394c9750e04156349cb"
    state: "accepted"
  - id: "GRV-074479"
    sha256: "6cfa1bec6dd8fa4d774331f6fde584fb8f7d62ac7cfdd0f318374f121ec2902e"
    state: "accepted"
  - id: "GRV-074483"
    sha256: "287a6be4d12683625ccde56a675ab8cd630c65c07b4bbff7055f72bf8bbbc208"
    state: "accepted"
  - id: "GRV-074484"
    sha256: "36531885d5d90e09773cee08b3f93401476bf697c93e2ed02ce3449c7938a281"
    state: "accepted"
  - id: "GRV-074489"
    sha256: "e34d83866f5f67f55b3be84b7b0af43518d72baff6e968dc1f7ff44fcd02f719"
    state: "accepted"
  - id: "GRV-074495"
    sha256: "e44cf490a518835c45cea7f902bffd074c89184f0d4a9b28e6b01fade91f7956"
    state: "accepted"
  - id: "GRV-074519"
    sha256: "b068706eb749705d50240f16b39a00a5feabf1d9eaa0ee067370e20cdb620790"
    state: "accepted"
  - id: "GRV-074526"
    sha256: "28411f610f2e454cd478ccf3a20c38132e4668d83d8f1cb5aaf0bd05aaf923b2"
    state: "accepted"
  - id: "GRV-074531"
    sha256: "855f6edd2dbd1614ea9ce7cf4a6944488b2766618c1d52b68c0785fe0080f2d4"
    state: "accepted"
  - id: "GRV-074532"
    sha256: "cd7fc2a2f7edad1ebe74745a92a557316d2424b61948f11817b68f597d5b4d1b"
    state: "accepted"
  - id: "GRV-074551"
    sha256: "12290c233ce4c5da43859619e787f737b61770a96ff5beb80ecd8cb7bc26ee31"
    state: "accepted"
  - id: "GRV-074554"
    sha256: "ffa60bdcb2eebbe34bd8c574f43f8a97a4b3e514330e0b7bcad58cd866257bac"
    state: "accepted"
  - id: "GRV-074567"
    sha256: "599e65dd4625727a5a710c324222c2245646abdea0db5aeea61722e8df97b222"
    state: "accepted"
  - id: "GRV-074579"
    sha256: "1de2cd47d387aef43933d8b7ce7f8312f388032eac5018229787f13ca67113e5"
    state: "accepted"
  - id: "GRV-074581"
    sha256: "c9c76967a8eddd53b33bb0fe1dd49a8b1f3d2ee95fbed431f770b85db28d6916"
    state: "accepted"
  - id: "GRV-074588"
    sha256: "af30b9cf276de554efe95254ea1d3d638fd8119d7ad30a9a69c9425429028f71"
    state: "accepted"
  - id: "GRV-074597"
    sha256: "62c726e5e96cd5093d267767d4ae9f4ae2f469976a2cd7e1c44c579efca5434f"
    state: "accepted"
---
## Scope

This Knowledge Web digest synthesizes 40 `core-protocol` graveyard records (`40` `accepted` null-result records; `0` rejected or disputed records) anchored on [COD-ext-libsecp521r1-field-safegcd] (`rbitcoin-org/libsecp521r1` SafeGCD `modinv64`/`modinv32` divsteps kernels, iteration-count bounds, `normalize_62`/`normalize_30` overflow freedom and stack clearing, variable-time divsteps/Jacobi helpers, generator-blinding/HD ingress reduction, and magnitude-8 field multiplication/squaring).

Baseline and revision alignment: all 40 member records evaluate baseline `R4` (`PIN-EXT-ext-libsecp521r1` at `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, covering `p521/src/modinv64_impl.h`, `p521/src/modinv32_impl.h`, `p521/src/curves/secp521r1.h`, `p521/src/curves/secp521r1_field_mul.h`, `p521/src/field_9x58_impl.h`, `p521/src/field_21x25_impl.h`, `p521/src/ecmult_gen_impl.h`, `src/assumptions.h`, and `src/int128_*`). Every member tuple (`id`, `sha256`, `state`) reproduces `inputs_merkle_root` (`709160b49e2da0c64a37869e0e8d8306e248f71670b838f15fcb600c1a06d594`).

## Confirmed discrepancies

- None in this digest shard: all 40 member records are `accepted` graveyard null-result records (`claim-survived`, `wrong-assumption`, or `other`), with no confirmed findings in this shard. Together they verify SafeGCD arithmetic bounds, cancellation identities, iteration margins, normalization canonicality, buffer scrubbing, and compile-time shift assumptions across the 64-bit and 32-bit backends.

## Verified invariants

Unless qualified below, each invariant holds at `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`) under the documented input contracts, `src/assumptions.h` compile-time checks, and C source or tested-compiler semantics noted in each record.

### SafeGCD `modinv64` (`signed62`), `divsteps_59`, `normalize_62`, and field magnitude-8 limits

- **Arithmetic shift backing, determinant headroom, and ingress reduction:** `secp256k1_i128_rshift(&c, 62)` (`modinv64_impl.h:41-54`) guarantees arithmetic sign extension across both native and portable C89 128-bit backends via compile-time assertions in `src/assumptions.h:69-75` [GRV-074233]. In `p521_modinv64_det_check_pow2` (`L74-82`), transition matrix entries satisfy `|u|, |v|, |q|, |r| <= 2^62`, so `|u*r - v*q| <= 2^125 < 2^127` cannot overflow signed 128-bit arithmetic [GRV-074241]. `M62 = 2^62 - 1` in `p521_modinv64_mul_62` masks limbs `0..7` only while limb `8` stays unmasked, and no caller passes raw 66-byte arrays into `signed62` because field and scalar decoders reduce or reject high bits beforehand [GRV-074250]; even when `VERIFY` checks are stripped in release builds, downstream coordinate normalization, separate scalar reduction, and Schnorr/adaptor sign-then-verify checks block unreduced `R.x` or `s` outputs [GRV-074273].
- **`divsteps_59` shift isolation, 6-bit/4-bit cancellation, uniform early-zero schedule, and branchless negations:** In `p521_modinv64_divsteps_59` (`L147-202`), zero-fill at bit 63 from unsigned `g >>= 1` (`L186`) stays at bits `>= 67 - i`, safely above the 62-bit limb boundary and remaining divstep bits [GRV-074306]. In variable-time `divsteps_59_var` (`L214-270`), the 6-bit cancellation formula `w = (f*g*(f*f - 2)) & m` (`L254`) clears `min(limit, 6)` bits (since `f*(f^3 - 2f) == -1 mod 64` for odd `f`) and the 4-bit formula `w = -(f + (((f + 1) & 4) << 1))*g & m` (`L264-265`) clears `min(limit, 4)` bits across all odd residues [GRV-074309]. When `g` reaches `0` early, the fixed 59-iteration loop keeps `g = 0` (`0 >> 1 == 0`) and `mask2 = -(g & 1) = 0` uniformly with identical instruction flow [GRV-074588]; the `(x ^ mask) - mask` negations in `divsteps_59` (`L170-172`), its 32-bit twin, and final sign adjustment use only native-width XOR/subtract/AND behind volatile masks on secret projective `Z` values [GRV-074597].
- **`normalize_62` sign safety, `INT64_MIN` avoidance, branchless codegen, buffer wiping, and HD uniformity:** In `p521_modinv64_normalize_62` (`L84-134`), `update_de_62` masks `d->v[0..7]` with `M62 >= 0` so `t[8] == 0` with `r < 0` cannot arise from SafeGCD (and even hypothetically normalizes cleanly via `L111-125`), and because lower limbs sum below one top-limb unit, a nonzero top limb fixes the overall sign while `t[8] == 0` is resolved by the second conditional addition [GRV-074427] [GRV-074431]. Preconditions bound `t[i]` after `L112` in `[-(2^62 - 1), 2^63 - 2]`, keeping `(t[i] ^ cond_negate) - cond_negate` (`L113-116`) strictly above `INT64_MIN` [GRV-074495]. `volatile` `cond_add` and `vcond_negate` (`L92-126`) serve as compiler value barriers driving fixed 9-limb bitwise loops with zero cache/branch variance in software (disassembly and Valgrind taint tests across 8 GCC 14.2.0 and Clang 19.1.7 builds from `-O0` to `-O3 -flto` show zero jumps or `cmov` instructions; physical power/Hamming leakage is outside software CT scope) [GRV-074320] [GRV-074406] [GRV-074519]. `normalize_62` wipes all 72 bytes of `t[9]` at `L131` with no early return, while 130-byte HD and 132-byte blinding caller buffers are explicitly cleared by callers and never enter `normalize_62` [GRV-074531]; bijective `modinv64` normalization also preserves the `2^-262.4937` total variation distance of 66-byte HD SHAKE256 wide reduction modulo `n` [GRV-074468].
- **Exact magnitude-8 field `mul`/`sqr` ceiling:** Across 600,000 extreme magnitude-8 test cases, `p521_fe_mul` and `p521_fe_sqr` (`field_9x58_impl.h:35-41`, `secp521r1_field_mul.h:85-155`) match exact arithmetic modulo `p` in native-`int128`, struct-`int128`, and 21x25 builds, with zero extra headroom in 9x58 (77% of magnitude-9 9x58 inputs wrap, whereas 21x25 holds through magnitude 12) [GRV-074438].

### SafeGCD `modinv32` (`signed30`) `normalize_30` canonicality, bounds, and scrubbing

- **Canonical `[0, modulus)` reduction across all sign and boundary regimes:** In `p521_modinv32_normalize_30` (`modinv32_impl.h:59-105`), after the first carry pass (`L85-88`) normalizes limbs `0..16` into `[0, 2^30)`, their sum is at most `2^510 - 1`, so `v[17] < 0` at `L90` is the exact value sign and `L91` maps `(-m, m)` into canonical `[0, m)` for both `p` and `n` (preventing non-canonical `p` as `0`, preserved by `p521_fe_from_signed30` at `field_21x25_impl.h:345-362`) [GRV-074335] [GRV-074341]. At `v == 0` with `sign < 0`, `(0 ^ -1) - (-1) = 0` preserves canonical `0` without underflow [GRV-074489]; at `r = -modulus` with `sign < 0`, the first `cond_add` fires and negation plus carry produces canonical `0` (never emitting `modulus`) [GRV-074391]; and across `r in (-2m, -m)` with `sign < 0`, `L77-78` adds `m` into `(-m, 0)`, `L83` negates into `(0, m)`, carries stay within `int32_t`, and `L90-96` adds `0` to emit exact `(-r) mod m` [GRV-074579]. Preconditions keep `v[i]` after `L78` in `[-(2^30 - 1), 2^31 - 2]`, staying at least `2^30 + 1` above `INT32_MIN` prior to `L83` [GRV-074317].
- **VERIFY comparison, shift assumptions, mask opacity, zero declassification, and 72-byte wipe:** `VERIFY`-only `p521_modinv32_mul_cmp_30` (`L42-56`) normalizes operands to 30-bit limbs and compares top-down from limb `17`, separating `x = 0` from `p = 2^521 - 1` immediately (`0 < 2047`) [GRV-074332]. Signed right shifts at `L77-83` follow `libsecp256k1`'s standard two's-complement arithmetic-shift assumption [GRV-074371]. Copying `volatile` `vcond_negate` to `cond_negate` (`L82`) preserves mask opacity (x86-64 GCC 13.3 and Clang 23.1 emit branchless XOR/subtract) [GRV-074484]. Neither `p521_modinv32_normalize_30` nor any function in `modinv32_impl.h` calls `declassify` or `CHECKMEM_DEFINE` [GRV-074554], and `secp256k1_memclear_explicit` at `L102` zeroes all 72 bytes of `int32_t v[18]` (while 132-byte blinding and 130-byte HD streams route to `set_b66_wide`, never entering `normalize_30`) [GRV-074361].

### SafeGCD `modinv32` `divsteps_30`, iteration bounds, variable-time helpers, and blinding ingress

- **`divsteps_30` `zeta` bounds, unsigned shifts, compile-time shift checks, volatile masks, and zero-input behavior:** Across `P521_MODINV32_CT_ITERS = 43` chunks (`1,290` divsteps), `zeta` starting at `-1` stays in `[-1291, 1289]`, inside `VERIFY_CHECK` bounds `[-1291, 1291]` (`modinv32_impl.h:146-160`, `secp521r1.h:28-32`) [GRV-074316]. The `zeta` mask conversion wraps identically to `zeta - 1` or `-zeta - 2` on all two's-complement targets [GRV-074262], and `assumptions.h:66-75` statically asserts sign-extending `(int32_t)0x937C918A >> 9` in both 64-bit and 32-bit builds so `zeta >> 31` sign-extends on every buildable target [GRV-074526]. Because `u, v, q, r, f, g` and masks are `uint32_t`, `u <<= 1` and `v <<= 1` are UB-free modulo `2^32` [GRV-074479]. At source level, `divsteps_30` uses fixed 30-step inner and 43-step outer loops with purely bitwise mask updates (`c1`, `mask2`) and no secret indexing [GRV-074532]; round-tripping `mask1`/`mask2` through `volatile c1`/`c2` each iteration keeps masks opaque to value-range branch synthesis in tested x86-64 builds [GRV-074581]; and on zero input (`g = 0`), every conditional mask vanishes so divsteps perform no swap/add work while the post-loop assertion admits zero via an explicit third disjunct [GRV-074551].
- **Bernstein-Yang iteration margins, variable-time shift cap, Jacobi sign update, and `gen_blind` domains:** `P521_MODINV32_CT_ITERS * 30 = 1,290` exceeds both the exact 521-bit bound (`K = 1,203`, `+87` margin) and the 528-bit bound (`K = 1,219`, `+71` margin) while callers enforce `g < modulus` [GRV-074452]. For variable-time inversion, `P521_MODINV32_MAX_ITERS = 55` (`1,650` divsteps) exceeds the Bernstein-Yang Theorem 11.2 full-delta bound (`1,505`) by `+145` (`+115` pre-check), guaranteeing `|eta| <= 1,506 <= 1,651` [GRV-074567]. In `divsteps_30_var` (`L185-226`), the sentinel `g | (UINT32_MAX << i)` caps `0 <= zeros <= i <= 30`, ensuring all 32-bit shifts stay `<= 30` (never 32) [GRV-074351]. In `posdivsteps_30_var` (`L228-286, L506-567`), `zeros & ((f >> 1) ^ (f >> 2))` flips `jac` iff `zeros` is odd and `f mod 8 in (3, 5)`, matching `(2/f) = -1` exactly modulo `p = 2^521 - 1` [GRV-074453]. In `ecmult_gen_impl.h:139-164`, the 132-byte SHAKE256 blinding stream is split into two 66-byte halves reduced and `cmov`-guarded into `[1, p)` (`proj_blind`) and `[1, n)` (`scalar_blind`), never passing raw blinding bytes or `f = 0` into `divsteps_59`/`divsteps_30` [GRV-074479] [GRV-074483].

## Unverified boundaries

- **Cross-architecture compiler lowering of `volatile` masks:** While [GRV-074406] (8 GCC 14.2/Clang 19.1 builds on `normalize_62`), [GRV-074484] (x86-64 GCC 13.3/Clang 23.1 on `normalize_30`), and [GRV-074581] (`divsteps_30`) verify branchless assembly on specific tested x86-64 toolchains, C semantics alone do not universally guarantee branch-free lowering on non-x86 architectures (such as ARM32/ARM64, RISC-V, MIPS, MSP430, or PowerPC without `isel`), leaving target-specific binary verification an open boundary.
- **Zero headroom above magnitude 8 in 9x58 field multiplication:** As quantified in [GRV-074438], 9x58 `p521_fe_mul`/`p521_fe_sqr` have zero overflow headroom beyond magnitude 8 (wrapping on 77% of magnitude-9 inputs), so any future caller refactoring that violates the magnitude-8 invariant in non-`VERIFY` release builds would silently corrupt field results.
- **Non-Schnorr release-build fault detection:** As noted in [GRV-074273], `VERIFY_CHECK` invariants inside SafeGCD vanish in release builds, and while Schnorr/adaptor signing runs sign-then-verify on the finished signature, non-signing inversion callers rely solely on deterministic SafeGCD correctness without a runtime post-inversion identity check.
