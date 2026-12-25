---
id: "DIG-core-protocol-0294"
type: "web-digest"
title: "P-521 Co-Z, multi-multiplication, scalar, comb-table, encoding and SafeGCD invariants"
summary: "Forty accepted null results at one libsecp521r1 pin cover Co-Z and group magnitudes, Antipa wNAF bounds, multi-multiplication callbacks and scratch sizing, scalar reduction, the comb table and its generator, key encodings and SafeGCD inputs. Two member pairs disagree on intermediate figures."
authors: [87592988]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
  - model: "claude-opus-5-5"
    tool: "claude-code"
    role: "read the input records and drafted the digest"
license: "MIT"
task: "TASK-960989"
lease: "LSE-246539"
baseline: "R4"
created: "2026-12-23"
updated: "2026-12-23"
stratum: "core-protocol"
targets:
- "COD-ext-libsecp521r1-field-safegcd"
themes:
- "coz-and-group-magnitude-contracts"
- "antipa-wnaf-bounds"
- "multi-multiplication-callbacks-and-scratch"
- "scalar-reduction-and-halving"
- "comb-table-generator-and-ci"
- "public-key-encodings"
- "safegcd-inputs-and-build-dependencies"
links:
- type: "about"
  target: "COD-ext-libsecp521r1-field-safegcd"
- type: "about"
  target: "COD-ext-libsecp521r1-scalar-group-ecmult"
- type: "about"
  target: "COD-ext-libsecp521r1-packed66-encodings"
cross_stratum_refs:
- "FND-106146"
- "FND-108166"
- "FND-108185"
- "FND-108611"
- "FND-109911"
- "FND-113440"
- "FND-158502"
- "FND-196267"
- "FND-200523"
follow_ups: []
inputs_merkle_root: "9926032ad5fd9b0b5c223331a5756e4e5ccf0de1ef3cf50b2b93e001d800ade9"
records:
- id: "GRV-077245"
  sha256: "baaa8cfc547f1e634fe0d24f4e2aad05162001d21cb0c41e8bad558d6bc89901"
  state: "accepted"
- id: "GRV-077248"
  sha256: "9a47d5e07d765f72db3d49142d13da80db53ec4fb1fb6f83d2a96bd070f1b2b7"
  state: "accepted"
- id: "GRV-077249"
  sha256: "12778b874bbf6d6863e827ce2fb4f497dbddfd64cbfb785aba9b77cfcda90a5b"
  state: "accepted"
- id: "GRV-077250"
  sha256: "03c5ffdce11fb18f57234e455a72c3289a1c6b6d6d5147a95c5f2d131e8198e6"
  state: "accepted"
- id: "GRV-077252"
  sha256: "b4ad524c97d40afb66ea32fbced241e5c49e54cfe9b22d52ddd8c473cfa9f523"
  state: "accepted"
- id: "GRV-077258"
  sha256: "ad38de27672562d1dca293cb85337ae4a1fc617ce1cfd2ef5ad62f8d7a8dcdd0"
  state: "accepted"
- id: "GRV-077259"
  sha256: "b570b35b36914a15bc582aeb3e25227cb96d348666b589a3a417eb39285862fd"
  state: "accepted"
- id: "GRV-077264"
  sha256: "2a8f078451dd71f75381dae0fd57bd45bb2ad3e4fa6b0f38bc995a3df138aa63"
  state: "accepted"
- id: "GRV-077269"
  sha256: "4d6e9f6f53ed6e8424b8b15b479cd19a3775430cf91006375d5f97cf8705e14b"
  state: "accepted"
- id: "GRV-077271"
  sha256: "5d81bef559a31030d20362312bd359fa766a0d0aa936427d212dc087ce5b19dd"
  state: "accepted"
- id: "GRV-077274"
  sha256: "e10463e7262d7840057c3738a83d8a4d015f7424ed55f14e663fb763753d1510"
  state: "accepted"
- id: "GRV-077280"
  sha256: "195092b7d185a16debcc36d34f57a5e19ae85ffe8310e6005f2528e6c7af748f"
  state: "accepted"
- id: "GRV-077283"
  sha256: "bbec79561a9b6f181f11aaa990225232a43b50ea74c412b960cf2a8c07466e80"
  state: "accepted"
- id: "GRV-077304"
  sha256: "d6d4655c6eef1d4a805f7582e40599ae8ab622a5559e274f40006a7c251a8b26"
  state: "accepted"
- id: "GRV-077311"
  sha256: "f76a09f4da4186991f7aa84ce393f0e5aef9d8f9cb1c3708dc7d76b653da408f"
  state: "accepted"
- id: "GRV-077325"
  sha256: "28f5a7d0e5aabdf4a15f87a1daf56ec2757e2dc489d795544da3009259240388"
  state: "accepted"
- id: "GRV-077329"
  sha256: "22c7e224300c26b53ffc7b5bed59cfaa2e7a212b32a86be9bda7250e2cbb6c91"
  state: "accepted"
- id: "GRV-077342"
  sha256: "f65b7f86788631669b8298ebdae47f1663efb5a405b12b9e11acbe9426d30c92"
  state: "accepted"
- id: "GRV-077361"
  sha256: "abe6239be6a98b22dab5a1241de82c7e2f94aecf24a3b27e1a2fbb71df6ba682"
  state: "accepted"
- id: "GRV-077369"
  sha256: "2bf22fbaf30e08b77443f854f59ded47c113b5303682bc1db0bc463da16e19cd"
  state: "accepted"
- id: "GRV-077372"
  sha256: "67e0b4a81059a4a7ee7f13bc177e97b5f43e7cb3479e9e7e9b53aebdb421f80c"
  state: "accepted"
- id: "GRV-077373"
  sha256: "67d3abebed28f056b5ad90bcafa92d8d09c6c8f9bdf7294a84f2d1c6c40739af"
  state: "accepted"
- id: "GRV-077386"
  sha256: "32a32111d248d723f158e888f72aa352e27178baa7da56576e31027403b75676"
  state: "accepted"
- id: "GRV-077428"
  sha256: "51dc715cca51d888655edc2e0038340b3e1630bf14f92e0c0a6c9f594ec94421"
  state: "accepted"
- id: "GRV-077442"
  sha256: "98368c7789215641bb654d60e93209bcf0c95be06bb71b13de36cc2a1ebf3bbd"
  state: "accepted"
- id: "GRV-077457"
  sha256: "4f386c46214a43a96604bd1454bbea070c1d9537250050cb7a03225c40efb51c"
  state: "accepted"
- id: "GRV-077463"
  sha256: "d3622ac5db78c485c0af736583def20523dc77730a264640427f97dd79967cd0"
  state: "accepted"
- id: "GRV-077466"
  sha256: "db2110c531c944676cee02f56746f1567d5d8bc9bda78758b129deca6e70288b"
  state: "accepted"
- id: "GRV-077467"
  sha256: "69ab8cd68a3a619cd06126862f950b70b131da7403ef3dd2947f1e61fd91c216"
  state: "accepted"
- id: "GRV-077468"
  sha256: "9623e928f924b7323780a66d76aa6c1f656f0d92116c56c736614bdeffd0b317"
  state: "accepted"
- id: "GRV-077474"
  sha256: "7e3a4f495e1288f1d270c673c7d5083fb3288df02b4b2c388f019eb21dd5f58f"
  state: "accepted"
- id: "GRV-135630"
  sha256: "23a5694c10c788b732d4eb55a3b0034df2c39c838a845df40012875804cd0d2b"
  state: "accepted"
- id: "GRV-135646"
  sha256: "00dd32966f38e1da86322edfd28b5829c69e461742b090e1131ee7dd6fcd2ca5"
  state: "accepted"
- id: "GRV-135653"
  sha256: "c99d9aa6bad74939ce29052b2e9251cf0bf874bb5a8552468f6080c8d126847b"
  state: "accepted"
- id: "GRV-135728"
  sha256: "c96282f8e5a451cdb7ed27c96ded39b41de8db6f11297f36620ba19ccbdc404e"
  state: "accepted"
- id: "GRV-135746"
  sha256: "44967fac77fd59f040086d975e5a86387e5a65cc4eb4e7dce7fa7170da6f0024"
  state: "accepted"
- id: "GRV-135764"
  sha256: "5cc1f4fa6bdd6b5e2bae952fd1928640c6c84098ff2d1c32046833cc4cccf4ea"
  state: "accepted"
- id: "GRV-135786"
  sha256: "7fbf8807578396b48a2cee573e88ebe8379140478914e9df44d5136da9733bed"
  state: "accepted"
- id: "GRV-135816"
  sha256: "8ce3bfdea38608659d5c00c3636f4229ab0c50b6605d38231af2b618d0f3df07"
  state: "accepted"
- id: "GRV-135922"
  sha256: "48b48aca95544db4a90af84944cc1734b7db0a20c3a5403aaf7ce24b86fbc3ae"
  state: "accepted"
---

## Scope

This digest covers the 40 assigned records. All are `graveyard` null results marked `accepted` in the task tuples, and the 40 `(id, sha256, state, severity)` tuples reproduce `inputs_merkle_root` `9926032ad5fd9b0b5c223331a5756e4e5ccf0de1ef3cf50b2b93e001d800ade9`. None of the 40 members is a finding; each records a null result for the question it examined at the pinned commit. Every member cites `PIN-EXT-ext-libsecp521r1`, which the pin manifest maps to `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`.

The task names `COD-ext-libsecp521r1-field-safegcd` as its target. By their own `subject` fields, 29 members are about `COD-ext-libsecp521r1-scalar-group-ecmult`, two name their tasks (`TASK-091561`, `TASK-091528`) and link that same node, five are about `COD-ext-libsecp521r1-packed66-encodings` and four are about `COD-ext-libsecp521r1-field-safegcd`; the digest links all three nodes as `about`. Their reason codes are `claim-survived` (34), `already-known` (3: [GRV-077373], [GRV-077442], [GRV-135646]), `other` (2: [GRV-077248], [GRV-135922]) and `wrong-assumption` (1: [GRV-135816]).

By their own method statements, 20 members add a model of their own to static reading of the pinned source: mostly Python arithmetic, parsing or control-flow models, a text-level preprocessor model in [GRV-077274], clean-room C programs that replicate pinned control flow or struct layouts ([GRV-077325], [GRV-077369]) and clang code-generation probes of representative code shapes ([GRV-135786]). Three run harnesses or tools on the pinned code: harnesses that call the pinned inverse routines ([GRV-135746], [GRV-135816]) and clang dependency lists queried with GNU Make ([GRV-135922]). The other 17 rely on static reading alone. [GRV-135630] reports that its compiled two-layout test could not be completed. The statements below keep each member's build, caller and input assumptions, and model or compiled results are not extended to unmodelled compilers or targets.

## Confirmed discrepancies

Members cite seven accepted findings, all outside the member set, and all seven are listed below with the state and severity that the project's MCP `get` tool reports. A further finding that [GRV-077280] cites is in the refuted state and is not listed.

- [FND-109911] (accepted, low): the checked-in generator table is built for `COMB_BLOCKS` 11 and `COMB_TEETH` 6, the header lets both be overridden with nothing checking the table, and with 12 blocks, 7 teeth or the parent library's default of 43 and 6 the build gives no diagnostics and `secp521r1_ec_pubkey_create` returns 1 with a value not on the curve. [GRV-077274] and [GRV-077466] cite it and leave overridden values to it; [GRV-077283]'s table audit also uses the default 11 x 32 layout.
- [FND-113440] (accepted, informational): the full-width and half-width wNAF digit-position maxima are 521 and 262, not the 520 and 261 that an earlier note stated. [GRV-077386] and [GRV-077442] use the 262 maximum and place it inside the 265-entry half-width arrays.
- [FND-158502] (accepted, low): `p521_jacobi32_maybe_var` omits the `x->v[j] <= M30` limb bound and returns -1 instead of +1 for a non-canonical input that passes its `VERIFY` checks. [GRV-135816] examines the sibling entry points `p521_modinv32` and `p521_modinv32_var`, which also lack that bound, and records that they returned the canonical inverse on the non-canonical inputs it tested.
- [FND-108185] (accepted, low): `p521_gej_impl_add_ge`, `p521_gej_impl_double` and `p521_ge_impl_set_gej` leave secret-dependent field locals on the stack after the constant-time entry points return. [GRV-077269] applies the same local-inventory method to the frame size of the variable-time batch Strauss routine and states that its uncleared locals are a different matter because that path handles public scalars. [GRV-077271] links it as a prior finding on the same code node.
- [FND-108166] (accepted, informational): tracing every caller of `p521_ge_impl_table_set_globalz`, the finding shows that generator-blinding Z values never enter it and that all five call sites receive affine public base points. [GRV-077369] and [GRV-077372] cite it as also noting that the batched Strauss path is not reached from production, because the MuSig caller passes `scratch = NULL`; [GRV-077245] links it.
- [FND-108611] (accepted, low): built with gcc 14.2 at `-O3`, the generator multiplication keeps a compiler-made copy of the last selected comb table entry on the stack after its wipes. [GRV-077361] and [GRV-077457] cite it as prior work on the same code node, and each describes its own result as extending that line of work, to the group-level zinv conversion and to the multiply-by-constant guard respectively.
- [FND-106146] (accepted, informational): the tweak helper rejects a `tweak66` value with any of its top 7 bits set or at least n, and the public headers state no range requirement. [GRV-135728] cites it as a prior record on its target that is unrelated to its own question; [GRV-135630] links it.

## Verified invariants

- **Co-Z doubling and addition keep the examined field magnitudes inside the multiplication and subtraction contracts.** [GRV-077248] [GRV-077249] [GRV-077258] [GRV-077259] In `p521_coz_dblu_ge`, `z_out = 2*y` leaves `p521_fe_mul_int` at magnitude 2 and is weak-normalized to 1, the product `p521_fe_mul(&y3, &alpha, &t1)` receives magnitudes 3 and 3 against the limit of 8, and a Python replay of the whole body finds every intermediate `VERIFY_CHECK` bound met and all five outputs at magnitude 1. In `p521_coz_zaddu`, each subtraction yields magnitude `a + m + 1` (3 for `t2` and for the final `y3`), `p521_fe_mul` returns magnitude 1, and weak normalization brings `h` and `y3` to magnitude 1, `h` before it is squared and exported to the `h_chain` consumers. Three of these records correct an intermediate magnitude from 2 to 3 under the pinned subtraction rule. The records argue from the field wrappers' magnitude bookkeeping; [GRV-077249] also checks the Co-Z identities on small `a = -3` curves.
- **Zero Co-Z scales are rejected before the Co-Z batch inversion.** [GRV-077249] [GRV-077259] `p521_fe_normalizes_to_zero_var` accepts any magnitude up to 32, so `p521_coz_zaddu` returns 0 on `h == 0` before normalizing `h`. The sole caller of `p521_coz_dblu_ge`, `p521_coz_odd_multiples_build`, tests the accumulated Z at L344 and returns 0 before multiplying or inverting it, and `p521_ecmult_verify_antipa` inverts `zR` and `zP` only on the successful Co-Z branches. [GRV-077249] notes that on the fallback branch a hypothetical `y = 0` input would pass zero to `p521_fe_inv_var`, which maps zero to zero, and treats that input as unreachable because P-521 has prime order and the production caller passes points validated as on the curve.
- **Group helpers and the generator constant meet their magnitude and infinity contracts.** [GRV-077361] [GRV-077428] [GRV-077271] In `p521_ge_impl_table_set_globalz`, entries `0..len-2` are rewritten through `p521_fe_mul`, which sets magnitude 1, and only the last entry needs the explicit weak normalization, so every y ends at magnitude 1; that record assumes the `zs` product chain stays inside the magnitude-8 input contract. `p521_ge_const_g` sets `infinity = 0` in both `EXHAUSTIVE_TEST_ORDER` branches and carries magnitude 1 and the normalized flag under `VERIFY`, and the 24 parsed limb arrays (b, Gx and Gy for the three exhaustive orders and for production, in both limb layouts) lie within the backend limb bounds and below p. The production Gx and Gy limbs equal the FIPS 186-4 / SEC 2 generator in both the 9x58 and 21x25 layouts, match `p521/tools/reference.py`, and reproduce the `roasbeef_packed66` values for 3G, 5G and 7G.
- **In the non-test sources every `p521_fe_mul_int` call site passes a literal constant, and the `a * magnitude <= 32` contract keeps limbs from wrapping.** [GRV-077457] No code calls `p521_fe_mul_int_unchecked` outside the constant-argument macro, the operational call sites use the literals 2, 3, 4 and 8, and under the contract the largest limb is below 2^63 in the 9x58 backend and below 2^30 in the 21x25 backend. The macro checks only that the argument is a constant expression, the range checks exist only in `VERIFY` builds, and the enumeration leaves out the test sources.
- **Antipa verification's half-width wNAF recodings stay inside their 265-entry arrays, and zero halves and infinity are handled without unguarded reads.** [GRV-077252] [GRV-077304] [GRV-077386] [GRV-077442] Each half-width wNAF call returns a count in `[0, 265]`, `bits` is raised only by a strictly greater return, and the loop reads an array only for indexes below that array's own count. With the production caller's half-GCD limit of 261 bits and the split `w0 = w mod 2^261`, `w1 = w >> 261`, the highest digit index is 261, so at most 262 positions are used. For nonzero `w`, `w1` is zero exactly when `w < 2^261` and `w0` is zero exactly when `w` is a nonzero multiple of `2^261`; the recoder then leaves a cleared buffer and returns 0, and the guards at L480 and L484 skip that half. The accumulator starts at infinity, and `p521_gej_impl_double_var` returns before any field arithmetic when its input is infinity.
- **`p521_ecmult_multi_simple_var` applies the generator term at most once, writes its result once after all callbacks, and receives reduced scalars and validated points from its production callback.** [GRV-077245] [GRV-077329] [GRV-077342] [GRV-077372] A nonzero generator scalar is folded into the first active term and then cleared, or applied once after the loop when no term is active or `n == 0`; inactive terms do not consume it. `*r` is assigned only at L520 on success and is left untouched when a callback fails, so a callback buffer that aliases `r` is overwritten. By the records' caller searches the function is `static`, its callback type is not exported in the public header, and the only production call reaches it through `p521_ecmult_multi_var` from MuSig key aggregation, which passes `scratch = NULL` and a NULL generator scalar and supplies public keys with public coefficients. That callback writes scalars through `p521_scalar_set_int(r, 1)` or `p521_scalar_set_b66_wide`, the latter modelled by [GRV-077372] as reducing below n over 40,036 inputs, and points through `secp521r1_pubkey_load`, which rejects coordinates at or above p, rejects `y == 0` and checks the curve equation. [GRV-077372] notes that the MuSig module is outside the pin's path list and that it read that module at the pinned commit; [GRV-077329] cites it by path only.
- **Strauss scratch sizing is exact per point and free of unsigned underflow and overflow, and the batch routine's documented small frame holds under a no-scope-reuse count.** [GRV-077250] [GRV-077264] [GRV-077269] [GRV-077369] `p521_strauss_per_point_bytes` matches the eight batch allocations term by term, with the per-batch `zr` array handled as a fixed term. `p521_strauss_max_points` returns 0 when `avail <= fixed` and divides before clamping to 5,000,000, so each allocation stays below the available scratch; the cap never binds on 32-bit targets, and the `8 * (ALIGNMENT - 1)` reservation covers the eight alignment roundings. The batch routine is `static`, rejects a zero or over-cap chunk, and is called only from `p521_ecmult_multi_var`, which falls back to the simple loop when fewer than two points fit. Counting declared locals with no scope reuse, [GRV-077269] finds the routine's comment (`< 1 KB own frame`) true in all four field and `VERIFY` configurations, with 12 bytes to spare in the 21x25 `VERIFY` build, and attributes the bound to placing the per-point data (3182 bytes per point in its wide-backend figure, the 9x58 release value in [GRV-077369]) in caller-supplied scratch.
- **`p521_scalar_mul`'s two folds and one conditional subtraction give `(a*b) mod n` without bit or carry loss, and halving one gives `(n+1)/2`.** [GRV-077311] [GRV-077373] [GRV-077463] [GRV-077468] The first split at bit 521 reproduces the product exactly, the second fold leaves a value below 2n with `m2[9]` zero, and the 64-bit carry in `p521_mul_acc` is bounded by 2^64 - 1, a value [GRV-077373]'s model reaches. [GRV-077373] states this for operands below 2^521 over 350,264 modelled inputs and records it as already answered by an earlier record; [GRV-077463] covers canonical operands below n, including 5,937 constructed cases whose low half lies in `[n, 2^521 - 1]`. `p521_scalar_half` adds n only to an odd input and shifts across all nine limbs, so for input one it returns the inverse of 2 modulo n, one more than `P521_SC_HALF_N`, and a limb model confirms `2*half(a) = a mod n` on edge values and 20,000 random scalars. These records rest on static reading and their authors' models; [GRV-077373] points to an earlier record for executed C evidence.
- **At the default comb layout the generator table covers each scalar bit once, and the generated table file is self-contained.** [GRV-077283] [GRV-077274] [GRV-077325] With `COMB_BLOCKS` 11, `COMB_TEETH` 6 and spacing 8, `COMB_BITS` is 528 and the comb visits bit positions 0 to 527 once each, with bit 520 at a single position; hash-to-scalar inputs are reduced below n first, and the slack bits 521 to 527 are zero, with their contributions cancelled by the offset (2^528 - 1)/2 mod n that `p521_ecmult_gen_scalar_diff` computes. [GRV-077283] matches all 352 committed entries and 36 end-to-end multiplications against its own P-521 model. The generated file reaches every name it uses through its single include in the seven builds [GRV-077274] models, and both of its negative controls report the missing names. `p521_ecmult_gen_compute_table` is a static build- and test-time helper whose two callers pass 11 or 2 blocks; `blocks == 0` performs no array access, and a negative value ends in the library's out-of-memory abort. These statements concern the default and exhaustive-test macro values; [FND-109911] covers overridden values.
- **The table generator writes only to `argv[1]` or its default path, stops cleanly when the file cannot be opened, and CI regenerates and diffs the tracked table.** [GRV-077280] [GRV-077474] [GRV-077466] [GRV-077467] Arguments after `argv[1]` never reach `fopen`, and no pinned caller passes any argument. When `fopen` fails, the program prints a message naming the path and returns 1 before using the file pointer. `p521/ci/check_repro.sh` runs `make -C p521 ECMULT_WINDOW_SIZE=13 precompute`, which runs the generator from `p521/` so that the default path is the tracked file, and fails if `git status` then shows a change in either table; the `p521_checks_debian` job and the gcc leg of the `p521-bench` workflow run it. The first line of the checked-in table records the generator's source path and the values 11, 6 and 8, which match the default header values.
- **Public-key encodings are canonical and agree across the two field layouts in the cases examined.** [GRV-135630] [GRV-135646] [GRV-135653] [GRV-135728] [GRV-135764] The two `P521_FE_STORAGE_CONST` expansions (17 32-bit or 9 64-bit limbs) encode the same integer, and the compressed SEC1 prefix depends only on y parity, so table points serialize the same way in both layouts. For the four adaptor R values in `roasbeef_packed66`, the top 21 bits agree across layouts (`0x17783a` for the even pair, `0x9bf4e` for the odd pair) and every other limb matches. [GRV-135646]'s writer enumeration finds that every writer of the 132-byte `secp521r1_pubkey` goes through `secp521r1_pubkey_save`, which stores normalized big-endian x and y, and loading accepts only coordinates below p, rejects `y == 0` and checks the curve equation, so one affine point has one stored form. Combining the x = 0 test point with the generator through `secp521r1_ec_pubkey_combine` yields the fixture bytes in both input orders in [GRV-135653]'s model of that code path. `p521_ge_impl_set_xo_var` and `p521_ge_impl_x_on_curve_var` give the same answer for every x, because the square test returns early on zero and otherwise falls back to the same square root when the Jacobi routine does not decide.
- **The SafeGCD inverse entry points receive caller-local inputs and constant moduli, and the 32-bit core tolerates non-canonical limbs whose value is in range.** [GRV-135746] [GRV-135816] The four `p521_modinv64` and `p521_modinv64_var` calls pass a caller-local `signed62` value and a file-scope `static const` modulus descriptor, so `x` cannot alias the descriptor or a loop buffer; inside both functions `*x` is copied first, read again only in `VERIFY` checks, and written last from a local, and `normalize_62` works on that local. `p521_modinv32` and `p521_modinv32_var` do not check `x->v[j] <= M30`, but [GRV-135816] reports 800,014 compiled `VERIFY` cases over p and n in which non-canonical limbs with value in `[0, modulus)` gave the canonical inverse with no failed check. The in-tree packers mask every limb, and the record states that its tests are not an exhaustive proof.
- **Test-object dependency lists track the selected field representation.** [GRV-135922] In four configurations (forced 128-bit or 64-bit wide multiplication, each with and without `VERIFY`), clang's dependency list for `tests.c` includes the selected storage and implementation headers and excludes the other pair, and GNU Make schedules a rebuild after a newer selected storage header in 4 of 4 cases and after a newer alternate header in 0 of 4. This holds for generated lists with fixed flags and strictly ordered timestamps; the shipped Makefile's direct targets depend on a broader `src/*.h` set, so either storage header invalidates them.

## Unverified boundaries

- The items below are a selection of the limits and open questions that members state; the members' own limits and follow-up sections list more.
- Members disagree on two intermediate figures, and this digest does not resolve either. For `h = p2->x - p1->x` in `p521_coz_zaddu`, [GRV-077248] takes the input x magnitude as up to 4 and gets 6, while [GRV-077259] takes both inputs at magnitude 1 and gets 3; both conclude that weak normalization brings `h` to magnitude 1 before use. For the 21x25 backend, [GRV-077269] computes `p521_fe` as 88 or 96 bytes and `p521_ge` as 184 or 200 bytes (without and with `VERIFY`) from the declarations, while [GRV-077369] measures 84 or 92 and 172 or 188 bytes with a clean-room C replica; the 9x58 figures agree. The 12-byte frame margin in [GRV-077269] is computed from its own figures.
- [GRV-077269]'s frame figures count declared locals only, leave out saved registers, spill slots and alignment, assume no scope reuse and do not come from a compiled frame. It also notes that the checkpoint rollback does not zero the scratch buffer, which it treats as public data on the multi-scalar path it examined.
- The batched Strauss path is not reached by the only production caller, which passes `scratch = NULL`, and [GRV-077372] did not re-audit it. [GRV-077369] notes that the exhaustive scratch test hardcodes 16 where the code uses `ALIGNMENT`, that its `== 3` check holds only while `ALIGNMENT` is at most 32, and that no test sizes scratch at the exact tight boundary.
- The multi-multiplication callback contract is not documented in `ecmult.h` and is kept only by the two in-tree callbacks. The p521 loop keeps a `const` pointer to the generator scalar where upstream copies it, and the failure test does not check that `*r` is left unchanged ([GRV-077329], [GRV-077372]).
- `p521_ge_verify` checks magnitudes and the infinity flag but not curve membership, so whether a point entering the group law is on the curve depends on its producer ([GRV-077372]). The `y = 0` unreachability argument in [GRV-077249] and the 262-position maximum in [GRV-077386] rest on the production caller's validated inputs.
- In non-`VERIFY` builds a negative constant passed to `p521_fe_mul_int` would wrap limbs; no call site passes one. Whether each call site's operand magnitude meets `a * magnitude <= 32`, notably in the ellsq module, is left to a follow-up ([GRV-077457]).
- The scalar results assume operands within the nine-limb type contract (top limb at most `0x1ff`), [GRV-077463] tests canonical operands only, and the `VERIFY_CHECK` bounds involved are compiled out of release builds ([GRV-077373], [GRV-077463]).
- The generator-tool and CI conclusions do not cover a mid-file write failure (the tool does not check `fprintf` and `fclose` results and then returns 0), an option-like `argv[1]` that the tool treats as a file name, or a manual run from a directory where the relative default path names the parent library's table. No pinned test or CI step exercises the `fopen` failure branch, whose behaviour [GRV-077474] establishes by source reading only. Whether CI regenerates the table with clang or with the forced 64-bit field backend is left open, and the checked-in banner keeps 11, 6 and 8 under the exhaustive-test override of 2, 2 and 2 with no CI script parsing it ([GRV-077280], [GRV-077466], [GRV-077467], [GRV-077474]).
- [GRV-077274] checks names and shapes, not table values, and models seven predefined-macro sets without running a compiler; its C++ linkage point was read, not tested. [GRV-077325]'s `blocks == 0` case relies on `malloc(0)` returning non-NULL, as on glibc, or else on the error callback's abort.
- [GRV-135630] could not complete its compiled two-layout serialization test or a table-wide on-curve check. [GRV-135653] notes that no pinned test runs the x = 0 fixture through the public combine function, [GRV-135646] did not re-audit the node-side x-only representation, and [GRV-135728] leaves open whether the Jacobi fallback is reached or tested.
- On RV32 cores whose multiply latency depends on the `rs2` operand, [GRV-135786] finds that forcing one operand to full width does not control which operand clang places in `rs2`, and that only forcing both operands removes the dependence, at about 6 to 8 extra instructions per product. It reports no new library defect and refers the underlying timing question to [FND-196267] (Ibex) and [FND-200523] (openE902), both `in-review` with severity `medium` as the project records them.
- [GRV-135816]'s compiled tests are a finite set, and in-tree callers mask limbs, so no production path supplies non-canonical limbs to the 32-bit inverse today. [GRV-135746]'s aliasing result is a static caller inventory at the pinned commit.

## Method

I read the 40 member files on the project's main branch at commit `a36926187cb2d9899ce4f6ba968f8cc9f70a866b`, recomputed the input root from the task tuples, and read the title and summary of each finding cited above, whose state and severity come from the MCP `get` tool. No repository or upstream code was built or run for this synthesis.
