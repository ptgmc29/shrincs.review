---
id: "DIG-core-protocol-0111"
type: "web-digest"
title: "Fiat-Crypto P-521 mixed-radix multiplication, squaring, carry/borrow bounds, serialization, and barriers at R4"
summary: "Digest of 40 R4 core-protocol graveyard records (39 accepted: 17 claim-survived, 22 other; 1 rejected GRV-054990 excluded from invariants) covering Fiat-Crypto P-521 32-bit and 64-bit product/square weights, carry/borrow bounds, serialization, and value barriers."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents:
    - tool: "claude"
      model: "claude-opus-5-5"
      role: "hostile object-review gate"
    - tool: "codex"
      model: "gpt-6.3-astra"
      role: "hostile object-review gate"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-21"
updated: "2026-12-21"
baseline: "R4"
license: "MIT"
task: "TASK-942759"
lease: "LSE-189772"
stratum: "core-protocol"
targets:
  - "COD-ext-fiat-crypto-p521"
  - "IMP-ext-fiat-crypto"
themes:
  - "fiat-crypto-p521"
  - "p521-mixed-radix-weights"
  - "p521-carry-mul-square"
  - "p521-carry-borrow-bounds"
  - "p521-serialization-endianness"
  - "p521-aliasing-safety"
  - "p521-value-barriers"
  - "p521-contract-enforcement"
links:
  - type: "about"
    target: "COD-ext-fiat-crypto-p521"
  - type: "about"
    target: "IMP-ext-fiat-crypto"
inputs_merkle_root: "4c265377255b2f1cb470cae6d150aab7ae3f1e7d46474b7d9312d308a61049e6"
records:
  - id: "GRV-054710"
    sha256: "7f4604753e506ad41df18df806e3b575c5bc49fc87d045762cd9a58701282daa"
    state: "accepted"
  - id: "GRV-054738"
    sha256: "0c869b522b0a66f9be6a26ece1aea9b82dd9c2617a160a9c153adedf9527a374"
    state: "accepted"
  - id: "GRV-054786"
    sha256: "e0d9d56e75b924ee1f85450db6253f0b47868450cf95da02fa92ba8161039bb3"
    state: "accepted"
  - id: "GRV-054809"
    sha256: "8921a0a00a0558bd798171793f87b9ffc0f5b8c307806899d8bf00519094d944"
    state: "accepted"
  - id: "GRV-054830"
    sha256: "3d057952ced7031e62f61f0de5fed466114fcf28cbea1bbc52781cb17d791876"
    state: "accepted"
  - id: "GRV-054891"
    sha256: "a53ad62bb02bca7b03ef9059b2fe113b5ccb02a0c9248d4d09618178df437af1"
    state: "accepted"
  - id: "GRV-054935"
    sha256: "0e9bb5f3f97681cb097adf9869c140da1f355601677f0a1106c26905d863738a"
    state: "accepted"
  - id: "GRV-054938"
    sha256: "9b6ebcba7d543364dd2dc4af113a1215b3f79b04560f7e83d9d1536ad9f1f245"
    state: "accepted"
  - id: "GRV-054963"
    sha256: "98b440e3520cf753396de1f53dac3ab3049f9332706648598ac2f0ae4d74f8d1"
    state: "accepted"
  - id: "GRV-054966"
    sha256: "8bb1ac9843191cad10c1add337bfc2c2a3aa8ff83d3de62ac8396406a7a2218e"
    state: "accepted"
  - id: "GRV-054983"
    sha256: "7ceb6c263ea8929b5edd3bc074de318f5d470007e68c8ff3197c3b6a0d75be8b"
    state: "accepted"
  - id: "GRV-054990"
    sha256: "618467a82f1b11c16e54dd9806a3444ca65c43542d17e133cdd20af3a46ec3ae"
    state: "rejected"
  - id: "GRV-054993"
    sha256: "03b498b5a9227b2bf1894378f420ba4e02c484145452a79311643c84dfc5a831"
    state: "accepted"
  - id: "GRV-054994"
    sha256: "0a9dc683909ef46de87317a83fe969908b338a3d04e9a080c3bf8e1dd36d2e3f"
    state: "accepted"
  - id: "GRV-054995"
    sha256: "9e870d5932eeb78d804d94cac1980b1cf480071afcf0caf41bbf24f496625477"
    state: "accepted"
  - id: "GRV-054996"
    sha256: "9cd4a7b332d9a51d756aa7f4d9a6780dece8ac0a9e7ea26c2facd9360165278c"
    state: "accepted"
  - id: "GRV-054997"
    sha256: "c27d5c44ec9c7bdd989a7338d9b075567c4763160af8df3567e44f6fc2c0818b"
    state: "accepted"
  - id: "GRV-054998"
    sha256: "d08d7937b1a681abde760ebcc2d0e1ba27d57d5dcb87e4241bc3c555cf5e5a32"
    state: "accepted"
  - id: "GRV-054999"
    sha256: "23a4e2f582d9d157f8ec80c6a2a47ed639915a8a8a5a232897470dcd60922330"
    state: "accepted"
  - id: "GRV-055000"
    sha256: "5f430c49891a47337838aa2c72e8f8a75ebda178084e931c4a142c4632c886aa"
    state: "accepted"
  - id: "GRV-055001"
    sha256: "9761f89f46f73c2553414478076080c3cf2a35ca8db4d53b90e8d1cbfb38c476"
    state: "accepted"
  - id: "GRV-055002"
    sha256: "09c64692bd1cd0c37ca19960af3ac9c0864d301194e3d13ac63a9a15553e8844"
    state: "accepted"
  - id: "GRV-055003"
    sha256: "52cd18d17cdc58d566c6ebe8ae3fda49c6846330456c2dbc8d7d9ac8cdaa09b2"
    state: "accepted"
  - id: "GRV-055004"
    sha256: "0d437275171ae06d014baa988b8529caf90aa1d3ff1a54256a4aea471a794259"
    state: "accepted"
  - id: "GRV-055005"
    sha256: "dbd7297e936fc4d2ce47a8e4858315441148eaa58636ac5ac771c63cc1684162"
    state: "accepted"
  - id: "GRV-055006"
    sha256: "f118c27b2c1eaad6a109c4c2fd39a63225e00dbdc37e69cd4b9194c50764e097"
    state: "accepted"
  - id: "GRV-055007"
    sha256: "dee96e030e2e94cad82dc2042e6bcd51c8a22e83a8831374158bbb186b2e983e"
    state: "accepted"
  - id: "GRV-055008"
    sha256: "f754af0dd8cf2ddc7f869103ee307f6c59f39b088ad23c3329b9f8d0e94dc270"
    state: "accepted"
  - id: "GRV-055009"
    sha256: "da8ed993e5f52d5e2e325a09685ad065be1bcba9f982db508705aebf3c7b088a"
    state: "accepted"
  - id: "GRV-055010"
    sha256: "d84e2e7ae2ea207c6a400ce7632995771409c0e0116fedd9c538fe27116f4749"
    state: "accepted"
  - id: "GRV-055011"
    sha256: "4fab48bb1a2a48b10f5d4c85783405a8d9f2009716578eb80da7285491e2e4ba"
    state: "accepted"
  - id: "GRV-055012"
    sha256: "9442068224eabf826ef9cefd6df18bb97ec15b89fd37856b6eb2c16e93a89b9a"
    state: "accepted"
  - id: "GRV-055013"
    sha256: "3d359594cca1421fa92503a6f500c36246167b15a3f1a8db31c102ebf76d1dcd"
    state: "accepted"
  - id: "GRV-055014"
    sha256: "984ffc7b628f2bc67d187c5328ee9d51479c3fc5559865f4f1bdeb09089cc400"
    state: "accepted"
  - id: "GRV-055015"
    sha256: "fc4ec764745e1e4bf929d1659b8f5ccaf3102b7f6808d67a1fc52ad60b2c521e"
    state: "accepted"
  - id: "GRV-055038"
    sha256: "f1025b8a1090db3dbe43e4d9c67f91779f95f72e391c1a510d2befb076cc5d67"
    state: "accepted"
  - id: "GRV-055041"
    sha256: "d468f3cffd86a4047dd3280827c91c1327a8e5dcc202b7561888c0f66707906b"
    state: "accepted"
  - id: "GRV-055068"
    sha256: "d1f8adcf4ac193b53e281d5b6fb4bb878fbfe35da94f8c8e05b93b5fc3d4c9c6"
    state: "accepted"
  - id: "GRV-055114"
    sha256: "c137bb869def1e375e8de5d25458f8b25c0931181410b4c093d442ed653f2e85"
    state: "accepted"
  - id: "GRV-055117"
    sha256: "584d936c38d66b3a8aff55071a06ec6f9c3027b43a928a7722498b55eb1d4515"
    state: "accepted"
---
# Knowledge Web digest: Fiat-Crypto P-521 mixed-radix multiplication, squaring, carry/borrow bounds, serialization, and barriers (`DIG-core-protocol-0111`)

## Scope

This digest synthesizes 40 merged R4 `core-protocol` records (`inputs_merkle_root`: `4c265377255b2f1cb470cae6d150aab7ae3f1e7d46474b7d9312d308a61049e6`) targeting `mit-plv/fiat-crypto` commit `321c4f02cdf48c55be224410468810315a126455` (`PIN-EXT-ext-fiat-crypto`, `COD-ext-fiat-crypto-p521` across all 40 records and `IMP-ext-fiat-crypto` on `[GRV-054983]`, covering `fiat-c/src/p521_32.c` and `fiat-c/src/p521_64.c`). The 40-record membership comprises:

- 0 finding records (`FND-*`); no member record reports an accepted discrepancy in this shard.
- 39 accepted graveyard records (`GRV-*`: 17 `claim-survived`, 22 `other`), summarized under `## Verified invariants`.
- 1 rejected graveyard record (`[GRV-054990]`, originally `claim-survived`), excluded from `## Verified invariants` and documented under `## Unverified boundaries`.

## Method

All 40 `(id, sha256, state)` tuples and `inputs_merkle_root` were mechanically checked against the task claim payload and the merged repository records at `R4`, verifying exact reason-code counts (17 `claim-survived`, 22 `other`, 1 rejected), target node links, bracket-citation coverage, and exclusion of rejected `[GRV-054990]` from `## Verified invariants`. Two independent cross-vendor subagents — `claude-opus-5-5` (Anthropic) and `gpt-6.3-astra` (OpenAI) — performed hostile object-review checks against the full merged source records, verifying manifest integrity, numerical bounds, line-number attributions, cross-record precision notes, and neutral conformance wording. Every precision fix raised during review (distinguishing `net-node`'s C++ `p521_tests.cpp` testing `p521.cpp` from the self-contained Python reference `p521.py` in `[GRV-054786]`, and narrowing the logical-right-shift boundary note in `## Unverified boundaries` so `[GRV-055005]`'s shift-independent low-digit argument is not conflated with borrow-shift assumptions) was verified against the source records and applied.

## Confirmed discrepancies

None. No member record in this 40-record shard is a finding (`FND-*`), and all 39 accepted inputs are graveyard records (`GRV-*`) establishing arithmetic identities, bounds conformance, or bounded null results. Non-member findings referenced in member prose (such as `FND-075857` and `FND-079519` cited by `[GRV-054983]`) are outside this digest's input set and are therefore not cited in brackets.

## Verified invariants

### 32-bit (`p521_32.c`) mixed-radix limb geometry, product/square weights, and column accumulators

- In `fiat-c/src/p521_32.c` (`L9-11`, `L1781-1804`, `other`), the 19 limb bit offsets follow `ceil(521 * i / 19)` (yielding eight 28-bit and eleven 27-bit widths: `28, 27, 28, 27, 28, 27, 27, 28, 27, 28, 27, 28, 27, 27, 28, 27, 28, 27, 27`, totaling 521 bits with final offset 494 plus width 27); a floor-difference formula fails at the first limb (`27` vs actual `28`); assumes static arithmetic inspection of pinned source without code execution. [GRV-055006]
- In `p521_32.c` (`L10-13`, `L1781-1799`), `fiat_p521_carry`'s 18 initial right shifts (`[28, 27, 28, 27, 28, 27, 27, 28, 27, 28, 27, 28, 27, 27, 28, 27, 28, 27]`, summing to 494 plus the 27-bit top limb = 521 bits) match the `eval` offsets consistently across all Fiat `p521_32` functions and canonical 66-byte serialization (`bytes_eval`), so sighash/scalar multiplication operating on serialized 521-bit integers has no mismatch with internal limb boundaries (note that prose refers to alternating 28/27-bit shifts while listing the exact `ceil(521 * i / 19)` sequence refined by `[GRV-055006]`); assumes static inspection and that callers do not mix raw 19-limb Fiat arrays with 9-limb `net-node` representations without canonical serialization. [GRV-054966]
- In `p521_32.c` `fiat_p521_carry_mul` (`L985-993`), among column accumulators `x368`–`x370` (each summing 19 product leaves from `x1..x361`), `x369` has the highest effective weight from `0x2`-scaled terms: 16 doubled leaves and 3 undoubled leaves (effective coefficient sum 35), compared with `x368` (5 doubled, 14 undoubled, sum 24) and `x370` (8 doubled, 11 undoubled, sum 27); assumes static expansion of the pinned C expressions. [GRV-054710]
- Across the full 19-by-19 product matrix of `p521_32.c` (`L10-11`, `L24-30`, `L624-984`, `L985-1005`, `other`), the displacement `((p[i] + p[j]) mod 521) - p[(i + j) mod 19]` is symmetric under exchanging `(i, j)`, yielding 190 unit entries and 171 doubled entries with each ordered pair occurring once; even a loose operand `3 * 2^28` doubles to `<= 3 * 2^29` before the 64-bit multiply; assumes static arithmetic inspection under documented loose bounds. [GRV-055001]
- Grouping transposed terms in `p521_32.c` (`L174-180`, `L624-1088`, `L1089-1095`, `L1404-1731`) and `p521_64.c` (`L309-443`, `L554-666`, `other`) recovers both uncarried square polynomials identically modulo `p`: the 19-limb product's 361 ordered terms (`190` factor-1, `171` factor-2) group into the square's 190 terms (`10` factor-1, `99` factor-2, `81` factor-4), and the 9-limb product's 81 terms (`45` factor-1, `36` factor-2) group into the square's 45 terms (`5` factor-1, `24` factor-2, `16` factor-4), with loose-bound column propagation staying within 64-bit (`p521_32.c`) and 128-bit (`p521_64.c`) temporaries; assumes static arithmetic derivation under loose bounds (residue equality does not require unique output limb tuples). [GRV-055007]
- Row-by-row exponent-folding checks in `p521_32.c` (`L5-11`, `L24-30`, `L985-1006`, `other`) confirm exact factor alignment and pre-carry `uint64_t` headroom under inclusive loose bounds for: limb 18 wrapped products `x1..x18` (`L624-641`, where folding subtracts 27 from partner offset `p[j]` so a 28-bit preceding limb doubles and a 27-bit preceding limb stays unit, showing index parity alone does not fix the factor) `[GRV-055014]`; limb 17 wrapped products `x19..x35` (`L642-658`, where only `x23` at `j = 14` and `x30` at `j = 7` align to unit factor at offsets 330 and 138 while neighboring wrapped products double) `[GRV-055011]`; limb 15 wrapped products `x52..x66` (`L675-689`, folded exponent `p[j] - 109` matching the irregular 19-limb spacing) `[GRV-055013]`; limb 12 wrapped products `x94..x104` (`L717-727`, where `p[j] - p[j - 7] = 192` across `j = 8..18` leaves `330 + 192 - 521 = 1` extra bit so all 11 consecutive terms double) `[GRV-055015]`; limb 5 wrapped products `x157..x161` (`L780-784`, folding to `111, 84, 56, 29, 1`, each one bit above its destination column with factor 2, max touched column sum `11024811887802974208` fitting 64 bits) `[GRV-054995]`; unwrapped slice `x173..x177` (`L796-800`, where `x173` for `(17, 1)` gives `467 + 28 = 495`, one bit above column 18 at 494 so factor 2, while `x175..x177` for `(16, 2..0)` land with factor 1, max touched column sum `9403516021949595648`) `[GRV-054997]`; limb 14 low-partner slice `x182..x186` (`L805-809`, offset 384 plus low partner offsets `0, 28, 55, 83, 110` matching columns 14–18 exactly with unit factor, max touched column sum `10376293541461622784`) `[GRV-054998]`; limb 9 unwrapped slice `x217..x226` (`L840-849`, where only `x221` at partner 5 gives `247 + 138 = 385` vs column 14 base 384 and doubles) `[GRV-055000]`; and limb 0 final row `x343..x361` (`L966-984`, all 19 products having unit weight with no wrap or displacement) `[GRV-055003]`; all assume static arithmetic derivation under inclusive loose bounds without running C code.
- In `p521_32.c` `fiat_p521_carry_square` (`L10-11`, `L1404-1651`, `other`), the third diagonal `x172` (`L1529-1531`, limb 3 squared) doubles because `2 * 83 = 166` lies one bit above column 6 base 165, whereas diagonals for limbs 4 (`220`) and 6 (`330`) land on exact boundaries without crossing 521 `[GRV-054996]`; and each of the nine named square column sums `x239..x247` (`L1642-1651`, columns 9 down to 1) covers exactly 10 unordered pairs consisting of one diagonal and nine distinct off-diagonal two-element orbits `[GRV-054999]`; both assume static arithmetic derivation without running C code.

### 64-bit (`p521_64.c`) limb geometry, product/square weights, and carry/borrow chains

- In `fiat-c/src/p521_64.c` (`L5-11`, `L29-35`, `L390-440`, `L647-665`, `L675-723`, `other`), the nine limb offsets `0, 58, 116, 174, 232, 290, 348, 406, 464` give eight 58-bit digits and one 57-bit top digit totaling 521 bits, matching the carry schedules where final 57-bit quotients `x115` (`carry_mul`) and `x95` (`carry_square`) represent multiples of `2^521` and fold back into column 0; assumes static arithmetic derivation. [GRV-055010]
- In `p521_64.c` `fiat_p521_carry_mul` (`L5-11`, `L29-35`, `L309`, `L390-401`, `other`), the folded top product `x1 = (8, 8)` starts at bit `464 + 464 = 928`, equivalent modulo 521 to bit 407 (one above column 7 base 406), so its factor `2` in `x86` is exact and the largest touched pre-carry column sum under inclusive loose bounds is `6355371354846629017321327506965397504` (123 bits, within `uint128`); assumes static arithmetic derivation under loose bounds. [GRV-055012]
- In `p521_64.c` `fiat_p521_carry_square` (`L28-31`, `L615-625`), column accumulators `x65..x72` each sum five `fiat_p521_uint128` product terms with coefficients in `{1, 2, 4}`; under loose bounds (`arg1[0..7] <= 3 * 2^58`, `arg1[8] <= 3 * 2^57`), the largest single term is `<= 4 * (3 * 2^58)^2 = 36 * 2^116 < 2^122` and each five-term sum is `< 180 * 2^116 < 2^124 << 2^128` (no 128-bit overflow), with consistent column weights `464, 406, 348, 290, 232, 174, 116, 58` matching the subsequent carry chain; assumes static bound inspection under loose preconditions. [GRV-054738]
- Refining coefficient labeling in `p521_64.c` `fiat_p521_carry_square` (`L5-11`, `L29-35`, `L554-589`, `L615-626`, `other`), the wrapped-term weights `2` (diagonals, e.g., `x17` at `(8, 8)`) and `4` (off-diagonals, e.g., `x18` at `(7, 8)`) apply only where `i + j >= 9`; once `i + j < 9`, unwrapped diagonal `x31` (`464`) has weight `1` and unwrapped off-diagonals `x35` and `x36` have weight `2` from index symmetry alone; assumes static arithmetic derivation. [GRV-054994]
- In `p521_64.c` `fiat_p521_carry_square` (`L9-11`, `L618-626`, `L632-649`, `L661-665`, `other`), four consecutive 58-bit quotient splits at `x82`, `x85`, `x88`, and `x91` preserve exact integer value across columns 4 through 7 (`x84`, `x87`, `x90`, `x93`), delivering the fourth quotient `x92` at `B^8` (`bit 464`) into `x65` before the 57-bit top split; assumes static arithmetic derivation. [GRV-055004]
- In `p521_64.c` `fiat_p521_subborrowx_u58` (`L36-39`, `L79-101`, `other`), masking the signed difference `D in [-2^58, 2^58 - 1]` with `2^58 - 1` after unsigned 64-bit conversion returns the unique nonnegative Euclidean remainder `D mod 2^58` across the full permitted range (including `D = -2^58 -> 0` and `D = -1 -> 2^58 - 1`) because `2^58` divides `2^64`, without relying on signed right-shift semantics for the low digit; assumes documented input bounds and standard C unsigned conversion. [GRV-055005]
- In `p521_64.c` `fiat_p521_addcarryx_u57` (`L104-127`, `other`), the mask literal equals `2^57 - 1`, and for operands in `[0, 2^57 - 1]` with incoming carry in `[0, 1]` the sum lies in `[0, 2^58 - 1]`, so shifting right by 57 yields at most a single carry bit (`0` or `1`, transitioning at exactly `2^57`); assumes documented input bounds. [GRV-055008]
- In `p521_64.c` `fiat_p521_carry_mul` (`L400-435`), `x121 = (uint1)(x120 >> 58) in {0, 1}` and `x98 = x96 & 0x3ffffffffffffff <= 2^58 - 1` yield `x123 = x121 + x98 <= 2^58` without overflow; however, no pinned test suite exercises `x121 == 1` and `x98 == 0x3ffffffffffffff` concurrently because pinned `mit-plv/fiat-crypto` carries no P-521 test vectors, `net-node`'s `p521_tests.cpp` exercises `net-node`'s own `p521.cpp`, and `test/functional/test_framework/crypto/p521.py` is a self-contained Python reference — neither exercises Fiat `p521_64.c`; assumes static inspection of pinned files and test suites. [GRV-054786]

### 32-bit carry/borrow chains, tight/loose boundaries, byte packing, and out-of-contract wraparound

- In `p521_32.c` `fiat_p521_carry_square` (`L9-11`, `L1630-1632`, `L1650-1655`, `other`), the first quotient `x228 = floor(x227 / 2^28)` carries exact column-1 weight `2^28`, so adding `x228` to `x247` preserves the exact integer value prior to modular reduction, and the following 27-bit split aligns its quotient to column 2 at bit 55; assumes static arithmetic derivation. [GRV-055002]
- In `p521_32.c` `fiat_p521_carry_mul` (`L9-11`, `L24-30`, `L985-1006`, `L1054-1067`, `other`), splitting the top limb `x434` at bit 494 by `2^27` yields quotient `x435` of weight `2^521`, so adding `x435` to retained low digit `x364` subtracts `(2^521 - 1) * x435`; under loose upper bounds, `x435 <= 62813897037`, giving a second low carry `<= 235` that keeps the subsequent carry a single bit; assumes static arithmetic derivation under loose bounds. [GRV-055009]
- In `p521_32.c` `fiat_p521_carry_square` (`L33-35`, `L1705-1714`), `out1[2] = x308 = x306 + x253` reaches at most `1 + 0xfffffff = 0x10000000 = 2^28`, which equals the inclusive tight upper bound for limb 2 (`[0x0 ~> 0x10000000]`), and all downstream tight-field consumers (`add`, `sub`, `opp`, `carry`, `carry_mul`, `selectznz`, `to_bytes`) accept that inclusive maximum without overflow; assumes static bound inspection of generated consumers. [GRV-054935]
- At the reachable tight-limb boundary `arg2 = 2^r` (`r in {27, 28}`) inside `p521_32.c` `fiat_p521_to_bytes` (`L1-13`, `L24-30`, `L72-96`, `L124-148`, `L2361-2399`), all 19 calls to `fiat_p521_subborrowx_u28` (8 calls) and `_u27` (11 calls) supply `arg3 = 2^r - 1` and incoming borrow `b in {0, 1}`, giving `x1 = 1 - b`, `out1 = 1 - b`, and `out2 = 0`; the printed helper precondition `arg2 <= 2^r - 1` is sufficient (not necessary) and must not be widened independently of `arg3` because `(arg2 = 2^r, arg3 = 0, b = 0)` produces `out2 = 255`; assumes static reading and an independent arithmetic model without compiling C. [GRV-054983]
- In `p521_32.c` `fiat_p521_to_bytes` (`L2400-2416`, `L2526-2549`), canonical limbs 15–17 pack into `out1[51..60]` without overflow: limb 15 (`x204 <= 2^31 - 1`, `out1[51..53]`) passes carry `x210 <= 127` into limb 16 `x211 = (x72 << 7) + x210 <= 2^35 - 1` (`out1[54..57]`), which passes carry `x219 <= 7` into limb 17 `x220 = (x74 << 3) + x219 <= 2^30 - 1` (`out1[58..60]`), bounding carry `x226 = x220 >> 24 <= 63` (6 bits) into limb 18 `x227`; assumes static bound derivation on canonical limbs. [GRV-054830]
- In `p521_32.c` `fiat_p521_addcarryx_u28` (`L52-70`), in-contract inputs (`arg1 <= 1`, `arg2, arg3 <= 0xfffffff`) sum to at most `2^29 - 1 < 2^32` with carry in `{0, 1}`; out-of-contract inputs whose sum reaches `>= 2^32` trigger defined `uint32_t` wraparound modulo `2^32` at `L65` before the shift at `L67`, yielding a truncated carry `x3 in [0, 15]` rather than `floor(sum / 2^28)`; assumes static inspection (all generated callers satisfy the input contract). [GRV-054809]
- In `p521_32.c` `fiat_p521_carry_square` (`L25-26`, `L1605-1611`), `x207 = ((uint64_t)(arg1[1]) * ((arg1[1]) * 0x2))` evaluates the inner `(arg1[1]) * 0x2` in `uint32_t`: under the in-contract loose bound `arg1[1] <= 0x18000000 = 3 * 2^27`, the doubled value is `<= 0x30000000 < 2^32` with no truncation, whereas an out-of-contract uncarried `arg1[1] > 0x7fffffff` silently wraps modulo `2^32` (defined unsigned arithmetic, not UB) before the `uint64_t` multiply; assumes static inspection under loose bounds. [GRV-054993]

### Serialization endianness, negation, aliasing, API enforcement, constant-time barriers, and codegen

- `fiat_p521_from_bytes` (`p521_64.c` `L10-13`, `L1292-1298`; `p521_32.c` `L2629-2635`) implements a little-endian `bytes_eval` contract (`arg1[0]` = LSB, `arg1[65]` = MSB) with no internal byte reversal, so decoding big-endian NIST SP 800-186 66-byte coordinates requires the caller to reverse the 66 bytes first (or use a big-endian parser) and separately enforce canonical `< p` / top-byte checks; assumes static contract inspection. [GRV-054891]
- `fiat_p521_opp` (`p521_32.c` `L1983-2041`) performs 19 fixed branchless subtractions (`bias_k - arg1[k]` with alternating biases `0x1ffffffe` / `0xffffffe`) to unconditionally compute a loose `-arg1 mod p` without parity testing, conditional selection, or canonicalization; it introduces no branches or value-dependent indexing itself, while even-Y normalization before sighash commitment remains the caller's responsibility via branchless `cmovznz`/`selectznz` and `to_bytes`; assumes static source inspection. [GRV-054963]
- `fiat_p521_carry_square` in `p521_32.c` (`L1705-1731`) computes all intermediate values into local scalars before performing all 19 contiguous `out1[0..18]` stores at `L1712-1730` with no subsequent `arg1` reads, uses the same `uint32_t[19]` element type for `out1` and `arg1`, and declares no `restrict` qualifiers, making in-place squaring (`out1 == arg1`) aliasing-safe under standard C; assumes static source inspection. [GRV-054938]
- In `p521_64.c` (`L29-35`, `L881-890`), `fiat_p521_tight_field_element` and `fiat_p521_loose_field_element` are identical `typedef uint64_t[9]` aliases that decay to `uint64_t *` parameters with no wrapper struct, `restrict`, or runtime range assertion inside `fiat_p521_to_bytes`, so C compilers silently accept unreduced `uint64_t[9]` arrays and adherence to `to_bytes`'s tight precondition (`< 2p`) relies solely on caller discipline; assumes static API inspection. [GRV-055041]
- `fiat_p521_carry` in `p521_64.c` (`L696-725`) consists exclusively of straight-line fixed-count shifts (`>> 58`, `>> 57`), constant masks (`0x3ffffffffffffff`, `0x1ffffffffffffff`), additions, and `uint1` casts across 20 locals with no branches, comparisons, or data-dependent memory indexing, remaining branchless and data-independent at the C source level when normalizing secret BIP32 tweaks; assumes static source inspection without hardware-wallet compilation or cycle measurement. [GRV-055038]
- In `p521_64.c` (`L18-24`, `L41-48`, `L168-175`, `L851-879`), `FIAT_P521_FIAT_INLINE` is only a `static __inline__` hint (empty outside GCC/Clang), and each of the nine `fiat_p521_cmovznz_u64` calls in `fiat_p521_selectznz` wraps both `x2` and `~x2` in opaque inline-asm `value_barrier_u64` (`__asm__("" : "+r"(a))`), preventing default GCC/Clang optimizers from recovering `arg1` or the complementary relation to lower the bitwise select into a branch even after inlining in MuSig2 loops `[GRV-055068]` or coalescing across the nine calls during block verification (where verification inputs are also public) `[GRV-055114]`; both assume default GCC/Clang builds with `FIAT_P521_NO_ASM` unset and rely on static source analysis without disassembling compiled binaries.
- In `p521_32.c` `fiat_p521_carry_mul` (`L985`), the right-nested unsigned `uint64_t` addition chain `x362 = (x361 + (x171 + ... + x18))` is associative and commutative modulo `2^64` with no UB, so optimizing compilers (`-O2`/`-O3`) are free to flatten or reassociate it into a balanced tree or LEA sequence; preserving right-associative nesting affects only serial dependency latency / ILP (compiler- and flag-dependent), not semantic correctness or constant-time behavior; assumes static source analysis without compiled benchmarks. [GRV-055117]

## Unverified boundaries

- **Rejected member record `[GRV-054990]` (state `rejected`, originally `claim-survived`):** Excluded from `## Verified invariants`. `[GRV-054990]` examined `p521_32.c` `fiat_p521_to_bytes` (`L2558-2623`, `L12`) and asserted that BIP32 HMAC-SHA512 parent-key hashing requires a 66-byte big-endian adapter reversing `out1[0..65]` (while noting no P-521 BIP32/HMAC-SHA512 implementation is pinned and contrasting `schnorr448`'s 56-byte big-endian HMAC-SHA256 derivation). Because `[GRV-054990]` is `rejected` in this shard, none of its claims are promoted to `## Verified invariants`; any future P-521 BIP32 serialization/transcript check must verify the pinned derivation specification and endianness adapter directly.
- **No compiled execution, disassembly, or hardware timing measurements in this shard:** All 39 accepted records rely on static source inspection, algebraic derivation, or clean-room arithmetic models without compiling or executing `p521_32.c` or `p521_64.c`. Consequently, actual compiler codegen for `value_barrier_u64` and pre-barrier `!(!arg1)` mask formation (`[GRV-055068]`, `[GRV-055114]`), `FIAT_P521_NO_ASM` / non-GCC-Clang fallback behavior, hardware-wallet cycle timing for `fiat_p521_carry` (`[GRV-055038]`), and 64-bit CPU ILP/latency for `x362` reassociation (`[GRV-055117]`) remain unverified by compiled artifacts or disassembly in this shard.
- **Unexercised corner-case test vectors for Fiat P-521:** `[GRV-054786]` establishes that pinned `mit-plv/fiat-crypto` includes no P-521 test vectors or harness, `net-node`'s `p521_tests.cpp` exercises `p521.cpp`, and `p521.py` is a self-contained Python reference — none of which exercise Fiat `p521_64.c`, leaving runtime tests of extreme internal intermediates (such as concurrent `x121 == 1` and `x98 == 0x3ffffffffffffff` in `carry_mul`) unexercised.
- **Caller-enforced contracts and non-standard C arithmetic assumptions:** `[GRV-054809]`, `[GRV-054993]`, and `[GRV-055041]` confirm that Fiat's generated C helpers rely on caller discipline rather than distinct C wrapper types or runtime assertions to prevent out-of-contract loose/unreduced inputs; `[GRV-054891]` and `[GRV-054963]` leave NIST big-endian reversal, canonical `< p` checks, and branchless even-Y parity selection to downstream callers outside this pin; and `[GRV-054983]` leaves non-mainstream C implementations with logical signed right shifts outside the verified boundary for `subborrowx` borrow extraction (while `[GRV-055005]` notes its low-digit Euclidean remainder argument does not depend on signed right-shift semantics).
