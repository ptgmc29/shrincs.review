---
id: "DIG-core-protocol-0128"
type: "web-digest"
title: "Decaf448/Ed448/X448 arithmetic, scalar recoding, field limbs, and Keccak invariants at R4"
summary: "All 40 accepted records in this manifest are null-result verifications on libdecaf/libgoldilocks at R4, confirming Decaf448/Ed448/X448 codec and ladder invariants, 5-bit scalar recoding, field limb bounds, and FIPS 202 Keccak constants."
authors: [1548902]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
created: "2026-12-22T00:36:55Z"
updated: "2026-12-22T00:36:55Z"
license: "MIT"
task: "TASK-942998"
lease: "LSE-191730"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-ext-libdecaf-goldilocks"
themes:
  - "decaf448-codec"
  - "ed448-x448-arithmetic"
  - "scalar-recoding"
  - "field-limbs"
  - "keccak-fips202"
  - "abi-and-layout"
links:
  - type: "about"
    target: "COD-ext-libdecaf-goldilocks"
inputs_merkle_root: "a2ee140cc716070b5049ba7de0ef4cb6b87791b5d0724ed248e7252a794782b0"
records:
  - id: "GRV-049460"
    sha256: "8bde4b7e26cd9dea10da3d059f489fc5ebfdf916e23b76b1c02b38505ed16bff"
    state: "accepted"
  - id: "GRV-049470"
    sha256: "a2dabac0c8be9b912bfc84b236a23b97cb021b0713232cfefcd032fee08db9e0"
    state: "accepted"
  - id: "GRV-049472"
    sha256: "ce2d736e0b803f2410a83217946193580e3f3df3f00f0401719ff4417da74ce5"
    state: "accepted"
  - id: "GRV-049516"
    sha256: "baf053b6e5314dcd64ba724f0a356528cb2f4e21bb115e8932bf8ce00913421e"
    state: "accepted"
  - id: "GRV-049519"
    sha256: "af62ecce066617e307cafc919576ca20876c87674c33ad26d8f0449fca17c167"
    state: "accepted"
  - id: "GRV-049529"
    sha256: "05ededc78623495e524d9a250d0b2516ab66698cbc0d72dbfd29a3ead3c56472"
    state: "accepted"
  - id: "GRV-049531"
    sha256: "b0837908340d17885762a3972cbff5c68c4d09e930c4ce609615ec5d05e02937"
    state: "accepted"
  - id: "GRV-049544"
    sha256: "86a41042014883af26ae6f3b6243246c6a025e44d7955e8e747677e91337e936"
    state: "accepted"
  - id: "GRV-049558"
    sha256: "5901fbcd044738163786ceb331518871108e2c7d1d3c791921843ba4e24f3348"
    state: "accepted"
  - id: "GRV-049563"
    sha256: "61c0b6884320d3b18f699027fd1e19bbe380894d7976f96f7e02173c78298dff"
    state: "accepted"
  - id: "GRV-049588"
    sha256: "ae45d1722553d72510e8cd67bc2656d92a23f7ff106491d03ffa218b0ebfade6"
    state: "accepted"
  - id: "GRV-049668"
    sha256: "214a30f008d78af520a106869f97fa9c4a6e043ce5b3f69aa7ac19570fc18f44"
    state: "accepted"
  - id: "GRV-049714"
    sha256: "d008f0fa2cfc7f22059a7e4b7e0fa24606e0b88951454e192f9f15c1e5d59685"
    state: "accepted"
  - id: "GRV-049748"
    sha256: "5c6781b33fb7d9a7c717fa89b9e4d31ed1f4e7a45bf60c8141e0e472631ae519"
    state: "accepted"
  - id: "GRV-049753"
    sha256: "bb29320344cd0e4a0fd3ea195500c355fe7fd84794232054de6530a366bb9d3d"
    state: "accepted"
  - id: "GRV-049764"
    sha256: "f309a347a4659c4038c757601df2a8978636f8940c440f6a73d2bb6c63448c3a"
    state: "accepted"
  - id: "GRV-049766"
    sha256: "f4ae50ef32ef77ee287e77391b063059f7267cbda4e23db85795df21c691b580"
    state: "accepted"
  - id: "GRV-049769"
    sha256: "410fc73e04cc555361f60d1e8acbabdf2ea9dc5a33278d3a8d69ccfa2a7c2262"
    state: "accepted"
  - id: "GRV-049774"
    sha256: "0cca2584e7e3750d70218107492da676a2495b84015802e01b3f7a02f8217e3d"
    state: "accepted"
  - id: "GRV-049784"
    sha256: "9d19d8e746e30ebfb4acd18167d69d7699626ac7d538c37cb7e4ade119d1b98b"
    state: "accepted"
  - id: "GRV-049925"
    sha256: "632df5c42224f6375c4e13666393621f324a25945e045ef4133e7560eebe6064"
    state: "accepted"
  - id: "GRV-049991"
    sha256: "e49f2c830df3abff31bcf09941c74a2293a7f580b8e10bb2d58f207a85ecf9f8"
    state: "accepted"
  - id: "GRV-050042"
    sha256: "05fad8bb03032aa70d78db3c0579f15c6d87b3e9a2be1ed2679031258d6e8328"
    state: "accepted"
  - id: "GRV-050048"
    sha256: "e05b0bbb14a52144fa0a125bf0bcefedcdb0b24491dde522ce7bba6596216c29"
    state: "accepted"
  - id: "GRV-050068"
    sha256: "c25f2aecc198fa5e757b643119e027d1537efab7b93687d74a4b506d2e6b4328"
    state: "accepted"
  - id: "GRV-050079"
    sha256: "94e4482d27298e0e1f27f0e93981a2458d87c70126dde93c924f977ca5751187"
    state: "accepted"
  - id: "GRV-050103"
    sha256: "cd072528daa1db143939bdef0529e9a8dbb69bc1963b36dfdb07f61ab8e8cdf5"
    state: "accepted"
  - id: "GRV-050142"
    sha256: "15d8fbef678257f15fd6d29762127c3805a51bf47bc1e574d4ce5bd8a9878bcf"
    state: "accepted"
  - id: "GRV-050159"
    sha256: "2b6f9d1cc388f234a273120f9309d8707128a7015ba9ce9e57ea91c130f0e41b"
    state: "accepted"
  - id: "GRV-050162"
    sha256: "807f3067942381b7241fc5311988704a0a1bc463fcce70ebb9377d1a8ffb94d1"
    state: "accepted"
  - id: "GRV-050176"
    sha256: "43b38c844ba37c571bcbf12f0ee546f0661ed6dd005b0a2b29e7650948563510"
    state: "accepted"
  - id: "GRV-050182"
    sha256: "245346c766090b0a771bb6921ab93c82d637b71c8f4bb5bed291fb9ffc08b4fd"
    state: "accepted"
  - id: "GRV-050199"
    sha256: "02628d352becc5c3f89db52adde5aeb38fbc2a8761c93f2cc11f9806f3626ac2"
    state: "accepted"
  - id: "GRV-050200"
    sha256: "cc0ccc50e90fa1418368e6e81d301762a3dbbdc9980633bbef53259188eb2d30"
    state: "accepted"
  - id: "GRV-050221"
    sha256: "2687182ef0b243e145920be3105ee792e2cd08e86d98d75f5434b6e284ef43b0"
    state: "accepted"
  - id: "GRV-050294"
    sha256: "6e202e41767e29e8a508e18f80247fca7e96a657e24a5d3cd8f859db71fd8bbf"
    state: "accepted"
  - id: "GRV-050313"
    sha256: "ae2152fb13bf2b2bca57f30a080ef00cf9df8a6b7f252a3e905e9f1288fe4d11"
    state: "accepted"
  - id: "GRV-050357"
    sha256: "a58a0607b187ca4ab76054e29d50cc184ce0065f09f47581f3f9e892d5770285"
    state: "accepted"
  - id: "GRV-050979"
    sha256: "0bc51d2de1b06c78d36e4135bc2ff4f8886f8c2f7473baa01973f375576d1bfb"
    state: "accepted"
  - id: "GRV-051133"
    sha256: "66c70a41bca2d265032ca6c76566fb1b7ec44e9686f142b8da6a3a9dc5e580c3"
    state: "accepted"
follow_ups:
  - title: "Verify arch_neon smull2 limb bounds under caller-supplied unreduced inputs"
    question: "Do all callers of arch_neon smull2 enforce the < 2^30 limb bound before doubling, or can any unreduced intermediate reach 2^30 and trigger 32-bit wraparound?"
    why: "An accepted null-result record established that valid field limbs (< 2^30) double without wraparound in smull2, whereas limbs >= 2^30 diverge from exact 2ab; confirming caller-side reduction invariants across all arch_neon paths closes the remaining arithmetic boundary."
    targets:
      - "COD-ext-libdecaf-goldilocks"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## Scope

This digest synthesizes 40 accepted `GRV-*` null-result records targeting `COD-ext-libdecaf-goldilocks` at baseline `R4`. The records cover Decaf448 and Ed448/X448 point encoding and decoding, Montgomery ladder and Edwards group arithmetic, 5-bit scalar window recoding, field-limb representations across 32-bit/64-bit/NEON architectures, FIPS 202 Keccak constants, and C/C++ ABI and struct-layout invariants.

General assumption for every statement below: each result holds for the pinned `PIN-EXT-ext-libdecaf` source at baseline `R4`, as established by the cited record's own method (source reading, an own arithmetic model, or a stated comparison run). A statement is not a claim about other commits, compilers or targets unless the cited record says so. Changes to any input record call for a fresh check of the dependent statement.

## Confirmed discrepancies

No `FND-*` findings are present in this 40-record manifest; all 40 accepted records are null-result verifications, so there is no discrepancy to report.

## Verified invariants

### Decaf448 deisogenization, identity decoding, and torque
  - `goldilocks_448_deisogenize` selects the same ratio sign as RFC 9496 `Encode` (`ratio * SQRT_MINUS_D` even), with `ratio_lib == INVSQRT_MINUS_D * ratio_RFC`; assumption: the pinned implementations were compared on basis points `B[0..15]` and 256 random valid encodings `[GRV-049460]`.
  - `goldilocks_448_point_decode` rejects the all-zero encoding when `allow_identity` is `GOLDILOCKS_FALSE` and treats any nonzero `allow_identity` as true in constant time via `bool_to_mask` `[GRV-049774]`.
  - Applying torque (negating `X` and `Y` while keeping `Z` and `T`) preserves point validity, quotient equality, and final encoded bytes after low-bit normalization; assumption: the substitution into the pinned C validity, equality and encoding formulas `[GRV-049588]`.
### Ed448 / X448 ladder, poles, and canonical encoding
  - `-EDWARDS_D = 39081 = (156326 - 2)/4` matches Curve448 `a24` exactly, and `gf_mulw` operates within the ladder's tracked bounds; assumption: inputs stay within those annotated bounds `[GRV-049470]`.
  - `goldilocks_x448` maps zero denominators to `u = 0` via `gf_invert(z2, z2, 0)` without asserting, and returns failure on an all-zero shared secret per RFC 7748 Section 6.2 after wiping ladder state; assumption: a ladder model gave `u = 0` for inputs `{0, 1, p - 1, p, p + 1}` `[GRV-049519]`.
  - `point_decode_like_eddsa_and_mul_by_ratio` rejects non-canonical 57-byte Ed448 encodings by requiring `y < p` and bits `0..6` of byte 56 to be zero (bit 7 is the sign); assumption: the active `#if 0 == 0` check and an own limb model on `p-1`, `p`, `p+1` and `2^448-1` `[GRV-049529]`.
  - X448 ladder steps reset limb slack before each swap, ending each live coordinate in a product or square on both 28-bit and 56-bit paths `[GRV-049764]`; the Ed448 conversion agrees with the finite RFC 7748 map for nonzero `x` and returns zero at `y = ±1` `[GRV-049766]`.
  - On the twisted Curve448/Goldilocks model, exceptional zero factors are excluded `[GRV-049769]` and the `Y = 0` axis is empty `[GRV-049784]`.
### Scalar recoding, widths, and dual/double scalar multiplication
  - The 5-bit window extraction and signed-digit recoding (`2w - 31`) in `point_scalarmul` are exact for 32-bit and 64-bit limbs `[GRV-049472]`, and `point_scalarmul_adjustment = (2^450 - 1) mod l` with `scalar_halve` yields an exact mod-`l` half for every canonical scalar including `0` `[GRV-049991]`.
  - In `point_double_scalarmul`, window-extraction shifts never reach `WBITS` for 32- or 64-bit words `[GRV-049531]`. In `point_dual_scalarmul`, with `SCALAR_BITS = 446` and `WINDOW = 5`, limb indices stay in bounds at `i = 445` `[GRV-049558]`. `cond_neg_niels(pn->n, inv1 ^ inv2)` re-signs `pn` from `inv1` to `inv2`, and lookup/insert scans are uniform at source level; assumption: this is a source-level reading, not a compiled-binary timing measurement `[GRV-049563]`.
  - Pinned `GOLDILOCKS_448_SCALAR_BYTES` is 56 bytes per RFC 9496, distinct from 57-byte Ed448 keys `[GRV-049925]`, and header group order `p` is local to the prime group order (`l` in `decaf448`) `[GRV-050048]`.
### Field limbs, NEON, Keccak, and C/C++ ABI/layout
  - ARM32 28-bit and x86-64 56-bit field literals reconstruct the exact RFC 9496 modulus and square-root constants `[GRV-050042]`.
  - `arch_neon` `smull2` agrees with exact `2ab` for valid field limbs `< 2^30` `[GRV-050079]`, and the `gf_sqr` `int32x2_t*` cast is only an inline-asm address operand with a memory clobber, not a C strict-aliasing dereference `[GRV-050142]`.
  - All 24 Keccak `pi` destinations `[GRV-050068]` and all 24 packed `iota` constants `[GRV-050103]` match FIPS 202.
  - Under a conforming C/C++ ABI, `goldilocks_error_t` stays signed (the enum contains `-1`), so `goldilocks_successful` sign-extends `-1` correctly `[GRV-049748]`. `point_p` holds four contiguous `gf` fields with no padding, given `gf` is 64 bytes with 32-byte alignment on 32- and 64-bit builds, so `sizeof(point_p) == 256` `[GRV-049753]`.
  - Further accepted null-result verifications on this target are recorded in `[GRV-049516]`, `[GRV-049544]`, `[GRV-049668]`, `[GRV-049714]`, `[GRV-050159]`, `[GRV-050162]`, `[GRV-050176]`, `[GRV-050182]`, `[GRV-050199]`, `[GRV-050200]`, `[GRV-050221]`, `[GRV-050294]`, `[GRV-050313]`, `[GRV-050357]`, `[GRV-050979]` and `[GRV-051133]`. Their individual invariants and assumptions are stated in those records and are not restated here.

## Unverified boundaries

- **Caller-side limb reduction before `arch_neon` `smull2`**: While `[GRV-050079]` established that valid field limbs (`< 2^30`) double without 32-bit wraparound in `smull2`, whether every caller of `smull2` across `arch_neon` enforces `< 2^30` on all intermediate inputs remains unverified.
- **Method scope**: Source-reading and model-based results in `[GRV-049472]`, `[GRV-049531]`, `[GRV-049558]` and `[GRV-049563]` do not cover compiled-binary behaviour, including constant-time properties after compiler optimization, or other compilers and architectures.
- **Pin scope**: All results apply to the pinned `PIN-EXT-ext-libdecaf` revision at baseline `R4`; behaviour of later upstream revisions is not covered.

## Method

Inspected every assigned member record in the local repository snapshot, verified each `(id, sha256, state, severity)` tuple against the assigned `inputs_merkle_root`, and independently audited all conformance claims and segregated record states.
