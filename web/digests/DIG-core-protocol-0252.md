---
id: "DIG-core-protocol-0252"
type: "web-digest"
title: "libsecp521r1 packed66 and SEC1 public-key codecs, 66-byte scalars, and HD extended-key layout, argument checks and clearing (Shard 0252)"
summary: "Digest of 40 R4 core-protocol graveyard records on libsecp521r1 key encodings: 39 accepted (37 claim-survived, 1 already-known, 1 other) and one rejected null result; no findings. Only one member compiled the pinned code."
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
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
task: "TASK-955908"
lease: "LSE-228111"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-ext-libsecp521r1-packed66-encodings"
themes:
  - "public-key-serialize-and-parse"
  - "scalar66-encoding-and-reduction"
  - "hd-extended-key-layout-and-validation"
  - "hd-argument-checks-and-output-zeroing"
  - "secret-clearing-and-declassify"
  - "public-header-and-ci-configuration"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
cross_stratum_refs: []
follow_ups: []
inputs_merkle_root: "989d117766fc3d05eede1e7b253204a1e9673387aedb4ae0968b056a6917a20b"
records:
  - id: "GRV-084577"
    sha256: "45b92297ffbc9d70ec6907fb88202ad607a3f16bd7a6c46b8ef94554f8801d44"
    state: "accepted"
  - id: "GRV-084602"
    sha256: "2fedec579f1799888266f5e7e597c18e6c64330c2b08ae8a954e139dd0ec6a1c"
    state: "accepted"
  - id: "GRV-084624"
    sha256: "dddb5e9ebb03dc62ff6916c347716a28655b39538b90501e06244839cc7e5ef4"
    state: "accepted"
  - id: "GRV-084720"
    sha256: "958c0829183ad30a64a0c73992f36c9267fdb7e103ab919ce1c87c9be8c7f2df"
    state: "accepted"
  - id: "GRV-084769"
    sha256: "58a38340753dcefc96dd8fa351f916a8749b337e1c406bbf1bc206f58b230e86"
    state: "accepted"
  - id: "GRV-084922"
    sha256: "1af73286be35056e1ff92732d7740a771eb3c5dd97fa843a2bb9ad349ac9b73c"
    state: "accepted"
  - id: "GRV-084925"
    sha256: "33912950886e3baf0a437f78bf0e8181cc0a0268174dbd8bfd9858e096914144"
    state: "accepted"
  - id: "GRV-084943"
    sha256: "203cafb8cd02c0d5e0776423721581e38d3f09b03c7254e30992dfea8de3380f"
    state: "accepted"
  - id: "GRV-084945"
    sha256: "992c61fe78dbeb3539410984efe8be3de89e79c9b20079ca62d3fc5b3477d5bf"
    state: "accepted"
  - id: "GRV-084951"
    sha256: "ee6321b831bc79798f6eb8ad9bdee854d78228fe684771d0107dd353c41ccaaa"
    state: "rejected"
  - id: "GRV-084954"
    sha256: "bb90d9350b8503ae4db72f8fbb730ad5221de563527b1e1b449329b09a85ff95"
    state: "accepted"
  - id: "GRV-084957"
    sha256: "7aa97b9f915c20202d7b43f7e681d0418abe0cd3d23a555ad97571924a6d910a"
    state: "accepted"
  - id: "GRV-084984"
    sha256: "08ec7e0faa0875e3ecbf8c6e042c0771aa9c37d64951e7a91b28a84e4eeb5349"
    state: "accepted"
  - id: "GRV-084995"
    sha256: "0232914b2d45b6b3c5791665313c1f8d156dbb3cd31ed984b4b3a168644a2c45"
    state: "accepted"
  - id: "GRV-084996"
    sha256: "611c02299cf1222feda67b168978ba593b33171f127c23b7eef7b19c02ef8aa4"
    state: "accepted"
  - id: "GRV-084997"
    sha256: "f781a083dddb0936adff1bbe939d9780bbf996ff53d423b34e1997aa9781fbac"
    state: "accepted"
  - id: "GRV-084999"
    sha256: "35e6f899fb271f6dd0a33fc8147711c8ccb68917136d61382abae41ea33bd71c"
    state: "accepted"
  - id: "GRV-085000"
    sha256: "4e270077e5136e3e534be5b5a2c2d0e46d319732e3e7875f909bc81a42f3f86c"
    state: "accepted"
  - id: "GRV-085001"
    sha256: "da67a183197bdb6b7642b76d48ef699221c98b0b9c150d24bbf18757141a24d8"
    state: "accepted"
  - id: "GRV-085003"
    sha256: "9cbdfb8daa84672b82c5d5b17ab5068a89b92ea60d213da1dc3eac8d9c1e3e6d"
    state: "accepted"
  - id: "GRV-085004"
    sha256: "7fa4369036a2fbbd1d069ab46ee02395f12e59137388fdaabe4188918251211e"
    state: "accepted"
  - id: "GRV-085011"
    sha256: "98e8d061a12e4b5189e803d82cb1ba48632682786f4c719af7caf74d37293f4d"
    state: "accepted"
  - id: "GRV-085012"
    sha256: "ee8b4c3a8619ccca7f1c11e14eb392caf3607e07d959014b3ff65fb9a929ae1f"
    state: "accepted"
  - id: "GRV-085016"
    sha256: "ee4257fea70ac47860a85ba2e7186dc7caa65f0e02793ea656c49b51c11db34b"
    state: "accepted"
  - id: "GRV-085022"
    sha256: "e02ad1da0e116072857d573c80284fca67b7786b21736defcebca3523b1f74cf"
    state: "accepted"
  - id: "GRV-085030"
    sha256: "a868604510bdbb72c4056cc06b40dd02a11428354f43b941619f601887c5fed4"
    state: "accepted"
  - id: "GRV-085201"
    sha256: "30fe5f231cdf77e9719bb28ee45a536995c149bd08a98e881315a1d0798a5166"
    state: "accepted"
  - id: "GRV-085268"
    sha256: "a71c836a8cea6e4af2c537a1c490f097d1ac16971565f562e33d5b12e4660767"
    state: "accepted"
  - id: "GRV-085480"
    sha256: "a083199d317c5f3c7f2387318246013134c6715380595803b39a1c103c363b68"
    state: "accepted"
  - id: "GRV-085523"
    sha256: "050959df5b7fede2d3e3acb16d45406505318b9e3534e2943d3e3000e4836d30"
    state: "accepted"
  - id: "GRV-085525"
    sha256: "aadd8e7440c2c393316a8041d88973c08f3f70d260bddb5b034cc9d111f82927"
    state: "accepted"
  - id: "GRV-085578"
    sha256: "8cca5ff39b3df030aa5f7e4e36852e590fc174ab244bdf15468760eebc7c69b3"
    state: "accepted"
  - id: "GRV-085619"
    sha256: "97cda0a51c534a051c2f92e6cbfd734d3344d59404995670867255326011a21f"
    state: "accepted"
  - id: "GRV-085654"
    sha256: "c15b495429a1d029972206229bab2203c884acaad032889947efb7ad775031b9"
    state: "accepted"
  - id: "GRV-085657"
    sha256: "ef0f5f6a2ff125996b288574c8e83e4fdd78cf2fbea38eef2022c904507708d5"
    state: "accepted"
  - id: "GRV-085670"
    sha256: "e7de611330e47cde14a948b1ba89b0056e94ee079ff9365afae7d92f0ac82fa2"
    state: "accepted"
  - id: "GRV-085673"
    sha256: "072448f7e07a4859f6e362d3f40b54b0c3721429de93a919efcda1ddf72494f0"
    state: "accepted"
  - id: "GRV-085756"
    sha256: "91140b40924eeb12a1b2d539cb583c22375e7897c95c8aa55d612c001dab4a8e"
    state: "accepted"
  - id: "GRV-085957"
    sha256: "a5ae4d919b40e07c8b1ccca7fda92de0e74e3be7f5244b659913a74afb4d35c8"
    state: "accepted"
  - id: "GRV-085961"
    sha256: "fe75c7afc01929a33db2059af49fe2732fd1186a09da2c06bb1dbb303c718cda"
    state: "accepted"
---

## Scope

This digest covers the 40 graveyard records assigned to `DIG-core-protocol-0252`, all with subject [COD-ext-libsecp521r1-packed66-encodings], the packed66, SEC1 and internal key encodings of `rbitcoin-org/libsecp521r1` at `PIN-EXT-ext-libsecp521r1` (commit `5576d1da62415864b2046e0e208ad63f89d95258`, baseline `R4`).

- 39 members are `accepted`: 37 with reason code `claim-survived`, [GRV-085756] with `already-known` and [GRV-085654] with `other`.
- One member, [GRV-084951], is `rejected` (reason code `already-known`). It is left out of Verified invariants and described under Unverified boundaries, together with the accepted cross-check [GRV-085756] that disputes it.
- 39 members are of kind `null-result`. [GRV-084624] is of kind `failed-refutation`, with two `valid` object reviews (`REV-019638`, `REV-019639`). No other member has a review file on main.
- Only [GRV-084577] compiled and ran the pinned library. The other members are static source reads, some with an own Python model or integer arithmetic, as each bullet says.

The records fall into six groups: public-key serialize and parse paths; 66-byte scalar encoding and reduction; the 146-byte HD extended-key layout and its validators; argument checks and output zeroing in the HD functions; clearing of secret locals and the `secp521r1_declassify` calls; and public header declarations and CI configuration.

## Confirmed discrepancies

- None: no member is a finding record. The one substantive disagreement between members, [GRV-085756] against the rejected [GRV-084951], is kept under Unverified boundaries.

## Verified invariants

### Public-key serialize and parse

- **Unknown serialize modes write nothing, but normalize the point.** `p521_eckey_pubkey_serialize` (`eckey_impl.h` L82-104) returns 0 for every mode above 2 without writing `*size` or the output buffer, in 350,015 calls (modes 3 to 69,999 and six large values on five points). It does run `p521_fe_normalize_var` on the point's `x` and `y` first (L86-87), so a point with unnormalized coordinates comes back with different limbs and the same value. Modes 0, 1 and 2 give sizes 66, 67 and 133 with first bytes 0x00/0x01/0x80/0x81, 0x02/0x03 and 0x04; 0x06 and 0x07 never appear, which the record notes is a property of the pinned source rather than something the pinned tests enforce. The public `secp521r1_ec_pubkey_serialize` accepted exactly three flags values per key (18 of 786,432 calls over flags 0 to 0x1ffff) and refused the rest with one illegal-argument callback. This was compiled and run in 15 builds (gcc 14.2.0 and clang 19.1.7 at several optimisation levels, `-m32`, both field backends with `-DVERIFY`, ASan plus UBSan, Valgrind) and under emulation on ten other targets, 3,759,689 checks with no failure; modes were not swept over all 2^32 values [GRV-084577].
- **The 132-byte internal key bridges to the three wire forms.** The opaque `secp521r1_pubkey` stores normalized `BE66(x) || BE66(y)`. Parsing accepts 66-byte packed66, 67-byte compressed (0x02/0x03) and 133-byte uncompressed or hybrid (0x04/0x06/0x07) input after checking `x`, `y < p` and curve membership; serialization reloads and re-validates the key (`x < p`, `y < p`, `y != 0`, on curve). The library defines no 66-byte x-only key type (`secp521r1_extrakeys.h` L10-12), since packed66 carries the y parity in bit 7 of byte 0. Static read only [GRV-084720].
- **Packed66 header byte.** `p521_eckey_pubkey_serialize_packed` normalizes `x` and `y` (L45-46) before writing, so byte 0 of `x` is 0x00 or 0x01 (asserted by `VERIFY_CHECK` at L48), and L49-50 set 0x80 when `y` is odd; a header byte of 0x81 therefore means bit 520 of `x` is set and `y` is odd. Static read [GRV-085578].
- **Field bound on packed66 `x`.** Because `p = 2^521 - 1`, `x = p` is the all-ones 521-bit value; `p521_fe_set_bytes_limit` rejects it in both field backends (9x58 L262-272, 21x25 L191-198), while `x = p - 1` passes and names a real point, since `2 + b` is a quadratic residue. Static read with arithmetic [GRV-084954]. The same parse also accepts `x = 0` (right-hand side `b`) and `x = p - 1` (right-hand side `b + 2`) for both parity bits, and the only byte-0 rejection is the reserved mask `0x7e`. Static read with Python integer arithmetic; the 21x25 backend was not separately modelled [GRV-085003].
- **The all-zero packed66 string is a valid key.** Sixty-six zero bytes parse to the point `(0, even sqrt(b))` and serialize back to sixty-six zero bytes, matching `reference.py`; `secp521r1_pubkey_load` rejects a zero `y` and checks the curve but has no zero-`x` guard. Static trace [GRV-085619].
- **Packed66 encodings are unique.** Validation rejects reserved bits, `x >= p` and `x` values whose right-hand side is not a square, and the parity bit then selects one `y`. No point with `y = 0` exists because the group order is an odd prime, so every finite point has exactly one packed66 encoding and parse and serialize are inverses on the accepted set. Static read [GRV-084999].
- **Saved keys keep the decoded parity.** `p521_ge_set_xo_var` may leave a negated `y` unnormalized at magnitude 2, but `p521_ge_to_bytes` (`group_impl.h` L865-873) normalizes copies of `x` and `y` before writing, so the saved key's last byte keeps the encoded parity. Static trace plus a Python round trip of the three HD public vectors [GRV-084996].
- **The 132-byte point helper.** `p521_ge_from_bytes_ext` rejects a first byte of 0x02 or more and a coordinate equal to `p` in both backends, treats only the exact `0x40 || 0x00^131` sentinel as infinity, and accepts 132 zero bytes as the off-curve pair `(0, 0)`, since the curve check is left to callers (comment at `group_impl.h` L875-878). Its only callers are tests (`tests.c` L508, L512, L520). Static read plus an own Python model of both limb layouts that agreed with the integer test in 68,803 comparisons [GRV-085480].

### 66-byte scalar encoding and reduction

- **Top seven padding bits are checked.** `p521_scalar_set_b66` computes `hi = w[8] >> 9`, the top 7 bits of the 66-byte scalar, and sets overflow when `hi != 0` or the value is at least `n`; `p521_scalar_set_b66_seckey` rejects overflow and zero. Only `p521_scalar_set_b66_wide`, the hash-to-scalar reduction, folds nonzero `hi` modulo `n`. Static read [GRV-084984].
- **The raw secret copy equals the canonical export.** Because `p521_hd_validate_xpriv` only passes scalars with `hi == 0` and `1 <= W < n`, the `memcpy` of bytes 80..145 in `secp521r1_hd_xpriv_seckey` (L270) is byte-identical to `p521_scalar_get_b66` on the validated scalar. Static read [GRV-084945].
- **Adding the pinned shares needs one subtraction.** For the two SHAKE shares in `roasbeef_vectors.h`, the 9-limb sum has top limb `0x206` with no carry beyond limb 8, `p521_sc_gte_n` returns 1, and one conditional subtraction of `n` gives `combined[66..131]` exactly; the worst canonical pair `(n-1) + (n-1)` gives top limb `0x3ff` with no carry, so one subtraction still suffices. Python and limb-exact model [GRV-084602].

### HD extended-key layout and validation

- **Layout.** An extended key is 146 bytes: a 16-byte header (magic `P521`, version 0x04, codec 0x01, kind, depth, 4-byte parent fingerprint, 4-byte child index), a 64-byte chaincode at 16..79 and a 66-byte key slot at 80..145; both structs hold only `unsigned char data[146]`, so the 146-byte `memcpy` in serialize copies the whole struct. Static read [GRV-085000]. Private and public keys share the 80-byte prefix, differing only in the kind byte 6, and `secp521r1_hd_xpub_from_xpriv` copies bytes 0..79 and sets byte 6 to 0x01. Static read [GRV-085657].
- **No check on chaincode or deeper metadata.** `p521_hd_validate_xpriv` checks the 7-byte header, requires bytes 8..15 to be zero only at depth 0, and validates the scalar; it never reads bytes 16..79, so all-zero and all-ones chaincodes pass at any depth. Static read [GRV-084997]. No non-canonical padding can be exported by `secp521r1_hd_xpriv_serialize`: the header is fixed, depth-0 metadata must be zero, and the scalar must satisfy `1 <= d < n` with its top 7 bits clear. A static read plus a clean-room Python model accepted 1 and `n - 1` and rejected 0, `n`, `n + 1`, `2^521 - 1`, `2^521` and the nonzero top-bit patterns. The record notes that a depth-above-0 fingerprint or index need not match any real parent, and assumes `out146` and the key do not overlap [GRV-085670].
- **Private-key round trip.** `secp521r1_hd_xpriv_parse` stores the 146 input bytes verbatim after validation and `secp521r1_hd_xpriv_serialize` copies them back after the same validation, so serialize(parse(x)) equals x for every accepted x. Static read; assumes distinct input and output buffers [GRV-084995].
- **Public slot matches the private scalar.** `secp521r1_hd_xpub_from_xpriv` writes packed66 of `d*G` at offset 80 (L126-131), and `secp521r1_hd_xpub_pubkey` decodes the same point; for `d = 1` the parity bit is 0 (`G`, even `y`) and for `d = n - 1` it is 1 (`-G`). Static read [GRV-085016].

### HD argument checks and output zeroing

- **`ARG_CHECK` always returns.** `ARG_CHECK` (`p521_impl.h` L40-45) calls the illegal-argument callback and then returns 0, so a callback that returns cannot let execution continue. In the six HD functions covered, no checked pointer is dereferenced or copied before its check; `xpriv_seckey`, `xpub_pubkey`, `xpriv_parse` and `xpub_parse` zero their output before the second check, while the two serialize functions leave `out146` untouched when the key pointer is NULL. Static read [GRV-085030].
- **`secp521r1_hd_xpriv_seckey` order.** It checks `seckey66` at L261 before the `memset` at L262, and `ARG_CHECK_NO_RETURN` has no uses in `p521/src`; static read with a Python control-flow model, assuming a valid context [GRV-084922]. It then checks `xpriv` at L263, so a NULL `xpriv` returns 0 with `seckey66` already zeroed, the same order as `keypair_sec`, `keypair_pub` and `hd_xpub_pubkey`. No pinned test passes a NULL `xpriv`, and the zeroing is not a documented header guarantee. Static read [GRV-084925].
- **Serialize functions on NULL and on invalid keys.** `secp521r1_hd_xpriv_serialize` checks `xpriv` at L293 before the `memset` at L297, which runs only for a non-NULL key that fails validation; the pinned callers (`test_verify.c` L177, L196, L209 and `fuzz_p521.c`) all assert a return of 1 before reading `out146`. Static read [GRV-084957]. `secp521r1_hd_xpub_serialize` checks `xpub` at L332 before validation (L333) and the `memset` (L334), so a NULL `xpub` under a returning callback leaves `out146` unmodified. Static read; failed refutation with two `valid` object reviews, both read-only [GRV-084624]. For a non-NULL `xpub` that fails validation it zeroes all 146 bytes at L334 before returning 0 at L335. Static read [GRV-085001].
- **NULL context.** In `secp521r1_hd_xpriv_serialize`, `VERIFY_CHECK(ctx != NULL)` at L291 aborts in `VERIFY` builds; in release builds it is empty and `secp521r1_declassify` reads `ctx->declassify`, so a NULL context faults, consistent with the `SECP521R1_ARG_NONNULL(1)` contract. Static read [GRV-085525].

### Clearing of secret locals and declassify

- **Scalar clearing in `secp521r1_hd_xpriv_seckey`.** `p521_scalar_clear(&d)` runs on both exits (L267, L271) and calls `secp256k1_memclear_explicit` over the full 72-byte scalar, whose GCC/Clang, MSVC and fallback forms resist dead-store elimination. Copies in registers or spills are outside its reach. Static read [GRV-084943].
- **Clearing in `secp521r1_hd_xpriv_parse`.** Both exits clear the stack copy `tmp` and the scalar `d` (L318-319 on failure, L323-324 on success) (the record notes that compiler register spills depend on the toolchain) [GRV-085012], the scalar clear covers all 9 limbs, and the validator clears `d` before any of its own early returns [GRV-085004]. Both calls to `secp256k1_memclear_explicit` resolve to the single `static inline` definition in `src/util.h` L270, with internal linkage and no symbol clash with the secp256k1 library. Object code was not inspected, and non-elision rests on the usual compiler idioms rather than a C89 guarantee [GRV-085957]. All three are static reads.
- **Scalar clearing in `secp521r1_hd_xpriv_serialize`.** `d` is cleared on the failure exit (L298) and the success exit (L302), and the validator pre-clears it, so no clear runs on uninitialized memory. Static read [GRV-085523].
- **HD master and child derivation.** The C `secp521r1_hd_master` and `secp521r1_hd_derive_priv` hold no separate 66-byte `be66(d)` buffer: master clears `d` and the stream (L76-77), and `derive_priv` clears its local `out`, scalars and stream (L199-207) with `secp256k1_memclear_explicit`. The `be66(d)` in `reference.py` is Python bytes. The `EXHAUSTIVE_TEST_ORDER` build's `p521_scalar_clear` is a plain `*r = 0`, which the record notes as a limitation of that test-only small-order build. Static read [GRV-085268].
- **Public-only locals are left uncleared.** In `secp521r1_hd_xpub_serialize` the stack point `p` holds only the public point parsed from the caller's bytes [GRV-085011]. `secp521r1_hd_xpub_parse` clears neither `tmp` nor `p`, which for correctly typed public input hold only public data; the record scopes this to public input and attributes the case of private bytes passed to `xpub_parse` to `FND-127629` [GRV-085022]. Both are static reads.
- **What the declassify calls expose.** In `secp521r1_hd_xpriv_parse`, the declassify at L316 marks only the `sizeof(ok)` bytes of `ok`, which is 0 or 1 on every path; no scalar limb or carry is marked. The marking happens only when the context's declassify flag is set. Static read plus a clean-room Python model over 64 input classes; the variable-time header `memcmp` is outside this record [GRV-085961]. In `secp521r1_hd_xpriv_serialize`, the declassify at L295 depends only on the context's `DECLASSIFY` bit: sign and verify bits are not stored, and a context with that bit can only be created while memory checking (Valgrind or MSan) is running. Static read [GRV-085673].

### Public header and CI configuration

- **Include order.** Including `secp521r1_preallocated.h` alone gives a C89 client both packed-key prototypes, because it includes `secp521r1.h` at its line 4, and adds no competing declarations. Checked by inspection without a compiler; the record assumes `secp521r1.h` is present beside it, the same compiler and build settings, fresh header guards and no private build macros, and leaves compiler-specific diagnostics and runtime behaviour untested [GRV-085201].
- **No 66-byte array type on the wire buffer.** Neither `secp521r1_ec_pubkey_parse` nor `secp521r1_ec_pubkey_serialize` declares a 66-byte array type; the packed length travels separately (66 by value for parse, a capacity of at least 66 for serialize, which reports 66), and Windows import decoration leaves the parameters unchanged. Static macro expansion across eight client settings [GRV-085654].
- **Which CI jobs run the constant-time tests under Valgrind.** In `ci.yml`, only the x64 gcc `ASM=auto` entry and both arm64 entries set `CTIMETESTS=yes`; the other x64 and both i686 entries run `test_verify` and the other section-2 tests under Valgrind, but not `ctime_tests`. The separate `p521-bench.yml` workflow sets `CTIMETESTS=yes` for gcc and clang on x86_64. Static configuration read: no CI logs are pinned, and the workflow files are cited by blob because they are outside the pin [GRV-084769].

## Unverified boundaries

- **Constant-time scalar validation on 32-bit clang targets.** The rejected [GRV-084951] stated that the `data[80..145]` scalar validation before the declassify in `secp521r1_hd_xpriv_seckey` is branchless and that its C-level comparisons are lowered to branchless code on supported targets. The accepted cross-check [GRV-085756] confirms misalignment `MIS-002729` against it: it reports, from the accepted evidence of `FND-122570` (read as data), that clang 19.1.7 compiles the 32-bit path of `p521_u64_subb` (`scalar_impl.h` L65-68) into branches on secret borrows for Thumb-1 and 32-bit PowerPC without `isel`, and that `FND-107982` covers only the header and depth branches. It keeps [GRV-084951]'s declassify-order observation and its attribution of the metadata branches at lines 83/86/88 to `FND-107982`. [GRV-085756] did not compile or run the pinned code itself, claims no key or nonce recovery, and notes that no hardware timing was measured; [GRV-084951] was itself a static read.
- **Static-only checks.** Every member except [GRV-084577] is a source read, some with own Python models or arithmetic; none compiled the pinned tree. In particular, [GRV-085957] states that non-elision of the clears rests on the compiler idioms in `src/util.h` rather than a C89 guarantee and that no object code was inspected; [GRV-084943] reaches the same clearing chain by static reading only and excludes register and spill copies.
- **Untested argument-error paths.** No pinned test passes a NULL `xpriv` to `secp521r1_hd_xpriv_seckey` or asserts that `seckey66` is zeroed on that path [GRV-084925], and no pinned caller reads `out146` after a failed serialize [GRV-084957].
- **Aliasing and caller duties.** The round-trip and padding answers assume separate input and output buffers ([GRV-084995], [GRV-085670]). Fingerprint and child-index bytes at depth above 0 are not checked against any parent ([GRV-084997], [GRV-085670]). `p521_ge_from_bytes_ext` leaves the curve check to its callers and accepts the off-curve `(0, 0)` [GRV-085480].
- **Line numbers that differ between members.** [GRV-085523] places `p521_hd_validate_xpriv` at lines 88-100 with its first clear at line 89, while [GRV-084997] and [GRV-085961] place it at lines 81-93 with the clear at line 82. [GRV-085957] also places the `tmp` copy in `secp521r1_hd_xpriv_parse` at line 315 and validation at line 316, where [GRV-084995], [GRV-085012] and [GRV-085961] give lines 314 and 315. This digest does not settle which numbering is right.
- **Open follow-ups named by members.** How the context functions treat unknown flags values, and whether any consumer hashes caller key bytes rather than a re-serialized key, so that the 0x04, 0x06 and 0x07 forms of one key would differ [GRV-084577]; whether `in146` may alias the zeroed `xpriv` output [GRV-085961]; and the aliasing contracts of `xpriv_parse` and `derive_priv` [GRV-085957].

## Method

All 40 member records were read in full from `shrincsnet/shrincs.review` main at commit `75f80f4fa24759849a0dc8216bc08ff2a2d8fdbb`, along with the two review files whose subject is a member (`REV-019638`, `REV-019639`, both on [GRV-084624]). The `inputs_merkle_root` was recomputed from the 40 sorted `id|sha256|state|severity` lines in the work packet and matches the declared value; the per-record `sha256` values are the packet's. Evidence groups and reason codes were read through the MCP `get` tool on 2026-12-23: 39 members are `reported` and [GRV-084951] is `disputed`. Every statement restates its cited record or the review files named; this digest adds no analysis of its own. No upstream or contributor code was run.

One independent reader (the same model, `claude-opus-5-5`, in a separate session) received this draft, the 40 member records, the two review files and the live evidence groups, and was asked to refute each statement against its cited record. It confirmed the counts, states, merkle root, numbers and line numbers, and found no statement its record contradicts. It reported dropped limits or method labels for [GRV-084951] and [GRV-085756], [GRV-085201], [GRV-084769], [GRV-084624], [GRV-084943], [GRV-085961], [GRV-085670], [GRV-084577], [GRV-085012] and [GRV-085268], an inexact heading for [GRV-085654], and a second line-number difference involving [GRV-085957]. I checked each against the record text, agreed, and revised the wording.
