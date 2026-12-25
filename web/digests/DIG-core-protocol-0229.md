---
id: "DIG-core-protocol-0229"
type: "web-digest"
title: "libsecp521r1 P-521 field, SafeGCD, and group invariants with SHRINCS parameter-model bounds across 40 records at R4"
summary: "Refreshes 40 R4 graveyard records (38 accepted, 2 rejected: GRV-118820, GRV-118923). Accepted null results cover libsecp521r1 9x58/21x25 field bounds, byte decoding, VERIFY semantics, SafeGCD modinv64/32 arithmetic, Jacobian verification, and SHRINCS compression-model bounds."
authors: [1548902]
agent:
  tool: "antigravity"
  model: "deepseek-v3.2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
license: "MIT"
task: "TASK-948080"
lease: "LSE-215723"
baseline: "R4"
created: "2026-12-22T23:56:57Z"
updated: "2026-12-23T01:39:37Z"
stratum: "core-protocol"
targets:
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-bip-impl-meta-stateless-params"
themes:
  - "field-arithmetic-bounds"
  - "field-encoding-decoding"
  - "safegcd-divsteps"
  - "safegcd-normalization"
  - "safegcd-bound-verifier"
  - "verify-build-semantics"
  - "constant-time-structure"
  - "group-operations"
  - "parameter-compression-models"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-bip-impl-meta-stateless-params"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
cross_stratum_refs: []
follow_ups: []
inputs_merkle_root: "e6262996984b3aebf59bf77f780c41a30ba052aa2e0849b92d428edb0ee06fbd"
records:
  - id: "GRV-118427"
    sha256: "dfa17ad27d04872e25d0bbc3cb446ebca58ad3ca686fae065681a83bd37c0e36"
    state: "accepted"
  - id: "GRV-118428"
    sha256: "bbdd4b5cd692620db6bc5786084a7999133ef1547f0359d44efe976a234bdac0"
    state: "accepted"
  - id: "GRV-118653"
    sha256: "0bc441401c7a1edce01e812f1ff2d550f23239eb6b92c1c8a922e07d0af7ed6a"
    state: "accepted"
  - id: "GRV-118682"
    sha256: "e637d56988e9a37b4d1e76b96d9c5df13f4db14270fba4cc15dbf429daa80655"
    state: "accepted"
  - id: "GRV-118683"
    sha256: "5fe1e8423072fd437d72ba270ee26843d684edba497f3e325058cfc923dbca45"
    state: "accepted"
  - id: "GRV-118690"
    sha256: "4656adcd9a825d3d93991c25ed58b75843cc68d98df8aecf3a19bcc6223ce061"
    state: "accepted"
  - id: "GRV-118705"
    sha256: "d5c74c3feeb414c77b44547e75ed54f996678b8cc562953f62b7cc31a13efe1f"
    state: "accepted"
  - id: "GRV-118708"
    sha256: "b1df5edc7f4ae0ebc15be3060a89ccea07977b51b9ff2b3a1afbbdfe8d0c7e6b"
    state: "accepted"
  - id: "GRV-118723"
    sha256: "4873f1e5c0c4c9434e9e86c13036249caa41fff0ae1409adfea32eeea0dda2a3"
    state: "accepted"
  - id: "GRV-118728"
    sha256: "951cbd92551cf7ca7ad426d4e2195be04c86cdef4ffa43833046ce4bc75e919c"
    state: "accepted"
  - id: "GRV-118732"
    sha256: "499433dffc4baa6f0c7190c68a5d0f9d64c0399170826b01ea3ade5822e73ea8"
    state: "accepted"
  - id: "GRV-118733"
    sha256: "b7a1c0cbeacdb217fb9edea746367ba777c646fd48839e26864524d0ab8e0f15"
    state: "accepted"
  - id: "GRV-118738"
    sha256: "49e988aa8531b54bc0a44e79cd16a32c5e3c4059bd65ab388d077acf971b1ff8"
    state: "accepted"
  - id: "GRV-118740"
    sha256: "e1090cbc1d296ffae00fdde765ea609e37bf72c4e7c772f6d7a8c0c03be279c5"
    state: "accepted"
  - id: "GRV-118758"
    sha256: "1737500a12394f1e524bcbb5cdd7de3c18e7dc4e6602bb551ba33bdfc3dfbc93"
    state: "accepted"
  - id: "GRV-118769"
    sha256: "bb50fcd561e0c7711006948568051a618c5ffd54eeb9b8393faef3f714da6096"
    state: "accepted"
  - id: "GRV-118777"
    sha256: "0a515c6c451c6a2a6b09e2bcbc41161127a972167ca7a780926da928c22ce01c"
    state: "accepted"
  - id: "GRV-118803"
    sha256: "729fcf1c5092e050a7111a6a2dc73f294c8910c687358fef38b87c38171c7d43"
    state: "accepted"
  - id: "GRV-118807"
    sha256: "efa61c3240e5c0c0f0bb8436e0cfd0f830f83b632bd1011433e62d82cbc02d3b"
    state: "accepted"
  - id: "GRV-118817"
    sha256: "03804c3213224df0924e1a89b77d65e5b103ddf8c6ac4a2189957138136bbe8b"
    state: "accepted"
  - id: "GRV-118818"
    sha256: "783538c812b98c7b408cfd6ed19a03914ae294abbbcbd18c00144ac547cacd52"
    state: "accepted"
  - id: "GRV-118819"
    sha256: "47404d4fa61444c41e236671b54665bd9c92c04c741a1cbbc86fa90670a92cfc"
    state: "accepted"
  - id: "GRV-118820"
    sha256: "6ed7ea82384815bce4ec14507f146335e2b653071a71558686af65cffa58dcf2"
    state: "rejected"
  - id: "GRV-118821"
    sha256: "47808e68c62c2ac17100104f6e29c6f2293303238686445ab3180c26a037076a"
    state: "accepted"
  - id: "GRV-118826"
    sha256: "e9bf7d73c04f7f5053a8dbe12fd7218de339a0ce151a9304489c9a62ff30adec"
    state: "accepted"
  - id: "GRV-118832"
    sha256: "807be0ee19bf89db45168ddd179ddf709f3d663ee32dd7fe5d28afa9445f661f"
    state: "accepted"
  - id: "GRV-118840"
    sha256: "2602a9720673cfc73c42e72535c98896111c5356aa6f3231821b6c2b7a30c262"
    state: "accepted"
  - id: "GRV-118841"
    sha256: "4bc63407f46c71fa7a525548b90083f264f739e366fd751aafe68c40d91cb805"
    state: "accepted"
  - id: "GRV-118842"
    sha256: "25504df968f69d2759d59b3715e2bc63eef42425a1c2374390d5dc628a8cf87c"
    state: "accepted"
  - id: "GRV-118848"
    sha256: "7e76113351fec9540e9e8b4538e64c91ff9c9ff3d886bf73b0fab7fc566045d6"
    state: "accepted"
  - id: "GRV-118865"
    sha256: "30055b153db6e9b0afa69288e6aeb9d2aba6f96087e7192e2b861a87ff0f4b66"
    state: "accepted"
  - id: "GRV-118866"
    sha256: "b6686a1b66cf7ec6d7801751c1472bba584640e1bd317434385b66f6668bd45f"
    state: "accepted"
  - id: "GRV-118900"
    sha256: "b7d9466cc9ee57947579acd1e9fd1a62089fa8bf387ec451bd17dc9cf405614b"
    state: "accepted"
  - id: "GRV-118916"
    sha256: "61c280dc04a40c7e3395440dab8567ededa14dbd9a2beeb1ad488f7064c99eb3"
    state: "accepted"
  - id: "GRV-118919"
    sha256: "6597f5ea1488478a31b6d22f797699aaee6451070a7f9284724f648bba976835"
    state: "accepted"
  - id: "GRV-118923"
    sha256: "d81bd8eff7654b3837d4fdb4a585492d89be5702d6e9ad53ecb3bafecb612e96"
    state: "rejected"
  - id: "GRV-118928"
    sha256: "841870245083712e61038c86cd73901b89724c605c48f0e0c2db181a824b9e59"
    state: "accepted"
  - id: "GRV-118930"
    sha256: "479d284db0067d04b8787b4d6cc8184f26906b20d52aa093c7b62e92d762b364"
    state: "accepted"
  - id: "GRV-118948"
    sha256: "34e1fc671f186dfe0c64f039b021d0841906547319009f20dd25154bd99f9b7a"
    state: "accepted"
  - id: "GRV-118968"
    sha256: "4876357fe3316138ea9152899ef9aff6f519e25848e6deab3f54f54e46b853f6"
    state: "accepted"
---

# Core Protocol: libsecp521r1 Field, SafeGCD, and Group Invariants and SHRINCS Parameter Models (R4)

## Scope

This digest refreshes `DIG-core-protocol-0229` over its 40 assigned R4 graveyard null-result records (`[GRV-118427]` through `[GRV-118968]`): **38 accepted** and **2 rejected** (`[GRV-118820]` and `[GRV-118923]`, whose live states moved from `accepted` to `rejected` / disputed by designation, updating `inputs_merkle_root` to `e6262996984b3aebf59bf77f780c41a30ba052aa2e0849b92d428edb0ee06fbd`).

- 39 records examine `[COD-ext-libsecp521r1-field-safegcd]` at `PIN-EXT-ext-libsecp521r1` (`rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`), spanning the 9x58 and 21x25 P-521 field backends, 66-byte encoding/decoding, `VERIFY` build semantics, SafeGCD modular inversion (`modinv64` and `modinv32`), the Python SafeGCD bound verifier, and Jacobian group operations.
- 1 record (`[GRV-118848]`) examines `[COD-bip-impl-meta-stateless-params]` at `PIN-R4-bip-impl` (`SHRINCS/shrincs-bip@aba7b302fbd97059a52f06c3feb2acde9d3f56e0`), covering the stateless and stateful parameter compression-cost models.
- `[GRV-118820]` and `[GRV-118923]` are excluded from `## Verified invariants` because of their `rejected` state and are recorded under `## Unverified boundaries`.

## Confirmed discrepancies

- None. All 40 member records in this digest are graveyard null-result records (38 accepted, 2 rejected); no finding (`FND-*`) records belong to this shard.

## Verified invariants

### P-521 field encoding, decoding, and storage

- [GRV-118705] confirms that `p521_fe_impl_set_bytes_limit` returns `0` whenever bits 7..1 of byte 0 are non-zero (`w[8] >> 9` in 9x58 L269; `a[0] >> 1` in 21x25 L196) or the value equals `p = 2^521 - 1`, after filling the limbs from the low 521 bits; the wrapper sets magnitude `-1` and every in-scope caller tests the return value (static reading plus 200,009-input Python model; release builds rely on callers checking the return flag).
- [GRV-118758] confirms (as already-known prior work) that both 9x58 and 21x25 `set_bytes_limit` implementations strictly reject the exact 66-byte encoding of `p = 2^521 - 1` (`0x01` followed by 65 `0xff` bytes) via the all-maximum limb predicate while accepting `p - 1` (static reading plus Python limb-decomposition check).
- [GRV-118723] confirms that a failed `p521_fe_set_bytes_limit` writes magnitude `-1`, leaves `normalized` at its prior value, and leaves the limbs holding the input mod `2^521`; `p521_ge_from_bytes` resets both coordinates via `p521_ge_set_infinity`, other decoders discard locals or return immediately, and no caller or test reads a failed element without overwriting it via `set_bytes_mod` or `set_bytes_limit` (static audit plus 8,060-input Python port; release builds have no VERIFY fields).
- [GRV-118682] confirms that `p521_fe_set_bytes_mod` (`field_impl.h` L168-173) intentionally leaves `2^521 - 1` in unreduced all-ones limbs (`0 mod p`) with `magnitude = 1` and `normalized = 0`, matching `VERIFY` invariants and `tests.c` L105-107 (static inspection).
- [GRV-118733] confirms that the 66-byte serializer `p521_fe_get_bytes` (`field_impl.h` L189-194) enforces `VERIFY_CHECK(a->normalized)` and `field_21x25_impl.h` L16-30 requires value `< 2^521 - 1` with `n[20] <= 0x1fffff`, and that every production caller normalizes strongly beforehand, guaranteeing `b66[0]` in `{0x00, 0x01}` (static audit plus Python bit-packing check; check is VERIFY-only).
- [GRV-118818] confirms that 21x25 byte-buffer conversions (`p521_fe32_unpack_bytes` L166-183, `p521_fe_impl_get_bytes` L200-217) read `unsigned char` byte-by-byte through a `uint64_t` accumulator and storage conversions (`L274-310`) index aligned `uint32_t` arrays with no unaligned `uint32_t*` casts or strict-aliasing violations (static inspection).

### P-521 field arithmetic bounds, normalization, and caller contracts

- [GRV-118690] confirms that `p521_fe_impl_mul_int_unchecked` on 21x25 cannot wrap `uint32_t` under the wrapper's `a * magnitude <= 32` guard: non-normalized limbs obey `n[i] <= 2 * m * (2^25 - 1)`, so `a * n[i] <= 64 * (2^25 - 1) = 2^31 - 64 < 2^32`, with the first possible wrap at `a * m = 65` (static reading plus exhaustive Python sweep over `a * m <= 32`; guard is VERIFY-only and assumes caller-maintained limb bounds).
- [GRV-118738] confirms that `p521_fe_mul_int(r, 0)` is accepted by `ASSERT_INT_CONST_AND_DO` and the VERIFY wrapper (`0 * magnitude <= 32`), zeroes all 9 limbs (9x58) or 21 limbs (21x25), and leaves `magnitude = 0, normalized = 0`, which `P521_FE_VERIFY` accepts (`m = 0` forces all limbs to `0`); all 15 core callers pass literals in `{2, 3, 4, 8}` (static audit plus Python model).
- [GRV-118803] confirms (as already-known prior work) that the 21x25 `p521_fe_sub2_unchecked` guard (`0 <= m <= 15`, `b.mag <= m`, `a.mag + 2m + 1 <= 32`) keeps `a->n[i] + c <= 64*M = 2^31 - 64`, `top <= 64*TOPM = 2^27 - 64`, `b->n[i] << 1 <= 60*M`, and `c - 2b >= 2*M` for `m >= 1` (`0` at `m = 0` with normalized `b`) with no `uint32_t` overflow or underflow (compiled and executed under GCC 15.2.0 x86-64 LP64 over 18,931 cases in both VERIFY and non-VERIFY builds, 0 mismatches; 21x25 only).
- [GRV-118900] confirms that `t[0] += x` in 21x25 `p521_fe_impl_normalize` (`field_21x25_impl.h` L47) peaks at `64 * (2^25 - 1) + 63 = 2^31 - 1` for maximum magnitude 32, and the first possible `uint32_t` wrap requires magnitude 65 (static analysis plus 100,004-input Python model of lines 41-68, 0 wraps and exact mod-`p` reduction; assumes input magnitude `<= 32`).
- [GRV-118948] confirms that the second-pass assertion in 21x25 `p521_fe_impl_normalize` holds for every `t[20] <= 2^22 - 2` and fails only at `t[20] = 2^22 - 1` with all 20 lower limbs full (`2p + 1`), which requires a carry of `2^21` into `t[20]` whereas a `uint32_t` limb can carry at most 127 (63 at magnitude 32), leaving `2^21 - 63` headroom (analytic proof plus 400,000-input Python model across magnitudes 1..32).
- [GRV-118916] confirms that line 56 of 21x25 `p521_fe_impl_normalize` introduces zero conditional branches across 75 compiler/target/optimization configurations (GCC 13.3.0 AArch64 and Clang 23.1.8 across 14 targets including 32-bit PowerPC, SPARC, MIPS32, and s390x at `-O0` to `-Os`), with a forced-branch mutant detected in all 75 configurations (compiled to assembly with `-S` in an isolated container; standalone translation unit, not full inlined `secp521r1.c`).
- [GRV-118919] confirms that `VERIFY` builds abort (`exit 134`, `a->normalized`) when the weak all-ones form of `p` from `p521_fe_impl_normalize_weak` is passed to `is_zero`, `is_odd`, `cmp_var`, or `get_bytes` on both 9x58 and 21x25 backends, that `test_core_verify` and `test_verify_verify` pass on both backends, and that weakening `eckey_impl.h` L46 causes `test_verify_verify` to abort (compiled and executed under GCC 13.3.0 C89 `-O1` in an isolated container).
- [GRV-118728] confirms that no call path from `p521_fe_half` (3 sites in `group_impl.h`, 6 in `modules/ellsq/main_impl.h`, 2 in `tests.c`) reaches a `VERIFY_CHECK(a->normalized)` consumer without an intervening full `p521_fe_normalize` or `p521_fe_normalize_var` (static call-site-to-consumer audit; `modules/ellsq/main_impl.h` is outside the pin file list).
- [GRV-118930] confirms that all 16 distinct callers of `p521_fe_is_zero` (11 library, 5 test) pass a freshly fully normalized element—12 named call sites following a successful `p521_fe_set_bytes_limit` (which rejects `>= p`; library sites use short-circuit `||` or, at the two silent-payments sites, an earlier return or `ARG_CHECK`, plus 3 test sites; note the record's own summary/table counts "13" by adding "plus the loader behind them"), 2 via `p521_fe_normalize_var`, 1 via `p521_fe_normalize`, and 1 via `p521_fe_inv`—with none relying on `normalize_weak` (static audit; wrapper check is VERIFY-only, 6 `musig` sites are outside the pin, and 9 rows relied on a subagent table).
- [GRV-118427] confirms that static backend helper `p521_fe_impl_cmov` omits a duplicate flag check because its sole caller `p521_fe_cmov` (`field_impl.h` L280-288) executes `VERIFY_CHECK(flag == 0 || flag == 1)` on L281 before dispatch, whereas `p521_fe_storage_cmov` has no wrapper and checks `flag` inline in both backends (static inspection; check is VERIFY-only).

### VERIFY build semantics, internal types, and constants

- [GRV-118428] confirms that `VERIFY_CHECK(cond)` expands to empty tokens when `VERIFY` is undefined (`src/util.h` L168-172), and that `p521_modinv32_mul_cmp_30`, `p521_modinv32_mul_30`, and `abs` in `modinv32_impl.h` sit strictly inside `#ifdef VERIFY` (static inspection).
- [GRV-118683] confirms that `p521/src/curves/secp521r1.h` unconditionally defines `P521_FE_N` and `P521_FE_WORDS` for both backends (`L9-14`, `L33-38`), while `p521/src/field.h` (`L20-26`) unconditionally defines `P521_FE_VERIFY_FIELDS` before including `field_9x58.h` or `field_21x25.h` (`L28-31`) (static inspection).
- [GRV-118732] confirms that `P521_FE_VERIFY_FIELDS` introduces no ABI or layout break: `field_21x25.h` is included only via `field.h`, no file `#define`s or `#undef`s `VERIFY` locally, and cross-TU precomputed tables use `p521_fe_storage` which has no `VERIFY` fields (static repository-wide audit).
- [GRV-118708] confirms (as already-known prior work) that `p521_fe` is an internal type absent from all public headers, only 1 of 270 library argument checks names a field element (checking value, not pointer), and `ARG_CHECK` requires a context and return value that internal void routines lack (static inspection).
- [GRV-118840] confirms that in 9x58 `p521_fe_impl_verify`, `normalized == 0` with `magnitude == 0` sets `m = 0` and enforces `d[0..8] == 0`, and every magnitude assignment across `field.h` and `field_impl.h` produces `magnitude == 0` exclusively on all-zero elements (static inspection; 9x58 backend).
- [GRV-118653] confirms that `P521_FE_CONST` (`field.h` L37, L44) labels exhaustive-test curve constants `magnitude = 1, normalized = 1` in both backends, that all `B`, `GX`, and `GY` limb sets for orders 7, 17, and 61 fit normalized bounds (`< p`) and decode identically across 9x58 and 21x25, and that `p521_curve_rhs` counts `b` as magnitude 1 (static reading plus Python header parser; C not compiled).

### SafeGCD modular inversion (`modinv64` / `modinv32`) and bound verifier

- [GRV-118777] confirms that the only two `p521_modinv64_modinfo` instances in the pinned tree (`p521_const_modinfo_fe` and `p521_const_modinfo_scalar`, both static const with closed static callers) have odd `v[0]`, nine canonical limbs in `[0, 2^62 - 1]`, modulus `< 2^521`, and `v[0] * modulus_inv62 == +1 (mod 2^62)`, matching `update_de_62` L389-392 (static audit plus Python verification).
- [GRV-118769] confirms that because both `p = 2^521 - 1` and subgroup order `n` are prime, `x = 0` is the only non-invertible canonical input; `p521_modinv64_var` breaks after a single 62-step call (`g0 = 0`, `t = (2^62, 0, 0, 1)`), leaves `d = 0`, and `normalize_62` writes canonical `0` to `*x` (static trace and primality check).
- [GRV-118807] confirms that `p521_modinv64_abs` (`modinv64_impl.h` L32-36, `#ifdef VERIFY`) checks `v > INT64_MIN` before negation and all three transition-matrix builders (`divsteps_59`, `divsteps_62_var`, `posdivsteps_62_var`) keep `|u| + |v| <= 2^62` and `|q| + |r| <= 2^62`, so `INT64_MIN` is unreachable (algebraic proof plus 30,000-input Python model per builder; check is VERIFY-only).
- [GRV-118740] confirms that `md = (u & sd) + (v & se)` and `me = (q & sd) + (r & se)` in `p521_modinv64_update_de_62` (`L379-380`) stay tightly within `[-2^62, 2^62]` (with `+2^62` attained when `g = 0, d < 0`), assuming `|u| + |v| <= 2^62` and `|q| + |r| <= 2^62` (algebraic proof plus 18,783-call bit-exact Python model across CT and var paths for `p` and `n`).
- [GRV-118817] confirms that subtracting the `M62`-masked term (`[0, 2^62 - 1]`) at `modinv64_impl.h` L389-390 keeps `md` and `me` strictly in `[-(2^63 - 1), 2^62]`, a margin of 1 above `INT64_MIN` with no signed overflow (static interval arithmetic and Python check).
- [GRV-118819] confirms that `p521_modinv64_normalize_62` (`L111-125`) uses libsecp256k1's volatile-mask barrier (`cond_add` and `vcond_negate`, copying `vcond_negate` to non-volatile `cond_negate` at L115 to avoid unsequenced volatile-read UB) to inhibit compiler branch synthesis (static inspection).
- [GRV-118826] confirms that after `p521_modinv64_normalize_62` L112, each limb lies in `[-(2^62 - 1), 2^63 - 2]` (upper bound attained in form for field modulus `p`), so L116 mask negation `(t ^ m) - m` cannot overflow (`INT64_MIN` is `2^62 + 1` below the lower bound), conditional on the VERIFY-only input limb precondition `(-2^62, 2^62)` (static derivation and endpoint arithmetic).
- [GRV-118841] confirms that the second pass of `p521_modinv64_normalize_62` converts `-1` (`(M62, ..., M62, -1)`) cleanly to exact `modulus - 1` for any odd modulus with `mod[0] >= 1` and `0 <= mod[i] <= M62`, producing carry `+1` across limbs `0..7` and cancelling `-1` in `t[8]` with zero carry out (algebraic derivation plus Python check for `p` and `n`).
- [GRV-118821] confirms that `eta -= zeros` at `p521_modinv64_divsteps_62_var` L228 (together with `g >>= zeros`, `u <<= zeros`, `v <<= zeros`, `i -= zeros` where `zeros = ctz64_var(g | (UINT64_MAX << i))`) is algebraically identical to `zeros` consecutive even-`g` divsteps (static inspection).
- [GRV-118842] confirms that `zeta = (zeta ^ mask1) - 1` in `p521_modinv64_divsteps_59` promotes `zeta` to `uint64_t` for XOR/subtraction and stays within `[-1299, 1299]` (`22 * 59 + 1`), with two's-complement conversion back to `int64_t` asserted by `assumptions.h` (static inspection plus exhaustive Python check over `[-1299, 1299]`).
- [GRV-118866] confirms that the `uint64_t`-to-`int64_t` casts at `modinv64_impl.h` L193-196 are lossless: starting from `8 * I`, 59 divsteps keep `|u| + |v| <= 2^62` and `|q| + |r| <= 2^62` (max `|entry| = 2^62` attained at `g0 = 0`, `det = +/- 2^65`), and `src/assumptions.h` L55-60 asserts modular conversion at compile time (induction proof plus 250,005-input Python model).
- [GRV-118865] confirms that once `g = 0`, every remaining constant-time chunk yields matrix `(2^62, 0, 0, 8)` in `modinv64` and `(2^30, 0, 0, 1)` in `modinv32`, mapping `d` to `d` or `d + m` (preserving `d mod m`) and scaling `e` by `2^-59` or `2^-30 mod m`, keeping both strictly in `(-2m, m)` with in-range limbs and accumulators across all 22 or 43 chunks (Python port over 3,000 states per modulus and width; does not cover the transition chunk where `g` first reaches 0).
- [GRV-118968] confirms that at `len == 1`, `p521_modinv64_update_fg_62_var` skips the loop and L456-457 store the exact unmasked signed quotient in `f->v[0]` and `g->v[0]` without touching limbs `1..8` (compiled and executed under GCC 13.3 `-O2` in an isolated container over 2,000,000 direct calls with 659,851 negative outputs and 2,129,461 indirect calls via `modinv64_var` and `jacobi64_maybe_var` mod `p` with 708,409 negative outputs, 0 mismatches; a masking mutant failed 499,450/2,000,000 cases).
- [GRV-118928] confirms that all 5 call sites of `point_in_ccw_hull` in `p521/tools/verify_safegcd_bound.py` (`L211, 220-223`) receive exact `Fraction` coordinates derived from `Fraction` literals and `ALPHA = Fraction(1481, 2000)` through `Fraction`-closed operations with no `float` or `math` calls in code (static inspection plus Python operator-closure check; script not executed, no runtime type guard).

### Group operations and SHRINCS parameter compression models

- [GRV-118832] confirms that `p521_gej_verify` (`group_impl.h` L42-50, VERIFY-only) validates coordinate field elements, magnitude bounds (`X <= 4`, `Z <= 1`), and `infinity in {0, 1}`, without relating `infinity` to `z`, so a Jacobian point with `infinity = 0, z = 0` (or `infinity = 1, z != 0`) passes `P521_GEJ_VERIFY`; only constructors couple the pair and `is_infinity` reads `a->infinity` alone (static inspection).
- [GRV-118848] confirms that `impl/meta/stateless_params.py` and `impl/meta/stateful_params.py` (`[COD-bip-impl-meta-stateless-params]`) state their averaging assumptions (uniform random 128-bit messages; all-`0xFF` and all-`0x00` verification extremes) only in comments/docstrings without in-file proofs, that `verify cost = S + count2*(w - 1) - digitsum(S)` is non-decreasing in `S` so all-`0xFF` and all-`0x00` are the true min and max for `log_w = 1..16`, and that stateful WOTS+C verification cost is exact due to fixed `constant_sum` (static reading plus Python port; repository scripts not executed).

## Unverified boundaries

- **Rejected / disputed member records**: Two member records are now in state `rejected` (`disputed` by designation in the live atlas) and are excluded from `## Verified invariants`:
  - `[GRV-118820]` (claiming `t[LIMBS - 1] >= 0` after `p521_modinv64_normalize_62` L118 whenever `sign >= 0` or `t == 0`, and `[0, modulus)` after L125) requires independent re-verification, including whether input `r` is always strictly in `(-modulus, modulus)` and how signed right shift `t[i] >> 62` at L118 behaves across targets.
  - `[GRV-118923]` (claiming the antipa doubling loop in `p521_ecmult_verify_antipa` handles an infinity accumulator, equal points, and opposite points via `p521_gej_impl_double_var` and `p521_gej_impl_add_ge_var`) requires independent re-verification, including exhaustive-order cancellation tests and Co-Z odd-multiples fallback equivalence.
- **Release-build (`!VERIFY`) reliance on caller invariants**: Eleven accepted records explicitly note that the checked precondition is enforced only under `#ifdef VERIFY` and compiled out in release builds (`[GRV-118427]`, `[GRV-118428]`, `[GRV-118690]`, `[GRV-118705]`, `[GRV-118723]`, `[GRV-118807]`, `[GRV-118826]`, `[GRV-118832]`, `[GRV-118900]`, `[GRV-118919]`, `[GRV-118930]`), and `[GRV-118733]` and `[GRV-118803]` similarly describe `VERIFY`-build wrapper checks without explicitly noting their release-build absence. Release-build safety depends on every caller preserving magnitude caps (`<= 32`), `a * m <= 32`, `flag in {0, 1}`, full normalization, and non-overflowing decoder return-flag handling.
- **Compiled execution vs. static/model-only coverage**: Among the 38 accepted records, only four compiled or executed pinned C code (`[GRV-118803]`, `[GRV-118916]`, `[GRV-118919]`, `[GRV-118968]`). Nineteen relied on static reading plus independent Python models, parsers, or operator-closure checks (`[GRV-118653]`, `[GRV-118690]`, `[GRV-118705]`, `[GRV-118723]`, `[GRV-118733]`, `[GRV-118738]`, `[GRV-118740]`, `[GRV-118758]`, `[GRV-118777]`, `[GRV-118807]`, `[GRV-118817]`, `[GRV-118841]`, `[GRV-118842]`, `[GRV-118848]`, `[GRV-118865]`, `[GRV-118866]`, `[GRV-118900]`, `[GRV-118928]`, `[GRV-118948]`), and fifteen were static reading or hand derivation only (`[GRV-118427]`, `[GRV-118428]`, `[GRV-118682]`, `[GRV-118683]`, `[GRV-118708]`, `[GRV-118728]`, `[GRV-118732]`, `[GRV-118769]`, `[GRV-118818]`, `[GRV-118819]`, `[GRV-118821]`, `[GRV-118826]`, `[GRV-118832]`, `[GRV-118840]`, `[GRV-118930]`). In `[GRV-118930]`, 9 of 16 caller rows rested on a subagent table and 6 `musig` call sites lie outside the pin.
- **Structural gaps and open edge conditions for future leases**:
  - `p521_gej_verify` does not detect an inconsistent `(infinity = 0, z = 0)` Jacobian point; `[GRV-118832]` did not trace which group routines could produce such a state.
  - `test_core_verify` does not exercise `p521_eckey_pubkey_serialize_packed`'s `y`-parity normalization (only `test_verify_verify` caught the `[GRV-118919]` mutation).
  - `[GRV-118916]` tested `p521_fe_impl_normalize` line 56 in a standalone translation unit; branch-freedom once inlined into `p521_fe_impl_get_bytes` in a full `secp521r1.c` build remains open.
  - `[GRV-118968]` verified `update_fg_62_var` at `len == 1` modulo `p` only; parity modulo group order `n` and `p521_modinv32_update_fg_30_var` at `len == 1` remain open.
  - `[GRV-118865]` did not cover the transition chunk where `g` first reaches `0` or the variable-time routines; `[GRV-118826]` notes that whether the post-negation carry step in `normalize_62` (and `normalize_30`) can reach `INT64_MIN` / `INT32_MIN` remains open.
  - `[GRV-118928]` notes that `point_in_ccw_hull` has no runtime `isinstance(..., Fraction)` guard, so future edits introducing `int` vertices could silently coerce to `float` at lines 114, 194, and 195.
  - `[GRV-118848]` did not check uniformity of actual hash outputs, fixed-term compression counts (`common.py`), `num_messages_sum` correctness, or the 32-byte message assumption in sign costs.

## Method

Every member record (`graveyard/GRV-*.md`) was read from `upstream/main` at commit `88a313d0ccbea6975567091ad7ba3ce7b2aa960f`. For all 40 records, the canonical `sha256` over `(path, sorted-frontmatter JSON, body)` was recomputed programmatically and matched (`40/40`). Live atlas states confirmed 38 `accepted` and 2 `rejected` (`GRV-118820`, `GRV-118923`), yielding `inputs_merkle_root = e6262996984b3aebf59bf77f780c41a30ba052aa2e0849b92d428edb0ee06fbd`. No upstream C or Python code was compiled or executed during this digest refresh. Independent read-only review against all 40 member records and the Merkle root was conducted with `claude-opus-5-6` and `gpt-6.3-astra`.
