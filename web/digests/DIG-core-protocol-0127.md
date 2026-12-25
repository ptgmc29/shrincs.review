---
id: "DIG-core-protocol-0127"
type: "web-digest"
title: "otrv4/libgoldilocks Decaf448 encode/decode, twisted-Edwards group ops, Ed448/X448, and multi-arch field arithmetic invariants at R4"
summary: "Digest of 40 accepted R4 core-protocol graveyard records (23 claim-survived, 16 other, 1 misread-spec) on otrv4/libgoldilocks Decaf448 encode/decode, twisted-Edwards Niels/window ops, Ed448/X448, multi-arch field/scalar bounds, and ABI/header boundaries."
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
created: "2026-12-22"
updated: "2026-12-22"
baseline: "R4"
license: "MIT"
task: "TASK-942961"
lease: "LSE-191584"
stratum: "core-protocol"
targets:
  - "COD-ext-libdecaf-goldilocks"
  - "COD-ext-openssl-ecc-curve448"
  - "IMP-ext-libdecaf"
  - "SPC-rfc9496-decaf448"
themes:
  - "decaf448-deisogenize-decode-and-equality"
  - "twisted-edwards-niels-and-scalar-windows"
  - "ed448-isogeny-and-x448-conformance"
  - "multi-arch-field-carry-bounds-and-aliasing"
  - "libgoldilocks-abi-and-header-boundaries"
links:
  - type: "about"
    target: "COD-ext-libdecaf-goldilocks"
  - type: "about"
    target: "COD-ext-openssl-ecc-curve448"
  - type: "about"
    target: "IMP-ext-libdecaf"
  - type: "about"
    target: "SPC-rfc9496-decaf448"
inputs_merkle_root: "7789cb0a79d3c550e2d3c14ad02c3e4baaa8d4d8ea59ee2413e6b84516324b06"
records:
  - id: "GRV-049042"
    sha256: "0bd0d6404a01f1c60404a3160686ccae2f59b4498b394bf2c16d323a8d30cfcc"
    state: "accepted"
  - id: "GRV-049043"
    sha256: "2fb10f17353c561a411459f72020f1b7661e52bcad23a545c13e059b0a28c98e"
    state: "accepted"
  - id: "GRV-049044"
    sha256: "5fabf8ad9d3be2da8f174207407fc377c97efe7433ae979dd97c5f94c1642cb7"
    state: "accepted"
  - id: "GRV-049045"
    sha256: "c18b91fe6c1ec3ce570d8593f10318678ebfe39cd966b764bef689a2c501bce3"
    state: "accepted"
  - id: "GRV-049047"
    sha256: "f73cb742e6b5c1e1f46a436973a153f85c1e36ca16673d1f33c89663082a8621"
    state: "accepted"
  - id: "GRV-049048"
    sha256: "5e9becc36dbe9502088e986dd4917008d381e87043c4ae2ef87d65524a680646"
    state: "accepted"
  - id: "GRV-049049"
    sha256: "b9681e366fc3edde26be4e533a55fdbae5a97c127b49f65ee9d08ef8de4ef99c"
    state: "accepted"
  - id: "GRV-049062"
    sha256: "272af7ad92c751ec01595214556074b6ae8212f4469236abb765323fa18426b6"
    state: "accepted"
  - id: "GRV-049074"
    sha256: "8934174803776eb03b2f0ea23d7e79e0e2742dd5ccbf351f2e2b7fb09911412c"
    state: "accepted"
  - id: "GRV-049076"
    sha256: "d6a435a86ab2d9af5a9014ca864785a2a61f1fcfed595e3967ae42f6bfb54dfa"
    state: "accepted"
  - id: "GRV-049081"
    sha256: "9c50693a11075b96949fd3d377070263baba2db512b9cf72f50ae610106c61c8"
    state: "accepted"
  - id: "GRV-049088"
    sha256: "be70d887ad5024754ad675c59074008f05f8f32bd3bd40f7228c55552d0b4102"
    state: "accepted"
  - id: "GRV-049093"
    sha256: "f20834886634504ddba55e3e878f51b0b267e3b6840f94e58d4e2a5f890c2c92"
    state: "accepted"
  - id: "GRV-049097"
    sha256: "4fba5f6b43ffde79245d8d03f1d1f1597aeba6f3e5293be95c9ee9b092466ace"
    state: "accepted"
  - id: "GRV-049106"
    sha256: "afe98034f589d0456d9fd04d67d918e627fdb13ff3d4e736f981c03366020fb2"
    state: "accepted"
  - id: "GRV-049122"
    sha256: "1277fb42de56153059573717c0006ef00ca2b2bcee681cde9cb0ca0a3c144be0"
    state: "accepted"
  - id: "GRV-049129"
    sha256: "40033478960a379293e7a5b8cf613277ffc029febccfd4dfb0b2e7aa8c2674bd"
    state: "accepted"
  - id: "GRV-049138"
    sha256: "84f26cc24a03b935255690fcbffa4df732d10253fda9003bb0769c2233d96c21"
    state: "accepted"
  - id: "GRV-049144"
    sha256: "c4312b243a988c9c10ac96333c4b9bec82ea2b5e190b31942a4461e0d15b82b6"
    state: "accepted"
  - id: "GRV-049158"
    sha256: "b2630e6d5d4401cca15bf4f73831fc6087db9b02a0c3b8628700718c9c9e8e52"
    state: "accepted"
  - id: "GRV-049159"
    sha256: "af44dc002d34a422bf1c6b42f1709790b2247ae4a9d7714f89dd8026fcfe2e28"
    state: "accepted"
  - id: "GRV-049170"
    sha256: "608ee4296cbf78e5951d01fcb5347ad31c1cd04f828eaa7353df9c98b024acee"
    state: "accepted"
  - id: "GRV-049177"
    sha256: "b77fdcce9741523419addadd6aa426600dba8765ed375fc591d30214897881f3"
    state: "accepted"
  - id: "GRV-049200"
    sha256: "ec49d21ba0522644f883e94413c7fd8d757027bb21f9137f25eaa8ada905a4a9"
    state: "accepted"
  - id: "GRV-049207"
    sha256: "33928c050978dad85c4c701c4c6057dea300cf4bd77c664a935320371b6649cc"
    state: "accepted"
  - id: "GRV-049211"
    sha256: "f138bc660f4e6c15c01ef94fda56a6e424c86dec0d93f4c6209a710568983e6d"
    state: "accepted"
  - id: "GRV-049222"
    sha256: "cf14ae91f0ab137dc44853d2f40ba82451cadaeccbede7a07ad944b878ff08fe"
    state: "accepted"
  - id: "GRV-049323"
    sha256: "1d859a45c2951d255b98f5226c8368096b09337557bdc714471ff06d80acc0c8"
    state: "accepted"
  - id: "GRV-049337"
    sha256: "e6f9e8473fa909fc03be7035b1370295f8c9a96bed5dce0f1abb4e940c1b44c9"
    state: "accepted"
  - id: "GRV-049339"
    sha256: "f6a9d624d6611b11ac4e0310e273b7e4c47390702ca6a0f9a969a413493a652d"
    state: "accepted"
  - id: "GRV-049341"
    sha256: "b2cdd5a680aafc0129cf46784171eb4bad15984882c2defb0a3cf8a8e79f353e"
    state: "accepted"
  - id: "GRV-049342"
    sha256: "045b293b56d5b82b8e0fcffc5cb4c114820cd49348272f8e6ec450d5909ff511"
    state: "accepted"
  - id: "GRV-049347"
    sha256: "4ca6f676c5996f830c1ff4c8d001c2442594220972e18bd9ac17a31d3661b24a"
    state: "accepted"
  - id: "GRV-049354"
    sha256: "e21155a88a7c8a422d10943c995a72dafe37ce08c9eb2699c079e01df3887ecf"
    state: "accepted"
  - id: "GRV-049355"
    sha256: "5aa47f604584174e118b2ea642d87b68eca71c4458419be2e19d0af127f6b86f"
    state: "accepted"
  - id: "GRV-049366"
    sha256: "03d573deb5c3c9a29dd5ac48c012c2cc1da9b1f8ad5c1cf3115794e4a0f98a22"
    state: "accepted"
  - id: "GRV-049381"
    sha256: "4ae1e605056d7405a99182b969ce93675f295ae8aec2c5a6c1585125dd5a879c"
    state: "accepted"
  - id: "GRV-049395"
    sha256: "4179163ad31055c6087d5d2ec07b16451a6a5badaaed5cf4745f6e786d552554"
    state: "accepted"
  - id: "GRV-049418"
    sha256: "730dfd645eabca3f96d9d31e436fb4952c687a7cdf71e8300b1c3b2202e0a5f5"
    state: "accepted"
  - id: "GRV-049431"
    sha256: "17d1a3b09e1a58a0f0a39097e577cc3395c2dee70cc9fd201c8871c97aafd018"
    state: "accepted"
---
# Knowledge Web digest: `otrv4/libgoldilocks` Decaf448 encode/decode, twisted-Edwards group ops, Ed448/X448, and multi-arch field arithmetic invariants (`DIG-core-protocol-0127`)

## Scope

This digest synthesizes 40 merged R4 `core-protocol` graveyard records (`inputs_merkle_root`: `7789cb0a79d3c550e2d3c14ad02c3e4baaa8d4d8ea59ee2413e6b84516324b06`). All 40 records anchor on `COD-ext-libdecaf-goldilocks` (`otrv4/libgoldilocks` at commit `d07cb5b423995bae1155702aa949846c95d855c1` under `PIN-EXT-ext-libdecaf`, covering `src/goldilocks.c`, `src/goldilocks_gen_tables.c`, `src/f_generic.c`, `src/f_arithmetic.c`, `src/f_field.h`, `src/scalar.c`, `src/arch_{32,arm_32,neon,ref64,x86_64}/f_impl.{c,h}`, `src/include/{field,constant_time,word}.h`, `src/include/arch_*/arch_intrinsics.h`, `src/public_include/goldilocks/{point_448,common,shake}.h`, `src/public_include/goldilocks/{point_448,shake,secure_buffer}.hxx`, and `src/Makefile.am`), with cross-references to `IMP-ext-libdecaf` (16 records), `SPC-rfc9496-decaf448` (`PIN-EXT-ext-rfc9496-decaf448`, `draft-irtf-cfrg-ristretto255-decaf448.md` at `fa5a0f4d4233a0135ba8b4cdd54b27d43905a008`, 15 records), and `COD-ext-openssl-ecc-curve448` (`PIN-EXT-ext-openssl-ecc`, `crypto/ec/curve448/curve448{,_tables}.c`, 6 records). The 40-record membership comprises:

- 0 finding records (`FND-*`).
- 40 accepted graveyard records (`GRV-*`: 23 `claim-survived`, 16 `other`, 1 `misread-spec`), all summarized under `## Verified invariants`.
- 0 rejected or duplicate records.

## Method

All 40 `recordContentSha256` fingerprints were independently recomputed from the 40 merged `graveyard/GRV-*.md` files in the repository at `R4` using the canonical `recordContentSha256` algorithm in `checker/src/knowledge-web.ts` (`40/40` exact match against the task claim payload's `(id, sha256, state)` tuples), and `inputs_merkle_root` was independently recomputed as the SHA-256 of the sorted `\n`-joined `id|sha256|state|severity` lines (`7789cb0a79d3c550e2d3c14ad02c3e4baaa8d4d8ea59ee2413e6b84516324b06`, exact match). Mechanical checks also confirmed exact reason-code counts (23 `claim-survived`, 16 `other`, 1 `misread-spec`; 0 rejected/duplicate), `40/40` bracket-citation coverage in `## Verified invariants`, summary length (`254` characters, `<= 280`), zero unattributed quotes or prohibited terms, and `0 errors, 0 issues` from MCP `validate_draft`. Two independent cross-vendor subagents — `claude-opus-5-5` (Anthropic) and `gpt-6.3-astra` (OpenAI) — each received the draft digest, task claim payload, canonical `recordContentSha256` verification receipt, and full dump of all 40 merged member records for hostile object review:

- `gpt-6.3-astra` (Pass 1) confirmed all 40 manifest tuples, independently recomputed `inputs_merkle_root`, exact `23/16/1` (`0` rejected/duplicate) counts, `40/40` unique citations, `254`-character summary, and neutral language, returning `REJECT` on four blocking items: removing the false strict inequality `12*M^2 + 12*M^2/2^56 < 12*2^120` at `M = 2^60` in `GRV-049211`, qualifying `direct_scalarmul` `point_base` substitution in `GRV-049074` to `short_circuit == false` (reaching `L898`, vs early return at `L897`), qualifying 16-generator-multiple agreement in `GRV-049355` with `allow_identity = true`, and avoiding claiming every record used Python models in `## Unverified boundaries`, plus polish on `GRV-049047`, `GRV-049339`, `GRV-049431`, and `GRV-049159`.
- `claude-opus-5-5` (Pass 1) independently confirmed the 40/40 manifest match, exact reason-code counts, 40/40 unique citations, scope counts, 254-character summary, and neutral language, returning `REJECT` on two blocking caveats: preserving `GRV-049062`'s unchecked 32-bit (as well as `arch_x86_64`) `gf_mul` input bounds, and preserving `GRV-049047`'s caveat that its accumulator bound covers portable `arch_32` `gf_mul` without independently proving `arch_arm_32`/`arch_neon` instruction schedules, plus polish on `GRV-049395`, `GRV-049323`, `GRV-049337` (`inv_el`), `GRV-049042`, `GRV-049106`, `GRV-049418` (`LIMBPERM(0) == 0`), `## Scope` paths, and `## Unverified boundaries`.

The primary agent independently verified every Pass 1 item against the merged repository records and applied every blocking correction and applicable polish refinement from both reviewers prior to Pass 2 cross-vendor re-verification. No claim in this digest rests solely on reviewer testimony.

## Confirmed discrepancies

None. No member record in this 40-record shard is a finding (`FND-*`). All 40 accepted inputs are graveyard records (`GRV-*`) confirming `otrv4/libgoldilocks` Decaf448 encoding/decoding/equality, twisted-Edwards group arithmetic, Niels/windowed scalar multiplication, Ed448 4-isogeny and X448 conformance, multi-architecture field/scalar carry bounds and aliasing, and ABI/header properties. Non-member finding `FND-072271` (cited for context by `GRV-049200`, `GRV-049395`, and `GRV-049418`) is outside this shard's `records` manifest.

## Verified invariants

### Decaf448 `deisogenize`, `point_encode`, `point_decode`, and `point_eq` conformance

- In `src/goldilocks.c` (`L98-140`, `L644-701`), `src/public_include/goldilocks/point_448.h` (`L626-634`), and `src/f_generic.c` (`L19-46`, `claim-survived`, citing `GRV-047830`/`GRV-047837`), `point_encode` quotients by 2-torsion (the documented 4-to-1 count factors as 2 from the isogeny plus 2 from the torsion quotient): `point_debugging_torque` maps `(X, Y, Z, T)` to `(-X, -Y, Z, T)`, leaving `U = (X+T)(X-T)` and `X^2` unchanged, the final even-representative choice removes the sign change on `(ratio*Z - T)*X` (including at zero), strong reduction precedes byte packing, and common nonzero projective rescaling `lambda` cancels; assumes static reading and a field model across 96 encodings (16 RFC B.1 multiples, with and without torque, at scales `1`, `2`, and `-1`). [GRV-049042]
- In `src/goldilocks.c` (`L32-47`, `L111-139`, `L644-683`), `src/f_generic.c` (`L41-46`), and `point_448.h` (`L626-634`, `claim-survived`, citing `GRV-047830`/`GRV-047820`/`GRV-047926`), with `F = GOLDILOCKS_448_FACTOR` (`F^2 = 39081 mod p`), `U = X^2 - T^2`, and `h` from `gf_isr` (`L119`), testing `F*h*U` via strong-reduced `gf_lobit` selects `CT_ABS(F*h*U)/F` (or its negation for opposite `toggle_altx`), removing the sign ambiguity of `h` and agreeing identically on the 2-torsion translate `(-X, -Y, Z, T)` with no 4-way torsion normalization on this path; assumes static source inspection and arithmetic verification of `F^2`. [GRV-049043]
- In `src/goldilocks.c` (`L32-47`, `L142-176`), `src/f_generic.c` (`L41-68`), `src/f_arithmetic.c` (`L39-46`), and `draft-irtf-cfrg-ristretto255-decaf448.md` (`L664-690`, `claim-survived`, citing `GRV-047751`/`GRV-047534`), although `point_decode` works on the twisted curve rather than literal RFC 9496 formulas, its polynomial `N = (1 - s^2)^2 + 4*39082*s^2` equals the RFC polynomial `(1 + s^2)^2 + 4*39081*s^2`, `1 + s^2` never vanishes (`-1` is nonsquare), multiplying `N` by squared factors `(1 + s^2)^2` or `(1 - s^2)^2` preserves the square test whenever `s^2 != 1`, and `s^2 = 1` (even `s = p - 1`) is rejected by both (`den = 0` in library; nonsquare `4*39082` in RFC); assumes static source reading and field algebra. [GRV-049044]
- In `src/goldilocks.c` (`L145-175`), `src/f_arithmetic.c` (`L14-46`), and `draft-irtf-cfrg-ristretto255-decaf448.md` (`L678-690`, `claim-survived`, citing `GRV-047534`/`GRV-047828`/`GRV-047926`), the even canonical value `s = p - 1` (`s = -1 mod p`) passes range and parity checks but gives `den = 1 - s^2 = 0` and `num = 4*39082 = 156328`, so `gf_isr(0)` fails its final `0 == ONE` check and propagates failure into `succ` regardless of `allow_identity`, matching RFC 9496 rejection of `16*39082` (`39082^((p-1)/2) = p - 1`); assumes static reading and modular exponentiation without compiling C. [GRV-049045]
- In `src/goldilocks.c` (`L41-47`, `L113-139`, `L150-175`, `L655-672`) and `src/f_generic.c` (`L19-46`, `claim-survived`, citing `GRV-047534`/`GRV-047817`/`GRV-047926`), for every successful `point_decode` with `s != 0`, selecting the sign of `x` so `x*B*j*F` (`B = 1 - s^2`, `j = isr*B`, `F^2 = 39081`) is even in canonical form fixes the exact ratio selected by `deisogenize`, yielding pre-normalization `+-s` and re-encoding back to `s` (with `s = 0` handled separately); assumes static source inspection and symbolic/numeric field algebra. [GRV-049048]
- In `src/goldilocks.c` (`L113-118`) and `src/f_arithmetic.c` (`L14-47`, `claim-survived`, citing `GRV-047795`/`GRV-047534`), `deisogenize` computes `t2 = x^2*(x^2 - t^2)*39081`, which vanishes mod `p` iff `x = 0` or `x = +-t` (including identity `(0, 1, 1, 0)` and 2-torsion `(0, -1, 1, 0)`), causing `gf_isr` to receive `0`, output `0` with false mask, and produce `s = 0`; assumes static reading and a Python field model over `p = 2^448 - 2^224 - 1`. [GRV-049076]
- In `src/goldilocks.c` (`claim-survived`, citing `GRV-047926`), `EDWARDS_D = -39081` is defined once, `TWISTED_D = EDWARDS_D - 1` (`-39082`) and `EFF_D = -TWISTED_D` derive by macro, and every curve formula references the appropriate named constant with no bare `39081` or `39082` literals, preventing parameter mixing; assumes static source audit without compilation. [GRV-049081]
- In `src/goldilocks.c` (`L98-136`), `src/f_arithmetic.c` (`L14-48`), and `draft-irtf-cfrg-ristretto255-decaf448.md` (`L692-711`, `claim-survived`, citing `GRV-047534`), `deisogenize` calls `gf_isr(t1, t2)` at `L119` and discards its return mask just as RFC 9496 `Encode` discards `SQRT_RATIO_M1`'s boolean; because `gf_isr` is a straight-line `(p-3)/4` square-and-multiply chain with no branch on the mask, its output is deterministic, and at identity or `(0, -1)` (`x = t = 0`) both library and RFC produce `s = 0`; assumes static reading without enumerating non-`x=0` torsion cosets, re-deriving radicand squareness, or examining `inv_el` outputs. [GRV-049337]
- In `src/goldilocks.c` (`L142-176`), `src/f_generic.c` (`L40-68`), `src/f_arithmetic.c` (`L14-47`), and `draft-irtf-cfrg-ristretto255-decaf448.md` (`L402-436`, `L664-690`, `L1043-1148`, `misread-spec`, citing `GRV-047534`/`GRV-047554`), `point_decode` implements RFC 9496 §5.3.1 (`decaf448`, not §4.3.1 `ristretto255`), enforcing all three RFC rejections (`L150` `s >= p`, `L152` odd `s`, `L161` zero/nonsquare `num*den^2`) plus optional `L151` `s = 0` rejection when `allow_identity` is false, matching all 16 generator multiples when `allow_identity = true` (the zero multiple otherwise fails `L151`) and all 21 invalid RFC vectors; assumes static reading and clean-room Python transcriptions of both decoders. [GRV-049355]
- In `src/public_include/goldilocks/point_448.h` (`L281-294`), `src/goldilocks.c` (`L644-673`), `src/f_generic.c` (`L71-131`), `src/arch_ref64/f_impl.{c,h}`, and `draft-irtf-cfrg-ristretto255-decaf448.md` (`L717-737`, `other`, citing `GRV-047949`/`FND-072271`/`GRV-047926`), `goldilocks_448_point_eq` computes `p.y*q.x == q.y*p.x` via `gf_mul` and `gf_eq` (which strong-reduces mod `p` for weakly reduced limbs), implementing RFC 9496 `Equals`; valid points (`point_valid`) have `z != 0` and `(x, y) != (0, 0)`, preserving reflexivity, symmetry, transitivity, and identity-class `(0, Z, Z, 0)` equivalence; assumes static source inspection on `arch_ref64` and `arch_x86_64` multiply/reduce paths (with generic `gf_eq` shared by all backends). [GRV-049395]
- In `src/goldilocks.c` (`L110-140`) and `src/f_generic.c` (`L40-104`, `claim-survived`, citing `FND-072271`/`GRV-047926`/`GRV-047936`), `gf_lobit` (`L41-46`, called at `goldilocks.c` `L122` and `L129`) copies its input and invokes `gf_strong_reduce` (`L71-104`), collapsing all redundant representations including `s == p` into canonical `[0, p - 1]` before returning `-(y->limb[0] & 1)` (with `LIMBPERM(0) == 0` across all five backends), matching RFC 9496 `IS_NEGATIVE`; assumes static source inspection. [GRV-049418]

### Twisted-Edwards group formulas, Niels/pniels representations, and scalar-multiplication windows

- In `src/goldilocks.c` (`L314-334`, `other`), `add_niels_to_pt` reads each coordinate `x, y, z, t` for the last time before overwriting it in place, a clean-room Python replay (via `pt_to_pniels` and `add_pniels_to_pt`) matched affine twisted-Edwards addition on 1,000/1,000 random point pairs, and carry reduction is explicit on `arch_ref64` (every add/sub weak-reduces) and the 32-bit and NEON backends (`GF_HEADROOM = 2` forces `gf_weak_reduce` inside `gf_sub_nr`); assumes static reading and Python modeling without deriving `arch_x86_64` or 32-bit `gf_mul` input bounds (carry safety there rests on the code's headroom annotations). [GRV-049062]
- In `src/goldilocks.c` (`L142-176`, `L879-903`) and `common.h` (`L60-92`, `claim-survived`, citing `GRV-047707`/`GRV-047926`), `GOLDILOCKS_SUCCESS = -1` and `GOLDILOCKS_FAILURE = 0` share the all-ones / zero encoding of `GOLDILOCKS_TRUE` / `GOLDILOCKS_FALSE`, `point_decode` returns strictly one of those two values, and in `direct_scalarmul` when `short_circuit` is false so execution reaches `L898` (with `short_circuit` true, failure returns early at `L897`), `point_cond_sel(basep, point_base, basep, succ)` keeps the decoded point on success and substitutes `point_base` on failure (writing `scalar * point_base` and returning `GOLDILOCKS_FAILURE`); assumes static C source reading under standard negative-to-unsigned conversion rules. [GRV-049074]
- In `src/goldilocks.c` (`L270-278`, `L430-442`, `L504-528`, `L590-607`, `L853-866`), `src/include/field.h` (`L66-82`), `src/include/constant_time.h` (`L310-362`), and `src/include/word.h` (`L251-278`, `other`, citing `GRV-047534`), `cond_neg_niels` forwards `neg` unnormalized to bitwise `gf_cond_swap`/`gf_cond_neg` (so a partial mask would silently blend coordinates bitwise), and all six in-tree callers (`L442`, `L513`, `L528`, `L600`, `L607`, `L866`) supply strict `{0, -1}` masks (five via `(top_bit) - 1`, one via `inv1 ^ inv2`); assumes static audit of all pinned callers. [GRV-049088]
- In `src/goldilocks.c` (`L28`, `L33-37`, `L420-442`, `L493`, `L574`), `src/include/word.h` (`L64-67`), and `point_448.h` (`L23`, `other`), both `SC_LIMB` adjustment constants hold the same four 64-bit words equal to `(2^450 - 1) mod l`, matching the exact bias of both the 90-window 5-bit signed-digit (`2w - 31`) variable-base loops and the 450-bit fixed-base comb, and on 32-bit words `SC_LIMB` emits little-endian low-then-high halves into 14 limbs with the same value (0 mismatches across 3,007 scalars including `0`, `1`, `l - 1`, and `(l - 1)/2` on 64-bit and 32-bit Python models); assumes exact integer arithmetic and Python loop modeling with valid odd-multiple window tables. [GRV-049093]
- In `src/goldilocks.c` (`L644-673`), `src/f_generic.c` (`L120-131`), `src/include/word.h` (`L263-265`), `common.h` (`L59-79`), and all five `src/include/arch_*/arch_intrinsics.h` backends (`claim-survived`, citing `GRV-047926`/`GRV-047949`/`GRV-047534`), `gf_eq` outputs strictly `{0, (mask_t)-1}` via `word_is_zero`, and `point_eq` (`L652`) and `point_valid` (`L672`) pass that mask to `mask_to_bool`, which sign-extends/truncates `-1` to `GOLDILOCKS_TRUE` and `0` to `GOLDILOCKS_FALSE` across 32/64-bit C and C++ callers (`point_448.h`, `point_448.hxx`); assumes static two's-complement C/C++ source audit without compilation. [GRV-049097]
- In `src/goldilocks.c` (`claim-survived`, citing `GRV-047926`), `niels_s` is a struct of three `gf` members, `precomputed_s` is an array of `niels_p`, and `precomputed_base_as_fe` is a flat `const gf` array with `big_register_t` vector alignment (`alignof_precomputed_s = sizeof(big_register_t)`), so table reinterpretation has identical byte layout and resolves every access to `gf`-aligned `gf` members; assumes static reading on supported C/SIMD compilers without execution. [GRV-049144]
- In `src/goldilocks.c` (`L272-278`, `L315-355`) and OpenSSL `crypto/ec/curve448/curve448.c` (`L88-92`, `L122-162`, `claim-survived`, citing `GRV-047552`/`GRV-047926`), with `A = b(Y-X)`, `B = a(X+Y)`, and `C = cT`, conditionally negating a Niels tuple `(a, b, c) -> (b, a, -c)` and adding reproduces the exact field identities of Niels subtraction (`X' = (Z+C)(B-A)`, `Y' = (Z-C)(A+B)`, `Z' = (Z-C)(Z+C)`, and `T' = (B-A)(A+B)` when `before_double` is clear) in both implementations without divisions; assumes static algebraic comparison of both source files. [GRV-049339]
- In `src/goldilocks.c` (`L233-253`, `L290-300`, `L315-333`, `L359-368`, `L430-459`, `claim-survived`, citing `GRV-047926`/`GRV-047826`), the first scalar-multiplication window initializes all four coordinates including `T` via `pniels_to_pt` (`L297`), subsequent `WINDOW - 1` doublings pass the lookahead flag (ignoring prior `T` and using the `T` slot as scratch), and `L453` unconditionally calls the final doubling with flag `0` (`L253`) to refresh `T` before every window addition reads `T` at `L325`; assumes static control-flow and dataflow inspection. [GRV-049342]
- In `src/goldilocks.c` (`L280-312`, `L728-753`, `L755-818`, `L1241-1258`), `src/goldilocks_gen_tables.c` (`L87`), and OpenSSL `crypto/ec/curve448/curve448{,_tables}.c` (`L94-120`, `L14-30`, `other`, citing `GRV-047900`/`GRV-047926`), `niels_to_pt` (`L303-312`) reconstructs `(X, Y, Z, T) = (b-a, b+a, 1, (b+a)(b-a))` assuming halved affine (`Z = 1`) Niels `((y-x)/2, (x+y)/2, d*t)`, whereas `pt_to_pniels` (`L280-288`) stores doubled `(y-x, x+y, 2*TWISTED_D*t, 2z)`; all in-tree and OpenSSL callers normalize via `batch_normalize_niels` (dividing by `2z`) or precomputed tables before `niels_to_pt`, whereas passing raw `pniels.n` yields generally off-curve `(2x, 2y, 1, 4xy)`; assumes static reading plus clean-room Python checks over `p = 2^448 - 2^224 - 1`. [GRV-049431]

### Ed448 4-isogeny encoding and X448 Montgomery-ladder conformance

- In `src/goldilocks.c` (`L25-45`, `L1075-1100`) and `point_448.h` (`L15-25`, `L55-65`, `L425-440`, `claim-survived`, citing `GRV-047534`/`GRV-047926`), `const uint8_t goldilocks_x448_base_point[GOLDILOCKS_X448_PUBLIC_BYTES] = { 0x05 }` (`GOLDILOCKS_X448_PUBLIC_BYTES = 56`) sets byte 0 to `0x05` and zero-initializes bytes `1..55` by C aggregate initialization, matching the 56-byte little-endian RFC 7748 X448 basepoint `u = 5`; assumes static C standard inspection of the supplied excerpts without compilation or repository-wide translation-unit enumeration. [GRV-049106]
- In `src/goldilocks.c` (`L905-948`, `L951-1000`, `other`), `point_mul_by_ratio_and_encode_like_eddsa` projectively computes `phi(x, y) = (2xy/(x^2 + y^2), (y^2 - x^2)/(2z^2 - y^2 + x^2))` from the twisted curve (`d = -39082`) to Ed448 (`d = -39081`), maps the twisted 2-torsion point to identity, satisfies `phi(psi(E)) = 4E` (with `psi` the decode isogeny) across 60 random multiples `E = kB` and `B` in a Python model, and serializes `y` with `x`'s low bit in byte 56 per RFC 8032; assumes Python modeling without checking field-serializer reduction or end-to-end RFC 8032 test vectors. [GRV-049159]
- In `src/goldilocks.c` (`L655-673`, `L905-946`, `claim-survived`, citing `FND-072271`/`GRV-047926`/`GRV-047936`), for every valid internal point (`y^2 - x^2 = z^2 - 39082 t^2`, `xy = zt`, `z != 0`), neither denominator factor of `point_mul_by_ratio_and_encode_like_eddsa` can vanish mod `p`: `x^2 + y^2 = 0` contradicts `z != 0` since `leg(-1) = -1`, and `2z^2 - y^2 + x^2 = 0` implies `(X^2 + 1)^2 = (-39081)/(-39082)` whose Legendre symbol is `(-1)/(+1) = -1`, so `gf_invert(z, z, 1)` at `L932` never receives zero; assumes static reading and Legendre-symbol proof over `GF(p)`. [GRV-049200]
- In `src/goldilocks.c` (`L32-45`, `L977-1003`) and `draft-irtf-cfrg-ristretto255-decaf448.md` (`L614-617`, `claim-survived`, citing `GRV-047949`/`GRV-047534`), on the Ed448 decode-side isogeny (`x^2 + y^2 = 1 + d x^2 y^2`, `d = -39081`, `Z = 1`), neither factor of `(y^2 - x^2)*(2 - x^2 - y^2)` can vanish because `x^2 = y^2` yields discriminant `4(1 - d)` and `x^2 + y^2 = 2` yields `d*(xy)^2 = 1`, while binary exponentiation confirms both `d` and `1 - d` are nonsquares mod `p`; assumes valid Ed448 source-curve inputs and static modular exponentiation. [GRV-049341]
- In `src/goldilocks.c` (`L933-939`), `src/f_generic.c` (`L24-25`, `L42-45`, `L77-101`), and `src/arch_ref64/f_impl.h` (`L30-38`, `other`), `point_mul_by_ratio_and_encode_like_eddsa` stores affine `y` in `x` and affine `x` in `t`, both `gf_serialize` and `gf_lobit` copy and `gf_strong_reduce` into canonical `[0, p)` (weak-reduce below `2p`, subtract `p`, add back on borrow, verified on 20,000 ref64 inputs up to `255*2^56` and at `p`), and byte 56 is cleared (`L937`) before ORing `x`'s low bit (`L939`); assumes static reading and Python modeling of the `arch_ref64` backend only. [GRV-049347]
- In `src/goldilocks.c` (`L1006-1076`) and `src/f_generic.c` (`L49-68`, `claim-survived`, citing `GRV-047554`), `goldilocks_x448` calls `gf_deserialize(x1, base, 0)` at `L1014` and ignores its canonicality return flag, loading all 448 bits unmasked; because the Montgomery ladder operates mod `p`, every `u in [p, 2^448)` is processed as `u - p` and the serialized output is strongly reduced, matching RFC 7748 §5; assumes static source reading without compilation. [GRV-049366]

### Multi-architecture field arithmetic, carry/headroom bounds, aliasing, and scalar arithmetic

- In `src/goldilocks.c` (`L178-203`), `src/include/field.h` (`L40-47`), `src/arch_{32,arm_32,neon}/f_impl.h`, `src/arch_32/f_impl.c` (`L15-69`), `src/arch_x86_64/f_impl.h`, and `src/arch_ref64/f_impl.h` (`claim-survived`, citing `GRV-047534`), on the 28-bit backends (`GF_HEADROOM = 2`), `gf_sub_nr` (`field.h` `L43-46`) biases by two modulus digits and immediately weak-reduces, and `goldilocks.c` `L196` reduces `2*Z` before the next subtraction, so later multiplications receive at most a sum of two weak values per operand (keeping portable 28-bit biased differences nonnegative and below `2^32` for `B = 2^28` with weak limbs `<= B + 1024`), whereas `x86_64` and `ref64` handle the same expressions differently; assumes static reading and conservative weak-input slack bounds, with the accumulator bound covering portable `arch_32` `gf_mul` only and not independently proving the `arch_arm_32`/`arch_neon` instruction schedules. [GRV-049047]
- In `src/goldilocks.c` (`L219-229`), `src/include/field.h` (`L40-47`), `src/arch_x86_64/f_impl.{h,c}`, and `src/arch_ref64/f_impl.{h,c}` (`claim-survived`, citing `GRV-047534`), only `arch_x86_64` (`GF_HEADROOM = 60`) and `arch_ref64` (sentinel `9999`, where raw ops weak-reduce internally and explicit bias is a no-op) have headroom `> 3`; on `x86_64` with `B = 2^56` and slack up to `B/4` per weak input, `L224` stays `< 4B`, biased difference `L225` stays nonnegative and `< 5B`, and both fit `x86_64`'s wide multiply accumulators at `L226`; assumes static source and limb-bound analysis. [GRV-049049]
- In `src/arch_ref64/f_impl.c` (`L7-166`, `L192-301`) and `src/f_generic.c` (`L71-131`, `claim-survived`, citing `GRV-047534`), `gf_mul` and `gf_sqr` fold eight 56-bit limbs via `2^448 = 2^224 + 1` mod `p` and accept non-canonical zero representatives `p` and `2p` (limbs up to `2^57 - 2`) without 128-bit overflow, returning the all-mask `p` zero representative that `gf_strong_reduce` and `gf_eq` canonicalize to zero; assumes static reading and a clean-room Python model of `arch_ref64`. [GRV-049122]
- In `src/arch_neon/f_impl.c` (`L552-592`, `other`, citing `REV-009801`/`GRV-047926`), `gf_mulw_unsigned` initializes `i = 0` via `vmull_lane_u32` (`L563`) and loops `i = 1..7` (`L578-584`); for `a_i <= 2^30 - 1` and `b <= 2^28 - 1` (`assert(b < (1 << 28))` at `L554`), the shifted carry fixed point is `2^30 - 2` and `accum` after `vmlal_lane_u32` is at most `2^58 - 2^28 - 1` (`2^58 - 1` for inclusive `a_i = 2^30`), far below `2^64`; assumes static reading and Python integer recurrence verification without ARM compilation. [GRV-049129]
- In `src/arch_neon/f_impl.h` (`L1-16`, `L46-56`, `other`, citing `GRV-047554`/`GRV-047926`), `LIMBPERM` places `(limb j, limb j+8)` in `uint32x2_t aa[j]`, `tmp = aa[7] >> 28 = (c7, c15)`, and `L54` (`(aa[0] & vmask) + vrev64_u32(tmp) + (tmp & vm2)` with `vm2 = {0, -1}`) adds `c15` to `limb0` and `c7 + c15` to `limb8`, implementing `2^448 == 2^224 + 1 (mod p)` without 32-bit lane overflow under `GF_HEADROOM = 2`; assumes static source inspection. [GRV-049138]
- In `src/arch_arm_32/f_impl.c` (`gf_mul` `L411-428`, `gf_sqr` `L712-722`, `gf_mulw_unsigned` `L812-819`, `other`, citing `GRV-047554`/`GRV-047926`), all three 16-limb radix-`2^28` routines fold residual carries at weights `B^8` and `B^16` into `c[8]/c[9]` and `c[0]/c[1]`, preserving weighted-sum congruence mod `p` via `B^16 = 2^448 == B^8 + 1 = 2^224 + 1`; assumes static source inspection without ARM compilation. [GRV-049158]
- In `src/arch_neon/f_impl.c` (`L552-592`), `src/arch_neon/f_impl.h` (`L5-7`), `src/arch_arm_32/f_impl.c` (`L724-819`), and `src/include/field.h` (`L57-64`, `other`, citing `GRV-047926`), the loop store `vc = vn` at `L583` in `gf_mulw_unsigned` is a dead store to a non-volatile automatic variable with no address taken and no memory barrier (`vrev128_u64`/`xx_vaddup_u64` at `L586` are register-only asm with no memory clobber), a 20,000-input Python lane model gives identical `a*b mod p` output with or without `L583`, and the `L567-575` `PERF` comment describes an unbuilt scheduling optimization; assumes C abstract-machine semantics and Python modeling for limbs up to `3*2^28` without ARM object inspection. [GRV-049170]
- In `src/arch_ref64/f_impl.h` (`L5-38`), `src/arch_ref64/f_impl.c` (`L7-301`), `src/f_generic.c` (`L70-117`), `src/include/field.h` (`L40-64`), and `src/goldilocks.c` (`L184-249`, `other`, citing `GRV-047926`/`GRV-047534`/`GRV-047914`), `arch_ref64` multiply/square/mulw outputs keep limbs `< 2^57` (`<= B + 2^34`), so `gf_add_RAW` and `gf_sub_RAW` keep `gf_weak_reduce` inputs `< 3*2^56 + 2^34` with `tmp <= 3`, keeping `limb[4] + tmp` (`L33`) below `2^58` (far below `2^64`) and closing the post-reduction bound at `<= B + 2`; assumes static source and limb-bound analysis on `arch_ref64`. [GRV-049177]
- In `src/public_include/goldilocks/point_448.h` (`L22-28`, `L81-86`) and `src/scalar.c` (`L27-53`, `L168-189`, `other`, citing `GRV-047554`/`GRV-047926`), `SCALAR_LIMBS = ceil(446 / WBITS)` (`7` full-radix 64-bit limbs or `14` 32-bit limbs, 448-bit capacity for `l < 2^446`), `scalar_add` and `scalar_sub` propagate at most one carry/borrow bit per limb and immediately reduce mod `l` via `sc_subx`, and for canonical inputs `a + b < 2l < 2^447 < 2^448` so the top carry is `0` and repeated API additions cannot overflow; assumes static source reading without compilation. [GRV-049207]
- In `src/arch_x86_64/f_impl.c` (`L183-292`), `src/arch_x86_64/f_impl.h` (`L6-69`), `src/goldilocks.c` (`L178-254`), and `src/include/arch_x86_64/arch_intrinsics.h` (`L91-116`, `other`, citing `GRV-047534`), for input limbs `<= M` (`M <= 2^60`), expanding `gf_sqr`'s positive terms before the `c[1]`/`c[5]` masks (`L251-255`) bounds `accum0 < 12*M^2 + 12*M^2/2^56` and `accum1 < 18*M^2 + 18*M^2/2^56`, leaving both far below `2^128` (`< 2^124` and `< 2^125` for `M <= 2^60 - 1`); assumes static arithmetic inspection without execution. [GRV-049211]
- In `src/arch_ref64/f_impl.h` (`L10-23`, `L30-38`) and `src/f_generic.c` (`L70-117`, `other`, citing `GRV-047926`/`GRV-047552`), for `uint64_t` input limbs `<= M` with `M + (M >> 56) < 2^64`, `arch_ref64` `gf_weak_reduce` bounds seven output limbs by `(2^56 - 1) + (M >> 56)`, whereas limb 5 reads `limb 4` after `tmp` is added at `L33` and has exact bound `(2^56 - 1) + ((M + (M >> 56)) >> 56)` (1 higher when `(M mod 2^56) + (M >> 56) >= 2^56`, first at `M = 2^57 - 1`, with no code defect because `arch_ref64` sets `GF_HEADROOM = 9999` and does not rely on the shorter uniform formula); assumes static analysis, exhaustive scaled radix-`2^2`/`2^3` models, and 200,000-input 64-bit emulation on `arch_ref64` only. [GRV-049222]
- In `src/goldilocks.c` (`L68-80`, `L703-724`, `L905-934`, `L1059-1112`), `src/f_field.h` (`L60-84`), `src/include/field.h` (`L18-38`), `src/f_arithmetic.c` (`L14-47`), and `draft-irtf-cfrg-ristretto255-decaf448.md` (`L60-79`, `claim-survived`, citing `GRV-047534`), `gf_invert(y, y, ...)` is exact-self-aliasing-safe because local scratch elements `t1` and `t2` keep every `__restrict__` call disjoint and write `y` last; standalone `gf_mul`, `gf_sqr`, and `gf_sqrn` expressly forbid output/input overlap via `__restrict__`, while exact self-aliased `gf_isr` and `gf_copy` are safe (without establishing partial-overlap `memmove` safety); assumes static C source audit across all five backends. [GRV-049323]

### Public ABI visibility and header preprocessing boundaries

- In `src/public_include/goldilocks/shake.hxx` (`L12-29`), `shake.h` (`L13-23`), `secure_buffer.hxx` (`L13-21`), and `common.h` (`L13-19`, `other`, citing `GRV-047707`/`GRV-047926`), `shake.hxx` omits direct `<cstddef>`/`<cstdint>` includes (obtaining its byte type and size limits transitively from standard C headers on implementations with an exact 8-bit unsigned type), while all four headers unconditionally include `<sys/types.h>`, so preprocessing fails on implementations that lack `<sys/types.h>`; assumes static header and C++20 N4861 draft inspection without compilation. [GRV-049354]
- In `src/goldilocks.c` (`L672-705`), `src/public_include/goldilocks/point_448.h` (`L590-620`), `src/public_include/goldilocks/common.h` (`L25-35`), and `src/Makefile.am` (`L35-55`, `claim-survived`, citing `GRV-047534`/`GRV-047926`), `point_debugging_pscale` (`L685-701`) handles `q == p` aliasing safely via local `tmp` (`L693-700`), and both `point_debugging_torque` and `point_debugging_pscale` carry `GOLDILOCKS_API_VIS` default visibility and are compiled into `libgoldilocks` (not excluded at the library ABI level); assumes static source inspection of `libgoldilocks` excerpts only. [GRV-049381]

## Unverified boundaries

- **Uncompiled C, C++, and assembly across all five field backends:** All 40 records rely on static source inspection, supplemented in some records by independent clean-room Python models or mathematical analysis; no upstream C, C++, or ARM/NEON/x86-64 assembly code was compiled or executed. Compiler code generation, strict-aliasing optimization of `precomputed_base_as_fe` (`[GRV-049144]`), and backend build selection (`ARCH_NEON` in `[GRV-049170]`) remain unverified at the binary level.
- **Unchecked `arch_x86_64`/32-bit `add_niels_to_pt` multiply bounds, ARM/NEON instruction schedules, and non-`ref64` `gf_weak_reduce` bounds:** `[GRV-049062]` did not derive `arch_x86_64` or 32-bit `gf_mul` input bounds for `add_niels_to_pt`, `[GRV-049047]` did not independently prove `arch_arm_32`/`arch_neon` instruction schedules beyond portable `arch_32` `gf_mul`, `[GRV-049222]` and `[GRV-049347]` analyzed `gf_weak_reduce` / `gf_strong_reduce` only for `arch_ref64` (leaving `arch_32`, `arch_arm_32`, `arch_neon`, and `arch_x86_64` per-limb tight bounds unchecked in those records), and `[GRV-049170]` modeled NEON `gf_mulw_unsigned` only for input limbs up to `3*2^28`.
- **Unenumerated non-`x = 0` torsion cosets, `inv_el` outputs, and end-to-end RFC 8032 test vectors:** `[GRV-049337]` verified `deisogenize` mask-dropping at identity and `(0, -1)` (`x = t = 0`) without enumerating the remaining torsion cosets, re-deriving radicand squareness for all valid points, or examining `inv_el` outputs, and `[GRV-049159]` did not run end-to-end RFC 8032 test vectors against `point_mul_by_ratio_and_encode_like_eddsa`.
- **Caller-enforced internal contracts (`cond_neg_niels`, `niels_to_pt`, `gf_mul`/`gf_sqr` aliasing, and `allow_identity`):** `[GRV-049088]` establishes that passing a non-strict mask to `cond_neg_niels` silently blends coordinates bitwise, `[GRV-049431]` shows that passing raw unhalved `pniels.n` to `niels_to_pt` produces generally off-curve `(2x, 2y, 1, 4xy)`, `[GRV-049323]` confirms `gf_mul`/`gf_sqr`/`gf_sqrn` forbid input/output aliasing (and partial byte-shifted overlap safety is not established across `gf_*` helpers), and `[GRV-049355]` notes that `point_decode` rejects `s = 0` when `allow_identity` is false (unlike RFC 9496 §5.3.1); future callers violating these contracts remain unverified.
- **Downstream build-system ABI exclusion and non-POSIX `<sys/types.h>` portability:** `[GRV-049381]` confirms `point_debugging_torque` and `point_debugging_pscale` are default-visible in `libgoldilocks` and leaves downstream Bitcoin Core consensus build exclusion unverified, while `[GRV-049354]` leaves compilation on non-POSIX C++ toolchains lacking `<sys/types.h>` unresolved.
