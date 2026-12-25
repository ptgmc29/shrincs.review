---
id: "DIG-core-protocol-0295"
type: "web-digest"
title: "fxmss_node and signing determinism, P-521 scalar, comb table, SafeGCD and encoding invariants"
summary: "Thirty-nine null results and one in-review vector-gap finding. Three cover the SHRINCS reference (fxmss_node index bound, fixed parameters, deterministic signing); the rest cover libsecp521r1 scalar parsing, table builders, SafeGCD bounds and point encodings. One member is rejected."
authors: [38167056]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
license: "MIT"
task: "TASK-961156"
lease: "LSE-247379"
baseline: "R4"
created: "2026-12-23"
updated: "2026-12-23"
stratum: "core-protocol"
targets:
- "COD-bip-impl-r1-fxmss-node"
themes:
- "fxmss-node-index-bound"
- "reference-parameters-and-signing-determinism"
- "scalar-parsing-and-wide-reduction"
- "generator-and-ecmult-table-builders"
- "test-coverage-gaps-without-defect"
- "safegcd-divstep-and-update-bounds"
- "field-encodings-and-canonical-parsing"
links:
- type: "about"
  target: "COD-bip-impl-r1-fxmss-node"
- type: "about"
  target: "COD-bip-impl-r1-parameters"
- type: "about"
  target: "COD-bip-impl-shrincs-sign"
- type: "about"
  target: "COD-ext-libsecp521r1-scalar-group-ecmult"
- type: "about"
  target: "COD-ext-libsecp521r1-field-safegcd"
- type: "about"
  target: "COD-ext-libsecp521r1-packed66-encodings"
cross_stratum_refs:
- "FND-106430"
- "FND-123032"
- "FND-125517"
- "FND-126731"
- "FND-130264"
- "FND-145653"
- "FND-179782"
- "FND-184981"
- "GRV-099142"
- "GRV-112212"
follow_ups: []
inputs_merkle_root: "5d6d1fd31cc44c255d14a0e96b04980c2516587facb688d70acc2dd687c9c04f"
records:
- id: "FND-210570"
  sha256: "f28845ea4c7453c48f17b54118c732860e4524ef68519a4d5695023bcefb1ce8"
  state: "in-review"
  severity: "informational"
- id: "GRV-077488"
  sha256: "6c99d6f5ae3eb1de894883ad501a488bed6f093d21912aa0ec8cc10650a82e46"
  state: "accepted"
- id: "GRV-077492"
  sha256: "7284b77d29fcc916e87013cb56bf3a6af78d9311714019bf68720ba2e46d9096"
  state: "accepted"
- id: "GRV-077588"
  sha256: "bbd4e65b08813366b21022888adee6a51c3617a82dba3f9ff6789f1af764413c"
  state: "accepted"
- id: "GRV-077625"
  sha256: "7c62ad653a289c70a34955fe22f9b80865091ea00d0b9d0165cd9f42c6bfef39"
  state: "accepted"
- id: "GRV-077644"
  sha256: "5a53a806ec519945748b48044fbb56fb16c69041d67f1be71484b61b39e62020"
  state: "accepted"
- id: "GRV-077654"
  sha256: "c2a60a00577ed50879ddd05fe691b396c3ef2c015ec49f2a25a49e9184e3360d"
  state: "accepted"
- id: "GRV-077699"
  sha256: "ce1edadbe924a945b1f7471e80f4e9c8823e8f5cf68b73f7a9726aa1b0566e24"
  state: "accepted"
- id: "GRV-077765"
  sha256: "f531b1d924efde2d0aeb6cf584dba82c30dd5afc8778797b429b2db75b925266"
  state: "accepted"
- id: "GRV-077776"
  sha256: "84e1248b48577b1edf8a2e03856b016251bdc56409bddf5a55d120e5b8f2a164"
  state: "accepted"
- id: "GRV-077777"
  sha256: "fba98a72a7b112741db7f084bbe931a3786721341f5d74507ee68041f8eb5117"
  state: "accepted"
- id: "GRV-077778"
  sha256: "1303e2778a9015f10a253b00f5dbf73e5420fabdb0ff75c219c05c79ba736df2"
  state: "accepted"
- id: "GRV-077780"
  sha256: "2ab34dc2d0fafb5c32b8dc833d7fcedb3b614440a4eb04ff7bc78e27b7a05b90"
  state: "accepted"
- id: "GRV-077787"
  sha256: "f2eca7997d408b8b6bf88533d7c4bbbdb2d7d7e4a23fcb9fa2b66d10cfebdce7"
  state: "accepted"
- id: "GRV-077789"
  sha256: "289724e3f6e54f63d8371ad9a9f8f6d56592ee98d2a59bf682203a1b189fca95"
  state: "accepted"
- id: "GRV-077793"
  sha256: "8f5e90809c91b978e2c4a19f7e5e28aabcac85622fee6d00aef177a8a80ad1b1"
  state: "accepted"
- id: "GRV-077826"
  sha256: "9461da78a8a4dc55f0136445bf6549b82ae4e40988b9c680f1639371f9a7afca"
  state: "accepted"
- id: "GRV-077842"
  sha256: "2102e3847ecca6304f3f95e2d1f1d21519a2416bd47b724d200efc2f85dfc5c2"
  state: "accepted"
- id: "GRV-077864"
  sha256: "ef867e223848b926f7aaa4eee0a091b934739f4fad1696137cd861862d433500"
  state: "rejected"
- id: "GRV-077923"
  sha256: "faec75637691fbbe97eb381bf6369e0bb6e9367e6933d0c46ebc2835fa7f4302"
  state: "accepted"
- id: "GRV-077981"
  sha256: "6c316bfabec65a41af16b599591bec19edde3b331572ac31aa969e5dd464532f"
  state: "accepted"
- id: "GRV-077982"
  sha256: "3883e2a415660930e8221f0105c388804a1ef3d839b36c843eaea2ead06217a6"
  state: "accepted"
- id: "GRV-135859"
  sha256: "a787551d7748253c5818de215e45623223989051580c822719f0b83b9fa980a2"
  state: "accepted"
- id: "GRV-135888"
  sha256: "9554a4c9b61d3362f9d774e04429ca2aa76786390fc6adb210537f2b079599ea"
  state: "accepted"
- id: "GRV-135916"
  sha256: "cd711e1ba57fe104615ec848186dc4f2ed76bf4a7c546b968b2b41b77c4cc1a7"
  state: "accepted"
- id: "GRV-135939"
  sha256: "15d0601c6ad37144e02662c398bcb3ddda244dedc061d237efb4d94a437a7cfa"
  state: "accepted"
- id: "GRV-135961"
  sha256: "54f14a5b26362915c737c7c0a537f72c8b6f6e27848f4f8e3c832c9d6bfecefe"
  state: "accepted"
- id: "GRV-135970"
  sha256: "1625090fc8e94abd65fc1c858c51ad5af427a551524901759fab2e7e6819628c"
  state: "accepted"
- id: "GRV-135979"
  sha256: "c523c0bf3fc394ef0a0ff71c4889a50b4a335fc5c204346a35e4ccda8db53d8d"
  state: "accepted"
- id: "GRV-135984"
  sha256: "0830fa5b4063aec2ee9b03958cfd584c9733a3da898260a3ba1e5eb8112ca7f7"
  state: "accepted"
- id: "GRV-135999"
  sha256: "920899ba388349d76c2534b11e66c37079261edc460d5cfe4309ea32c967d137"
  state: "accepted"
- id: "GRV-136038"
  sha256: "f6c4d41abd2a1951d1f10f3eef5dc7f8ea533b9a9634436aaf57d14b9c82d44d"
  state: "accepted"
- id: "GRV-136039"
  sha256: "c34375a7f7246e10966d74562b54851657f3b2541ab62ccff931b4f6c25a7b6c"
  state: "accepted"
- id: "GRV-136068"
  sha256: "28fe6d7161e5afad9147b9bc684efa660fdb8df90621ca7eab47935d2fbd1b22"
  state: "accepted"
- id: "GRV-136086"
  sha256: "6fc899592aea1f8c647b5a6854941ccaa410c17c33096ba2dbc22f6f7c2d6bcf"
  state: "accepted"
- id: "GRV-136167"
  sha256: "b9d45308fa095586d8808f6fdd60182b0bf5a1b1bbfd8eb021e9a521bc865594"
  state: "accepted"
- id: "GRV-136214"
  sha256: "73d199b4bc40cc38ae3920f06edeb5a4decfa58583fff319d3cf2452e26944d4"
  state: "accepted"
- id: "GRV-136299"
  sha256: "862ee205ae4743c31bc743741e80985d29f50656a785a26b824731338d613945"
  state: "accepted"
- id: "GRV-136375"
  sha256: "bf63a59312c5d54f2d54109d50e8deedc51001948e9096aa72ca7933b004d46e"
  state: "accepted"
- id: "GRV-136429"
  sha256: "624046c278f7bf3eec8180f8c82f58202feb8656275e4c06094b158c80009afd"
  state: "accepted"
---

## Scope

This digest covers the 40 assigned records. The 40 `(id, sha256, state, severity)` tuples from the task reproduce `inputs_merkle_root` `5d6d1fd31cc44c255d14a0e96b04980c2516587facb688d70acc2dd687c9c04f` when sorted and hashed as the checker does. Thirty-nine members are `graveyard` null results and one, [FND-210570], is a finding (`vector-gap`, `in-review`, claimed `informational`). Thirty-eight null results are `accepted`; [GRV-077864] is `rejected`, so its statements are reported below only as boundaries, not as verified invariants.

The task names `COD-bip-impl-r1-fxmss-node` as its target, but only one member is about it. By their own `subject` fields the members split into two pins:

- **SHRINCS reference implementation** (`impl/shrincs.py`, PIN-R4-bip-impl, blob `414ed01c`), three members: [GRV-136167] (`COD-bip-impl-r1-fxmss-node`), [GRV-135859] (`COD-bip-impl-r1-parameters`) and [GRV-136038] (`COD-bip-impl-shrincs-sign`). [GRV-135859] and [GRV-136038] also read the BIP text at PIN-R4-bip.
- **libsecp521r1** (PIN-EXT-ext-libsecp521r1, `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`), 37 members: 19 about `COD-ext-libsecp521r1-scalar-group-ecmult`, two whose subject is their task ID ([GRV-077625] `TASK-091405`, [GRV-077793] `TASK-089559`) and which link that same node, six about `COD-ext-libsecp521r1-field-safegcd`, nine about `COD-ext-libsecp521r1-packed66-encodings`, and the finding, which targets `COD-ext-libsecp521r1-scalar-group-ecmult`.

The digest links all six nodes as `about`. Reason codes of the null results: `claim-survived` 35, `already-known` 3 ([GRV-077793], [GRV-135859], [GRV-136167]) and `wrong-assumption` 1 ([GRV-135984]).

How the members checked their claims matters for how far each result reaches. Most rely on static reading of the pinned source. Several add their own exact-arithmetic Python models ([GRV-077826], [GRV-077842], [GRV-077981], [GRV-077982], [GRV-135916], [GRV-135970], [GRV-135984], [GRV-136068], [GRV-136214], [GRV-136299], [GRV-136375], [FND-210570]). Three compiled pinned C code on an x86-64 host: [GRV-135939] (instrumented parse builds in both field layouts, with and without `VERIFY`), [GRV-135979] (a `VERIFY` harness over the two 32-bit divstep routines) and [GRV-136039] (`VERIFY` sanitizer harnesses plus a non-`VERIFY` control). [GRV-136429] reports that its compiled harness could not be completed. Nine members by one author are test-coverage questions that conclude "no direct test, no defect"; they are grouped in their own invariant bullet below.

## Confirmed discrepancies

One member is a finding, and members cite further findings outside the set. States and severities below are those the project's MCP `get` tool reports.

- [FND-210570] (member; in-review, informational): the scalar boundary block in `p521/src/tests.c` L294-336 reaches the wide reduction `p521_scalar_set_b66_wide` with `n`, `2^521` and `0xff^66`, but no input makes a non-zero top part fold to a sum of exactly n, so no vector shows the reduction returning zero for a non-zero 66-byte input. The exact multiples `k*n` for k = 1..128 all do so; only k = 1 is reached, with top part 0. It makes no claim that the code is wrong. It is consistent with [GRV-077699], which records that the same block does exercise the top-part fold (`2^521` with top part 1, `0xff^66` with top part 127) and so rejects that question's premise that the fold is untested; the finding narrows the gap to the one result state neither input reaches. For every k = 1..128 the low 521 bits plus the top part times `2^521 - n` equal n, so the single conditional subtraction gives zero; this rests on the finding's own model, which I re-ran independently for all 128 values.
- [FND-106430] (accepted, low), cited by [FND-210570] as a prior finding on the same node: two public packed66 serializers zero-fill their 66-byte output on error, and `0x00^66` parses back as the valid point `(0, +sqrt(b))`.
- [FND-145653] (accepted, informational), cited by [GRV-135961]: in the HD module, one of two callers passing a secret-derived scalar to the variable-time tweak routine declassifies it first and the other does not. [GRV-135961] separates this from its own question, which is about the chaincode.
- [FND-125517] (accepted, informational), cited by [GRV-135970]: an earlier null result misstated the `md` value at one corner of `p521_modinv64_update_de_62`. [GRV-135970] cites it as prior work on the same routine. Its other cited findings on that routine, [FND-184981] and [FND-179782], are not accepted: MCP `get` lists both as `in-review`, while the repository checker run on this PR flagged both as refuted, so neither is relied on here.
- [FND-123032] (accepted, informational), named in [GRV-135979]'s text: no function `p521_modinv32_det_check_pow2` exists; the 32-bit determinant checks are inline.
- Two cited findings are `refuted` and are not listed as discrepancies: [FND-130264] (cited by [GRV-136429]) and [FND-126731] (named by [GRV-136299]).

## Verified invariants

- **`fxmss_node` enforces the index bound separately from the depth bound, before any leaf or recursion.** [GRV-136167] In `impl/shrincs.py` L1231-1237 the five entry asserts run in order: tree shape, `FXMSS_HEIGHT - node_height <= tree_depth`, `node_index < 2**(FXMSS_HEIGHT - node_height)`, balanced depth at most 64, and unbalanced index in {0, 1}. Only then is `node_depth` computed (L1239), the leaf branch taken (L1242) or the children recursed (L1248-1255). At the deepest level the depth assert passes while an index of `2**depth` fails the separate index assert. Keygen, `fxmss_sign` and `shrincs_sf_leaf_select` never pass an out-of-range index. The record reasons statically and cites [GRV-099142] and [GRV-112212] for the same answer; at depth 64 it relies on the `UInt64` annotation, since the Python reference would only reach the assert. I re-read L1204-1258 at that blob and the asserts are in that order.
- **The reference implementation has one fixed parameter set, and the verifier needs no per-key structure.** [GRV-135859] The scheme parameters are module-level integer literals (L100-108) with derived constants computed at import. `shrincs_keygen` takes only the seed and `sf_structure`, `shrincs_sign` the message, context, secret key, counter and `opt_rand`, and `shrincs_verify` the message, signature, context and public key. `sf_structure` is stored in the secret key, not the 48-byte public key, and the verifier takes no structure input, matching the BIP text it cites. The record is `already-known` in part and points to an earlier result that a key whose structure and root disagree signs and then fails verification.
- **With `opt_rand` unset, a SHRINCS signature is a deterministic function of (secret key, message, context, state counter).** [GRV-136038] Key generation uses no randomness, so a second device needs the same seed *and* the same `sf_structure`. On the stateful path `opt_rand` is ignored, R comes from `PRF_msg_sf`, the WOTS+C counter is the smallest valid one and the rest follows from the digest and leaf. On the stateless path `opt_rand` defaults to `pk_seed`. A byte-for-byte recomputation therefore detects any deviation. When `opt_rand` is set only the stateless R becomes unpredictable to an auditor; the record states that the FORS and hypertree parts can still be recomputed from the R carried in the signature. This is a static trace of `impl/shrincs.py`; it does not cover other implementations.
- **Scalar parsing flags overflow exactly at the order and round-trips canonical values, in both scalar builds.** [GRV-077826] [GRV-077842] [GRV-136039] [GRV-077699] In the exhaustive build (`scalar_low_impl.h`, orders 7, 17 and 61), `p521_scalar_set_b66` sets overflow exactly when the full 528-bit input is at least the order and returns the input mod the order; the byte-wise accumulator peaks at 15,615, far below 2^32 (6,114 modelled inputs). `get_b66` then `set_b66` round-trips every value below the order with overflow 0, and `set_b66_seckey` accepts exactly the non-zero ones. In the full-order build the same round trip holds on [0, n). `p521_scalar_get_b66` writes a top byte of 0 or 1 for every reduced scalar, and all 46 call sites pass reduced scalars; its non-`VERIFY` control shows that `get_b66` does not clamp, so canonical output depends on the reduced-input precondition. Under `EXHAUSTIVE_TEST_ORDER` the 9x64 top-limb mask and the 7-bit fold are not compiled; the full-order tests and Schnorr challenge parsing exercise them.
- **The comb generator table builder visits each exponent once, starts cleanly from infinity, and keeps its shift safe for the values its callers pass.** [GRV-077981] [GRV-077982] [GRV-077765] [GRV-077923] `g_cur` starts at G/2 and is doubled `spacing` times after each tooth store, including across block boundaries, so the stored point is `2^((block*teeth + tooth)*spacing) * (G/2)`; the default last exponent is 520 (proved by induction and modelled over 3,360 layouts). With `half_one = (n+1)/2` the start loop doubles infinity twice before the first add, and `p521_gej_double_var` returns canonical infinity and checks `rzr` for NULL. The shift by `teeth - 1` happens before the `VERIFY`-only range check, but the function is static and both callers pass the compile-time `COMB_TEETH` (6, or 2 in exhaustive builds). The builder runs only on the fixed generator, and the blinding stream's raw tag differs from the framed hash-to-scalar streams at byte 0. These hold for the default and exhaustive macro values.
- **Field-magnitude contracts hold across the Jacobian formulas, and product chains cannot grow magnitude.** [GRV-077588] [GRV-077625] [GRV-077644] Every Jacobian double and add keeps outputs within `X <= 4, Y <= 4, Z <= 1` and every `p521_fe_mul`/`p521_fe_sqr` input at or below 8, with several bounds tight. Batch conversion has no magnitude check of its own and needs none, because the checked multiplication assigns its result the constant magnitude 1, unlike the additive wrappers whose output magnitude depends on the operands. All six call sites of `p521_ge_is_infinity` branch on public points only; the one inside a constant-time routine is on the documented public base point.
- **Scalar comparison flags reach `p521_scalar_cmov` through a volatile mask.** [GRV-077793] At the generator-blinding call site the zero flag is stored in `volatile int vflag` and turned into an all-limb mask, which the record says a conforming compiler cannot lower to a branch; it is `already-known` from an earlier record and is a source-level argument, not a disassembly.
- **The 62-bit and 30-bit SafeGCD steps stay within their integer bounds at both P-521 moduli.** [GRV-135888] [GRV-135916] [GRV-135970] [GRV-136214] [GRV-135979] [GRV-135984] In `divsteps_62_var`, `limit` is in 1..62 and both shifts are defined; `|eta|` is at most 1,551 under the documented 1,505-divstep bound (1,737 at the `VERIFY` ceiling of 28 calls). In `update_de_62`, with both row bounds `|u|+|v| <= 2^62` and `|q|+|r| <= 2^62`, the accumulators stay below `3*2^124` (0.375 of the int128 maximum) and d, e stay in (-2M, M); lower limbs are masked to [0, 2^62), so the top-limb sign test is exact, and even the hypothetical unnormalized shapes stay in range because both moduli exceed 2^496. In `update_fg_62_var`, the length fold keeps the new top limb in [-2^62, 2^62) and products below 2^125 on both int128 backends. The 32-bit routines check the determinant inline (+2^30 for the divsteps, ±2^30 for posdivsteps), and `divsteps_30_var` uses an 8-bit inverse table that cancels every mask up to 8 bits. These rest on exact models and, for [GRV-135979], a `VERIFY` build of the two routines.
- **Coordinate parsers reject p and every non-canonical value, never invert, and apply the hybrid parity rule as the Python reference does.** [GRV-136086] [GRV-136068] [GRV-135939] [GRV-136375] [GRV-135999] [GRV-136429] Both field layouts reject the 66-byte encoding of p in `p521_fe_set_bytes_limit`, every canonical-coordinate parser goes through it, and the reference `decode_packed` agrees on 4,016 boundary values; only the ElligatorSquared decoder uses `set_bytes_mod`, by design. Instrumented parses on both layouts, with and without `VERIFY`, recorded no inversion. The 133-byte hybrid branch accepts `0x06` only with even y and `0x07` only with odd y, matching `decode_sec1` over 1,206 real-point vectors. Weak-normalized values reach parity, zero and byte readers only after full normalization. `p521_fe_from_storage` reads only the committed const tables, and the two `p521_gej_eq_x_var` callers build x from a scalar below n, so x is never p; [GRV-136429]'s conclusion is static after its harness failed.
- **Exhaustive-test constants are self-consistent across limb layouts.** [GRV-136299] The order-61 B, GX and GY macros decode to the same integers in the 9x58 and 21x25 layouts, and the point lies on `y^2 = x^3 - 3x + B` over `2^521 - 1` with order exactly 61. I decoded both layouts of all three macros from the pinned header (blob `82c891fe`) with my own script and got the same result: equal values, on the curve, order 61, y even.
- **HD chaincodes are treated as public throughout.** [GRV-135961] No HD or Schnorr path declassifies or secret-clears an xpub chaincode; `derive_pub` clears its hash stream only after copying the new chaincode into the retained output.
- **Test-coverage questions found no direct test but also no defect.** [GRV-077488] [GRV-077492] [GRV-077654] [GRV-077776] [GRV-077777] [GRV-077778] [GRV-077780] [GRV-077787] [GRV-077789] No test iterates all shipped generator-table constants for range and curve membership, or compares each comb or `table_261` entry with independent multiples. No generator-only `p521_ecmult` is compared at 2^261, (n-1)/2 and n-1. No dedicated aliasing matrix exists for `r == a` in group addition. `p521_mul_acc` has no unit test: its 9x9, 9x5 and 5x5 calls run only inside `p521_scalar_mul`, and the 5x9 order is never called. No test calls `p521_ecmult_compute_table` directly, and the 261-doubling loop runs under `VERIFY` only for the three fixed exhaustive generators and the precompute tool. Each record treats these as coverage notes: the code paths are exercised indirectly and no wrong output was shown. [GRV-077842] adds that exhaustive tests feed `set_b66` canonical values only, so its overflow path is untested.

## Unverified boundaries

- **Same kind of observation, two outcomes.** [FND-210570] files a missing boundary vector as a finding, while the nine coverage members above, several on the same scalar and table code, file comparable "no direct test" observations as null results. The inputs do not say which of these gaps (for example the untested 5x9 `p521_mul_acc` order in [GRV-077778] or the untested overflow path in [GRV-077842]) would meet the bar for a `vector-gap` finding. This digest does not decide it; the outcome of [FND-210570]'s review would.
- **The rejected member.** [GRV-077864] (state `rejected`) reported that no unit test reads `p521_pre_g` or `p521_pre_g_261` and that scalars 1 and -1..-64 check their first entries indirectly. Because it is rejected, those statements are not carried here. [GRV-077923] cites it as prior work; its own domain-separation result does not depend on it.
- **Premise corrections.** Four members accept the property asked about but correct the question: [GRV-135984] (`wrong-assumption`: the 32-bit routine has no mod-64/mod-16 split, it uses an 8-bit table), [GRV-135916] (the d, e range needs the second row bound as well; a matrix violating it pushes e past p, but the code rejects such a matrix), [GRV-136214] (the folded top limb lies in [-2^62, 2^62), not the full signed 64-bit range the question suggested) and [GRV-135888] (the question's line anchors point into a different function). [GRV-136299] also dropped two cited record IDs it could not find.
- **Determinism and auditability.** [GRV-136038] covers `impl/shrincs.py` only. Whether other implementations reproduce the same bytes, and what an auditor can check when it is not given `opt_rand`, beyond recomputing from the carried R, is left open. A second device must also hold `sf_structure`, which the seed alone does not fix.
- **Build-dependent statements.** The scalar canonical-output result depends on reduced inputs because `get_b66` does not clamp outside `VERIFY` ([GRV-136039]). The comb results assume the default (11, 6, 8) or exhaustive (2, 2, 2) layouts. The volatile-mask argument for `p521_scalar_cmov` is a source-level argument ([GRV-077793]). The compiled runs in [GRV-135939], [GRV-135979] and [GRV-136039] were host x86-64 builds, not embedded targets, and exercised branch shapes and finite samples rather than every input.
- **Static-only conclusions after failed tooling.** [GRV-136429] could not complete its harness scanning all committed table entries, so its x = p result is derived, not measured. No member scans every shipped generator-table entry for range and curve membership ([GRV-077488]).
- **`fxmss_node` at depth 64.** [GRV-136167] relies on the `UInt64` type annotation for the balanced maximum depth; the Python reference itself only rejects 2^64 by the assert. A typed implementation would rely on the 64-bit index field instead, which no member checks.

## Method

I read the 40 member files on the project's main branch at commit `feb3abe44f`, recomputed the input root from the task tuples with the checker's tuple format, and read each finding cited above with the MCP `get` tool for its state and severity. On my own scripts, with no repository or upstream code run: I re-derived the arithmetic several members state (the `k*n` fold and the k = 2 and k = 128 hex inputs in [FND-210570], `half_one` bit positions, the last comb exponent 520, the 15,615 accumulator peak, the 1,551 and 1,737 `eta` bounds, the 0.375 ratio, both moduli above 2^496). I also decoded the order-61 constants from the pinned header for [GRV-136299], and re-read `fxmss_node` at blob `414ed01c` for [GRV-136167]. All of these agreed with the members. The checker run on this PR also reports that [FND-210570] and [GRV-077864] have changed state since the task's tuples were fixed; the records list keeps the assigned tuples so that the input root matches the task.
