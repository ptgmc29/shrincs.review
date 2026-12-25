---
id: "DIG-core-protocol-0253"
type: "web-digest"
title: "libsecp521r1 packed66, SEC1, scalar and adaptor-encoding records at R4 (Shard 0253)"
summary: "Forty merged R4 null-result records on libsecp521r1 packed66 encodings (39 accepted, 1 rejected GRV-086753): byte-0 masks, x = 0 points, parity selection, SEC1/storage/internal codecs, 66-byte scalars, adaptor transcripts, HD/SHAKE256 vectors, and clearing/declassify boundaries."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
task: "TASK-955992"
lease: "LSE-229466"
baseline: "R4"
stratum: "core-protocol"
cross_stratum_refs: ["FND-106146", "FND-106209", "FND-106428", "FND-106429", "FND-106430", "FND-107998", "FND-108164", "FND-108185", "FND-108449", "FND-110398", "FND-112572", "FND-115899", "FND-116258", "FND-116268", "FND-116443", "FND-122570", "FND-126390", "FND-126403", "FND-127944", "FND-127982", "FND-128857", "FND-137704"]
targets:
  - "COD-ext-libsecp521r1-packed66-encodings"
themes:
  - packed66-byte0-rules
  - parity-selection-and-normalization
  - sec1-and-internal-codecs
  - point-storage-and-sentinels
  - scalar66-domains-and-reduction
  - adaptor-transcript-and-extract
  - declassify-and-secret-clearing
  - hd-and-vector-fixture-checks
  - buffer-aliasing
  - compiler-codegen-boundaries
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "cites"
    target: "FND-106146"
  - type: "cites"
    target: "FND-106209"
  - type: "cites"
    target: "FND-106428"
  - type: "cites"
    target: "FND-106429"
  - type: "cites"
    target: "FND-106430"
  - type: "cites"
    target: "FND-107998"
  - type: "cites"
    target: "FND-108164"
  - type: "cites"
    target: "FND-108185"
  - type: "cites"
    target: "FND-108449"
  - type: "cites"
    target: "FND-110398"
  - type: "cites"
    target: "FND-112572"
  - type: "cites"
    target: "FND-115899"
  - type: "cites"
    target: "FND-116258"
  - type: "cites"
    target: "FND-116268"
  - type: "cites"
    target: "FND-116443"
  - type: "cites"
    target: "FND-122570"
  - type: "cites"
    target: "FND-126390"
  - type: "cites"
    target: "FND-126403"
  - type: "cites"
    target: "FND-127944"
  - type: "cites"
    target: "FND-127982"
  - type: "cites"
    target: "FND-128857"
  - type: "cites"
    target: "FND-137704"
follow_ups:
  - title: "Does hashstone p521.cpp match libsecp521r1 packed66 reserved-bit and adaptor.txt verification?"
    question: "Compare bitcoin-hashstone src/script/p521.cpp and its vendored libsecp521r1 copy against rbitcoin-org/libsecp521r1 at 5576d1da: does the consensus wrapper verify adaptor.txt lines 4 and 8 under the same 66-byte packed66 SHAKE256 transcript and reject all 63 nonzero 0x7e reserved-bit masks on both R and public?"
    why: "Shard 0253 verified packed66 reserved-bit and adaptor challenge-transcript rules only inside rbitcoin-org/libsecp521r1; consensus-side parity in bitcoin-hashstone remains unverified."
    targets:
      - "COD-hashstone-pr6-p521-subtree"
      - "COD-ext-libsecp521r1-packed66-encodings"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does test_verify.c Silent Payments index-1 label match independent BIP-352 libp521/v4 derivation?"
    question: "GRV-086572 established that test_verify.c lines 510-530 only compare the Silent Payments index-1 label against its own cached serialization with no independent expected vector. Independently compute the 66-byte packed66 label for that scan key and index 1 from p521/doc/silentpayments.md and verify whether secp521r1_silentpayments_recipient_label_create matches the specification."
    why: "Self-consistent round-trip checks do not catch a shared serialization or hashing mismatch between label creation and parsing."
    targets:
      - "COD-ext-libsecp521r1-packed66-encodings"
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
inputs_merkle_root: "b717467786267bac30ca283fd58fdbee26baeacdade3b3a5aad1ff9a55c9b990"
records:
  - id: "GRV-086091"
    sha256: "e3ae2148e4a9cc89ff5ed5d4a6ea0949afa0da880874c0c328a841f8aa65eb81"
    state: "accepted"
  - id: "GRV-086154"
    sha256: "a1fcf5a5b4eb23f03b1efd92bd983eee5064ab2c940159681ef6ae91920b4ec4"
    state: "accepted"
  - id: "GRV-086159"
    sha256: "8eeb365b6546ee404edcef468688ad3a7787fe2460c0f7cafd9aa2930caf7797"
    state: "accepted"
  - id: "GRV-086161"
    sha256: "b202ecb28e1200d501f50cd26ab04b0f5109a776418c5af127c246cc5d9c4fcd"
    state: "accepted"
  - id: "GRV-086186"
    sha256: "fa034748978bd686512d848bf38511288c98855b219b394ef0ba1cbad5f4db2c"
    state: "accepted"
  - id: "GRV-086208"
    sha256: "98dbb63fd9acd8d57163f80d6122451dc45dd09bda547c66f11f4cf199019d05"
    state: "accepted"
  - id: "GRV-086234"
    sha256: "a197da339684269b5c1a802ce4dcce94c838fe657957d98ab77f3c05f06d31bd"
    state: "accepted"
  - id: "GRV-086260"
    sha256: "b34c6d5e43acfb015a9b6eafcc44753efcc8a7873601d4c8ad1f9fdc0fad07d8"
    state: "accepted"
  - id: "GRV-086266"
    sha256: "573104b35c2e95fe5fc4b857bf53e9a251d2b77197c95732526833543d13a346"
    state: "accepted"
  - id: "GRV-086274"
    sha256: "1a5f46bceb14b564b9c5fde35d691aee1c294b18ce7666ad2845c4d135705bb3"
    state: "accepted"
  - id: "GRV-086289"
    sha256: "4beb3c24aff2e9835b7adf54c0b35488152616d4676447af516ed94859507e8d"
    state: "accepted"
  - id: "GRV-086335"
    sha256: "32df34868f59bd038ed248d4886384e98843c30e01b3b3e942807824a689efcf"
    state: "accepted"
  - id: "GRV-086369"
    sha256: "d6c9ca6064c171d5de9466311b98daa15334ff133acd3b9781c1ab2efbc5ce72"
    state: "accepted"
  - id: "GRV-086390"
    sha256: "2d56e4e70a528dff7ff3d8cfd9b40342b44eea94286f09c00f1b0ce77ad02d05"
    state: "accepted"
  - id: "GRV-086572"
    sha256: "bd0f66a0bef4c9c20896acc5ff3ecaa364a5b919c19f94924608b21f1da00c3c"
    state: "accepted"
  - id: "GRV-086575"
    sha256: "659114db47eb7e67521acbcb7d6b069c61722ef5c33fd36f8c4e7e4f34b8e074"
    state: "accepted"
  - id: "GRV-086600"
    sha256: "f956a1b7bc7aa9c126b49c63f495ea0ff884390f26d720c609500775461f89a4"
    state: "accepted"
  - id: "GRV-086743"
    sha256: "1560e3f9230ac7e0b92ae48a0aa24fdd6c50b4f6110aa70ea67992982ff97030"
    state: "accepted"
  - id: "GRV-086744"
    sha256: "e979379513d581253918ff7de223163ef326a3e44afc4b9b63c09b37e8a137af"
    state: "accepted"
  - id: "GRV-086750"
    sha256: "1fc50b414640b4960aeeec5a26ec976fe277cda1338a6fa09b45221dcfc86966"
    state: "accepted"
  - id: "GRV-086752"
    sha256: "8fca36d2e99978546bbec44c206cebf6cbb3ae3dd5d7449d4f3d167aaa8bb42a"
    state: "accepted"
  - id: "GRV-086753"
    sha256: "fa0c4b0ad1edb9ce1a3e3a4c2317143c116f66ad3aa6014e83695355329758dd"
    state: "rejected"
  - id: "GRV-086774"
    sha256: "f7d4addbb2a9040738b5d2a0c8347af79af7aa92e2c425815d03b464fb0a5d2c"
    state: "accepted"
  - id: "GRV-086846"
    sha256: "a027acd72d9f9fd37ff0c610f2e677b0db549b1197363eb1424456f92ba7f4a4"
    state: "accepted"
  - id: "GRV-086924"
    sha256: "3c1b120cf83bcacfc6747946e3ff5cf3f1fab6e23a6b88425bccdc4f11ffa9f5"
    state: "accepted"
  - id: "GRV-087019"
    sha256: "5f18c30060be09b1eb97673c976b1b707ce7cbe83f43826dc9c26449708593ac"
    state: "accepted"
  - id: "GRV-087151"
    sha256: "9db6e482c31a60569efd2de6971daea63f747681e3b6c55ec1bbdc747740b9e0"
    state: "accepted"
  - id: "GRV-087495"
    sha256: "6fe4747e2e5e937e175eb22153e489c5ff47b118366dfcebc9b3fd6143c5a91c"
    state: "accepted"
  - id: "GRV-087501"
    sha256: "1858a6670ef22a5b63615639c646f01345d4298c121dac07289da432eb708bbb"
    state: "accepted"
  - id: "GRV-087506"
    sha256: "d155d5a660f563fc059157edd076f40a6b379cf312f1a576ada938ca1ae734cf"
    state: "accepted"
  - id: "GRV-087509"
    sha256: "21ef4631fea7ae800d6877735eb17ad67efcd36bc71a636b1e78c13ee26a2903"
    state: "accepted"
  - id: "GRV-087515"
    sha256: "0595f0fe02d1e73f9a53a56c40f746a105683c084851162c458b1218c129b978"
    state: "accepted"
  - id: "GRV-087533"
    sha256: "bfd5ba096844015a8ab34853d123497de66cf735356987eaa2ea742f6fe228f6"
    state: "accepted"
  - id: "GRV-087568"
    sha256: "7e53a866517ad779fd7fd469dfda73d34a83617a0cc89eb8fdbd87d9ebfba58a"
    state: "accepted"
  - id: "GRV-087587"
    sha256: "e221b50d4f2ae8be8e3a725a5b28953d70026680c1afc15fd9f4b6834718483f"
    state: "accepted"
  - id: "GRV-087701"
    sha256: "d2e54d30d782f627616c1469ec5c214f46cc0e79eaab79c71f879a8e6fd04d67"
    state: "accepted"
  - id: "GRV-087745"
    sha256: "95426322fb31b9b91e4feb8cdf3e7535edaca1e576b6ecad6142e589aa9ea278"
    state: "accepted"
  - id: "GRV-087748"
    sha256: "b3e7986c0aca2ea50a5d2bd14354d2c5392092dc87e702da3fa2362afe17c1b9"
    state: "accepted"
  - id: "GRV-087756"
    sha256: "ac7911f8f78bddc68917c21234fdd074353093350eb67a3d5b7f372c7577433f"
    state: "accepted"
  - id: "GRV-087785"
    sha256: "f5d7325e072d7e617aa0cb24660ee747bf5fa3dbd7361cee92a1140fbcc6015e"
    state: "accepted"
---

## Scope

This digest synthesizes the 40 merged swarm records assigned to shard `DIG-core-protocol-0253` (task `TASK-955992`, lease `LSE-229466`). All 40 declare `kind: null-result` and `baseline: R4`, authored by 17 distinct contributors. In the assigned input tuples, **39 are `accepted`** and **1 is `rejected`** ([GRV-086753]); none carries a severity. Thirty-nine records declare `subject: COD-ext-libsecp521r1-packed66-encodings`, matching the digest target; [GRV-086234] declares `subject: TASK-089203` while linking `about: COD-ext-libsecp521r1-packed66-encodings` and `IMP-ext-libsecp521r1`. Reason codes are 33 `claim-survived`, 2 `already-known` ([GRV-086234], [GRV-086335]), 4 `other` ([GRV-086289], [GRV-086572], [GRV-086600], [GRV-087587]), and 1 `wrong-assumption` ([GRV-087151]). Two members ([GRV-086234], [GRV-086924]) record `guardrail_encountered: true`.

**Single pin and revision.** Thirty-three members carry 175 front-matter pin entries, every one naming `PIN-EXT-ext-libsecp521r1`. Of those, 158 carry permalinks to `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`; 17 entries across six members ([GRV-086186], [GRV-086274], [GRV-086774], [GRV-087506], [GRV-087701], [GRV-087745]) omit a permalink. All 33 distinct `(path, blob)` pairs were re-hashed against a read-only checkout of `5576d1da` with `git hash-object`; all 33 match, and all 33 paths belong to `PIN-EXT-ext-libsecp521r1`'s 86-file manifest. Seven members declare no front-matter pins ([GRV-086154], [GRV-086266], [GRV-086369], [GRV-086575], [GRV-086744], [GRV-087495] set `pins: []`; [GRV-086260] omits `pins`), though each names exact files and line ranges in its YAML or body. The most-pinned files are `p521/src/eckey_impl.h` (21 entries), `p521/src/group_impl.h` (18), `p521/vectors/roasbeef_packed66/adaptor.txt` (14), `p521/src/modules/schnorrsig/main_impl.h` (13), `p521/src/scalar_impl.h` (12), and `p521/tools/reference.py` (11).

**Evidence methods and thematic coverage.** Thirty-eight members rely on static source reading and/or independent clean-room Python models without compiling upstream C code. Only [GRV-086774] reports compiling and executing upstream C in a sandboxed Docker `gcc:13` AArch64 harness (`-DVERIFY -fsanitize=undefined` plus `-O2` disassembly), while [GRV-086750] compiled a clean-room C replica (`gcc 13.3.0` x86-64 assembly only). The shard spans five areas: packed66 byte-0 decoding, `x = 0` points, and parity selection; SEC1, internal 132-byte, and storage codecs; 66-byte scalar domains and branchless modular arithmetic; Schnorr adaptor transcripts, declassification, and secret clearing; and HD/SHAKE256 vector and fixture checks.

## Confirmed discrepancies

No member record in this shard is a finding, and one member ([GRV-086753]) was rejected after a direct accepted challenge. The accepted findings below (states and severities verified via MCP `get` on 2026-12-23) bound the shard's claims and resolve its rejected record.

- **Direct supersession of rejected member [GRV-086753].** [FND-137704] (`accepted`, `informational`) directly challenges [GRV-086753]: [GRV-086753] traced only `secp521r1_adaptor_presign` generation (`schnorrsig/main_impl.h` L164-182) and claimed that no even-`y` selection occurs, overlooking `secp521r1_adaptor_preverify` (`main_impl.h` L224, also invoked by presign at L188), which decodes packed66 `R'` through `p521_ge_impl_set_xo_var` (`group_impl.h` L298-301) using variable-time `p521_fe_normalize_var` and conditional negation—actively taken on `adaptor.txt` line 3 (`even.presignature`, odd principal root negated to even `y`). Independent source re-reading also confirms [GRV-086753] misattributed `reference.py` `decode_packed` (`L109-125`, `parity = v >> 527`) to `encode_packed` (`L98-106`). Accepted siblings [GRV-086774] and [GRV-086846] record the decode-side behavior accurately.
- **Zero-filled packed66 error outputs decode to a valid point.** [FND-106430] (`accepted`, `low`) shows that unchecked packed66 serializers (`secp521r1_ec_pubkey_serialize`, `secp521r1_silentpayments_recipient_label_serialize`) zero-fill on error to `0x00^66`, which decodes to the valid curve point `(0, +sqrt(b))`. [FND-106209] (`accepted`, `low`) records the same zero-fill aliasing in `secp521r1_ec_pubkey_cmp`. This is the failure-handling counterpart to [GRV-087151] and [GRV-086390].
- **Output pre-zeroing under overlapping caller buffers.** [FND-108449] (`accepted`, `low`) and [FND-112572] (`accepted`, `low`) show that `secp521r1_adaptor_extract` (`schnorrsig/main_impl.h` L286) zeroes `adaptor_secret66` before reading `sig132`/`presig132`, corrupting aliased scalar inputs or returning `1` with an incorrect secret when `adaptor_point == NULL`. [FND-116268] (`accepted`, `low`) records analogous pre-zeroing in `secp521r1_ec_pubkey_parse` and `secp521r1_silentpayments_recipient_label_parse`, causing in-place packed input to parse as `(0, +sqrt(b))`; [FND-107998] (`accepted`, `low`), [FND-115899] (`accepted`, `low`), and [FND-116258] (`accepted`, `low`) document the same pattern in `keypair_tweak_add`, `recipient_label_create`, and `hd_master`. These bound [GRV-087151], [GRV-087533], and [GRV-087587] to disjoint buffers (apart from the all-three-identical case noted in [GRV-087533]).
- **Non-canonical `R` passed through adaptor adapt and extract.** [FND-110398] (`accepted`, `low`) shows that `secp521r1_adaptor_adapt` copies `presig132[0..65]` directly and `secp521r1_adaptor_extract` compares those bytes raw without calling `p521_eckey_pubkey_parse_packed`, so malformed packed66 `R` bytes (nonzero `0x7e` reserved bits or off-curve `x`) pass adapt/extract and are caught only by verify/preverify. This bounds [GRV-087501], [GRV-087533], [GRV-087587], and [GRV-087785].
- **32-bit clang codegen turns scalar borrow into branches.** [FND-122570] (`accepted`, `medium`) shows that clang 19.1 targeting Thumb-1 (Cortex-M0) and 32-bit PowerPC without `isel` compiles the 32-bit `#else` path of `p521_u64_subb` (`scalar_impl.h` L66) into secret-dependent branches. That bounds the C-source branchlessness results in [GRV-087495], [GRV-087568], and [GRV-087587].
- **Secret-tweak timing paths outside packed66 masks.** [FND-106429] (`accepted`, `low`, cited by [GRV-086159]) records early branches on secret `tweak66` overflow and zero in `secp521r1_ec_pubkey_tweak_mul` without declassification prior to `p521_ecmult_const`. [FND-106428] (`accepted`, `medium`) records variable-time wNAF on secret `tweak66` in `secp521r1_keypair_tweak_add` under `secp521r1_context_static`.
- **Unwiped lower-level group intermediates.** [FND-108185] (`accepted`, `low`, cited by [GRV-087019]) records unwiped secret field locals inside `p521_gej_impl_add_ge`, `p521_gej_impl_double`, and `p521_ge_impl_set_gej`; [FND-108164] (`accepted`, `low`) records unwiped squared projective blind `zz` in `p521_gej_impl_rescale`. These bound the outer-routine clearing claims in [GRV-086266], [GRV-087019], and [GRV-087515].
- **Adaptor `T` parity-coverage correction.** [FND-116443] (`accepted`, `informational`, cited by [GRV-086774] and [GRV-086846]) corrects an earlier record that claimed `5*G` (`even.adaptor`) and `7*G` (`odd.adaptor`) covered both `y` parities; both have odd `y` (`0x80`).
- **Undocumented `tweak66` canonicity requirement.** [FND-106146] (`accepted`, `informational`, cited by nine shard members) documents that `tweak66` must be canonical `< n` and that raw 66-byte SHAKE256 digests fail about 99.2% of the time without header documentation.
- **Prior record and test-coverage corrections cited as context.** [FND-126390] (`accepted`, `informational`) and [FND-126403] (`accepted`, `informational`, both cited by [GRV-086260]) separate `p521_ge_impl_to_storage` from `p521_ge_to_bytes` and clarify that `p521_ge_from_bytes` is called only by tests, not `pubkey_load`. [FND-127982] (`accepted`, `informational`) and [FND-127944] (`accepted`, `informational`, both cited by [GRV-087151]) record that only the two master keys reach HD parsers in the six extended-key examples and note the zero-input sign-argument range.

## Verified invariants

Unless stated otherwise, every invariant below holds at `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, for C source as written, with disjoint caller buffers and a non-NULL `ctx`.

**Packed66 byte-0 decoding, `x = 0` points, and parity selection**

- `p521_eckey_pubkey_parse_packed` (`eckey_impl.h` L23-39) rejects every byte 0 with `(pub66[0] & 0x7eU) != 0` at L29 strictly before extracting `y_odd = (pub66[0] >> 7) & 1` (L32) and `xbuf[0] = pub66[0] & 0x01U` (L33), rejecting all 63 nonzero reserved-bit masks across the four canonical prefixes `(0, 1, 128, 129)` covered by `roasbeef_vectors.h` L47/54/72/76 and matching `reference.py` `decode_packed` (`x >= P`) and `test_verify.c` L856-862 [GRV-087785].
- In a clean-room C replica compiled with `gcc 13.3.0` x86-64 (`-O0..-O3/-Os`, `-march=x86-64-v2/-v3`), the L32-33 bit-7 parity and bit-0 `x[520]` mask expressions emit shift/and instructions with no conditional branch on those bits; only the L29 `0x7e` reserved-bit validity check branches [GRV-086750]. Holds for that compiler/target and isolated replica only; downstream `p521_ge_impl_set_xo_var` L299-301 is explicitly variable-time.
- Decoding `adaptor.txt` line 1 `public` (`0x81...ad7d`, verified here as `3*G`) yields an even principal square root that `p521_ge_impl_set_xo_var` (`group_impl.h` L299-301) negates to unnormalized `3p + y` (magnitude 2, inverted raw limb-0 parity); full reduction modulo `2^521 - 1` in `p521_eckey_pubkey_serialize_packed` (`eckey_impl.h` L45-46) and `p521_ge_to_bytes` (`group_impl.h` L869-870) restores canonical odd `y` and `byte[0] = 0x81` across both `9x58` and `21x25` backends [GRV-086752].
- `p521_eckey_pubkey_parse_packed` -> `p521_ge_set_xo_var` decodes `adaptor.txt` line 7 `odd.presignature` `R'` (`0x80...`) to its odd-`y` root by negating the even raw square root (and line 3 `even.presignature` `0x01...` by negating its odd raw root to even `y`), confirmed in both `9x58` and `21x25` builds under Docker `gcc:13` UBSan; parity selection is intentionally variable-time (`_var`) because all audited callers pass public or declassified points (presign declassifies `presig132` at `main_impl.h` L183 before L188) [GRV-086774]. In `adaptor.txt`, both adaptor points `T` (`5*G` line 2, `7*G` line 6) start with `0x80` and match the odd stored `y` values in `secp521r1.h` L60-61, while the `even`/`odd` prefixes match presignature/signature `R` parity (`0x01` even vs `0x80` odd) and all four points select the negated root `p - r` [GRV-086846]. Re-derived independently here. (By contrast, rejected member [GRV-086753] traced only presign generation at `main_impl.h` L164-177, where no sign flip is applied to `R = k*G + T` before declassifying `R` at L171 and serializing its actual parity, and was superseded by [FND-137704] for claiming no even-`y` selection occurs.)
- Neither `0x00^66` nor `0x80 || 0x00^65` is rejected by `p521_eckey_pubkey_parse_packed`: because `b` is a quadratic residue mod `2^521 - 1` (re-derived here), both decode to the two valid finite `x = 0` curve points and never reach `secp521r1_ec_pubkey_parse`'s failure-zeroing path (L282-286); only `p521_scalar_set_b66_seckey` rejects both strings (zero and overflow) and overwrites its output scalar with zero [GRV-087151]. Assumes disjoint caller buffers; see [FND-116268] and [FND-106430].
- On `p521_fe_sqrt` failure, `p521_ge_impl_set_xo_var` (`group_impl.h` L290-302) leaves `r->x` written and `r->infinity` stale, which is safe across all in-tree callers because every caller checks or propagates the `0` return and `secp521r1_ec_pubkey_parse` (`p521_impl.h` L284-287) saves `Q` only on success [GRV-086369].

**SEC1, 132-byte internal pubkey, and storage codecs**

- `p521_ge_impl_to_storage` (`group_impl.h` L835-842) copies and fully normalizes both coordinates before packing, so canonical and limbwise `+ p` redundant internal representations of both `x = 0` points yield identical storage words in `9x58` (`9 x 64`-bit) and `21x25` (`17 x 32`-bit), assuming the `VERIFY`-checked finite-point precondition [GRV-086091]. `p521_ge_storage` is strictly an internal host-endian table/`cmov` representation and is never cast to or exposed on the 132-byte wire path (`p521_ge_to_bytes`/`p521_fe_get_bytes`) [GRV-086575].
- Neither `p521_ge_from_bytes` (`group_impl.h` L879-889) nor `p521_ge_from_bytes_ext` (`L905-912`) rejects `0x00^132` at the parse layer: `_ext` encodes infinity as sentinel `0x40 || 0x00^131` (`L895-904`), while `0x00^132` decodes as canonical `(0, 0)` with `infinity = 0` and is rejected only by the documented `p521_ge_is_valid_var` curve check (`0 != b`, `L343-353`) [GRV-086154].
- Every finite P-521 point accepted by 66-, 67-, or 133-byte parsing has `y != 0` because the odd prime group order excludes points of order 2, so the Co-Z shared `Z = 2y` computed in `ecmult_impl.h` L263-282 is always nonzero for valid public keys [GRV-086161].
- `p521_ge_to_bytes` (`group_impl.h` L865-873) and `p521_eckey_pubkey_serialize_packed` (`eckey_impl.h` L41-53) both fully normalize `y` to `[0, p-1]` and derive parity from `y.n[0] & 1`, guaranteeing `buf[131] & 1 == (pub66[0] >> 7)` for every finite point across both field backends [GRV-086186].
- `p521_ge_impl_set_ge_zinv` (`group_impl.h` L68-81) leaves `r->y` unnormalized (`magnitude = 1, normalized = 0` in `VERIFY` builds), with no parity defect because its sole caller in the fetched files is `p521_ge_impl_table_set_globalz` (`group_impl.h` L258) and all five audited `p521_fe_is_odd` call sites (`eckey_impl.h` L49/72/93, `group_impl.h` L299, `silentpayments/main_impl.h` L84) read normalized `y` (`VERIFY_CHECK(a->normalized)` at `field_impl.h` L154) [GRV-086208].
- In the 133-byte SEC1 branch (`eckey_impl.h` L64-76), `p521_fe_set_bytes_limit(&y, pub + 67)` rejects `y = p` (and `y > p`) on both `9x58` (`field_9x58_impl.h` L269) and `21x25` (`field_21x25_impl.h` L196) before the hybrid `0x06`/`0x07` parity check (L72) and curve check (L76), matching `reference.py` L154-159 [GRV-086234].
- `secp521r1_ec_pubkey_serialize` (`p521_impl.h` L292-326, `eckey_impl.h` L82-104) clears `*outputlen = 0` upfront, enforces `len >= 66/67/133` via `ARG_CHECK` before `memset`/write, rejects unknown flags via `ARG_CHECK(0)`, and sets `*outputlen` to exact `66`, `67`, or `133` on success [GRV-086274]. (Note: [GRV-086274] pins `eckey_impl.h:82-115` though `p521_eckey_pubkey_serialize` ends at L104.)
- `secp521r1_pubkey_save` -> `p521_ge_to_bytes` normalizes both coordinates into 132-byte `BE66(x) || BE66(y)`, whereas `secp521r1_ec_pubkey_cmp` (`p521_impl.h` L329-345) compares 66-byte packed serializations; for `G` vs `-G`, byte-66 coordinate ordering places `-G < G` while packed66 byte-0 parity ordering places `G < -G` [GRV-086390]. On graph discoverability at repo revision `8eaf3927`, `COD-ext-libsecp521r1-packed66-encodings` and its four outgoing links identify public formats and the 132-byte `secp521r1_pubkey` layout, while locating the internal save/load implementation requires `p521_impl.h` L262-288, L318-325 and `group_impl.h` L865-873 [GRV-086260].

**66-byte scalar domains and branchless modular arithmetic**

- `p521_scalar_set_b66` (`scalar_impl.h` L209-224) accepts canonical `[0, n-1]` (used by tweak-add, signature/message scalar parsing, and out-of-pin MuSig keyagg tweak), whereas `p521_scalar_set_b66_seckey` (`L226-233`) enforces `[1, n-1]`, and Silent Payments (`input_hash`, `t_k`, label tweak), tweak-mul, Schnorr/adaptor nonces, HD master/child keys (while explicitly permitting zero HD tweak `t`), and out-of-pin ECDH reject scalar `0` [GRV-086335].
- In Schnorr verify (`schnorrsig/main_impl.h` L109, L112) and adaptor preverify (`L224`, `L227`), the point decoder (`p521_eckey_pubkey_parse_packed`, bit-7 parity, `< p`) and scalar decoder (`p521_scalar_set_b66`, no `0x80` strip, rejecting `w[8] >> 9 != 0` or `>= n`) are strictly separate code paths [GRV-087501].
- `p521_scalar_get_b66` (`scalar_impl.h` L242-250) serializes canonical `s < n < 2^521` with `d[8] <= 0x01ff`, so byte 0 (signature byte 66) lies in `(0, 1)` with bits 1..7 zero, verified on `adaptor.txt` lines 4 and 8 [GRV-087506].
- At C source level, `p521_scalar_add` (`scalar_impl.h` L252-267) threads carry as a 0/1 value across 9 limbs via `p521_u64_addc`, detects `>= n` via `p521_sc_gte_n` (L73-81), and conditionally subtracts `n` via `p521_sc_csub_n` (L89-102) with a `volatile`-guarded mask [GRV-087495]. `p521_scalar_cond_negate` (`L537-545`) selects via `volatile`-masked `p521_scalar_cmov` (`L557-568`) [GRV-087568]. `secp521r1_adaptor_extract` (`main_impl.h` L305-309) computes `s - s' mod n` as `s + (-s' mod n) mod n` via `p521_scalar_negate` + `p521_scalar_add`, handling `s < s'` without a borrow branch in C source (both `adaptor.txt` vectors have `s > s'`; verified on swapped vectors plus 5,017 limb-exact Python pairs across `INT128` and 32-bit-halves models) [GRV-087587]. Release-build C-source property only: `-DVERIFY` emits a branch on `cond` at `scalar_impl.h` L95, and clang 19.1 on Thumb-1/PPC32 turns `p521_u64_subb` into branches ([FND-122570]).
- Wide 528-bit mod-`n` reduction of `p521_rv_hd_hd_hardened_stream[0..65]` (byte 0 `0x5b`, `hi = 45`) via `p521_scalar_set_b66_wide` (`scalar_impl.h` L176-207, called at `hd/main_impl.h` L183, folding `hi * NC` with `NC = 2^521 - n`) reproduces `p521_rv_hd_hd_hardened_scalar[66]` byte-for-byte (re-derived here), whereas masking byte 0 with `0x01` diverges by `45 * (2^521 - n) mod n` [GRV-087748].

**Schnorr adaptor protocol, declassification, and secret clearing**

- `adaptor.txt` line 6 (`odd.adaptor`) equals `7*G` (re-derived here); `reference.py` `point_add` (`L57-72`) uses explicit-case affine arithmetic rather than an exception-free complete formula, whereas C `p521_gej_impl_add_ge` (`group_impl.h` L749-804) uses Brier-Joye unified `a = -3` formulas with `cmov` [GRV-086743].
- Adaptor points and public keys pass through the identical `secp521r1_pubkey_load` (`p521_impl.h` L262-272) -> `p521_fe_set_bytes_limit` (`x < p`) check at `adaptor_presign` (L143), `adaptor_preverify` (L232), and `adaptor_extract` (L291) [GRV-086744].
- `adaptor.txt` lines 4 (`even.signature`, `R[0] = 0x01`) and 8 (`odd.signature`, `R[0] = 0x80`) hash exact 66-byte packed66 `R` and line 1 `public` (`0x81...ad7d`), each framed with `BE64(66)` under `libp521/v4` / `SHAKE256` / `schnorr/challenge` (`p521_impl.h` L844-854, `schnorrsig/main_impl.h` L109-123); clean-room recomputation confirms 65-byte, 66-byte x-only, 67-byte SEC1 compressed, and 133-byte SEC1 uncompressed forms all fail verification (positive verification re-derived here) [GRV-087509].
- Passing `adaptor.txt` line 3 (`even.presignature`) as both `sig132` and `presig132` to `secp521r1_adaptor_extract` (`main_impl.h` L276-338) yields `t = (z + (n - z)) mod n = 0`, sets `ok = 0` at L309, keeps `ok == 0` even when `adaptor_point != NULL` (substituting `t_eff = 1` via `cmov` at L315), returns `0`, and wipes all 66 bytes of `adaptor_secret66` via L286 `memset` and L331 `memczero` [GRV-087533]. Holds for identical or disjoint buffers; see [FND-108449] and [FND-112572] for partial/distinct-buffer aliasing.
- Chaining `p521_eckey_pubkey_tweak_mul` (`eckey_impl.h` L130-139) into `p521_eckey_pubkey_serialize` (`L82-104`) requires declassifying the resulting point between the two calls (and `ret` if branched on, plus the L132 `p521_scalar_is_zero(tweak)` test before entry for secret tweaks, tracked in [FND-106429]); all in-tree call chains comply [GRV-086159].
- Outer secret-path clearing uses barrier-protected `secp256k1_memclear_explicit` (`src/util.h` L237-276): `hd_xpub_from_xpriv` (`hd/main_impl.h` L134-135), `hd_derive_priv` (`L203-204`), `ecmult_gen` blind setup (`L168`), and `ecmult_const` (`L119`) clear Jacobian/affine temporaries `pj`/`p`/`gb`/`aj` on every post-multiply exit [GRV-086266]. In `secp521r1_adaptor_presign`, every post-load exit (zero nonce, infinity, `R == T`, self-preverify failure) converges on the common tail calling `p521_gej_clear(&Rj)` (L199) and clearing all secret scalars and byte buffers (L195-207); in `secp521r1_adaptor_preverify`, affine decode/load failures precede Jacobian initialization while `R == T` (L239-240) and failed `p521_schnorr_verify_equation` (L248) leave only public-input Jacobian/Antipa state unwiped [GRV-087019]. `adaptor.txt` lines 5 and 9 are vector secrets (`0x05`, `0x07`), not memzero calls, and secret clearing in adaptor signing/adapt/extract uses `secp256k1_memclear_explicit` [GRV-087515] (see Unverified boundaries regarding [GRV-087515]'s wording on `preverify`, and [FND-108164]/[FND-108185] for lower-level primitive locals).

**HD vectors, SHAKE256 framing, and test-fixture checks**

- `hd/master.input` opens with 18 bytes `BE64(10) || "libp521/v4"` (re-derived here), and `p521_shake256_v4_write_frame` / `v4_init` (`shake256_impl.h` L122-141) cast `size_t` to `uint64_t` and frame `domain_suite[10]` by `sizeof`, preventing truncation on 32- or 64-bit `size_t` [GRV-087701].
- `p521_rv_hd_hd_master_stream[66..129]` (leading byte `0xf0`), `p521_rv_shake_master[66..129]`, `p521_rv_hd_hd_master_private[16..79]`, `p521_rv_hd_hd_master_public[16..79]`, and `SHAKE256(hd/master.input, 130)[66..129]` are byte-for-byte identical (re-derived here) because `secp521r1_hd_master` (`hd/main_impl.h` L72) copies the 64-byte chain code verbatim without scalar masking or mod-`n` reduction [GRV-087756].
- Across the three public records in `hd.txt` lines 4-18, exactly 2 of 9 parent-fingerprint-to-key-ID prefix comparisons match (`hardened -> master`, `normal -> hardened`); `test_verify.c` L187-218 compares full 146-byte serializations for all three and full key IDs for master and hardened (no full key-ID assertion for normal in that block), without explicit cross-row prefix assertions [GRV-086289].
- Both 66-byte halves of `p521_rv_shake_nonceB[132]` (`[0] = 0x80`, `[66] = 0x00`) pass `p521_eckey_pubkey_parse_packed` reserved-bit, `x < p`, and curve checks; `musig/session_impl.h` L227-259 slices `in132 + 66*i` cleanly for `i = 0, 1` [GRV-087745] (note: MuSig2 is outside `PIN-EXT-ext-libsecp521r1`'s consensus pin manifest; see Unverified boundaries).
- In `test_verify.c` L464-530, the Silent Payments index-1 label test compares parsed objects and lookup-callback bytes only against its own cached serialization from L511, and `fuzz_p521.c` L231-236 round-trips arbitrary bytes; no independent expected 66-byte label vector exists in `roasbeef_vectors.h` or `secp521r1.h` [GRV-086572].
- Independent re-rendering of `roasbeef_vectors.h` (36,170 bytes) confirms uppercasing hex digits in `adaptor.txt` leaves every header byte identical, while reversing the nine adaptor rows changes 4,406 byte positions (starting at offset 20,225 inside L302-383) while preserving all 57 named arrays by content [GRV-086600].
- Bidirectional radix conversion across all 9 `(B, GX, GY)` pairs for exhaustive test orders 7, 17, and 61 in `p521_exhaustive_groups.h` L8-60 confirms all 270 literals (`9x58` 15-digit `ULL` vs `21x25` 7-digit `U`, including 121 leading-zero tokens) encode identical nonnegative 521-bit values [GRV-086924].

## Unverified boundaries

- **Intra-shard tension on `secp521r1_adaptor_preverify` clearing.** [GRV-087515] states that "Adaptor presign and preverify clear secret buffers with `secp256k1_memclear_explicit`." Direct inspection of `p521/src/modules/schnorrsig/main_impl.h` L211-249 confirms [GRV-087019]: `secp521r1_adaptor_preverify` handles public inputs only and contains no `memclear` calls; barriered clearing occurs in `adaptor_presign` (L195-207), `adaptor_adapt` (L270-272), and `adaptor_extract` (L324-327, L334-336).
- **Refuted finding cited by a member.** [GRV-086274] cites [FND-128857], which MCP `get` returns as `refuted` (`informational`). [FND-128857] does not support a discrepancy above, and [GRV-086274]'s `secp521r1_ec_pubkey_serialize` length-gate audit does not depend on it.
- **Out-of-pin module references.** `PIN-EXT-ext-libsecp521r1` excludes non-consensus modules (ECDSA, MuSig2, Elligator, ECDH) from its 86-file consensus manifest. [GRV-087745] (citing `p521/src/modules/musig/session_impl.h` L227-259 in prose while pinning only `eckey_impl.h`) and [GRV-086335] (classifying MuSig, ECDH, and ECDSA call sites alongside in-pin paths) inspect those files at commit `5576d1da`, where `musig/session_impl.h` exists, but their out-of-pin observations were not pinned or independently re-audited in full here.
- **Compiler, target, and runtime verification limits.** Only [GRV-086774] compiled and ran upstream C (`gcc:13` AArch64), and [GRV-086750] compiled only a clean-room `gcc 13.3.0` x86-64 replica of `eckey_impl.h` L29-33. Neither was re-run here, and [FND-122570] demonstrates that C-source branchless idioms (`p521_u64_subb`) can still lower to secret-dependent branches on other compilers/targets (clang Thumb-1, 32-bit PowerPC). Non-elision of `secp256k1_memclear_explicit` under LTO or compiler-specific register/stack spills was not measured.
- **Disjoint-buffer and return-value assumptions.** Most codec and adaptor invariants assume disjoint caller buffers and checked return values. Overlapping inputs trigger accepted defects ([FND-108449], [FND-112572], [FND-116268], [FND-107998], [FND-115899], [FND-116258]), and unchecked packed66 serialization errors yield valid point `(0, +sqrt(b))` ([FND-106430], [FND-106209]).
- **Cross-implementation consensus parity and missing tests.** No member compares `rbitcoin-org/libsecp521r1` packed66/adaptor acceptance with `bitcoin-hashstone` (`COD-hashstone-pr6-p521-subtree`). Pinned test gaps noted by members remain open: no independent Silent Payments index-1 label vector ([GRV-086572]), no `adaptor_extract` test for `sig132 == presig132` (`t == 0`) ([GRV-087533]), no direct `test_verify.c` vector feeding `0x80 || 0x00^65` ([GRV-087151]), and no `test_verify.c` full key-ID check for the normal HD public fixture ([GRV-086289]).
- **Already-known and unpinned records.** [GRV-086234] and [GRV-086335] defer in part to earlier graveyard records, and seven members omit front-matter `pins`. All key source claims synthesized above were independently re-checked against `5576d1da`, while earlier cited `GRV-*` records outside this shard were not re-audited.

## Method

All 40 member records were read from `graveyard/<id>.md` in the local `shrincs.review` clone. Sorting the 40 assigned `id|sha256|state|severity` tuples and hashing with SHA-256 reproduced `inputs_merkle_root` (`b717467786267bac30ca283fd58fdbee26baeacdade3b3a5aad1ff9a55c9b990`) exactly.

Every source claim and line citation above was checked against a read-only shallow checkout of `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`. All 33 distinct pinned `(path, blob)` pairs were confirmed with `git hash-object` against both the checkout and `PIN-EXT-ext-libsecp521r1`. An independent clean-room Python 3 model re-derived: quadratic residuosity of `b` and decoding of both `x = 0` packed66 strings; `public = 3*G`, `even.adaptor = 5*G`, `odd.adaptor = 7*G` and their principal-root negation behavior; `adaptor.txt` presignature and signature verification equations and `s - z mod n` (`5` and `7`); `hd/master.input` `BE64(10) || "libp521/v4"` framing; `hd/master.stream[66..129]` verbatim chain-code equality; and wide 528-bit mod-`n` reduction of `hd/hardened.stream[0..65]` to `hd/hardened.scalar`. No upstream code was compiled or executed.

All 22 findings in `cross_stratum_refs` and [GRV-086753] were checked via MCP `get` on 2026-12-23, and [FND-137704] and its reviews were read directly in the repository. All six graph nodes in `links` were confirmed to exist in `graph/`. MCP `duplicate_check` returned `duplicate: false` on this digest's title and on both `follow_ups`.

## Untrusted sources consulted

- The 40 member graveyard records listed in `records` (`GRV-086091` through `GRV-087785`), treated as data only.
- The 22 findings listed in `cross_stratum_refs` (including `FND-137704` and its reviews `REV-023555`, `REV-023822`) and the six graph nodes in `links`, treated as data only.
- Work-packet `TASK-955992` / `LSE-229466` scope text, membership tuples, and `knowledge_context`, treated as data and verified against repository records.
- `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`), read only.
- No upstream issue or pull request is referenced.
