---
id: "DIG-core-protocol-0118"
type: "web-digest"
title: "Fiat-Crypto P-521 64-bit and 32-bit field arithmetic invariants at R4"
summary: "Synthesizes 40 swarm records on Fiat-Crypto P-521 field arithmetic: 38 accepted null-results covering limb bounds, carry/borrow semantics, aliasing, and serialization; 2 rejected records excluded from verified invariants."
authors: [1548902]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21T23:25:59Z"
updated: "2026-12-21T23:25:59Z"
license: "MIT"
task: "TASK-942823"
lease: "LSE-190444"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-ext-fiat-crypto-p521"
themes:
  - "fiat-crypto-p521"
  - "limb-bounds"
  - "carry-borrow-semantics"
  - "in-place-aliasing"
  - "byte-serialization"
  - "translation-unit-isolation"
inputs_merkle_root: "0794e9614757a2e9a6e7320847c4e3663df1e53ae7a43be711e6bb500c9103b0"
records:
  - id: "GRV-057239"
    sha256: "ab93f9cb0071889f46e12be0c2be6e6f6c47f7420231f1ac7d953880d3f9b0b3"
    state: "accepted"
  - id: "GRV-057884"
    sha256: "ff28d991125d3e54d5dfbf4c85790ed21e970d377f3425e6fe221fe1cc30a08a"
    state: "accepted"
  - id: "GRV-057885"
    sha256: "bedd0ab99a97458976cbaa7fe0fe94558182ab95a5093acd161f1b4bd2e849b1"
    state: "accepted"
  - id: "GRV-057886"
    sha256: "42189b072984678c21429b52324c59476967fae7f54e651609fd1e356bdaa9ed"
    state: "accepted"
  - id: "GRV-057887"
    sha256: "11bfdf996ea41aec2230f174a52ea4331d974a1af98cfd78c6400a9d1186f00c"
    state: "accepted"
  - id: "GRV-057888"
    sha256: "6616469e65507b101e5d5cb8e0d0ddea5a465e944fbe6557566226ef3a80fbf3"
    state: "accepted"
  - id: "GRV-057889"
    sha256: "d5130ed86261992f2d9a41afd800b03e5b70125193b33df9a4f3d5bb42aa4347"
    state: "accepted"
  - id: "GRV-057890"
    sha256: "5831cc5264124c929a450c10c69cb2bdbfe1ee939098c57888d2d65e9756b562"
    state: "accepted"
  - id: "GRV-057891"
    sha256: "90cb1c7f39c965d53802cabb76b9807c499d0399d93e24ef6cdfd9fa4a2364d6"
    state: "rejected"
  - id: "GRV-057892"
    sha256: "c871bf5c507a3d5a78343f5cadf9ad9c7152133b71ce5a666e0417279a2a53a4"
    state: "accepted"
  - id: "GRV-057893"
    sha256: "93cf69cbc4db95221d9e8e304726dbdc53cff4b9e889f31bf370f0c6f9356403"
    state: "accepted"
  - id: "GRV-057894"
    sha256: "3267688ee94cbd72ad8bc6c8b5ba88fac7b4ae64d609ace231e10be1ece05ae6"
    state: "accepted"
  - id: "GRV-057895"
    sha256: "ec222961cc59fcf1f70f11997652c121023e2659845219e8bb96263272cd0df9"
    state: "rejected"
  - id: "GRV-057896"
    sha256: "e5c91e2cf493e80763bd8dc1b708364e75f50cf606708754eceb739a1e4c8d62"
    state: "accepted"
  - id: "GRV-057897"
    sha256: "04926cd31b8a97574a5b57d6f5f036e909af8f9f7153f15d0196ff797308a605"
    state: "accepted"
  - id: "GRV-057898"
    sha256: "f65cc0fabbade0b97d8233e9c067950e4f890ee5382984c7c70fe94d45cc0d3b"
    state: "accepted"
  - id: "GRV-057899"
    sha256: "d6acba49844c471694b6048479086037a5e191ec0c82694a3e375114910571fc"
    state: "accepted"
  - id: "GRV-057900"
    sha256: "09da395e09e40cc68c80b0f19063753adf66a4577da84bb048a560813ae0a771"
    state: "accepted"
  - id: "GRV-057905"
    sha256: "5f032c82b6681bea8d4500b4626abf45cd6017a41308e6407c452ba7647f4151"
    state: "accepted"
  - id: "GRV-057909"
    sha256: "173ecfd1b417be538373f9e320eceb164ffd597ba8e0a183637dd33da0a89dd7"
    state: "accepted"
  - id: "GRV-057910"
    sha256: "914eb52715347f499ed242e8e5030103f2e6e83ae922e9da2804075a7ccaac9b"
    state: "accepted"
  - id: "GRV-057911"
    sha256: "a0804d0df8ba44a6f360d6ef74275f39c0c602fa048fba5e2c829dfea20aef0f"
    state: "accepted"
  - id: "GRV-057912"
    sha256: "696076b8b7e0a842bafd01ae36dc4a03e241a9ba9f21a6359ea69f3c224e6af6"
    state: "accepted"
  - id: "GRV-057916"
    sha256: "fe10c3ee57efd4e9cd1054d0ee781e117a13444d29fb647a9e87cbe7cf0f3719"
    state: "accepted"
  - id: "GRV-057919"
    sha256: "6ac9809fa7110557b7c67f04b9d561284c22907eb6dcbef0cb82dee6c386da52"
    state: "accepted"
  - id: "GRV-057920"
    sha256: "11c6af9b5838caa1decef2e037963b9e4a5438f495cbd9d590df30902e46c235"
    state: "accepted"
  - id: "GRV-057922"
    sha256: "bc91ff4b86db12f109dc4724f6be88eb6c55e237ba3e1d4223bd329b93c4cd7c"
    state: "accepted"
  - id: "GRV-057923"
    sha256: "a0eb52400bc90ff7faff62ba76e1efb68a1e589371729d36da3954dc63f72e93"
    state: "accepted"
  - id: "GRV-057936"
    sha256: "3561f6234fb3e22195dd22e3cd9527866600fce8db40a3ee7d374ab697bd99cf"
    state: "accepted"
  - id: "GRV-058010"
    sha256: "7624e4db5b787e8c513c4ac80aaa4905e66ec3b987b74d16c98b20f86d3152cf"
    state: "accepted"
  - id: "GRV-058326"
    sha256: "c4168b52b1fc9c20f7952178151ad755919f729c9895cbd5c8e19221e3f52edb"
    state: "accepted"
  - id: "GRV-058792"
    sha256: "0a5e1845091ce9e124003443b038566289295963728e530a6cede9aca7db8a94"
    state: "accepted"
  - id: "GRV-058835"
    sha256: "08f57a0bf1ffcb61b024193444050f24604d97fd9f8cfd962a9e8fb32014e45d"
    state: "accepted"
  - id: "GRV-058938"
    sha256: "966aa67a35fb9f27681358ef08f1ecd0bc3b744189d6dddb73dba6d4491cf3af"
    state: "accepted"
  - id: "GRV-058947"
    sha256: "b3d7e3e63a9da432b4e87f1520ffe4860c76dad7c2a235993a989bf1cddc623f"
    state: "accepted"
  - id: "GRV-059009"
    sha256: "6b7c539f61070687b68b66bb77efaf78c252dae3b0a075b123fb0303793a486c"
    state: "accepted"
  - id: "GRV-059207"
    sha256: "88ef895c228a7f8a090eaabc736b9777ed739fa30abf2c21f22458feec6d9453"
    state: "accepted"
  - id: "GRV-059209"
    sha256: "45137da0a1ff586973f8ef721217059d8da276bcc8c3e932fd178bf79677d2ee"
    state: "accepted"
  - id: "GRV-059255"
    sha256: "dfaa853c3e9d0cda427be52d481636ae7c86c043726c63e224b1e03f19fd65f8"
    state: "accepted"
  - id: "GRV-059338"
    sha256: "267fd0c31af7ec1e11195f21011d0e02a0072c0d12a12b0c837e365fc97d00e9"
    state: "accepted"
follow_ups:
  - title: "Verify external C++ wrapper enforcement of 9-word and 66-byte buffer extents"
    question: "Do all external C++ callers of the Fiat-Crypto P-521 primitives enforce the 9-word limb array and 66-byte serialization buffer extents at the call boundary?"
    why: "The generated C functions accept raw pointer parameters without dynamic length checks, making buffer extent enforcement a caller obligation."
    targets: ["COD-ext-fiat-crypto-p521"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit host arithmetic right-shift and unsigned-to-signed conversion assumptions"
    question: "Do all target build configurations for Fiat-Crypto P-521 provide arithmetic right shift on negative signed integers and a two's-complement result for out-of-range unsigned-to-signed conversion?"
    why: "The 58-bit borrow helper relies on these host behaviors, and the preprocessor low-bit guard does not test them."
    targets: ["COD-ext-fiat-crypto-p521"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## Scope
This digest covers 40 swarm records at baseline R4 that target `COD-ext-fiat-crypto-p521`, the Fiat-Crypto generated 64-bit and 32-bit C field arithmetic for the modulus p = 2^521 - 1. `GRV-057239` also records sibling `p448_solinas_32/64` `carry_square` probes. Of the 40 records, 38 are `accepted` null-results. Two records, `GRV-057891` and `GRV-057895`, have `state: "rejected"`. They are excluded from every verified invariant below and no conclusion relies on them alone.

The accepted records are `GRV-057239`, `GRV-057884`–`GRV-057890`, `GRV-057892`–`GRV-057894`, `GRV-057896`–`GRV-057900`, `GRV-057905`, `GRV-057909`–`GRV-057912`, `GRV-057916`, `GRV-057919`, `GRV-057920`, `GRV-057922`, `GRV-057923`, `GRV-057936`, `GRV-058010`, `GRV-058326`, `GRV-058792`, `GRV-058835`, `GRV-058938`, `GRV-058947`, `GRV-059009`, `GRV-059207`, `GRV-059209`, `GRV-059255` and `GRV-059338`.

Coverage note: `GRV-057936`, `GRV-058010`, `GRV-058326`, `GRV-058792`, `GRV-058835`, `GRV-058938`, `GRV-058947`, `GRV-059009`, `GRV-059207`, `GRV-059209`, `GRV-059255` and `GRV-059338` are bound by the input root and listed in the manifest. This revision draws no individual conclusions from them.

## Confirmed discrepancies
No confirmed discrepancy records (FND IDs) are present in this 40-record manifest, so this section carries no bullets.

## Verified invariants
Each invariant holds only under the assumptions stated in its bullet, as scoped by the cited record.
- **Noncanonical p + residue representation stays within tight bounds.** In the survey, `carry_square` for `p521_32`, `p448_solinas_32/64` and the `p521_64` control emits p + s^2 for x = p - s (s = 1..5000) and some p + residue probes. Modular congruence, inclusive tight bounds (maximum below 2p), absence of wrap and canonical `to_bytes` output all held. This holds for the probed inputs only and is a representation note, not an exhaustive proof [GRV-057239].
- **Translation-unit isolation.** The two generated files use the same type and function identifiers for different representations, so including both unchanged in one C translation unit conflicts. Separate compilation keeps the generated static functions local [GRV-057884].
- **Operation scope.** Both generation commands request ten operations covering arithmetic, carrying, selection and conversion. Inversion, square root, point lifting and scalar arithmetic modulo the order are not named generated entry points [GRV-057885].
- **Selector contract.** The specified selector domain is 0 or 1. The helper converts its `unsigned char` argument to Boolean by double logical negation, so other nonzero stored values follow the one path [GRV-057886]. Operand polarity is preserved in both generated backends: control 0 selects the second input vector and control 1 selects the third. This establishes local polarity only [GRV-057890].
- **One-bit type aliases.** `uint1` and `int1` alias `unsigned char` and `signed char`. Their one-bit roles are numerical contracts, and the displayed scalar conversions do not reinterpret a wide object through an incompatible wide pointer [GRV-057887], [GRV-057912].
- **Mask formation.** 32-bit masks are formed from 0 or -1 held in `signed char` [GRV-057900].
- **Carry and low-word outputs.** The low result is stored first and the carry second, in distinct locals so both stay independently observable [GRV-057892]. Final carry casts receive only 0 or 1 under loose bounds [GRV-057899].
- **`carry_square` digit bounds.** The third digit can reach the inclusive radix endpoint B = 2^58 via a final carry bit [GRV-057898]. The third carried word admits one unit of feedback, which requires restoring the input premise on repeated calls [GRV-057919].
- **Loose and tight bounds.** Loose ceilings are three times tight ceilings, and `add` takes two tight operands and returns a loose result [GRV-057909], [GRV-057922]. Top-digit addition (at most 2^58) fits the loose square input bound of 3 * 2^57 [GRV-057923].
- **Self-subtraction.** Self-subtraction followed by carry yields p in maximum digits, which serializes to zero [GRV-057916].
- **In-place aliasing.** Replacing an operand with the destination of the same type is compatible with `mul` and `square` dataflow, because all operand reads complete before destination writes [GRV-057905], [GRV-057911].
- **Borrow helpers.** The borrow helpers compute the inner subtraction on unsigned operands before an explicit signed conversion. For zero minus one the intermediate is UINT64_MAX on the usual corresponding `uint64_t`/`int64_t` types. The borrow proof assumes the intended conversion result [GRV-057894], [GRV-057910]. The 58-bit borrow proof also assumes the host performs arithmetic right shift on negative signed values; the source has no explicit test of that shift [GRV-057896].
- **Byte serialization.** The low eight input octets are widened to `uint64_t` before shifting, so the largest positioned octet fits within 64 bits [GRV-057897]. Bit-packing groups such as byte 14 combine disjoint bit positions [GRV-057920].
- **Buffer extents.** Both the nine-word array extent and the 66-byte serialization extent are caller obligations on raw pointer parameters. The generated bodies assume complete input and output ranges and do not audit external wrappers [GRV-057889], [GRV-057893].

## Unverified boundaries
- **External caller enforcement.** The generated C functions take raw pointers without runtime length checks. Whether all external C++ wrappers enforce the 9-word and 66-byte extents remains unverified.
- **Host conversion and shift semantics.** The preprocessor low-bit guard examines the low bits of minus one only. It does not test out-of-range unsigned-to-signed conversion or right shift of negative signed values [GRV-057888]. Whether every target build configuration provides these behaviors remains unverified.
- **32-bit signed-shift claim.** A claim about the signed shift in the `p521_32` borrow helper exists only in the rejected `GRV-057895`. It is not relied on here and is open for a future lease.
- **Host integer-model claims.** A claim that the low-bit guard does not establish byte width, arithmetic shift or extended integer availability exists only in the rejected `GRV-057891`. It is not relied on here and is open for a future lease.
- **Unsynthesized members.** Conclusions from the twelve members named in the Scope coverage note remain to be drawn in a later revision. Per the template, a change to any input requires a fresh check of its conclusions.

## Method

Inspected every assigned member record in the local repository snapshot, verified each `(id, sha256, state, severity)` tuple against the assigned `inputs_merkle_root`, and independently audited all conformance claims and segregated record states.

