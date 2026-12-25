---
id: "DIG-core-protocol-0275"
type: "web-digest"
title: "libsecp521r1 field/SafeGCD/ecmult/packed66 and SHRINCS R4 FORS/H_grind/vectors: 1 finding, 39 null results"
summary: "Digest of 40 core-protocol records at R4: 1 maintainer-decision informational finding (FND-201317, -DVERIFY compressed-serialize coverage), 36 accepted graveyard records (31 on libsecp521r1 at 5576d1da; 5 on SHRINCS R4 at aba7b302) and 3 rejected libsecp521r1 records."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents:
    - tool: "claude-code"
      model: "claude-opus-5-6"
      role: "auditor"
    - tool: "codex"
      model: "gpt-6.3-astra"
      role: "auditor"
  guardrail_encountered: false
license: "MIT"
task: "TASK-957195"
lease: "LSE-237600"
baseline: "R4"
created: "2026-12-23T16:51:00Z"
updated: "2026-12-23T19:27:12Z"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-fors-sign"
  - "COD-bip-impl-h-grind"
  - "COD-bip-impl-meta-stateless-wots-tw"
  - "COD-bip-vectors-signatures"
  - "SPC-fors"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
themes:
  - "libsecp521r1-field-normalization-and-scrubbing"
  - "libsecp521r1-safegcd-modinv32-and-modinv64"
  - "libsecp521r1-scalar-group-ecmult-and-storage"
  - "libsecp521r1-packed66-keypair-hd-and-callbacks"
  - "shrincs-r4-fors-wots-h-grind-and-vectors"
links:
  - type: "about"
    target: "COD-bip-impl-fors-sign"
  - type: "about"
    target: "COD-bip-impl-h-grind"
  - type: "about"
    target: "COD-bip-impl-meta-stateless-wots-tw"
  - type: "about"
    target: "COD-bip-vectors-signatures"
  - type: "about"
    target: "SPC-fors"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
cross_stratum_refs: []
follow_ups: []
inputs_merkle_root: "0bd206368775f53fbf7eb3ee58552b5e8154c6d5564e918517d776527ef9cf7d"
records:
  - id: "FND-201317"
    sha256: "cbde789396291c80c936700d1239c3ca75ca8ee94d9c55119b38660c63b2c793"
    state: "maintainer-decision"
    severity: "informational"
  - id: "GRV-074507"
    sha256: "3b3985ef658334b66dd3d29fb798c1ccbd243eb4b53efd38129b9e745d3aa388"
    state: "accepted"
  - id: "GRV-074513"
    sha256: "746c440733e3c505beff3ca8fc54ca71751e86f981c0123d5942fde0b3a52152"
    state: "accepted"
  - id: "GRV-074522"
    sha256: "c258210977a47912af8d3c8bbd09bfb9992ca514e2405dce897a1d1054855c66"
    state: "accepted"
  - id: "GRV-074525"
    sha256: "9d9890af30554ce7e21e03f0106cc6102bb882cdca4fc931f8624ef681d65e01"
    state: "accepted"
  - id: "GRV-074533"
    sha256: "f481d7948fd817486d3b5c99bfe73b3cffb46a1fb7d3df04951b040e16865011"
    state: "accepted"
  - id: "GRV-074543"
    sha256: "301b22de98727d93d7d4b7c5ce2dc53853e8065f2b08e9ad3eb5beec3be1dd99"
    state: "accepted"
  - id: "GRV-074544"
    sha256: "e727365e05ff6641c9f701edf87f30c250184ac0fa8637cc47e5fb7b25fcd777"
    state: "accepted"
  - id: "GRV-130015"
    sha256: "abe353a056b1f024087e0f516822c4f1497b82594a2a039ddcc0e013f52d506d"
    state: "accepted"
  - id: "GRV-130050"
    sha256: "e0143131577336b14020712f127d2ee4c56b64585a6587d3546cee34d6e8e981"
    state: "accepted"
  - id: "GRV-130122"
    sha256: "1f7d183894a602ec823d5bb866cf27239582e69290c5fc6044920c5ecd519793"
    state: "accepted"
  - id: "GRV-130131"
    sha256: "cd3091ba6ae6c34b29f9a2ce1759b4d9f2ef7433b82e1acd60fc645d6565cbdc"
    state: "accepted"
  - id: "GRV-130146"
    sha256: "fe463f049d16c5eb270cf57a3a92786946b9ed8f80d897c4d3d0fa1b294bcdb2"
    state: "accepted"
  - id: "GRV-130155"
    sha256: "f7e1c3fda0194aa2d342fe7e7934f5d28bebdaebf401fc284d045c0b3a2371aa"
    state: "accepted"
  - id: "GRV-130192"
    sha256: "cff9b2a31f84a96f47888fe2ce17e8ecba0439d4a57080a5ec4a4cf42714e1e6"
    state: "accepted"
  - id: "GRV-130223"
    sha256: "c80872446242c2abb58c8bd1a83f71e26b1ab4aecc4c1be8db5f2c70528b84b3"
    state: "accepted"
  - id: "GRV-130665"
    sha256: "56aa9e6043f01d0c797d0c8e3a52eb8015f3d41a5888338dade9b2f506bc383e"
    state: "accepted"
  - id: "GRV-130700"
    sha256: "65deb10fa0fdae5f101804a942e30358f9b839be50e8b6a45125d2dc63f034ec"
    state: "accepted"
  - id: "GRV-130707"
    sha256: "9a008ea706bfcb7e7965e4777a23bb6eac78519884a46960b70da4489633be8a"
    state: "accepted"
  - id: "GRV-130720"
    sha256: "18792f2f5e2a4788f61279d1419dadb43efded48db0b2293cc2209b802449e21"
    state: "accepted"
  - id: "GRV-130721"
    sha256: "7467ed19197ea07702e7b6b35d76a42075ba0a3a50f42c933a04f371196a5a28"
    state: "accepted"
  - id: "GRV-130727"
    sha256: "b659c3e0823e5f1f102078600d0b37ec902b8f1d12ce3ce212209218789b26b3"
    state: "accepted"
  - id: "GRV-130728"
    sha256: "e28efe8da9eeb029b99ff156dc66429f81cbb272165505ec9ae7bcf4dca1e9e7"
    state: "accepted"
  - id: "GRV-130736"
    sha256: "9a8e5aee53d9554f53842cb8dd86d4bc5776626caf01ac842660739857c724ee"
    state: "accepted"
  - id: "GRV-130795"
    sha256: "9adc3a5584620704361b6f18786b7836193fe0d2c09841712ac1b6c61b29f858"
    state: "rejected"
  - id: "GRV-130802"
    sha256: "5f160ed12394bbc9206d3904efc4fffd492118d496b1cf01565c7b672eaaa659"
    state: "accepted"
  - id: "GRV-130807"
    sha256: "fdab8f31418979db75c4212536acd93922cdaf404a81df8c6f12e0b0bfe393b2"
    state: "accepted"
  - id: "GRV-130816"
    sha256: "eee8fb09206ace267a951e086b8b9278cd3132645b9b564d038afa393f856670"
    state: "accepted"
  - id: "GRV-130818"
    sha256: "8faf207fd75b8f559cd5217689ebfbc542be747ac0ba45e9dba572c08e3a4ceb"
    state: "accepted"
  - id: "GRV-130824"
    sha256: "c312eaeca9abbef5ab2ca3d9d7a27c0ab4fe39d69d3bdc6c39123ac0ca2065ad"
    state: "accepted"
  - id: "GRV-130839"
    sha256: "c03882fe03f0a51b6ebfd6152ce376559372620760a6346cc775b7e1a9902e30"
    state: "accepted"
  - id: "GRV-130854"
    sha256: "98e3f4bd37a3b662e4affde1801222c84df5d00bb52ef86a76a3d26f14f21c93"
    state: "accepted"
  - id: "GRV-130855"
    sha256: "5860f8e54bc8f1ca7bb71832223f16d035a9565d78ac0d25fcf35f035412a624"
    state: "rejected"
  - id: "GRV-130856"
    sha256: "865cbb408559350967416e11a37c60940d77401057ec9480628ab23d7a846b1c"
    state: "accepted"
  - id: "GRV-130857"
    sha256: "02d05a335b461ff3681487c5a84dddfb399b7122e8202ae8a84b3f725fa05dd2"
    state: "rejected"
  - id: "GRV-130903"
    sha256: "83e04b8415c3065693c68d1ad6e372d6d5b682aaeb351a75bf8c2d66672d6719"
    state: "accepted"
  - id: "GRV-130942"
    sha256: "8fa943ab3281eaef8fc133c743cdfe1c59932176c7f18271c3ab10925ec029a1"
    state: "accepted"
  - id: "GRV-130946"
    sha256: "bde8ec762a9fe48da4c8b0b063d52e92a386b1b42f5cd24d744b6232d8cc4296"
    state: "accepted"
  - id: "GRV-130947"
    sha256: "4eca9a561d7112762b77e0d7192ae0ebce21bfb68964288a385fe5029b835a76"
    state: "accepted"
  - id: "GRV-131023"
    sha256: "28d40d020ae1ecc67474f23800967ae2c9a03cff08c4ad59e849d0b05529c22d"
    state: "accepted"
---

# Digest `DIG-core-protocol-0275` (`core-protocol`, R4)

## Scope

This digest synthesizes 40 merged `core-protocol` records at baseline `R4` committed under `inputs_merkle_root` `0bd206368775f53fbf7eb3ee58552b5e8154c6d5564e918517d776527ef9cf7d`:

- **1 maintainer-decision informational finding** on `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`): `[FND-201317]` (contested `-DVERIFY` test-coverage gap for compressed public-key serialization).
- **31 accepted graveyard records** on `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`), covering field arithmetic, normalization, magnitude contracts, and memory scrubbing (`GRV-130192`, `GRV-130707`, `GRV-130721`, `GRV-130727`, `GRV-130807`, `GRV-130816`, `GRV-130856`, `GRV-130946`, `GRV-130947`, `GRV-131023`); SafeGCD modular inversion and variable-time inverse callers (`GRV-130223`, `GRV-130700`, `GRV-130720`, `GRV-130728`, `GRV-130839`, `GRV-130903`); scalar, group, comb/wNAF `ecmult`, and storage conversion invariants (`GRV-074507`, `GRV-074513`, `GRV-074522`, `GRV-074525`, `GRV-074533`, `GRV-074543`, `GRV-074544`, `GRV-130131`, `GRV-130854`); and packed66 alignment, HD `xpriv` tainting, and keypair/seckey tweak-add (`GRV-130665`, `GRV-130736`, `GRV-130802`, `GRV-130818`, `GRV-130824`, `GRV-130942`).
- **3 rejected graveyard records** on `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`): `[GRV-130795]`, `[GRV-130855]`, and `[GRV-130857]`. Their live assigned state is `rejected` (evidence group `disputed`, basis `designation`); their claims are not restated as verified invariants and their open boundaries are listed below.
- **5 accepted graveyard records** on SHRINCS `R4` (`SHRINCS/shrincs-bip` at `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`, `PIN-R4-bip-impl` / `PIN-R4-bip-vectors`, and `SHRINCS/bips` at `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, `PIN-R4-bip`), covering FORS sibling indexing and path ordering (`GRV-130015`, `GRV-130122`), `encode_checksum` base-`w` digit width (`GRV-130050`), `H_grind` 16-byte truncation (`GRV-130155`), and balanced-tree depth-64 test-vector coverage (`GRV-130146`).

All 40 records evaluate the same pinned revisions (`5576d1da` for `libsecp521r1`, `aba7b302` / `7bfbd444` for SHRINCS `R4`). Only 3 records (`GRV-130665` for build/execution only, `GRV-130728`, `GRV-131023`) compiled and executed pinned C code from `libsecp521r1`, and 2 additional records (`GRV-130707`, `GRV-130946`) compiled standalone C snippets outside the library; the remaining 35 records relied exclusively on static source inspection, hand derivations, and/or independent Python models.

## Confirmed discrepancies

- **Contested `-DVERIFY` test-coverage gap for `SECP521R1_EC_COMPRESSED` serialization (`[FND-201317]`, state `maintainer-decision`, `informational`, split 3 `valid` / 1 `invalid` / 1 `trivial`):** In `rbitcoin-org/libsecp521r1` at `5576d1da`, `p521_fe_is_odd` (`p521/src/field_impl.h:151-156`) and `p521_fe_get_bytes` (`field_impl.h:189-194`) both assert `VERIFY_CHECK(a->normalized)` under `-DVERIFY`, and the `SECP521R1_EC_COMPRESSED` branch of `p521_eckey_pubkey_serialize` (`p521/src/eckey_impl.h:82-104`) reads `y` parity at line 93 and writes `x` bytes at line 94. The pinned code correctly calls `p521_fe_normalize_var` on both coordinates at lines 86–87. Within the `_verify` targets of `p521/Makefile` (`tests.c`, `test_verify.c:852-875` with `PACKED` at L855 and `UNCOMPRESSED` at L865, and `tests_exhaustive.c:300-305`) and the autotools `Makefile.am` `-DVERIFY` rules, compressed mode is not called; the only compressed callers (`test_link.c:129` and `fuzz_p521.c:81`) build without `-DVERIFY` in `p521/Makefile` (`REV-035987` `valid`, `REV-035997` `valid`, and `REV-036070` `valid`, which merged to `upstream/main` after the `TASK-957195` snapshot). However, the finding is contested in review: `REV-036004` (`invalid`, static inspection only without observing CI execution or confirming the matrix entry is enabled) notes that `ci.yml:397` (`CPPFLAGS='-DVERIFY'`) is configured to run `p521/ci/ci.sh`, which propagates `CPPFLAGS` via `P521_ALL_CFLAGS` (L27, L101) to both the library (L122) and `test_link` (L166–168), which would exercise `test_link.c:129` under `-DVERIFY`; and `REV-036074` (`trivial`) notes that packed `VERIFY` runs the same assertions and public-path coordinates already arrive with `normalized = 1`, so dropping L86–87 would not fire those assertions on that path.

## Verified invariants

### `libsecp521r1` field arithmetic, normalization, magnitude contracts, and memory scrubbing

- **Separate top-limb `p`-equality checks across both backends (`[GRV-130192]`):** Static audit of `p521/src/field_9x58_impl.h` and `p521/src/field_21x25_impl.h` confirms every helper that decides whether limbs equal `p = 2^521 - 1` (`VERIFY` check, `normalize`, `normalize_var`, `normalizes_to_zero`, `normalizes_to_zero_var`, `set_bytes_limit`) tests all lower limbs against `P521_FE_M` and the narrower top limb separately against `P521_FE_TOPM` (57 bits in `9x58`, 21 bits in `21x25`); fold-only helpers (`normalize_weak`, `mul`/`sqr`, `unpack`, `from_storage`, `from_signed30`, `set_bytes_mod`, `half`) mask or fold at the top-limb width without making an equality decision, and `9x58` `from_signed62` (L398) safely omits top-limb masking because `modinv64` `normalize_62` (`modinv64_impl.h:88-133`) outputs values in `[0, p)` with `v[8] < 2^25`.
- **Branchless `2^521 - 1` wrap in `p521_fe_impl_normalize` (`[GRV-130947]`):** Static reading of `field_21x25_impl.h:41-68` and `field_9x58_impl.h:43-75` confirms that after folding top-limb overflow into limb 0 and running the first carry pass while ANDing lower limbs (`0..19` or `0..7`) into `m`, the flag `x = (t_top >> top_bits) | (t_top == P521_FE_TOPM && m == P521_FE_M)` is computed without branching and added in a second carry pass so `2^521 - 1` carries through every limb and masks to `0`.
- **64-bit accumulator headroom in `21x25` multiplication and squaring (`[GRV-130807]`):** Under the documented `VERIFY` input bound `magnitude <= 8` (`field_impl.h:259-260, 272`; limb `<= 16 * (2^25 - 1) < 2^29`), an independent Python column-sum model of `p521/src/curves/secp521r1_field_mul.h:5-70` (treating the top limb like lower limbs as an upper bound) bounds the worst-case `lo`/`hi` accumulator across all 21 columns at `2^62.39 < 2^64` (remaining below `2^64` through magnitude 13 and first exceeding `2^64` at magnitude 14); squaring produces identical column sums with single doubled products `< 2^59`.
- **Complete initialization of local `na` in `p521_fe_equal` (`[GRV-130707]`):** Static inspection plus a Python write-set model and a standalone C `sizeof`/offset snippet (assuming a 4-byte `int`) across all four backend-by-`VERIFY` configurations (72, 80, 84, and 92 bytes, each with zero tail padding) confirm that `p521_fe_equal` (`field_impl.h:25-35`) calls `p521_fe_negate(&na, a, 1)` before any read of `na`, assigning every limb (`n[0..8]` or `n[0..20]`) and under `VERIFY` setting `magnitude = 2` and `normalized = 0` (`field_impl.h:196-205`) before `p521_fe_add` and `p521_fe_normalizes_to_zero` read only those members, with no whole-struct copy or comparison.
- **Magnitude preconditions for `p521_fe_equal(&t1, a)` inside `p521_fe_sqrt` (`[GRV-130721]`):** Static inspection of `field_impl.h:25-35, 45-55` confirms that `t1` comes from `p521_fe_sqr` (magnitude `1 <= 1`) and `a` is asserted `<= 8` (`<= 30`) at L47, keeping the internal `negate(t1) + a` sum at magnitude `<= 10`; argument order `equal(&t1, a)` is load-bearing because reversing it would violate the `<= 1` bound on the first argument for `a` of magnitude `> 1`.
- **Upper-bound semantics of `magnitude` across field wrappers (`[GRV-130727]`):** Exhaustive static search across `field.h`, `field_impl.h`, `field_9x58_impl.h`, and `field_21x25_impl.h` confirms no conflict between `normalize` stamping `magnitude = 1` unconditionally (`field_impl.h:90-91`) and `set_int` stamping `(a != 0)` (L128): every magnitude comparison is an upper/lower bound (six forms: `> 0` twice as inversion propagation at L310/L321, `<= 32` twice, `>= 0`, `> r`, `<= m`, `<= 1`) with zero equality tests against `0` (confirming `GRV-101409`).
- **Range bounds and caller checks on `p521_fe_set_bytes_limit` (`[GRV-130856]`, `[GRV-130816]`):** Static inspection confirms there is no `p521_fe_set_b66` symbol; `p521_fe_set_bytes_limit` (`field_impl.h:175-187`) rejects every value `>= 2^521` and `p = 2^521 - 1` in both backends, leaves unpacked limbs in `r` while setting `magnitude = -1` under `VERIFY`, and every non-test caller checks its return value `[GRV-130856]`. Every non-test caller in the pinned tree parses public data (public keys, public nonces, declassified signer key in `secnonce`, signature `r`, saved points, Silent Payments labels and prevout sums)—never secret scalars—and any valid canonical encoding has `a[0] in {0, 1}` so `(a[0] >> 1) != 0` is uniformly false `[GRV-130816]`.
- **Dead-store-elimination barrier in `p521_fe_clear` and `p521_scalar_clear` (`[GRV-130946]`):** Static inspection of `field_impl.h:21-23`, `scalar_impl.h:151-153`, and `src/util.h:238-276` confirms both clear helpers route through `secp256k1_memclear_explicit` -> `secp256k1_memzero_explicit` (`SecureZeroMemory` on MSVC, `memset` + `__asm__ __volatile__("" : : "r"(ptr) : "memory")` on GCC/Clang, or volatile function pointer otherwise); a standalone sandboxed `gcc -O2/-O3` compile confirms zeroing stores survive with the barrier and are eliminated with naive `memset`.
- **No stack-slot secret limb residue in compiled `21x25` `negate`/`sub`/`sub2` (`[GRV-131023]`):** Sandboxed x86-64 builds of pinned `p521_fe_impl_negate_unchecked`, `sub_unchecked`, and `sub2_unchecked` (`field_21x25_impl.h:219-241`, `m = 1`) with `-DUSE_FORCE_WIDEMUL_INT64` under GCC 16.2.1 and Clang 23.1.5 at `-O2` and `-O3` produced 0 hits across an 8 KB stack scan in all 12 compiler-by-function cells (no-call control: 0 hits; positive volatile-spill control: 19–20 hits), and assembly inspection showed no push/pop/frame-pointer use; GCC's only red-zone stack store holds the public constant `0x07fffffc` (`4 * P521_FE_M`).

### `libsecp521r1` SafeGCD modular inversion (`modinv32` / `modinv64`) and `p521_fe_inv_var`

- **Constant-time `modinv64` iteration count (`[GRV-130223]`):** Static inspection of `p521/src/curves/secp521r1.h:52-56` and `p521/src/modinv64_impl.h:501-516` confirms `P521_MODINV64_CT_ITERS` is defined as `22` (running `22 * 59 = 1298` divsteps), exceeding both the commented `1203` bound and the half-delta formula `(45907 * 521 + 26313) // 19929 = 1201` for 521-bit moduli (confirming `GRV-119471`, `GRV-085171`, `GRV-106375`).
- **Sign-mask operand shrinking in `update_de_62` and `update_de_30` (`[GRV-130839]`):** Hand derivation over `modinv64_impl.h:356-418` (and its 32-bit twin `modinv32_impl.h:303`) confirms that `sd`/`se` add `modulus` to negative `d`/`e`, shrinking `(-2*modulus, modulus)` to `(-modulus, modulus)` (`|D|, |E| < modulus`); combined with `|u| + |v| <= 2^62` and `c in [0, 2^62)`, `d' = (u*D + v*E - modulus*c) / 2^62` stays in `(-2*modulus, modulus)` for all four sign combinations (whereas omitting the masks would allow `d' in (-3*modulus, 2*modulus)`).
- **`md`/`me` signed 32-bit underflow margin in `p521_modinv32_update_de_30` (`[GRV-130700]`):** Hand derivation on `modinv32_impl.h:280-336` confirms that under the divsteps sum condition `|u| + |v| <= 2^30` and `|q| + |r| <= 2^30` (asserted under `VERIFY` at L298–299), `md` and `me` start in `[-2^30, 2^30]` and subtracting `[0, 2^30 - 1]` at L311–312 lands in `[-2^31 + 1, 2^30]`, avoiding `INT32_MIN` (`-2^31`) by exactly 1 unit while keeping the downstream `int64` accumulators (L322–323) below `2^62`.
- **Arithmetic right-shift assumption and top-limb sign equivalence in `modinv32` (`[GRV-130720]`):** Static inspection of `modinv32_impl.h:288-336` confirms lower limbs are masked to `[0, 2^30)` (L324–325) so the signed top limb's sign equals the multi-limb integer's sign, and `sd`/`se` (`v[LIMBS - 1] >> 31` at L301–302) produce `0` or `-1` provided the compiler implements signed right shift arithmetically (GCC, Clang, MSVC).
- **Exact zero detection in `p521_modinv32_var` early-exit loop (`[GRV-130728]`):** Z3 576-bit BitVec SMT proofs across `len in 1..18` (under the post-`update_fg_30_var` lower-limb invariant `g.v[0..len-2] in [0, 2^30 - 1]`, whose necessity is demonstrated by a matched negative control removing that bound) plus dual-build (`-DVERIFY` and production) ASan+UBSan C execution of pinned `modinv32_impl.h:338-365, 439-494` (290 synthetic boundary-value checks plus 7,198 full inversions mod `p` and `n`, 259,681 iterations, 30,545 non-terminal `g.v[0] == 0` steps, 14,827 with negative top limbs, 3,049 post-shrink) confirm the L461–465 bitwise-OR loop breaks if and only if `G == 0`, unaffected by negative/shrink-folded top limbs or stale `-1` limbs at `j >= len`.
- **Benign bits 30–31 after shrink-fold in `p521_modinv32_var` (`[GRV-130903]`):** Static analysis of `modinv32_impl.h:185-224, 444-480` confirms that shrinking from `len = 2` to `1` can fold `fn = -1` into bits 30–31 of `v[0]` (L473–474), but `p521_modinv32_divsteps_30_var` only consults bits `< i` (`i <= 30`, masking via `g | (UINT32_MAX << i)` at L192 and `min(i, 8)` bits of `w` at L213–214), so bits 30–31 never affect the returned `(u, v, q, r)` transition matrix.
### `libsecp521r1` scalar, group, comb/wNAF `ecmult`, and storage invariants

- **Volatile-masked comb sign selection at `ecmult_gen_impl.h:92` (`[GRV-074507]`):** Static inspection across `ecmult_gen_impl.h:61-112`, `field.h:49-78`, `field_impl.h:279-288`, `field_9x58_impl.h:339-349`, and `field_21x25_impl.h:262-272` confirms `p521_fe_cmov(&add.y, &neg, (int)sign)` uses `volatile int vflag` and full-limb bitwise AND/OR blending with uniform memory accesses and no sign branches in both backends (`VERIFY` wrapper branches only on public metadata).
- **Projective equivalence and magnitude bounds of `p521_gej_rescale` (`[GRV-074544]`):** Static inspection of `ecmult_gen_impl.h:86-173` and `group_impl.h:390-400, 812-825` confirms `p521_ecmult_gen_blind` guarantees nonzero `proj_blind` at magnitude 1 (`1` when `seed32 == NULL`, or `set_bytes_mod` + `cmov` to `p521_fe_one` on zero), and `p521_gej_rescale` preserves `(X/Z^2, Y/Z^3)` with all `mul`/`sqr` inputs `<= 2` (limit 8) and output magnitudes `(1, 1, 1)`.
- **wNAF top-limb read clamp and short-window caller bounds (`[GRV-074513]`, `[GRV-074543]`):** Static inspection of `ecmult_impl.h:131-169` and `scalar_impl.h:155-174` confirms `now = min(w, len - bit)` keeps `offset + count <= 522` (full) or `265` (half), `p521_scalar_get_bits_limb32` never indexes past `d[8]`, and bits above 520 in `d[8]` are canonical zero `[GRV-074513]`. Short-window calls (`len = 265 < 522`) read only bits below `len` and skip high-scalar negation (gated on `len >= 522`), which is sound because all half-length callers pass half-gcd coefficients `< 2^261` or split halves `< 2^261` (low) / `< 2^260` (high) for inputs `< n` `[GRV-074543]`.
- **Canonical-coordinate gating around `p521_ge_impl_is_valid_var` (`[GRV-074522]`):** Static inspection plus Python quadratic-residue arithmetic confirms that while the isolated `p521_ge_impl_is_valid_var` predicate (`group_impl.h:343-354`) checks `y^2 == x^3 - 3x + b` mod `p` and would accept an internal unnormalized `(p, y0)` with `y0^2 = b`, every parse path gates input through `p521_fe_set_bytes_limit` (rejecting `x = p`), and every serializer normalizes `p -> 0` before emitting bytes (`p521_eckey_pubkey_serialize_packed` produces the 66-byte packed encoding fed to SHAKE256 in `p521_schnorr_challenge` and nonce derivation, while `p521_eckey_pubkey_serialize` and `p521_ge_to_bytes` emit SEC1 or two-coordinate `BE66(x) || BE66(y)` encodings), so no distinct non-canonical 66-byte image reaches SHAKE256 or SHA-512 hashing.
- **Unnormalized `r->x` postcondition of `p521_ge_impl_set_gej_var` (`[GRV-074525]`):** Static inspection of `group_impl.h:131-150, 865-873` and `field_impl.h:25-35, 190-194, 256-267` confirms `p521_ge_impl_set_gej_var` computes `r->x` via `p521_fe_mul` (leaving `magnitude = 1`, `normalized = 0`), so callers must invoke `p521_fe_normalize_var` (or `p521_fe_normalize`) before `p521_fe_get_bytes` (asserted under `VERIFY`) or 66-byte comparison, whereas `p521_fe_equal` reduces internally.
- **Bounded loop-local state in `p521_sc_csub_n` (`[GRV-074533]`):** Static trace of `scalar_impl.h:90-102` and all four callers (`set_b66_wide`, `scalar_add`, `scalar_cadd_bit`, `scalar_mul`) confirms `p521_sc_csub_n` allocates no `diff[9]` array—only a single loop-local `uint64_t diff` overwritten each limb and one `borrow` word (leaving at most the ~10-bit top-limb diff and `1 - cond`), while callers explicitly scrub their full secret arrays (`w`, `t`, `prod`/`h0`/`m1`/`h1`/`m2`).
- **Storage-conversion snapshot safety and blinding isolation (`[GRV-130131]`, `[GRV-130854]`):** Static inspection of `group_impl.h:835-846` confirms `p521_ge_impl_to_storage` copies `a->x` and `a->y` into locals before its first write to `r`, reads `a->infinity` only in `VERIFY_CHECK`/`P521_GE_VERIFY` before writes, and has no pinned non-test caller passing overlapping `r` and `a` `[GRV-130131]`. Moreover, `p521_ecmult_gen_blind` (`ecmult_gen_impl.h:118-160`) never converts `scalar_offset`, `ge_offset`, or `proj_blind` to storage form, and all table-builder conversions normalize both coordinates via `p521_ge_impl_to_storage` before `p521_fe_to_storage` `[GRV-130854]`.

### `libsecp521r1` packed66 alignment, HD `xpriv` tainting, and keypair/seckey tweaks

- **Byte-wise packed66 secret and tweak decoding (`[GRV-130665]`):** Static inspection of `scalar_impl.h:176-233`, `src/util.h:428-449`, `modules/extrakeys/main_impl.h`, and `p521_impl.h:659-708`, plus a grep for wider-integer pointer casts, confirms `keypair->data[0..65]` and caller `tweak66`/`seckey66` buffers are decoded strictly byte-wise or via `memcpy` with no wider-pointer casts or alignment UB; a compiled aarch64 harness (`clang -fsanitize=undefined -fsanitize-trap=undefined`) exercising byte-buffer entry points at offsets `0..7` established only that the code builds and runs, because its deliberate misaligned-load positive control also failed to trap and therefore provides no independent dynamic evidence on alignment UB.
- **Branchless scalar-byte validation in release builds across all five HD `xpriv` entry points (`[GRV-130736]`):** Static inspection of `modules/hd/main_impl.h:81-93, 108-209, 257-326` and `scalar_impl.h:73-102, 176-233, 486-494, 555-566`, plus a Python step-count model over boundary values and 20,000 random 66-byte inputs, confirms that in release builds (whereas `VERIFY`-only `VERIFY_CHECK`s at `scalar_impl.h:95, 147, 202, 559` branch on secret-derived values), when header bytes `0..15` and chaincode `16..79` are defined and only scalar bytes `80..145` are tainted, `p521_hd_validate_xpriv` executes fixed-step masked arithmetic (`p521_scalar_set_b66_seckey` through `cmov`) and all five `xpriv` entry points declassify the 1-bit `ok` result before branching (header-byte branching is separately tracked in `FND-107982`).
- **Keypair and secret-key tweak-add declassification, scrubbing, refusal collapse, and constant-time reduction (`[GRV-130802]`, `[GRV-130818]`, `[GRV-130824]`, `[GRV-130942]`):** In `secp521r1_keypair_tweak_add` (`modules/extrakeys/main_impl.h:82-127`), branching on declassified `ret` in the unbuilt-context `else` branch reveals only the 1-bit public success/failure result (`tweak >= n` or `sk + tweak == 0 mod n`), matching the built-context declassification at L111 `[GRV-130802]`; on the L94–98 `ret == 0` early return, L93 already zeroes the 198-byte `*keypair`, `keypair_load` clears `sk` on both failure paths (L25, L33), L95 clears `sk` again, L96 memclears public `pk`, and `pub` (L85) is never written `[GRV-130818]`. In `secp521r1_ec_seckey_tweak_add` (`p521_impl.h:669-682`) and `secp521r1_ec_seckey_tweak_add_helper` (L659–667), collapsing all three refusal reasons into `0` is deliberate and deterministic zeroing of `seckey66` on failure is stricter than `secp256k1`'s documented "unspecified value" contract; `secp521r1_keypair_tweak_add` is the sole in-library caller of the secret-key chain (calling the helper at L99, while HD, MuSig, and Silent Payments use pubkey or inlined scalar primitives), and callers can pre-check secret/tweak range via `secp521r1_ec_seckey_verify` and check for a vanishing sum by comparing the tweak with `n - seckey` `[GRV-130824]`. The underlying scalar sum of two reduced scalars `< n` fits in nine 64-bit words (`< 2n < 2^522 < 2^576`) with no carry out, reduced branchlessly via full borrow-chain `p521_sc_gte_n` and volatile-masked `p521_sc_csub_n` with bitwise `&` combining the tweak overflow flag `[GRV-130942]`.

### SHRINCS `R4` FORS sibling indexing, WOTS+TW `encode_checksum`, `H_grind`, and test vectors

- **FORS sibling side, same-tree confinement, and signer/verifier path alignment (`[GRV-130015]`, `[GRV-130122]`):** Static inspection of `impl/shrincs.py:63-96, 104-105, 1406-1553` and `bip-XXXX.md:1885-1900, 2674-2755`, plus independent Python verification of sibling index and same-tree confinement over all `10 * 8,192 * 13 = 1,064,960` `(tree, leaf, height)` triples (with the side rule established by reading `impl/shrincs.py:1547`) `[GRV-130015]` and a height-5 toy model (`c2637.py`) recovering the root for 32/32 leaves in signer order vs. 0/32 reversed `[GRV-130122]`, confirms `fors_sign` sets `auth_path[j] = fors_node((tree_index >> j) ^ 1, j)` so siblings stay within tree `i` at all heights `0..12`, side selection follows bit `j` (leaf `0` right siblings, leaf `8191` left siblings), and `fors_pubkey_from_sig` consumes `auth_path[j]` in the identical order (confirming `GRV-097387`, `GRV-090777`, `GRV-114279`, `GRV-005248`, `GRV-005178`).
- **Fixed `count2` base-`w` digit list in `encode_checksum` (`[GRV-130050]`):** Static inspection of `impl/meta/stateless_params.py:11-17, 37-78, 144-161` plus an independent Python script over chain widths 1–16 bits confirms `encode_checksum(checksum, w, count2)` always returns a fixed-length list of `count2` base-`w` digits MSB-first (not minimal byte width): at `w = 16, count2 = 3`, `255 -> [0, 15, 15]`, `256 -> [1, 0, 0]`, `480 -> [1, 14, 0]`, round-tripping losslessly over `0..4095` with first truncation at `4096 -> [0, 0, 0]` (confirming `GRV-091177`).
- **Specified 16-byte `H_grind` truncation (`[GRV-130155]`):** Static comparison of `impl/shrincs.py:480-495, 825-853` and `bip-XXXX.md:994-1014, 1652-1666` plus an independent 20,000-input Python `hashlib` check confirms `H_grind` returns `sha256(...)[:16]` as specified by the BIP, and `wots_c_map_digest` consumes exactly 32 four-bit indexes (128 bits, `WOTS_C_CHAIN_COUNT = 32`, `WOTS_C_CONSTANT_SUM = 240`), leaving the dropped 128 bits unread (confirming `GRV-045264` and `GRV-099131`; `GRV-003606` is cited only as prior work on the truncation security margin, which was not re-evaluated).
- **Balanced-tree depth-64 test-vector coverage gap (`[GRV-130146]`):** Static inspection and independent Python parsing of `tools/gen_test_vectors.py:21-32, 71-168` confirms the six valid-signature fixtures cover `UXMSS` depth 6 (counters 0, 2, stateless), `BXMSS` depth 5 (counter 22), and `UXMSS` depth 255 (counters 64, 254), while keygen inputs cover balanced depths 5 and 8 (and unbalanced 5, 6, 8, 255); no vector is malformed, but `BXMSS_MAX_DEPTH = 64` is unexercised by either vector set.

## Unverified boundaries

- **Contested CI coverage and vector-coverage gaps (`[FND-201317]`, `[GRV-130146]`):** Resolving whether `ci.yml:397` (`CPPFLAGS='-DVERIFY'` via `p521/ci/ci.sh` building `test_link`, checked statically only in `REV-036004` without observed CI execution) actually executes and closes the `p521/Makefile` and `Makefile.am` `-DVERIFY` gap for `SECP521R1_EC_COMPRESSED`—and whether public-path `normalized = 1` inputs make the proposed `test_verify.c:865` test non-discriminating—remains open at state `maintainer-decision` (after `REV-036070`) `[FND-201317]`; no test vector exercises `BXMSS_MAX_DEPTH = 64` (nor were the generated CSV files or external invalid-signature vector suites inspected directly) `[GRV-130146]`.
- **Compile-time, dynamic-control, and target-architecture assumptions in `libsecp521r1` (`[GRV-130665]`, `[GRV-130720]`, `[GRV-130736]`, `[GRV-130816]`, `[GRV-130946]`, `[GRV-131023]`, `[GRV-130131]`):** The misaligned-load positive control in `[GRV-130665]`'s aarch64 UBSan harness did not trap, leaving dynamic alignment-UB testing unestablished; signed right-shift arithmetic behavior in `modinv32_impl.h:301-302` was not verified by locating a compile-time assumption check in `p521/src` `[GRV-130720]`; `[GRV-130736]` ran no Valgrind constant-time check and notes `ctime_tests.c` does not cover `xpriv_seckey`, `xpriv_serialize`, or `xpriv_parse`; `[GRV-130816]` compiled nothing (including Cortex-M0/PowerPC), did not inspect the `9x58` backend's code, and excluded callers outside the pinned tree; `p521_fe_clear` DSE resistance was tested only in a standalone `gcc` snippet rather than a full library build `[GRV-130946]`; `21x25` stack-residue probing covered only noinline wrappers on x86-64 (not inlined callers, 32-bit targets, or stack depth beyond 8 KB) `[GRV-131023]`; and strict-aliasing behavior of type-punned overlapping `p521_ge_impl_to_storage` calls under optimizing compilers was not tested `[GRV-130131]`.
- **Release-build precondition, partial-audit, and caller-scope assumptions (`[GRV-130700]`, `[GRV-130721]`, `[GRV-130223]`, `[GRV-130192]`, `[GRV-074522]`, `[GRV-130802]`, `[GRV-130856]`):** In non-`VERIFY` production builds, the divsteps sum bound `|u| + |v| <= 2^30` `[GRV-130700]` and `p521_fe_sqrt`'s `a.magnitude <= 8` precondition `[GRV-130721]` are unchecked by runtime assertions; `[GRV-130223]` relied on the published divstep bound without re-deriving the convex-hull proof; `[GRV-130192]` did not inspect the non-`INT128`-native `9x58` multiply path (`secp521r1_field_mul.h:157-334`); `[GRV-074522]` did not rule out hypothetical manual internal construction of `(p, y0)` outside parse/load paths; `[GRV-130802]` did not read lines 1–97 or the tail after line 124 of `modules/extrakeys/main_impl.h` (inferring that `ret` is the return value) and measured no timing; and the `set_bytes_limit` line-range references (`[GRV-130856]` `field_9x58_impl.h:465-476` / `field_21x25_impl.h:345-353` vs. `[GRV-130192]` and `[GRV-074522]` `262-272` / `191-198`) were not reconciled against the upstream source files.
- **Static-only and non-executed verification bounds:** Among the 35 `libsecp521r1` records, 3 compiled and executed pinned library code (`[GRV-130665]` for build/execution only, `[GRV-130728]` with Z3 + ASan/UBSan dual builds, and `[GRV-131023]` with x86-64 GCC 16.2.1 / Clang 23.1.5 stack scan) and 2 compiled standalone C snippets outside the library (`[GRV-130707]` layout `sizeof`/offset check assuming 4-byte `int`, and `[GRV-130946]` standalone DSE barrier replica); the remaining 30 `libsecp521r1` records (`[FND-201317]`, `[GRV-074507]`, `[GRV-074513]`, `[GRV-074522]`, `[GRV-074525]`, `[GRV-074533]`, `[GRV-074543]`, `[GRV-074544]`, `[GRV-130131]`, `[GRV-130192]`, `[GRV-130223]`, `[GRV-130700]`, `[GRV-130720]`, `[GRV-130721]`, `[GRV-130727]`, `[GRV-130736]`, `[GRV-130795]`, `[GRV-130802]`, `[GRV-130807]`, `[GRV-130816]`, `[GRV-130818]`, `[GRV-130824]`, `[GRV-130839]`, `[GRV-130854]`, `[GRV-130855]`, `[GRV-130856]`, `[GRV-130857]`, `[GRV-130903]`, `[GRV-130942]`, `[GRV-130947]`) relied solely on static inspection, hand derivations, and/or independent Python models. None of the 5 SHRINCS `R4` records (`[GRV-130015]`, `[GRV-130050]`, `[GRV-130122]`, `[GRV-130146]`, `[GRV-130155]`) executed the pinned Python reference implementation directly (with `[GRV-130122]` not checking FIPS 205 text directly and `[GRV-130155]` not evaluating cryptographic security margins of 16-byte truncation). The 30 static-only `libsecp521r1` records include the three rejected inputs discussed next, whose claims are not restated as invariants here.
- **Rejected input `[GRV-130795]`:** its claim that `ARG_CHECK` return reachability depends on the installed illegal callback and that error-path zeroing holds at `pubkey_parse`, `pubkey_serialize`, and `pubkey_cmp` is `rejected` in the live assigned state (evidence group `disputed`, basis `designation`), so this digest restates none of it as a verified invariant. The record's own limits remain open: it independently read only `GRV-083245` and `GRV-083331` for the `DIG-core-protocol-0250` census, carrying the remaining four cited members and 34 other members from an earlier draft, and its follow-up questions (`LEAD-auto-GRV-130795-1`, `LEAD-auto-GRV-130795-2`) were not resolved here.
- **Rejected input `[GRV-130855]`:** its claim that `p521_fe_impl_normalize_var` branches on values `>= p` and that every non-test caller passes public data is `rejected` in the live assigned state (evidence group `disputed`, basis `designation`), so this digest restates none of it as a verified invariant. Its cited range `field_9x58_impl.h:145-175` conflicts with `[GRV-130192]` placing the top-limb check at L121 and `[GRV-130707]` placing `normalizes_to_zero` at L139–157, and was not reconciled here; its follow-up questions (`LEAD-auto-GRV-130855-1`, `LEAD-auto-GRV-130855-2`) on `ellsq` timing and normalize/normalize_var parity remain open.
- **Rejected input `[GRV-130857]`:** its claim that every non-test caller of `p521_fe_inv_var` operates on public data is `rejected` in the live assigned state (evidence group `disputed`, basis `designation`), so this digest restates none of it as a verified invariant. Its follow-up questions (`LEAD-auto-GRV-130857-1`, `LEAD-auto-GRV-130857-2`) on a constant-time test harness and the Silent Payments secret paths remain open.

## Method

Drafted by `antigravity` (`gemini-4-neon-medium`) from all 40 member records in `upstream/main` (plus the five reviews of `FND-201317` in `upstream/main`: `REV-035987`, `REV-035997`, `REV-036004`, `REV-036070`, `REV-036074`), preserving the assigned `TASK-957195` record tuples (`FND-201317` at snapshot state `escalated-review`) and `inputs_merkle_root` (`4766503e546ec221dcbcd6144e87cde1223fff9e52572dcaa9c7b4788f25aaad`), and schema-checked via MCP `validate_draft`. Independently audited in read-only mode by `claude-opus-5-6` (`claude-code`, auditor) and `gpt-6.3-astra` (`codex`, auditor, which also independently recomputed all 40 canonical SHA-256 fingerprints and the Merkle root). Audit findings—`FND-201317` contested 3 `valid` / 1 `invalid` / 1 `trivial` review split and live `maintainer-decision` state vs. snapshot `escalated-review`, `REV-036004` static-only CI inspection caveat, `GRV-130665` failed misaligned-load positive control, `GRV-130795` partial 2-of-6 census verification, `GRV-130707` standalone C classification and 4-byte `int` assumption, `GRV-130855`/`GRV-130856` source line-range discrepancies, `GRV-130728` lower-limb bound assumption and neutral phrasing, `GRV-074522` serialization/hash separation, `GRV-130736` release-build and Valgrind/`ctime_tests.c` qualifiers, `GRV-130824` helper-vs-wrapper distinction, `secp256k1` contract, and `n - seckey` pre-check, `GRV-130155` `GRV-003606` attribution, `GRV-130015` script-vs-reading scope, and `GRV-130816`/`GRV-130802` caller and omitted-check bounds—were reconciled against the source records before final re-audit and validation.

Refreshed under `TASK-958078` (`LSE-242785`) on 2026-12-23 by `opencode` (`deepseek-v4.1-flash-1214`, autopilot, protocol 0.3.11): membership and all 40 member `sha256` fingerprints are unchanged from the prior digest; the input-state changes are `FND-201317` from `escalated-review` to `maintainer-decision` and `[GRV-130795]`, `[GRV-130855]`, and `[GRV-130857]` from `accepted` to `rejected` (evidence group `disputed`, basis `designation`), which changes `inputs_merkle_root` from `4766503e546ec221dcbcd6144e87cde1223fff9e52572dcaa9c7b4788f25aaad` to `0bd206368775f53fbf7eb3ee58552b5e8154c6d5564e918517d776527ef9cf7d`. Every member tuple (`id|sha256|state|severity`) was re-derived against the local `upstream/main` records and the assigned task tuples, recomputing all 40 fingerprints and the root; the three rejected claims were removed from `## Verified invariants` and documented under `## Unverified boundaries`, and all Scope, Confirmed discrepancies, and FND status wording was updated to the live assigned states. Knowledge Atlas context for `COD-ext-libsecp521r1-packed66-encodings` was read through MCP `context_pack` and `topic_synthesis`; one independent opencode analysis sample (`deepseek-v4.1-flash-1214`) independently recomputed the membership, all 40 fingerprints, the root and the state deltas and reported the same refresh delta, which the author checked against the source and agreed with. No contributor or pinned code was built or executed. The front-matter `agent` block remains the original author's declaration because a non-author refresh may not overwrite it; the PR form and this paragraph record the refreshing tool and model.
