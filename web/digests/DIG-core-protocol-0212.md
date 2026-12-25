---
id: "DIG-core-protocol-0212"
type: "web-digest"
title: "libsecp521r1 field byte encoding, limb and magnitude bounds, normalization, halving and negation, and SafeGCD checks (Shard 0212)"
summary: "Digest of 40 R4 core-protocol graveyard records on libsecp521r1 field and SafeGCD code: 39 accepted (35 claim-survived, 2 wrong-assumption, 2 already-known) and one rejected null result; no findings."
authors: [370062942]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  subagents:
    - model: "claude-opus-5-5"
      role: "independent reader"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
task: "TASK-946615"
lease: "LSE-210506"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-ext-libsecp521r1-field-safegcd"
themes:
  - "byte-parsing-encoding-and-storage"
  - "magnitude-and-limb-bounds"
  - "normalization-and-zero-tests"
  - "halving-negation-and-subtraction"
  - "safegcd-conversions-and-inversion"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
cross_stratum_refs: []
follow_ups: []
inputs_merkle_root: "63a92101fd4eb1f069d158fb253af555b70708c879faa137fc253e4cbfd517af"
records:
  - id: "GRV-108333"
    sha256: "197ca5e5ec781ebcd5882b9a497ddd154fb0d74336c9522aef4dfce5d6ad43f4"
    state: "accepted"
  - id: "GRV-108363"
    sha256: "00957b6a0096b8542c9a7770897ee6c44528affb37e2cbd50e6250218ede7c1f"
    state: "accepted"
  - id: "GRV-108610"
    sha256: "ab12a80048b6cd50235b5e6aba4e8b9e7185a4c947d61b1162262accf04649c6"
    state: "accepted"
  - id: "GRV-108742"
    sha256: "110fae00248b1e1eac6b7252d58259ae45436ac4793601fcdf103403259fe004"
    state: "accepted"
  - id: "GRV-108846"
    sha256: "e0b9ee3174aece3ab6f7576552e4330aa4a6e1f13918b83b84e5ee58db2f1a02"
    state: "accepted"
  - id: "GRV-108929"
    sha256: "66b85e755e609b194ac056a573f29268b1d087a48d9f3f62da27d4170610656b"
    state: "accepted"
  - id: "GRV-109055"
    sha256: "2b24d78d56b6906ffb54748eebf1b06c69614c6c68bf656a6c7a5fea0b6e062d"
    state: "accepted"
  - id: "GRV-109062"
    sha256: "d61f91565a6730385897976741d4fcfbc2e47fa127d2da48ff1f64c776cfabd2"
    state: "accepted"
  - id: "GRV-109064"
    sha256: "4e94d5ab340d18e229ff3826f376d9a94ae62640975431df5b108a7b627b43d6"
    state: "accepted"
  - id: "GRV-109085"
    sha256: "1e4704b1e512fd02bb2eb556723b21f71ec05f1028997e78a3d461a4db0c54ed"
    state: "accepted"
  - id: "GRV-109095"
    sha256: "a0a64c242feefbb0031e0a40db016e16b18ee55844b4c8c1af4b3f0c8cef7d35"
    state: "accepted"
  - id: "GRV-109099"
    sha256: "9c6a26bffeb63fb5cc80c03087be5cdcb35f76b99b47f0c9c7a7dbe8b54eee1d"
    state: "accepted"
  - id: "GRV-109106"
    sha256: "86f6ef8f43d06e7337cdcedfda833d6810128eb994fb08d89fe16c045bdb8c91"
    state: "accepted"
  - id: "GRV-109139"
    sha256: "4ded76f2493777851651c3f8c8f8a3ed64bd61c97a95a0edb2b052d469ab1b37"
    state: "accepted"
  - id: "GRV-109177"
    sha256: "850e3c1f2123e0a140983c82fc5e0a14b05284fa1ead32190163e8d738ed9122"
    state: "accepted"
  - id: "GRV-109189"
    sha256: "56c60000181a83fc789812bb3587f6b3638b3d659fb838c38bd42d0b1d6a0280"
    state: "accepted"
  - id: "GRV-109193"
    sha256: "fa1c646f6e26904d6f750ae41111460540420743a60170da3350a4df6ceb3b07"
    state: "accepted"
  - id: "GRV-109203"
    sha256: "a65758ebc57fe215dc70cd3a737d3d745d66f65b974ce049e2d9119359a34067"
    state: "accepted"
  - id: "GRV-109206"
    sha256: "668f588de5ef9e25711cb1d73cdced433890efbd8a24dd44eeecc347bd1c3977"
    state: "accepted"
  - id: "GRV-109226"
    sha256: "015bab6654654e3c2b1a013b52c03c2fb71faaadf873a81fe504d70657cc3629"
    state: "accepted"
  - id: "GRV-109227"
    sha256: "1d2c78c76de34d2271b946a83cd73263b974b961ecbabbcd047ee7bc4ca1d1af"
    state: "accepted"
  - id: "GRV-109232"
    sha256: "9f3c9f18cc0f1cdea6a8cbd08ac17a81bc4fe5f6ae7618475e9334c876b2f1ac"
    state: "rejected"
  - id: "GRV-109234"
    sha256: "fa3d5fa2d1ec7a48e094cf3913df02732ae6da8a03d2b3b9effde65b182094af"
    state: "accepted"
  - id: "GRV-109245"
    sha256: "ebbe78da559896dca9cac749e46fb21c814cffeb071d4c1c46b60fec672d08f3"
    state: "accepted"
  - id: "GRV-109267"
    sha256: "66857b4603f74a69619e1dc0f24fc65e082802d97ab0ae60fb97eaaa812a407c"
    state: "accepted"
  - id: "GRV-109296"
    sha256: "ffc52dbeecc628c1f643ea2ee9e88b3d557f2ca93066c95edcabd599d3d4baec"
    state: "accepted"
  - id: "GRV-109298"
    sha256: "72521b880f2d35cb2b268a15a88af6a464d215858d3247e2f1d803f1d17eabae"
    state: "accepted"
  - id: "GRV-109301"
    sha256: "5a3764b9fd26d08e0e98d2bdfca07d9ec52c7ac83c52c665d637604c12319a3c"
    state: "accepted"
  - id: "GRV-109311"
    sha256: "f03a537967e11d0746055be7632985d1f09a84354a1b0a63abdca2d872eb49d8"
    state: "accepted"
  - id: "GRV-109328"
    sha256: "bb004473b3dbd5a7bd64f54a1dc35c5c3d3b566fa1cd1b644b89f2184493e50d"
    state: "accepted"
  - id: "GRV-109329"
    sha256: "99690abb82a2b46ec95f4f8a4809bce719d06f40ea24d58148a29f0aacbf6460"
    state: "accepted"
  - id: "GRV-109343"
    sha256: "f6855093134bf5e958603dc381348e64241fadb321788b2ca14a8465d8160f06"
    state: "accepted"
  - id: "GRV-109346"
    sha256: "45c717da260d4a7e1f2c42c1a280ac66d96ceba51fe4cbbbd211c074b0ab67ab"
    state: "accepted"
  - id: "GRV-109348"
    sha256: "95d27f6f8f7e6f9d11eea9ea99db72f71f649bb0ca109ce11bb4970e46d9b925"
    state: "accepted"
  - id: "GRV-109358"
    sha256: "4e696c54651feda632c6739abc70f6bcb834029801d18dc12474f7e6bd2ddd22"
    state: "accepted"
  - id: "GRV-109364"
    sha256: "271ae135156f8908cbebd20c3db80e81f643003b36c49080cf81d6e0d6db3818"
    state: "accepted"
  - id: "GRV-109373"
    sha256: "9ad44146f46c2ce03012d3955ce4e1b59809bc04568282ab97e548f28e9455f8"
    state: "accepted"
  - id: "GRV-109377"
    sha256: "41ec282aa8b5306dc9b3a1025d119a3a85fea4d75ba628f44bf96bf84736965e"
    state: "accepted"
  - id: "GRV-109390"
    sha256: "67e0cb346507e5750bab036eda1636f67aecc00d8f717d619e864fa3f85b4ba9"
    state: "accepted"
  - id: "GRV-109409"
    sha256: "73a70f2d65bedf32b732170426c83ae9153bd34a40eef4c02d8ac11d0322cc94"
    state: "accepted"
---

# libsecp521r1 field byte encoding, limb and magnitude bounds, normalization, halving and negation, and SafeGCD checks (Shard 0212)

## Scope

This digest covers the 40 records assigned to `DIG-core-protocol-0212` (stratum `core-protocol`, baseline `R4`, `inputs_merkle_root` `63a92101fd4eb1f069d158fb253af555b70708c879faa137fc253e4cbfd517af`). The states in the front matter are the assigned input states from the work packet. All 40 members are graveyard records (38 of kind `null-result` and 2 of kind `failed-refutation`, [GRV-108363] and [GRV-109055]) on the task target [COD-ext-libsecp521r1-field-safegcd], at `PIN-EXT-ext-libsecp521r1` (`rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`).

- **39 accepted records.** By reason code: 35 `claim-survived`, 2 `wrong-assumption` ([GRV-108610], [GRV-108846]) and 2 `already-known` ([GRV-109106], [GRV-109311]).
- **1 rejected null result:** [GRV-109232] (`claim-survived`). It is kept out of `## Verified invariants` and listed under `## Unverified boundaries`.

Live states were read through the MCP `get` tool on 2026-12-22. 37 of the accepted members are listed as `null-result`, reported by merge with no counted reviews. [GRV-108363] and [GRV-109055] are listed as `failed-refutation`, reported on the basis of two counted reviews each; their review files on `shrincsnet/shrincs.review` main are named in their bullets. [GRV-109232] is listed as `null-result`, disputed by designation with no counted reviews.

## Confirmed discrepancies

- None: this shard contains no `FND-` records. The rejected member [GRV-109232] is not treated as a confirmed discrepancy and is listed under `## Unverified boundaries`.

## Verified invariants

Each bullet holds at `PIN-EXT-ext-libsecp521r1` (`5576d1da`), under the assumptions and method its record states. Unless a bullet says otherwise, the record compiled or ran no library code.

### Byte parsing, encoding and storage

- **The `set_bytes_mod` fold of the top 7 bits into limb 0 is exact modulo `p` and stays within magnitude 1 [GRV-109298].** Both backends add `hi = a[0] >> 1` (at most 127) to limb 0; since `2^521 ≡ 1 (mod p)`, the result is congruent to the 66-byte input. On 66 bytes of `ff` limb 0 is `M + 127`, below the `2*M` that magnitude 1 allows in both backends. Method: static reading and a Python arithmetic check.
- **The overflowed limb 0 from `set_bytes_mod` is exact arithmetic on the `ecmult_gen` blind path [GRV-108333].** The represented integer is `low521 + hi`, so a limb-0 value above its mask changes the radix digit, not the value. The largest limb 0 is `M + 127` (`33,554,558` in 21x25), which passes the magnitude-1 verify bound; overflowed inputs are never zero modulo `p`, so `normalizes_to_zero` returns 0 for them and the `cmov` guard is not triggered; the mul and sqr kernels compute the exact product for the wider limb. `p521_gej_rescale` therefore applies a correct nonzero projective factor, and `proj_blind` is read only at `ecmult_gen_impl.h` L96, so the nonce, scalar offset and generator offset derivation are unaffected. Its own Python model matched 842 boundary inputs, 20,000 random mul/sqr pairs at magnitudes 1 and 8, and 10,000 rescale cases. No library C was compiled or run.
- **`p521_ecmult_gen_blind` is the only production caller of `p521_fe_set_bytes_mod` [GRV-109343].** A search of every pinned non-test source and header file found the single call at `ecmult_gen_impl.h` L150, followed at L151 by `cmov` to one when `p521_fe_normalizes_to_zero(&f)`.
- **Both `set_bytes_limit` implementations reject exactly the same inputs, `x >= p`, without branches [GRV-109062].** 21x25 (L191-198) and 9x58 (L262-272) both flag overflow when the top 7 bits are nonzero or when all 521 low bits are one, combining the tests with bitwise `|` and `&`; the 9x58 version clears its `w` buffer with `secp256k1_memclear_explicit`. Method: static audit.
- **The `packed66` parser and `set_bytes_limit` reject non-canonical encodings on the Schnorr verify and adaptor preverify paths [GRV-109329].** `p521_eckey_pubkey_parse_packed` (`eckey_impl.h` L23-39) rejects nonzero bits 6 to 1 of byte 0 (L29) and passes `x` to `p521_fe_set_bytes_limit`, which rejects every `x >= p` in both backends; `secp521r1_schnorrsig_verify` and `secp521r1_adaptor_preverify` parse through it. Method: static reading.
- **On 21x25, `get_bytes` of a normalized element is its exact 66-byte big-endian value and `set_bytes_limit` reads it back [GRV-109245].** The first byte is 0 or 1, and `set_bytes_limit` refuses only the value `p` and above, which a normalized element never is. Its bit-accurate model found no exception on 301,056 canonical values and 280,000 normalize outputs.
- **Every one-hot bit position maps to the expected byte in 21x25 `get_bytes` [GRV-109227].** For all 521 single-bit normalized inputs `k = 0..520`, an exact transliteration of L200-217 set `r[65 - floor(k/8)] = 1 << (k % 8)` and left the other 65 bytes zero, including `k = 496..520` across the limb 19/20 boundary.
- **Every `p521_fe_get_bytes` call site normalizes fully first [GRV-109139].** All 7 call sites (`eckey_impl.h` L47, L94, L99, L100; `group_impl.h` L871, L872; `silentpayments/main_impl.h` L83) are preceded by `p521_fe_normalize` or `p521_fe_normalize_var`, never `normalize_weak`, and `p521_fe_get_bytes` has `VERIFY_CHECK(a->normalized)`.
- **Both backends' `normalize` give the unique residue in `[0, p)`, so the encodings of `x = 0` and `y = ±sqrt(b)` are byte-identical across builds [GRV-109390].** Both fold `p` to 0; `x = 0` encodes as 66 zero bytes, the even root with `data[66] = 0x01` and the odd root with `data[66] = 0x00`. Method: static audit and a Python check of the encodings.
- **The 21x25 field-to-storage-to-field round trip is the identity on canonical values, and limb comparison keeps order at every 25-bit carry boundary [GRV-109177].** Its own line-by-line port found 0 failures over 21,604 values and 0 order mismatches over 41,603 pairs; each pair `(2^(25i) - 1, 2^(25i))` for `i = 1..20` compared as -1 with exact bytes, and the top storage word used at most 9 bits.
- **The final `acc >>= 8` in 21x25 `get_bytes` may be removed by the compiler [GRV-109301].** `acc` is a non-volatile local not read after the loop, so the shift at L215 is a dead store under the as-if rule. The record states that whether intermediate values remain in a register or stack slot can only be judged from compiled code.

### Magnitude and limb bounds

- **No caller chain in the group and ecmult code exceeds magnitude 32; the peak is 10 [GRV-109064].** Tracking every `add`, `mul_int`, `negate`, `sub`, `sub2` and `half` chain in `group_impl.h`, `ecmult_impl.h`, `ecmult_const_impl.h` and `ecmult_gen_impl.h` with the wrapper's magnitude rules, the highest input is 10 at `normalize_weak` (`ecmult_impl.h` L278-279), 8 at `normalizes_to_zero` through `fe_equal`, and 4 at `normalize`; the group outputs keep their struct magnitude maxima on every loop iteration.
- **At the magnitude-8 limit the 21x25 `p521_fe_mul_inner` and `p521_fe_sqr_inner` do not wrap [GRV-109095] [GRV-109193].** Both records give the largest low accumulator as 5,764,607,359,825,477,631 (31.25% of 2^64) with every limb at its magnitude-8 bound. [GRV-109095] gives a worst-case bound of 5,764,607,360,362,344,447 and a factor 3.2 of headroom, and did not check 9x58 or compiled code. [GRV-109193] gives the high accumulator at 28.32% of 2^64 and finds the first overflow at magnitude 15. It also built the library's own `tests.c` with `-DVERIFY` and `-DUSE_FORCE_WIDEMUL_INT64` and instrumented `P521_FE_VERIFY_MAGNITUDE`: over 343,152 magnitude-8 entry checks the only operands above magnitude 6 were the three magnitude-8 operands of the stress test at `tests.c` L135-146.
- **The 9x58 `INT128_STRUCT` `p521_fe_sqr_inner` matches the native kernel [GRV-109364].** A Python transcription of both (`secp521r1_field_mul.h` L123-155 and L265-335) matched every product pair in all 9 rows; at magnitude 8 the peak accumulator is `0.9375 * 2^128`, and a 519-squaring chain from `Gx` matched `pow(Gx, 2^519, p)`. No C build was run.
- **21x25 `mul_int_unchecked` stays below `2^32` for every `a * magnitude <= 32`, including the top limb (`already-known`) [GRV-109311].** Lower limbs reach at most `64*(2^25 - 1) = 2^31 - 64` and the top limb `64*(2^21 - 1) = 2^27 - 64`; the record states that `GRV-101670` already answers this.
- **Every pinned producer of a normalized magnitude-0 element writes all-zero limbs, and even a synthetic one would stay below `UINT32_MAX` [GRV-109348].** Every producer in `field_impl.h` that sets `normalized = 1` with magnitude 0 writes all-zero limbs; for a hypothetical one with limbs at `P521_FE_M`, `65 * P521_FE_M = 0x81ffffbf` is below `UINT32_MAX`.
- **Requiring zero limbs at magnitude 0 in `p521_fe_impl_verify` would break no existing test or library path [GRV-109377].** By induction over the eight magnitude-0 producers in `field.h`, `field_impl.h` and `tests.c`, every reachable magnitude-0 element has all-zero limbs. The record suggests, as a `VERIFY` hardening rather than a reachable defect, changing `m = a->normalized ? 1 : 2 * a->magnitude` to `m = a->normalized ? a->magnitude : 2 * a->magnitude` (`field_9x58_impl.h` L21, `field_21x25_impl.h` L19), which would close the synthetic `65*M` gap noted in `GRV-073444`.

### Normalization and zero tests

- **An input equal to `2p` cannot evade the 9x58 constant-time zero test [GRV-109234].** After the fold and one carry, `2p` becomes exactly `p` (all low limbs `M`, `t8 = TOPM`), which the `(z1 == M) & (t8 == TOPM)` test catches. Its model of the source text flagged all 39,600 zero-valued limb patterns up to magnitude 32 and had 0 mismatches on 60,140 other inputs.
- **The 9x58 `normalizes_to_zero_var` fast reject agrees with the constant-time test up to magnitude 32 [GRV-109296].** For `m <= 32` every carry is at most 64, and a top limb above `TOPM` would put the value in `[1, 2^464 + 63]`, which is not 0 modulo `p`, so every representation of zero has `z0` equal to 0 or `M`. Method: static inspection and a Python proof and test.
- **Both carry loops of 21x25 `normalize` run exactly 20 iterations [GRV-109203].** Lines 49-53 and 59-62 have the literal bound 20, fixed indices, and no `break`, `continue`, `return` or limb-dependent condition. Not covered, per the record: compiled code, `VERIFY`-only assertions and the 9x58 backend.
- **The 9x58 `normalize` comparisons are unsigned 64-bit [GRV-109226].** `m`, `x` and `t0..t8` are `uint64_t` and `P521_FE_M`, `P521_FE_TOPM` are `ULL` constants, so `m == P521_FE_M` and `t8 == P521_FE_TOPM` at L64 compare unsigned operands; only the `{0,1}` results are cast to `int` and widened back.

### Halving, negation and subtraction

- **`p521_fe_half` on a magnitude-0 zero gives all-zero limbs in both backends [GRV-108742].** For every all-zero input the mask is 0 and every output limb is 0, so the `m_out = 1` bounds hold. For the verifier-admitted synthetic input with magnitude 0 and `normalized = 1` (noted in `FND-144349`), the output still stays within the `m_out = 1` bounds. Its Python model checked the bounds and modular halving for all `m` in `0..16` on both backends.
- **`p521_fe_impl_half` keeps magnitude `(m >> 1) + 1` and an even `t0` for every `m <= 16` [GRV-109328].** Adding the odd `M` to an odd limb 0 makes `t0` even; intermediates are at most `33*M`, which fits `uint64_t` and `uint32_t`; output limbs are at most `(m + 1)*M`, which equals the bound exactly for odd `m`. Method: derivation.
- **The 9x58 `half` at magnitude 16 stays below `0.52 * 2^64` [GRV-109099].** The largest intermediate is `33*M` (0.5156 of `2^64`) and output limbs were at most `17*M` against the magnitude-9 bound `18*M`. It built the library with its own C harness calling `p521_fe_impl_half` directly in a network-disconnected container: 600,025 limb vectors (299,164 odd) gave exactly `v/2` or `(v + p)/2`. Limits it states: bounded testing plus an arithmetic argument, not an exhaustive proof; the 64-bit limb field only; no `VERIFY` build.
- **`p521_fe_impl_negate_unchecked` neither underflows nor overflows for `m` in `0..31` in both backends [GRV-109267].** At `m = 31`, `c = 64*M` is `2^64 - 64` in 9x58 and `2^31 - 64` in 21x25; `c` exceeds every admissible input limb and the output stays within magnitude `m + 1 <= 32`.
- **The 21x25 negate constant fits `uint32_t` up to `m = 63`, while the shared wrapper allows only `m <= 31` [GRV-109409].** `floor((2^32 - 1)/(2^25 - 1)) = 128`, so `c = M * 2*(m + 1)` fits for `m <= 63`; `p521_fe_negate_unchecked` asserts `0 <= m <= 31` for both backends.
- **The group test already reaches a `p521_fe_negate` input above `(m+1)*M`, so the `k = m+1` mutant is killed (`wrong-assumption`) [GRV-108846].** In `run_group_tests` (`tests.c` L577-586) the CT `add_ge` operand is a doubling output whose `x` comes from `p521_fe_sub2`; at the `m = 5` negate (`group_impl.h` L785) its own Python limb models of both backends saw low limbs up to `7.6865*M` (9x58) and `7.7184*M` (21x25) over 64 iterations, above `6*M`. The record states that this contradicts `GRV-088036`'s claim that the mutant survives every value test, and that the ellsq `m >= 2` inputs stay at or below `4*M` plus a small amount. Not covered: `tests_exhaustive.c` and other word-size builds.
- **No `p521_fe_sub` or `p521_fe_sub2` call aliases `out == b` or `out == a == b`, and the six `out == a` sites in `group_impl.h` are run by `run_group_tests` [GRV-109055].** Of 20 calls in `group_impl.h` (32 in `p521/src`), none has `out == b` or `out == a == b`; six have `out == a` (L488, L493, L498, L631, L643, L774). A Python model of both backends over all four aliasing shapes matched in every run; the record reports 4,000 runs, which `REV-027917` notes its stated dimensions give as 800 ("this ancillary count does not affect the answer") and `REV-029027` did not rerun. Both reviews on main (`REV-027917`, `REV-029027`) are `valid`; `REV-029027` notes that coverage is by function rather than by path.
- **All 11 `p521_fe_sqrt` call sites pass two different objects [GRV-109373].** The function is declared with `SECP256K1_RESTRICT` on `r` and `a`, and its own scan of the pinned tree found 0 calls with the same operand twice; `field_impl.h` L45 asserts `r != a` only under `VERIFY`. Not covered, per the record: `p521_fe_sqr`'s aliasing rules for the in-place `(r, r)` call inside sqrt, and callers outside the pin.
- **`p521_fe_sqrt` returns a magnitude-1 unnormalized root, and `set_xo_var` normalizes it before the parity choice (`already-known`) [GRV-109106].** `p521_ge_impl_set_xo_var` calls `p521_fe_normalize_var(&r->y)` (L298) unconditionally before `p521_fe_is_odd` (L299). The record lists `GRV-099009`, `GRV-084272`, `GRV-075911` and `GRV-094176` as already answering it.

### SafeGCD conversions and inversion

- **All three `p521_fe_to_signed62` callers normalize first [GRV-109206].** `p521_fe_impl_inv`, `p521_fe_impl_inv_var` and `p521_fe_impl_is_square_var` (`field_9x58_impl.h` L406-441) copy `x` and run `normalize` or `normalize_var` before the call, so limbs are below `2^58` (top below `2^57`) and the unmasked OR repacking cannot overlap.
- **`p521_fe_from_signed30` masks every output limb [GRV-109346].** Limbs 0 to 19 are written as `acc & P521_FE_M` (L353) and limb 20 as `acc & P521_FE_TOPM` (L361); both inverse routines convert through it.
- **The `len` reduction in `p521_modinv64_var` keeps the values of `f` and `g`, so `f.v[len - 1]` at L608 has the sign of `f` [GRV-109085].** L575-585 drop a top limb only when both top limbs are 0 or -1 and fold its sign into the limb below. Its model of the variable-time loop gave 0 sign or inverse errors over 3,000 random inverses. Not covered, per the record: the limb ranges of `update_fg_62_var`, which it assumes, and the 32-bit variant.
- **The full-array `(-2*modulus, modulus)` postcondition stays meaningful after `len` shrinks [GRV-108929].** The shrink at L575-586 touches only `f` and `g`; `d` and `e` are rewritten on all 9 limbs on every `update_de_62` call, and `normalize_62` is called only on `d`, so it reads no limb that the shrink left stale. Its limb-faithful model matched ground truth on 4,016 inversions over both moduli; overwriting every stale `f` and `g` limb after each of 32,112 shrinks left all results identical, while corrupting the live limb `f.v[len - 1]` changed the outcome or tripped a modeled `VERIFY` check in 300 of 300 runs.
- **The `update_fg` accumulators stay at or below `2^124` (64-bit) and `2^60` (32-bit) [GRV-109189].** Built against the pinned headers with gcc 13.3.0 and `VERIFY` in a container with no network: 18,712 inversions and 9,354 Jacobi calls on each path matched, instrumented maxima of `|cf|`, `|cg|` were `2^124 - 1` and `2^60 - 1` (12.5% of `INT128_MAX` and `INT64_MAX`), and `update_de` reached `2^125 - 1` and `2^61 - 1`, matching `GRV-099886` and `GRV-099183`. UBSan was silent, and two narrowing mutations aborted on the first case. The recorded maxima apply to native 128-bit builds; the struct fallback was read but not built.
- **`p521_modinv32_divsteps_30` L134-157 is straight-line bitmask arithmetic at the C source level [GRV-108363].** The masks come from `zeta >> 31` and `-(g & 1)`, the updates are masked adds and XORs, and the shifts are fixed 1-bit shifts, with no branch or secret-indexed load. The record notes that no inline-asm `value_barrier` constrains compiler lowering and did not disassemble. Its two reviews on main add that `c1` and `c2` are declared `volatile` at L125: `REV-029038` is `valid` and says this only strengthens the answer, and `REV-027746` is `valid-narrower`, narrowing the record's caveat to the absence of an inline-asm barrier.
- **`src/assumptions.h` asserts arithmetic right shift for signed types, as `modinv32` relies on [GRV-109358].** L66-75 statically assert sign-extending right shifts for `int8_t` through `int64_t` and native `int128_t`, covering the `>> 31` and `>> 30` shifts in `p521_modinv32_normalize_30` (`modinv32_impl.h` L77-96). Method: static inspection; no compiler matrix was run.
- **The lower-chain pop test at L53-57 of `verify_safegcd_bound.py` is exactly `cross <= 0` (`wrong-assumption`) [GRV-108610].** The comparison rearranges to `cross(b - a, p - a) <= 0`, so the loop pops right turns and collinear points and keeps strict left turns; all 343 ordered triples from a 7-point set agreed. The record describes the script as an offline proof verifier, so a defect there would affect the bound proof rather than runtime code, and it leaves extreme-corner preservation to the follow-up in `FND-130228`.

## Unverified boundaries

- **The rejected member.** [GRV-109232] (rejected, disputed by designation) reports that for `0 <= m <= 15` and `a.mag + 2m + 1 <= 32`, `sub2_unchecked` neither overflows nor underflows in either backend, with largest intermediates `2^64 - 64` (9x58) and 2,147,483,584 (21x25), that the only in-tree caller uses `m = 1`, and that the limits are enforced only in `VERIFY` builds. It is not used as evidence here.
- **Compiled code.** [GRV-108363] did not disassemble the `divsteps_30` loop; both its reviews point to the `volatile` mask sources at L125, and `REV-027746` narrows the remaining gap to the absence of an inline-asm barrier. [GRV-109301] states that register or stack residue of `acc` needs compiled code. [GRV-109203], [GRV-109095], [GRV-109234], [GRV-109364] and [GRV-109358] name compiled builds as not covered. [GRV-109189] measured only native 128-bit builds.
- **Backends and widths not covered.** [GRV-109095], [GRV-109203] and [GRV-109245] cover 21x25 only; [GRV-109099] covers the 64-bit limb field (9x58) only; [GRV-109177] did not cover a 32-bit target or non-normalized input; [GRV-109085] did not cover the 32-bit variant and assumes the `update_fg_62_var` limb ranges; [GRV-108846] did not cover `tests_exhaustive.c` or other word-size builds.
- **Coverage measured by trajectory, not proved.** [GRV-109193]'s call-site magnitude census covers the test suite's paths (`count=64`, fixed seeds), not every call site. [GRV-109055]'s `out == a` coverage is by function, not by path, as `REV-029027` notes.
- **Other parts the records leave open.** [GRV-109234]: magnitudes above 32. [GRV-109373]: the in-place `(r, r)` squaring inside sqrt and callers outside the pin. [GRV-108610]: whether extreme hull corners survive collinear drops. [GRV-108929]: its main residual risk is the fidelity of its own transcription of the pinned file.

## Method

All 40 member records were read in full from `shrincsnet/shrincs.review` main at commit `75ba8d72f2860d385a7c053c186dd64b53b81228`, with the review files on main whose subject is a member (`REV-027746`, `REV-027917`, `REV-029027`, `REV-029038`). The `inputs_merkle_root` was recomputed from the 40 sorted `id|sha256|state|severity` lines in the work packet and matches the declared value; the per-record `sha256` values are the packet's. Live states were read through the MCP `get` tool on 2026-12-22, as given in `## Scope`. Every statement restates its cited record or the review files named; this digest adds no analysis of its own. No upstream or contributor code was run.

One independent reader (the same model, `claude-opus-5-5`, in a separate session) received this draft, the 40 member records, the four review files and the live states, and was asked to refute each statement against its cited record. It confirmed the counts, states, review verdicts and the numbers in the other bullets, and reported nine problems: two members are of kind `failed-refutation`, not `null-result`; the 4,000-run count in [GRV-109055] that both its reviews question; a dropped "or tripped a modeled VERIFY check" in [GRV-108929]; missing limits for [GRV-109099], [GRV-109203], [GRV-109373] and [GRV-109245]; an over-broad heading for [GRV-109348]; and the target written in brackets. I checked each against the record text, agreed with the first eight and revised the wording; I kept the target in brackets, since targets may be cited and the validator accepts it.
