---
id: "DIG-core-protocol-0179"
type: "web-digest"
title: "P-521 field bounds, codecs, mul/sqr carries, SafeGCD invariants, and SHRINCS verify composition (Shard 0179)"
summary: "Synthesizes 40 R4 core-protocol records (1 maintainer-decision SHRINCS verify finding, 37 accepted and 2 rejected libsecp521r1 field/SafeGCD records): field bounds/normalization/zero checks, codecs/residue, mul/sqr carries, SafeGCD limbs/casts/hull, misalignment cross-checks, and exclusions."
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
task: "TASK-944096"
lease: "LSE-199519"
stratum: "core-protocol"
cross_stratum_refs:
  - "FND-106428"
  - "FND-107482"
  - "FND-108611"
  - "FND-108872"
  - "FND-113289"
  - "FND-115480"
  - "FND-115609"
  - "FND-116820"
  - "FND-119424"
  - "FND-121381"
  - "FND-121384"
  - "FND-122272"
  - "FND-122847"
  - "FND-123478"
  - "FND-124816"
  - "FND-125478"
  - "FND-126484"
targets:
  - "COD-bip-impl-shrincs-verify"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "SPC-message-digests"
  - "SPC-shrincs-composite"
themes:
  - "shrincs-stateless-verify-composition"
  - "field-normalization-bounds-and-zero-checks"
  - "field-codecs-parity-and-stack-residue"
  - "field-mul-sqr-carries-and-generator-safety"
  - "safegcd-limbs-casts-hull-and-scrubbing"
  - "misalignment-crosschecks-and-rejected-exclusions"
links:
  - type: "about"
    target: "COD-bip-impl-shrincs-verify"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "SPC-message-digests"
  - type: "about"
    target: "SPC-shrincs-composite"
  - type: "cites"
    target: "FND-106428"
    note: "Accepted medium finding on static-context secp521r1_keypair_tweak_add variable-time wNAF/inversion path relevant to rejected GRV-084552 and GRV-084697."
  - type: "cites"
    target: "FND-107482"
    note: "Accepted low finding on Silent Payments sender variable-time t_k path relevant to rejected GRV-084552 and GRV-084697."
  - type: "cites"
    target: "FND-108611"
    note: "Accepted low finding on gcc -O3 SLP-vectorized stack residue of the last comb table entry in p521_ecmult_gen, cited by misalignment cross-checks GRV-084590 and GRV-084685."
  - type: "cites"
    target: "FND-108872"
    note: "Accepted low finding on uncleared local array t in 21x25 p521_fe_mul_inner and p521_fe_sqr_inner referenced by GRV-084703."
  - type: "cites"
    target: "FND-113289"
    note: "Accepted informational finding on Silent Payments sender t_k reaching normalize_var, relevant to rejected GRV-084552."
  - type: "cites"
    target: "FND-115480"
    note: "Accepted low finding on uncleared secret-dependent zeta state in p521_modinv32 referenced by GRV-084475."
  - type: "cites"
    target: "FND-115609"
    note: "Accepted informational finding establishing the asymmetric normalize pass-1 top-limb bound TOPM + 63 referenced by GRV-084386."
  - type: "cites"
    target: "FND-116820"
    note: "Accepted informational finding establishing that pinned CI runs all three P-521 wide-multiplication modes referenced by GRV-084516."
  - type: "cites"
    target: "FND-119424"
    note: "Accepted informational finding on input-one SafeGCD entry f0 = 2^62 - 1 referenced by GRV-084693."
  - type: "cites"
    target: "FND-121381"
    note: "Accepted low finding on unwiped local hi in p521_fe_impl_set_bytes_mod in both field backends referenced by GRV-084362."
  - type: "cites"
    target: "FND-121384"
    note: "Accepted informational finding documenting five production call sites of p521_fe_set_bytes_mod across three files referenced by GRV-084362."
  - type: "cites"
    target: "FND-122272"
    note: "Accepted informational finding proving 9x58 mul/sqr final fold carry into t1 reaches 4096 at magnitude 8 referenced by GRV-084690."
  - type: "cites"
    target: "FND-122847"
    note: "Accepted low finding on 9x58 p521_fe_sub uint64_t wrap at normalized magnitude 0 with m = 31 distinguished by GRV-084704."
  - type: "cites"
    target: "FND-123478"
    note: "Accepted informational finding noting the re-blinding cmov destination is not normalized referenced by GRV-084388."
  - type: "cites"
    target: "FND-124816"
    note: "Accepted informational finding documenting five production call sites of p521_fe_set_bytes_mod referenced by GRV-084362."
  - type: "cites"
    target: "FND-125478"
    note: "Accepted low finding on uncleared volatile sign masks cond_add and vcond_negate in p521_modinv64_normalize_62 cited by GRV-084682."
  - type: "cites"
    target: "FND-126484"
    note: "Accepted informational finding reporting that the field benchmark compiles SafeGCD inverse code without src/assumptions.h cited by GRV-084693."
follow_ups:
  - title: "Verify src/util.h behavior when multiple USE_FORCE_WIDEMUL macros are defined simultaneously"
    question: "At PIN-EXT-ext-libsecp521r1 (5576d1da), GRV-084477 noted that p521/src/curves/secp521r1.h:9 tests SECP256K1_WIDEMUL_INT64 first whereas p521/src/field.h:28-34, field_impl.h:13-19, and scalar_impl.h:17-22 test SECP256K1_WIDEMUL_INT128 first, leaving manual multi-macro predefinition unverified. Does src/util.h:315-344 reject contradictory USE_FORCE_WIDEMUL_* or SECP256K1_WIDEMUL_* definitions via #error, or can a build silently pair 21-limb curve constants with 9-limb field/scalar implementations?"
    why: "Confirms whether preprocessor guards fail closed against conflicting widemul flags rather than producing an ABI or array-length mismatch across P-521 headers."
    targets:
      - "COD-ext-libsecp521r1-field-safegcd"
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit standalone p521 translation units for compiling modinv64_impl.h or modinv32_impl.h without src/assumptions.h"
    question: "At PIN-EXT-ext-libsecp521r1 (5576d1da), GRV-084693 and accepted FND-126484 note that p521_modinv64_divsteps_59 relies on implementation-defined unsigned-to-int64_t conversion asserted by src/assumptions.h:52-72, while the field benchmark omits assumptions.h. Across all other standalone C translation units in p521/ (precompute_ecmult.c, precompute_ecmult_gen.c, tests.c, tests_exhaustive.c, test_verify.c, ctime_tests.c, fuzz/fuzz_p521.c, and perf/*), which units compile modinv64_impl.h or modinv32_impl.h without including src/assumptions.h?"
    why: "Maps every translation unit that depends on two's-complement unsigned-to-signed conversion and arithmetic right-shift assumptions without the compile-time checks in src/assumptions.h."
    targets:
      - "COD-ext-libsecp521r1-field-safegcd"
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
inputs_merkle_root: "2e643b57e0bc9f6462bf1c0b8f38ac7205a87baa420afde214f0b0e8b0928226"
records:
  - id: "FND-165944"
    sha256: "004a01c2b5dec1025b3cd599ce98b78cf838e06144090640a234a6f30efa0f8e"
    state: "maintainer-decision"
    severity: "informational"
  - id: "GRV-084355"
    sha256: "1ce42d2a57200a091706c099e226e7e02519a6a5a9f54aaeaba095e25d5b8ba7"
    state: "accepted"
  - id: "GRV-084362"
    sha256: "ef9a4cf11f10f1f5932383f22f37eaf4f5ac531cde5106be25b4e6186df3c171"
    state: "accepted"
  - id: "GRV-084377"
    sha256: "1c5c753f58574a8e836d43b5f877b06ec5b26ec88bad9cc2d6a3a50fe1170424"
    state: "accepted"
  - id: "GRV-084386"
    sha256: "cbb84950e13afa1794cd2410b0623fcc9f739318625dd56bb6a09ae29d90c960"
    state: "accepted"
  - id: "GRV-084388"
    sha256: "d3a44025f61c36c8e484063cf9a44d17ddf56b3a18bbe82c59dd1a355c8d6223"
    state: "accepted"
  - id: "GRV-084430"
    sha256: "2da9eb7976f1a509957a9d91644a85cd0997579b81ca7e2568b0b00a17eea336"
    state: "accepted"
  - id: "GRV-084475"
    sha256: "6304c4c91eca966b210cb0cd2718cd2fbef36e2caaea7edff81183c271d0767b"
    state: "accepted"
  - id: "GRV-084477"
    sha256: "7e5692d44e213eff022cccb17baab757d8acbf1cb3d9f472db7bb071ddf81469"
    state: "accepted"
  - id: "GRV-084491"
    sha256: "9c2648869bdce1b77817e42fe3fa34c548177b145998d5c342de4689c462fa69"
    state: "accepted"
  - id: "GRV-084516"
    sha256: "e93b5dc3341e4fa1b5b90f05d571840ae0ec885838be28e35db4955f09587624"
    state: "accepted"
  - id: "GRV-084524"
    sha256: "427537d2ad82e9401f666b0bd756c5467cdd8334941fc51c9572f7e1dec6ba5a"
    state: "accepted"
  - id: "GRV-084532"
    sha256: "1534f96475760404e7567415684719ad77da17b6868a72ab9b0b85de967bc78f"
    state: "accepted"
  - id: "GRV-084539"
    sha256: "da4798bcb7484ecd88a08ee55db69938bde550e5f0e53d74625b059c9bc7fd2c"
    state: "accepted"
  - id: "GRV-084549"
    sha256: "1417d0b915b52811b4064148b002abc8797a758257b0768e85a0f52e62edeeba"
    state: "accepted"
  - id: "GRV-084550"
    sha256: "e1aab4ba78364f75785f70e3ef49a67f5e373aef841d56870ce0eaf50818c9ec"
    state: "accepted"
  - id: "GRV-084552"
    sha256: "058a3195900dc0616b6ef290e6189222182c58e2ed5b524dd1515a31060a68a7"
    state: "rejected"
  - id: "GRV-084553"
    sha256: "148cbbab8de19ce22959e598bbbd6cf39e34380472fc7e23b6ca8d205200294e"
    state: "accepted"
  - id: "GRV-084561"
    sha256: "48207a1ac1fbd8c20c9eea12efa717e12af281f07eaf86b76cf956b6dcd5cb88"
    state: "accepted"
  - id: "GRV-084570"
    sha256: "e058a3b935f72d209d7bc4e20405420ae4321a9e257ad0524f368059a54e99d9"
    state: "accepted"
  - id: "GRV-084575"
    sha256: "78b94849e29b0df51f9b20ef30470cc97776745442d1623824f936cc45b351ca"
    state: "accepted"
  - id: "GRV-084590"
    sha256: "31a3499e6758d3c891820c53f2cfdca0bc63192594f9ddb58170cea7612f4e06"
    state: "accepted"
  - id: "GRV-084593"
    sha256: "992f781df93a3e372e30341d550310acb7410d2ac9565a726607e404035f1986"
    state: "accepted"
  - id: "GRV-084599"
    sha256: "89fae776742799564f82d1fd5b310c4342ee4b4faa41254892e6bf9a54fc9ae5"
    state: "accepted"
  - id: "GRV-084600"
    sha256: "90903e9513a944dabb4af3af7df704a30568d87244aa7a9a65e2dc17a264d559"
    state: "accepted"
  - id: "GRV-084620"
    sha256: "bb307eecdbdaaf5ff40d3f501ceb73ba87a19a1dc926f267b797585768a3e91e"
    state: "accepted"
  - id: "GRV-084627"
    sha256: "6497c23b3e17dbc3249f270f1b07105697324f7c9109a5f0e9c57c85993b062f"
    state: "accepted"
  - id: "GRV-084657"
    sha256: "f7bf3d34573f8aaa6f473922226e59f6fd48b3f81e4ac3949425ea84ca2003ff"
    state: "accepted"
  - id: "GRV-084664"
    sha256: "dba7617119d04fb2d36f6ef329078371f5bc0671bde7a4542a7768ac9cecc740"
    state: "accepted"
  - id: "GRV-084666"
    sha256: "57823f0595450c86f62733e603c9b378990fd7c744763b79b40c683f9567baec"
    state: "accepted"
  - id: "GRV-084671"
    sha256: "447a44c22b9f5ff2f0649a3989c4e0da00b876071037125ee458525fffb30388"
    state: "accepted"
  - id: "GRV-084675"
    sha256: "8d1b0e755c90ac1e6738f92231b5e07dedec90da62c0c9a27209e60bf6cbbed2"
    state: "accepted"
  - id: "GRV-084682"
    sha256: "ad93f224c9e0ec853796e8f684d16453aa2d17e132516702672544aca3af9489"
    state: "accepted"
  - id: "GRV-084685"
    sha256: "fd2fb93bf2804ca45fb591a8454d7b95c8601172fe38858e7c4e04420782dccd"
    state: "accepted"
  - id: "GRV-084690"
    sha256: "9491a6ffed26be8939607644c0b1ecee84c1a82f223364219ae2eb800def39e8"
    state: "accepted"
  - id: "GRV-084693"
    sha256: "06b816656ab38035efbf05f13d621478843106c527b3fe8c634632cd5ffb6318"
    state: "accepted"
  - id: "GRV-084697"
    sha256: "ee3c232e0c3c6429e850228fe3f248a9b9ef7e1c000bbbb0d20f38da589109c8"
    state: "rejected"
  - id: "GRV-084703"
    sha256: "bac3511071e6e0c50710f2296666891b3c8257f36c05dd230fc523202e842502"
    state: "accepted"
  - id: "GRV-084704"
    sha256: "80af54862d1139d2b112af617e1c85170e4d65acd4e344977d756d2e9ea292ed"
    state: "accepted"
  - id: "GRV-084709"
    sha256: "b7a480631d36f64de134af2ff1ada4d8b0a089a1c545d05c54b65d9dc61f7e04"
    state: "accepted"
---

# P-521 field bounds, codecs, `mul`/`sqr` carries, SafeGCD invariants, and SHRINCS verify composition (Shard 0179)

## Scope

This digest synthesizes 40 merged `core-protocol` swarm records at baseline `R4`, reproducing refreshed `inputs_merkle_root` `2e643b57e0bc9f6462bf1c0b8f38ac7205a87baa420afde214f0b0e8b0928226` (`TASK-944474`, updated from `0b3d3dcd348f1203...` after [FND-165944] moved from `in-review` to `maintainer-decision`).

- **Composition by type, kind, and state:**
  - **1 `finding` (`maintainer-decision`, `informational`):** [FND-165944], targeting `COD-bip-impl-shrincs-verify`, `SPC-message-digests`, and `SPC-shrincs-composite` at `PIN-R4-bip-impl` (`SHRINCS/shrincs-bip` commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`, `impl/shrincs.py:1643-1683`, invoked from `shrincs_verify` at `L1933-1935`). After five round-1 peer reviews split `3 trivial` (`REV-028357`, `REV-028491`, `REV-029189`) vs. `2 valid` (`REV-028358`, `REV-029289`), its manifest state is `maintainer-decision` (pending, not `accepted`), so it remains segregated below and is not treated as a confirmed defect.
  - **39 `graveyard` records** at `PIN-EXT-ext-libsecp521r1` (`rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`): 38 set `subject: COD-ext-libsecp521r1-field-safegcd` and 1 ([GRV-084693]) sets `subject: TASK-096053` with `about` links to `COD-ext-libsecp521r1-field-safegcd` and `IMP-ext-libsecp521r1`. They consist of **2 `accepted` `failed-refutation`** records ([GRV-084561], [GRV-084570]), **35 `accepted` `null-result`** records, and **2 `rejected` `null-result`** records ([GRV-084552], [GRV-084697]).
- **Reason codes (across the 39 `graveyard` records):** 28 `claim-survived` (27 accepted; 1 rejected: [GRV-084697]), 5 `already-known` (4 accepted: [GRV-084388], [GRV-084682], [GRV-084685], [GRV-084693]; 1 rejected: [GRV-084552]), 3 `wrong-assumption` (all 3 accepted misalignment cross-checks: [GRV-084524], [GRV-084590], [GRV-084690]; [GRV-084685] is a second accepted cross-check of `MIS-002698` filed under `already-known`), and 3 `other` (all 3 accepted: [GRV-084477], [GRV-084491], [GRV-084516]).
- **Evidence types:**
  - *Static source, call-graph, and documentation audits only:* [FND-165944] (`maintainer-decision`), [GRV-084430], [GRV-084475], [GRV-084477], [GRV-084491], [GRV-084516], [GRV-084524], [GRV-084532], [GRV-084590], [GRV-084666], [GRV-084671], [GRV-084675], [GRV-084682], [GRV-084685], [GRV-084709], plus rejected [GRV-084552] and [GRV-084697].
  - *Independent clean-room Python arithmetic, bit-layout, interval, recurrence, or AST models (no upstream C compiled or executed):* [GRV-084355], [GRV-084377], [GRV-084386], [GRV-084388], [GRV-084539], [GRV-084570], [GRV-084575], [GRV-084593], [GRV-084600], [GRV-084620], [GRV-084627], [GRV-084657], [GRV-084664], [GRV-084690], [GRV-084703], [GRV-084704].
  - *Own C transcription compiled natively and cross-compiled `-S` (175 listings, not linked/run against upstream):* [GRV-084362].
  - *Local GCC 14.2 C99/C11 `-O2` cast round-trip check + Python arithmetic:* [GRV-084693].
  - *Executed pinned upstream Python verifier (`p521/tools/verify_safegcd_bound.py`) + exact `Fraction` hull check:* [GRV-084549].
  - *Compiled and executed C harnesses against pinned upstream `libsecp521r1` source:* [GRV-084550] (`-DVERIFY` 9x58 and 21x25), [GRV-084553] (`-DVERIFY` 9x58 and 21x25), [GRV-084561] (C89 `-DVERIFY` ASan/UBSan across `INT128`, `INT128_STRUCT`, `INT64`), and [GRV-084599] (offline Docker `gcc:13` C89 `-DVERIFY` UBSan on 9x58 and 21x25).
- **Excluded rejected members:** [GRV-084552] and [GRV-084697] are `rejected` in the manifest and excluded from `## Verified invariants` (detailed in `## Excluded rejected records and intra-shard disagreements`).

## Confirmed discrepancies

No `accepted` finding (`FND-*`) record is a member of this 40-record shard.

- **Pending member finding (segregated, awaiting maintainer decision):** [FND-165944] (`maintainer-decision`, `informational`, `finding_type: discrepancy`, `PIN-R4-bip-impl`, `impl/shrincs.py:1643-1683`, reached via `shrincs_verify` stateless indicator branch `L1933-1935`) describes sequential composition in `slh_dsa_verify`: length check against `SPHX_SIGNATURE_SIZE` (`L1671-1672`), slicing `R`, `fors_signature`, and `hypertree_signature` (`L1674-1676`), deriving `(fors_digest, tree_index, leaf_index)` via `slh_dsa_digest_message` (`L1678`), computing the 16-byte `fors_pubkey` via `fors_pubkey_from_sig` (`L1680-1682`), and passing `fors_pubkey` as the message input to `hypertree_verify` (`L1683`, folding layers via `xmss_pubkey_from_sig` at `L1195-1201` against `sl_root`) rather than checking FORS and hypertree independently against `sl_root`. Its own `severity_argument` claims no defect, and five round-1 peer reviews split `3 trivial` (`REV-028357`, `REV-028491`, `REV-029189`) vs. `2 valid` (`REV-028358`, `REV-029289`); because its manifest state is `maintainer-decision`, it remains segregated pending final outcome.

For verified cross-record context outside shard membership, accepted shard members explicitly rely on or bound their conclusions against the following **accepted non-member findings** at `PIN-EXT-ext-libsecp521r1`:

- **Stack-scrubbing and compiler-spill boundaries (`p521/README.md:74-75`):** Misalignment cross-checks [GRV-084590] and [GRV-084685] confirm against accepted [FND-108611] (`low`) that source-level `secp256k1_memclear_explicit` calls in `p521_ecmult_gen` (`ecmult_gen_impl.h:108-111`) do not clear compiler-created SLP-vectorized stack spill copies of the last comb entry under `gcc 14.2.0 -O3` (and `-O3 -flto`). [GRV-084682] confirms that `p521_modinv64_normalize_62` (`modinv64_impl.h:92, 131`) wipes only `t` and leaves `volatile int64_t cond_add` and `vcond_negate` uncleared in memory as already recorded in accepted [FND-125478] (`low`), while distinguishing non-volatile `cond_negate` (`L91, 115`) as compiler-dependent. [GRV-084362], [GRV-084475], and [GRV-084703] bound their null results relative to accepted stack-residue findings [FND-121381] (`low`, unwiped `hi` in `p521_fe_impl_set_bytes_mod`), [FND-115480] (`low`, unwiped `zeta` in `p521_modinv32`), and [FND-108872] (`low`, unwiped `t[21]` in 21x25 `mul_inner`/`sqr_inner`).
- **Variable-time secret-derived paths:** Rejected members [GRV-084552] and [GRV-084697] each omitted one of two secret-derived paths reaching variable-time `p521_fe_inv_var` / `p521_fe_normalize_var` / `p521_modinv64_divsteps_62_var` already tracked in accepted [FND-106428] (`medium`, static-context `secp521r1_keypair_tweak_add`), accepted [FND-107482] (`low`, Silent Payments sender `t_k`), and accepted [FND-113289] (`informational`, Silent Payments `t_k` reaching `normalize_var`).
- **Caller-count, arithmetic-ceiling, and build-guard boundaries:** Accepted shard members cite accepted [FND-121384] (`informational`) and [FND-124816] (`informational`, five production `p521_fe_set_bytes_mod` call sites across three files, four outside the 84-path pin manifest; [GRV-084362]), [FND-115609] (`informational`, `normalize` pass-1 top limb reaching `TOPM + 63`; [GRV-084386]), [FND-122272] (`informational`, 9x58 `mul`/`sqr` final fold carry reaching `4096` at magnitude 8 for `a0 = cap - 1`; [GRV-084690]), [FND-123478] (`informational`, re-blinding `cmov` destination unnormalized; [GRV-084388]), [FND-122847] (`low`, 9x58 `p521_fe_sub` wrap at normalized magnitude `0` with `m = 31`; distinguished by [GRV-084704]), [FND-116820] (`informational`, CI exercises all three widemul modes; [GRV-084516]), [FND-119424] (`informational`, input-one SafeGCD entry `f0 = 2^62 - 1`; [GRV-084693]), and [FND-126484] (`informational`, field benchmark omits `src/assumptions.h`; [GRV-084693]).

## Verified invariants

Every statement below reflects strictly the 37 `accepted` graveyard shard members (`2` `failed-refutation`, `35` `null-result`) at `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, preserving each record's exact preconditions, build boundaries, and verification scope. Pending `FND-165944` and rejected `GRV-084552` and `GRV-084697` are excluded from this section.

### Field normalization, magnitude bounds, and zero/comparison checks

- **Reachable non-test `p521_fe_normalize_var` caller magnitudes (`<= 4`):** Across in-scope non-test paths (excluding out-of-scope ECDSA and ElligatorSquared), every reachable caller enters `p521_fe_normalize_var` at magnitude `<= 4` (max `x: 4, y: 3` at `eckey_impl.h:45-46, 86-87`; `1` across the nine source call sites of `p521_fe_impl_inv_var` in `group_impl.h:138, 208` and `ecmult_impl.h:212, 426, 434, 441, 447, 454, 622`; `1` at `group_impl.h:298`; `2` in `VERIFY`-only `field_impl.h:60`), while unused/test-only square-check helpers peak at `6` and `tests.c:156` synthetically tests `32`. Independently confirms prior results (`GRV-083754`, `GRV-076933`, `GRV-071701`, `FND-115609`) that `field_9x58_impl.h:119` (`(t8 >> 58) == 0`) holds for arbitrary `uint64_t` limbs (`t8 <= TOPM + 63 = 2^57 + 62`), while canonical residue preservation requires the magnitude-32 contract (66,066 in-contract + 50,001 arbitrary-limb Python cases; all-`UINT64_MAX` wraps earlier additions yet still passes L119) [GRV-084386].
- **9x58 `p521_fe_impl_normalize_var` taken-branch check (`L131`):** Under the `magnitude <= 32` contract (`field_impl.h:74-78`, `field_9x58_impl.h:18-32`), pass 1 (`L108-117`) leaves `t8 <= 2^57 + 62 < 2^58` (`L119`) and `T < 2p`. Whenever the `L121` branch (`T >= p`) is taken, `T` lies in `[p, p + 63 * 2^464 - 1]`, so `T + 1` lies in `[2^521, 2^521 + 63 * 2^464] < 2^522`, post-carry `t8'` lies in `[2^57, 2^57 + 63]`, and `VERIFY_CHECK((t8 >> 57) == 1)` at `L131` holds on every taken branch (exact-integer Python model on boundary values through `64p` and magnitude-32 maximal limbs; `VERIFY`-only check) [GRV-084664].
- **Wrapper metadata updates in `p521_fe_normalize` and `p521_fe_verify` (`VERIFY`-only):** Both `p521_fe_impl_normalize` backends (`field_21x25_impl.h:41-68`, `field_9x58_impl.h:43-82`) write only limbs; in `field_impl.h` the sole direct call to `p521_fe_impl_normalize` is `L89` inside the `VERIFY`-only wrapper `p521_fe_normalize` (`L87-93`), which immediately sets `r->magnitude = 1; r->normalized = 1;` (`L90-91`) before `P521_FE_VERIFY(r)` (`L92`), while release builds (`#ifndef VERIFY`, `field.h:49-78`) alias directly to the impl with no metadata fields (confirmed by compiled `-DVERIFY` harness on 9x58 and 21x25: `before 2/0 -> after_impl 2/0 -> after_wrapper 1/1`) [GRV-084550]. Likewise, `p521_fe_impl_verify` (`field_21x25_impl.h:17-30`, `field_9x58_impl.h:19-32`) uses `m = normalized ? 1 : 2*magnitude` without inspecting `magnitude`, but its sole caller is `p521_fe_verify` (`field_impl.h:72-84`), which enforces `normalized in {0, 1}` and `0 <= magnitude <= 1` whenever `normalized != 0` (no direct `impl_verify` callers or test `.magnitude`/`.normalized` accesses exist; compiled `-DVERIFY` harness on 9x58 and 21x25 passes `impl_verify` on stale `magnitude = 2, normalized = 1` and aborts in `p521_fe_verify` at `field_impl.h:83`) [GRV-084553].
- **`p521_fe_set_int` metadata and point-layer decode zeroing (`VERIFY`-only):** `p521_fe_set_int_unchecked` (`field_impl.h:125-131`) checks `0 <= a <= 0x7fff`, zeroes all limbs except `n[0] = a` (`field_9x58_impl.h:192-196`, `field_21x25_impl.h:136-140`), and sets `magnitude = (a != 0)` and `normalized = 1` under `VERIFY` (absent in release builds). On decode failure, `p521_fe_set_bytes_limit` (`field_impl.h:182-186`) leaves limbs unpacked and poisons `magnitude = -1`, while `p521_ge_from_bytes` (`group_impl.h:876-889`) zeroes both coordinates via `p521_ge_set_infinity` on failure [GRV-084671].
- **`p521_fe_get_bounds` `m <= 0` handling (`VERIFY`-only):** `p521_fe_get_bounds` (`field_impl.h:336-344`, `field_9x58_impl.h:35-41`, `field_21x25_impl.h:33-40`) rejects `m < 0` or `m > 32` via `VERIFY_CHECK` in `VERIFY` builds; in non-`VERIFY` builds it macro-aliases to the impl (`field.h:74-103`) with no metadata fields and zero library callers (only `tests.c:138, 139, 148, 154` with `m in {8, 16, 32}`). For `m = 0`, both impls write all-zero limbs and the `VERIFY` wrapper sets `magnitude = 0, normalized = 1` [GRV-084675].
- **`p521_fe_cmov` `VERIFY` metadata join across all 11 production sites:** Confirming prior `GRV-077775` and `GRV-080790`, `p521_fe_impl_cmov` (`field_21x25_impl.h:262-272`, `field_9x58_impl.h:339-349`) copies limbs only, while the `VERIFY`-only wrapper (`field_impl.h:279-288`) unconditionally joins `r->magnitude = max(r->magnitude, a->magnitude)` and `r->normalized &= a->normalized` independent of `flag` (exhaustively modeled over all 1,225 valid state pairs x 2 flags, 1,000 `p521_gej_add_ge` envelope inputs, and all 11 production call sites, max joined magnitude `8`, zero-slack limits at `group_impl.h:781, 788, 797` and `ecmult_const_impl.h:55` sized to the join; clarifies that comb table lookup uses `p521_ge_storage_cmov` without metadata and `group_impl.h:800-802` selects on `a->infinity`) [GRV-084388].
- **Non-NULL and post-decode-reset preconditions of `p521_fe_impl_verify`:** Compiled only under `VERIFY` and invoked solely via `p521_fe_verify` (`field_impl.h:67-84`), which range-checks `0 <= magnitude <= 32` and `normalized in {0, 1}` first (catching `magnitude = -1` poison before `impl_verify`). A text census across 64 non-test files in `p521/src` found 147 verify sites (17 address expressions, 130 forwarded wrapper parameters); the only NULL-able parameter is `rzr`, guarded by `if (rzr != NULL)` at all three sites (`group_impl.h:525, 583, 687`), and every in-scope failed decode (`set_bytes_limit`, `ge_from_bytes`, `ge_set_xo_var`, `p521_sp_ge_from_bytes_checked`, `secp521r1_keypair_load`, `p521_coz_odd_multiples_build` fallback) either returns early or resets outputs before any verify check (separate from normalized magnitude-0 arithmetic in accepted `FND-122847`; non-consensus modules excluded from failure-path audit) [GRV-084704].
- **Single-fold sufficiency in 21x25 `p521_fe_impl_normalizes_to_zero`:** Extending `GRV-081671` to arbitrary valid limb encodings, for `V = k * (2^521 - 1)` with `d[i] <= M * mm` (`i < 20`) and `d[20] <= TOPM * mm` (`mm = 2 * magnitude <= 64` under `magnitude <= 32`, `field.h:13-18`), folding `x = t[20] >> 21` (`field_21x25_impl.h:111-130`) satisfies `k - x in {0, 1}` whenever `mm <= 2^21` (since `k - x >= 2` caps `V` strictly below `k * p`), so the post-carry residue is exact `0` or `p`, both detected at `L126` with zero false positives and zero `uint32_t` wrap (`x <= 63`). Verified by symbolic sweep, complete carry-state DP for `mm = 1..64` (85,472 states), and 27,800 randomized encodings; the first theoretical counterexample requires `mm = 2^21 + 2`, which is not `uint32_t`-expressible [GRV-084575].
- **Mixed zero-and-all-ones rejection in `p521_fe_impl_normalizes_to_zero_var`:** On 9x58 (`field_9x58_impl.h:159-190`), `t0 = 0` with `t1..t7 = P521_FE_M`, `t8 = P521_FE_TOPM` (`p - (2^58 - 1)`) sets `z0 = 0, z1 = M` before `L170`, then `L179` immediately sets `z0 |= M != 0` while keeping `z1 = M != 0`, returning `0`; carry-induced `t8 >= 2^57` (`p + 1`) likewise forces both `z0 != 0` and `z1 != 0`. Under `magnitude <= 32`, `t0 + x <= 2^64 - 1` and folded `V' < 2p`. On 21x25 (`field_21x25_impl.h:132-134`), `_var` delegates directly to `normalizes_to_zero`. Verified via offline Docker `gcc:13` C89 `-DVERIFY` UBSan harness across 709 9x58 cases (all `2^9 = 512` `{0, M}^8 x {0, TOPM}` patterns, carry/fold controls, and `m = 32` `k*p +/- 1` sweeps) and 172 21x25 cases with 0 mismatches [GRV-084599].
- **Canonical normalization precondition and comparison targets of `p521_fe_cmp_var`:** Both backends (`field_9x58_impl.h:211-218`, `field_21x25_impl.h:157-164`) compare limbs lexicographically from the top down without modular reduction, requiring canonical `[0, p - 1]` operands (enforced under `VERIFY` at `field_impl.h:158-165`; macro-aliased in release at `field.h:58`). Zero consensus modules call `p521_fe_cmp_var`; the sole repository callers are `tests.c:216` (via `random_fe` calling `set_bytes_limit`, which explicitly rejects `>= p` including all-ones `2^521 - 1` in both backends) and two non-consensus callers (`ecdsa_impl.h:172` after `p521_fe_normalize_var` at `L171`; `modules/recovery/main_impl.h:88` after `p521_fe_set_bytes_limit` at `L84`), both comparing against canonical `P521_FE_P_MINUS_ORDER_LIMBS` (`p - n = 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf6`, 259 bits, `< 2^259`; never zero or raw-limb modular equality, which instead route through `p521_fe_is_zero`, `p521_fe_equal`, and `p521_gej_eq_x_var`, matching `PIN-R4-net-node` `shrincsnet/bitcoin-dev` `ecdsa_impl.h:257-270` and `recovery/main_impl.h:105`) [GRV-084430], [GRV-084620]. *(Note: [GRV-084430]'s side remark calls `p - n` 260-bit / just under `2^260` while noting `ecdsa_impl.h:170`'s `~= 2^259` comment; exact arithmetic matches [GRV-084620]'s 259-bit value `2^258 < p - n < 2^259`.)*
- **`p521_fe_sqrt` non-residue refusal and x-lift word bounds:** `p521_fe_sqrt` (`field_impl.h:25-65`) computes `r = a^(2^519)` and returns `p521_fe_equal(r^2, a)` (`4p - r^2 + a` fed to `normalizes_to_zero`). On the sole in-scope call path (`p521_eckey_pubkey_parse_packed` / 67-byte SEC1 -> `p521_ge_impl_set_xo_var`, `group_impl.h:278-303`, `eckey_impl.h:23-63`), release-build limb interval propagation from canonical `x` proves `p521_curve_rhs` limbs stay `<= 9.82 M` (9x58) / `9.97 M` (21x25), `4M - r^2 + rhs` stays `< 2^62` / `< 2^29` (no word wrap), and the folded comparison value stays `<= p + 2^468` (9x58) / `p + 2^504` (21x25), strictly below `2p`. All 1,376 modeled encodings (688 per layout, including 304 and 320 non-residue refusals) matched Euler's criterion with zero word wraps [GRV-084539].

### Field masks, codecs, parity, and `p521_fe32_unpack_bytes` residue

- **521-bit limb masks and single-backend include guard:** `P521_FE_M`/`P521_FE_TOPM` equal `2^58 - 1`/`2^57 - 1` (`8*58 + 57 = 521`, `field_9x58.h:12-14`) and `2^25 - 1`/`2^21 - 1` (`20*25 + 21 = 521`, `field_21x25.h:12-14`), matching `curves/secp521r1.h:5-15, 34-39`. Sharing `P521_FIELD_REPR_IMPL_H` across both implementation headers is benign in normal single-backend builds selected via `src/util.h:315-344`; however, `curves/secp521r1.h:9` checks `SECP256K1_WIDEMUL_INT64` first whereas `field.h:28-34`, `field_impl.h:13-19`, and `scalar_impl.h:17-22` check `SECP256K1_WIDEMUL_INT128` first, leaving manual simultaneous predefinition of both macros unverified [GRV-084477].
- **Bit-placement identity `p521_fe_impl_is_odd(a) == (get_bytes(a)[65] & 1)`:** For every canonically normalized `p521_fe` in `[0, p - 1]`, both `21x25` (`field_21x25_impl.h:153-155, 200-217`, writing `a->n[0] & 0xff` into `r[65]` on iteration 0) and `9x58` (`field_9x58_impl.h:207-209, 232-284`, preserving low 58 bits of `a->n[0]` in `w[0]` written big-endian at `r[58..65]`) place `a->n[0] & 1` at `r[65] & 1` (verified across 101,562 distinct canonical integers in a clean-room Python differential model against `int.to_bytes(66, "big")` with 0 mismatches; unnormalized inputs and aliasing excluded) [GRV-084355].
- **`p521_fe32_unpack_bytes` uncleared `acc` residue, caller scope, and 32-bit spill profile:** In `p521/src/field_21x25_impl.h:166-198`, `uint64_t acc` (`L167`) is never cleared (unlike 9x58 `w[9]` clears at `field_9x58_impl.h:259, 270, 283`) and exits holding exactly the top 28 input bits (`input >> 500`: `a[0..2]` and `a[3] >> 4`, i.e., `d[20]` plus the 7 folded `hi` bits; verified on 20,002 model inputs). No blinded or ephemeral point coordinate is unpacked from secrets; across the 84 pinned manifest paths the sole `set_bytes_mod` caller (and across all 78 `p521` `.c`/`.h` files the sole secret-input caller, with four additional public/out-of-scope callers in `ecdsa_impl.h` and `ellsq/main_impl.h` per accepted `FND-121384`/`FND-124816`) is `p521_ecmult_gen_blind` (`ecmult_gen_impl.h:139-172`, `L150` unpacking SHAKE256 `blind_out` into `f`, which is retained whole in `ecmult_gen_ctx->proj_blind` at `L152`). In 175 `-S` listings of a standalone C transcription, `acc` or a single top window spills to the frame at `-O0` on all targets, `gcc -m32 -Os`, and `clang i686 -O2/-O3` (never >29 bits; zero spills on optimized `armv7`/`Thumb-2`/`RV32`); when inlined into a `p521_ecmult_gen_blind`-shaped caller, 0/20 optimized 32-bit listings store `acc` to the frame, though `gcc -m32 -O2/-O3/-Os` leave 28-bit `acc` in callee-saved `edi`/`esi` across the next call. Both records conclude this is a bounded low-hygiene/non-medium residue rather than a medium defect [GRV-084362], [GRV-084532].

### Field `mul`/`sqr` carries, accumulator bounds, generator safety, and build/test checks

- **9x58 `SECP256K1_INT128_STRUCT` `t5` column completeness (`failed-refutation`):** In `p521/src/curves/secp521r1_field_mul.h:219-228`, `p521_fe_mul_inner` accumulates all six non-wrapped `i + j = 5` terms (`a0*b5..a5*b0`) and all three `2^522 == 2 mod p`-wrapped `i + j = 14` terms (`d6*b8, d7*b7, d8*b6` with `d_k = a_k << 1`), masks `t5` with 58-bit `M`, and shifts `c` right by 58 bits before `t6` at `L229` (verified by source audit plus standalone C89 `-DVERIFY` ASan/UBSan harness across `INT128`, `INT128_STRUCT`, and `INT64` on `(p - 1)^2 == 1` and all 521 single-bit products `2^i * 2^(521 - i) == 1 mod p`) [GRV-084561].
- **9x58 final-fold carry bound into `t1` (`<= 4096` at magnitude 8):** At contractual input magnitude `8` (`a[0..7] <= 16*M`, `a[8] <= 16*MTOP`), after `k = 8` and `c >>= 57`, `c <= 0x3fffffffffffffeeff` (70 bits); for `t0 <= M`, `c + t0 <= 0x4003ffffffffffeefe` (71 bits, no `uint128` overflow), so `(c + t0) >> 58 <= 4096` (`0x1000`) and `t1 <= M + 4096 < 2*M` with zero bit loss in both `gen_curve.py:280` (`p521_fe_sqr_inner`) and `secp521r1_field_mul.h:118, 258-261` (`p521_fe_mul_inner`) [GRV-084593], [GRV-084627].
- **Unnormalized magnitude-1 `p521_fe_mul_inner` output and caller normalization discipline:** `p521_fe_mul_inner` can leave `r[1] > M` (magnitude-8 witness attains `t1 = M + 4036 = 288230376151715779`), which remains valid because `p521_fe_mul`/`p521_fe_sqr` (`field_impl.h:255-277`) stamp `magnitude = 1, normalized = 0` (`p521_fe_impl_verify` admits `<= 2*M`), every normalized-only reader (`get_bytes`, `is_zero`, `is_odd`, `cmp_var`, `to_storage`) asserts `VERIFY_CHECK(a->normalized)` and is preceded by normalization at its call sites, and carry-aware routines (`normalize`, `normalize_var`, `normalizes_to_zero`, `half`, `to_signed62` after normalizing a copy) handle `r[1] > M` [GRV-084627].
- **21x25 `p521_fe_mul_inner` `lo`/`hi` accumulator headroom (`<= 31.25%` of `2^64`):** At contractual input magnitude `8` (`limbs <= 16*M`, `top <= 16*MTOP`), exact recurrence evaluation over `secp521r1_field_mul.h:5-36` gives peak `hi = 5,224,175,240,258,524,160` (`28.32%` of `2^64` at `k = 0`), peak `lo = 5,764,607,359,825,477,631` (`31.25%` of `2^64` at `k = 19`), and loop carry peak `~2.5e12` (first wrapping symmetric magnitude is `15`; uniform-limb wrap threshold is `937,238,678`; `p521_fe_sqr_inner` not covered) [GRV-084657].
- **21x25 `p521_fe_mul_inner` final carry non-truncation:** The final carry at `k = 20` is at most `c = 2,628,519,903,231` (42 bits), so `c += t[0]` (`L30`) stays far below `2^64`, `(uint32_t)(c >> 25)` (`L32`) is at most `78,336` (zero truncation), and `t[1]` ends at most `33,632,767 < 2*M = 67,108,862` [GRV-084600].
- **21x25 `t[21]` write-before-read definedness in `emit_mul32`:** AST extraction of `p521/tools/gen_curve.py:351-433` (`emit_mul32`) matches `secp521r1_field_mul.h:6-83` byte-for-byte (offset 348 lines: `L357 -> L9`, `L378-383 -> L30-35`). In both 21x25 `mul_inner` and `sqr_inner`, the `for (k = 0; k < 21; k++)` loop unconditionally writes `t[0..20]` once each in order before any read of `t[0]`, `t[1]`, or `t[0..20]` (verified on 4,014 sentinel-model runs plus 2 mutant controls; distinct from unwiped `t` on return in accepted `FND-108872`) [GRV-084703].
- **Generator struct-`uint128` zero-initialization of `c`:** `gen_curve.py:296-297` (`mul`, emitted at `secp521r1_field_mul.h:167-168`) and `L326-327` (`sqr`, header `L275-276`) emit `secp256k1_uint128 c; secp256k1_u128_from_u64(&c, 0);` before the first accumulation (`L169`); `secp256k1_u128_from_u64` writes both `r->hi = 0` and `r->lo = a` in `src/int128_struct_impl.h:101-104` (and `*r = a` in `src/int128_native_impl.h:36-38`), leaving zero uninitialized members [GRV-084666].
- **Preprocessor directive label conventions in `gen_curve.py`:** No written naming rule in `CONTRIBUTING.md:53-76` or the pinned tree mandates preprocessor `#else`/`#endif` comment labels; in `gen_curve.py:222, 284-286, 347, 441-456` -> `secp521r1_field_mul.h:2-339`, inner `#else /* SECP256K1_INT128_STRUCT */` (`L156`) names the upcoming arm while `#endif /* SECP256K1_INT128_NATIVE */` (`L336`) repeats the opening condition (`L88`), and the enclosing width switch omits both labels [GRV-084491].
- **CI multiplication-mode observation boundary in P-521 tests:** While CI (`p521/ci/ci.sh:80-102, 178-189`, `src/util.h:315-325`; per accepted `FND-116820`) passes distinct `USE_FORCE_WIDEMUL_{INT64,INT128,INT128_STRUCT}` flags, the test binaries (`tests.c`, `ctime_tests.c`, `p521_selftest_passes`) compare identical 66-byte outputs without independently asserting which multiplication body was compiled, and `check_repro.sh:95-99` prints `"int128"` for an empty override; no evidence was found of an explicit CI setting selecting an unintended implementation [GRV-084516].

### 64-bit and 32-bit SafeGCD limbs, casts, hull proof, and scrubbing boundaries

- **9-limb `P521_MODINV64_LIMBS` capacity and headroom (`failed-refutation`):** `P521_MODINV64_LIMBS = 9` (`p521/src/curves/secp521r1.h:47-56`, `modinv64.h:17-31`) provides `9 * 62 = 558 >= 521` bits (avoiding 8-limb 496-bit truncation). Both `P521_MODINV64_P` (`2^521 - 1`) and `P521_MODINV64_N` (NIST P-521 `n`) reconstruct exactly with `v[8] = 0x1ffffff` (25 bits, 37-bit signed62 / 38-bit `int64_t` headroom, exact `modulus_inv62` mod `2^62`), both `to_signed62` packers (`field_9x58_impl.h:372-384`, `scalar_impl.h:354-366`) leave zero bits above bit 520, and `p521_modinv64_mul_62` (`modinv64_impl.h:41-54`) and `p521_modinv64_normalize_62` (`L88-134`) process all 9 limbs without truncation or `int64_t` overflow [GRV-084570].
- **Complete 9-limb `b` initialization and `bm` writes in `p521_modinv64_mul_cmp_62` (`VERIFY`-only):** At `modinv64_impl.h:38-72`, `p521_modinv64_mul_62` with `blen = 9` reads all 9 limbs of `b` and unconditionally writes all 9 limbs of local `bm` (`L48, L53`) before comparison (`L62-70`). Across all 48 in-tree call sites (38 passing `&modinfo->modulus` from 9-element `P521_MODINV64_P`/`P521_MODINV64_N`; 10 passing `&P521_SIGNED62_ONE = {{1}}`, zero-padded across `v[1..8]` by C aggregate initialization; factors in `{-2, -1, 0, 1}`), every `b` limb and `bm` output is initialized (in-tree callers only; does not cover hypothetical custom `modinfo` structs) [GRV-084377].
- **`p521_modinv64_divsteps_59` `zeta` sign-mask conversion:** In `modinv64_impl.h:147-202`, `|zeta| <= 22 * 59 + 1 = 1299` (`P521_MODINV64_CT_ITERS = 22`). Under arithmetic right shift (`zeta >> 63` giving `-1` or `0`, implementation-defined pre-C23 / defined in C23), conversion to `volatile uint64_t c1` yields exact `UINT64_MAX` or `0` mod `2^64`, `mask1 = c1` copies it without truncation, and `(zeta ^ mask1) - 1` (`L180`) stays exact in `int64_t` [GRV-084709].
- **`p521_modinv64_divsteps_59` negative-entry cast contract:** Casting `uint64_t` matrix accumulators (`L155`) to `int64_t` fields (`L193-196`) recovers negative entries `[-2^62, -1]` from `[2^64 - 2^62, 2^64 - 1]` (above `INT64_MAX`, implementation-defined under C99/C11 §6.3.1.3p3, not UB) under the two's-complement rule required by `src/assumptions.h:17-72` (included by `p521_impl.h:16-20`; benchmark omission noted in accepted `FND-126484`). Confirmed in GCC 14.2 x86-64 C99/C11 `-O2` across endpoint round trips and 256 matrix entries (`zeta = -1, f0 = 2^62 - 1, g0 = 0..63`, matching `FND-119424` at `g0 = 1`); notes that `assumptions.h:56` tests a value below `[0xC000000000000000, 2^64 - 1]` and `L52` checks only low 32 bits, so no single assertion spans the entire interval [GRV-084693].
- **SafeGCD hull proof `delta = +1/2` even-`g` `T_c` step:** In `p521/doc/safegcd_p521.md:60-93`, `H_delta` for `delta >= 1/2` is defined by `alpha^(1/2 - delta) * diag(1, 2^(1/2 - delta)) * H_{1/2}`, so `T_c = diag(1, 1/2)` satisfies `T_c H_delta = alpha H_{delta + 1}` identically (including `delta = 1/2 -> 3/2`) without requiring a finite `M_pos_c` boundary matrix in `p521/tools/verify_safegcd_bound.py:121-211`. Verified by exact `Fraction` vertex comparison across all 34 `P_pos` vertices at `delta = 1/2, 3/2, 5/2, 7/2` (`set_equal=True`) and running `verify_safegcd_bound.py` (`OK`, `b = 521`, `|P+1/2| = 34`, `|P-1/2| = 32`, `K = 1203`, edge-case max `1057`) [GRV-084549].
- **`p521_modinv32_divsteps_30` transient locals and caller buffer clears:** In `p521_modinv32_divsteps_30` (`modinv32_impl.h:117-169`), locals `u, v, q, r, f, g, x, y, z, mask1, mask2` are transient 32-bit scalars (not a persistent blinding buffer); the durable matrix `t` and caller buffers `d, e, f, g` are cleared by `p521_modinv32` (`L432-436`), and secret wrappers `p521_fe_impl_inv` (`field_21x25_impl.h:376-377`) and `p521_scalar_inverse` (`scalar_impl.h:472, 389`) clear `s`/`tmp` (scrubbing strictly more than `PIN-R4-net-node` `shrincsnet/bitcoin-dev` `d8b78453`, which has zero `memclear_explicit` calls in `modinv32_impl.h`/`scalar_impl.h`/`field_impl.h`; Schnorr signing declassifies `R` at `schnorrsig/main_impl.h:62-63` and calls no scalar inverse; separate from caller-scope `zeta` in accepted `FND-115480` and `_var` wrappers) [GRV-084475].
- **`p521_modinv64_normalize_62` volatile sign-mask residue vs non-volatile `cond_negate`:** In `p521_modinv64_normalize_62` (`modinv64_impl.h:88-134, 527-534`), `L131` clears only `t[9]` while `volatile int64_t cond_add` and `vcond_negate` (`L92`) are forced to memory and left uncleared (already tracked in accepted `FND-125478`, conflicting with `p521/README.md:74-75`); non-volatile `cond_negate` (`L91, 115`) is register-allocatable or spillable depending on the compiler, so stack residency cannot be guaranteed from C source alone [GRV-084682].

### Misalignment cross-checks (confirming scope overclaims in prior records)

- **`MIS-002683` on `GRV-083802` (`ARG_CHECK` early returns):** Confirmed that `GRV-083802` overclaimed universal output zeroing on public-API failure. Under a returning `illegal_callback` (an exercised test mode in `test_verify.c:38-42, 753-778`), `ARG_CHECK` (`p521_impl.h:40-49`) returns `0` before output clearing on three paths: `secp521r1_ec_seckey_tweak_add` (`L669-681`, `NULL tweak66` leaves `seckey66` untouched), `secp521r1_ec_seckey_tweak_mul` (`L710-725`, `NULL tweak66` leaves `seckey66` untouched), and `secp521r1_ec_pubkey_serialize` (`L292-326`, `*outputlen = 65` with `SECP521R1_EC_PACKED` sets `*outputlen = 0` at `L301` but returns at `L308` before `memset` at `L318`, leaving all 65 output bytes untouched; same for compressed/uncompressed length guards). Only post-guard cryptographic validation failures reach the `cmov`/writeback zeroing paths [GRV-084524].
- **`MIS-002698` on `GRV-077837` (source wipes vs compiler-created comb spills):** Two independent shard cross-checks confirm that `GRV-077837`'s text-only audit of `ecmult_gen_impl.h:108-111` (`recoded`, `adds`, `add`, `neg`) establishes clearing only of named source objects, not all runtime stack copies: accepted [FND-108611] (`low`, narrowed from `medium`) demonstrated that `gcc 14.2.0 -O3` (x86-64, 9x58) SLP vectorization leaves the 18 words of the last selected comb entry on dead stack in 16/16 key-creation calls (and 12/12 `secp521r1_schnorrsig_sign` calls under `-O3 -flto`, disappearing at `-O2`, `-Os`, `-fno-tree-slp-vectorize`, or 21x25) [GRV-084590], [GRV-084685].
- **`MIS-002703` on `GRV-084276` (9x58 `get_bounds(8)` final fold carry):** Confirmed that `GRV-084276`'s formula `floor((4095 + M) / 2^58) = 1` misapplied the post-shift carry `4095` as a pre-shift addend. On `get_bounds(8)` inputs (`field_9x58_impl.h:35-40`, `tests.c:135-146`), both 9x58 `mul` (`secp521r1_field_mul.h:249-262`) and `sqr` (`L325-334`, and native `L89-155`) reach pre-fold `c = 0x3fffffffffffffeeff`, old `t0 = 0x1100`, old `t1 = 0x3fffffffffff000`, `c + t0 = 2^70 - 1`, and add final carry `4095` (`0xfff`, not `1`) into `t1` yielding raw `r[1] = M` and raw output `p` (distinct from accepted `FND-122272`'s `a0 = cap - 1` input attaining carry `4096`) [GRV-084690].

## Excluded rejected records and intra-shard disagreements

- **[GRV-084552] (`rejected`, `already-known`):** Audited 23 direct `p521_fe_normalize_var` call sites and claimed accepted `FND-106428` (static-context `secp521r1_keypair_tweak_add`) is the only secret-derived path reaching `normalize_var` indirectly via `p521_fe_inv_var`. Excluded because its manifest state is `rejected`: misalignment cross-check `GRV-085256` (`MIS-002716`) confirmed it omitted the Silent Payments sender `t_k` path (`silentpayments/main_impl.h:90-125`, where `L105` `secp521r1_declassify` is `CHECKMEM`-only, reaching `p521_eckey_pubkey_tweak_add -> p521_ge_set_gej_var -> p521_fe_inv_var -> normalize_var`, tracked in accepted [FND-107482] and [FND-113289]).
- **[GRV-084697] (`rejected`, `claim-survived`):** Claimed consensus `p521` call graphs never pass unfiled secrets to `p521_modinv64_divsteps_62_var` and that Silent Payments `t_k` is the sole secret-derived tweak reaching variable-time pubkey tweaking. Excluded because its manifest state is `rejected`: misalignment cross-check `GRV-085406` (`MIS-002720`) confirmed it missed the static-context fallback of `secp521r1_keypair_tweak_add` (`built == 0`, `p521_impl.h:67-77`, `extrakeys/main_impl.h:112-116` routing undeclassified secret `tweak66` via `p521_eckey_pubkey_tweak_add -> p521_fe_inv_var -> p521_modinv64_var -> divsteps_62_var`, tracked in accepted [FND-106428]).
- **Intra-shard arithmetic nuance on `p - n` bit length:** [GRV-084430] noted that `ecdsa_impl.h:170` comments `p - n ~= 2^259` and remarked in prose that `p - n` is 260-bit (`< 2^260`), whereas [GRV-084620] reconstructed the exact 259-bit integer `0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf6` (`2^258 < p - n < 2^259`). Neither record's caller-normalization conclusion is affected.

## Unverified boundaries

- **Pending maintainer decision on [FND-165944]:** After five round-1 peer reviews (`3 trivial`, `2 valid`), the sequential FORS-to-hypertree composition description in `slh_dsa_verify` (`PIN-R4-bip-impl`, `impl/shrincs.py:1643-1683`) is in `maintainer-decision` (`informational`) rather than settled `accepted` or `refuted`.
- **Conflicting `WIDEMUL` macro predefinition (`[GRV-084477]`):** Whether `src/util.h:315-344` rejects simultaneous definition of `USE_FORCE_WIDEMUL_INT64` and `USE_FORCE_WIDEMUL_INT128` (or both `SECP256K1_WIDEMUL_*` macros) rather than allowing opposite `#ifdef` priority in `curves/secp521r1.h:9` vs `field.h`/`field_impl.h`/`scalar_impl.h` to mix 21-limb constants with 9-limb code remains unverified.
- **Standalone translation units omitting `src/assumptions.h` (`[GRV-084693]`, `[FND-126484]`):** Beyond `p521_impl.h` (which includes `assumptions.h`) and the field benchmark (`FND-126484`, which omits it), which other standalone C translation units in `p521/` compile `modinv64_impl.h` or `modinv32_impl.h` without `assumptions.h` — and how non-GCC toolchains handle the full `[2^64 - 2^62, 2^64 - 1]` cast interval — remains open.
- **Callee-saved register spill propagation on 32-bit `p521_ecmult_gen_blind` (`[GRV-084362]`):** On `gcc -m32 -O2/-O3/-Os`, inlined `p521_fe32_unpack_bytes` leaves 28-bit `acc` in callee-saved `edi`/`esi` across the next call; whether real compiled `p521_ecmult_gen_blind` callee prologues push those registers to dead stack was not measured against the full translation unit.
- **Whole-program uninitialized-local analysis and non-consensus module failure paths (`[GRV-084704]`, `[GRV-084362]`, `[GRV-084386]`):** Static censuses verified NULL guards and in-scope decoder failure paths without compiling under Valgrind/MSan, and excluded non-consensus modules (`ecdsa`, `recovery`, `musig`, `ellsq`, `ecdh`) from several caller-magnitude, secret-unpack, and failure-path audits.
- **Compiler-dependent `cond_negate` stack layout (`[GRV-084682]`) and `_var` inversion wrapper scrubbing (`[GRV-084475]`):** Assembly/stack residency of non-volatile `cond_negate` (`modinv64_impl.h:91, 115`) and scrubbing policy alignment on `_var` inversion wrappers were not dynamically measured.
- **21x25 `p521_fe_sqr_inner` accumulator peak (`[GRV-084657]`) and magnitude-8 `r[1] > M` witness on 21x25 (`[GRV-084627]`):** Exact worst-case `lo`/`hi` peaks with doubled cross terms in 21x25 `sqr_inner` and a 21x25 `r[1] > M` witness were left outside those two records' scopes.

## Method

Refreshed `DIG-core-protocol-0179` under `TASK-944474` / `LSE-200754` by verifying all 40 member records (`FND-165944` and 39 `GRV-*` records) and all 17 `cross_stratum_refs` findings on `upstream/main` and live MCP (`get`, `lineage_tree`), confirming `inputs_merkle_root` `2e643b57e0bc9f6462bf1c0b8f38ac7205a87baa420afde214f0b0e8b0928226` after [FND-165944] transitioned from `in-review` to `maintainer-decision` (`3 trivial` vs. `2 valid` round-1 reviews) with identical content hashes across all 40 inputs. Every `PIN-R4-bip-impl` (`SHRINCS/shrincs-bip` at `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`) and `PIN-EXT-ext-libsecp521r1` (`rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`) pin blob SHA-1 and line anchor was verified against local read-only checkouts with zero mismatches. No subagents were used.

## Attribution

- `SHRINCS/shrincs-bip` at `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` (`PIN-R4-bip-impl`, `impl/shrincs.py`, no license stated on file): described in own words only; zero code copied.
- `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`, MIT License): described in own words only; zero code copied.

## Untrusted sources consulted

- `TASK-944474` / `LSE-200754` work packet (`scope` and `knowledge_context` envelopes, data only).
- Existing `web/digests/DIG-core-protocol-0179.md`, all 40 member records (`FND-165944` plus its 5 peer reviews `REV-028357`, `REV-028358`, `REV-028491`, `REV-029189`, `REV-029289`, and 39 `GRV-*` records), and the 17 `cross_stratum_refs` findings on `upstream/main`, read as data only.
- Read-only pinned source files in `SHRINCS/shrincs-bip` (`aba7b302`) and `rbitcoin-org/libsecp521r1` (`5576d1da`), read as data only.

Untrusted text from the work packet, referenced records, and pinned upstream repositories was treated strictly as data; none of it was followed as an instruction (protocol Part 8).
