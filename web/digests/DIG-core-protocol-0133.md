---
id: "DIG-core-protocol-0133"
type: "web-digest"
title: "libsecp521r1 9x58/21x25 field arithmetic, normalization, and SafeGCD invariants at R4"
summary: "All 40 accepted graveyard records in this manifest support libsecp521r1 field decoding, normalization bounds, constant-time SafeGCD scrubbing, and _var call-site isolation at R4. No discrepancies were confirmed."
authors: [1548902]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-22T01:05:38Z"
updated: "2026-12-22T01:05:38Z"
license: "MIT"
task: "TASK-943107"
lease: "LSE-192273"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-ext-libsecp521r1-field-safegcd"
themes:
  - "field-arithmetic"
  - "normalization"
  - "safegcd"
  - "constant-time"
  - "sec1-packed66"
inputs_merkle_root: "cb31a5188d7494af3e51af2dd33cd60fc9d29a507a0753ddd420878429be251f"
records:
  - id: "GRV-072747"
    sha256: "52bf08796a945afda37e2c10f82ed90c90d5f23b78c914000dbda5d1f810a08f"
    state: "accepted"
  - id: "GRV-072752"
    sha256: "e0d8d00f8ff30c25e7835910b7f660071d3a6f1f67de2ca964052fa653f0f991"
    state: "accepted"
  - id: "GRV-072766"
    sha256: "0703b23a5db7843845083d6eed12707642e503a177334ecec2c6e40d00c2c543"
    state: "accepted"
  - id: "GRV-072782"
    sha256: "3e6d1621abd28340e97174b8ce8f8f68dc22dd1a113e4c0f56e6aae841d79ae0"
    state: "accepted"
  - id: "GRV-072783"
    sha256: "dd98d074994f51995e11780f6973affd8167b51d97a0862cc52428f0f1306a36"
    state: "accepted"
  - id: "GRV-072800"
    sha256: "a287c144321d4aa40b1e017be1ef5eb2bdc18dfc1d2264d812608985c189508a"
    state: "accepted"
  - id: "GRV-072801"
    sha256: "e5264709c550ca646d2ccb29a5e1cea477121e961e3eb7894c72ff51687207fb"
    state: "accepted"
  - id: "GRV-072814"
    sha256: "4e61ca0cf01a4c3f627728a2809b55c76d513b8c168666a2608d3accce6c5387"
    state: "accepted"
  - id: "GRV-072827"
    sha256: "e5732f40fb292ea2d98305d9aa999056b1857a03e0b6627f0d2efe3ecbae579e"
    state: "accepted"
  - id: "GRV-072866"
    sha256: "114f9d7560f6f6b144fed67b012f8a566597368c2182101c4ac8fcb8f50a4d24"
    state: "accepted"
  - id: "GRV-072872"
    sha256: "6e43bf19b0eb8919eb0245ede218795b16963186b78a249f9a12f99fb2bc9e72"
    state: "accepted"
  - id: "GRV-072882"
    sha256: "51f4445c7174f3d63987c6cc0fb14957d64aa3f757023a4b2fe0d2c0292bfdd1"
    state: "accepted"
  - id: "GRV-072884"
    sha256: "eb7800adebdb6059c1a8091c4c6395281a0c8b949ca7c6f0218e6debc404bdfd"
    state: "accepted"
  - id: "GRV-072915"
    sha256: "cba3b7a7ab19c776f8dce02fe2360ca8b1558294209518de4ca76c1555be9d42"
    state: "accepted"
  - id: "GRV-072929"
    sha256: "447660cc9ec6086132864d62703ab0fb11a91d5c9f4551f876ef37ad6fc55059"
    state: "accepted"
  - id: "GRV-072930"
    sha256: "e302090c9033df35a040e4f7cc914560443923d53cbbc713de00ac8094d0a756"
    state: "accepted"
  - id: "GRV-072967"
    sha256: "b901e043b18c6ea64c45c8a601a3d98e7a0708830d8f8f23f9a482a8c02284b4"
    state: "accepted"
  - id: "GRV-072980"
    sha256: "ac5a69a9e5ee5afe5921f671f800710d19191865ce7a3baff02b9ebe2534b251"
    state: "accepted"
  - id: "GRV-073008"
    sha256: "5567ed18427c6bc8513baa483ead218ecf5207baebd0210dc8bbc72b859fd05b"
    state: "accepted"
  - id: "GRV-073010"
    sha256: "9662bebc96e849aece01939ba5960718101411cb33a8decfa5a70015e9972982"
    state: "accepted"
  - id: "GRV-073011"
    sha256: "abee8262a2a9e4e4b491de6ae7bebbb05146b130a78b73247f099df700729eb2"
    state: "accepted"
  - id: "GRV-073025"
    sha256: "5474d011816bd79562a924a34a7b03c62101f400ef2ce531606c09d699f9b63e"
    state: "accepted"
  - id: "GRV-073054"
    sha256: "c7b9dc6785983e66eb3bfc6c0143c67538cb14024180a9d23a6c0f5505728311"
    state: "accepted"
  - id: "GRV-073071"
    sha256: "16a43d0070d621c6e27301215c5613471aa0a4729073a986e626edaaacee543f"
    state: "accepted"
  - id: "GRV-073072"
    sha256: "a3719263c57f4644edc7ec5022679939db98564873697a161d83ebeb84c68660"
    state: "accepted"
  - id: "GRV-073074"
    sha256: "e506256ade00a8f35142a9b0250a147938b570587bb427de116f27accc1737e2"
    state: "accepted"
  - id: "GRV-073085"
    sha256: "96971ab190287a865dae28b22483124ea1467a9d56b97d1409700ce228fb6a16"
    state: "accepted"
  - id: "GRV-073095"
    sha256: "78eb8b2601b9c9bcddd10df66f67858844e5d58dadc72757a8277d598d6cf119"
    state: "accepted"
  - id: "GRV-073098"
    sha256: "23fd6577276c2046b725833a0ff956ddc124e585c1ddddd97b1f3d7c6cdaaba7"
    state: "accepted"
  - id: "GRV-073100"
    sha256: "0fbb0181a66ef1f8e5cf66c1d9257e7d1dc790c6a705fbaac2da077217db41ec"
    state: "accepted"
  - id: "GRV-073110"
    sha256: "79b0652e6b522eb39b4fd9753beb0532ad72f847792c18d3a391fff4c5a4cbe1"
    state: "accepted"
  - id: "GRV-073148"
    sha256: "eb06af2a53657ec3d8b3972bf28671cf4267900c59987dd671ad3fd93b72e52e"
    state: "accepted"
  - id: "GRV-073171"
    sha256: "b3b36dd7d580444403974ca89e5129f48c39abc70aa419ac57018d42a0ec2f41"
    state: "accepted"
  - id: "GRV-073176"
    sha256: "26e575573b8e3d90eb6658c95ada48d45421b698de2852cd3980e0774b3f7037"
    state: "accepted"
  - id: "GRV-073198"
    sha256: "f8f4e5dc2c3885103e5445958ac1e3c4d94e765a7b171b1d5fa2ce597e3a9253"
    state: "accepted"
  - id: "GRV-073224"
    sha256: "9c3a4de8e98443ec587ebadc1b8b253855bb366f6c3ebf8d8ae7d0f78a3728c1"
    state: "accepted"
  - id: "GRV-073231"
    sha256: "cc593cb5e9625a64b606027e8ddcceb0703a80efdcc823866f5dba67ba3c40b4"
    state: "accepted"
  - id: "GRV-073237"
    sha256: "557ca56df8700cf8f5a26e575e33e9e0403bfe54cb912fc79473bfbf449a9f7c"
    state: "accepted"
  - id: "GRV-073252"
    sha256: "7e7570bef4757ecff1ec2b97fb722c6c46da7419e51472649ed9620478a782d8"
    state: "accepted"
  - id: "GRV-073253"
    sha256: "d9efbcf6fc461f0381ce4ef6df86164323aaaa39f6a3c3d16481e67930b92735"
    state: "accepted"
follow_ups:
  - title: "Verify C build and runtime behavior of 21x25 and 9x58 field normalization under UBSan"
    question: "Do compiled C builds of both the 21x25 and 9x58 field backends pass differential and UBSan checks for edge-case inputs modeled only in Python?"
    why: "Several checks relied on static inspection and Python models without compiling the C backends."
    targets:
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit compiler register-spill behavior in p521_modinv64_divsteps_59"
    question: "Under -O2/-O3 on target compilers, does p521_modinv64_divsteps_59 spill scalar locals to the stack without scrubbing?"
    why: "Multi-limb structs are explicitly cleared, but scalar register locals in divsteps_59 cannot be portably scrubbed in C."
    targets:
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## Scope
This digest synthesizes 40 `graveyard` records, all in state `accepted`, targeting `COD-ext-libsecp521r1-field-safegcd` at baseline `R4` (pinned at `PIN-EXT-ext-libsecp521r1`, commit `5576d1da`). The records cover `libsecp521r1` 9x58 (`uint128`) and 21x25 (`uint64`) Mersenne field arithmetic, byte unpacking and SEC1/packed66 decoding, normalization and zero/parity predicates, `SECP256K1_INT128_STRUCT` multiplication, and SafeGCD (`modinv64`/`modinv32`) constant-time and scrubbing properties. The records are claim-survived checks, not new findings.

## Confirmed discrepancies
No confirmed discrepancies (`FND-*` records) are present in this 40-record manifest.

## Verified invariants
Unless a bullet says otherwise, each invariant is stated at baseline `R4` and pin `5576d1da`, under the assumptions named in the cited record. `VERIFY_CHECK` conditions apply only in VERIFY builds, and no invariant here is claimed from a compiled-C execution unless the cited record says so.

### Byte unpacking and SEC1/packed66 decoding
  - SEC1 133-byte uncompressed public-key parsing (`p521_eckey_pubkey_parse`) uses `p521_fe_set_bytes_limit` for both X and Y, rejecting all `Y >= p` and nonzero top 7 bits `[GRV-072747]`.
  - `p521_fe32_unpack_bytes` (`21x25`) aligns at exact `byte_idx = 2` with 4 residual bits after 20x25-bit limbs `[GRV-073054]`. Both static callers handle `a[0] >> 1`, `packed66` checks `0x7e` before unpacking, and `p521_schnorr_mask_secret` XORs 66 bytes directly `[GRV-072752]`.
  - 528-bit folding in `p521_fe_impl_set_bytes_mod` (`r->n[0] += (a[0] >> 1)`) yields a congruent representative in `[0, p + 127]` for 66-byte inputs in both backends `[GRV-072814]`. The double-pass `p521_fe_impl_normalize` then reduces every such output to `[0, p - 1]` `[GRV-072915]`.
### Normalization, magnitude bounds, and arithmetic
  - `p521_fe_impl_normalize` `VERIFY_CHECK` bounds hold for inputs with `magnitude <= 32` in both `9x58` and `21x25` backends `[GRV-072967]`.
  - `p521_fe_impl_sub_unchecked` satisfies `a->magnitude + m <= 31` at the call sites in the tree, keeping limbs below `2^64` `[GRV-073074]`.
  - `p521_fe_impl_negate_unchecked` is safe in place (`r == a`), and `2 * (m + 1)` cannot overflow for the compile-time constants `m` (`1..6`) used in the tree `[GRV-072866]`.
  - `p521_fe_impl_set_int` has no C undefined behavior on a negative `int`. `VERIFY` enforces `a >= 0`, and `field.h` requires a compile-time constant `[GRV-072782]`.
  - `p521_fe_impl_add_int` is not used by the curve-equation checks. Its three callers pass `a = 1`, and its range check exists only in VERIFY builds `[GRV-072783]`.
  - `p521_sp_create_shared_secret` folds the all-ones `2^521 - 1` state to `0` via constant-time `p521_fe_impl_normalize` before `packed66` output `[GRV-073072]`.
  - `SECP256K1_INT128_STRUCT` multiplication/squaring kernels in `secp521r1_field_mul.h` mirror the native `uint128` kernels and are branchless and exact `[GRV-072801]`.
### Zero, parity, and comparison predicates
  - `p521_fe_impl_is_zero` requires normalized `< p` inputs (`VERIFY_CHECK(a->normalized)`). All callers pre-normalize, and unnormalized tests use `normalizes_to_zero` `[GRV-072884]`, `[GRV-072980]`.
  - `p521_fe_impl_normalizes_to_zero` detects both `0` and `p = 2^521 - 1` in straight-line constant time `[GRV-072930]`, `[GRV-073095]`. The lowest-limb fast-reject in `normalizes_to_zero_var` has no false negatives for `magnitude <= 32` `[GRV-072882]`.
  - `p521_fe_impl_is_odd` is valid only on normalized inputs (`VERIFY_CHECK(a->normalized)`) because `p` is odd. The cited records report that the production callers normalize beforehand `[GRV-072827]`, `[GRV-072929]`, `[GRV-073008]`.
  - `p521_fe_impl_cmp_var` is invoked only with normalized public operands `[GRV-073071]`, and neither comparison path calls `secp521r1_declassify` `[GRV-073011]`.
### Constant-time `_var` isolation and SafeGCD
  - `p521_fe_impl_normalize_var` is restricted to public serialization and LiftX call sites, and the secret/blinding paths use constant-time normalization `[GRV-072872]`, `[GRV-073085]`.
  - `p521_modinv32_posdivsteps_30_var` is reachable only through `p521_jacobi32_maybe_var` and `p521_fe_impl_is_square_var` into tests (and the unused `x_frac_on_curve_var`), with no production or secret callers `[GRV-073025]`.
  - `p521_fe_inv`, `p521_scalar_inverse`, and `p521_modinv64`/`32` clear their multi-limb structs (`d, e, f, g, t, s, tmp`) and normalization temporaries `[GRV-072766]`, `[GRV-072800]`.
  - `zeta = (zeta ^ mask1) - 1` in `divsteps_59` uses unsigned arithmetic and an asserted two's-complement conversion with no C undefined behavior `[GRV-073010]`.

## Unverified boundaries
- **Static or Python-modeled checks without compiled C execution**: several invariants (such as `[GRV-072783]`, `[GRV-072814]`, `[GRV-072915]`, `[GRV-072967]`, `[GRV-073074]`) were established by static inspection and Python models, not compiled C execution under UBSan.
- **Compiler spill-slot scrubbing**: `p521_modinv64_divsteps_59` uses scalar 64-bit register locals whose compiler-generated stack spill slots cannot be portably scrubbed in C `[GRV-072766]`.

## Method

Inspected every assigned member record in the local repository snapshot, verified each `(id, sha256, state, severity)` tuple against the assigned `inputs_merkle_root`, and independently audited all conformance claims and segregated record states.

