---
id: "DIG-core-protocol-0298"
type: "web-digest"
title: "Core protocol digest: 39 accepted null results, one rejected"
summary: "Digest of 40 core-protocol graveyard records (39 accepted, 1 rejected) covering SHRINCS FORS, stateful leaf selection, SLH-DSA formal bounds, and libsecp521r1 packed66/SEC1 encodings, field arithmetic, SafeGCD inversion, and precomputed tables."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
license: "MIT"
task: "TASK-966210"
lease: "LSE-269253"
baseline: "R4"
created: "2026-12-24"
updated: "2026-12-24"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-fors-sign"
themes:
  - "protocol-invariants"
  - "p521-field-arithmetic"
  - "packed66-encodings"
links:
  - type: "about"
    target: "COD-bip-impl-fors-sign"
cross_stratum_refs: []
follow_ups: []
inputs_merkle_root: "184d8f41e636b3aa7bd898c76c2f103066eb1eca05002c5e74837cb2afd0917f"
records:
  - id: "GRV-136510"
    sha256: "19c6d9bc47259135e21e99375bfdb0a84b10f9ea914364c26ffd97357cd2802a"
    state: "accepted"
  - id: "GRV-136526"
    sha256: "c38a0ba6f60718770f6551bc001623ba78c57233f3aa81948e11b2d3f3f1e9b0"
    state: "accepted"
  - id: "GRV-136570"
    sha256: "3e20ab8df98121e27c27edbdafd535ddc4f61ba522581a6fb6b3915ed55dacc5"
    state: "accepted"
  - id: "GRV-136648"
    sha256: "93c75ba8f6ca89752bd65209226e1c94887b182179ef9429dd4f4c756f5799a7"
    state: "rejected"
  - id: "GRV-136694"
    sha256: "c87c08a2bb89fc25167e7d8d38b35ba1adc75ddc4548b7889b22478c4d0eedde"
    state: "accepted"
  - id: "GRV-136734"
    sha256: "55c60c684e4755ae806cacb264adb47d6e41572bd671f9144747888f9f15242d"
    state: "accepted"
  - id: "GRV-136735"
    sha256: "74de3dbd3a4eb400572ac61b5ba8c0725be6e572de3c5bf624a4e6aaca41203f"
    state: "accepted"
  - id: "GRV-136800"
    sha256: "2d5a7687dea085b4da85d2198c2a59018d818dfdb049f43293a22a2f62245ee4"
    state: "accepted"
  - id: "GRV-136812"
    sha256: "bb7aed96a344debe713e966a75b946a8e7ec78b0f5730de2d8e59702a8b060da"
    state: "accepted"
  - id: "GRV-136897"
    sha256: "3f831134f39fdfb7d017d6b3710bb364987961961aba4b9c1261036de062e629"
    state: "accepted"
  - id: "GRV-136925"
    sha256: "f71f81589bb49b3b55d19d45061761b8249f3cf44abea0a6d586cfbcf4f7dade"
    state: "accepted"
  - id: "GRV-136942"
    sha256: "35fdfdf2790a048107b12f76057504e0e8b0f8ae2d27e578d01ed958b16ff1ee"
    state: "accepted"
  - id: "GRV-136999"
    sha256: "7eff2c6aceae5ebfbe6f72493c9a52d92bb9af36f66766eda9c7a844353f7634"
    state: "accepted"
  - id: "GRV-137031"
    sha256: "bc3ec32bf8e0016ce67a8c65a814874217e3f38de7d00960478a2b90e1be4bf1"
    state: "accepted"
  - id: "GRV-137858"
    sha256: "f3bd8a1c40c89f627b88af8f1bec66d9fc1d8586ed2fc1861ea2bbbc8efb6198"
    state: "accepted"
  - id: "GRV-138139"
    sha256: "294f17b61da1a958890f345514e665769fb08dbfa7276af91b32020c105eaefe"
    state: "accepted"
  - id: "GRV-138372"
    sha256: "a46efd7e96ee0070d3f2c4fc6441cc6cea744ec4b42eb1d27bbf345a8166ce47"
    state: "accepted"
  - id: "GRV-140698"
    sha256: "26d7c4b08cb1507c667228165455de2bbb6c3245e15a75d1582fa79679761a83"
    state: "accepted"
  - id: "GRV-140729"
    sha256: "c27234359516739981c233747f033cf9445a7b27d248314110df502ab3f95221"
    state: "accepted"
  - id: "GRV-140750"
    sha256: "bcd86c27e05c9b8739d03c57050bb5de0faa42bb1fb8600348f0ccd3307cce1a"
    state: "accepted"
  - id: "GRV-142410"
    sha256: "f2880e56af409551600900a70c64cd71ac135562480c208548e8fb2044f54b63"
    state: "accepted"
  - id: "GRV-142440"
    sha256: "c7eaa0a52082b12c25e3181e8acd99c474d4800a01e900d930d58955b5a82ed5"
    state: "accepted"
  - id: "GRV-142600"
    sha256: "0c51178d1b39386070f73150505509096372720c5e584308581e597346c23ab5"
    state: "accepted"
  - id: "GRV-142653"
    sha256: "c3e5640e0e3835105c49091d64c2e57a22b2243363151a24039d118d35c1fc22"
    state: "accepted"
  - id: "GRV-143803"
    sha256: "4b57b2a9eaa43b7231f3654f731a4a57c3a830de04600d1788d79b36f396243c"
    state: "accepted"
  - id: "GRV-144903"
    sha256: "d53e611e160478cdbc694bb08c1c668fe6ad7b1590818def1a487c76aa85c36f"
    state: "accepted"
  - id: "GRV-144932"
    sha256: "c654ee525d877c3b8fa09a3306299c25e0d568b4a25c62ebe8ea7f07b130d716"
    state: "accepted"
  - id: "GRV-145006"
    sha256: "d54dbcfea98abd6f5a2f0fafdf78c817aa9a533648fec4f008243330bdc08490"
    state: "accepted"
  - id: "GRV-146138"
    sha256: "b301f8582161e3d177f5027b6f39c18d3fa2b02212691f93a5cfb0ab79f92cfb"
    state: "accepted"
  - id: "GRV-146174"
    sha256: "e14ef6c6bebbb3a7887237ea69c7be7c336c58235b9c234423e0c89a47450725"
    state: "accepted"
  - id: "GRV-146286"
    sha256: "64ceb8ec2a7d1c6c363ff924163fc173868436eb4ef17b851e82f717e7397218"
    state: "accepted"
  - id: "GRV-146939"
    sha256: "bf6c92cf6023996c80ebbe04d999a7431c21f43bcf3873f5ef480e54445b1c04"
    state: "accepted"
  - id: "GRV-147051"
    sha256: "67756dc08db5bdee6a2c27c24a7fe47b4433906f8b5a389f5480563270d66d83"
    state: "accepted"
  - id: "GRV-148186"
    sha256: "5f9df551dc03f93d3c0296b3b8965cfd19cfc46e623052e0b594e7f08eae1f9e"
    state: "accepted"
  - id: "GRV-148373"
    sha256: "5f8701ceacdc6817cd4c352181d7ecbbcfbf19e1c04e9ade040456fa56e35e7e"
    state: "accepted"
  - id: "GRV-148407"
    sha256: "1c94c1e67e199e9bac69cd3b61c6de8cfb95ad526dc4b4c1cd414dd924d498b7"
    state: "accepted"
  - id: "GRV-149391"
    sha256: "d40c40652e2174747d8119daa9bf2b10f7288e2296dc8bc223a1c77811f22d8f"
    state: "accepted"
  - id: "GRV-149483"
    sha256: "596ccf796d4961ded9e7c0d9becad4440c7f8fa7c9f45cb28dfb8b1beb496b0f"
    state: "accepted"
  - id: "GRV-149679"
    sha256: "a15030e4c8bc964505fa210be673386721a486388501617485c2903a4a465cee"
    state: "accepted"
  - id: "GRV-149763"
    sha256: "563a23af25ef74779c34ce939fe9b9efd0dfd2fd5b9fb52878efca8a5dcbfdeb"
    state: "accepted"
---

# Core Protocol Verification Digest

## Scope

This digest synthesizes 40 merged `core-protocol` graveyard records (39 accepted, 1 rejected) under baseline `R4`. Five accepted records verify reference SHRINCS protocol behavior (`impl/shrincs.py`, `SHRINCS.md`, `tests/unit/test_leaf_selection.py`, and `tools/gen_test_vectors.py` at `PIN-R4-bip-impl` / `PIN-R4-bip-src` commit `aba7b302`, plus the pinned SHRINCS test tree and formal model). Thirty-four accepted records and one rejected record examine `rbitcoin-org/libsecp521r1` at `PIN-EXT-ext-libsecp521r1` commit `5576d1da`, spanning `packed66` and SEC1 public-key encodings, scalar and point operations, P-521 field arithmetic (`9x58` and `21x25` limb backends), SafeGCD modular inversion (`modinv64` and `modinv32`), Jacobi routines, and precomputed generator tables.

## Confirmed discrepancies

None. All 40 member records in this digest are graveyard null-result records (39 accepted, 1 rejected), with no finding records included.

## Verified invariants

- **FORS authentication path ordering**: In `impl/shrincs.py` at commit `aba7b302`, `fors_sign` computes `tree_index = i * 2^13 + d` and fills `auth_path[j] = fors_node((tree_index >> j) ^ 1, j)` for `j = 0..12`, matching FIPS 205 Algorithm 16 sibling indexing rather than Algorithm 20, assuming the ten 13-bit indices produced by `base_2b` [GRV-142600].
- **Stateful leaf selection for absent counters**: At commit `aba7b302` (verified via static reading), `shrincs_sf_leaf_select` returns `None` only when given an explicit `None` counter; `tests/unit/test_leaf_selection.py` covers counters `0..depth` and explicitly asserts `None` for an explicit `None` counter, while `tools/gen_test_vectors.py` includes a `None` row [GRV-142440].
- **Stateless PRF and formal signature-length coverage**: At commit `aba7b302`, `SHRINCS.md` and `impl/shrincs.py` identically define `PRF_msg_sl` as RFC 2104 `HMAC-SHA256(sk_prf, opt_rand || M)` keyed by 16-byte `sk_prf` and truncated to 16 bytes, whereas the single-block MGF1 form belongs to `H_msg_sl` [GRV-149763]. The omitted length check inside `impl/shrincs.py` (`hypertree_verify`) does not affect the formal model's 3520-byte parse bijection because parsing is typed on `Bytes HYPERTREE_SIGNATURE_SIZE`, both codec cancellations hold at 3520 bytes, and the outer `SPHX_SIGNATURE_SIZE` guard rejects mismatched lengths on both sides of `slh_model_verify_literal` [GRV-149679]. Static inspection of the test tree (without executing tests) shows that fuzzing samples byte extensions on genuine signatures, so appended-byte signatures are exercised probabilistically rather than completely untested [GRV-149483].
- **Canonical `packed66` boundary and uniqueness rules**: At `libsecp521r1` commit `5576d1da`, `p521_eckey_pubkey_parse_packed` rejects any set bit in mask `0x7e` of byte 0 and masks `x` to 521 bits, so `x = p = 2^521 - 1` is the sole non-canonical value reaching `p521_fe_set_bytes_limit` and is rejected on both `9x58` and `21x25` backends before point recovery for both parities, while `x = p - 1` passes the range check [GRV-136734]. The boundary `x = 2^520 - 1` passes the field range check and is rejected by curve membership because `x^3 - 3x + b` is a quadratic non-residue mod `p` for both parities [GRV-136510]. Because byte 0 is constrained to `{0x00, 0x01, 0x80, 0x81}` and `x < p` with one parity bit fixing `y`, each valid point has a unique `packed66` encoding, preventing raw 132-byte signature hash aliasing [GRV-136735].
- **Generator parity, order-17 prefixes, and reserved-bit test coverage**: Under `-DVERIFY -O1` on `9x58`, serializing generator `G` produces byte 0 `0x00` (`Gy` even, `Gx` bit 520 clear), and parsing `0x80 || Gx` returns `-G` and re-serializes to `0x80 || Gx` [GRV-136812]. Across the 16 finite order-17 fixture points, rows 5, 3, 4, and 1 cover all four `(x bit 520, y parity)` combinations (`00/02`, `80/03`, `01/02`, `81/03`) and round-trip cleanly under both `packed66` and SEC1 encoders [GRV-136897]. Single-bit reserved-bit mutations in the test suite cover every bit `6..1` and rely on the `(pub66[0] & 0x7eU) != 0` guard [GRV-136570].
- **SEC1 133-byte parsing, extended 132-byte sentinel, and zero-coordinate/output paths**: In the 133-byte SEC1 branch of the P-521 public key parser (`eckey_impl.h`, prefixes `0x04`, `0x06`, `0x07`), the parser rejects non-zero bits `7..1` in the first byte of both `x` and `y` via `p521_fe_set_bytes_limit` on both backends and checks hybrid `0x06/0x07` parity on normalized `y` [GRV-136526], though existing 133-byte tests do not feed non-canonical `0x02/0x80` top bytes [GRV-137031]. The extended 132-byte decoder requires all 132 bytes to match the `0x40 || 0x00^131` infinity sentinel, so any `0x40` prefix with a non-zero tail falls through to `p521_ge_from_bytes` and is rejected on both backends [GRV-136942]. Public-key negate, tweak, combine, and Schnorr/adaptor verification paths never special-case `x == 0`, handling `(0, sqrt(b)_even)` uniformly and round-tripping it to 66 zero bytes [GRV-136800]; across `keypair_sec`, `keypair_pub`, `ec_pubkey_serialize`, `ec_seckey_tweak_add`, `ec_pubkey_tweak_add`, and `keypair_tweak_add`, returning 1 with an all-zero 66- or 132-byte buffer occurs only for that valid `x == 0` packed66 point [GRV-136925].
- **Scalar parsing lowering and build dependency closure**: In `p521_scalar_set_b66` (`scalar_impl.h`), `(int)(hi != 0)` is mathematically redundant with `p521_sc_gte_n(w)` (verified across 3,145,728 cases and 6 builds), matches `((hi | -hi) >> 63)` bit-for-bit, and lowers without secret-dependent branches at `-O0` under Clang 14 on i386, ARM7TDMI, Cortex-M0, RV32I, and MIPS [GRV-136694]. In `p521/Makefile` (derived statically by expanding the `P521_DEPS` and `SECP_DEPS` globs without running `make`), touching `roasbeef_vectors.h` places both `test_verify` binaries and the `p521` library objects in the rebuild closure while leaving `secp256k1` objects untouched [GRV-136999].
- **Field magnitude caps, additions, halving, and folded limb-0 bounds**: On `9x58`, `P521_FE_M = 2^58 - 1` leaves 6 spare bits per 64-bit limb, so the documented and verified magnitude cap of 32 bounds each limb to `64 * (2^58 - 1) = 2^64 - 64 < 2^64` [GRV-149391]. Across all 31 `p521_fe_add` call sites in `group_impl.h` and `ecmult_impl.h`, peak `r->magnitude + a->magnitude` is 6, well below 32 [GRV-138139]. For all `m` in `0..31` (`m` in `{0, 1}` when `normalized = 1`) and `0 <= a <= 0x7FFF`, `p521_fe_add_int` keeps limb 0 strictly below `2 * (m + 1) * P521_FE_M` without integer wrap on both `9x58` and `21x25`, and all four in-tree callers pass literal 1 at pre-call magnitude 1..5 [GRV-144903]. Repeated `p521_fe_half` on valid inputs (`magnitude <= 16`) maps `m -> (m >> 1) + 1`, has only fixed points 1 and 2, and drops to at most 8 within two steps [GRV-140750]. For a folded magnitude-1, `normalized = 0` input with `n[0] = P521_FE_M + 127` (within `2 * P521_FE_M`), a clean-room Python model of `p521_fe_mul_inner` and `p521_fe_sqr_inner` observed peak accumulators of 120 bits (below `2^128`) on `9x58` and 55 bits (below `2^64`) for the `21x25` `lo` accumulator while matching the product mod `2^521 - 1` [GRV-148373].
- **Field zero predicate, square root normalization, `signed62` repacking, and `is_square_var` reachability**: On `9x58`, a line-by-line port of the variable-time zero predicate returns exact results across all test entries and 20,000 random subtraction-style zero representations [GRV-142410]. Because raw `p521_fe_sqrt` outputs can represent `p + r` (for example on-curve `x` with `rhs` in `{25, 49, 81}` yielding `limb1 = M + 1` and even `limb0`), the `p521_fe_normalize_var` call at `group_impl.h:298` is required and present before parity testing [GRV-146286]. On `9x58`, `to_signed62`/`from_signed62` is bit-exact on normalized inputs (which all three callers establish before conversion), whereas unnormalized limbs at magnitude 2 and above can overlap during OR-repacking [GRV-148186]. At commit `5576d1da`, `p521_fe_is_square_var` is an internal helper unreachable from any production or public API path: its only callers are `p521_ge_x_on_curve_var` (whose sole caller is `tests.c` at `x = 0`) and `p521_ge_x_frac_on_curve_var` (which has no callers), while `ellsq` and pubkey parsing use constant-time `p521_fe_sqrt` [GRV-145006].
- **SafeGCD `modinv64` bounds, zero handling, and normalization contract**: In `p521_modinv64_normalize_62`, Z3 SMT proofs and `-DVERIFY` UBSan harnesses confirm that for `r->v[i]` in `[-M62, M62]` and modulus limbs in `[0, M62]`, intermediate sums stay within `int64_t` range with zero overflow near `-2 * modulus + 1` [GRV-140729]. On `x = 0`, `p521_modinv64_var` executes one `update_de_62` pass with `t = (2^62, 0, 0, 1)` where both entry and exit `VERIFY` range checks pass [GRV-137858]. Induction proves that 62 elementary divsteps keep transition-matrix L1 norms `|u| + |v| <= 2^62` and `|q| + |r| <= 2^62` for any `eta`, and a clean-room model of batched `p521_modinv64_divsteps_62_var` matched the elementary loop across 30,567 tested inputs, keeping `update_fg_62_var` products on signed 62-bit limbs inside signed 128-bit range [GRV-148407]. On every early `g == 0` exit in `p521_modinv64_var`, `d` stays in `(-2 * modulus, modulus)` with `d.v[0..7]` in `[0, 2^62)` for `p`, `n`, and all odd moduli `3 <= M < 2^521` [GRV-146174]. For unreduced `x = p` (magnitude 1..32, `normalized = 0`), `p521_fe_inv_var` detects `normalizes_to_zero` and returns magnitude-1 normalized zero accepted by `P521_FE_VERIFY` and downstream callers [GRV-146939]. All in-tree callers of `p521_modinv64` and `p521_modinv32` variants structurally establish the required `0 <= x < modulus` precondition; caller normalization is load-bearing because out-of-contract `x == p` or `x == n` in non-`VERIFY` builds returns canonical 1 rather than 0 or a non-canonical output [GRV-142653].
- **SafeGCD `modinv32` alignment, modulus tables, scalar inverse chain, and Jacobi routines**: The `modinv32` 30-step chunks produce transition matrices scaled by `2^30`, matching the exact `2^30` limb shift in `update_de_30` and `update_fg_30` (confirmed by static reading and 6,000-inversion Python modeling) [GRV-138372]. Both 18x30-bit tables `P521_MODINV32_P` and `P521_MODINV32_N` reconstruct exact `p = 2^521 - 1` and group order `n` with exact inverses mod `2^30`, verified by compiled CT and variable-time differentials on 1,032 inputs [GRV-140698]. Across 1,596 canonical scalars (3,192 CT and variable-time model runs), the `modinv32` scalar inverse chain maintains canonical `signed30` limbs, lossless repacking, canonical 66-byte serialization, and `0 -> 0` mod `n` [GRV-143803]. For `p = 2^521 - 1`, `p521_jacobi64_maybe_var` and `p521_jacobi32_maybe_var` preserve Jacobi parity, strict positivity, and modulus bounds, falling back to an exact 519-squaring square root if the iteration budget is exhausted [GRV-146138].
- **Precomputed storage tables and initialization**: Across both `9x58` and `21x25` backends, `p521_ge_from_storage` unconditionally sets `r->infinity = 0` in all builds and, under `-DVERIFY`, also initializes `magnitude = 1` and `normalized = 1` on `x` and `y` via `p521_fe_from_storage` for all `.rodata` table callers [GRV-144932]. Compiling and executing `p521/src/precompute_ecmult_gen.c` across `INT128`, `INT128_STRUCT`, and `INT64` widemul modes with GCC and Clang produces byte-identical 159,491-byte `P521_FE_STORAGE_CONST` tables matching committed `precomputed_ecmult_gen.c`, confirmed for all `X < p` via Z3 [GRV-147051].

## Unverified boundaries

- **Rejected member record excluded from invariants**: Record [GRV-136648] (claiming an exhaustive 256-value byte-0 sweep across all `packed66` entry points) is in state `rejected` and is therefore excluded from the verified invariants above; entry-point coverage beyond `p521_eckey_pubkey_parse_packed` should be treated as unverified unless re-established by an accepted record.
- **Deterministic negative test-vector gaps**: Multi-bit reserved-bit first bytes (`0x7e`, `0xfe`) and non-canonical prefixes (`0x02`, `0x40`, `0x82`) do not appear as explicit literal `packed66` test vectors [GRV-136570]; no 133-byte SEC1 test feeds non-canonical `0x02` or `0x80` top bytes in `x` or `y` [GRV-137031]; and the order-17 exhaustive test file does not assert serialized public-key bytes directly [GRV-136897].
- **Stateless signature extension and field zero-branch test coverage**: In the SHRINCS test tree, a one-byte extension of a stateless signature is only probabilistically sampled (roughly 1 in 17 default fuzz runs), no standalone unit test asserts stateless length rejection directly, and no test appends a zero byte [GRV-149483]. In `libsecp521r1` `9x58` field zero tests, no test entry reaches the `z0 == 0` arm and only one entry directly exercises retained-carry propagation [GRV-142410].
- **Caller-enforced preconditions and model-only or static checks**: Both `to_signed62` on `9x58` (requiring normalized limbs to avoid OR-overlap at magnitude >= 2) [GRV-148186] and `p521_modinv64`/`p521_modinv32` in non-`VERIFY` builds (requiring `0 <= x < modulus`, as `x == p` or `x == n` returns canonical 1) [GRV-142653] rely on caller normalization invariants that must be re-checked if new callers are introduced. Additionally, several checks were established via static analysis, mathematical proofs, or clean-room ports/models rather than compiled library execution: `modinv32` 30-step chunk alignment [GRV-138372], the `modinv32` scalar inverse chain [GRV-143803], folded limb-0 multiply/square accumulators [GRV-148373], the `9x58` zero-predicate replay [GRV-142410], `divsteps_62_var` L1 norm bounds [GRV-148407], the Makefile rebuild closure [GRV-136999], and the SHRINCS fuzz test-tree coverage [GRV-149483].

## Method

Synthesis is derived exclusively from the 40 assigned `core-protocol` graveyard records listed in `records` (`inputs_merkle_root` `184d8f41e636b3aa7bd898c76c2f103066eb1eca05002c5e74837cb2afd0917f`). Verified claims cite only the 39 `accepted` records together with their stated pin commits, backends, and verification assumptions; the single `rejected` record is segregated under `Unverified boundaries` and excluded from verified invariants.
