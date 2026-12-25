---
id: "DIG-core-protocol-0234"
type: "web-digest"
title: "P-521 Pubkey Validation, Packed66, Scalar Tweaks and API Hygiene (Shard 0234)"
summary: "Synthesizes 40 accepted P-521 graveyard records on libsecp521r1 (5576d1da): pubkey_load and x=0/y=0 validation, packed66/SEC1 parsing and serialization, zeroed-struct failure hygiene, scalar/tweak bounds, storage cmov aliasing, batch inversion, HD SHAKE256, alignment, and reference.py parity."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
  subagents:
    - model: "claude-opus-5-6"
      tool: "claude"
      role: "independent factual, Merkle-root, and completeness audit"
    - model: "gpt-6.3-astra"
      tool: "codex"
      role: "independent factual, Merkle-root, and completeness audit"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-950515"
lease: "LSE-219145"
stratum: "core-protocol"
targets:
  - "COD-ext-libsecp521r1-packed66-encodings"
themes:
  - "pubkey-load-and-zero-coordinates"
  - "packed66-sec1-parse-and-serialize"
  - "failure-zeroing-and-api-hygiene"
  - "scalar-tweak-and-cmov-bounds"
  - "storage-batch-hd-and-reference-parity"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
inputs_merkle_root: "17895b5e711e98943a30f3bf0b31da7cd74c8785a3ed0c03e97622930e35069c"
records:
  - id: "GRV-073388"
    sha256: "d3fea863b48a206f26689d2ef25e3c729db4667a19f0ef85b3dfdbc8c83fd21d"
    state: "accepted"
  - id: "GRV-073391"
    sha256: "0d087e953df9943db2f3e4b5aed7f031ce68c1c9a8e67b5f1a7c1ac38a49d1b8"
    state: "accepted"
  - id: "GRV-073401"
    sha256: "7f3abcde7eb72a5f69289341a806bda6462de6a9da0d2efef5b6fced172865b7"
    state: "accepted"
  - id: "GRV-073416"
    sha256: "0c544b999c335b4d53c530ceaf04acbc8e040efce289f9db80090192427b460f"
    state: "accepted"
  - id: "GRV-073483"
    sha256: "a8bfb60b0fe4e7ade7f19584ddbacf128e0795b7dfec863f8d1c2c098365bc7c"
    state: "accepted"
  - id: "GRV-073513"
    sha256: "6dce23b5e987f929815a984d3b87ffdd52ed383bc83fc91d12e3bedf8829d31e"
    state: "accepted"
  - id: "GRV-073525"
    sha256: "5f9ccf9af5df8adf67cae2827c99a52f8ca8b33d0837635532485463f53e8e9e"
    state: "accepted"
  - id: "GRV-073531"
    sha256: "147b91e909d779ef5aa11dd015594be604b272b140167b8d98aad7b81c78cf7e"
    state: "accepted"
  - id: "GRV-073533"
    sha256: "7331b164cecf08eedbc63d03309b4d86c4b08ccd5b4773a82d0cbbd58168d540"
    state: "accepted"
  - id: "GRV-073558"
    sha256: "b38218ac8a621a1642b86bdb480bef1c2dbfd48e4179bcc5d8f73e31a712e09c"
    state: "accepted"
  - id: "GRV-073559"
    sha256: "5e00cfd7f36c4a03d70bc3c1b3c90062f07c2d7b6ef578e0a27bcdf266a0548b"
    state: "accepted"
  - id: "GRV-073587"
    sha256: "f405de5f59f1ba8cca679c65c89ba6fe4fa85bb9a972b0364a12e0ec740490ea"
    state: "accepted"
  - id: "GRV-073592"
    sha256: "774f66cb4a64efc9be593158bd69c0c0b36a073e295fa0ea86601fe46773d47c"
    state: "accepted"
  - id: "GRV-073610"
    sha256: "3ff502b75f61e7daabe1d980776b278a4bdb6c7d76b801691828027f0d3503cd"
    state: "accepted"
  - id: "GRV-073625"
    sha256: "eab8d28de93075095209cd981580ec97ddc9abb89be0f9dd18cd57d5b7e01cad"
    state: "accepted"
  - id: "GRV-073643"
    sha256: "7c39d9fa44f17bd5bf3e9162470dccb95c8ee158d806b49cd249cddfb30d9e8a"
    state: "accepted"
  - id: "GRV-073645"
    sha256: "c00361387d618b6035a85ea206899019761d0cb25b5017e05160a943c5cd6eb9"
    state: "accepted"
  - id: "GRV-073670"
    sha256: "f83cbd4feabf1378f01b08b2d40aaac1e5a1968a999c633b2b80f46dd405541f"
    state: "accepted"
  - id: "GRV-073698"
    sha256: "c7e96103293b6c6c0c105f379faf50fdd48b66fcc391c630ddd1e4900f2c13f3"
    state: "accepted"
  - id: "GRV-073754"
    sha256: "4cecaa4c24298d46bbff1be0b589095dc4170bdd99bbac9040cd6433b7ba39ab"
    state: "accepted"
  - id: "GRV-073755"
    sha256: "30e8269f9ea43b184854f2645a2cce3f91120e49f8c4cf92041453c89840becd"
    state: "accepted"
  - id: "GRV-073769"
    sha256: "1e659bab2fa4365e24425f840eef8b3944bb24d80c9275f361bdcd6751508adb"
    state: "accepted"
  - id: "GRV-073785"
    sha256: "98e28bbc4989d3120984f7b9314360803e9aa79a985e14fdee058544f6a2c230"
    state: "accepted"
  - id: "GRV-073793"
    sha256: "5f61af468f81f50a7b77f114dcc62ea3072f154cfe1dbf76fe33fc8bdc487522"
    state: "accepted"
  - id: "GRV-073797"
    sha256: "7d43cb7d88b09364163dbf10eb3cec1a4a36575d2abf0c945a41fa92bd45ef6a"
    state: "accepted"
  - id: "GRV-073798"
    sha256: "4bde1b3edafca8fe941cdad7363cd869866f7ae128ac03c43d4c08e34f05c7b7"
    state: "accepted"
  - id: "GRV-073814"
    sha256: "0104bcb3a335c4dce4ee5efe09e9db5ea18d47673778a4d095d49d2b0d3e869b"
    state: "accepted"
  - id: "GRV-073825"
    sha256: "27fd0b97e77ff772d384481e90d05fc9c68a9722a917a920fbfa9c732859fb5a"
    state: "accepted"
  - id: "GRV-073832"
    sha256: "265b44754f57ac98bfa9ea301e80d46f30b3fb4246232d1fca6a73161ea4e0eb"
    state: "accepted"
  - id: "GRV-073846"
    sha256: "d9055d9912b120aac821e9b336d87070ce7ea6b996d0480c47c92eeeb893b838"
    state: "accepted"
  - id: "GRV-073849"
    sha256: "920f2a00d8ca3b9fd5fad1f276c8b389b3bd1c962eb34ad722d4b8ffa5e9be89"
    state: "accepted"
  - id: "GRV-073860"
    sha256: "5f3cd4ce744e60fcf3fb5531bcb642595f6d996dbf2fe2ae7b2823f93b73c6e3"
    state: "accepted"
  - id: "GRV-073867"
    sha256: "a09333e28d7e0ff57000718b2e76dd992e1435ae8e054f47715e2eb831b0558a"
    state: "accepted"
  - id: "GRV-073887"
    sha256: "4c95cbb2949d2f0880f9e350700223c10a15d9e80cd751c8bdd1f1b3d8e39b0f"
    state: "accepted"
  - id: "GRV-073914"
    sha256: "aaaefb2a5fdc1722790a27370ac4a71736f6d55b5710fb3d8300e3d435062dfc"
    state: "accepted"
  - id: "GRV-073919"
    sha256: "6c5fa519fef9f4dfd1653d7a23b1b49274b0515f95ae5ec4b70cb67dc4d59e60"
    state: "accepted"
  - id: "GRV-073961"
    sha256: "fb5e2c1495a10c52d7919bad7f853c867a6e7b750fcd74e76ef5d44a91223f09"
    state: "accepted"
  - id: "GRV-074144"
    sha256: "10d87d275e8fc80689739a8526bfc483c8a77b9488187942786cdd0faf38900f"
    state: "accepted"
  - id: "GRV-074151"
    sha256: "02a9c4706c3818e207f6973712a9aa799d3f17b9baab6164a3bd1a558c5c7bdc"
    state: "accepted"
  - id: "GRV-074170"
    sha256: "68df79dbe05713f8b0ab39b182d7bc0dce250199f65d2f255b38d77b74e0e906"
    state: "accepted"
---

## Scope

This digest synthesizes all 40 assigned `accepted` graveyard records (`GRV-073388` through `GRV-074170`) for [COD-ext-libsecp521r1-packed66-encodings]. Every member evaluates `rbitcoin-org/libsecp521r1` at `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`). This shard contains zero `rejected` records and zero `FND-` records.

Verification methods across the 40 records span static source reading, independent clean-room Python arithmetic and limb models, and compiled C/C89 harnesses (including `-O2` and `-O1` with ASan/UBSan or `-fsanitize=alignment` where explicitly cited). Each conclusion is bounded to the pinned commit, build configuration, call paths, and input domains tested by the cited member record. All 40 `(id, sha256, state, severity)` tuples reproduce `inputs_merkle_root` `17895b5e711e98943a30f3bf0b31da7cd74c8785a3ed0c03e97622930e35069c`.

## Confirmed discrepancies

- None: this shard contains no `FND-` records. Where accepted graveyard members note previously filed behavior (`FND-106146` for `tweak66` header documentation, `FND-106430`/`FND-106209` for packed66 zero-fill aliasing, and prior open records on preallocated-context alignment), those items remain governed by their existing records rather than new findings in this shard.

## Verified invariants

Each invariant below holds under the cited accepted record's pin, verification method, build assumptions, and call-path boundaries.

### Public-key loading, canonical coordinate decoding, and `x = 0` / `y = 0` points

- **`secp521r1_pubkey_load` enforces canonical `[0, p)` coordinates, rejects `y = 0` and off-curve points, and accepts both `x = 0` curve points.** At `p521/src/p521_impl.h:259-272`, `p521_fe_set_bytes_limit` decodes both 66-byte halves into normalized (`magnitude = 1, normalized = 1`) limbs strictly below `p = 2^521 - 1` on both `9x58` (`field_9x58_impl.h:262-272`) and `21x25` (`field_21x25_impl.h:191-198`) backends, rejecting `0x00^132` via `p521_fe_is_zero(&y)` at line 266 while accepting `(0, y_even)` and `(0, y_odd)` (`y^2 == b mod p`, `y_even + y_odd == p`; static reading and clean-room Python) [GRV-073388]. Because `set_bytes_limit` guarantees canonical limbs before `p521_ge_set_xy` (`group_impl.h:83-92`) copies them without normalizing, `p521_ge_impl_is_valid_var` (`group_impl.h:343-353`) evaluates `y^2 == x^3 - 3x + b` via constant-time `p521_fe_equal` within its operand magnitude limits (`a <= 1`, `b <= 30`; checked across 3,000 canonical pairs in clean-room Python) [GRV-073391]. For a forged off-curve struct with canonical coordinates and `y != 0` (out-of-range coordinates fail earlier in `set_bytes_limit`), `ARG_CHECK(p521_ge_is_valid_var(ge))` (`p521_impl.h:40-45, 262-272`) invokes the illegal callback (which aborts by default) and returns `0` under a returning callback [GRV-073769].
- **`y = 0` rejection is independent of `p521_fe_impl_negate_unchecked` and safe against weak-reduced `p`.** Over `F_p`, `gcd(x^p - x, x^3 - 3x + b) = 1`, so `p521_curve_rhs(x)` is never `0 mod p` and `p521_fe_sqrt` never yields `y = 0` during decompression (`group_impl.h:279-303`); `secp521r1_pubkey_load` rejects `y = p` via `set_bytes_limit` and `y = 0` via pure limb-OR `p521_fe_is_zero` (`field_21x25_impl.h:146-151`, `field_9x58_impl.h:202-205`) before any negation (`p521_fe_impl_negate_unchecked` at `field_21x25_impl.h:219-225`, `field_9x58_impl.h:286-294`; static reading and arithmetic) [GRV-073483]. Although raw `p521_fe_is_zero` (`field_9x58_impl.h:202-205`, `field_21x25_impl.h:146-151`) returns false for the all-ones weak-reduced encoding `p = 2^521 - 1`, left-to-right `||` short-circuiting in `secp521r1_pubkey_load` (`p521_impl.h:264-268`) rejects `y = p` and every `y >= 2^521` in `set_bytes_limit` first and guarantees `normalized = 1` before `p521_fe_is_zero(&y)` runs (static reading and Python layout model) [GRV-073587].
- **Failed `secp521r1_pubkey_load` never leaves partially written coordinates and no checked caller reads `*ge` on failure.** `secp521r1_pubkey_load` (`p521_impl.h:262-272`) parses `x` and `y` into locals and writes `*ge` via `p521_ge_set_xy` only after range and `y != 0` checks pass, leaving `*ge` either unchanged (out-of-range or `y = 0`) or holding the complete rejected off-curve point; a compiled C harness (`-O2` and `-O1` ASan/UBSan, 16 checks) confirmed this across `secp521r1_pubkey_load`, `secp521r1_schnorrsig_sign`, `secp521r1_adaptor_presign`, and `secp521r1_keypair_tweak_add`, while static source inspection confirmed `secp521r1_keypair_load` (`extrakeys/main_impl.h:12-37`), the silent-payments sender, and `secp521r1_hd_key_id` also return on failure without reading the rejected point [GRV-073914].
- **Decompression square-root chains stay within magnitude bounds and agree with `pubkey_load` at `x = 0` and `x = p - 1`.** Packed66 and compressed SEC1 parsers (`eckey_impl.h:25-64`, `group_impl.h:279-303`) supply `p521_fe_sqrt` with `curve_rhs` at magnitude 6 against its entry bound of 8, and each of the 519 squarings resets magnitude to 1 with width-masked limbs (static reading) [GRV-073625]. `p521_fe_sqrt` (`field_impl.h:37-65`) executes `1 + 518 = 519` squarings for `a^(2^519) = a^((p+1)/4)` and checks `r^2 == a`; because both `rhs(0) = b` and `rhs(p - 1) = b + 2` are quadratic residues with nonzero roots, `p521_ge_set_xo_var` and `secp521r1_pubkey_load` accept the same two points at `x = 0` and at `x = p - 1` (`0x01||0xff^64||0xfe`) while refusing `y = 0` and off-curve coordinates (static reading and own arithmetic) [GRV-073755].
- **Packed66, SEC1 compressed, Schnorr `R`, and raw 132-byte decoders reject `x >= p` and decode both `x = 0` parities cleanly.** `p521_eckey_pubkey_parse_packed` (`eckey_impl.h:23-39`) and `secp521r1_ec_pubkey_parse` (`p521_impl.h:278-292`) require `(pub66[0] & 0x7e) == 0`, extract bit 7 as `y_odd` and bit 0 as `x` bit 520, accept `x = 0`, recover `y0 = sqrt(b)` (even), and decode `0x00^66` to `(0, y0)` and `0x80||0x00^65` to `(0, p - y0)` (odd), matching SEC1 `0x02`/`0x03` and round-tripping through packed serialization (static reading and clean-room Python) [GRV-073785] [GRV-073867]. `secp521r1_schnorrsig_verify` (`schnorrsig/main_impl.h:109-111`) parses `R` via `p521_eckey_pubkey_parse_packed` and `p521_fe_set_bytes_limit` (not `set_bytes_mod`), strictly rejecting both `0x01||0xff^65` and `0x81||0xff^65` (`x = p`) rather than reducing to `x = 0` [GRV-073610]. SEC1 67-byte parsing (`eckey_impl.h:55-80`) enforces prefix `0x02`/`0x03`, zero spare bits (`input[1] & 0xfe == 0`), and `x < p` strictly on both `9x58` and `21x25` backends [GRV-073846]. `p521_ge_from_bytes` (`group_impl.h:875-889`) applies `p521_fe_set_bytes_limit` to both 66-byte halves without short-circuiting, rejecting `byte0 >= 0x02` and `0x01||0xff^65 = p` on both backends, setting infinity (`group_impl.h:369-377`), and returning `0` (static reading and Python arithmetic) [GRV-074151].

### Serialization, normalization, `x = 0` encoding, and zero-filled failure outputs

- **Finite `x = 0` points stay non-infinite and serialize distinctly in 132-byte internal and 66-byte packed forms.** `p521_ge_set_gej` (`group_impl.h:113-129`) copies `a->infinity` and scales `X`, `Y` without treating `X = 0` as infinity; `secp521r1_pubkey_save` (`p521_impl.h:259-276`) via `p521_ge_to_bytes` (`group_impl.h:862-873`) normalizes both coordinates and unconditionally writes `0x00^66 || BE66(y)` (`y != 0`), disjoint from the extended infinity sentinel `0x40 || 0x00^131` (`group_impl.h:895-911`), while `p521_eckey_pubkey_serialize_packed` (`eckey_impl.h:41-53`) writes `0x00^66` (even `y`) or `0x80 || 0x00^65` (odd `y`) (static reading and clean-room Python) [GRV-073592] [GRV-073919]. `secp521r1_pubkey_save` strictly reduces both coordinates to `[0, 2^521 - 2]` via `p521_fe_normalize` before `p521_fe_get_bytes` in both `9x58` and `21x25` backends [GRV-073860].
- **Weak normalization structurally omits the `normalized` flag checked by canonical consumers.** `p521_fe_normalize_weak` (`field_9x58_impl.h:84-101`, `field_impl.h:74-130`) assigns `magnitude = 1` without setting `normalized = 1`, whereas `is_odd`, `cmp_var`, and `get_bytes` assert `VERIFY_CHECK(a->normalized)` in `VERIFY` builds; the weak output range `[0, 2^521)` leaves exactly one ambiguous residue (`p` vs `0`), which inverts parity, breaks ordering, and serializes to the encoding rejected by `set_bytes_limit` (static reading) [GRV-073814].
- **Packed66 infinity guard, exact serialization flag matching, and `outputlen` checks hold on checked paths.** `p521_eckey_pubkey_serialize_packed` (`eckey_impl.h:41-53`) returns `0` on `a->infinity` before normalizing or writing `pub66`, and Schnorr adaptor `presign` and `preverify` reject `R == T` before serialization (static reading) [GRV-073416]. `secp521r1_ec_pubkey_serialize` (`p521_impl.h:292-318`, `secp521r1.h:110-130`) zeroes `*outputlen`, checks type byte `0x02`, and accepts only exact equality with `SECP521R1_EC_PACKED` (`0x202`), `SECP521R1_EC_COMPRESSED` (`0x102`), or `SECP521R1_EC_UNCOMPRESSED` (`0x002`), rejecting `PACKED | COMPRESSED` (`0x302`) and all extra bits while leaving the output buffer untouched (compiled `gcc 14.2.0` `-O2` and `-O1` ASan/UBSan sweep of 65,584 calls) [GRV-073832]. For `SECP521R1_EC_PACKED`, `ARG_CHECK(len >= 66)` is enforced at `p521_impl.h:306-308` before `memset(output, 0, len)` at line 318 (the known zero-fill aliasing of `output` on invalid `pubkey` at lines 318-319 is already published in `FND-106430`, alongside `FND-106209` for `pubkey_cmp`; static reading) [GRV-073643].
- **Zero-filling a 132-byte `secp521r1_pubkey` on failure writes off-curve `(0, 0)`, never packed66 `(0, y_even)`.** `secp521r1_ec_pubkey_parse` (`p521_impl.h:278-290`) executes `memset(pubkey, 0, sizeof(*pubkey))` at line 282 immediately after `ARG_CHECK(pubkey != NULL)` and strictly before `ARG_CHECK(input != NULL)` (line 283) and inner parsing (line 284), so every failure with non-NULL `pubkey` leaves `0x00^132` (`y = 0`), which `secp521r1_pubkey_load` rejects (static reading) [GRV-073533] [GRV-073698] [GRV-073754]. Likewise, `secp521r1_ec_pubkey_combine` (`p521_impl.h:760-785`, `memset` at line 767 immediately after `ARG_CHECK(pubnonce != NULL)` and before `n >= 1`, NULL array/entry checks, key loading, and infinity-sum rejection) zeroes its 132-byte affine struct to `(0, 0)` on every failure with a non-NULL output pointer distinct from the input objects (`GRV-073849` confirmed via compiled `gcc 14.2.0` `-O2` harness with a returning callback across `n = 0`, NULL pointers, all-zero key, `P + (-P)`, and mid-loop bad key; `GRV-073558` via static reading) [GRV-073558] [GRV-073849]. In `secp521r1_ec_pubkey_tweak_add` (`p521_impl.h:694-708`), once argument checks pass and `memset(pubkey, 0, sizeof(*pubkey))` at line 702 is reached, the zero-filled 132-byte affine struct encodes `(0, 0)` rather than packed66 `(0, y_even)` and is rejected by `secp521r1_pubkey_load` (static reading) [GRV-073559].

### Scalar arithmetic, keypair/seckey tweaks, and decoder type boundaries

- **Unreduced P-521 scalars abort in `VERIFY` builds; in release builds `scalar_mul` stays canonical for `< 2^521` while `scalar_add` can stay `>= n`.** With `VERIFY` enabled, `p521_scalar_add` and `p521_scalar_mul` abort on inputs `>= n` (`scalar_impl.h:83-86, 252-257, 288-293`, `src/util.h:167-172`). Without `VERIFY`, `p521_scalar_add` performs only one conditional subtraction of `n`, leaving sums `>= 2n` congruent mod `n` but `>= n` (up to 522 bits), whereas `p521_scalar_mul` folds twice (`m2 < 2n`, `m2[9] == 0`) and returns canonical `(a * b) mod n` in `[0, n - 1]` for all 521-bit inputs `< 2^521`; no traced library byte caller supplies an unreduced scalar (static reading and clean-room Python limb models across 2,025 unreduced and 150 mixed pairs) [GRV-073513].
- **Tweak paths reject overflow and nonzero top 7 bits, preserve canonical outputs on success, and wipe outputs on failure after argument checks.** In `secp521r1_keypair_tweak_add` (`extrakeys/main_impl.h:82-127`), passing an unmasked 66-byte SHAKE256 digest fails closed via `p521_scalar_set_b66` (`scalar_impl.h:209-224`) with probability `1 - n/2^528 ≈ 127/128` (`99.22%`), wiping all 198 bytes of `keypair->data` and returning `0` (missing header documentation for `[0, n - 1]` is tracked in `FND-106146`; static reading) [GRV-073793]. At line 103, `p521_scalar_cmov(&sk, &p521_scalar_one, !ret)` uses `volatile int vflag` and 9-limb masks (`scalar_impl.h:555-566`) with caller-guaranteed binary `!ret` while `ret` is still classified, with no C source-level branch on `!ret` (2,000-case Python model) [GRV-073401]. On `ret == 1`, both `keypair_tweak_add` branches write a canonical scalar in `[1, n - 1]` with `byte0 in {0, 1}` via `p521_scalar_get_b66`, and on `ret == 0` (given non-NULL `keypair` and `tweak66` passing argument checks) leave the keypair zeroed (104,312-case Python model) [GRV-073797]. In `secp521r1_ec_seckey_tweak_add` (`p521_impl.h:659-682`, `eckey_impl.h:106-109`), given non-NULL `seckey66` and `tweak66`, nonzero `hi = w[8] >> 9` in `seckey66` makes `p521_scalar_set_b66_seckey` set `ret = 0` and zero `sec`, while nonzero `hi` in `tweak66` makes `p521_scalar_set_b66` set `overflow = 1` and reduce `term mod n` so static `p521_eckey_privkey_tweak_add` runs branchlessly; either case wipes `seckey66` to `0x00^66` and returns `0` (static reading) [GRV-073798].
- **Private-key tweak multiplication is fixed-loop at C source level, and no enumerated caller in the inspected files passes scalar buffers to `p521_fe_set_bytes_limit`.** At release C source level, `p521_eckey_privkey_tweak_mul` (`eckey_impl.h:124-128`, wrapper `p521_impl.h:710-725`) calls `p521_scalar_mul` (`scalar_impl.h:288-332`) unconditionally with fixed loop dimensions `(18,9,9)`, `(14,9,5)`, `(10,5,5)`, masked final subtraction, and aliasing-safe output writes after input reads for all inputs `< 2^521` (4,056,196 integer-model pairs and 96,100 exact 64-bit limb pairs) [GRV-073825]. Among the callers enumerated in the files inspected by `GRV-073531` (packed66 and SEC1 decoders in `eckey_impl.h:30-72`, group layer, `pubkey_load`, and silent-payments helper), every caller passes a point coordinate rather than a scalar to `p521_fe_set_bytes_limit` (`field_9x58_impl.h:262-272`, `field.h:95`); C typing blocks storing a `p521_fe` as a scalar, though the untyped `const unsigned char *` input does not by itself prevent misapplying the field range check (`[n, p)` gap of 259 bits, density `2^-262.4937` over 521-bit inputs; static reading) [GRV-073531].

### Storage aliasing, batch inversion, HD SHAKE256, self-test, alignment, and reference parity

- **`p521_ge_storage_cmov` is aliasing-safe for `r == a`, and batch inversion skips infinity entries.** `p521_ge_storage_cmov` (`group_impl.h:858-861`) and `p521_fe_storage_cmov` (`field_9x58_impl.h:359-370`, `field_21x25_impl.h:312-323`) carry no `restrict` qualifiers and update each word independently via `(r->n[i] & mask0) | (a->n[i] & ~mask0)`, preserving every bit identically for `r == a` on both `flag = 0` and `flag = 1`, including synthetic `x = 0` points and all 352 `p521_ecmult_gen_prec_table` entries (sole production caller `ecmult_gen_impl.h:87` uses a distinct stack local; compiled C89 `gcc 13.3.0 -DVERIFY` ASan/UBSan across `INT128`, `INT128_STRUCT`, and `INT64`) [GRV-073887]. On infinity input, `p521_gej_impl_double_var` (`group_impl.h:506-521`) writes `rzr = 1`; `p521_ge_impl_set_all_gej_var` (`group_impl.h:190-227`) skips infinity entries in all passes (returning early on all-infinity batches), and `p521_ecmult_strauss_batch` (`ecmult_impl.h:591-633`) includes only active nonzero-scalar, non-infinity points in its prefix product (static reading and 254-case Python model) [GRV-074144].
- **Inspected HD SHAKE256 operations have no secret-dependent C control flow, and `p521_selftest_memcmp` gates context creation against GCC PR 95189.** For the inspected SHAKE256 operations in `secp521r1_hd_master` (32..64-byte seeds) and `secp521r1_hd_derive_priv` (66-byte parent scalar in hardened derivation; packed public key in normal derivation; 130-byte squeeze within one 136-byte rate block), `modules/hd/main_impl.h:47-179` and `shake256_impl.h:39-147` use 24 fixed Keccak rounds and public position-driven XOR/rate branches with no secret-dependent branches or table lookups (static reading and Python state-position check; not a whole-HD or compiled-code proof) [GRV-073670]. `p521_selftest_memcmp` (`p521_impl.h:79-118`) executes upstream `libsecp256k1`'s exact GCC bug 95189 canary (`char a[] = "\0abc"; volatile int res = memcmp(a, "\0\0\0\0", 4); return res != 0;`) during context creation via `p521_selftest_passes()` before `secp521r1_ec_pubkey_cmp` (`L329-345`) can compare `0x00`-prefixed `x = 0` packed66 keys on dynamically created contexts (static reading; static-context bypass was not audited) [GRV-073525].
- **Preallocated-context alignment behavior and `reference.py` parity are confirmed at this pin.** Execution under `gcc 14.2.0` `-O1 -g -fsanitize=alignment -fno-sanitize-recover=alignment` on x86-64 confirms the previously noted alignment gap: `secp521r1_context_preallocated_create` and `_clone` (`p521_impl.h:148-195`) cast `void *prealloc` to the context struct (344 bytes, 8-byte alignment in the tested x86-64 build) with no runtime alignment check and no alignment requirement stated in `p521/include/secp521r1_preallocated.h`, halting at lines 166 and 193 on a byte-aligned `arena + 1` block while `-O2` on x86-64 runs clean [GRV-073645]. Curve constant `B` in `p521/tools/reference.py:29` is bit-for-bit identical to SEC 2 v2 / FIPS 186-4 and both `21x25` (`curves/secp521r1.h:16`) and `9x58` (`L40`) `P521_B_LIMBS` tables [GRV-073961], and `reference.py:43-47` `is_on_curve` matches C `p521_ge_impl_is_valid_var` (`group_impl.h:343-353`) on all finite canonical `(x, y)` including `(0, +/-sqrt(b))`, `(0, 0)`, and all `(x, 0)`, differing only on infinity (`True` vs `0`) [GRV-074170].

## Unverified boundaries

- **Compiled machine-code branchlessness and hardware timing remain unverified for source-only constant-time checks.** Records establishing source-level branchlessness or fixed-loop control flow for `p521_scalar_cmov`, `p521_scalar_mul`, and HD SHAKE256 did not compile or inspect target assembly, 32-bit vs 64-bit codegen, or hardware timing across compilers [GRV-073401] [GRV-073670] [GRV-073825].
- **Release builds strip `VERIFY_CHECK` guards on internal helpers.** Without `VERIFY`, `p521_scalar_add` does not abort on unreduced inputs `>= n` and can return a non-canonical sum `>= n` if ever called directly with unreduced scalars [GRV-073513]; `p521_scalar_get_b66` performs no masking on unreduced scalars and branch 2 of `secp521r1_keypair_tweak_add` does not verify `pk == sk*G` on hand-assembled inconsistent keypairs [GRV-073797]; `p521_fe_normalize_weak` leaves `p = 2^521 - 1` unreduced and canonical-consumer assertions are absent in release builds [GRV-073814]; and `p521_ge_from_bytes` does not check the curve equation, leaving on-curve validation to callers [GRV-074151].
- **Type-level and caller-contract boundaries require external caller discipline.** Because `p521_fe_set_bytes_limit` accepts an untyped `const unsigned char *`, C's type system does not stop callers from misapplying it as a scalar range check (leaving the 259-bit `[n, p)` gap), and `GRV-073531`'s caller enumeration explicitly excludes unfetched modules (such as recovery or musig) [GRV-073531]. Callers hashing to `tweak66` must mask `tweak66[0] &= 0x01` (tracking `FND-106146`) [GRV-073793], callers supplying preallocated context memory must supply suitably aligned buffers (8-byte alignment in the tested x86-64 build; strict-alignment hardware was not tested) despite the absent header rule and runtime check [GRV-073645], and callers ignoring failed `secp521r1_ec_pubkey_serialize` return values remain subject to the previously filed `0x00^66` zero-fill aliasing in `FND-106430` [GRV-073643].
- **Scope exclusions across checked paths.** `GRV-073401`, `GRV-073525`, and `GRV-073592` did not evaluate static-context or unbuilt-context paths (`FND-106428`), `GRV-073559` did not establish zero-filling on failures preceding `memset` at line 702 (such as `ARG_CHECK(tweak66 != NULL)` with a returning callback), `GRV-073416` is bounded to Schnorr and adaptor callers, and `GRV-074170` notes that `reference.py` `is_on_curve(None)` returns `True` whereas C `p521_ge_impl_is_valid_var` returns `0` for infinity.
