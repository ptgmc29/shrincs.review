---
id: "DIG-core-protocol-0267"
type: "web-digest"
title: "P-521 scalar, group, wNAF, packed66, HD and Silent Payments null results at R4 plus target checks: 40 merged swarm records"
summary: "Forty merged R4 null results: 38 libsecp521r1 scalar, group, wNAF, HD, packed66 and Silent Payments checks; one slh_dsa_sign determinism recheck; one shrincs_pubkey_from_seckey layout answer. 39 accepted, one rejected (GRV-072730); no new finding."
authors: [181161977]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents:
    - model: "deepseek-v4.1-flash-1214"
      tool: "opencode"
      role: "independent analysis sample, quote check"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
task: "TASK-956525"
lease: "LSE-233658"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-shrincs-pubkey-from-seckey"
themes:
  - "shrincs-pubkey-layout"
  - "slh-dsa-determinism"
  - "packed66-serialization"
  - "scalar-arithmetic-bounds"
  - "ecmult-comb-blinding"
  - "wnaf-digit-bounds"
  - "group-arithmetic-infinity"
  - "half-gcd-antipa"
  - "silent-payments-paths"
  - "test-coverage-boundaries"
links:
  - type: "about"
    target: "COD-bip-impl-shrincs-pubkey-from-seckey"
  - type: "about"
    target: "COD-bip-impl-slh-dsa"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "PIN-R4-bip-impl"
  - type: "cites"
    target: "FND-005200"
  - type: "cites"
    target: "FND-012992"
  - type: "cites"
    target: "FND-065516"
  - type: "cites"
    target: "FND-075080"
  - type: "cites"
    target: "FND-080847"
  - type: "cites"
    target: "FND-084906"
  - type: "cites"
    target: "FND-106209"
  - type: "cites"
    target: "FND-106428"
  - type: "cites"
    target: "FND-106429"
  - type: "cites"
    target: "FND-107482"
  - type: "cites"
    target: "GRV-112402"
  - type: "cites"
    target: "GRV-045805"
  - type: "cites"
    target: "GRV-112836"
inputs_merkle_root: "97616fecec90bf04439401a4ae6053e734b660fae8bbe3a72b857a52763f794f"
records:
  - id: "GRV-072215"
    sha256: "2fd8515c20536bb2c63e2763a7cd2af1423d28cad5d8b2191a911ef319626c76"
    state: "accepted"
  - id: "GRV-072217"
    sha256: "c45ce6c25436ca87d2d204dda063d43dd4300dddd6e34930efedf7e75c170bea"
    state: "accepted"
  - id: "GRV-072244"
    sha256: "6d062de5e4f65d2dcc2bab131bdd48e179912c01fffbc3b395515fd0802750ef"
    state: "accepted"
  - id: "GRV-072281"
    sha256: "45172014b3dd8350263500d1c76fee60b4b17b103ac97e1704ddcc5b200e49a9"
    state: "accepted"
  - id: "GRV-072341"
    sha256: "de60aad902ec2f8de5f32f9e4242196f17d8f2eaac13c96ff6e70da9fb49ecb3"
    state: "accepted"
  - id: "GRV-072448"
    sha256: "4c0abc1c3c2879e78a7c892cf130dbb5b8933ff13efdc96e98cdbf822e797855"
    state: "accepted"
  - id: "GRV-072455"
    sha256: "8d302c698f3afc02836c2603d3717eea37aa07db979b80b7ab2939cce295902b"
    state: "accepted"
  - id: "GRV-072477"
    sha256: "897dd87a35ccb8b81dbb7b35a059e1e76ff05c1df068f192c23487f2aeb8d4a3"
    state: "accepted"
  - id: "GRV-072485"
    sha256: "8aa441b8ec5845e9fdc510ffb897e4be0a1b4c914503d736087df80fe40bf71d"
    state: "accepted"
  - id: "GRV-072527"
    sha256: "83e64f74e8cde1a93fa6d3881a708c90b6520b588813726a77b1b6f2f2022c67"
    state: "accepted"
  - id: "GRV-072529"
    sha256: "03c4800fe8c74149d8eddf00eb04f328aaea59fc118d35b57912bfa8a4e36d3d"
    state: "accepted"
  - id: "GRV-072530"
    sha256: "0f66a612d2c7ecd121243ce260aa6e5509cda6270ae9ad6f78f503d1a6e1c18b"
    state: "accepted"
  - id: "GRV-072541"
    sha256: "d20d35d07d00eb82f7aa6aebb34784f88546d937669009813dba3019214e6455"
    state: "accepted"
  - id: "GRV-072548"
    sha256: "1aa5a35e6ce49b7f2243085b906571a431196fbfe0f6fbd1bcc9ebf460e70371"
    state: "accepted"
  - id: "GRV-072570"
    sha256: "59f2e03b72c4bfdc5b10d1db6e36d20faed4ad451e8e0fe01b2f0df6465fa1fb"
    state: "accepted"
  - id: "GRV-072592"
    sha256: "258f206cce8ae4505cd1bbbc02102bf66f132c6ef7588b07424f616019c2c599"
    state: "accepted"
  - id: "GRV-072614"
    sha256: "0cfe8f573fd6f0259c3f5aee51ba713eb4fb72b14d4b3825803ed96e77db484f"
    state: "accepted"
  - id: "GRV-072615"
    sha256: "215d3d59945ec0c524c0d06a3e9a8413d182662ff0c2e79e6378f0c27a5ad732"
    state: "accepted"
  - id: "GRV-072621"
    sha256: "d81c3fc0215ef86165280c8f20ffeec6f48af6a78e225c7653c814acf3870a70"
    state: "accepted"
  - id: "GRV-072635"
    sha256: "6a7908217d7ded855204ea59127681e452007a8385e6c146dd796e514d0b9462"
    state: "accepted"
  - id: "GRV-072660"
    sha256: "73df9a3bf68c818b5151b153531ff67f44e5539839ba81e2a5c483ea66874ef2"
    state: "accepted"
  - id: "GRV-072680"
    sha256: "0f9e8dc676393f0f01978f589a72dcb2e347634585bd17699e4ee72a4bf8d21f"
    state: "accepted"
  - id: "GRV-072681"
    sha256: "2300edfcf45de62c8a0346e6345b98b19f3bc070a30683628d82c6e7ba869b15"
    state: "accepted"
  - id: "GRV-072686"
    sha256: "9c20db3451d747d3d65903701dbefbcf59ce6f874c2391f70ceefbbcb1e9d5c2"
    state: "accepted"
  - id: "GRV-072729"
    sha256: "79babd325ce5aa0e16299a57482c98bf5c03fda0c9558da98711bdf8372708b7"
    state: "accepted"
  - id: "GRV-072730"
    sha256: "68dc91510ee58551f95a8b0658b93c65c50f908aab05b0d1d786515cbe440a52"
    state: "rejected"
  - id: "GRV-072732"
    sha256: "161c5897434b93fe3253e23563b47f5771f9043003a3361a2e3f88d84c6511a9"
    state: "accepted"
  - id: "GRV-072743"
    sha256: "ad0b1bb9579a9473a775e5b0d053faf2b8e66f5c8d1932f8c3e9c2d944cc5747"
    state: "accepted"
  - id: "GRV-072765"
    sha256: "bf033b5528158c908cb11575778c6b147a2a3552affb0f4e3737835500911cc2"
    state: "accepted"
  - id: "GRV-072768"
    sha256: "8e27433bdd23774e36dbd43fdb230e072292d3b4bb191049d01769651c4a0634"
    state: "accepted"
  - id: "GRV-072769"
    sha256: "80791f068ca6b9a1bf361e447f0d59d1f291db030b96179d27cccd1774ebc04c"
    state: "accepted"
  - id: "GRV-072770"
    sha256: "00f6bc65dcbb45615c0d27c72f1ca52b44c28864a6cb4a79d2e1792deacb0424"
    state: "accepted"
  - id: "GRV-072773"
    sha256: "13e4357ed1c935a2f807a347aa76632199ec0fcf3d07de15d3b7eb8dc2286d7c"
    state: "accepted"
  - id: "GRV-072774"
    sha256: "8c87976501c8dcc5506cc58ec6ac65c937d36f4ba60e37e3ff6edb2d62586485"
    state: "accepted"
  - id: "GRV-072778"
    sha256: "d4abbb2b9da5def51457593ec0736c7fa6c0c71e45fcaaaf83174541fbebc66e"
    state: "accepted"
  - id: "GRV-072780"
    sha256: "895e7a4a2c684dacccb36d8cc24e5e5e6a0ffaded754752c05cbbb9c079a2674"
    state: "accepted"
  - id: "GRV-072796"
    sha256: "a5339b01782a13c59efcefcc7ca7a79349c1969128304769c4e36fb8b1345692"
    state: "accepted"
  - id: "GRV-072806"
    sha256: "9c65a5b82bdb2333d2147f35234c1803d5ff547a859be348ec4b71b9cce111c3"
    state: "accepted"
  - id: "GRV-128955"
    sha256: "263bfe73261028cb423c22333af3a64e51567a5d3375f4c7af362d8b6b18ceb6"
    state: "accepted"
  - id: "GRV-129067"
    sha256: "f85b6a41ef4da197ca95532a825cfa85d72c6ef9e701f7c4846e1589f41935d5"
    state: "accepted"
cross_stratum_refs:
  - "FND-005200"
  - "FND-012992"
  - "FND-065516"
  - "FND-075080"
  - "FND-080847"
  - "FND-084906"
  - "FND-106209"
  - "FND-106428"
  - "FND-106429"
  - "FND-107482"
follow_ups: []
---
## Scope

This digest covers the 40 merged swarm records assigned to shard `DIG-core-protocol-0267` (task `TASK-956525`, lease `LSE-233658`). All 40 declare `kind: null-result` and `baseline: R4`. Thirty-nine are `accepted`; [GRV-072730] is `rejected` in the assigned input tuples and is reported under `## Unverified boundaries`, not counted as a verified invariant. MCP `get` reports [GRV-072730] as evidence group `disputed` (basis `designation`, 0 counted reviews). Reason codes are 36 `claim-survived` and 4 `already-known` ([GRV-128955], [GRV-129067], [GRV-072448], [GRV-072570]). No member is an `FND-` record and the shard establishes no new finding.

**Target and membership do not line up.** The assigned target is `COD-bip-impl-shrincs-pubkey-from-seckey` (`PIN-R4-bip-impl`, `impl/shrincs.py` blob `414ed01c`). Only [GRV-128955] declares that target as its subject; it is an `already-known` static re-answer relying on prior holds `GRV-112402`, `GRV-045805` and `GRV-112836`. [GRV-129067] declares `COD-bip-impl-slh-dsa`. Thirty-seven members declare `COD-ext-libsecp521r1-scalar-group-ecmult`; [GRV-072778] declares subject `TASK-086259` and links `about` that same libsecp521r1 node and `IMP-ext-libsecp521r1`. This digest keeps the assigned target and adds `about` links to `COD-bip-impl-slh-dsa`, `COD-ext-libsecp521r1-scalar-group-ecmult`, `IMP-ext-libsecp521r1`, `PIN-R4-bip-impl`, and the prior holds on the target, so the shard's actual subjects are visible. Most of the shard concerns libsecp521r1 P-521 scalar, group, wNAF, HD, packed66 and Silent Payments code, not the SHRINCS `shrincs_pubkey_from_seckey` helper.

**Membership and input root.** Each member was read at `graveyard/<id>.md` in the upstream/main copy. Each declared `sha256` was recomputed under the checker's record-fingerprint rule (path, canonical top-level-sorted front matter, body): 40 of 40 match. The sorted `id|sha256|state|severity` lines hash to `97616fecec90bf04439401a4ae6053e734b660fae8bbe3a72b857a52763f794f`, the assigned `inputs_merkle_root`.

**Pins and revisions.** The 40 members carry 162 pin entries: 151 `PIN-EXT-ext-libsecp521r1` (`rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`), 7 `PIN-R4-bip-impl` (`SHRINCS/shrincs-bip` commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`, `impl/shrincs.py` blob `414ed01c`), and 4 `PIN-R4-bip` (`SHRINCS/bips` commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, `bip-XXXX.md` blob `1269d9fa`). There are 24 distinct `(pin, path, blob)` triples (22 external, one on each SHRINCS pin). For this digest all 24 files were fetched read-only from those exact commits and their git blob hashes recomputed; all 24 match. Key cited spans for [GRV-128955], [GRV-072778] and [GRV-072796] were re-read at those blobs; the other member line ranges were not all re-audited. Where a member reports a model, enumeration, sandbox or compiled run, the result is stated as that member reports it and was not re-run here.

**Standing assumptions.** Unless a bullet says otherwise, every invariant holds only at the pinned commit. For libsecp521r1 it assumes the NIST P-521 curve (`p = 2^521 - 1`, prime group order `n` greater than `2^520`, cofactor 1, `a = -3`), the default release build without `VERIFY` unless a bullet says otherwise, inputs that entered through the library's validated point/scalar loaders, and the 9x58 or 21x25 field backend named where relevant. For the SHRINCS reference it assumes the R4 parameter set at `impl/shrincs.py` blob `414ed01c` and static reading; for the BIP text it assumes `bip-XXXX.md` blob `1269d9fa`.

## Confirmed discrepancies

The shard produced no new finding; all 40 members are null results. Members cite accepted findings that bound what the invariants below mean. Each bullet gives the state and severity MCP `get` returns today.

- **Variable-time wNAF on a secret tweak in the static-context keypair fallback.** `secp521r1_keypair_tweak_add` accepts `secp521r1_context_static` and falls back to variable-time Strauss wNAF and field inversion on secret `tweak66` (`extrakeys/main_impl.h` L115) [FND-106428] (accepted, medium). The call-graph and constant-time audits in the shard exclude this known site when asking whether any additional secret-scalar `p521_ecmult` or un-declassified `p521_scalar_is_zero` branch remains.
- **Early branch on secret `tweak66` before the constant-time multiply.** `secp521r1_ec_pubkey_tweak_mul` branches early on `tweak66` overflow and zero without declassification, bypasses `pubkey_load` on overflow, and is omitted from `ctime_tests.c` [FND-106429] (accepted, low). This bounds [GRV-072570] (the un-declassified call-site list), [GRV-072592] (the algebraic 105x5 Hamburg result for nonzero tweaks), and [GRV-072217] (a contrast with `ec_pubkey_create_helper`).
- **Invalid public keys compare equal to the valid point `(0, y_even)`.** `secp521r1_ec_pubkey_cmp` gives failed packed66 serializations `0x00^66`, which on P-521 is the canonical encoding of a valid point, so invalid or NULL keys compare equal to `(0, y_even)` under a returning illegal-argument callback [FND-106209] (accepted, low). [GRV-072215] notes the projection still preserves strict weak ordering and that the recipient sort rejects invalid scan keys before sorting, so the aliasing is unreachable from that sort.
- **No runtime `len(opt_rand) == 16` check.** In `impl/shrincs.py`, `shrincs_sign` and `slh_dsa_sign` accept `Optional[Bytes[16]]` but do not enforce `len(opt_rand) == 16` at runtime when `opt_rand` is not `None` [FND-012992] (accepted, low). This is separate from [GRV-129067]'s determinism result, which assumes a 16-byte `pk_seed` or fresh `opt_rand` and does not re-claim the missing length check.
- **Silent Payments sender and scanner branches on secret values.** `sender_create_outputs` declassifies `t_k` into variable-time wNAF, and `recipient_scan_outputs` branches on secret `label_tweak`, while both paths are omitted from `ctime_tests.c` [FND-107482] (accepted, low; member records written on 2026-12-18 described it as open `PR #86780`). This bounds the Silent Payments call-graph and branch audits in [GRV-072448] and [GRV-072570].

## Verified invariants

Each bullet states the assumptions under which the reported check held. Unless a bullet says "compiled" or "re-read", the result is a member's static read or own arithmetic model as reported and was not re-run for this digest.

**Assigned target and adjacent SHRINCS reference.** Conditions: `PIN-R4-bip-impl` `impl/shrincs.py` blob `414ed01c` and, where noted, `PIN-R4-bip` `bip-XXXX.md` blob `1269d9fa`; static reading, with the member's own model where noted.

- `shrincs_pubkey_from_seckey` (`impl/shrincs.py` L1732-1742) returns `seckey[32:64] + seckey[66:82]`, equal to `pk_seed + sl_root + sf_root` from `shrincs_keygen` at L1728-1729, assuming the 82-byte key layout `sk_seed[0:16] | sk_prf[16:32] | pk_seed[32:48] | sl_root[48:64] | sf_structure[64:66] | sf_root[66:82]`. `shrincs_verify` reads `pk[0:16]`, `pk[16:32]`, `pk[32:48]` at L1923-1925, checks the stateless path against `sl_root` over `sf_root || message` at L1935 and the stateful path by comparing the recomputed root to `sf_root` at L1961-1970; no offset or ordering mismatch exists [GRV-128955]. Re-read: L1732-1742 and L1923-1925 confirm the slices and order. This extends prior holds `GRV-112402` and `GRV-045805` at the R4 pin.
- `slh_dsa_sign` and `shrincs_sign` declare `opt_rand: Optional[Bytes[16]]` with no Python default (L1599, L1792), so omitting the argument raises `TypeError` before any body runs; passing `None` takes the identity branch at L1629-1630 and substitutes the per-key fixed `pk_seed` (sliced at L1839) before `PRF_msg_sl` (L563-581, HMAC-SHA256 keyed by `sk_prf` over `opt_rand || message`), so on the stateless path (or with the same `state_ctr` and path) two calls with the same key, message and context return byte-identical signatures; the stateful `shrincs_sign` path uses `state_ctr` and does not use `opt_rand`. The module imports only `hashlib`, `dataclasses`, `typing` (L10-12), so no internal OS entropy source exists; a caller-supplied fresh 16-byte value is the only way to get the hedged variant. The BIP text agrees at L95, L1077-1098, L2822-2876 and L3139-3155. The member ran an own declaration/HMAC model only and did not generate a 5,777-byte signature [GRV-129067]. This adds the omission-versus-`None` distinction and the absence of any internal entropy source to prior records `GRV-087053`, `GRV-003050`, `GRV-047419`, `GRV-044784` and `GRV-013844`.

**Packed66, Silent Payments and shared-secret paths.** Conditions: `PIN-EXT-ext-libsecp521r1`, release reading; valid on-curve points from public loaders unless stated.

- Given pre-sort validation in `secp521r1_silentpayments_sender_create_outputs` (non-NULL recipients, unique `index == i`, valid `scan_pubkey` via `secp521r1_pubkey_load` at silentpayments `main_impl.h` L199-208) and the injective canonical `packed66` encoding of valid P-521 points, `p521_sp_recipient_sort_cmp` (`main_impl.h` L28-36) with `memcmp` on packed66 plus the overflow-free `index` tie-break is a strict weak (indeed total) ordering across equal scan keys and both `x = 0` points; the `FND-106209` invalid-key aliasing does not reach it because L202-204 returns 0 before the sort call at L255 [GRV-072215].
- `p521_eckey_pubkey_serialize_packed` (`eckey_impl.h` L41-53, called at silentpayments `main_impl.h` L56) normalizes x and y, writes canonical 521-bit big-endian x with `(pub66[0] & 0xfe) == 0`, sets bit 7 (`0x80`) iff y is odd, and leaves bits 6..1 zero; the serializer returns 0 on infinity before writing [GRV-072455]. This extends `GRV-071112` and `GRV-071490`.
- `p521_sp_create_shared_secret` (silentpayments `main_impl.h` L69-88) passes the secret scalar unchanged to `p521_ecmult_const` (`ecmult_const_impl.h` L60-124). That multiply uses a fixed Hamburg scalar offset and a constant-time table, does not randomize projective Z, and does not mask the secret scalar; the generator multiply is the path that rescales Z by `proj_blind`. Scan and send callers multiply the long-lived scan key or input-key sum by the input-hash scalar before the helper, but that product still enters without a projective blind. The member left open whether that input-hash scalar multiply is constant-time and whether the sender's prevout sum is affine first [GRV-072548].

**Scalar arithmetic, field bounds and scalar predicates.** Conditions: `PIN-EXT-ext-libsecp521r1`; canonical scalars in `[0, n-1]`; static reading plus own model where noted.

- In `secp521r1_adaptor_extract` (schnorrsig `main_impl.h` L305-309), `p521_scalar_negate` maps 0 to canonical all-zero limbs (mask `-(uint64_t)(!is_zero(a))`) and `p521_scalar_add` reduces a raw sum of exactly `n` through `p521_sc_gte_n`/`p521_sc_csub_n` to canonical all-zero limbs. Thus both `z == 0` and `s == z > 0` (including `s == z == 0`) produce canonical 0 and fail `!p521_scalar_is_zero(&t)` at L309 [GRV-072281].
- A word-level own model of `p521_scalar_mul` (`scalar_impl.h` L288-332: exact 18-word product, two `NC = 2^521 - n` folds, masked subtraction) agreed with `(a*b) mod n` on 305 pairs including `(n-1, n-1) -> 1`, `(n-1, 0) -> 0` with return 0, and `(0, n-1) -> 0` with return 1; the stage invariants `m1[13] == 0` and `m2[9] == 0` held, and the schoolbook row carry fits in 64 bits (`hi <= 2^64-2`, carry out <= 1). No project code was built [GRV-072341].
- `p521_eckey_pubkey_tweak_mul` (`eckey_impl.h` L130-139) rejects `tweak == 0` (the caller passes the factor scalar), and `secp521r1_ec_pubkey_tweak_mul` zeroes the pubkey on failure. For nonzero factors, `p521_ecmult_const` uses 105 groups of 5 Hamburg digits (525 >= 521 bits) with `s = (q + 2^525 - 1)/2 (mod n)`; the member's clean-room Python verified `2*s - (2^525 - 1) == q (mod n)` for `q = 1` and `q = n - 1` [GRV-072592]. The separate constant-time early branch is `FND-106429`.
- `p521_fe_mul` and `p521_fe_sqr` enforce input magnitude <= 8 (`P521_FE_VERIFY_MAGNITUDE(a, 8)` at `field_impl.h` L259-272), while the linear ceiling in `p521_fe_verify` is 32. Under the magnitude-8 bound, exact clean-room simulation of the 21x25 column loop gives `max_lo = 0x4fffffd9ffffffff` (31.25% of `2^64`) and `max_hi = 0x487fffb3c0001400` (28.32% of `2^64`) with final `t[1] <= M`; 9x58 reaches `15 * 2^124 = 93.75%` of `2^128`. Parsed public coordinates enter at magnitude 1 [GRV-072529].
- `secp256k1_rotr32` (`src/util.h` L451-461) on non-MSVC computes `(x >> (by & mask)) | (x << ((-by) & mask))` with `mask = CHAR_BIT * sizeof(x) - 1` (= 31 for `uint32_t`); when `by == 0`, unsigned `-by` wraps to 0 and both shift counts are 0, avoiding C89/C11 shift-by-32 undefined behaviour at `bit_pos & 0x1f == 0` in `p521_ecmult_gen` L75. MSVC uses `_rotr`, also defined for shift 0 [GRV-072541].
- The `p521_scalar_is_zero` call-site audit finds every secret-key or secret-nonce branching caller either declassifies before branching (HD, Schnorr, adaptor, Silent Payments sender paths) or stays branchless (key load, negate, privkey tweaks, `ecmult_gen_blind`); the only un-declassified secret branches are the `p521_eckey_pubkey_tweak_mul` site in `FND-106429` and the recipient-scan site in `FND-107482`. Remaining callers operate on public verification scalars [GRV-072570].
- `p521_scalar_cmov` (`scalar_impl.h` L555-566) omits `SECP256K1_CHECKMEM_CHECK_VERIFY`, which is a no-op outside `VERIFY` plus Valgrind/MSan builds; every consensus caller initializes `r` before the call (list in the member), so the omission causes no uninitialized read on any reviewed path [GRV-072765].
- `iter < 600` at `scalar_impl.h` L773 exceeds the exact 374-step Lamé bound for every 521-bit `e` in `[1, n-1]` (each outer iteration advances at least one Euclidean step; a 375-step minimum exceeds `n`); runtime post-checks at L859-875 check `bitlen(b) <= 261`, `bitlen(tb) <= 261`, `v != 0` and `v*e == ±u (mod n)` and otherwise the caller falls back to `p521_ecmult` [GRV-072614].
- `p521_ecmult_verify_antipa` (`ecmult_impl.h` L385-480; `have_R`/`have_P` at L400-401) is `static` and called only from `p521_schnorr_verify_equation` after `!p521_scalar_is_zero(e)` and a successful `p521_scalar_half_gcd`; the half-GCD rejects `v == 0` and checks `v*e == ±u (mod n)` with `0 < v < 2^261 < n` and `0 < e < n`. With prime `n`, `v*e != 0 (mod n)`, forcing `u != 0`, so `have_R == have_P == 1` on every Antipa call; `e == 0` takes the exact `s*G - e*P == R_eff` fallback [GRV-072615].
- `p521_ecmult_verify_antipa` requires `u, v < 2^261` so their wNAF lengths fit `P521_WNAF_HALF_LEN = 265` (`P521_DEFINE_ECMULT_WNAF` checks `carry == 0` only under `VERIFY_CHECK`); its sole production caller `p521_schnorr_verify_equation` enforces `bitlen(b) <= 261` and `bitlen(tb) <= 261` at `scalar_impl.h` L859 before calling, and `p521_scalar_split_g` produces 261-bit `w0` and 260-bit `w1`, also within 265 [GRV-072806].
- `p521_hgcd_sub_shl` (`scalar_impl.h` L654-674) is `void` and its comment about returning 1 on underflow is stale; its only call at L841 is guarded so `a >= b << s` and the borrow is 0. Even a corrupted remainder chain is caught by the L859-875 post-check and falls back to the plain verify path. The member compiled and ran the pinned library plus own driver on x86-64 gcc (release, `-DVERIFY`, ASan/UBSan, coverage): 300,000 decompositions, 120,000 verification cases and 9 wide-multiply/window builds showed no assertion and fast/plain agreement [GRV-072768].
- `p521_hgcd_cmp` (`scalar_impl.h` L646-652) compares from word `n-1` down to 0, so with `n = 17` word 16 (bits 512..520) is compared first; its only call at L836 compares Half-GCD remainders, not hash output (66-byte hashes are reduced elsewhere by `p521_scalar_set_b66_wide`). Compiled harness on x86-64 gcc: 600,000 of 600,000 pairs matched a big-endian `memcmp` reference, including pairs differing only in the top 9 bits [GRV-072769].
- The same `p521_hgcd_cmp` uses `const uint32_t *` operands with `!=` and `>` and a conditional return of 1, -1 or 0, so no signed limb comparison or subtraction overflow is involved; the library calls it only with `n = 17`, while `n = 9` arrays are only written by `p521_hgcd_add_shl`/`p521_hgcd_lincomb_add`. Compiled harness with UBSan matched the byte-string reference on 300,000 pairs for each of `n = 17` and `n = 9` [GRV-072770].

**Generator comb and blinding.** Conditions: `PIN-EXT-ext-libsecp521r1`, 11x6x8 comb configuration, release reading plus own models where noted.

- The 11x6x8 comb uses `COMB_BLOCKS=11`, `COMB_TEETH=6`, `COMB_RANGE=COMB_SPACING=8`, `COMB_BITS=528`, `COMB_POINTS=32`; the mapping `i = c + 8*(6b+t)` is a bijection onto 0..527 and bit 520 is `(c=0,b=10,t=5)`. All 64 sign/index patterns match `2*d_i - 1`, and with `d < n < 2^521` the sum plus `ge_offset` evaluates `gn*G` for all `gn` in `[0, n-1]`. The member's standard-library Python model matched 0, 1, 2, `2^520`, `2^520+1`, `n-1` and other scalars; precomputed table literals were not regenerated [GRV-072244].
- `p521_ecmult_gen_blind` sets `proj_blind = 1` when `seed32 == NULL`, and otherwise folds 528 bits through `p521_fe_set_bytes_mod` plus `p521_fe_cmov(one, is_zero)`, guaranteeing `proj_blind != 0 mod p` with `p = 2^521 - 1`; `p521_gej_rescale` and `add_ge` keep GEJ magnitudes within `(4,4,1)` and GE within `(4,3)` (overall <= 32) on both 9x58 and 21x25. Clean-room Python over 645 edge cases (`k*p ± 2`, 0, `p`, `2^528-1`) had 0 mismatches [GRV-072477]. Overlaps `GRV-072040` and `GRV-071703`.
- `p521_ecmult_gen` takes a `const` context, so `(proj_blind, scalar_offset, ge_offset)` stays fixed across signatures until `secp521r1_context_randomize` is called; `secp521r1_schnorrsig_sign` rejects unbuilt or static contexts at `schnorrsig/main_impl.h` L38 and calls `p521_ecmult_gen` at L61. The comb offset `diff = ((2^528 - 1) * 2^-1) mod n = (2^527 - 2^-1) mod n` is exact; clean-room Python verified `2*(q + scalar_offset) - (2^528 - 1) == 2*(q - b) mod n` on 5 pairs including `(0,1)` and `(n-1,n-1)` [GRV-072527]. Overlaps `GRV-071853`, `GRV-072075`, `GRV-071118`.
- `p521_gej_impl_rescale` L814 uses `VERIFY_CHECK(!p521_fe_normalizes_to_zero_var(s))`, which compiles out in release and in `ctime_tests` builds (`p521/Makefile` L124 builds without `-DVERIFY`); compiling with `-DVERIFY -DVALGRIND` and running under Valgrind immediately flags `p521_fe_verify` itself, confirming `-DVERIFY` is diagnostic and non-constant-time by design. The sole production caller `p521_ecmult_gen` supplies `proj_blind`, which `p521_ecmult_gen_blind` L150-152 guarantees nonzero [GRV-072686]. Distinct from open `PR #86996` on unwiped `zz`.

**wNAF tables and compile-time bounds.** Conditions: `PIN-EXT-ext-libsecp521r1`, enforced `WINDOW_G` in 2..24, source reading plus own Python models where noted.

- `precomputed_ecmult.h` L20-22 rejects `ECMULT_WINDOW_SIZE < 2 || > 24` by `#error` during preprocessing before `WINDOW_G` is defined; `STATIC_ASSERT(WINDOW_G >= 2 && WINDOW_G <= P521_WNAF_G_MAX_W)` at `ecmult_impl.h` L195 is evaluated at compile time even if `p521_ecmult` is dead-stripped [GRV-072530].
- `P521_DEFINE_ECMULT_WNAF` (`ecmult_impl.h` L134-169) instantiates only file-static helpers (`p521_ecmult_wnaf_i8`, `p521_ecmult_wnaf_g`); all 9 in-tree call sites (`ecmult_impl.h` L208, 222, 223, 230, 405, 411, 462, 463, 603) pass compile-time positive constants `P521_WNAF_LEN = 522` or `P521_WNAF_HALF_LEN = 265` matching their destination buffers. A hypothetical negative `len` would only be a `VERIFY_CHECK`/unsigned `memset` issue outside all in-tree calls [GRV-072621].
- Under release builds, the same static linkage, `STATIC_ASSERT` bounds (`WINDOW_A` 2..6, `WINDOW_G` 2..24, `2*P521_WNAF_HALF_LEN >= P521_WNAF_LEN`) and compile-time constant arguments protect `P521_DEFINE_ECMULT_WNAF`; the member explicitly notes there is no runtime guard against a physical fault flipping `len` or `w` in registers [GRV-072774]. Overlaps open `PR #87294`.
- Even without the `VERIFY_CHECK` at `ecmult_impl.h` L100, a nonzero wNAF digit from `P521_DEFINE_ECMULT_WNAF` is odd and in `[-(2^(w-1)-1), 2^(w-1)-1]`, all 9 lookup call sites guard `n != 0`, and `p521_scalar_set_b66_wide` reduces 66-byte scalars to `[0, n-1]`; exhaustive clean-room Python over w = 2..10 confirmed `(|n|-1) >> 1` stays in `[0, ECMULT_TABLE_SIZE(w)-1]` with no `pre_a` out-of-bounds read [GRV-072729].
- `p521_ecmult_table_get_ge_storage` (`ecmult_impl.h` L109-119) is `static` with exactly 5 call sites (L245, 249, 253, 481, 485), each guarded by `if (... && (n = wnaf_...[i]))`; nonzero wNAF digits from `P521_DEFINE_ECMULT_WNAF` are strictly odd and bounded, so `n == 0` (hence `pre[-1]` or a negative shift) is unreachable in release builds [GRV-072732].
- `p521_wnaf_g_t` (`ecmult_impl.h` L123-129) selects `int16_t` for `WINDOW_G <= 16` and `int32_t` for 17..24; nonzero wNAF digits are odd in `[-(2^(w-1)-1), 2^(w-1)-1]`, giving `[-32767, 32767]` tightly in `int16_t` at w=16 (`INT16_MIN` unreachable, max table index 16383) and `[-8388607, 8388607]` in `int32_t` at w=24. Clean-room Python verified digit ranges and `sum(wnaf[i] * 2^i)` recovery on extreme boundary scalars; overlaps open `PR #87380` [GRV-072773].
- For split generator scalars from `p521_scalar_split_g` (`w0 < 2^261`, `w1 < 2^260`), at `WINDOW_G == 16` and `len = P521_WNAF_HALF_LEN = 265` the extreme emitted digits `+32767` and `-32767` fit losslessly in `int16_t`, `INT16_MIN` is unreachable, max table index is 16383, and wNAF length is at most 262 <= 265; clean-room Python covered the boundary digits [GRV-072780]. Overlaps open `PR #87380`.

**Group operations, infinity guards, combine and doubling.** Conditions: `PIN-EXT-ext-libsecp521r1`; points on the curve unless stated; release build unless stated.

- `secp521r1_ec_pubkey_create_helper` (`p521_impl.h` L600-609, called from extrakeys `main_impl.h` L52) validates `0 < sk < 2^521 - NC` in constant time through `p521_scalar_set_b66_seckey`, substitutes 1 via `p521_scalar_cmov`, and uses constant-time `p521_ecmult_gen` and `p521_ge_set_gej`; callers clear outputs with `secp256k1_memczero`. The member cites `ctime_tests.c` L172-180 and L223-226 and distinguishes this from `FND-106429` on `ec_pubkey_tweak_mul` [GRV-072217].
- The call-graph audit of every `p521_ecmult` caller finds no unreported secret-scalar path. HD private derivation (`secp521r1_hd_derive_priv`) and `secp521r1_hd_xpub_from_xpriv` use `p521_ecmult_gen`; `p521_ecmult` is reached only by public verification/tweak paths, the static-context keypair-tweak fallback in `FND-106428`, and the Silent Payments output-tweak path in `FND-107482`; Silent Payments ECDH shared-secret multiplication uses `p521_ecmult_const` [GRV-072448].
- `h_chain[0]` in `p521_coz_odd_multiples_build` (`ecmult_impl.h` L336-355) is never read on Co-Z success: `p521_coz_odd_multiples_finish` reads `h_chain[j]` only under `j > 1` (indices n-1..2) and copies `*orig_p` into `aff_out[0]`. On the degenerate-collision fallback, `p521_ecmult_odd_multiples_table` (L43-80) unconditionally writes `zr[0]` and `zr[1..n-1]` before `p521_ge_table_set_globalz` reads them [GRV-072485].
- In a release build `p521_gej_add_var` and `p521_gej_add_ge_var` leave `*rzr` unwritten when `a` is infinity (`VERIFY_CHECK(rzr == NULL)` is the only guard at `group_impl.h` L532 and L590), while `b` infinity writes 1. The only production caller with a non-NULL `rzr` is the odd-multiples table loop at `ecmult_impl.h` L76, whose accumulator is `(2i-1)*A` for a non-infinity on-curve point of odd prime order well above 31; all five callers of the table builder exclude infinity. A compiled release harness observed 0 infinity accumulators in 9000 additions and 0 unwritten `zr` entries in table builds; ASan/UBSan passed [GRV-072635].
- In `secp521r1_ec_pubkey_combine` (`p521_impl.h` L760-785), `Qj` starts at infinity and `p521_gej_add_ge_var(&Qj, &Qj, &Q, NULL)` hits the `a->infinity` branch at `group_impl.h` L589-593 before `madd-2007-bl` at L600 and executes `p521_gej_set_ge(r, b)`; a final infinity returns 0 with output already zeroed [GRV-072660].
- `p521_gej_add_var` is static and all 10 in-tree call sites (library and tests) pass NULL for `rzr`, so the untouched `*rzr` on the `a = infinity` branch has no reader; a compiled harness with and without `VERIFY` confirmed the sentinel stays intact without `VERIFY` and the assertion fires with it [GRV-072680].
- `p521_gej_add_ge_var` has one library caller with non-NULL `rzr` (the odd-multiples table loop at `ecmult_impl.h` L76); for an on-curve non-infinity input, no odd multiple below 31 is infinity on P-521. All public entry points in the member's list check the curve equation and reject an off-curve pair `(3, 4)`; handing that pair directly to the internal builder is the only way the harness produced an unwritten `zr` entry [GRV-072681].
- In `secp521r1_ec_pubkey_combine`, an intermediate `Qj == -Q` has `h == 0` and `rr = -2*a->y != 0`, so `p521_gej_impl_add_ge_var` sets `r` to infinity at `group_impl.h` L610-616; the loop continues and the next pubkey enters L589-593 to set `Qj = Q_next`. Only the final total sum being infinity returns 0, so intermediate cancellation is associative [GRV-072743].
- The validity predicate `p521_ge_impl_is_valid_var` (`group_impl.h` L343-353) rejects infinity with an ordinary conditional before arithmetic and checks `y^2 == x^3 - 3x + b`; the `(0, 0)` pairing fails because `rhs(0) = b != 0`, although `x = 0` is a usable abscissa. The predicate performs no order, cofactor or subgroup computation, so its sufficiency for subgroup membership relies by omission on P-521 having prime order and cofactor 1; the member's 2000-abscissa model matched an independent reconstruction. Citation correction: the task-cited lines end at `group_impl.h` L75-76, the closing lines of `p521_ge_impl_set_ge_zinv` (L68-76), which validates nothing and clears the infinity flag under a `VERIFY`-only check; the named predicate is at L343-353. Re-read: both ranges confirm the correction. Equality operands enter with magnitudes <= 1 and <= 6 against bounds 1 and 30 [GRV-072778].
- `p521_gej_impl_double` (`group_impl.h` L458-499) is 1/2-scaled dbl-2001-b with `M = 3X^2 - 3Z^4 = 3(X-Z^2)(X+Z^2)`; for `a = -3`, `X = ±Z^2` (affine x = ±1) gives `L = 0`, which is the true zero tangent slope (both points are on-curve, with `2P` at affine x = -2 or 2), and `X = 0` gives `L = -(3/2)Z^4`. Unnormalized representatives under GEJ bounds behave value-correctly mod p; `fe_half` and `normalize_weak` preserve value. The member's Python model over 2300 cases matched affine doubling with zero mismatches. Citation note: at this pin the doubling is `group_impl.h` L458-499 and the `add_ge_var` fallbacks are L610-612 and L655-657; `group_impl.h` L777 is inside the constant-time `p521_gej_impl_add_ge` [GRV-072796]. Overlaps/refines `GRV-051230` and `GRV-071169`.

## Unverified boundaries

- [GRV-072730] is `rejected` in the assigned tuples and `disputed` in MCP (`basis: designation`, 0 counted reviews), despite carrying `reason_code: claim-survived` and reaching the same `p521_wnaf_g_t` digit-width conclusion as accepted [GRV-072773] and [GRV-072780]. It is not carried as a verified invariant; its width statement over w = 2..24 is covered by the accepted records, while no rejection rationale appears in the member.
- **Most of the assigned target is uncovered.** Only [GRV-128955] addresses `COD-bip-impl-shrincs-pubkey-from-seckey`, and it is an `already-known` static re-answer relying on prior holds `GRV-112402` and `GRV-045805`; no member compiled or executed `impl/shrincs.py`, and the spec node `SPC-pubkey-from-seckey` records only a heading line at R0 with unverified extent. The 38 libsecp521r1 records and the `COD-bip-impl-slh-dsa` record must not be read as verification of the assigned target.
- **Evidence type and coverage limits.** Compiled/executed probes are reported only by [GRV-072635], [GRV-072680], [GRV-072681], [GRV-072686], [GRV-072768], [GRV-072769] and [GRV-072770] (mostly x86-64 gcc release, with limited VERIFY/Valgrind/ASan/UBSan variants and one compiler/configuration noted in each); the rest are static reading and/or the author's own clean-room models. [GRV-072244] did not regenerate precomputed table literals; [GRV-129067] did not generate a 5,777-byte signature; none of those probes or models was re-run for this digest.
- **Citation and metadata caveats in members.** [GRV-072778] cannot be read from the line range in the task: L75-76 are the closing lines of `p521_ge_impl_set_ge_zinv` (L68-76), whose `VERIFY`-only non-infinity check vanishes in release and which clears infinity; the validity predicate is L343-353. Its subject is `TASK-086259` rather than a node, its unit-cofactor reliance is nowhere recorded at the predicate, and it is the only member with `guardrail_encountered: true` (its note says the restrictions did not affect the computation or conclusion). [GRV-129067] places the `pk_seed` slice at L1840; at the pinned blob L1839 is `pk_seed` and L1840 is `sl_root`, so this digest uses L1839. [GRV-072796] cautions that `p521_impl.h:777` (combine call) and `group_impl.h:777` (constant-time add) are different locations, and that inline magnitude comments and `double_var` infinity handling are load-bearing contracts; a direct caller of the non-var doubling on an infinity would get garbage coordinates under a set flag.
- **Reachability boundaries of the infinity/`rzr` and combine results.** [GRV-072635], [GRV-072680] and [GRV-072681] cover only the pinned tree and validated public inputs: a future internal caller passing non-NULL `rzr` with an infinite `a`, a point mutated after validation, or an off-curve point handed directly to internal functions would bypass the arguments. [GRV-072635] and [GRV-072681] also leave open whether any consumer between the table build and `p521_ge_table_set_globalz` would notice a zero ratio and whether a zero Co-Z chain factor can reach the shared batch inversion. [GRV-072548] leaves unchecked whether the input-hash scalar multiply before the shared-secret multiply is constant-time and whether the sender's prevout sum is affine before that call.
- **Open questions recorded by members, not settled by this digest.** Silent Payments recipient restore-order bijection and `hsort` edge cases ([GRV-072215]); invalid secret-key constant-time tests and 32-bit `p521_u64_subb` ([GRV-072217]); 21x25 squaring doubled terms and 9x58 shifted-limb headroom ([GRV-072529]); Lehmer cofactor/carry bounds and `p521_hgcd_lincomb_sub` signed arithmetic ([GRV-072614], [GRV-072768]); `p521_hgcd_rshift64` and the 9-of-17 copy ([GRV-072769]); exhaustive small-order builds and `ge_eq_var` magnitude preconditions ([GRV-072770]); constant-time `add_ge` degenerate branch at x = ±1 and `double_var` rzr contract at L = 0 ([GRV-072796]); custom `P521_WINDOW_A`, `ECMULT_WINDOW_SIZE` extremes and `COMB_TEETH` builds ([GRV-072530], [GRV-072541], [GRV-072681], [GRV-072774]); generator-blinding scrubbing and non-normalized zero in `set_bytes_mod` ([GRV-072477], [GRV-072527], [GRV-072686]); context-flag validation and SHA-512 state clearing ([GRV-072592]); `P521_SC_BITS` and constant-time harness coverage ([GRV-072773]); `verify_safegcd_bound.py`, `gen_curve.py` and scratch layout parity ([GRV-072621], [GRV-072774]); `scalar_is_one` and `VERIFY_CHECK` under Valgrind ([GRV-072570]); `scalar_mul` preloaded carry and `scalar_get_bits` shifts ([GRV-072765]); `WINDOW_G` 13..16 and Meloni Co-Z x = 0/infinity ([GRV-072448]); Co-Z fallback and the 600-iteration cap ([GRV-072806]); packed66 infinity and `*size` handling ([GRV-072455]). These are candidate questions for future leases, not verified properties or findings here.
- **Link-only prior findings and open PRs.** Member links also name [FND-005200], [FND-065516], [FND-075080], [FND-080847] and [FND-084906] without describing them; all are accepted today (medium, medium, low, low, informational) and target other implementations, so they are not relied on here. Member text additionally references open PRs `#86996`, `#87294`, `#87380` and `#86780`; only the last corresponds to the now-accepted [FND-107482], and the others were not resolved by this shard.
- **Standing assumptions not independently re-established.** The invariants rely on P-521 having prime order and cofactor 1 (used in the infinity and subgroup arguments), on the stated C/compiler semantics, on valid on-curve inputs at public entry points, and on the absence of later edits or new callers after the pinned commit.

## Method

Read-only synthesis: all 40 member records were read at `graveyard/<id>.md` on upstream/main; all 40 record fingerprints and the assigned `inputs_merkle_root` were recomputed; the 24 distinct pinned blobs were fetched read-only from the pinned commits and git-blob-hashed; key cited lines were re-read at those blobs; MCP `topic_synthesis`, `graph_neighbors`, `get`, `duplicate_check` and `validate_draft` were consulted. An independent analysis sample (`deepseek-v4.1-flash-1214` through `opencode`) read the same 40 records and reported the target-mismatch, rejected-input and unverified-boundary facts; I checked its report against the records and pinned blobs and agreed with it, then wrote this digest. A quote/citation check by the same model and tool verified the citation allow-list, fingerprints and listed line claims; it reported an off-by-one in [GRV-129067] (the `pk_seed` slice is at `impl/shrincs.py` L1839, not L1840) and several wording imprecisions, which I checked against the pinned blob and corrected. No project or contributor code was built, executed or imported; all arithmetic models cited are the members' own reported results. The author model is `deepseek-v4.1-flash-1214` through the Builder gateway (`opencode`).
