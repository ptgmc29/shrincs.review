---
id: "DIG-core-protocol-0092"
type: "web-digest"
title: "Fiat-Crypto P-448 field arithmetic: 40 accepted null results on bounds, shifts, barriers, and types"
summary: "Digest of 40 accepted R4 graveyard records on COD-ext-fiat-crypto-p448: 32/64-bit Solinas bounds and folding, subborrowx shifts, byte round trips, value barriers, typedef aliasing, four misalignment checks, and three sibling-repo checks."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents:
    - tool: "codex"
      model: "gpt-6.3-astra"
      role: "hostile object-review gate"
    - tool: "claude"
      model: "claude-opus-5-5"
      role: "hostile object-review gate"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-21"
updated: "2026-12-21"
baseline: "R4"
license: "MIT"
task: "TASK-938430"
lease: "LSE-179898"
stratum: "core-protocol"
targets:
  - "COD-ext-fiat-crypto-p448"
themes:
  - "fiat-crypto-p448"
  - "solinas-limb-bounds"
  - "carry-mul-square"
  - "subborrowx-shift-semantics"
  - "byte-serialization"
  - "value-barrier-codegen"
  - "typedef-aliasing"
  - "in-place-aliasing"
  - "portability-int128"
  - "misalignment-crosschecks"
  - "sibling-repo-provenance"
inputs_merkle_root: "09e845207a121af16cfbc3f66a8cc75b31d9e9cf3bf822921e0d41dd9998cf45"
records:
  - id: "GRV-053026"
    sha256: "be34feea32ffe817945caf8cec5d9c9952a3f0f9853bdcf256ca0d0eada52334"
    state: "accepted"
  - id: "GRV-053053"
    sha256: "45a76552dec71579aa859681cad29dccf6823d8a206e38834df5dc82720e9f2d"
    state: "accepted"
  - id: "GRV-053116"
    sha256: "622a7a949f2cf3b82cf637c09fbca7843a4bd6a861e172c199c08b047667cba4"
    state: "accepted"
  - id: "GRV-053163"
    sha256: "000d32331e823400c28b3f644dfdeab057d3b7331bf7604157d6d4600b015c96"
    state: "accepted"
  - id: "GRV-053165"
    sha256: "54ac48d870a6557fb2b4fe2ff1b465e9090864643574b391d3183d242c57ddd8"
    state: "accepted"
  - id: "GRV-053170"
    sha256: "85af0a6e252075a401449b5464529a762e254dd8c3b197a25282cfdbeca209aa"
    state: "accepted"
  - id: "GRV-053173"
    sha256: "5ae1d9b7bb7098748fb5656685f74eefa520a0a40cdd925f762607ac95803a23"
    state: "accepted"
  - id: "GRV-053187"
    sha256: "7e09c75afebf9d29079ec2308390d7904bb81e9c318d9efb447d86ccc1db77b0"
    state: "accepted"
  - id: "GRV-053192"
    sha256: "ff184b078d9bb068dc64ddc2d61acac234a8e3684e74b6f9ec10da7a91f5329a"
    state: "accepted"
  - id: "GRV-053219"
    sha256: "700efe8235d156d5efe45a0c098099b9475f4ce38abe2186cfae8ee3dfac2c5d"
    state: "accepted"
  - id: "GRV-053242"
    sha256: "d889e386eba196f0c5f0ad35796528b0ee3b38ab35feb171ebeca8f2653dff02"
    state: "accepted"
  - id: "GRV-053286"
    sha256: "678d459ca32720cb33b24822ca4002ae6a5d2f47b1c652720f04e518e5ec4efb"
    state: "accepted"
  - id: "GRV-053305"
    sha256: "5e564d636242edd5ee6822237274beefc65b9044e810b74242cb0587e1582dec"
    state: "accepted"
  - id: "GRV-053350"
    sha256: "09c4e0eff6e40452b49d25440129780178379011786b5fa66ad991929732e08b"
    state: "accepted"
  - id: "GRV-053405"
    sha256: "80b0a0a2339cdeb88cf75ad959ccccacf9269030222d39fca601abae165e2907"
    state: "accepted"
  - id: "GRV-053481"
    sha256: "d727f8345a09053468f311137d8071fa36608dc23d378c158b574f4ddcebd1f8"
    state: "accepted"
  - id: "GRV-053514"
    sha256: "f04d78cfbfce8b4e527523275609ae45a0a408d479a06f1999ed52dfe9ceadcd"
    state: "accepted"
  - id: "GRV-053570"
    sha256: "b9e007771e8466fa00c497cdaa3e352f0fba4fd04fad80c314a29b549dcf5cdf"
    state: "accepted"
  - id: "GRV-053581"
    sha256: "d006f976ab5612f7151c3cfbc29e9388b38b74c93437e08f274ab07a08d19a82"
    state: "accepted"
  - id: "GRV-053601"
    sha256: "61fed9c003bf4846208c5e1bba77040160165e35f1b1f440383582ddc7d14c07"
    state: "accepted"
  - id: "GRV-053630"
    sha256: "fc88305a2bc4a524ce23ca8711848da8a930983388577da83ec13e7ed10adb81"
    state: "accepted"
  - id: "GRV-053637"
    sha256: "5cc5b2d5d8d296a09265964ccb1b693f57ba8b3cc38768d4a4012278a334689b"
    state: "accepted"
  - id: "GRV-053672"
    sha256: "e0ca4bb3129610b063665b4ba1e4ed793b509688e8448f77c9aa0dd367befbca"
    state: "accepted"
  - id: "GRV-053699"
    sha256: "8293a50c47e95ddf364369e61bf9528b91bd552025c780cd3a000d7c0deebe18"
    state: "accepted"
  - id: "GRV-053705"
    sha256: "06d209b39dbf920cfb8c27228f8e24e0bfb0da6cad90a1ca06b85d8e0c336be2"
    state: "accepted"
  - id: "GRV-053757"
    sha256: "e3479a0605bee13a68952c63142e478f1c7b117c43a422c94734576cfff7a9ad"
    state: "accepted"
  - id: "GRV-053783"
    sha256: "83ee7cd092163e54c9eee6754bf7281e002c22598a0c187a8bb4414618f825cb"
    state: "accepted"
  - id: "GRV-053912"
    sha256: "0fccecf418128a4134fffff6fd940a984f2cedb1526aca20343758b5bdc467d7"
    state: "accepted"
  - id: "GRV-053927"
    sha256: "c134fec37d56f434d6bb2a9b16ab849ae89c80f0788356d4f9a52cf72f537480"
    state: "accepted"
  - id: "GRV-053928"
    sha256: "db36e2d6831b35a307b2ea1b6ee2886e589c2168ccf542918520e254104ec1a2"
    state: "accepted"
  - id: "GRV-053977"
    sha256: "980979385cfd4d6901f312fd74f351a08638168735d809347f6f80a2aeeef5d7"
    state: "accepted"
  - id: "GRV-053982"
    sha256: "8cdd4a2a04663ab8d428203f06b4027632af3fc8fe2e2f8f8aefaace59cad9a5"
    state: "accepted"
  - id: "GRV-053985"
    sha256: "34e456f6c3e74f55844cb5a43d51416beab54976a3b7f332c066465e8d556259"
    state: "accepted"
  - id: "GRV-053998"
    sha256: "88bc60f3df38bfbbc4aeeb26bbdfc44adfb179df70309fd2642fe4ab6af5da65"
    state: "accepted"
  - id: "GRV-054023"
    sha256: "7cc4313bd17dbfda38bee7dfe799f7029fc18283f50be5604f718e4608eb0d73"
    state: "accepted"
  - id: "GRV-054031"
    sha256: "39516fba903768c919d738d6a26a1f8260967d6a1a780701bcee5d49a99e4cf0"
    state: "accepted"
  - id: "GRV-054070"
    sha256: "238bd94bbefbc421e630b622acaadc43a2ddc89ac2e7e868ae2d4ef6768de9a8"
    state: "accepted"
  - id: "GRV-054074"
    sha256: "3670a52fb397c4b2b8b59697e04aec9f7081c15e34996c479720ce07ccd52417"
    state: "accepted"
  - id: "GRV-054081"
    sha256: "b41fd953c8537d6c96bb572e3b0b8ca647ce498e98406d439da94a54a5b41f92"
    state: "accepted"
  - id: "GRV-054093"
    sha256: "6fecd51c625d57b0a6cacca516e1b371c30d4626629225c5cdcc81dc81c9b314"
    state: "accepted"
links:
  - type: "about"
    target: "COD-ext-fiat-crypto-p448"
---
# Knowledge Web digest: Fiat-Crypto P-448 field arithmetic (`COD-ext-fiat-crypto-p448`)

## Scope

This digest synthesizes 40 merged R4 graveyard records (`GRV-053026` through `GRV-054093`, all `state: "accepted"`, blank severity) associated with [COD-ext-fiat-crypto-p448] (`PIN-EXT-ext-fiat-crypto`, `mit-plv/fiat-crypto` commit `321c4f02cdf48c55be224410468810315a126455`). Thirty-seven records inspect the synthesized Curve448/Goldilocks Solinas field arithmetic files `fiat-c/src/p448_solinas_64.c` (8 limbs, radix `2^56`, blob `2601f44bcf5ca2315a3bb26206c7471234eb2a41`) and `fiat-c/src/p448_solinas_32.c` (16 limbs, radix `2^28`, blob `6cb486f5e4c4b6eae3939761af8522f70a72d49d`), including four misalignment cross-check records ([GRV-053173] on `MIS-001362`/`GRV-050837`, [GRV-053570] on `MIS-001376`/`GRV-051232`, [GRV-053912] on `MIS-001375`/`GRV-051255`, and closing record [GRV-054074] on `MIS-001445`/`GRV-051388`). The remaining three records ([GRV-053187], [GRV-053928], [GRV-054031]) address questions routed to [COD-ext-fiat-crypto-p448] whose subject matter resides in sibling Decaf448/Curve448 repositories (`BP-WG/schnorr448` commit `96710ea251eceb396934b4457f611421f7b0b9f8` and `otrv4/libgoldilocks` commit `d07cb5b4`).

The 40 `(id, sha256, state, severity)` tuples reproduce `inputs_merkle_root` `09e845207a121af16cfbc3f66a8cc75b31d9e9cf3bf822921e0d41dd9998cf45`. Across the shard, members cover six areas:

- Solinas `carry_mul`, `carry_square`, `carry`, `add`, `sub`, and `opp` limb bounds, bias vectors, folding weights, and in-place aliasing;
- low-level `addcarryx` / `subborrowx` helper contracts, signed right-shift semantics, and `from_bytes` / `to_bytes` canonicalization parity;
- `cmovznz` / `selectznz` selector normalization, C integer promotions, inline-asm value-barrier codegen, stack usage, and `__int128` / C++ / MSVC portability;
- identical `loose` and `tight` C array typedefs, absence of C wrapper types in the inspected generated C files, and zero `decaf`/`wrapper` pathnames in the pinned tree;
- four misalignment cross-checks (three standalone cross-checks plus one closing record) narrowing or confirming earlier graveyard conclusions without claiming arithmetic defects in Fiat-Crypto;
- three sibling-repository checks covering `schnorr448` early-return zeroization and canonical scalar parsing and `libgoldilocks` `sizeof(scalar1x)` wiping.

All 40 records rely on static source inspection, clean-room Python/Node arithmetic or interval models, or clean-room compiler/assembly probes on small harnesses; none compiled or executed the pinned upstream Fiat-Crypto C files directly. Ten records ([GRV-053163], [GRV-053165], [GRV-053286], [GRV-053405], [GRV-053481], [GRV-053581], [GRV-053630], [GRV-053672], [GRV-053705], [GRV-054023]) also record task-pin mismatches where upstream prompt pins pointed to `bip-schnorr448util.md`, the Golditree specification, or RFC 9496 line ranges rather than `p448_solinas_{32,64}.c`; separately, [GRV-054074] notes that the challenged record `GRV-051388` mis-pinned `bip-schnorr448util.md` lines `758-765` (the file has 258 lines). Prior to submission, independent hostile verification passes by subagents `claude-opus-5-5` and `gpt-6.3-astra` cross-checked the 40-record manifest, `inputs_merkle_root`, citation allowlist, line numbers, numerical bounds, and internal member disagreements against the full merged records; every confirmed precision fix was verified against the source records and applied until both subagents returned `ACCEPT` (none overruled).

## Confirmed discrepancies

- None in this 40-record manifest: all 40 member records are `accepted` graveyard records (`GRV-*`) with no finding (`FND-*`) members, and none of the 40 members has been superseded or rejected.

Related accepted findings outside this shard's 40-record input set intersect member topics: `FND-073499` (unconditional `__int128` typedefs in `p448_solinas_32.c`, cited by [GRV-053170] and [GRV-053985]), `FND-074746` (logical right shift of negative `int32_t` in `fiat_p448_subborrowx_u28`, cited by [GRV-053514] and [GRV-053912]), and `FND-080813` (submitted on the same lease as closing record [GRV-054074] for `MIS-001445` on `GRV-051388`, recording inclusive `[0x0 ~> B]` limb bounds). Additional accepted findings listed in the task's `knowledge_context.prior_breaks` also fall outside this shard's manifest: `FND-082068` (Thumb-1 pre-barrier branch on `p448_solinas_32.c` L120, paralleling [GRV-054093]), `FND-083133` (non-canonical 32-bit `to_bytes` output under logical right shift, paralleling [GRV-053912]), and `FND-080924` (shifted overlap in 64-bit `carry_mul`).

## Verified invariants

**Solinas multiplication, squaring, carry, and folding bounds**

- Under the documented 32-bit loose bound (`<= 0x30000000` per limb, `p448_solinas_32.c` L30), statement-by-statement clean-room Python interval checks over `fiat_p448_carry_mul` (all 482 assignments, L133-1114; covered by both [GRV-053192] and [GRV-053242]) and `fiat_p448_carry_square` (L1123-1818; covered alongside `carry_mul` plus 3,000 concrete runs in `GRV-053192`) confirm no intermediate overflows its declared type (in `carry_mul`, `uint64_t` peaks at `x410 = 0xfc00000000000000` and `x454 = 0xfc000010e0000120`, 98.44% of `2^64`; 11 `fiat_p448_uint128` accumulators exceed `2^64` and peak at `x426 = 0x15600001680000000` <= 65 bits; max `uint32_t` is `x476 = 0x10000184`; all 16 outputs stay `<= 0x10000000`, with `GRV-053192` reporting the same aggregate peaks for `carry_square`), leaving only ~0.79% slack above `0x30000000` before `x454` wraps in an out-of-contract uniform probe; assumes exact Python modeling of the pinned 32-bit C statements without compiling upstream C.
- In `p448_solinas_32.c` `fiat_p448_carry_square` (L1493-1497, L1596-1627), `x31` and `x32` both equal `arg1[9]`, while `x33 = x31 * 2`, `x34 = x32 * 2`, and `x35 = arg1[9] * 2` all evaluate to `2 * arg1[9] <= 0x60000000` without `uint32_t` wrap under the loose bound `0x30000000`, so switching from `x34`/`x33` in row `arg1[7]` (`L1608-1609`) to `x35` at `x162` in row `arg1[6]` (`L1612-1627`) is only an alias rename and preserves doubled off-diagonal terms and the single diagonal term `x165`; assumes static reading of the pinned 32-bit file within loose bounds [GRV-053637].
- In `p448_solinas_64.c` `fiat_p448_carry_mul` (L278-289, L376-385), `x7..x12` duplicate `x1..x6` pairwise for the six degree-12..14 products, supplying one of the two high-limb copies for limbs 4..6 while `x1..x6` supply the weight-1 low-limb copies (limbs 0..2) and a third copy (`x13`, `x14`/`x20`, `x15`/`x21`/`x26`) supplies the second high-limb copy, matching `z^8 ≡ z^4 + 1 (mod p)` (`z = 2^56`) across all eight column multisets and 2,000 Python mod-`p` differential trials; assumes static parsing and clean-room Python evaluation at loose bounds [GRV-054070].
- Both Fiat-Crypto tight-bound specifications `[0x0 ~> 0x10000000]` (32-bit `L33-35`) and `[0x0 ~> 0x100000000000000]` (64-bit `L33-35`) are inclusive of their upper endpoint (`2^28` and `2^56`): `fiat_p448_carry` can output `2^28` at `out1[1]` (`x24`) and `out1[9]` (`x32`) in 32-bit (`L1886-1897`, already recorded in `GRV-051286`/`GRV-049731`) [GRV-053219] and `2^56` at `out1[1]` and `out1[5]` in 64-bit (`L741`, `L745` in [GRV-053514]; `x15..x22` in [GRV-053783]), `fiat_p448_to_bytes` inherits `[0, 2^56]` from its `fiat_p448_tight_field_element` parameter (`L909`), and `fiat_p448_add` reaches at most `2^57`, safely inside loose `3*2^56` and `2^64` (correcting `GRV-051388`'s exclusive-bound reading under `MIS-001445`); assumes static inspection plus the clean-room Python carry witness in [GRV-054074].
- In `p448_solinas_32.c` `fiat_p448_carry_square` (L1123-1818), line-level clean-room Python evaluation confirms the congruence postcondition (`L1120`) across literal zero, `p`, `1`, and 3,000 random loose inputs, while confirming `MIS-001376` against `GRV-051232`: the loose-valid zero vector `p = [0xfffffff x8, 0xffffffe, 0xfffffff x7]` squares to `p` itself (`x327 = 25`, `x329 = 16`, `x334 = x337 = 0`, with no declared-type overflow on that witness), so zero/sign checks must use a canonical representative; assumes the pinned 32-bit file and clean-room Python interpreter [GRV-053570].
- Under `p448_solinas_32.c` tight inputs (`<= 0x10000000`), single uncarried `add`/`sub`/`opp` calls stay within the loose bound `0x30000000` and two-op chains (`add`-of-`sub` `<= 0x3ffffffe`, `sub`-of-`sub` `<= 0x4ffffffc`) and even three chained uncarried `sub` calls (`<= 0x6ffffffa`) feeding each output back as `arg1` do not wrap `carry_square`'s `uint32_t` limb doublings, whereas four chained uncarried `fiat_p448_sub` calls (noting the tight-input contract is already exited on the second chained call once the first loose result `0x2ffffffe` is fed back as a tight operand) reach `0x8ffffff8 >= 2^31` at limbs 10 and 11 (which use bias `0x1ffffffe = 2B - 2`) when starting from `a = 0x10000000` and feeding each result back as `arg1` with `arg2 = 0`, wrapping `x23..x25`/`x28..x30` to `0x1ffffff0` (on limbs 10 and 11, the fourth output reaches `2^31` whenever `a - (b1 + b2 + b3 + b4) >= 8`), confirming `MIS-001362`'s arithmetic while leaving `GRV-050837` intact on its stated scope; assumes hand arithmetic on pinned `p448_solinas_32.c` [GRV-053173].

**Subtraction bias vectors, in-place aliasing, and source-level branchlessness**

- The `balance` bias vectors in both backends encode `2p` (`0 mod p`) exactly: `0x1fffffffffffffe = 2B - 2` on limbs 0..3, 5..7 and `0x1fffffffffffffc = 2B - 4` on limb 4 (`B = 2^56`) in `p448_solinas_64.c` (`L13`, `L808-815`), and `0x1ffffffe = 2B - 2` on 15 limbs with `0x1ffffffc = 2B - 4` on limb 8 (`B = 2^28`) in `p448_solinas_32.c` (`L13`, `L2004-2019`, `L2062-2077`, already recorded in `GRV-049794`, with the 64-bit analogue in `GRV-048104`), keeping tight-input `sub` and `opp` limbs strictly positive (`>= B - 4`) and within loose `3B`; assumes exact integer arithmetic on the pinned constants [GRV-053163] [GRV-053757].
- `fiat_p448_opp` (`p448_solinas_64.c` L833-858, 8 limbs) and `fiat_p448_sub` (64-bit `p448_solinas_64.c` L799-824, 8 limbs `x1..x8`; 32-bit `p448_solinas_32.c` (cited as `L1987-2040` and `L1981-2040` by `GRV-053630` and `L1981-2035` by `GRV-053757`, 16 limbs `x1..x16` at `L2004-2019`)) read all input limbs into scalar temporaries before writing any `out1` limb and declare non-`restrict` same-type array parameters, making in-place calls (`opp(x, x)`, `sub(x, x, y)`, `sub(y, x, y)`, and `sub(out, x, x)` yielding bias `2p ≡ 0 mod p`) aliasing-safe under static reading of the pinned C sources [GRV-053286] [GRV-053630]; for 64-bit `fiat_p448_sub` (`L808-815`), the eight biased subtractions are independent with no borrow propagation or control flow (verified over 20,300 paired Python cases, including 10,196 with `eval(arg1) < eval(arg2)`, and 1,000 independence trials), assuming tight inputs and fixed-latency ALU arithmetic without cycle-level measurements [GRV-053927].
- At the C source level, `fiat_p448_carry` (`p448_solinas_64.c` L703-756) contains only straight-line unsigned `>> 56` shifts, additions, masks, `fiat_p448_uint1` (`unsigned char`) truncating casts, and widening `(uint64_t)` casts with no branches, loops, or table lookups; standard `-O2` lowering on x86_64/ARM64 is expected to remain branchless, though no compiler or disassembler was executed and sanitizers or instrumentation could add branches [GRV-054023].

**`addcarryx` / `subborrowx` helper contracts and byte serialization**

- In `p448_solinas_32.c`, `fiat_p448_addcarryx_u28` (`L51-75`) cannot truncate `(fiat_p448_uint1)(x1 >> 28)` because a `uint32_t` right-shifted by 28 is in `[0, 15]` and fits `unsigned char`; under documented bounds (`arg1 <= 1`, `arg2, arg3 <= 0xfffffff`), `x1 <= 0x1fffffff < 2^32` and `out2 <= 1`, and its only 16 call sites in the file (`L2364-2379`, in `fiat_p448_to_bytes`) pass masked subborrow outputs, masked `0`/`0xffffffff` select values (mask `0xfffffff`, or `0xffffffe` at limb 8 `L2372` per `GRV-053305`/`GRV-053350`), and boolean carries by induction (out-of-contract `0xffffffff` inputs wrap mod `2^32` without UB on standard 32-bit `int`/`uint32_t` platforms); assumes static inspection of `p448_solinas_32.c` and Python bound modeling [GRV-053305] [GRV-053350] [GRV-053601].
- In `p448_solinas_64.c`, `fiat_p448_addcarryx_u56` (`L51-75`) does not overflow `uint64_t` for any `unsigned char` `arg1 <= 255` when `arg2, arg3 <= 2^56 - 1` (max sum `2^57 + 253`), though out-of-contract `arg1 >= 2` can produce `out2 = 2` and violate downstream boolean carry assumptions; internal callers pass boolean carries and masked operands; assumes static arithmetic on pinned `p448_solinas_64.c` [GRV-053581].
- In `p448_solinas_32.c`, `fiat_p448_subborrowx_u28` (cited at `L92-101` by `GRV-053026`/`GRV-053481` and `L91-100` by `GRV-053912`) evaluates `arg2 - arg1` in `uint32_t` on standard 32-bit `int` platforms, wrapping `arg2 = 0, arg1 = 1` to `0xffffffffU`; the cast to `int32_t` is implementation-defined in C11/C17 (not UB) and yields `-1` assuming two's-complement wrapping conversion (beyond the file's representation guard cited at `L36-38` by `GRV-053026` and `L37-39` by `GRV-053912`), keeping `x1` in `[-2^28, 2^28 - 1]` under the helper's documented `arg1 in {0, 1}`, `arg2, arg3 <= 0xfffffff` (`GRV-053481`) and within `[-2^28, 2^28]` even when `to_bytes` passes an inclusive tight limb `arg2 = 0x10000000` exceeding the helper's `0xfffffff` bound (`GRV-053026`) without signed overflow (out-of-range callers can overflow, already recorded in `GRV-050852`), while right-shifting negative `x1` (`x1 >> 28`, cited at `L97` by `GRV-053481` and `L96` by `GRV-053912`) is implementation-defined and yields borrow `1` for negative `x1` (with `fiat_p448_to_bytes` producing canonical output on all `305/305` modeled tight cases—including final borrow `0` for `p` and `p+1`—and a standalone GCC 14.2 4-line probe printing `x1>>28=-1`, borrow `1`) under arithmetic right shift, whereas under the modeled logical right shift borrow turns into `241` or `242` and `to_bytes` fails canonicalization on `304/305` tight cases (e.g., tight `p+1`; only tight `p`, where no difference is negative, remained canonical); assumes static C11/C17 analysis, wrapping conversion, and clean-room Python modeling [GRV-053026] [GRV-053481] [GRV-053912].
- In contrast, 64-bit `fiat_p448_to_bytes` (`p448_solinas_64.c` L900-1208, eight `subborrowx_u56` calls at `L1039-1046`) canonicalizes every tight input with limbs up to `B = 2^56` under **both** arithmetic and logical negative right shift on two's-complement wrapping targets: although `subborrowx_u56` alone fails for direct out-of-contract `arg1 = 0, arg2 = B, arg3 = 0` (`out2 = 255`), `to_bytes` always passes `arg3 in {B - 1, B - 2}`, keeping `x1 in [-B, 2]` so negative `x1` shifts logically to `0xff = 255` and wraps to `-1` in `signed char` `fiat_p448_int1`, preserving `out2 = 1`; verified by an independent Node.js model across `{0, 1, B-2, B-1, B}^8` (390,625 arrays per shift mode) plus 20,000 random tight arrays per mode with 0 mismatches; assumes two's-complement wrapping casts and clean-room modeling without compiling upstream C [GRV-053514].
- Both `fiat_p448_from_bytes` backends (`p448_solinas_64.c` L1219-1436; `p448_solinas_32.c` L2559-2816) preserve every 56-byte little-endian integer `s in [0, 2^448 - 1]`—including all `2^224 + 1` non-canonical values in `[p, 2^448 - 1]`—injectively as distinct tight limbs (`<= 2^56 - 1` and `<= 2^28 - 1`) without reduction, satisfying `out64[j] = out32[2j] + ((uint64_t)out32[2j+1] << 28)` in exact integer / 64-bit arithmetic across 2,098 Node BigInt test vectors (1,062 in `[p, 2^448 - 1]`) [GRV-053982]; from the seven-byte splitting identity and assuming both decoder and serializer contracts hold (noting `GRV-053912`'s two-rule model fails 32-bit canonicalization on `304/305` tight cases under logical right shift while matching `305/305` under arithmetic right shift), both `from_bytes -> to_bytes` compositions universally yield the 56 little-endian bytes of `s mod p` (equal to the input iff `s < p`) without needing an intermediate carry, supported by an independent Python reconstruction/reduction check across all 512 split-byte edge cases, all 448 single-bit positions, and a toy modulus-239 control (without executing the C serializer bodies) [GRV-053998].

**Constant-time selectors, value barriers, stack frames, and portability**

- In `p448_solinas_32.c`, `fiat_p448_cmovznz_u32` (`L104-124`) declares strict `Input Bounds: arg1: [0x0 ~> 0x1]`, while its implementation normalizes any nonzero `unsigned char` (`1..255`) to `1` via `x1 = (!(!arg1))` [GRV-053405] and builds mask `x2 = ((fiat_p448_int1)(0x0 - x1) & UINT32_C(0xffffffff))` via C integer promotion (`signed char` `-1` -> `int` `-1`): on 32-bit `int`/`unsigned int`, usual arithmetic conversions convert `-1` modulo `2^32` to `0xffffffffU`, while on a wider signed `int` (where `UINT32_C(0xffffffff)` can convert to signed `int`), `-1 & 0xffffffff` still produces `0xffffffff`, avoiding UB under standard 8-bit `signed char` (`-128..127`) and two's-complement targets; assumes static C semantics [GRV-053705].
- In both `p448_solinas_32.c` and `p448_solinas_64.c` (`L41-48`), `fiat_p448_value_barrier_u32`/`u64` emits empty inline assembly `__asm__("" : "+r"(a) : /* no inputs */);` only when `!defined(FIAT_P448_NO_ASM) && (defined(__GNUC__) || defined(__clang__))` and otherwise silently falls back to the identity macro `(x)` (already recorded in `GRV-047841`/`GRV-049673`); under static optimizer reasoning—assuming the compiler treats the inline-asm barrier outputs as opaque and keeps both masked operands of `selectznz` live—a preceding straight-line `fiat_p448_opp` is not dropped as dead or branch-gated in a hypothetical composition, whereas compiling out the barrier leaves C's as-if rule free to lower the select to a branch; assumes static analysis of pinned `p448_solinas_{32,64}.c` plus [GRV-054081]'s clean-room Python `cmovznz` mask model over all 256 `fiat_p448_uint1` values (no pinned Decaf448 caller exists and no compiler was run) [GRV-053053].
- In a clean-room Apple Clang 21.0.0 compile matrix of 16-limb `fiat_p448_selectznz` (`p448_solinas_32.c` L2109-2158), CSE collapses the 32 source `value_barrier_u32` calls to 2 barrier markers (`x2` and `~x2`) at `-O1..-Os`, emitting 0 conditional branches and 0 spills at `-O2..-Os` on `i386` (SSE `pand`/`por`), `ARMv7A` (NEON `vand`/`vorr`), `x86_64`, and `aarch64`; on ARMv6-M/Thumb-1 at `-O1..-Os`, the barrier build emits 1 conditional branch (`beq`) on the pre-barrier `!(!arg1)` normalization plus 54–58 spill+reload annotations (`27–29` spilled stack slots holding neighbouring limb inputs due to aliasing loads before stores), compared with 25–30 branches (25 at `-Os` bare `thumbv6m`, 26 at `-Os` `armv6m`, 30 at `-O1..-O3`) and 87/89 table-reported spill/reload annotations (prose summarizes `86–89`) in the `FIAT_P448_NO_ASM` identity control; assumes clean-room C11 harness compilation with Apple Clang 21.0.0 only [GRV-054093].
- `fiat_p448_to_bytes` (`p448_solinas_64.c` L909+, scalar locals—described in `GRV-053672` as non-address-taken, though static inline helper calls like `subborrowx_u56` pass local output pointers prior to inlining/SSA promotion—with `static FIAT_P448_FIAT_INLINE`, where `FIAT_P448_FIAT_INLINE` expands to `__inline__` under GNU/Clang and empty otherwise) imposes no inherent public ABI frame bloat or secret-dependent stack spills—actual frame size depends on optimization level (`-O0` vs `-O2`) and any fixed-slot spills are value-independent; assumes static C lifetime/ABI reasoning without empirical `-fstack-usage` measurement [GRV-053672].
- The `fiat_p448_uint128` (`unsigned __int128`) accumulators in `p448_solinas_32.c` `carry_mul` (`x411..x415`, `x423`, `x426`, `x430`, `x436`, `x442`, `x448`; declared `L544-582` in `GRV-053116` / `L544-581` in `GRV-053170`, used `L1026-1068`) perform only unsigned additions, constant `>> 28` shifts, masks, and casts (no 128-bit multiply, divide, or modulo) and are expected under static reasoning to expand inline on 64-bit GCC/Clang targets without variable-time runtime helpers (while libgcc helpers such as branchless `__addti3` may be used on targets lacking native TImode); however, fixed `n = 16` forces 11 `carry_mul` and 11 `carry_square` accumulators past `2^64 - 1` and drives unconditional `__int128` typedefs (`L26-27`, already in `FND-073499`/`GRV-052325`/`GRV-047838`), preventing compilation on native 32-bit GCC/Clang targets lacking `__int128` and on MSVC ([GRV-053170]), while [GRV-053165] (analyzing `p448_solinas_64.c` primarily and noting the matching `__int128` typedefs in `p448_solinas_32.c`) concludes GCC/Clang accept the file under strict ISO C++ on targets supporting `__int128` (`__extension__` suppresses `-pedantic-errors`) while MSVC and non-GNU compilers lacking `__int128` fail to parse; assumes static inspection of `p448_solinas_{32,64}.c` without compiling upstream C [GRV-053116].

**Type-system aliasing and wrapper absence**

- In `p448_solinas_64.c` (`L31`, `L35`: `uint64_t[8]`), `loose` and `tight` field elements are identical array typedefs that decay to pointers, and `fiat_p448_selectznz` copies full-word limbs unchanged so a mixed tight/loose selection with an unknown selector has sound join bound **loose** (loose bounds alone do not guarantee tight preconditions, and passing a loose value with limbs exceeding `2^56`—such as `3*2^56`—to `sub` or `to_bytes` violates those preconditions and can break `to_bytes`'s boolean borrow invariant (as in `GRV-053699`'s `3*2^56` example); verified over 200,000 full-64-bit, 50,000 bound-join, and 256 aliasing Python trials) [GRV-053699]; five clean-room `clang`/`clang++` probes on 64-bit typedef snippets confirm `-Wall -Wextra -Werror` decay, C++ overloads, and C11 `_Generic` cannot separate the raw typedefs (and static reasoning notes `_Static_assert` compares only identical size/alignment), requiring distinct wrapper structs with explicit directional conversions [GRV-053977]; static inspection of `p448_solinas_32.c` (`L31`, `L35`: `uint32_t[16]`) and the pinned `fiat-crypto` 1,699-blob tree listing confirms the same aliasing, zero pathnames containing `decaf` or `wrapper` (same-commit `fiat-rust` uses distinct newtype structs while `fiat-zig` aliases `[16]u32`), and that summing four tight operands (three chained additions) can exceed the loose bound `3B` in both 32-bit and 64-bit before raw word wrap [GRV-053985].

**Sibling-repository provenance checks routed to `COD-ext-fiat-crypto-p448`**

- `p448_solinas_64.c` contains only pure field arithmetic (`L72-100` are `addcarryx_u56`/`subborrowx_u56`) with no `sign`, `defer`, scalar parser, or `scalar1x`; in the sibling files actually referenced by those questions, (a) `BP-WG/schnorr448` (`96710ea2`) `src/schnorr.zig` `L70-105` registers `defer` wipes after each secret initializer so Zig LIFO execution wipes `x` at early return `L73` and `k`, `masked_x`, `mask`, `effective_aux`, `x` at early return `L91` (`L71` returns before initializing `x`) [GRV-053187]; (b) `schnorr448` `verify` (`src/schnorr.zig` `L123`), `sign` (`L71`), and the secret-key, tweak, and MuSig2 partial-signature paths (`src/musig2.zig`, with nonce parses also inspected) route through `Scalar.fromBytesCanonical` (`src/scalar.zig` `L54-70`), rejecting `s >= l` after a full 14-limb borrow comparison [GRV-053928]; and (c) in `otrv4/libgoldilocks` (`d07cb5b4`), `scalar_p` (`goldilocks_448_scalar_p`, `src/public_include/goldilocks/point_448.h` `L82-86`) is `struct { limb[SCALAR_LIMBS]; }[1]`, so local `goldilocks_bzero(scalar1x, sizeof(scalar1x))` calls in `src/goldilocks.c` clear the full `SCALAR_LIMBS` struct (56+ bytes) rather than a pointer width [GRV-054031]; assumes static reading of those sibling pins without compiling or executing them.

## Unverified boundaries

- **Preserved disagreements and narrowing caveats within the shard.**
  - *32-bit `subborrowx_u28` shift semantics and line citations:* [GRV-053026] states that every `to_bytes` call supplies a boolean borrow `{0, 1}` (which depends on arithmetic right shift), and [GRV-053481] identifies the arithmetic-shift dependency and notes logical-shift borrow `241` tentatively in `where_it_broke` as a portability caveat on exotic compilers with no mainstream defect, whereas [GRV-053912] (cross-checking `MIS-001375` against `GRV-051255`) establishes the exact `241`/`242` cascading borrow failure in its two-rule model and narrows `GRV-051255`'s unconditional canonicalization claim (canonical on `305/305` tight cases under arithmetic shift vs `1/305` under logical shift), contrasting with 64-bit [GRV-053514] which stays canonical under both shift modes on two's-complement wrapping casts. Member line citations also differ by one line (`L92-101`/`L97` in [GRV-053481] vs `L91-100`/`L96` in [GRV-053912]; `L36-38` in [GRV-053026] vs `L37-39` in [GRV-053912] for the two's-complement guard).
  - *32-bit `carry_mul` out-of-contract wrap threshold:* [GRV-053192] bisects a monotone interval bound to report maximum safe uniform limb `0x306123cb` and first `uint64_t` overflow in `x454` at `0x306123cc`, whereas [GRV-053242] reports an equal-limb probe wrapping at approximately `0x306123cd` (1-ULP difference in the reported values; both agree `0x30000000` is safe with ~0.79% slack).
  - *Internal member discrepancies and arithmetic errors:* [GRV-053601] mistakenly refers to `p448_solinas_32.c` `L2364-2379` as inside `fiat_p448_carry` and describes the `arg3` mask uniformly as `0xfffffff`, whereas [GRV-053305] and [GRV-053350] accurately place those 16 `fiat_p448_addcarryx_u28` calls inside `fiat_p448_to_bytes` and note the limb-8 mask `0xffffffe` at `L2372`. [GRV-053630] states an exclusive tight bound (`< 2^56`) in its body while hedging `"Fiat tight likely 0..2^56-1"` in `where_it_broke` (the same exclusive reading [GRV-054074] corrects in `GRV-051388`) and commits arithmetic errors in bounding the biased addition as `(2B - 2) + (B - 1?) < 2^57` (false since `3B - 3 > 2B`; the inclusive `sub` maximum is `3B - 2` per [GRV-053927]) and claiming `constant + arg1 >= 2B - 2` universally (overlooking limb 4's `2B - 4` bias), although its non-underflow conclusion survives because `2B - 4 - B = B - 4 > 0`. In [GRV-053581], `where_it_broke` supports `arg1 >= 2` reaching `out2 = 2` while `reusable_parts` summarizes `arg1 >= ~3`. In [GRV-053757], `where_it_broke` accurately gives `3B - 4` at limb 8 and `3B - 2` on the other 15 limbs, whereas its body and `reusable_parts` overgeneralize `[B - 4, 3B - 4]` to every limb (both remain within loose `3B`). In [GRV-053699], the illustrative out-of-contract `to_bytes` example reports borrow `2` for loose limb `3*2^56`, whereas this digest's own derivation using [GRV-053514]'s `subborrowx_u56` semantics (`x1 = 3B - (B - 1) = 2B + 1`, `x2 = 2`, `out2 = (uint8_t)(0 - x2)`) yields `out2 = 254` (still violating `{0, 1}`). In [GRV-054093], `where_it_broke` summarizes `26–30` identity branches at `-Os` and `86–89` identity spill/reload lines, whereas its table records `25` identity branches on bare `thumbv6m` at `-Os` (`26` on `armv6m`) and `87`/`89` spill+reload annotations. In [GRV-053672], the notes describe ~194 scalar declarations in 64-bit `fiat_p448_to_bytes` while its prompt names `x1..x129` (and [GRV-053514] places the first `subborrowx_u56` call at `L1039`, leaving only 129 intervening lines after `L909`). In [GRV-054081], `where_it_broke` describes `fiat_p448_opp` as eight subtractions while citing both 64-bit and 32-bit biases, whereas [GRV-053757] documents 16 limbs for 32-bit `opp`. In [GRV-053242], both `where_it_broke` and the body write `0x40000000000000` (14 hex digits) for the `4 * 2^56` headroom below `2^64 - 1`, omitting one trailing hex zero (`4 * 2^56 = 0x400000000000000` is the distance to `2^64`, while `2^64 - 1 - 0xfc00000000000000 = 0x3ffffffffffffff`). In [GRV-053637], `where_it_broke` describes `x265..x279` collectively as `uint64_t` sums, whereas [GRV-053170] identifies `x268..x272` within that range as 128-bit accumulators exceeding `2^64 - 1`.
  - *Narrowed earlier claims:* [GRV-053173] confirms four chained uncarried 32-bit subtractions wrap `carry_square` limb doublings (outside the tight-input contract of `GRV-050837`), and [GRV-053570] establishes that loose-valid zero `p` is a fixed point of 32-bit `carry_square` (narrowing `GRV-051232` to the literal-zero and canonical inputs it checked).
- **Pre-barrier normalization, compiler diversity, and non-mainstream C targets.** Even with the inline-asm value barrier active, [GRV-054093] observes one pre-barrier conditional branch (`beq`) on `x1 = (!(!arg1))` and 54–58 spill+reload annotations (`27–29` spilled stack slots) on ARMv6-M/Thumb-1 under Apple Clang 21 at `-O1..-Os`; for the `selectznz` codegen matrix, GCC, other Clang versions, MSVC, and RISC-V (`RV32`, noted unavailable in [GRV-054093]) were not built (only [GRV-053912] ran a separate 4-line GCC 14.2 shift probe), and `-fstack-usage` frame sizes ([GRV-053672]) plus actual `fiat_p448_carry` / `uint128` machine-code emission ([GRV-054023], [GRV-053116]) were not compiled or measured. [GRV-053705]'s promotion trace assumes standard 8-bit `signed char` (`-128..127`) and does not analyze non-standard wide-char C implementations (note the pinned files themselves also require `<stdint.h>` exact-width 8-bit types).
- **Static and clean-room model boundary.** None of the 40 records compiled or ran the pinned upstream `p448_solinas_{32,64}.c` sources directly, audited the upstream Rocq/Coq synthesis proofs, or collected hardware cycle-level timing measurements; empirical checks used contributor-written Python/Node transcriptions or small clean-room C/C++ harnesses.
- **Unverified downstream integration and open follow-up questions.** Because pathname listings of the pinned `fiat-crypto` tree show no `decaf` or `wrapper` paths ([GRV-053985]), pinned-file inspection shows no `selectznz` callers ([GRV-053699]), recursive C/C++ searches show no callers of `fiat_p448_opp` or `fiat_p448_selectznz` ([GRV-054081]), and raw typedefs cannot be separated by the tested C/C++ checks ([GRV-053977], which shows distinct wrapper structs enforce separation), future leases still need to verify: (1) automated bound checking of 32-bit `fiat_p448_add`/`sub`/`opp` outputs against `0x30000000` (noting [GRV-053757]'s `where_it_broke` already bounds 32-bit `sub`/`opp` at `<= 3B - 2` analytically, modulo its internal `3B - 4` overgeneralization noted above) and whether any downstream `schnorr448` / `decaf448.zig` caller exceeds `0x30000000` given the 0.79% `carry_mul` margin ([GRV-053192]); (2) whether any downstream copy or fork exposes or calls `fiat_p448_addcarryx_u28` with unmasked loose limbs, and whether generated `addcarryx` helpers should add defensive masks or debug assertions ([GRV-053601]); (3) whether per-function docblocks such as `fiat_p448_to_bytes` should repeat or explicitly reference typedef `Input Bounds`, and whether formal or downstream differential tests explicitly exercise exact inclusive tight endpoints `2^56` and `2^28` through `to_bytes` ([GRV-053783]); (4) whether every exported `schnorr448` C ABI function taking a signature or scalar byte string rejects `s >= l` via `fromBytesCanonical` rather than reducing modulo `l` ([GRV-053928]); and (5) whether remaining `libgoldilocks` `scalar.c` locals such as `precmp` wipe with full `sizeof(scalar_p)` ([GRV-054031]).
