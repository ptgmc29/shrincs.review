---
id: "DIG-core-protocol-0108"
type: "web-digest"
title: "Fiat-Crypto P-521/AWS-LC arithmetic, portability, and SHRINCS FORS, FXMSS, and meta helpers at R4"
summary: "Digest of 40 R4 core-protocol graveyard records (39 accepted: 27 claim-survived, 10 other, 1 already-known, 1 wrong-assumption; 1 rejected GRV-052296 excluded from invariants) covering Fiat-Crypto P-521/AWS-LC arithmetic and SHRINCS FORS, FXMSS, WOTS meta, and mypy typing."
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
task: "TASK-942735"
lease: "LSE-189479"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-fors-pubkey-from-sig"
  - "COD-ext-fiat-crypto-p521"
  - "IMP-ext-fiat-crypto"
  - "COD-ext-aws-lc-p521-group"
  - "COD-bip-impl-meta-common"
  - "COD-bip-impl-r1-value-types"
  - "COD-bip-impl-r1-parameters"
  - "COD-bip-impl-r1-wots-tw"
  - "COD-bip-impl-fxmss-sign"
  - "COD-bip-impl-fxmss-pubkey-from-sig"
  - "SPC-fxmss"
themes:
  - "fiat-crypto-p521"
  - "p521-limb-bounds"
  - "p521-carry-chains"
  - "p521-c-portability"
  - "p521-aliasing-safety"
  - "aws-lc-p521-canonicality"
  - "fors-signature-slicing"
  - "fxmss-leaf-index-domain"
  - "wots-meta-helpers"
  - "mypy-array-typing"
links:
  - type: "about"
    target: "COD-bip-impl-fors-pubkey-from-sig"
  - type: "about"
    target: "COD-ext-fiat-crypto-p521"
  - type: "about"
    target: "IMP-ext-fiat-crypto"
  - type: "about"
    target: "COD-ext-aws-lc-p521-group"
  - type: "about"
    target: "COD-bip-impl-meta-common"
  - type: "about"
    target: "COD-bip-impl-r1-value-types"
  - type: "about"
    target: "COD-bip-impl-r1-parameters"
  - type: "about"
    target: "COD-bip-impl-r1-wots-tw"
  - type: "about"
    target: "COD-bip-impl-fxmss-sign"
  - type: "about"
    target: "COD-bip-impl-fxmss-pubkey-from-sig"
  - type: "about"
    target: "SPC-fxmss"
inputs_merkle_root: "affa9423a4e50b85d4b42f2b3271279c7d2d2b3edc108ac2513c4e74ac0fd030"
records:
  - id: "GRV-050026"
    sha256: "3b69a76597f791f3a332839a5aa5eb6fcae5ef7c5c9282ab5a86b5eb22518a83"
    state: "accepted"
  - id: "GRV-050314"
    sha256: "76201bb7b2b130d0f2b8d63f1f795e802d21b1e4e3eec6594c488c0d545fb115"
    state: "accepted"
  - id: "GRV-050532"
    sha256: "2c7d517ccb4152cca206ab1f78590bf908ffcf84dde446425644491206f09a3e"
    state: "accepted"
  - id: "GRV-050800"
    sha256: "4e61c02200b43ea88090e7d6e824bd8815c600c7a847169b0348baecd8b0a755"
    state: "accepted"
  - id: "GRV-051140"
    sha256: "b12164883ada5d430e01a869792559e9baf10c361cf8f122cebedc7f674f3003"
    state: "accepted"
  - id: "GRV-051252"
    sha256: "ac3f4b198d0876e877a1333ea05548d906b964b73c2abb939f03ef38446ff9f0"
    state: "accepted"
  - id: "GRV-051280"
    sha256: "049b9d9263b6784ec151b5bbbd315637ca8158f43c5a3b5bb51b2caabae7988a"
    state: "accepted"
  - id: "GRV-051289"
    sha256: "d92579735fd09331862b8345debeb1b6f14b725b20f75c4e6c36b380b2c8e9b5"
    state: "accepted"
  - id: "GRV-051308"
    sha256: "9a7dd4866380176411fd10cbf70165a8495d753bf12125744e62b82c4e7f3fab"
    state: "accepted"
  - id: "GRV-051333"
    sha256: "4c67e7d2f8d726e5e86efa096d9988a1b85ab3dccdea680f9dee8ac09fff3ddb"
    state: "accepted"
  - id: "GRV-051395"
    sha256: "4ea20f37847cc8cc525f0b1ea3704d89af2344e901c1b09a7c4e5416b6a10ea3"
    state: "accepted"
  - id: "GRV-051444"
    sha256: "388fb8b47d45c28601b4c461d522189e899a618d48311ee93c21253cd214b451"
    state: "accepted"
  - id: "GRV-051462"
    sha256: "28fc66a8c3e8deea1a51eaeb475783859c61d11dadff3675cf84bfe378ef2e72"
    state: "accepted"
  - id: "GRV-051545"
    sha256: "1839b3007b39ea1da95caecbbc8977823a4482be57a2e83866f8c6b59da540c9"
    state: "accepted"
  - id: "GRV-051710"
    sha256: "4bee4ff6a4d81aad88379160e5508a498f16a72c644cd3077c6aaa739fc7374c"
    state: "accepted"
  - id: "GRV-051757"
    sha256: "c63f0209021d227ccf03aa49d8f344669e296b449b7fb2e392ca246fd5b48df2"
    state: "accepted"
  - id: "GRV-051811"
    sha256: "d01af40e935ba86f038a9aceeb7ef0ae998d40c492a651ba7496f76591120798"
    state: "accepted"
  - id: "GRV-052024"
    sha256: "009d711f21a736263cba7f405f1e7c895e8f5438448df052b364febefecba523"
    state: "accepted"
  - id: "GRV-052074"
    sha256: "b02f1a4ecec185b6f8f11c8afeb2ef33703e2dce5d792193c708bb62a840f463"
    state: "accepted"
  - id: "GRV-052097"
    sha256: "657bdccbdce31d19a35cfd3cb3bfddaefea2721863c09338ad10e1b61ef8e26d"
    state: "accepted"
  - id: "GRV-052101"
    sha256: "525a24c14b700e595f77074abe00e1833b5e1558bc2ad262245b5d225acf7ad0"
    state: "accepted"
  - id: "GRV-052117"
    sha256: "84fc98db0209272319c7429725027873a1f209a89022d41fd5d2da907a51178a"
    state: "accepted"
  - id: "GRV-052134"
    sha256: "44e2fbf3b325aa29436bd9c8700877f3525c1b4a21e1145ac03571612fc57f7c"
    state: "accepted"
  - id: "GRV-052157"
    sha256: "e1e62aa2ba94ee1543236d66b72339d26f9e9abc6d8f280a78d87eacdad8c97b"
    state: "accepted"
  - id: "GRV-052200"
    sha256: "885782ea7bcdf3f725c03c921fe16a82adc9963ae829a5f95df99728db9aed99"
    state: "accepted"
  - id: "GRV-052221"
    sha256: "3f46ee28fd0efc0759a9eee4d2dc9e9afd7f7ace616875e1a1faf649a0337356"
    state: "accepted"
  - id: "GRV-052258"
    sha256: "c9092ef633f22dc73531d6192c14c2466f8a31aa969d27a36432bbf0dce0bf55"
    state: "accepted"
  - id: "GRV-052296"
    sha256: "e506a294ef7d188cb215958aad6d300b6e2342d02ef27974e0ad66d9a2dd2664"
    state: "rejected"
  - id: "GRV-052345"
    sha256: "7ef6ab28d1f6eafabfb2a59cae56f674f53347625fec96958bb278eb0c803fe6"
    state: "accepted"
  - id: "GRV-052358"
    sha256: "a5e758efecbbd7e43c2783fd929c22656fc7ca06796db27f605f070329a6d751"
    state: "accepted"
  - id: "GRV-052399"
    sha256: "5a02375ccc347e374f2b3647266e8d679090429ed5a633208ff3d494324de6ab"
    state: "accepted"
  - id: "GRV-052444"
    sha256: "d5227167e0003cd3ff4e0cb3e619d3942e9484076774254b8ddd2de87bd3e2a8"
    state: "accepted"
  - id: "GRV-052488"
    sha256: "ae56ab0a8896e203946b7004dbde476a75c88c3e296a3cabb09793136575f0bf"
    state: "accepted"
  - id: "GRV-052493"
    sha256: "e4d22b54e20f05a31e91e9d7d6c7a5dc4dad3c1aec450a4db7b0c379ce72317e"
    state: "accepted"
  - id: "GRV-052516"
    sha256: "6c85f95132ad4168a3495a4958470cb2eb4709f431167806c49b1b5f818857a5"
    state: "accepted"
  - id: "GRV-106271"
    sha256: "d76df4e3e550e5247a681b1b28838a6a43ba5ab0e1bdf23acf5d3c0f9d106cc1"
    state: "accepted"
  - id: "GRV-106274"
    sha256: "aef47033b132bdd5b317a02d558ece651d74af69908e681cf10c29de7de2c731"
    state: "accepted"
  - id: "GRV-106377"
    sha256: "b9c9783a03af9c1516149fd7c0df376b4d34525a2e80a4331e4e989aa57f4f2b"
    state: "accepted"
  - id: "GRV-106427"
    sha256: "7c316e16e08ab80a2987b8c921b5edcb516389b7d5b364999f31efea8567b8b9"
    state: "accepted"
  - id: "GRV-106449"
    sha256: "b99584e63ef942918985db35e5ffc556208df9d454c383a7080bbc640491d556"
    state: "accepted"
---
# Knowledge Web digest: Fiat-Crypto P-521/AWS-LC arithmetic, portability, and SHRINCS FORS, FXMSS, and meta helpers at R4 (`DIG-core-protocol-0108`)

## Scope

This digest synthesizes 40 merged R4 `core-protocol` records (`inputs_merkle_root`: `affa9423a4e50b85d4b42f2b3271279c7d2d2b3edc108ac2513c4e74ac0fd030`) spanning three pinned upstream surfaces: `mit-plv/fiat-crypto` commit `321c4f02cdf48c55be224410468810315a126455` (`PIN-EXT-ext-fiat-crypto`, `fiat-c/src/p521_64.c`, `fiat-c/src/p521_32.c`, and build/CI files), `aws/aws-lc` (`PIN-EXT-ext-aws-lc-p521`, `third_party/fiat/p521_64.h` and `crypto/fipsmodule/ec/p521.c`), and `SHRINCS/shrincs-bip` commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` (`PIN-R4-bip-impl`, `impl/shrincs.py`, `impl/meta/common.py`, `impl/meta/stateless_params.py`, and `tools/mypy_plugin.py`). The 40-record membership comprises:

- 0 finding records (`FND-*`); no member record reports an accepted discrepancy in this shard.
- 39 accepted graveyard records (`GRV-*`: 27 `claim-survived`, 10 `other`, 1 `already-known`, 1 `wrong-assumption`), summarized under `## Verified invariants`.
- 1 rejected graveyard record (`[GRV-052296]`, originally `claim-survived`), excluded from `## Verified invariants` and documented under `## Unverified boundaries`.

## Method

All 40 `(id, sha256, state)` tuples and `inputs_merkle_root` were mechanically verified against the claim payload and the merged repository records at `R4`, confirming exact `recordContentSha256` matches (40/40), exact reason-code counts, graph-node target existence, bracket-citation allowlists, and strict exclusion of rejected `[GRV-052296]` from `## Verified invariants`. Two independent cross-vendor subagents — `claude-opus-5-5` (Anthropic) and `gpt-6.3-astra` (OpenAI) — performed hostile object-review checks against all 40 merged source records, verifying manifest integrity, numerical bounds, line-number attributions, internal member tensions, and neutral conformance wording. Every confirmed precision fix raised during review (preserving the inclusive vs strict loose/tight bound tension between `[GRV-051462]`/`[GRV-052258]` and `[GRV-051710]`, the `{0, 2, 4, 7, 9, 11, 14, 16}` 28-bit limb positions in `[GRV-051545]` vs the even/alternating wording in `[GRV-052200]`/`[GRV-052024]`, the `p521_32.c` two's-complement guard line-number conflict between `[GRV-052399]` L37–39 and `[GRV-052493]` L32–34, scoping `[GRV-052358]`'s C++ probe to `clang++` only, qualifying `[GRV-106427]`'s 170-commit distance to `4a01ad55` (`PIN-R1-bip-impl`), distinguishing `[GRV-106377]`'s historical `mypy_plugin.py` path and per-revision annotation line numbers, scoping `[GRV-051710]`/`[GRV-052488]` typedef decay to `p521_64.c`, and attributing `shrincsnet/bitcoin-dev` non-use to `[GRV-050314]`/`[GRV-051280]`/`[GRV-051395]` rather than `[GRV-052488]`) was verified against the source records and applied.

## Confirmed discrepancies

None. No member record in this 40-record shard is a finding (`FND-*`), and all 39 accepted inputs are graveyard records (`GRV-*`) establishing specification conformance, bounded null results, or out-of-date-commit clarifications. Non-member findings referenced in member prose (such as `FND-000408`, `FND-004383`, and `FND-073499`) are outside this digest's input set and are therefore not cited in brackets.

## Verified invariants

### Fiat-Crypto P-521 64-bit (`p521_64.c`) arithmetic, bounds, serialization, and aliasing

- **Byte-65 precondition in `from_bytes` and canonical `to_bytes` output in upstream and AWS-LC:** Neither upstream `fiat-c/src/p521_64.c` nor AWS-LC's vendored `third_party/fiat/p521_64.h` validates bits 521–527 of byte 65 in `fiat_p521_from_bytes`; `arg1[65] <= 0x01` is a documented caller precondition (L1298 upstream, L1397 AWS-LC) under which all tested in-bound inputs (including `p = 2^521 - 1`, which round-trips to canonical 0, plus 200 random inputs) round-trip canonically mod `p`, whereas 195/200 random inputs with bit >= 521 set return wrong residues; `to_bytes` produced canonical output with `byte 65 <= 0x01` across 20,000 random tight limb vectors and 4 extremes with zero upstream/AWS-LC divergence, and AWS-LC's sole `from_bytes` caller (`p521_from_generic`, `p521.c` L166–174) passes only canonical `EC_FELEM` values (assuming the `EC_FELEM` canonicality established by prior records and the method table) `[GRV-050026]`.
- **`addcarryx_u58` and `addcarryx_u57` input-bound safety in `fiat_p521_to_bytes`:** Both file-private helpers are called only inside `fiat_p521_to_bytes` (`addcarryx_u58` at L1076–1083; `addcarryx_u57` only at L1084), where `arg2` is the masked output of `subborrowx_u58`/`subborrowx_u57` (`<= 2^58 - 1` or `<= 2^57 - 1`) and `arg3` is explicitly masked (`x19 & 0x3ffffffffffffff` or `0x1ffffffffffffff`), so neither helper ever receives `2^58` or `2^57`; even when `to_bytes` receives tight limbs at their inclusive maxima (`[2^58]*8 + [2^57]`), `subborrowx` hardcodes `arg3 = 2^w - 1`, keeping `x1 >> w` in `{-1, 0}` under two's-complement arithmetic right shift, and a clean-room Python check across all `3^9 = 19,683` tight boundary corners confirmed exact canonical reduction mod `2^521 - 1` `[GRV-050532]`, `[GRV-051140]`.
- **`fiat_p521_opp` bias margins and `fiat_p521_add` loose-bound handoff:** Under valid tight inputs (`arg1[0..7] <= 2^58`, `arg1[8] <= 2^57`), `fiat_p521_opp` (L808–836) subtracts limbs from the `balance` constants `0x7fffffffffffffe` (`2^59 - 2`) and `0x3fffffffffffffe` (`2^58 - 2`), guaranteeing nonnegative results (`>= 2^58 - 2` and `>= 2^57 - 2`) within loose bounds (`3*2^58`, `3*2^57`) without unsigned underflow `[GRV-051444]`. Similarly, `fiat_p521_add` (L734–769) sums two tight elements limbwise to at most `2^59` (limbs 0–7) and `2^58` (limb 8), leaving one full tight-limb of headroom below the loose input bounds required by `carry_mul`, `carry_square`, and `carry`; a clean-room Python model of `carry_mul` over 300 random `add(tight, tight)` pairs plus both `2*tight` and `3*tight` extremes gave zero mismatches and peak intermediates of `~2^121.9` and `~2^123.1 < 2^128` `[GRV-051462]`.
- **Non-canonical `p` preservation in `fiat_p521_carry`:** `fiat_p521_carry` (L675–725) normalizes limb widths modulo `p` rather than reducing `p` to `0`; feeding tight limbs representing `p = 2^521 - 1` (`0x3ffffffffffffff` for limbs 0–7, `0x1ffffffffffffff` for limb 8, which lie below the inclusive tight maxima `2^58` / `2^57` documented in `[GRV-051462]`) yields zero shifts and leaves that representation unchanged, while canonical `p -> 0` reduction occurs in `fiat_p521_to_bytes` (L1066–1084) via `subborrowx` and `cmovznz` `[GRV-052258]`.
- **Unenforced C typedef compatibility between loose and tight arrays:** Because `fiat_p521_loose_field_element` and `fiat_p521_tight_field_element` are both `typedef uint64_t[9]` (L29–35) and array parameters decay to `const uint64_t *`, passing a loose element into tight parameters such as `fiat_p521_add` compiles without diagnostic; `p521_64.c` contains no runtime range checks or P2MR `0xc2`/`0xc4` entry points, so tight/loose bounds remain documented caller preconditions (passing loose limbs into `add` stays `<= 6*2^58 < 2^63` under inclusive loose bounds per `[GRV-051462]`, or `< 6*2^58` under `[GRV-051710]`'s strict-inequality paraphrase, without `uint64_t` wrap, but can exceed loose output bounds for downstream callers) `[GRV-051710]`, `[GRV-052488]`.
- **Serialization shifts, byte-boundary alignment, disjoint byte-lane sums, and `to_bytes` in-place aliasing:** In `fiat_p521_to_bytes`, the six left shifts `<< 6`, `<< 4`, `<< 2` at L1085–1090 operate on `uint64_t` operands (`< 2^58`) with constant counts `< 64`, avoiding signed-shift UB across C89–C23 and C++98–C++23 `[GRV-051811]`; `x102` (`out1[28]`) and `x103` (`out1[29]`, low byte of 58-bit limb 4 `x28`) align cleanly at byte boundary 29 (`4 * 58 = 232` bits) with no overlap or gap `[GRV-052117]`; and `out1`-to-`arg1` in-place aliasing is safe under C11 §6.5p7 character-type aliasing (`uint8_t` as `unsigned char`, no `restrict`) because all `arg1` reads finish (L1066–1074 in `p521_64.c`, L2361–2379 in `p521_32.c`) before the first `out1` store (L1223 / L2558), assuming exact-start aliasing rather than partial offset overlap `[GRV-052345]`. In `fiat_p521_from_bytes` (L1500–1582), shifted byte lanes and inter-limb carry bytes occupy disjoint bit positions within each group, so unsigned `+` produces no intra-group carry and equals bitwise `|` `[GRV-052157]`.
- **`cmovznz_u64` selector normalization and `selectznz` bound preservation:** In `fiat_p521_cmovznz_u64` (L168–175, and identically `cmovznz_u32` in `p521_32.c` L167), `x1 = (!(!arg1))` normalizes any nonzero `uint8_t` (including `0xff`) to `1`, producing identical selection to `arg1 = 1` across all 9 `selectznz` calls (L861–869) and `to_bytes` (L1075) `[GRV-052134]`. Because `fiat_p521_selectznz` (L851–879) performs only per-limb bitwise conditional copies with no arithmetic, each `out1[i]` equals `arg2[i]` or `arg3[i]` bit-for-bit, preserving any tighter caller limb bounds even though the doc comment (L846–849) states the conservative `[0 ~> 2^64 - 1]` contract `[GRV-052516]`.

### Fiat-Crypto P-521 32-bit (`p521_32.c`) radix, carry chains, and helper semantics

- **19-limb radix partition, top-limb fold, and `arg1[6]` selective `0x2` factors:** The 19 limb offsets in `p521_32.c` L11 (`0, 28, 55, ..., 494`) define eight 28-bit and eleven 27-bit widths summing to `224 + 297 = 521`, partitioning bits `0..520` without gap or overlap `[GRV-051545]`. In `fiat_p521_carry_square`, `x300 = x299 >> 27` (L1703–1705) is limb 18's carry at weight `2^(494 + 27) = 2^521 = 1 (mod p)`, so adding it directly to limb 0 (`x229 + x300`) is exact (verified across 5,000 random column sets in a clean-room model) `[GRV-051289]`, and the extra `0x2` factors on `arg1[6] * arg1[j]` for `j in {8, 10, 12, 13, 15, 17}` (L1518–1530, total coefficient 4) occur precisely where the native or folded weight lands one bit above a limb boundary (confirmed with zero mismatches across 200 random loose inputs in a transcribed Python model) `[GRV-051308]`.
- **Two-digit carry composition and carry-propagation counts (Rocq 9.2 + Python):** For bounded 28-bit and 27-bit digit steps, exactly `2^28 = 268,435,456` ordered 28-bit pairs (`a + b = 2^28 - 1`) and `2^27 = 134,217,728` ordered 27-bit pairs change the outgoing carry when the incoming carry flips from 0 to 1, and every such pair yields a new low digit of 0 (proved in Rocq 9.2 and exhaustively checked for widths 1–9 in Python) `[GRV-052097]`. Composing a 28-bit step into a 27-bit step yields the exact Euclidean quotient and remainder modulo `2^55` in the packed digits and second carry for either incoming bit (proved in Rocq 9.2 and verified on 2,048 exhaustive `(3, 2)` cases plus 1,250 `(28, 27)` cases covering all four `(k, q)` flag pairs) `[GRV-052101]`.
- **`carry_mul` SSA assignment, inclusive `2^28` limb-2 bound, and `fiat_p521_sub` `2*p` balance vector:** In `fiat_p521_carry_mul`, all 80 carry-chain locals `x364..x443` (declared L544–623) are assigned exactly once in L987–1066 before every read, with zero source-level use-before-def UB `[GRV-052074]`; at L1066, `out1[2] = x443 = x441 + x388` can reach exactly `2^28` (`0x10000000`) when `x388 = 0xfffffff` and `x441 = 1`, which is permitted by Fiat's inclusive tight bound `[0x0 ~> 0x10000000]` for 28-bit limbs (`{0, 2, 4, 7, 9, 11, 14, 16}` per `[GRV-051545]`, though `[GRV-052200]`'s summary loosely refers to even limbs) and intentionally unmasked `[GRV-052200]`. In `fiat_p521_sub` (L1916–1974), the `balance` vector (`0x1ffffffe = 2*(2^28 - 1)` for 28-bit positions, `0xffffffe = 2*(2^27 - 1)` for 27-bit positions; `[GRV-052024]` loosely describes this schedule as alternating even/odd, whereas `[GRV-051545]` records the exact non-alternating 28-bit index set `{0, 2, 4, 7, 9, 11, 14, 16}`) equals limbwise `2*p`, keeping `C_i + arg1[i] - arg2[i]` nonnegative and below loose bounds without `uint32_t` underflow (note: `[GRV-052024]` paraphrases tight inputs with strict `< 2^28`/`< 2^27`, whereas `[GRV-052200]` notes inclusive `<= 2^28`/`<= 2^27`, under which `2*(2^w - 1) + 0 - 2^w = 2^w - 2 > 0` still remains nonnegative) `[GRV-052024]`.
- **`cmovznz_u32` ISO C conformance and aliasing vs `subborrowx` implementation-defined caveats:** In `fiat_p521_cmovznz_u32` (L163–171) and `cmovznz_u64`, `(signed char)(0x0 - x1)` is strictly `0` or `-1` and usual arithmetic conversions with `UINT32_C(0xffffffff)` (or `UINT64_C(0xffffffffffffffff)`) convert `-1` modulo `2^32` (or `2^64`) per ISO C11 §6.3.1.3p2 with zero UB `[GRV-050800]`; passing `arg2`/`arg3` by value with a single full-width `*out1 = x3` store and no post-store read prevents read-after-write or prior-value hazards when `*out1` aliases caller `arg2`/`arg3` storage `[GRV-051757]`. Conversely, in `fiat_p521_subborrowx_u28` (L91), `(int32_t)(arg2 - arg1)` is not strictly free of implementation-defined behavior across all conforming C compilers at `arg2 = 0, arg1 = 1` (unsigned `0xffffffff` -> `int32_t` per C17 §6.3.1.3p3), though mainstream two's-complement compilers yield `-1` and the `#if (-1 & 3) != 3` guard checks two's-complement representation (cited at L37–39 by `[GRV-052399]`, but at L32–34 of the same `p521_32.c` blob `7b125069` by `[GRV-052493]`) `[GRV-052399]`; in `fiat_p521_subborrowx_u27` (L144), the cast `(fiat_p521_int1)(x1 >> 27)` cannot overflow `signed char` (`[-128, 127]`) for any `int32_t` `x1` under either arithmetic (`[-16, 15]`) or logical (`[0, 31]`) shift, even if input bounds are violated (though signed `int32_t` overflow at L143 could precede it if unreachable out-of-bounds inputs were supplied) `[GRV-052493]`.

### Fiat-Crypto P-521 linkage, portability, branchless source, and scope boundaries

- **Internal linkage and node non-use of Fiat-Crypto:** Every generated function definition in `p521_64.c` and `p521_32.c` is `static` (internal linkage; `[GRV-050314]` counts 16 textual definitions per file including the conditional barrier function, while `[GRV-052221]` enumerates the 15 `static FIAT_P521_FIAT_INLINE` definitions excluding the separately guarded barrier at L40–48), preventing cross-translation-unit symbol export while disallowing inclusion of both variants in the same scope due to colliding typedef and function names; the pinned `shrincsnet/bitcoin-dev` node (`d8b78453`) builds its own 9x58-bit `src/crypto/p521.cpp` and neither imports nor calls Fiat-Crypto `[GRV-050314]`, `[GRV-051280]`, `[GRV-051395]`.
- **`__int128` requirement, fallback macros, and 32-bit companion:** In `p521_64.c` (L18–27), empty `FIAT_P521_FIAT_EXTENSION`/`FIAT_P521_FIAT_INLINE` fallbacks on non-GNU/non-Clang compilers introduce no non-standard token and drop only an optimization hint on `static` functions; `signed`/`unsigned __int128` is unconditional (307 `fiat_p521_uint128` occurrences) because `p521_64.c` is the 64-bit-limb artifact, whereas `p521_32.c` has zero `__int128` tokens as the ILP32/no-128-bit backend, and under GCC/Clang `__extension__` silences pedantic diagnostics (verified in C++ `-Wpedantic -Werror` on a clean-room typedef probe with `clang++` only, while upstream CI in `Makefile.examples` L224–225 and `.github/workflows/c.yml` L36–37 compiles both C variants under `gcc -Wpedantic -Werror` and leaves target selection to downstream integrators) `[GRV-052221]`, `[GRV-052358]`.
- **Field-only scope, 66-byte output contract, cost model, and branchless C source:** `p521_32.c` and `p521_64.c` implement field arithmetic mod `2^521 - 1` only, with no P-521 scalar-mod-`n` module or BIP32/MuSig2/Schnorr code (Bitcoin Core v32.0 uses `libsecp256k1` scalars mod secp256k1 order) `[GRV-051252]`, `[GRV-051333]`. `fiat_p521_to_bytes` unconditionally writes `out1[0..65]`, making the 66-byte buffer a C caller contract unenforceable through decayed array parameters (`uint8_t out1[66]`), with no callers in scope `[GRV-051280]`. Selecting 19-limb `p521_32.c` over 9-limb `p521_64.c` increases schoolbook partial products from 81 to 361 per multiply without altering consensus weight limits (which count signature checks rather than CPU time) `[GRV-051395]`. At the C source level, `p521_64.c` `carry_mul` (`x99..x123`, L407–431) and `opp` (L818–826) consist solely of straight-line unsigned arithmetic, constant shifts, and masks with no branches, loops, variable shifts, divisions, or data-dependent indexing `[GRV-051333]`, `[GRV-052444]`.

### SHRINCS reference implementation (`PIN-R4-bip-impl`): FORS, FXMSS, WOTS meta, and mypy typing

- **FORS signature slicing (`fors_pubkey_from_sig`):** At `PIN-R4-bip-impl` (`impl/shrincs.py` L1532–1551, blob `414ed01c`), with `SPHX_FORS_COUNT = 10` and `SPHX_FORS_HEIGHT = 13`, `fors_pubkey_from_sig` slices each tree at exact stride `16 * (13 + 1) = 224` bytes (16-byte preimage plus `13 * 16` sibling bytes), partitioning `[0..2240)` into 10 disjoint contiguous slices ending cleanly at `2240 == FORS_SIGNATURE_SIZE` `[GRV-106271]`.
- **FXMSS `leaf_index` domain agreement (`fxmss_sign` vs `shrincs_verify`):** In `impl/shrincs.py`, `shrincs_verify` (L1945–1951) decodes `leaf_index` from `ceildiv(min(leaf_depth, 64), 8) <= 8` bytes, so for `leaf_depth >= 64` every decoded value automatically satisfies `leaf_index < 2^64 <= 2^leaf_depth`; guarding `leaf_depth < FXMSS_INDEX_BITS` (64) at L1950 skips the redundant check and mirrors fixed-width verifiers (such as `src/crypto/shrincs.cpp` L364) that avoid 64-bit shift UB, while `fxmss_sign` (L1289–1297) enforces the identical `[0, 2^min(leaf_depth, 64))` domain on arbitrary-precision Python `int` inputs `[GRV-106449]`.
- **WOTS meta helpers (`common.py` and `stateless_params.py`):** In `impl/meta/common.py` (L5–18, blob `3f459567`), `num_messages_sum(w, l1, p)` returns exact `1` at both endpoints `p = 0` and `p = maxsum = l1 * (w - 1)` for all valid `l1 >= 1, w >= 1` (mirroring `p = maxsum - p = 0` when `w >= 2`; only degenerate `l1 = 0` raises `ValueError`) `[GRV-106274]`. The hardcoded `WOTS_TW_CHAIN_COUNT2`/`WOTS_TW_CHAIN_BITS` globals in `impl/meta.py` belonged to pre-pin commit `4fe68e3a` (measured as 170 commits behind `4a01ad55`, `PIN-R1-bip-impl`, which shares the exact six `impl/**` blobs of `PIN-R4-bip-impl` `aba7b302`; `impl/meta.py` was removed in `f1a86d94`); in pinned `impl/meta/stateless_params.py` (blob `6e3d4d0c`), `encode_checksum(checksum, w, count2)` (L37–43) and `wots_tw_checksum_index_avg(log_w, l1, l2)` (L46–78, called at L161) parameterize and use `w` and `l2` directly (verified by clean-room import comparing `l2 = 3` vs `l2 = 9`) `[GRV-106427]`.
- **Mypy plugin `Array[T, n]` typing (`mypy_plugin.py` / `tools/mypy_plugin.py`):** Across `4fe68e3a` and `PIN-R0-bip-impl` (`mypy_plugin.py`) as well as `PIN-R1-bip-impl` and `PIN-R4-bip-impl` (`tools/mypy_plugin.py`, same blob `bbc0751d` at all four), `ValueTypesPlugin` maps `Array[T, n]` to mutable `builtins.list[T]` (matching runtime `Annotated[list[T], LEN(n)]` at `impl/shrincs.py` L209–217 at R1/R4), so mypy would accept length-mutating list calls; however, `impl/shrincs.py` has zero `Array`-annotated parameters (only four return-type annotations: L686, L708, L831, L857 at R1/R4; L661, L682, L805, L830 at R0; L592, L613, L726, L758 at `4fe68e3a`), builds each returned list fresh, and only indexes elements in consumers, with an AST and mutation search on the R1/R4 `impl/shrincs.py` blob (`414ed01c`) finding no list-mutating method calls or `del` statements `[GRV-106377]`.

## Unverified boundaries

- **Rejected member record excluded from verified invariants:** `[GRV-052296]` (state: `rejected`, original reason: `claim-survived`) asserted that `fiat-c/src/p521_32.c` omits `fiat_p521_add` and `fiat_p521_sub` and that C's typed API rejects passing a loose result to a tight-requiring function. The missing-function claim is directly contradicted by accepted records in this shard (`[GRV-050314]` and `[GRV-052024]` confirm `p521_32.c` defines all ten shared operations including `fiat_p521_sub` at L1916–1974), while C array-typedef pointer decay is verified specifically for `p521_64.c` by `[GRV-051710]` and `[GRV-052488]`. `[GRV-052296]` is therefore excluded from `## Verified invariants`, and any future check of 32-bit `add`/`sub` chaining limits and `p521_32.c` typedef compatibility must verify the actual `p521_32.c` signatures and bounds directly.
- **Target compiler codegen, assembly, and hardware timing:** `[GRV-051333]`, `[GRV-052074]`, `[GRV-052134]`, and `[GRV-052444]` rely on static C source reading without cross-compiling, disassembling, or measuring timing on x86-64, ARM/ARM64, or RISC-V targets. Whether specific compiler versions and optimization passes preserve branchless codegen or introduce data-dependent timing or microarchitectural leakage remains unverified.
- **Unexercised runtime paths and benchmarks:** `[GRV-050026]` tested only the 64-bit Fiat C path (not `p521_32.c` or AWS-LC's s2n-bignum `bignum_fromlebytes_p521` assembly path at `p521.c` L56) and relied on prior records rather than new AWS-LC tests for `EC_FELEM` canonicality. `[GRV-051395]` did not benchmark 32-bit vs 64-bit P-521 verification throughput. Most `p521_32.c` and `p521_64.c` records used static reading or clean-room Python/Rocq models rather than compiling and running the upstream C files under sanitizers or non-GNU compilers.
- **External callers and non-standard C implementations:** `[GRV-050314]`, `[GRV-051280]`, and `[GRV-051395]` confirmed no in-scope callers of Fiat-Crypto P-521 exist in `shrincsnet/bitcoin-dev`, and `[GRV-052488]` confirmed `p521_64.c` itself has no P2MR `0xc2`/`0xc4` entry points or runtime range guards, leaving downstream embedders' 66-byte buffer contracts, loose/tight discipline, and non-exact-start aliasing (`[GRV-052345]`) unaudited. `[GRV-052399]` and `[GRV-052493]` leave behavior on hypothetical non-mainstream two's-complement C compilers with trapping unsigned-to-signed conversion or logical signed right shift unverified.
- **P-521 scalar-mod-`n` arithmetic and upstream test execution:** `[GRV-051252]` notes that `PIN-EXT-ext-fiat-crypto` ships no P-521 scalar-mod-`n` module; any future P-521 signing/tweaking integration requires auditing a separate scalar implementation. On the SHRINCS Python surface (`[GRV-106271]`, `[GRV-106274]`, `[GRV-106377]`, `[GRV-106427]`, `[GRV-106449]`), neither mypy nor the upstream test suite was executed end-to-end, leaving runtime integration and future `Array` parameter additions outside the checked boundary.
