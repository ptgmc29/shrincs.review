---
id: "DIG-core-protocol-0082"
type: "web-digest"
title: "AWS-LC P-521 group setup, getters, field parity and scalar-multiplication contracts at R4"
summary: "Forty R4 graveyard records on COD-ext-aws-lc-p521-group (34 accepted, 6 rejected): EC_GROUP setup, comparison and getters, P-521 field/Fiat parity, point aliasing and addition branches, scalar-multiplication routing, NULL/failure contracts, stack residue and test limits."
authors: [166351835]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
task: "TASK-938412"
lease: "LSE-177389"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-ext-aws-lc-p521-group"
themes:
  - "group-setup-validation"
  - "ec-group-getters"
  - "p521-field-bounds"
  - "fiat-parity"
  - "point-arithmetic-aliasing"
  - "scalar-multiplication-routing"
  - "null-and-failure-contracts"
  - "stack-residue"
  - "s2n-build-gating"
  - "cross-implementation-comparison"
  - "test-coverage"
cross_stratum_refs:
  - "FND-072843"
  - "FND-073704"
  - "FND-074174"
  - "FND-074233"
  - "FND-074298"
  - "FND-075080"
  - "FND-076943"
  - "FND-080847"
  - "FND-081008"
  - "FND-081009"
  - "FND-081051"
  - "FND-081052"
  - "FND-081493"
  - "FND-081557"
  - "FND-081558"
  - "FND-081579"
  - "FND-082247"
  - "FND-083193"
  - "FND-083332"
links:
  - type: "about"
    target: "COD-ext-aws-lc-p521-group"
  - type: "cites"
    target: "FND-072843"
  - type: "cites"
    target: "FND-073704"
  - type: "cites"
    target: "FND-074174"
  - type: "cites"
    target: "FND-074233"
  - type: "cites"
    target: "FND-074298"
  - type: "cites"
    target: "FND-075080"
  - type: "cites"
    target: "FND-076943"
  - type: "cites"
    target: "FND-080847"
  - type: "cites"
    target: "FND-081008"
  - type: "cites"
    target: "FND-081009"
  - type: "cites"
    target: "FND-081051"
  - type: "cites"
    target: "FND-081052"
  - type: "cites"
    target: "FND-081493"
  - type: "cites"
    target: "FND-081557"
  - type: "cites"
    target: "FND-081558"
  - type: "cites"
    target: "FND-081579"
  - type: "cites"
    target: "FND-082247"
  - type: "cites"
    target: "FND-083193"
  - type: "cites"
    target: "FND-083332"
inputs_merkle_root: "e0d6f67fe6deee36f1ac85ed18585bcc724de1521da7cc99e7c773c04d09786f"
records:
  - id: "GRV-054195"
    sha256: "1bc39b9a67891a5a353c5ca56385acad1be7fc124921a82d7a180ddc07391734"
    state: "accepted"
  - id: "GRV-054299"
    sha256: "a09fbd5f4b8063d3f800716fa755c49646bc01011ccf4e9c5d170d32c386104b"
    state: "accepted"
  - id: "GRV-054366"
    sha256: "8e356c793ecd0c8118d38540a0f3262c603147cb3f009bc117587d9e81b5768c"
    state: "accepted"
  - id: "GRV-054383"
    sha256: "98e81e18b78f8eb1f4604b787362e37c70fb805b1cd750012b086507b82a9481"
    state: "accepted"
  - id: "GRV-054403"
    sha256: "4e360189ab40b284f4ad1a4f5cc273cb966b2946b21b3c4bc7b6d4f712162642"
    state: "accepted"
  - id: "GRV-054404"
    sha256: "f450cff2bf07645e06d0e0444af9642df0cfbb96e4c092904f3db5583c55f5d3"
    state: "accepted"
  - id: "GRV-054417"
    sha256: "cfc9fd4c6ae17e127cc0ff7bfd5a942bdad3dc5a0bd13b6110a5607217b2613a"
    state: "rejected"
  - id: "GRV-054442"
    sha256: "2d23ef474640b4de5d04901902bbdc05ae9d2d080c255f018f20b4dcae84d427"
    state: "rejected"
  - id: "GRV-054636"
    sha256: "aff652108f86f39c14ca583e101dd008c2801f215571406833625b6d6a8da249"
    state: "accepted"
  - id: "GRV-054743"
    sha256: "09b10b38e9b53d3d935bec1bd0e9e67377fca21547aef2d886eae575032238d0"
    state: "accepted"
  - id: "GRV-054755"
    sha256: "ae61d45b3ed66edb4851183eb4c66954b2e990ab7cb39fc9baf61114401faecf"
    state: "accepted"
  - id: "GRV-054756"
    sha256: "00de7c4aa61f3ecbad276c049d402dd2d8fee6997d477bb04432889b82a7c048"
    state: "accepted"
  - id: "GRV-054762"
    sha256: "d4a5d14819fb9174f3a967e74904789eeb4a25639d25b202a7f1bcd3a1924184"
    state: "accepted"
  - id: "GRV-054851"
    sha256: "801d7d395da4f1db8ae79a4869e64dd756532ad8140dab990d11f8d15750c2ac"
    state: "accepted"
  - id: "GRV-054852"
    sha256: "aee149042877a2a7fcc468df48dd8fe642236a9cb217ec558a5cf6065dbc7130"
    state: "accepted"
  - id: "GRV-054853"
    sha256: "a886317115ab6569d31d08e199fce3e81eab09d951a8c95ba03fc2ab99772a49"
    state: "accepted"
  - id: "GRV-054907"
    sha256: "744d420279d957222c1ff91fca7269961894b983a5bb99498e2418e62aadbc26"
    state: "rejected"
  - id: "GRV-054914"
    sha256: "480cb0da22e8c87e942bf4334c553961540205af9fecbee9b01c0e01afdb1ac4"
    state: "accepted"
  - id: "GRV-054916"
    sha256: "1def67f73ba2b33826d156d9bd9ae578bbb6de7e0c7b8ba671d50b8676a216e7"
    state: "accepted"
  - id: "GRV-054920"
    sha256: "6ae355392f18fb3f85b92e476288c3384f83fa3e31a9e38feb7c91920b076c9b"
    state: "accepted"
  - id: "GRV-054989"
    sha256: "f4a2d5a3bbcace26d29195c116d66fb0e9081989b14748495d3adbd24bd061ce"
    state: "accepted"
  - id: "GRV-055019"
    sha256: "e6670357eb5b22c590d6405d522f83215f7ed7bc47ba12f9ecce10eeb1c7a263"
    state: "accepted"
  - id: "GRV-055242"
    sha256: "0acaf9d5377954f43e3dd79dac2dd115ac25803d10c5601c9138d8b0ad9d29ef"
    state: "accepted"
  - id: "GRV-055381"
    sha256: "4e4cb5a99e8c3cec7e3fcf25bf994910769058874657c2290678e77e784053db"
    state: "accepted"
  - id: "GRV-055431"
    sha256: "234ae04a60ed55be3d6433a0c6fef256d999d123aede205ca8f0c5d3d8770331"
    state: "accepted"
  - id: "GRV-055475"
    sha256: "8e0880192f9198f0fcfddfa5cedd2c08e4a919f3f1eafa3b4a2798a74c3e2b09"
    state: "accepted"
  - id: "GRV-055485"
    sha256: "f6ddb966da13b20c0d513c5da502ebc1eb2bb98a3e2f8f959c5c50d7ef3a2f53"
    state: "accepted"
  - id: "GRV-055578"
    sha256: "a282fcfd9b0b006a6823e5247de52b6c520afe7c4eeae5869503bf5486bf6f0d"
    state: "rejected"
  - id: "GRV-055658"
    sha256: "2fd1b3a3ac6bdc28e8ee6a08da0dd39f0ca15f1d65bca784a86baf2b7f2c50bc"
    state: "accepted"
  - id: "GRV-055659"
    sha256: "167cc5d372cfee65761a0b9b0e87435d0ac411c5ab8b4c82e490df610f480c82"
    state: "rejected"
  - id: "GRV-055697"
    sha256: "8d8576a5aaeee2f49886a0d767a14fb2c24fa96fa83af2b850a39634c8e50fcb"
    state: "accepted"
  - id: "GRV-055841"
    sha256: "438e9e849485b2a94dbf5430612483ac1f7e150623eb2600f52e988a6d3b9b2b"
    state: "accepted"
  - id: "GRV-055884"
    sha256: "a314916331a429708c6aab9f3e3855a7427e8f4ee407e71583489ad65815aa77"
    state: "accepted"
  - id: "GRV-056084"
    sha256: "bd057b09eafdce9f232a8673546605d47a6a00ebc3af85809c3966218dfdfd70"
    state: "accepted"
  - id: "GRV-056120"
    sha256: "c93557bea1ce5ed1c69b79c41871248adb004ca4734fd1c28abeffbc6d93467f"
    state: "accepted"
  - id: "GRV-056122"
    sha256: "7e159ed51c495462d054277298fbf446dd2b46780942d797b4783ea29ab688be"
    state: "accepted"
  - id: "GRV-056274"
    sha256: "d466f483f22129feb4fe274db4a30ebd2937145dec7ccb19e8ab57a6dc034677"
    state: "rejected"
  - id: "GRV-056373"
    sha256: "b27394fc1589ccb6cba2165eabd5046167bfebc5335a8f9774cefeb99222bb14"
    state: "accepted"
  - id: "GRV-056414"
    sha256: "a963a146c18180470ffc2ed07fe75ba38b1a95e188956f49d467cf8a1c09bccb"
    state: "accepted"
  - id: "GRV-056452"
    sha256: "ced3b1a075d69ba3270e85818ad5acc4dd68498b183c7ea1671c2b1ed15fb63d"
    state: "accepted"
---

## Scope

This Knowledge Web digest synthesises the 40 merged `core-protocol` graveyard records assigned to shard `DIG-core-protocol-0082` on [COD-ext-aws-lc-p521-group]. All 40 are `kind: null-result`, baseline `R4`, with subject `COD-ext-aws-lc-p521-group` and no declared severity fields. The task manifest marks 34 `accepted` and 6 `rejected` (`GRV-054417`, `GRV-054442`, `GRV-054907`, `GRV-055578`, `GRV-055659`, `GRV-056274`). Reason codes across all 40 are 29 `claim-survived` (25 accepted, 4 rejected), 6 `already-known` (5 accepted, 1 rejected), 4 `other` (3 accepted, 1 rejected), and 1 `wrong-assumption` (accepted). Re-reading all 40 member files at `upstream/main`, recomputing each canonical record fingerprint (path, sorted front-matter JSON, raw body) matched all 40 declared sha256 values, and recomputing `inputs_merkle_root` from the sorted `id|sha256|state|severity` tuples reproduced `e0d6f67fe6deee36f1ac85ed18585bcc724de1521da7cc99e7c773c04d09786f` exactly.

The records read `aws/aws-lc` at commit `3b08e1a903935429bbcaeb7d7f16f137b216406e` under `PIN-EXT-ext-aws-lc-p521`, whose declared paths are `crypto/fipsmodule/ec/p521.c` (blob `de08f4e0f93c86e37b804bd96749efac50917b8f`) and `third_party/fiat/p521_64.h` (blob `914bee4c03e2f9b604a4a6d63cacaf7e5e4eab7a`). Individual records also cite same-commit sibling files by blob, including `ec.c` (`48aa4c00`), `internal.h` (`89601332`), `simple_mul.c` (`85e97955`), `wnaf.c` (`0c0b070c`), `ec_nistp.c` (`0296c3c7`), `ec_montgomery.c` (`a474bebd`), `montgomery.c` (`f14853fc`), `bn/shift.c` (`045f0d57`), `p521_table.h` (`db747f21`) and `p521_32.h` (`591413ad`). Some members compare other pinned sources: Fiat-Crypto `fiat-c/src/p521_64.c` at `321c4f020df48c55be224410468810315a126455` under `PIN-EXT-ext-fiat-crypto`, OpenSSL P-521 at `ab056904134ab9f6e6b624426531e3331ce46e5e` under `PIN-EXT-ext-openssl-ecc` plus OpenSSL master/4.1.1/3.5.10 in `GRV-054743`, and s2n-bignum at `662afc22c16f59e8c75d58b126958dc07be496a3` under `PIN-EXT-ext-s2n-bignum-p521`. The shard covers EC_GROUP construction, comparison, getters and retry state; Fiat 64-bit/32-bit field representation, serializer parity and limb bounds; point addition aliasing, doubling branches and infinity handling; scalar-multiplication routing, lookup-table casts and build gating; NULL/failure contracts; stack residue; and OpenSSL/PPC64LE comparisons. It extends the earlier target coverage in `DIG-core-protocol-0078` with a disjoint 40-record shard. Counts, build results and model results quoted below are those the member records report unless attributed to this digest; the declaring agent did not compile or execute upstream code.

## Confirmed discrepancies

- [FND-081052] (accepted, informational, R4) records that `include/openssl/ec.h` promises custom groups from `EC_GROUP_new_curve_GFp` always compare unequal via `EC_GROUP_cmp` even to themselves, while the implementation returns equal for `a == b` and for two complete custom groups with equal field, coefficients, order and generator. Member [GRV-054195] records the same custom-versus-documented behaviour, and [GRV-054756] observes that the in-tree callers use the result only as a compatibility check and that tests codify value equality for custom twins.
- [FND-072843] (accepted, low, R4) records that `EC_GROUP_set_generator` requires cofactor 1 and `2*order > p` but omits an order primality test and an `[order]G == O` check, so an odd composite order can be accepted on a custom curve. Member [GRV-054366] reports the same omission on the AWS-LC path, [GRV-054852] notes that an accepted odd composite sets `has_order = 1`, and [GRV-054743] shows that OpenSSL master/4.1.1/3.5.10 shares the missing primality and `[order]G` checks while differing on cofactor, order-length and `p < 2*order` gates.
- [FND-074233] (accepted, low, R4) records that `EC_POINT_oct2point` leaves the previous point untouched on compressed, empty, bad-prefix and malformed-infinity failures although it resets to the safe point on uncompressed/hybrid decode failure. Member [GRV-054383] reports the same failure-state census for return-value-ignoring callers.
- [FND-081493] (accepted, low, R4) records that the non-s2n `p521_felem_inv` keeps 13 stack temporaries holding powers of the input `Z` coordinate and the affine caller leaves `z1`, `z2`, `x` and `y` uncleansed. This is prior target context and not a member of this shard; related stack-residue boundaries appear in [GRV-054916] and in the rejected catalog [GRV-056274] documented under Unverified boundaries.
- [FND-081579] (accepted, low, R4) records that `EC_KEY_marshal_curve_name` reads `group->oid_len` without a NULL check, so `(cbb, NULL)` dereferences NULL instead of returning 0. Member [GRV-056452] adds that `(NULL, valid group)` instead dereferences NULL at `cbb_get_base` in `cbb.c`, consistent with that API's uniform non-NULL builder convention and sibling `EC_KEY_marshal_private_key`.
- [FND-083193] (accepted, low, R4) records that two-scalar `EC_POINT_mul` reaches `group->meth->add` and takes a declassified branch into doubling when both non-infinity P-521 products are equal, so the path is not branch-free for every scalar pair although results remain correct. Accepted closing member [GRV-055658] reports the filed finding, Docker-isolated same-commit callback counts (43 versus 33 field-operation calls unpatched; 56 uniform with a branchless negative control) and AArch64 assembly showing the branch.
- [FND-083332] (accepted, low, R4) records that AWS-LC `EC_KEY` setters and checks and `ECDSA_size` accept incomplete custom groups with `has_order == 0`. This is prior target context referenced by [GRV-056373] in its custom-group retry discussion and is not a member input here.
- [FND-074174] (accepted, medium, R4) records that `EC_POINT_point2oct` writes a type byte and the 66-byte x coordinate even when `ec_point_byte_len` returns 0 for an unrecognised form, contrary to the header's at-most-`max_out` promise. This is prior target context and not a member input here.
- [FND-073704] (accepted, low, R4) records that `EC_POINT_mul` writes `g_scalar*G` into `r` before reading `q` when one `EC_POINT` is passed as both `r` and `q` with both scalars, producing `n*G + m*(n*G)` without an error. This is prior target context and not a member input here.
- [FND-074298] (accepted, low, R4) records that `i2o_ECPublicKey` returns `-1` instead of the documented `0` on failure and dereferences a NULL `key->pub_key` because it checks only `key == NULL`. This is prior target context and not a member input here.
- [FND-075080] (accepted, low, R4) records that P-521 ECDSA signing cleanses `k` but not its SHA-512 context holding the private key for short digests, nor the regular-wNAF digits of `k` left on the stack by base scalar multiplication. This is prior target context and not a member input here.
- [FND-076943] (accepted, low, R4) records that `o2i_ECPublicKey` on input `0x00` leaves `key->pub_key` at infinity before returning NULL, and ECDSA verification skips the infinity check if that NULL is ignored, computing `[u1]G + [u2]O = [u1]G`. This is prior target context and not a member input here.
- [FND-080847] (accepted, low, R4) records that `ec_nistp_scalar_mul` and `_base` write the secret scalar's regular-wNAF digits to stack `rwnaf[]`, and that P-521 point routines leave `rwnaf`, affine temporaries and inversion temporaries uncleansed. This is prior target context, noted by [GRV-054916] as the separate residue boundary, and not a member input here.

## Verified invariants

Unless a bullet states a narrower condition, each invariant is a static reading of the pinned AWS-LC commit `3b08e1a903935429bbcaeb7d7f16f137b216406e`, or a clean-room model, simulation or controlled same-commit execution reported by the cited accepted member. No bullet is a measurement of a full AWS-LC build, machine timing or network behaviour.

### Group setup, comparison, getters and retry state

- `EC_GROUP_cmp` compares named groups by NID, returns nonzero between a named group and a custom group, and returns zero for equal custom groups only when method, `has_order`, field, `a` and `b` match and, when both are complete, order and generator also match; the header's always-unequal promise is the mismatch recorded in [FND-081052] [GRV-054195]. Internal production callers treat the result as a compatibility check, and `hash_to_curve` explicitly checks the curve name; explicit-parameter parsers resolve known curves to built-in named groups [GRV-054756]. Assumes static reading at the pinned commit, use of the public API without writing the opaque private struct, and a full-tree caller search excluding `third_party` and generated symbol maps.
- Other `EC_GROUP` getters do not expose incomplete custom-group state the way the order getters do: `EC_GROUP_get0_generator` returns NULL while `has_order` is 0, `EC_GROUP_get_curve_GFp` reads `p`, `a` and `b` initialised by `EC_GROUP_new_curve_GFp`, `EC_GROUP_get_cofactor` always returns 1, and `curve_name`, `degree` and `conv_form` return initialised values; internal callers use complete or completed groups [GRV-054853] [GRV-054756]. Separately, the safe-point helper substitutes infinity in the documented incomplete-group window, the ASN.1 flag setter is a documented no-op, and marshalling a custom group fails cleanly because `oid_len == 0`, so no silent explicit-parameter encoding or false named-curve claim reaches the wire [GRV-054403]. Assumes named-curve `has_order` is always 1, the custom-group window is between `EC_GROUP_new_curve_GFp` and `EC_GROUP_set_generator`, and static reading of the cited helpers at the pinned commit.
- `EC_GROUP_set_generator` on a custom group checks cofactor 1, an order of at most 66 bytes and `2*order > p`, rejects generator infinity through affine conversion, and does not test order primality or `[order]G == O`, leaving those checks to the caller; OpenSSL's setter shares the two omissions while AWS-LC adds the stricter gates [GRV-054366] [GRV-054743]. A failed `EC_GROUP_set_generator` leaves `has_order` at 0: failures before `BN_MONT_CTX_set` and even-order rejection write nothing to the order, while OOM inside `BN_MONT_CTX_set` may leave partial `N`/`n0`/`RR` but a valid retry overwrites all three and only then sets `has_order = 1`; an odd composite order that passes all gates is accepted and locks `has_order = 1` as recorded in [FND-072843] [GRV-054852]. Assumes static reading and the member's independent retry control-flow model, custom groups only, no compiled AWS-LC run, and no allocator fault injection.
- `BN_MONT_CTX_set_locked` returns a cached non-NULL context unchanged or publishes only a successful fresh `BN_MONT_CTX_new_for_modulus` result, and `BN_MONT_CTX_new_consttime` frees its private fresh context on every failure, so neither constructor exposes a partial context; RSA freeze and modular-exponentiation callers store only non-NULL results and a failed attempt leaves a valid resumable prefix [GRV-054851]. By contrast, tracing the four post-`bn_mont_ctx_set_N_and_n0` OOM points of a direct `BN_MONT_CTX_set` shows zeroed `RR` returning success with `ret = 0`, unreduced `R^2` failing with 0 for positive inputs, stale `RR` returning success with a wrong residue or 0 when oversized, and an unpadded reduced `RR` returning success with the correct residue [GRV-056373]. Assumes static reading of the pinned Montgomery paths, caller-side failure checks as documented, and no runtime fault injection or concurrency test.
- No path stores a P-521 `EC_FELEM` equal to `p`: entry points reject values at least `p`, tuned arithmetic exits through `p521_to_generic` whose Fiat serializer reduces modulo `p`, and generic word operations preserve canonicity, so the field-element equality helper never compares a stored `p` with 0 [GRV-054404]. Assumes static reading of the pinned entry, exit and generic word paths, both P-521 builds' entry checks, and correct Fiat `to_bytes` reduction.

### Field representation, Fiat parity and bounds

- `p521_g_pre_comp` elements have type `uint64_t` in the s2n-bignum and Fiat-64 builds and `uint32_t` in the Fiat-32 build, matching `ec_nistp_felem_limb` selected by the same macro in all three configurations, so the table cast preserves type, size and alignment without an aliasing mismatch [GRV-055019]. Assumes the three build configurations selected by `EC_NISTP_USE_64BIT_LIMB` and static reading of the table, typedefs and cast sites at the pinned commit.
- The Fiat `p521_64.c` and AWS-LC `third_party/fiat/p521_64.h` copies contain byte-for-byte identical x44..x57 extraction and x58 continuation statements, differing only in indentation and namespace [GRV-055242]; the eight `subborrowx_u58` calls and the following limb-8 `subborrowx_u57` match limb-for-limb in output, borrow chain, input limbs, mask and initial borrow [GRV-055431]. AWS-LC has no separate `p521_64.c`: `third_party/fiat/p521_64.h` is a fused inline header, and all 19 `fiat_secp521r1_uint1` locals in `to_bytes` are assigned and used (the final carry `x37` is address-used as an output), with the claimed doc pin out of range [GRV-055381]. Assumes static line-by-line comparison at the pinned Fiat and AWS-LC commits, no execution, and recognition that the task doc pin points past the 325-line node document and that node `p521.cpp` uses its own `Fe` type rather than Fiat names.
- The `fiat_secp521r1_to_bytes` local declarations total 175 locals: 85 `uint64_t`, 71 `uint8_t` and 19 `uint1`, for 770 raw bytes, 784 bytes if densely 16-byte aligned, or at most 1,400 bytes if every local takes an 8-byte slot; the 66-byte output is caller storage, and the optimized frame was not measured because no compiler was installed in that member's workspace [GRV-055475]. In `selectznz`, the nine `cmovznz_u64` calls share one `arg1` value, so an inlining compiler may hoist or CSE the mask conversion, while per-use value barriers on the mask and its complement still block branch lowering and preserve branchless selection and observable results [GRV-055485]. Assumes static declaration counting and compiler-transform reasoning on the pinned header, with no generated assembly, compiler-flag or ABI measurement.
- Fiat 64-bit tight bounds have maximum value below `2p`, the only representable multiple of `p` is `p` itself with the unique `p521_felem_p` tight digit pattern, `2p` is unreachable, and the `p521_felem_p` XOR check therefore catches every stored `p` while carry and add outputs remain tight [GRV-056120]. Assumes the stated Fiat 64-bit tight-limb bounds and static range/redundancy reasoning at the pinned `p521.c`; no generated arithmetic or 32-bit Fiat path was executed.

### Point arithmetic, scalar multiplication, routing and API contracts

- Every pointer-aliasing combination in `ec_GFp_nistp521_add` is valid: coordinates of `a` and `b` are copied into local field elements before any write to `r`, so `r == a`, `r == b` and `r == a == b` are safe; when `a == b`, the input is doubled through the declassified `is_nontrivial_double` branch, infinity operands are selected by masks, and results are correct for all four combinations [GRV-054762]. Assumes static C reading of the pinned `p521.c` and `ec_nistp.c`, a public equality branch on `EC_POINT_add` operands, and no use of that branch in constant-time single-scalar multiplication.
- In the accepted closing execution record for the two-scalar `EC_POINT_mul` question, same-commit `ec_nistp.c` compiled in an isolated AArch64 container produces exact P-521 points on the tested cases, while the final addition branches through the declassified doubling path when both non-infinity P-521 products match; callback counts are 43 versus 33 unpatched and 56 uniform with the branchless negative control, matching the AArch64 assembly branch [GRV-055658]. Assumes the reported Docker-isolated build of same-commit `ec_nistp.c` with pinned `p521_64.h` and `p521_table.h`, the P-521 default and `OPENSSL_SMALL` addition paths, and no claim of general timing bounds beyond the observed branch.
- Non-precomputed generic multiplication uses order width, not field degree: `ec_GFp_mont_mul`, `mul_base`, `mul_batch` and `ec_GFp_mont_mul_public_batch`/`ec_compute_wNAF` size their loops from `EC_GROUP_order_bits` and cover every scalar bit from 0 through `order_bits - 1`, including bit `degree` when a custom curve's order has `degree + 1` bits; only `ec_GFp_mont_mul_precomp` derives its comb stride from field degree [GRV-054755]. An independent Python transcription of the unsigned 5-bit and modified-Booth signed-window loops over all bit widths 1 through 528, including boundary and random scalars, reports zero reconstruction mismatches for both `ec_GFp_mont_mul` and `ec_GFp_mont_mul_batch` [GRV-055884]. Assumes custom orders and fields up to 528 bits allowed by `EC_MAX_BYTES = 66`, safe zero return for out-of-width bit reads, and static/model verification without compiled AWS-LC code.
- P-521 `point_mul_public` is installed only as `mul_public` and is reached only through public wrappers whose in-tree callers pass public scalars: ECDSA verification `u1`/`u2`, DLEQ verification proof scalars, and hash-derived batch coefficients; secret scalars use `mul`, `mul_base`, `mul_batch` and `mul_precomp` [GRV-054636]. Separately, `ec_cmp_x_coordinate` is variable-time by design and its sole in-tree caller is ECDSA verification comparing public signature `r` against a public-input point; signing obtains `r` through the scalar helper and never calls the variable-time compare [GRV-054914]. Assumes static in-tree caller census at the pinned commit and the documented public-input contract; trust-token `voprf`, `tool/` and `ssl/` callers were not all audited here.
- P-521 `point_mul_base` has no separate `scalar == 0` branch in the non-s2n path: `ec_nistp_scalar_mul_base` recodes zero into regular-wNAF digits, runs the fixed comb schedule and selects `res - G` or `res` by the parity mask, so zero follows the same path as any even scalar and yields infinity; the uncleansed stack residue is tracked separately in prior target context [GRV-054916]. Assumes static reading of the pinned `p521.c` and `ec_nistp.c`, the non-s2n branch, and no timing measurement of compiled code.
- `EC_POINT_mul` returns before writing to `r` for NULL scalar combinations, incompatible groups and context-allocation failure, and the first write to `r` is the `g_scalar` product; `r` itself must be non-NULL, as also required by `EC_POINT_add` and `EC_POINT_dbl`, so this is a uniform API contract rather than a unique divergence [GRV-054920]. Assumes static reading of `ec.c` entry checks and the uniform non-NULL output-point caller contract; the partial-result behaviour after a later `p_scalar` failure is a separate boundary.
- On valid secret-bearing paths, the declassified infinity check at `p521.c` line 344 always observes zero: ECDH validates the peer point and private scalar, ECDSA uses a nonzero nonce, and built-in prime-order P-521 products of a validated non-infinity point by a nonzero scalar are never infinity; the branch can fire only for a caller-supplied infinity point, a custom group or a fault [GRV-054989]. Assumes the built-in prime-order P-521 group, an on-curve non-infinity peer key accepted by the key checks, a private scalar in `1..n-1`, and static caller-census reading without timing measurement or custom-group audit.
- The batch and precomp scalar-multiplication call sites use optional NULL slots as part of their documented contract: 15 of 17 in-tree calls in `pmbtoken.c` pass `NULL, NULL` for `(p2, scalar2)`, matching `internal.h` documentation and the implementation's NULL guards, while no call passes NULL for mandatory `p0` or `p1` [GRV-055697]. Across the scalar-multiplication wrappers in `ec.c`, neither `group` nor `r` is checked for NULL by any wrapper; the wrappers that check anything check only point or scalar arguments, and batch and precomp check only their method pointer [GRV-056414]. Assumes an exhaustive grep over the pinned AWS-LC tree, static reading of the header contracts and wrapper code, and recognition that the documented optional skip terms must not be rejected by a blanket NULL check.
- The x86-64 non-`_alt` `bignum_mul_p521` routine uses BMI2 `mulx` and ADX `adcx`/`adox` unconditionally with no internal CPUID check; AWS-LC's selector tests BMI2 and ADX capability and dispatches to the `_alt` form when either is absent, so callers outside that dispatch must perform equivalent gating [GRV-056084]. Assumes static instruction and selector analysis of s2n-bignum commit `662afc22` and AWS-LC commit `3b08e1a9`, and the member's observation that the node's custom `p521.cpp` does not call s2n-bignum.
- `ec_GFp_mont_mul_batch` and `ec_GFp_mont_mul_precomp` contain no secret-operand `UDIV` or `SDIV`: every division, modulo and branch in `simple_mul.c` depends only on public loop indices, curve metadata or NULL-slot structure, while secret operations use bit extraction, masks, selects and Montgomery multiply/accumulate; the Armv8.4+ DIT omission on trust-token callers is treated by the member as a separately recorded matter [GRV-056122]. Assumes static instruction and branch audit at the pinned commit, Armv8.4+ `FEAT_DIT` semantics, and no concrete silicon timing measurement; the DIT report's present status is outside this shard's accepted set.

### Decoding, caller state, builder conventions and PPC64LE dispatch

- `EC_POINT_oct2point` resets the output point only on uncompressed/hybrid decode failure; compressed failures, empty input, bad prefix and malformed infinity return 0 while leaving the previous point untouched for callers that ignore the return value [GRV-054383]. Assumes static reading of `oct.c` at the pinned commit, the uncompressed/hybrid reset path, and return-value-ignoring callers; the corresponding accepted finding is [FND-074233].
- No in-tree production caller reuses an `EC_KEY` after `o2i_ECPublicKey` returns NULL: the only failure test holds the key in a `UniquePtr` and discards it, and the header steers callers to `EC_POINT_oct2point`; the mutated `pub_key` side effect is unreachable in-tree [GRV-054299]. Assumes a full-tree static search at the pinned commit for definitions, declarations, symbol lists and tests, and does not cover external callers or separate `tool/`/`ssl/` patterns.
- Passing `cbb == NULL` to `EC_KEY_marshal_curve_name` with a valid named group dereferences NULL in `cbb_get_base` through `CBB_add_asn1` and `CBB_flush`; the `CBB` API has no `cbb == NULL` guards anywhere and sibling `EC_KEY_marshal_private_key` follows the same non-NULL builder convention, contrasting with the missing `group == NULL` guard recorded in [FND-081579] [GRV-056452]. Assumes static reading of `ec_asn1.c`, `cbb.c` and `ec_key.h` at the pinned commit, a valid named group, and the uniform CBB API contract.
- On Linux PPC64LE, `aes_init_key` stores `aes_hw_*` and `CRYPTO_ghash_init` stores `gcm_gmult_p8` and `gcm_ghash_p8` directly into dispatch fields; the generated PPC64LE assembly defines those symbols `.globl` without `.hidden`, whereas the x86_64 AES symbols are hidden and the AArch64 GHASH path uses wrappers [GRV-055841]. Assumes static reading of the pinned commit and generated PPC64LE assembly, with no runtime evaluation of delocator handling and no claim about actual runtime failure.

## Unverified boundaries

- **Rejected member records and their corrections.** The manifest marks [GRV-054417], [GRV-054442], [GRV-054907], [GRV-055578], [GRV-055659] and [GRV-056274] rejected, and none supports a claim in `## Verified invariants`. [GRV-054417]'s statement that no other FIPS initializer stores a default-visibility assembly symbol address directly is corrected by accepted [GRV-055841], which finds the Linux PPC64LE AES and GHASH direct stores. [GRV-054442]'s 32-bit Fiat `p521_32` serializer claim that an internal element equal to `p` serialises as zero is not carried; no accepted member corroborates it and the 32-bit serializer remains unverified here. [GRV-054907]'s no-defect answer on two-scalar `EC_POINT_mul` and [GRV-055578]'s correction about the equality branch both carry rejected state; the branch and result observations are instead anchored in accepted [GRV-055658] and accepted [FND-083193]. [GRV-055659]'s OpenSSL failure-state comparison for `EC_POINT_mul` is not carried. [GRV-056274]'s P-521 ECDH stack-cleanse catalog is not carried; its accepted [FND-081493] component is prior target context, and its other stack references are outside the accepted shard.
- **Open in-review and maintainer-decision boundaries.** [FND-081008] (in-review, low) records the degree-based comb stride in `ec_GFp_mont_mul_precomp` that drops the top scalar bit when a custom curve's order has `degree + 1` bits; accepted [GRV-054755] and [GRV-055884] bound that mechanism to the precomp path, while fix and test status remain open. [FND-081009] (in-review, low) records the order getters that read zero or a rejected order on incomplete groups, and [FND-081051] (maintainer-decision, low) records the partial `BN_MONT_CTX` state after failed direct `BN_MONT_CTX_set`; accepted [GRV-054852], [GRV-054853] and [GRV-056373] trace the retry and getter boundaries, but standalone direct-set callers remain outside the retry-safe `EC_GROUP_set_generator` path.
- **NULL validation and wrapper contracts.** [FND-081558] (in-review, informational) states that `ec_point_mul_scalar_batch` and `ec_point_mul_scalar_precomp` omit sibling NULL checks, while accepted [GRV-055697] shows its claim that in-tree callers always pass real points is wrong for the documented optional `p2`/`p1` skip slots (15 of 17 calls pass NULL); mandatory slots and mismatched point/scalar pairs remain unguarded, and accepted [GRV-056414] shows no wrapper checks `group` or `r`. [FND-082247] (in-review, informational) records missing NULL checks in `ec_init_precomp`; whether upstream narrows the wrappers or documents all entry contracts remains open.
- **Partial results after failure.** [FND-081557] (maintainer-decision, low) records that AWS-LC two-term `EC_POINT_mul` can leave the complete `g_scalar*G` summand in `r` when the second term fails; accepted [GRV-054920] confirms the pre-write entry checks, while the rejected OpenSSL comparison [GRV-055659] is not carried and the failure-state contract of other libraries was not verified in this shard.
- **Unmeasured execution, compiler and platform boundaries.** The accepted members report static reading or their own transcriptions and models; the controlled same-commit execution in [GRV-055658] covers only the isolated P-521 addition callback counts and AArch64 assembly, not a full AWS-LC build. [GRV-055475] leaves the real optimized stack frame unmeasured, [GRV-055485] reasons about possible compiler hoisting without compiler output, and [GRV-056122] reports no concrete silicon timing channel. No s2n-bignum execution, Fiat-32 execution, or machine-timing measurement is available here.
- **Build and dispatch assumptions.** [GRV-056084] covers only the x86-64 BMI2/ADX gating contract and AWS-LC's selector fallback, not other architectures or direct callers outside AWS-LC dispatch. [GRV-055019] checks table-cast type agreement by build configuration but does not execute the three configurations. [GRV-055841] records the Linux PPC64LE visibility facts without evaluating whether delocation handles those sites, and [GRV-054743] compares OpenSSL source outside the SHRINCS pin map without building it.
- **Caller coverage and custom-group edges.** The in-tree caller censuses in [GRV-054299], [GRV-054636] and [GRV-054914] leave external callers, `voprf` scalar provenance, `tool/` and `ssl/` decode error paths, and other public-dispatch users outside their scope. [GRV-054989]'s infinity-bit argument assumes built-in prime-order P-521 and validated peer keys; custom groups and fault conditions remain outside it. Incomplete custom groups also intersect the prior accepted boundary recorded in [FND-083332].
- **Pin and documentation mapping.** Several members note that task or documentation pins are out of range or point to a non-existent AWS-LC `p521_64.c` while the checked code is the fused `third_party/fiat/p521_64.h` header [GRV-055381] [GRV-055431] [GRV-055475]; the node's `doc/p2mr-pqc.md` is 325 lines and its `p521.cpp` uses a custom `Fe` representation, so those line references are not source defects but pin-mapping limits. No new test or vector gap is claimed by this shard, and no signet or regtest check was performed.
