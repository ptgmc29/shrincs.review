---
id: "DIG-core-protocol-0161"
type: "web-digest"
title: "libsecp521r1 Field Mul/Sqr Accumulator, Carry-Fold, Aliasing, SafeGCD Parity, and Coverage Boundaries (Shard 0161)"
summary: "Synthesizes 40 core-protocol graveyard records at COD-ext-libsecp521r1-field-safegcd (39 accepted, 1 rejected): 9x58 and 21x25 mul/sqr accumulator, carry-fold, aliasing, constant-time, and shift bounds; SafeGCD normalize_62/CI/CT-VT parity; field test-coverage boundaries; and rejected GRV-080197."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-943667"
lease: "LSE-196237"
stratum: "core-protocol"
targets:
  - "COD-ext-libsecp521r1-field-safegcd"
themes:
  - "field-9x58-mul-sqr-bounds"
  - "field-final-carry-fold"
  - "field-aliasing-and-constant-time"
  - "field-21x25-arithmetic-and-magnitude-chains"
  - "safegcd-modinv64-parity-and-ci"
  - "field-and-safegcd-test-coverage"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
follow_ups:
  - title: "Audit all 103 production p521_fe_mul call sites in group_impl.h and ecmult_impl.h for SECP256K1_RESTRICT compliance"
    question: "At PIN-EXT-ext-libsecp521r1 (5576d1da), GRV-080201 established that p521_fe_mul (p521/src/field_impl.h:255-267) and p521_fe_impl_mul declare parameter b as SECP256K1_RESTRICT and enforce VERIFY_CHECK(r != b) and VERIFY_CHECK(a != b), while non-member accepted FND-126441 showed GRV-080229 checked only 40 sites instead of all 103 (81 in group_impl.h, 22 in ecmult_impl.h). Do all 103 p521_fe_mul call sites in group_impl.h and ecmult_impl.h, plus all remaining p521/src/ callers, guarantee r != b and a != b across every reachable caller pointer aliasing (including external API outputs aliased to inputs)?"
    why: "In release builds without -DVERIFY, SECP256K1_RESTRICT expands to restrict and VERIFY_CHECK compiles out; any unverified call site where r == b or a == b is reachable would invoke restrict-aliasing undefined behavior even though the inner kernels buffer inputs."
    targets:
      - "COD-ext-libsecp521r1-field-safegcd"
      - "IMP-ext-libsecp521r1"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Verify p521_modinv64_update_de_62 overlap safety and compile-time guards for P521_MODINV64_LIMBS drift"
    question: "At PIN-EXT-ext-libsecp521r1 (5576d1da), GRV-080146 noted that unlike p521_modinv64_normalize_62's t[9] buffer, p521_modinv64_update_de_62 (p521/src/modinv64_impl.h:398-409) reads modinfo->modulus.v[i] at L405-406 after writing d->v[i-1] and e->v[i-1] at L407-408 without a local buffer, and GRV-080204 observed that verify_safegcd_bound.py never reads P521_MODINV64_LIMBS or P521_MODINV32_LIMBS and changing 9 to 10 compiles silently in a stand-in initializer. Do all callers of update_de_62 and update_de_30 enforce disjoint storage, and do any C STATIC_ASSERT or header checks guard against silent limb-count macro drift relative to P521_MODINV64_P/N and P521_MODINV32_P/N?"
    why: "Confirming disjointness invariants in update_de_62/30 and identifying missing compile-time limb-count assertions ensures generator or refactor changes cannot silently mis-size SafeGCD modulus arrays."
    targets:
      - "COD-ext-libsecp521r1-field-safegcd"
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
inputs_merkle_root: "1441799be9055cb05ea36eebd2eaab330dee2645c8cc239c713924c0f0271eb8"
records:
  - id: "GRV-080132"
    sha256: "26e3850a692f1629d96a48455fa7d5851f28411ca8e89c928e69d6ee0248c8b1"
    state: "accepted"
  - id: "GRV-080133"
    sha256: "53064fae1a557b62acfa6a224ba6a8b5165b1696b532bdd9a43827c202e07ef2"
    state: "accepted"
  - id: "GRV-080134"
    sha256: "0128a525fd90064b05f8736953dac7312881fd8e79ea74f1c93dc70c0b279fe7"
    state: "accepted"
  - id: "GRV-080135"
    sha256: "850ff68f17c6816c35aad3c25d29ab0b91aae310da786ddc0b09b8d181709386"
    state: "accepted"
  - id: "GRV-080136"
    sha256: "4b80eedb596f90d95a4ca971f4ed477a33b6699ff5c2e583980a8d045bbe78dc"
    state: "accepted"
  - id: "GRV-080137"
    sha256: "27fd7e757490c766bd2c59a4b0dbd630ae481fccba0bc2f453b87f4809702f3f"
    state: "accepted"
  - id: "GRV-080138"
    sha256: "484dec3575e98149ccac9b7b4110e5ad5fe7f1be5435d87bc1f319e466e26af2"
    state: "accepted"
  - id: "GRV-080139"
    sha256: "d48a6ffef931271549d4b4b846ca142dbe471830af388a549c4bb7e501d37920"
    state: "accepted"
  - id: "GRV-080146"
    sha256: "529c200fbbd892ee3ae8509f76acb1297345676adc1c82a9432ab22cdf08d7dd"
    state: "accepted"
  - id: "GRV-080148"
    sha256: "811bba47c268f89b790c112452fd3f4fe315213822f611e9a6fcfcb5131c865e"
    state: "accepted"
  - id: "GRV-080150"
    sha256: "44ec72d1c47033bc01cf4ae15912a5143d0bdc2dac575e8221c245c2f65d45ad"
    state: "accepted"
  - id: "GRV-080153"
    sha256: "9e0697a60b91c6368109746d11431f3fc3f8775068db2abac75bf259e14fc79e"
    state: "accepted"
  - id: "GRV-080159"
    sha256: "74e197d43f118c1702c98bb971fdb32a1b9ba4a03ab5d8b4795888887bb5d3bf"
    state: "accepted"
  - id: "GRV-080160"
    sha256: "f1e7efed395f30a1c7f24bd78238d38ee6a1e0b9618855c10581a5311921b710"
    state: "accepted"
  - id: "GRV-080162"
    sha256: "7e33d2d8b768adb841d7ad2da4591368a7f2aca71d6f01955240a102c8262ffb"
    state: "accepted"
  - id: "GRV-080164"
    sha256: "bd48e6313fe592aa1d74fc1290d687eec01502eb33b4df5ddc01d6a26e70ab72"
    state: "accepted"
  - id: "GRV-080168"
    sha256: "48a61855629bde01a9746b1a4cd3c1fd3c94c59e747dae2885c474217f8f8580"
    state: "accepted"
  - id: "GRV-080175"
    sha256: "c6934fa181b44b3952f67c21d5a0a032f432e3cfbe65597cdbf3de6292823d5f"
    state: "accepted"
  - id: "GRV-080177"
    sha256: "92c7d241dc7532a1e00477faa7c36f08336da0130c36fdd5dc3f5e79302eebbd"
    state: "accepted"
  - id: "GRV-080178"
    sha256: "6156a3e765ce0fd7603d4620c4beb1ba71058ea60f1a3c39589183df01531781"
    state: "accepted"
  - id: "GRV-080179"
    sha256: "d7bca653f9d5c5cff3f1e787d3999ff12ea63c38c5889d4e3598e7b38d0e1664"
    state: "accepted"
  - id: "GRV-080180"
    sha256: "340b9ba9d53a6b7183343c45fc1ca9b8385ea4947824cb9f52f138fd3c02de9b"
    state: "accepted"
  - id: "GRV-080185"
    sha256: "7a409357c66136090b6999c864b4967daaed32d44467748bc25546d59aea240a"
    state: "accepted"
  - id: "GRV-080186"
    sha256: "2a9c04d00a8f93597be6b0e4ceb17071f97544b970a92fe8aa7130418816f030"
    state: "accepted"
  - id: "GRV-080188"
    sha256: "75d4a90c545385fa771a36768e3381f61e03630db91bccda3ff9ba6490c8f6be"
    state: "accepted"
  - id: "GRV-080190"
    sha256: "1ce676ffd487d3c7cf9d6770d655f614ecd0187b8001db5335e16db230920d5d"
    state: "accepted"
  - id: "GRV-080191"
    sha256: "4cc6d69c256e7ac2eedf1eabfd5463aacdfeddcc91a55fcf910dd4604d954e32"
    state: "accepted"
  - id: "GRV-080193"
    sha256: "d320745de1d4eeb23033871c7378db7a9985bb3816cd2c19973ca990183f0616"
    state: "accepted"
  - id: "GRV-080194"
    sha256: "1fc565e97883ba3a7f6f343bdb8cd64882483ddcc07707ab7a23e492a38198a7"
    state: "accepted"
  - id: "GRV-080197"
    sha256: "06bdbb00706f04d0fa3f5c9320f2fc9c215379d9d4d9163a25836c953d2c35f0"
    state: "rejected"
  - id: "GRV-080200"
    sha256: "2a40fa9de86e520dc2b6e1af6dbf8201355ec9b22d6a41bb9f31d639fcae08b6"
    state: "accepted"
  - id: "GRV-080201"
    sha256: "4d072196b8434666d059e08eb39fb774fd933becb6058e8dd9db989942552e23"
    state: "accepted"
  - id: "GRV-080204"
    sha256: "fde5f00fef35ad875c6e209551364fcb64d21626b4e563b375dfaf0c94ed2c4f"
    state: "accepted"
  - id: "GRV-080205"
    sha256: "dd180060bec48ab1a1af587c1921c9017e68cff0f90c6b1425a5858965f7203f"
    state: "accepted"
  - id: "GRV-080213"
    sha256: "9b38a46a4075dadc2712c5f083b8b738f18f0432d9802bd210696b84f282b9dc"
    state: "accepted"
  - id: "GRV-080229"
    sha256: "0889ee3b32d5e32b6301525d6bd404ae6cccdaee89faf0f3bfcb8955c9e8b7e1"
    state: "accepted"
  - id: "GRV-080235"
    sha256: "0e250188df3b362c024f58b314b6b4cc6e424ef74e46db57bd6b33711aaf7f31"
    state: "accepted"
  - id: "GRV-080236"
    sha256: "fb401e84474b0138e2107ef0362e29a28442c7533dbe41e8192851953c5abbaa"
    state: "accepted"
  - id: "GRV-080243"
    sha256: "c7aa09b3c335a9cab1d0465db8127db0c1efcbfbeedbdeb07e2fe70698e32286"
    state: "accepted"
  - id: "GRV-080246"
    sha256: "00d8b70524b4a5aefdd3848c666ee0b06df194e8d4d378d87ede9b6866442bd2"
    state: "accepted"
---
## Scope

This Knowledge Web digest synthesizes 40 `core-protocol` graveyard records anchored on [COD-ext-libsecp521r1-field-safegcd] covering `rbitcoin-org/libsecp521r1` 9x58 and 21x25 field multiplication and squaring accumulator ceilings, final Mersenne carry-fold arithmetic, aliasing and straight-line constant-time properties, shift/inline/header-guard conformance, multi-step magnitude chains, `modinv64` SafeGCD aliasing/CI/CT-VT parity, and unit/boundary test coverage. Thirty-nine member records are `accepted` null-result records (`38` with `reason_code: "claim-survived"` and `1` with `reason_code: "already-known"`, [GRV-080190]) and one member record is `rejected` ([GRV-080197]); no finding records are members of this shard.

Baseline and revision alignment: all 40 member records evaluate baseline `R4` at `PIN-EXT-ext-libsecp521r1` (`rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, spanning `p521/src/curves/secp521r1_field_mul.h`, `p521/src/curves/secp521r1.h`, `p521/src/field.h`, `p521/src/field_impl.h`, `p521/src/field_9x58.h`, `p521/src/field_9x58_impl.h`, `p521/src/field_21x25.h`, `p521/src/field_21x25_impl.h`, `p521/src/modinv64.h`, `p521/src/modinv64_impl.h`, `p521/src/scalar_impl.h`, `p521/src/group_impl.h`, `p521/src/ecmult_impl.h`, `p521/src/tests.c`, `p521/src/testdata/secp521r1.h`, `p521/src/ctime_tests.c`, `p521/tools/gen_curve.py`, `p521/tools/verify_safegcd_bound.py`, `p521/tools/reference.py`, `p521/doc/safegcd_p521.md`, `p521/vectors/roasbeef_packed66/`, `src/int128_native_impl.h`, `src/int128_struct_impl.h`, `src/util.h`, `src/assumptions.h`, and CI workflow/build files). Three members ([GRV-080190], [GRV-080229], [GRV-080236]) also include read-only cross-implementation comparisons against `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`, `src/crypto/p521.cpp` and `src/secp256k1/src/field_impl.h`). Every member tuple (`id`, `sha256`, `state`) reproduces `inputs_merkle_root` (`1441799be9055cb05ea36eebd2eaab330dee2645c8cc239c713924c0f0271eb8`).

Verification methodology split across the 40 records: 31 records rely solely on static source inspection and/or clean-room Python or algebraic models without compiling C; 3 records additionally compile standalone clean-room C models or syntax stand-ins without building upstream library code ([GRV-080190], [GRV-080204], [GRV-080213]); and 6 records report compiling and executing upstream pinned C headers, harnesses, or test suites under `-DVERIFY` and/or ASan/UBSan ([GRV-080132], [GRV-080162], [GRV-080177], [GRV-080179], [GRV-080235], [GRV-080236]).

## Confirmed discrepancies

- None in this digest shard: no finding records are included among the 40 member records. Thirty-nine members are `accepted` null-result records establishing the invariants and coverage observations below; one member is `rejected` ([GRV-080197]) and is excluded from Verified invariants, with its refuting non-member accepted finding (`FND-119424`) and precision corrections to secondary claims in accepted members (`FND-121357`, `FND-122272`, `FND-126441`, `FND-139257`, `FND-139535`, and direct source checks against pinned commit `5576d1da62415864b2046e0e208ad63f89d95258`) documented under Unverified boundaries.

## Verified invariants

Unless qualified below, each invariant holds at `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`) under static source inspection and clean-room algebraic/Python models, with compiled `-DVERIFY` / ASan / UBSan C verification where noted, assuming caller adherence to documented `p521_fe` magnitude (`<= 8` for `mul`/`sqr`, `<= 16` for `half`, `<= 31`/`32` for `negate`/`normalize`) and `SECP256K1_RESTRICT` contracts.

### 9x58 Field Multiplication & Squaring Bounds, Final Carry Fold, and Kernel Conformance

- **9x58 accumulator supremum, `m_a * m_b` ceiling, and `q = a << 2` pre-shift bottleneck:** Under the `p521_fe_impl_verify` limb contract (`p521/src/field_9x58_impl.h:18-33`: `a[0..7] <= 2*m*M`, `a[8] <= 2*m*MTOP`, with `M = 2^58 - 1`, `MTOP = 2^57 - 1`, and `p521_fe_mul`/`p521_fe_sqr` enforcing `m <= 8` at `field_impl.h:256-277`), row `k` of `p521_fe_mul_inner` (`secp521r1_field_mul.h:157-263` struct and `L89-121` native) is bounded by `m_a * m_b * ((52 - 4k)*M^2 + 16*M*MTOP)` for `k = 0..7` and `m_a * m_b * (28*M^2 + 8*M*MTOP)` for `k = 8` plus the prior row's carry (`<= 70` bits), peaking in row 0 at exact supremum `3328*M^2 + 1024*M*MTOP = 15*2^124 - 2^71 + 4352` (`93.75%` of `2^128`) at `m_a = m_b = 8` (confirming the `L85-87` `15*2^124` comment as a conservative ceiling; verified via Python and an instrumented `clang -O2` build of the pinned header). Because every row bound scales linearly in `Q = m_a * m_b`, the exact 128-bit ceiling is `Q <= 68` (`99.609375%`; first wrap at `Q = 69`, `101.07%`) versus the contractual `64` (`8 x 8`). In 9x58 `p521_fe_sqr_inner` (`L265-335`), row `t0` (`L277-281`) hits the same exact peak `15*2^124 - 2^71 + 4352` at `k = 8` with monotonically rising partial sums; its binding limit is the `uint64_t` pre-shift `q_i = a_i << 2` (`K <= 16 + 15/(2^58 - 1)`, 64 units slack), whereas the 128-bit accumulator alone tolerates continuous limb scale `K < 16.5247` (at `k = 9`, the all-max vector wraps `q` first while a non-wrapping-`q` vector reaches `1.0635 * 2^128` and unshifted all-max would reach `118.65%` of `2^128`). [GRV-080160] [GRV-080236]
- **Final Mersenne carry-fold safety, `hi64` carry propagation, and zero modular bias:** In the final wrap of `p521_fe_mul_inner` (`secp521r1_field_mul.h:258-260` struct, `L118` native) and `p521_fe_sqr_inner` (`L330-332` struct, `L152` native), extracting `t8 = c & MTOP` and shifting `c >>= 57` leaves `c <= 2^71 - 1` for any non-overflowing `c < 2^128`. Adding `t0 <= M = 2^58 - 1` via `secp256k1_u128_accum_u64(&c, t0)` stays strictly below `2^72 << 2^128`, with carry from low 64 bits to high 64 bits preserved by `*r += a` (`src/int128_native_impl.h:19-21`) and `r->lo += a; r->hi += r->lo < a` (`src/int128_struct_impl.h:69-72`) [GRV-080134]. Shifting `c >>= 58` then yields `carry <= (2^71 + 2^58 - 2) >> 58 = 2^13 = 8192`, so `t1 += carry` (`L260`/`L332`, with `t1 <= M` from `L188`/`L288`) stays `<= (2^58 - 1) + 2^13 < 2^59 << UINT64_MAX` (at true contractual magnitude 8, the tight carry maximum is `4096`, noted under Unverified boundaries) [GRV-080133]. Both `mul` and `sqr` implement the identical integer identity `c_high + t0_old = t0_new + 2^58 * carry` across native and struct paths [GRV-080150], preserving exact congruence modulo `p = 2^521 - 1` (`2^521 === 1 mod p`) with zero modular bias prior to canonicalization by `p521_fe_normalize` / `_var` (`field_9x58_impl.h:45-78`) [GRV-080180].
- **Column term completeness and bit-for-bit `mul_inner(a, a)` vs. `sqr_inner(a)` equivalence:** In both 64-bit `p521_fe_sqr_inner` variants (`L123-155` native, `L265-335` struct), omitting `d4`, `q0`, and `q8` is algebraically exact because each off-diagonal pair carries its weight on its smaller index (`d` for unwrapped `i < j, i + j <= 8`; `q` for wrapped `i < j, i + j >= 9`), index `4` as smaller index always wraps, index `0` never wraps, index `8` is never the smaller index, `a4 * a4` is unwrapped with weight `1` at `L329`, and `(0, 8)` is an unwrapped `2x` pair; confirmed by polynomial-expansion parsing, byte-for-byte `gen_curve.py` regeneration, 179,764 compiled `INT128`/`INT128_STRUCT` inputs (with/without UBSan), and 114 single-term mutants run against `test_core`/`test_core_verify` [GRV-080177]. In `p521_fe_mul_inner`, row `t4` (`L209-218`) sums all 9 required products (5 unwrapped `i + j = 4` plus 4 wrapped `i + j = 13` via `d_i = a_i << 1`), matching `PIN-R4-net-node` `src/crypto/p521.cpp:226` `Mul` column `c4` term-for-term [GRV-080229]. Across all valid contractual inputs (`magnitude <= 8`, where neither the 128-bit accumulator nor `q_i = a_i << 2` wraps), `p521_fe_mul_inner(r, a, a)` and `p521_fe_sqr_inner(r, a)` enter every mask/shift step with identical `c` and produce bit-for-bit identical output limbs `r[0..8]` (including the unmasked `r[1]` carry) [GRV-080135].
- **Shift-count validity, C89/inline compliance, and header-guard integrity:** All pre-shifts `a_i << 1` and `a_i << 2` in 9x58 `p521_fe_sqr_inner` (`L126-131` native, `L268-273` struct) operate on `const uint64_t` with constant shift counts `1` and `2` in `[0, 63]`, free of C11 shift undefined behavior [GRV-080178]. Across all 20 `secp256k1_u128_rshift` calls in the struct kernels (`10` in mul at `L178,188,198,208,218,228,238,248,258,260`; `10` in sqr at `L282,288,294,300,306,312,318,324,330,332`: eight `58`, one `57`, one `58` each), every count satisfies both `n < 128` and the `0 < n < 64` interior branch (`src/int128_struct_impl.h:77-91`, under `src/assumptions.h:22-27`), while native 9x58 shifts 128-bit values directly by `57`/`58 < 128` and 21x25 does not call the helper [GRV-080200]. `static SECP256K1_INLINE` on `p521_fe_sqr_inner` (`L265-335`, expanded via `src/util.h:47-57`) preserves internal linkage across C89/C99/C11 with declarations preceding statements, declares `33` `uint64_t` locals (`35` with `M`/`MTOP`, `36` with `c`), and relies on `-Wno-long-long` (enabled in `p521/Makefile:19`, `p521/ci/ci.sh:77`, `CMakeLists.txt:253`) and `-Wno-unused-function` [GRV-080168]. In `secp521r1_field_mul.h` (339 lines), `#ifndef`/`#define P521_CURVE_SECP521R1_FIELD_MUL_H` (`L2-3`) matches `#endif` (`L339`), all nested `#if`/`#else`/`#endif` blocks (`L5-337`) balance cleanly, and zero symbols escape the guard [GRV-080186].

### Edge Values, Packed66 Round-Trips, Aliasing Contracts, and Constant-Time Execution

- **Multiplicative identity `a = 1` (and `b = 1`) across all three field kernels:** Multiplicative identity holds verbatim across 9x58 native (`L89-155`), 9x58 struct (`L157-335`), and 21x25 (`L6-83`) `mul_inner`/`sqr_inner` [GRV-080153].
- **Non-canonical zero `a = p = 2^521 - 1` squaring in 9x58:** On `a = [M]*8 + [MTOP]`, 9x58 `p521_fe_sqr_inner` outputs exact `r = p` (`r[0..7] = M`, `r[8] = MTOP`, `carry_to_t1 = 15`, so `r[1] == M`, matching `mul_inner(p, p)` and normalizing to canonical `0`) [GRV-080139].
- **Boundary `a = p - 1` squaring in 9x58:** `p521_fe_sqr_inner` on `a = p - 1` outputs `[0, M + 1, M, ..., M, MTOP] = p + 1 === 1 (mod p)` (`c_wrap = 0x3fffffffffffffec`, `carry = 0x10`), where `r[1] = M + 1 = 2^58` satisfies `p521_fe_sqr`'s unnormalized `magnitude = 1` (`<= 2*M`) contract at `field_impl.h:274-276` and `field_9x58_impl.h:21-26` [GRV-080148].
- **Single-bit `a = 2^520` squaring across 9x58 and 21x25:** `a = 2^520` (`a[8] = 2^56` in 9x58; `a[20] = 2^20` in 21x25) squares to exact canonical `2^519 mod p` (`r[8] = 2^55`, `r[0..7] = 0` in 9x58 native/struct; `r[20] = 2^19` in 21x25; confirmed across 30,015 canonical boundary and random checks per variant) [GRV-080191].
- **Three-backend `roasbeef_packed66` and vector round-trips:** Compiled `-O2 -DVERIFY` C harnesses across all three widemul configurations (`USE_FORCE_WIDEMUL_INT128`, `USE_FORCE_WIDEMUL_INT128_STRUCT`, `USE_FORCE_WIDEMUL_INT64`) produce 66-byte big-endian squares bit-for-bit identical to `x^2 mod p` across `16/16` `p521_fe_vecs` (distinct and `r == a`), `49/49` canonical `roasbeef_packed66` points (plus both `x == 0` encodings), and `16/16` boundary field elements at magnitude 1 and 8, while rejecting `7/7` non-canonical `>= p` inputs in `p521_fe_set_bytes_limit` [GRV-080235].
- **Inner-kernel aliasing safety vs. `p521_fe_mul` wrapper `SECP256K1_RESTRICT` contract:** `p521_fe_sqr_inner` (`L265-335` struct, `L123-155` native) eagerly loads all 9 limbs `a[0..8]` into `const uint64_t` locals before any arithmetic and writes `r[0..8]` only at exit (`L333-334`, `L153-154`) without `restrict` qualifiers, making it sound under in-place `r == a` [GRV-080136] and all 17 partial-overlap limb deltas `-8..+8` (verified under compiled `gcc 14.2.0 -O2 -DVERIFY` ASan/UBSan on both `INT128` and `INT128_STRUCT`) [GRV-080132]. Similarly, all three `p521_fe_mul_inner` implementations (9x58 struct `L157-263`, native `L89-121`, 21x25 `L6-36`) buffer all input reads before writing `r` (`L261-262`, `L119-120`, `L33-35`), so the inner kernels tolerate `r == a`, `r == b`, and `r == a == b`; however, the `p521_fe_mul` wrapper (`field_impl.h:255-267`) and `p521_fe_impl_mul` (`field_9x58_impl.h:331-333`, `field_21x25_impl.h:254-256`) declare `b` as `SECP256K1_RESTRICT` and enforce `VERIFY_CHECK(r != b)` (`L261`) and `VERIFY_CHECK(a != b)` (`L262`), meaning only `r == a` is within the public/wrapper contract while `r == b` and `a == b` are disallowed [GRV-080201].
- **Straight-line constant-time field squaring and `u128` helpers:** `p521_fe_sqr_inner` (`L265-335`) executes straight-line code with zero branches or loops (45 `accum_mul`, 1 `accum_u64`, 10 `rshift`, 10 `to_u64`), fixed array indices `a[0..8]`/`r[0..8]`, and compile-time-constant shifts and masks (separate unwiped stack copies `t0..t8` / `t[21]` are tracked in non-member accepted findings `FND-117120` and `FND-108872`, not control-flow timing) [GRV-080137]. All four `secp256k1_u128_*` helpers (`accum_mul`, `accum_u64`, `rshift`, `to_u64`) in both `src/int128_native_impl.h:15-30` and `src/int128_struct_impl.h:62-95` are branchless on secret operands (`r->hi += r->lo < a`, with `if (n >= 64) / else if (n > 0)` in `rshift` depending only on public compile-time `n in {57, 58}`) [GRV-080138].

### 21x25 Arithmetic, Non-Canonical `p`, `mul_int(r, 0)`, and Multi-Step Magnitude Budgets

- **21x25 negation borrow-freedom and 21x25 squaring final-fold cast headroom:** In `p521_fe_impl_negate_unchecked` (`p521/src/field_21x25_impl.h:219-225`), multiplying `P521_FE_M = 2^25 - 1` (limbs `0..19`) and `P521_FE_TOPM = 2^21 - 1` (limb `20`) by `k = 2*(m + 1)` constructs exact `k * (2^521 - 1)` without `uint32_t` overflow for all `m <= 31` (`VERIFY_CHECK` cap, `k <= 64`, `c <= 0x7fffffc0 < 2^31`; raw `uint32_t` ceiling is `m <= 63`, `k <= 128`) and strictly exceeds every valid limb (`<= 2m * M_i`, or `<= M_i` if normalized), guaranteeing zero unsigned underflow or cross-limb borrow (verified algebraically, via 6,658-case `-DVERIFY` C harness + `test_verify` on 21x25 and 9x58, and 3,297-case Python differential) [GRV-080162]. In 21x25 `p521_fe_sqr_inner` (`gen_curve.py:425-430`, `secp521r1_field_mul.h:77-82`, character-for-character identical to the `mul_inner` tail), at the magnitude-8 cap (`16*M`, `16*MTOP`) `c >> 25 = 78335`, while a one-unit perturbation (`a[13] = 16*M - 1`, all other limbs at cap) attains exact `c >> 25 = 78336` (`r[0] = 0`, `r[1] = 2^25 = M + 1`); `(uint32_t)(c >> 25)` retains `15.74` bits under `2^32` and `t[1] + carry <= M + 78336 = 33,632,767` retains `7.0` bits under `2^32` and sits far below `2*M` (verified via Python and clean-room `gcc 13.3.0` ASan/UBSan C model over 20,002 squarings) [GRV-080213].
- **Non-canonical `p` handling and `mul_int_unchecked(r, 0)` zero state:** Exact `p` (`0x01 || 0xff^65` -> `n[0..7] = M, n[8] = TOPM`) is rejected by `p521_fe_set_bytes_limit` (poisoning magnitude in `VERIFY` builds), accepted as `normalized = 0` by `p521_fe_set_bytes_mod`, recognized as zero (`1`) by both `p521_fe_normalizes_to_zero` and `_var`, and reduced to canonical 66-zero-byte output by `p521_fe_normalize` (`field_9x58_impl.h:43-80, 139-157, 252-276`, matching `tests.c` boundary assertions) [GRV-080159]. Calling `p521_fe_mul_int_unchecked(r, 0)` (`field_impl.h:234-242`, `field_9x58_impl.h:316-322`, `field_21x25_impl.h:243-247`) zeroes all limbs and sets `magnitude = 0, normalized = 0`, which passes `P521_FE_VERIFY` on both backends (differing from `p521_fe_get_bounds(r, 0)` only in `normalized`), is rejected by `p521_fe_to_storage`/`p521_fe_get_bytes` `VERIFY_CHECK(a->normalized)` until normalized, matches `PIN-R4-net-node` `src/secp256k1/src/field_impl.h:310-320`, and is unreachable in-tree because all production `p521_fe_mul_int` callers pass constants in `{2, 3, 4, 8}` (`already-known`, previously covered in `GRV-078687`, `GRV-077457`, `GRV-075707`, `GRV-077493`, `GRV-077775`, `GRV-077430`) [GRV-080190].
- **Multi-step exponentiation/inversion chains and production `p521_fe_add` magnitude budgets:** `p521_fe_sqrt` (`field_impl.h:37-65`) performs `519` squarings (`a^(2^519) = a^((p+1)/4)` for `p === 3 mod 4`) and checks `r^2 == a`; because every `p521_fe_sqr`/`p521_fe_mul` resets `magnitude = 1, normalized = 0` and `p521_fe_inv`/`_var` returns `normalized = 1, magnitude <= 1`, limb carries do not compound across multi-step chains [GRV-080164]. Across every production `p521_fe_add` and `p521_fe_half` call site under `P521_GEJ_{X,Y,Z}_MAGNITUDE_MAX = 4`, worst-case magnitudes stay within the `mul`/`sqr` cap (`<= 8`: `add_var`/`add_ge_var`/`add_zinv_var` reach `5`, Brier-Joye `p521_gej_add_ge` hits exact cap `8` at `rr_alt = 2*S1`, Co-Z reaches `2`) and the `p521_fe_half` cap (`<= 16`: `r->y <= 7`), confirmed by a compiled `gcc 14.2.0 -O2 -DVERIFY` ASan/UBSan stress harness across all three widemul backends [GRV-080179].

### SafeGCD (`modinv64`) Aliasing, CT/VT Parity, and CI Verification

- **`p521_modinv64_normalize_62` local `t[9]` overlap tolerance vs. `VERIFY` postcondition re-reads:** `p521_modinv64_normalize_62` (`p521/src/modinv64_impl.h:84-134`) copies all 9 limbs of `r` into local `t[9]` (`L104`) and completes all `modinfo->modulus` reads (`L112`, `L123`; `modulus_inv62` is never read) before writing `r` (`L127-130`), so non-`VERIFY` arithmetic matches disjoint outputs across all 19 limb offsets `-9..+9` for both `P` and `n` (114,000 aliased trials + 40,000 disjoint functional trials; an in-place control without `t[9]` diverges at every overlapping offset `-8..+8`). The range precondition `-2m < r < m` (`L101-102`) excludes offsets `-8..+1` (including exact alias `r == m`) but does not exclude shifted overlaps `+2..+8` (`74-75%` satisfy the precondition), which are protected by `t[9]` instead; under `-DVERIFY`, `+2..+8` overlap causes spurious `L132-133` postcondition failures (`316/2000` for `P` at `+8`, `463/2000` for `n` at `+4`) upon re-reading the overwritten modulus. Overlap is unreachable in-tree because `normalize_62` is `static` and called only at `L527` and `L608` on automatic local `&d` against file-scope `static const` `modinfo` (`field_9x58_impl.h:401-404`, `scalar_impl.h:349-352`) [GRV-080146].
- **`p521_modinv64` CT/VT parity across edge inputs and `tests.c` wrappers:** Both `p521_modinv64` (`L527`) and `p521_modinv64_var` (`L608`) terminate through the shared `p521_modinv64_normalize_62` canonicalizer and canonical repacking (`field_9x58_impl.h:386-399`, `scalar_impl.h:368-381`), so equal residues modulo `p` or `n` produce identical canonical outputs. Clean-room Python modeling confirmed zero CT/VT/reference mismatches across 591 inputs mod `p` and 590 mod `n` (including `0, 1, 2^520, p - 1, n - 1`, and 522 distinct `k * 2^62` multiples per modulus, max 19 VT chunks; any `k * 2^62` exits VT chunk 0 in one pass with `zeros = 62, u = 2^62`), and `tests.c` compares CT against VT via inverse wrappers at six sites (`L87-91`, `L191-193`, `L232-238`, `L267-271`, `L287-291`, `L375-377`) [GRV-080205].
- **CI `-DVERIFY` coverage of `modinv64` helpers and `verify_safegcd_bound.py` invocation:** CI builds and runs `-DVERIFY` tests on the 9x58 `SECP256K1_WIDEMUL_INT128` backend (`p521/ci/ci.sh:191-216`, `.github/workflows/ci.yml:393-397,432,795-796,812`, `.github/workflows/p521-bench.yml:33-64`, `p521/Makefile:107-118,170-177`, `p521/ci/check_fuzz_exhaustive.sh:11-25`, `p521/ci/ci_win.bat:51-71`), exercising all four `#ifdef VERIFY` helpers in `modinv64_impl.h:29-82` (`abs`, `mul_62`, `mul_cmp_62`, `det_check_pow2`) indirectly via `tests.c` vectors, random loops, the high-divstep vector (`1054` half-delta / `1138` full-delta), and `p521_fe_is_square_var` (`jacobi64`) [GRV-080188]. CI runs `p521/tools/verify_safegcd_bound.py` (without `-O`, under `set -euo pipefail`) in step 2 of 7 of `p521/ci/check_repro.sh:21` via three routes (`ci.yml` `p521_checks_debian` `L963-977`, `p521-bench.yml` `linux-x86_64` gcc leg `L40-42`, and `gcp_worker.py` `p521_checks_debian` `L238-239`), while `check_repro.sh` step 4 rejects hand edits to `secp521r1.h` via regeneration and `git status` [GRV-080204].
- **Field test-coverage audit baseline (no implementation defect established):** Clean-room Python modeling confirmed exact 9x58 `p521_fe_pack_words`/`p521_fe_unpack_words` (`field_9x58_impl.h:220-242`) round-trips on single-bit boundaries `1<<57, 1<<58, 1<<64, 1<<512, 1<<520` and `p - 1` [GRV-080193], and static audits of `p521_fe_impl_normalizes_to_zero` (`field_9x58_impl.h:139-156`) [GRV-080175], CT vs. VT normalizers (`field_9x58_impl.h:41-137`, `field_21x25_impl.h:41-109`) [GRV-080185] [GRV-080243], `p521_modinv64_normalize_62` (`modinv64_impl.h:84-134`) [GRV-080194], and 21x25 `p521_fe_impl_normalize` pass-2 carry ripple (`field_21x25_impl.h:41-68`) [GRV-080246] established no arithmetic or conformance defect, narrowing each item to the concrete test-coverage gaps summarized below.

## Unverified boundaries

- **Rejected shard member (`GRV-080197`, excluded from Verified invariants):**
  - [GRV-080197] claimed that input-1 field inversion (`p521_fe_vecs[1]`) enters `p521_modinv64_divsteps_59` with `(zeta = -1, f0 = 1, g0 = 1)` and yields `zeta = -59`, `(0, 2^62, -8, 8)`. Accepted non-member finding `FND-119424` refuted this: `p521_modinv64` initializes `f = P521_MODINV64_P` whose low 62-bit limb is `(2^521 - 1) mod 2^62 = 2^62 - 1 = 0x3fffffffffffffff` (not `1`), and `p521_fe_vecs[1].a` is big-endian `1` (not little-endian), so block 0 actually enters `p521_modinv64_divsteps_59(-1, 2^62 - 1, 1)` and returns `zeta = -58`, `(-2^61, 2^61, -8, -8)` (`det = 2^65`). Across all 22 blocks of all 16 `p521_fe_vecs` and 16 `p521_sc_vecs`, `(-1, 1, 1)` is never entered, and no test invokes `p521_modinv64_divsteps_59` directly.
- **Precision corrections to secondary statements in accepted shard members:**
  - *9x58 final-fold carry (`4096` vs. `4095` / `1023`) and `c >> 57` width (`70` vs. `68` bits):* [GRV-080236] step 4 states the final-fold carry into `t1` at magnitude 8 is `<= 4095`, whereas accepted non-member `FND-122272` (and `FND-139535` citing `gen_curve.py:63-65`) showed that setting `a[0] = 16*M - 1` with all remaining limbs at the magnitude-8 cap (`16*M`, `16*MTOP`) produces final carry `4096` (`r[1] = M + 4096`, still strictly inside the magnitude-1 `2*M` cap). Similarly, [GRV-080133]'s parenthetical `<= 1023 at mag 8` and [GRV-080134]'s `68 bits` after `c >> 57` reflect an `8*M` limb model rather than the true `2 * 8 * M = 16*M` `VERIFY` bound (where row 8 reaches `127` bits, `c >> 57` reaches `70` bits `< 2^71`, and final carry reaches `4096`); their general `< 2^59` (`carry <= 2^13`) and `< 2^72` bounds for any `c < 2^128` still hold. Likewise, [GRV-080135]'s mention of `mul_inner == sqr_inner` at "max magnitude 32" holds only in unbounded-integer arithmetic because `q_i = a_i << 2` wraps `uint64_t` above magnitude 8 and the 128-bit accumulator wraps above `m_a * m_b = 68` ([GRV-080160], [GRV-080236]).
  - *`p521/fuzz/fuzz_p521.c` presence:* [GRV-080243] states `p521/fuzz/fuzz_p521.c` is absent at commit `5576d1da`; accepted non-member `FND-121357` confirmed the file exists at `5576d1da` (315 lines, 8 harnesses), though direct inspection confirms `fuzz_p521.c` does not call `p521_fe_normalize_var` (so the `64p`-only `normalize_var` differential coverage gap stands).
  - *`p521_fe_mul` call-site count and line numbers:* [GRV-080229] states there are 40 `p521_fe_mul` call sites in `group_impl.h` and `ecmult_impl.h` and cites `ecmult_impl.h:165, 215` as `r == a` calls; accepted non-member `FND-126441` confirmed 103 `p521_fe_mul` call sites exist across those two files (`81` in `group_impl.h` + `22` in `ecmult_impl.h`) and `ecmult_impl.h:165, 215` are not `p521_fe_mul` calls (while [GRV-080229]'s `t4` column completeness at `L209-218` holds).
  - *Header line-range and preprocessor-arm precision:* [GRV-080132]'s `what_was_tried` cites native `p521_fe_sqr_inner` as `L123-192` rather than `L123-155` (`L157-263` is struct `p521_fe_mul_inner`). In [GRV-080138], `secp521r1_field_mul.h:158-336` invokes `secp256k1_u128_*` helpers in the `#else /* SECP256K1_INT128_STRUCT */` arm (`L156-336`), whereas `#if defined(SECP256K1_INT128_NATIVE)` (`L88-155`) uses direct `uint128_t` operators (matching accepted non-member `FND-139257`, and [GRV-080168]'s cosmetic note that `L336` closes the `#else` block with a stale `/* SECP256K1_INT128_NATIVE */` comment).
- **SafeGCD CI enforcement and helper aliasing boundaries:**
  - `verify_safegcd_bound.py` is not run by `make check`, `ci.sh`, `check_fuzz_exhaustive.sh`, or `gcp_worker.py`'s `p521-32bit-checks` job (`L302-331`). It reads only 6 macros (`FE_BITS`, the four `MODINV{64,32}_{CT,MAX}_ITERS`, `SC_N`), checks iteration counts only as one-sided lower bounds (`CT64 >= 21`, `CT32 >= 41`, `MAX64 >= 26`, `MAX32 >= 52`, with any larger count passing), does not compare `EXPECTED_K = 1203` against header comments, and never reads 11 other macros (`LIMBS`, `P`/`N`, `INV`, `SC_NC`, `SC_HALF_N`), so coordinated edits to `gen_curve.py` and `secp521r1.h` are checked only against the four lower bounds; moreover, changing `P521_MODINV64_LIMBS` from `9` to `10` compiled silently in a stand-in initializer [GRV-080204].
  - Unlike `p521_modinv64_normalize_62`'s `t[9]` buffer, `p521_modinv64_update_de_62` (`modinv64_impl.h:398-409`) reads `modinfo->modulus.v[i]` (`L405-406`) after writing `d->v[i-1]` and `e->v[i-1]` (`L407-408`) without a local buffer, and strict-aliasing / type-based alias analysis across distinct struct types under partial overlap was not modeled [GRV-080146].
  - The four `#ifdef VERIFY` `modinv64_impl.h:29-82` helpers are never invoked directly as standalone unit tests (no negative tests of `abs(INT64_MIN)` or deliberately wrong determinants in `det_check_pow2`) [GRV-080188].
- **Field and SafeGCD unit/boundary test-coverage gaps:**
  - *Zero-detection boundaries:* `tests.c:101-112, 154-160` and `ctime_tests.c:52-57` test `p` and `64*p` (`get_bounds(32)`) directly, plus `p - 1` only after incrementing to `p`, omitting direct assertions that `p - 1` (pre-increment) and `p + 1` return `0`, as well as direct `2*p`, `3*p`, and multi-limb unnormalized `0` inputs [GRV-080175].
  - *Normalization CT/VT parity and 21x25 coincident carry-ripple:* `tests.c:154-161` is the sole direct `p521_fe_normalize` vs. `_var` differential check (`b32 = 64p`, compared via semantic `p521_fe_equal`, not raw limbs), omitting parity checks on `0, 1, p - 1, p, 2^521, 2p`, and independent max-magnitude patterns [GRV-080185] [GRV-080243]. In 21x25 `p521_fe_impl_normalize` (`field_21x25_impl.h:41-68`), `get_bounds` (`b8, b16, b32`) triggers a full pass-2 ripple only via `t[20] == P521_FE_TOPM` (`L56`, with `t[20] >> 21 == 0`), while byte-boundary tests trigger `t[20] >> 21 == 1` without all lower limbs saturated at `P521_FE_M`; no deterministic test constructs the coincident state (`t[20] >> 21 == 1` and `t[0..19] == P521_FE_M`) [GRV-080246].
  - *Word pack/unpack, `normalize_62`, and `modinv64` CT/VT edges:* `tests.c` lacks deterministic single-bit `pack_words`/`unpack_words` sweeps at bits `57, 58, 64, 512, 520` and a `p - 1` `to_storage`/`get_bytes` round-trip (covering them only statistically across `4 * g_count = 256` random storage iterations) [GRV-080193]; `p521_modinv64_normalize_62` is `static` with no direct unit matrix over sign/interval quadrants or noncanonical signed62 limbs [GRV-080194]; and `tests.c` compares `p521_modinv64` vs. `_var` via semantic equality (never direct signed62 limb arrays or VT byte serialization), omits `2^520` from field vectors and dedicated `k * 2^62` field inputs, and `ctime_tests.c` runs Valgrind only on CT inversion with no VT comparison [GRV-080205].
- **Compilation, compiler-codegen, and release-mode boundaries:**
  - Thirty-one shard members performed no C compilation; compiler diagnostics, register/stack-spill codegen for `p521_fe_sqr_inner` (`33`/`35`/`36` locals) [GRV-080168], and `p521_fe_sqr_inner` on `a = 2^520` at unnormalized magnitude-8 caps [GRV-080191] were not compiled/executed in those records. Outside `-DVERIFY`, all `P521_FE_VERIFY` magnitude checks and `p521_fe_mul` `r != b` / `a != b` assertions compile out while `SECP256K1_RESTRICT` expands to `restrict` (`src/util.h:201-213`), making caller-side magnitude and aliasing discipline essential in release builds [GRV-080201].
