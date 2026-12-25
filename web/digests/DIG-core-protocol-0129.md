---
id: "DIG-core-protocol-0129"
type: "web-digest"
title: "otrv4/libgoldilocks Decaf448/Ed448/X448, scalar-mul disassembly, field bounds, SHA3/SpongeRng, and C++ wrapper invariants at R4"
summary: "Digest of 40 accepted R4 core-protocol graveyard records (21 claim-survived, 18 other, 1 already-known) on otrv4/libgoldilocks Decaf448/Ed448/X448, scalar-mul windows and disassembly, multi-arch field bounds, SHA3/SpongeRng, and C++ wrappers."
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
task: "TASK-943017"
lease: "LSE-191956"
stratum: "core-protocol"
targets:
  - "COD-ext-libdecaf-goldilocks"
  - "IMP-ext-libdecaf"
  - "SPC-rfc9496-decaf448"
themes:
  - "decaf448-validity-elligator-and-equality"
  - "scalar-mul-windows-comb-and-ct-disassembly"
  - "ed448-and-x448-encoding-conformance"
  - "multi-arch-field-carry-bounds-and-macros"
  - "sha3-spongerng-and-cpp-wrapper-contracts"
links:
  - type: "about"
    target: "COD-ext-libdecaf-goldilocks"
  - type: "about"
    target: "IMP-ext-libdecaf"
  - type: "about"
    target: "SPC-rfc9496-decaf448"
inputs_merkle_root: "775831f5ac413b1ce0bc6c34544ec1e46a4a410ce840a2b27c44b0272f0d6163"
records:
  - id: "GRV-051197"
    sha256: "514b69ae1abb0318a98ca88997e482983f1f2e17d2b1bdec0c0fb06c8536d6bd"
    state: "accepted"
  - id: "GRV-051326"
    sha256: "cb167e6d40563ad7fae7650cc5ade9da8ee4241a8c9d7712b26972847b98ece8"
    state: "accepted"
  - id: "GRV-051327"
    sha256: "14f315b4a9da19f4523f0505491b950ffcac3fddb195fe36b8ae066c8c4be71f"
    state: "accepted"
  - id: "GRV-051562"
    sha256: "eccae5798217a603e2182d3a8e6f257a4a5c0afb6e6ad18031ce8e39d7060fdc"
    state: "accepted"
  - id: "GRV-051563"
    sha256: "8be6d88e403aa6e9a43a1ba54234ce3a4e7acbdd3508323c8bcae48a7e9b90ed"
    state: "accepted"
  - id: "GRV-051834"
    sha256: "b7ebc41d5ccad123ac25ae1e7c4dbd83855dcc621e5a8583dd952850f76774bb"
    state: "accepted"
  - id: "GRV-051868"
    sha256: "7cf19f924470dba698e984b71091b18a9b0181cb0483b02448c2d9b28ecbb492"
    state: "accepted"
  - id: "GRV-051972"
    sha256: "e432f3ea5c5410446dda1fd18f4ff53a19d2c06c6e077c35ab7b78b895a238a0"
    state: "accepted"
  - id: "GRV-052159"
    sha256: "75307e40c4c724d9a8dee1a7b504094e4602018087bf20db6b175e59cf3f06df"
    state: "accepted"
  - id: "GRV-052214"
    sha256: "3d4f1d0d88368df643dabf150d85ad0f7e6e106903f6a96d1b89f1962f661dfe"
    state: "accepted"
  - id: "GRV-052641"
    sha256: "a38acc7c0c9e052e000f5860388463e23a3a85203c952b029aff89585049e994"
    state: "accepted"
  - id: "GRV-052818"
    sha256: "a8b02aa382bdae7f94c126418efbc98f40c3eae91c3a61894af0fefee49fca8c"
    state: "accepted"
  - id: "GRV-052855"
    sha256: "d43ef58f70fe162835fde4e00d756f2a547c954709ed331f533066c55290fbcb"
    state: "accepted"
  - id: "GRV-053253"
    sha256: "b0dd9c4e0970fb9cd4263677f1de0d5728a16086bf815844a8140a20633561c5"
    state: "accepted"
  - id: "GRV-053268"
    sha256: "a3d55f68136e9d57ec17604717230908b31698b1c5b8803ada93ef09c77a7725"
    state: "accepted"
  - id: "GRV-053375"
    sha256: "ce0ee7557ee907ea9ac6dacb56a074f24667e572330976ca107107b3abc31167"
    state: "accepted"
  - id: "GRV-053532"
    sha256: "9fa04945ad76471167474d023664d6eeeb975513db6f36601e49beea9dc11031"
    state: "accepted"
  - id: "GRV-053780"
    sha256: "1872fda8a9ae4ea3c0036ed2e6994952723edc94ecb642e34a8d55901473dfe3"
    state: "accepted"
  - id: "GRV-053984"
    sha256: "fec6da4e792321f0ac407347512241cf92756beed42f2513e0ad7589e71423f5"
    state: "accepted"
  - id: "GRV-054159"
    sha256: "c80cfc5b0cc07d9d63dadd01ce7b3d41710d45c784706c9f8133ae3f001d0f3b"
    state: "accepted"
  - id: "GRV-054205"
    sha256: "29ed085ed856c42521c2711c0f6e3b1d274e5872bd68264946800513e95854cd"
    state: "accepted"
  - id: "GRV-054237"
    sha256: "e7e404256f3efde68dceee03ebafd3159d4e6e08ae3fcb294b38273b27358b6b"
    state: "accepted"
  - id: "GRV-054294"
    sha256: "fb8b1d85d0f767b431b7a180ba2a5c7f018b072d5d8972369bcc13acc246f7f2"
    state: "accepted"
  - id: "GRV-054397"
    sha256: "5d5e73d078c292d3c376e053a646b83a34eadab9a51aa81f459b3e1533a91f24"
    state: "accepted"
  - id: "GRV-054681"
    sha256: "5d146f8c3434d5e86b9366cfc5a58711a8c9dab763b26b19d542f87ab5178b26"
    state: "accepted"
  - id: "GRV-054765"
    sha256: "0a2adb7b562cb428321a1be20cba808e856f783932f22492fbd443d917e6991e"
    state: "accepted"
  - id: "GRV-054812"
    sha256: "6c14d8b439039832e28c53a5c818b953bcc2fdd0632c211a2788f7d970798fba"
    state: "accepted"
  - id: "GRV-054894"
    sha256: "0fd40fdbfb5bc232ba00be4b9ec953e4e7d5e6ce8f0f225677393946cf3b7d07"
    state: "accepted"
  - id: "GRV-054972"
    sha256: "f807da3db8048958b39f75a986970d50c6727c2eecf498d59719a02f25fa8edb"
    state: "accepted"
  - id: "GRV-055043"
    sha256: "98f0f89d93d93fcf0c532a0cc240006a7e1ee8ea6ac4dbe1950ff83d36fe2318"
    state: "accepted"
  - id: "GRV-055045"
    sha256: "d0e360a52ede0e74665cf852ca27a3c43294b389a966a0ddbf4abe0280164323"
    state: "accepted"
  - id: "GRV-060138"
    sha256: "f015f845c8e156adf5c6b42a21d67305080981a06aa31f2702b91d1a49f24815"
    state: "accepted"
  - id: "GRV-061235"
    sha256: "a6e22da378963564a53986d524a6c51c25422e232b9c1cfe9a36fffa4814e5df"
    state: "accepted"
  - id: "GRV-062347"
    sha256: "9c819accba6d050e2eae76f329911bde67a4d55b5505489ec397d1d35805278d"
    state: "accepted"
  - id: "GRV-062550"
    sha256: "5c4f6e9dc4101cb197ad66992dec0350e2e91495ca4db65335bde2a3f3570efc"
    state: "accepted"
  - id: "GRV-062603"
    sha256: "aac37ef5156f17c738e0d47033c0db249c0460ae702049969f6802b58e88b70d"
    state: "accepted"
  - id: "GRV-063831"
    sha256: "45548b677dfc11be38b4b84d3681f7de2a64ba2a0945902acd88237dd04eafa0"
    state: "accepted"
  - id: "GRV-064311"
    sha256: "61a84a67652b84ba143e599b816fabc7f22beed74d5b8f7c056e47b9cf25d0fa"
    state: "accepted"
  - id: "GRV-064529"
    sha256: "ff5ccabe52ecefe4373c69e7ea43d0293a12a11288bf96b8e713e87e0a37e1ee"
    state: "accepted"
  - id: "GRV-084542"
    sha256: "9a1965a8b0bf1d33ad4aac96362b632a9ad0d11672db06bcf7f2aaba27313679"
    state: "accepted"
---
# Knowledge Web digest: `otrv4/libgoldilocks` Decaf448/Ed448/X448, scalar-mul disassembly, field bounds, SHA3/SpongeRng, and C++ wrapper invariants (`DIG-core-protocol-0129`)

## Scope

This digest synthesizes 40 merged R4 `core-protocol` graveyard records (`inputs_merkle_root`: `775831f5ac413b1ce0bc6c34544ec1e46a4a410ce840a2b27c44b0272f0d6163`). All 40 records anchor on `COD-ext-libdecaf-goldilocks` (`otrv4/libgoldilocks` at commit `d07cb5b423995bae1155702aa949846c95d855c1` under `PIN-EXT-ext-libdecaf`, covering `src/goldilocks.c`, `src/goldilocks_gen_tables.c`, `src/elligator.c`, `src/eddsa.c`, `src/f_generic.c`, `src/f_arithmetic.c`, `src/f_field.h`, `src/shake.c`, `src/spongerng.c`, `src/arch_{32,arm_32,neon,ref64,x86_64}/f_impl.{c,h}`, `src/include/{field,constant_time,keccak_internal,word}.h`, `src/include/arch_*/arch_intrinsics.h`, `src/public_include/goldilocks/{common,ed448,point_448,shake,spongerng}.h`, `src/public_include/goldilocks/{ed448,point_448,secure_buffer,shake,spongerng}.hxx`, and `src/Makefile.am`), with cross-references to `SPC-rfc9496-decaf448` (`PIN-EXT-ext-rfc9496-decaf448`, `draft-irtf-cfrg-ristretto255-decaf448.md` at `fa5a0f4d4233a0135ba8b4cdd54b27d43905a008`, 10 records), `IMP-ext-libdecaf` (9 records), `COD-ext-schnorr448-c-api` (2 records, including `PIN-EXT-ext-schnorr448` `src/schnorr.zig`), `SPC-golditree-schnorr448` (1 record, `GRV-051834`), `CON-ecc-primitives-p521-vs-decaf448` (1 record, `GRV-062347`), and `PIN-EXT-ext-golditree-bips` (`bip-schnorr448sf.md`, `bip-golditree.md`). The 40-record membership comprises:

- 0 finding records (`FND-*`).
- 40 accepted graveyard records (`GRV-*`: 21 `claim-survived`, 18 `other`, 1 `already-known`), all summarized under `## Verified invariants`.
- 0 rejected or duplicate records.

## Method

All 40 `recordContentSha256` fingerprints were independently recomputed from the 40 merged `graveyard/GRV-*.md` files in the repository at `R4` using the canonical `recordContentSha256` algorithm in `checker/src/knowledge-web.ts` (`40/40` exact match against the task claim payload's `(id, sha256, state)` tuples), and `inputs_merkle_root` was independently recomputed as the SHA-256 of the sorted `\n`-joined `id|sha256|state|severity` lines (`775831f5ac413b1ce0bc6c34544ec1e46a4a410ce840a2b27c44b0272f0d6163`, exact match). Mechanical checks also verified exact reason-code counts (21 `claim-survived`, 18 `other`, 1 `already-known`; 0 rejected/duplicate), `40/40` unique bracket-citation coverage in `## Verified invariants`, summary length (`242` characters, `<= 280`), zero unattributed quotes or non-neutral terms, and `0 errors, 0 issues` from MCP `validate_draft`. Two independent cross-vendor subagents — `claude-opus-5-5` (Anthropic) and `gpt-6.3-astra` (OpenAI) — each received the draft digest, task claim payload, canonical `recordContentSha256` verification receipt, and full dump of all 40 merged member records for hostile object review:

- `gpt-6.3-astra` (Pass 1) confirmed all 40 manifest tuples, independently recomputed `inputs_merkle_root`, exact `21/18/1` (`0` rejected/duplicate) counts, `40/40` unique citations, `242`-character summary, neutral language, and subagent disclosure, returning `REJECT` on six blocking items: distinguishing `s - 1` wrap (not `k`) for hypothetical `s = 0` in `GRV-051327`, qualifying mid-ladder stale-`T` detection in `GRV-053532` (20 cases with scalar bit `0` discarded the corrupted sum), separating universal branch/load results across all 20 builds from Clang `-O2`/`-O3` LTO-specific `gf_448_sub` inlining in `GRV-064311`, including the fourth `FOR_LIMB` call site (`L81`) in `GRV-054681`, preserving the carry-inclusive `< 2^63 + 2^36` estimate in `GRV-054812`, and separating 32-bit `M = 2^28 - 1` from 64-bit `M` and associating `22*M^2` (`gf_mul`) and `18*M^2` (`gf_sqr`) in `GRV-062347`, plus polish on `GRV-062550`, `GRV-051197`, and `## Unverified boundaries`.
- `claude-opus-5-5` (Pass 1) confirmed all 40 manifest tuples, exact `21/18/1` counts, `40/40` unique citations, scope counts, summary length, neutral language, and subagent disclosure, returning `REJECT` on two blocking items: scoping unsigned-only accumulation in `GRV-051834` to `arch_ref64`/`arch_x86_64`/`arch_32` while preserving the bounded-signed `(int64_t)(int32_t)` and `L97` conversion caveat for `arch_neon`/`arch_arm_32`, and distinguishing the `<= 2^56 + 2^14` input bound by `L23` from the closed `<= 2^56 + 46` output bound in `GRV-062347`, plus polish on `GRV-062347` (`GRV-051575`), `GRV-063831` (`point_448.hxx` `6/7`), `GRV-053532` (`before_double`), `GRV-052855` (`FND-078804` context), `GRV-051327`, `GRV-064529`, and `## Scope` links.

The primary agent independently verified every Pass 1 item against the merged repository records and applied every blocking correction and applicable polish refinement from both reviewers prior to Pass 2 cross-vendor re-verification. No claim in this digest rests solely on reviewer testimony.

## Confirmed discrepancies

None. No member record in this 40-record shard is a finding (`FND-*`). All 40 accepted inputs are graveyard records (`GRV-*`) confirming `otrv4/libgoldilocks` Decaf448 validity/equality/Elligator semantics, scalar-multiplication windows and compiled constant-time disassembly, Ed448/X448 encoding and length contracts, multi-architecture field bounds, and SHA3/`SpongeRng`/C++ wrapper behavior. Non-member findings cited for context by individual shard records (`FND-072271`, `FND-073476`, `FND-074063`, `FND-074406`, `FND-074408`, `FND-074449`, `FND-074611`, `FND-074922`, `FND-078804`, `FND-079155`, `FND-080658`, `FND-089858`) are outside this shard's `records` manifest.

## Verified invariants

### Decaf448 validity, equality, Elligator map, and canonical field-reduction invariants

- In `draft-irtf-cfrg-ristretto255-decaf448.md` (`L224-226`) and `src/f_generic.c` (`L40-46`, `claim-survived`, citing `GRV-048047`), RFC 9496 defines `IS_NEGATIVE(e)` on the least non-negative representative mod `p`, and both `decaf448.zig` (`Fe.isNegative` calling `reduce()`) and `libgoldilocks`/OpenSSL (`gf_lobit` copying and calling `gf_strong_reduce` before testing `limb[0] & 1`) canonically reduce before testing LSB parity; assumes static source inspection of the pinned spec and implementations. [GRV-051972]
- In `src/goldilocks.c` (`L98-176`, `L644-673`, `L949-1004`) and `src/elligator.c` (`L40-94`, `other`, closing `TASK-920179` alongside companion non-member `FND-078804`, which records `point_valid` accepting odd points outside the even subgroup that falsely match identity under `point_eq`), `point_valid` intentionally accepts 2-torsion `(0, -1, 1, 0)` as an identity-coset representative (`point_eq` returns `GOLDILOCKS_TRUE` against identity, `point_encode` outputs `0^56`, and `point_decode` decodes `0^56` to identity), no affine `y = 0` points exist on `E_{-1, TWISTED_D}` because `-1` is nonsquare mod `p`, `Z = 0` order-4 points at infinity fail `point_valid`, and public decoders stay in `2E`; assumes static source and field-algebra inspection. [GRV-052855]
- In `src/goldilocks.c` (`L644-673`), `src/f_generic.c` (`L70-131`), `src/f_field.h` (`L14-91`), and `arch_{ref64,x86_64,32}/f_impl.{h,c}` (`other`, citing `GRV-048598`/`GRV-049513`), `point_valid` compares `x*y` and `z*t` through `gf_eq`, which computes `c = a - b` via `gf_sub` (`2p` bias plus weak reduction), canonicalizes `c` into `[0, p - 1]` via `gf_strong_reduce`, and tests all limbs zero, preventing overflow or false negatives on bounded group-operation limbs; assumes static source inspection without execution. [GRV-053268]
- In `src/f_generic.c` (`L49-68`, `claim-survived`, citing `GRV-049097`), `gf_deserialize`'s `scarry` variable is a borrow flag in `{0, -1}` produced by arithmetic right shift (`>>64` or `>>32`) so the `+1` at limb 4 represents no borrow, and simulation across boundary values at both 32-bit and 64-bit limb widths confirms acceptance iff the deserialized integer is strictly `< p`; assumes static source reading and clean-room simulation. [GRV-053984]
- In `src/goldilocks.c` (`L68-80`, `claim-survived`, citing `GRV-048186`), `gf_invert`'s third parameter is `assert_nonzero`, where flag `1` only enables `assert(ret)`; affinization (`L932`) and batch inversion (`L718`) invert values guaranteed nonzero for valid points and pass `1`, whereas `x448`, conversion, and encode-like-x448 can legitimately invert zero and pass `0`; assumes static source reading. [GRV-055045]
- In `src/elligator.c` (`L32-94`), `src/f_arithmetic.c` (`L14-47`), `src/f_generic.c` (`L41-131`), `src/include/{field,constant_time,word}.h`, `arch_{ref64,x86_64}/arch_intrinsics.h`, and `draft-irtf-cfrg-ristretto255-decaf448.md` (`L752-779`, `other`, citing `GRV-060961`/`GRV-047534`), `point_from_hash_nonuniform` implements RFC 9496 `MAP` `was_square` selection (`L58`) and sign flips (`L63`, `L71`) via `gf_cond_sel`/`gf_cond_neg` over normalized `{-1, 0}` masks from `gf_isr` and `gf_lobit` with fixed loops and no secret-dependent C branch (`point_from_hash_uniform` calls it twice); assumes static C source audit without binary disassembly. [GRV-061235]
- In `src/goldilocks.c` (`L32-47`, `L98-175`, `L644-701`), `src/f_arithmetic.c` (`L14-47`), `src/f_generic.c` (`L19-69`), and `src/include/field.h` (`L66-76`, `other`, citing `GRV-062448`/`GRV-047949`), applying `point_debugging_torque` (`(-X, -Y, Z, T)`) and nonzero projective scaling (`g*P`) leaves `point_eq` cross-products equal and preserving the serialized 56-byte Decaf448 representative across all 16 RFC 9496 B.1 encodings and seven scale inputs; assumes a validly decoded point and independent finite-field arithmetic calculation. [GRV-062550]
- In `src/elligator.c` (`L32-146`), `src/goldilocks.c` (`L142-230`, `L644-701`), and `draft-irtf-cfrg-ristretto255-decaf448.md` (`L717-738`, `claim-survived`, citing `GRV-062448`/`FND-074611`), for every `point_valid` representation (`x*y = z*t`, `y^2 - x^2 = z^2 + TWISTED_D*t^2`, `z != 0`, where `-1` nonsquare forces `y != 0`), `invert_elligator_nonuniform`'s `gf_eq(p->t, ZERO)` (`L123`) holds iff `p->x == 0 (mod p)` iff `point_eq(p, identity)` across `point_decode`, `point_from_hash_{nonuniform,uniform}`, `point_debugging_torque`, and `point_debugging_pscale` (2,603 tested cases, 0 diffs; invalid structs violating `point_valid` are out of contract); assumes static reading, algebraic proof, and clean-room verification. [GRV-062603]

### Scalar-multiplication windows, Niels/extended-coordinate arithmetic, comb tables, and compiled constant-time disassembly

- In `src/goldilocks.c` (`L82-84`, `L315-368`, `L543-611`, `L618-629`, `claim-survived`, citing `GRV-047846`), `point_identity` is the valid extended twisted-Edwards point `(0, 1, 1, 0)`, every entry of `multiples1` and `multiples2` is initialized via `point_copy`, and `add_pniels_to_pt`/`add_niels_to_pt` implement the complete unified addition formula without inversion or exceptional identity branches, so accumulating and finalizing via `point_add` (`L618-629`) is valid; assumes static source inspection. [GRV-051197]
- In `src/goldilocks.c` (`L405-456`, `L467-535`, `L543-591`), `common.h` (`L51-72`), and `point_448.h` (`L23-86`, `other`, citing `GRV-048349`/`GRV-048326`), across `point_scalarmul`, `point_double_scalarmul`, and `point_dual_scalarmul` with `WINDOW = 5` and `WBITS in {32, 64}`, the cross-limb left shift `WBITS - (i % WBITS)` is guarded into `1..5`, the right shift `i % WBITS` is at most `WBITS - 1`, and `i/WBITS < SCALAR_LIMBS - 1` keeps `limb[i/WBITS + 1]` in bounds (`14` limbs at 32-bit, `7` at 64-bit, `i in {0, 5, ..., 445}`); assumes static C source and integer-bounds analysis. [GRV-051326]
- In `src/goldilocks.c` (`L24-27`, `L755-785`, `claim-survived`, citing `GRV-047926`), `API_NS(precompute)` copies compile-time `COMBS_S = 18` into `const unsigned s` (`L759`), so `s - 1 = 17` and `s - 2 = 16` never underflow (`k = 0..16`, lookahead flag true for `0..15`); in hypothetical modified builds, `s = 1` skips the loop without evaluating `s - 2`, `s = 0` wraps unsigned `s - 1` (causing roughly `2^32` iterations without array indexing), and `assert(n*t*s >= 446)` (`L765`) rejects both in debug builds; assumes static source inspection at the pinned build. [GRV-051327]
- In `src/goldilocks.c` (`L28`, `L543-556`, `L613-633`, `other`, citing `GRV-048343`), recombining two already-populated 16-entry (`2^(5-1)`) rows via the suffix loop (`L613-629`) costs 60 additions, 2 doublings, and 2 copies versus 94 additions, 98 doublings, and 32 copies for independent leading-bit binary multiplication (saving 34 additions, 96 doublings, and 30 copies); assumes static operation counting on the recombination loop. [GRV-051562]
- In `src/goldilocks.c` (`L28`, `L550-553`, `L613-629`) and `draft-irtf-cfrg-ristretto255-decaf448.md` (`L614-620`, `L645-658`, `L664-711`, `L1036-1075`, `other`, citing `GRV-048343`/`GRV-047965`), the 16-entry weighted suffix recombination (`total + 2 * sum_of_15_suffixes`) with `G` first and `2G` last sums to `63G`, and reversing the row gives `33G`, with direct suffix sums and repeated generator addition matching on both canonical 56-byte encodings; assumes static derivation and independent field/group calculation. [GRV-051563]
- In `src/goldilocks.c` (`L315-334`, `L644-652`, `L830-876`, `claim-survived`, citing `GRV-048047`), passing `before_double = (j == n - 1 && i)` to `add_niels_to_pt` in `precomputed_scalarmul` is true only when `i > 0` (when the next outer iteration starts with `point_double_internal` recomputing `t`), is false at the final step `i == 0, j == n - 1` so final `t` is computed, `niels_to_pt` initializes `t`, and `point_eq` reads only `x` and `y`; assumes static control-flow inspection. [GRV-052159]
- In `src/goldilocks.c` (`L270-278`, `L467-529`, `L543-610`, `claim-survived`, citing `GRV-049563`), `point_double_scalarmul` overwrites `pn` with a fresh `multiples2` lookup (`L527`) before applying absolute mask `inv2` (`L528`), whereas `point_dual_scalarmul` reuses the already-`inv1`-signed `pn` and applies transition mask `inv1 ^ inv2` (`L607`), yielding identical per-table signs `(inv1, inv2)` across all four exhaustive `{0, M}` mask pairs; assumes static source reading and mask algebra. [GRV-053253]
- In `src/include/constant_time.h` (`L126-250`), `src/goldilocks.c` (`L589-640`), `src/include/word.h` (`L100-181`), and `arch_{x86_64,ref64,32}/arch_intrinsics.h` (`other`, citing `GRV-052643`/`GRV-049396`/`GRV-048176`), `constant_time_lookup` and `constant_time_insert` iterate `j` over all `n_table` entries, mask using `br_is_zero`/`word_is_zero(idx ^ j)`, and index `table[k + j*elem_bytes]` solely via public loop indices and sizes, with no secret-dependent address or branch in C source; assumes static source reading without compiler disassembly. [GRV-053375]
- In `src/goldilocks.c` (`L178-254`, `L280-334`, `L405-465`, `L655-673`, `L830-877`, `L1260-1330`), `point_448.hxx` (`L476`), `src/schnorr.zig` (`L34-36`), and `draft-irtf-cfrg-ristretto255-decaf448.md` (`L182-184`, `claim-survived`, refining `GRV-048767`, citing `GRV-047826`), both `libgoldilocks` (`a = -1`, extended Hisil-Wong-Carter-Dawson law) and `decaf448.zig` (`a = +1`, extended law) use extended addition writing `T` (`libgoldilocks` skips writing `T` on an addition when `before_double` is set prior to a doubling), never read `T` during doubling, and include test-suite checks (`test/test_goldilocks.cxx`, `decaf448.zig` tests) for `X*Y = Z*T` and curve equations after scalar multiplication; because `(E*F, G*H, F*G, E*H)` always satisfies `X3*Y3 = Z3*T3`, `X*Y = Z*T` alone detects only a missing final `T` write, while a mid-ladder stale `T` is detected by curve-equation, cross-routine, and encoding checks only when the corrupted addition is retained (in the 40-trial Python model, 20 cases with scalar bit `0` discarded the corrupted sum and masked the error); assumes static source reading and a clean-room Python model without executing either test suite. [GRV-053532]
- In `src/goldilocks.c` (`L25-66`, `L755-877`), `src/goldilocks_gen_tables.c` (`L21-118`), and `src/Makefile.am` (`L29-52`, `claim-survived`, citing `GRV-048917`/`GRV-047926`), although `GEN/goldilocks_tables.c` is build-generated rather than committed, its complete build rule and generator live inside `PIN-EXT-ext-libdecaf`, calling `API_NS(precompute)` to populate all 80 comb slots with exact 5-tooth signed weights that preserve `2*scalar1x - (2^450 - 1) == s (mod L)` across 450 bits; assumes static source reading and clean-room Python simulation of `precompute`, `precomputed_scalarmul`, and `field_print`. [GRV-054205]
- In `src/goldilocks.c` (`L580-600`) and `src/include/word.h` (`L47-61`, `claim-survived`, citing `GRV-047926`), `word_t` and `mask_t` share the same unsigned width (`uint64_t` on 64-bit, `uint32_t` on 32-bit), so for 5-bit Booth window `bits1` (`0..31`), `(bits1 >> 4) - 1` produces full-width all-ones when bit 4 is `0` and `0` when bit 4 is `1` via defined unsigned wraparound, giving identical `(bits1 ^ inv1) & 15` magnitude mapping and width-matched masks for `cond_neg_niels`; assumes static C source audit across supported 32/64-bit targets. [GRV-054894]
- In `src/goldilocks.c` (`L270-278`, `L820-877`), `src/include/arch_ref64/arch_intrinsics.h` (`L10-14`), `src/include/constant_time.h` (`L61-183`), and `src/f_generic.c` (`L106-111`, `claim-survived`, citing `GRV-064036`/`GRV-048315`/`GRV-048969`), compiling and disassembling `otrv4/libgoldilocks` (`arch_ref64`, AArch64) across 20 offline `gcc 14.2.0` and `clang 19.1.7` builds (`-O1/-O2/-O3/-Os`, `-mgeneral-regs-only`, and multi-TU `-flto -fno-semantic-interposition`) produced zero secret-dependent branches and zero secret-indexed memory loads in `goldilocks_448_precomputed_scalarmul` across all 20 configurations, with full cross-TU inlining of `gf_448_sub` (executed unconditionally) observed under `clang 19.1.7` `-O2`/`-O3` with `-flto` while other configurations retained unconditional `bl gf_448_sub` calls; assumes native AArch64 Debian toolchain builds only (non-AArch64 ISAs not assembled here). [GRV-064311]
- In `src/goldilocks.c` (record pins `L1-200`, auditing `precomputed_scalarmul` at `L820-877`), `src/include/arch_x86_64/arch_intrinsics.h` (`L1-35`), and `src/include/arch_32/arch_intrinsics.h` (`L10-14`, `claim-survived`, citing `GRV-064311`), compiling and disassembling `arch_x86_64` across 6 offline `gcc 14.2.0` builds (`-O2/-O3/-Os` single-TU and multi-TU `-flto`, with `gf_448_sub` fully inlined at `-O3 -flto`) emitted zero secret-dependent branches in `goldilocks_448_precomputed_scalarmul`, with every `jcc` testing only public comb/loop bounds; assumes `gcc 14.2.0` on `x86_64` only (`clang` and 32-bit targets remain open). [GRV-064529]

### Ed448 and X448 encoding, decoding, and byte-length contracts

- In `src/goldilocks.c` (`L1006-1077`, `claim-survived`, citing `GRV-049519`), `goldilocks_x448` serializes the Montgomery-ladder output and returns failure when `x1` is zero via `nz = ~gf_eq(x1, ZERO)`, performing the RFC 7748 §6.2 all-zero shared-secret check internally, with no in-tree caller relying on receiving a zero shared secret; assumes static source inspection. [GRV-054972]
- In `src/goldilocks.c` (`L949-1003`, `claim-survived`, citing `GRV-049529`), `point_decode_like_eddsa_and_mul_by_ratio` masks only bit 7 of byte 56 as the sign bit and ANDs `succ` with `word_is_zero` of bits `0..6`, while `gf_deserialize` reads 56 `y` bytes and rejects `y >= p` via its `scarry` check, preventing acceptance of any non-canonical 57-byte encoding; assumes static source inspection. [GRV-055043]
- In `src/goldilocks.c` (`L905-946`), `src/public_include/goldilocks/ed448.h` (`L23-30`), `src/f_generic.c` (`L18-38`), `src/f_field.h` (`L22-27`), and `point_448.h` (`L39-41`, `claim-survived`, citing `FND-089858`/`GRV-055043`/`GRV-049347`), `GOLDILOCKS_EDDSA_448_PRIVATE_BYTES` is defined as an alias of `GOLDILOCKS_EDDSA_448_PUBLIC_BYTES` (`57`), `gf_serialize` writes `SER_BYTES` (`56`) bytes so index `56` holds the sign byte, and no compile-time `static_assert` exists (redundant while the alias holds); assumes static source inspection across `src/`. [GRV-060138]
- In `src/goldilocks.c` (`L949-1000`) and `src/f_arithmetic.c` (`L14-47`, `already-known`, citing `FND-079155`/`GRV-047534`/`GRV-048186`), `point_decode_like_eddsa_and_mul_by_ratio` rejects `y = 1` and `y = -1` for either sign bit solely because `1 - y^2 = 0` passes `0` to `gf_isr` (`L973-974`), which returns false on zero and clears `succ`, with no explicit identity or order-2 check (whereas RFC 8032 §5.2.3 accepts `y = +-1` with sign bit `0`); this behavior is already recorded in non-member finding `FND-079155`, and assumes static read-only hand evaluation. [GRV-084542]

### Multi-architecture field multiply, squaring, `gf_isr` chain bounds, and `arch_32` loop macros

- In `src/arch_{ref64,x86_64,32,neon,arm_32}/f_impl.c`, `src/f_generic.c` (`L49-104`), `src/include/word.h` (`L47-61`), `src/goldilocks.c` (`L1151-1202`), `bip-schnorr448sf.md` (`L36`, `L95`), and `draft-irtf-cfrg-ristretto255-decaf448.md` (`L186`, `other`, citing `GRV-048326`/`GRV-047917`), the 224-bit Karatsuba split field multiply for `p = 2^448 - 2^224 - 1` accumulates exclusively in unsigned 128-bit or 64-bit words with defined wraparound on `arch_ref64`, `arch_x86_64`, and `arch_32`, whereas `arch_neon` (`L27-58`) and `arch_arm_32` (`L7-25`, `L84-98`) use signed `(int64_t)(int32_t)` products on sub-`2^28` limbs keeping accumulators well below `2^63` (with `arch_arm_32` `L97` computing `bm[i] = b[i] - b[i+8]` in `uint32_t` and reading it back via implementation-defined conversion to `int32_t`); no signed limb underflow or signed left shift occurs on the field-multiply path (the library's only signed left shift is `recode_wnaf` at `goldilocks.c` `L1187`, covered by `GRV-048326`); assumes static source inspection. [GRV-051834]
- In `src/arch_ref64/f_impl.{c,h}` (`L7-21`, `L192-224`; `L5-38`) and `src/f_generic.c` (`L49-100`, `other`, citing `GRV-048186`/`GRV-047802`/`FND-072271`), although `arch_ref64` `gf_sqr` forms `2*aa[1] = 2*(a[1] + a[5])` with a `4x` limb coefficient (tighter abstract threshold `4M < 2^64` than `gf_mul`'s `3x` `bbb`), `arch_ref64`'s `gf_weak_reduce` on every add/sub and 56-bit masking in multiply/square/deserialize keep limbs near `2^56`, so `2*aa[1]` stays below `2^59` and cannot overflow `uint64_t`; assumes static source and limb-bound analysis on `arch_ref64`. [GRV-051868]
- In `src/arch_32/f_impl.c` (`L7-13`, `L30-45`, plus the fourth call site at `L81`, `claim-survived`, citing `GRV-047926`/`GRV-047560`), all four `FOR_LIMB` call sites pass braced blocks, `L10` (`REPEAT8` with nested braces) and `L12` (`for (...) { ... };` with trailing empty statement inside `do ... while (0)`) are valid ISO C/C++ in both unrolled and loop modes, and no call site uses `break` or `continue`; assumes static C/C++ syntax inspection. [GRV-054681]
- In `src/arch_32/f_impl.c` (`L7-13`, `L24-30`, `claim-survived`, citing `GRV-047926`), the plain `for (i = 0; i < 8; i++)` pre-sum loop (`L25-28`) has fixed public trip count `8` and sequential accesses with no data-dependent branch or index, and under `-Os` (`__OPTIMIZE_SIZE__`, absent `GOLDILOCKS_FORCE_UNROLL`) `FOR_LIMB` expands to the same plain `for` loop, so unrolling choices affect only constant overhead rather than data-independent timing; assumes static source reading without compiler output inspection. [GRV-054765]
- In `src/arch_32/f_impl.{c,h}` (`L15-37`, `L5-39`, `claim-survived`, citing `GRV-047926`), under `arch_32`'s `GF_HEADROOM = 2` contract (input limbs `< 2^29`), `aa[i]` and `bb[i]` stay `< 2^30`, lower-triangle `widemul` products stay `< 2^60`, and at most 8 inner-loop terms bound the product sum by `accum1 < 8*2^60 = 2^63` and `accum0`/`accum2 < 2^61`, while retained shifted carries (`>>= 28`, `< ~2^36`) keep total sums `< 2^63 + 2^36 << 2^64` (overflow requires out-of-contract limb magnitudes); assumes static limb-bound analysis on `arch_32`. [GRV-054812]
- In `src/f_arithmetic.c` (`L14-47`), `src/include/field.h` (`L19-38`), `src/f_field.h` (`L23-27`), `src/arch_{32,ref64,x86_64}/f_impl.{c,h}`, and `arch_x86_64/arch_intrinsics.h` (`L14-116`, `other`, citing `GRV-051133`/`GRV-049177`/`GRV-049211`/`GRV-051161`/`GRV-051868`/`GRV-051575`), the chained `gf_sqrn`/`gf_mul` calls at `L23-26` (located in `src/f_arithmetic.c`, not `ext-schnorr448:src/c_api.zig`) preserve carry bounds on 32-bit (with `M_32 = 2^28 - 1`, `arch_32` fixed point `c[1] <= M_32 + 25`, `c[9] <= M_32 + 41`, `max accum1 < 2^62`) and 64-bit (`arch_ref64`/`arch_x86_64`: for 64-bit limb bound `M_64 <= 2^60`, positive accumulator terms stay `<= 22*M_64^2` in `gf_mul` and `<= 18*M_64^2` in `gf_sqr`, both `< 2^125 < 2^128`, with inputs by `L23` already `<= 2^56 + 2^14` and closed outputs `<= 2^56 + 46`); assumes static limb-bound analysis without execution. [GRV-062347]

### SHA3/Keccak, `SpongeRng`, and C/C++ wrapper ABI, linkage, and header contracts

- In `src/public_include/goldilocks/secure_buffer.hxx` (`L135-187`, `L355-361`) and `point_448.hxx` (`L134-139`, `L614-624`, `other`, citing `GRV-047551`), pinned `otrv4/libgoldilocks` `master` has no commits after `d07cb5b4`, and upstream `libdecaf` v1.0.5 (`08be0a92`, 2026-09-21, comparison evidence outside the pinned baseline) still retains all five C++ wrapper items noted in `GRV-047551` (unread `zero_on_destroy_`, missing return in `FixedArrayBuffer::operator=`, 32-bit `INT_MIN` offset in `Scalar::operator=(int64_t)`, `noexcept` move-via-copy in `Precomputed`, and non-virtual destructor on `Rng`); assumes source comparison only without evaluating caller reachability. [GRV-052214]
- In `src/public_include/goldilocks/secure_buffer.hxx` (`L273-281`, `L378-382`, `other`, citing `FND-074922`/`GRV-047551`/`GRV-049053`), `Buffer::slice` is declared `inline` inside `Buffer` (`L279`), so omitting `inline` on the out-of-class definition (`L379`) preserves C++ ODR inline semantics; compiling and linking two independent C++17 translation units with Apple Clang 21 (`arm64` Darwin, `-O0 -fno-inline`) produced weak external symbols and observed identical `&goldilocks::Buffer::slice` member pointers; assumes Apple Clang 21 C++17 linkage check plus ISO C++ ODR rules. [GRV-052641]
- In `src/public_include/goldilocks/point_448.h` (`L483-525`) and `point_448.hxx` (`L478-500`, `other`, citing `GRV-048056`), `double_scalarmul` outputs one sum `Point` (`scalar1*base1 + scalar2*base2`, with two static C++ overloads including a scalar-first overload), whereas `dual_scalarmul` writes an ordered pair `(a1, a2) = (scalar1*base1, scalar2*base1)` with no scalar-first C++ overload in the inspected range; assumes static C/C++ header inspection. [GRV-052818]
- In `src/shake.c` (`L114-180`, `L186-193`, `L211-240`), `src/include/keccak_internal.h` (`L16-37`), `shake.h` (`L66-81`), and `shake.hxx` (`L58-104`, `other`, citing `FND-074408`/`GRV-050294`), two consecutive positive `goldilocks_sha3_output` reads (or `output` followed by `final`) totaling a fixed SHA3 digest succeed across all 168 splits and consume exactly the original digest byte budget (even the 64-byte SHA3-512 digest fits inside the first 72-byte rate block); assumes a normally initialized fixed-output context after absorption with valid separate output buffers and static source analysis. [GRV-053780]
- In `src/spongerng.c` (`L149-184`), `spongerng.h` (`L39-58`), and `spongerng.hxx` (`L47`, `L61-72`, `other`, citing `GRV-049960`/`GRV-049714`), `goldilocks_spongerng_init_from_dev_urandom` requests 64 bytes whereas the C++ `SpongeRng` default constructor requests 32 bytes; against a simulated 16-byte-per-read source, the common initializer loops on `min(remaining, 128)` and stops at zero after 4 reads (`64, 48, 32, 16`) and 2 reads (`32, 16`) respectively with no extra read; assumes static source trace against a 16-byte-per-read fixture. [GRV-054159]
- In `src/spongerng.c` (`L149-184`), `spongerng.h` (`L38-59`), and `spongerng.hxx` (`L66-73`, `other`, citing `FND-074406`/`FND-080658`), `goldilocks_spongerng_init_from_file` (`L162`) performs the sole `open(file, O_RDONLY)` call in `spongerng.c` without `O_CLOEXEC` or `O_NOFOLLOW` and closes `fd` before return (`L168`, `L174`); plain `O_RDONLY`/symlink following is already filed in non-member `FND-080658`, leaving `O_CLOEXEC` omission as a bounded multithreaded `fork+exec` hardening gap; assumes static source audit. [GRV-054237]
- In `src/public_include/goldilocks/spongerng.hxx` (`L25-95`), `spongerng.h` (`L22-28`), and `secure_buffer.hxx` (`L135-152`, `claim-survived`, citing `FND-074406`/`GRV-047551`), both `goldilocks::SpongeRng` (`L92-95`, under `private:`) and base `Rng` (`L141-144`) delete copy construction and copy assignment (`= delete` under C++11+, private unimplemented pre-C++11), and user-declared destructor plus copy operations implicitly suppress C++11 move operations, preventing accidental PRNG state duplication; assumes static C++ header inspection. [GRV-054294]
- In `src/public_include/goldilocks/spongerng.hxx` (`L50-73`), `src/spongerng.c` (`L149-184`), `spongerng.h` (`L38-59`), and `common.h` (`L95-100`, `other`, citing `FND-080658`/`FND-074406`/`GRV-049960`/`GRV-047551`), the C++ `SpongeRng` file constructor (`L67-73`) adds no file-type or path validation and delegates directly to `goldilocks_spongerng_init_from_file`, so FIFO blocking and `EISDIR` behavior match `FND-080658` while surfacing failure via `RngException(errno)` instead of a C status code; assumes static source inspection. [GRV-054397]
- In `src/public_include/goldilocks/ed448.h` (`L157-232`), `ed448.hxx` (`L262-328`), `common.h` (`L29-33`), and `src/eddsa.c` (`L266-328`, `claim-survived`, refining `GRV-063286`, citing `GRV-061943`/`GRV-048625`/`FND-074063`/`FND-073476`), `ed448.h` omits `GOLDILOCKS_WARN_UNUSED` on its three `goldilocks_error_t` functions (while `point_448.h` 7/7, `spongerng.h` 2/2, `ed448.hxx` 2/2, and `point_448.hxx` 6/7 — omitting only `invert_elligator` at `L535` — carry it, and `shake.h` omits it); the omission appears accidental, and exhaustive repository search confirms zero in-tree C, C++, test, benchmark, or Python callers discard those return values; assumes static repository-wide source inspection without compilation. [GRV-063831]

## Unverified boundaries

- **Verification without upstream C/C++ compilation on 37 of 40 records and incomplete ISA/compiler coverage for constant-time disassembly:** Only `[GRV-064311]` (AArch64 `gcc 14.2.0` / `clang 19.1.7`), `[GRV-064529]` (`x86_64` `gcc 14.2.0`), and `[GRV-052641]` (Apple Clang 21 C++17 `Buffer::slice` linkage) compiled or disassembled upstream C/C++ code; the remaining 37 records rely on static source reading, algebra, or executed clean-room Python/JS models. `clang` builds on `x86_64`, 32-bit `arch_32` / `arch_arm_32` / `arch_neon` object code (`[GRV-064311]`, `[GRV-064529]`, `[GRV-054765]`), and compiled `src/elligator.c` `MAP` (`[GRV-061235]`) and `constant_time_lookup`/`constant_time_insert` (`[GRV-053375]`) assembly remain unverified across toolchains.
- **Unexecuted upstream test suites and unpinned submodule/test files:** `[GRV-053532]` confirmed `T`-coordinate checks in `test/test_goldilocks.cxx` (deterministic `SpongeRng` seed) and the `deps/decaf448.zig` submodule by static reading and a Python model only, without building or running either test suite; `[GRV-054205]` verified `GEN/goldilocks_tables.c` generation by clean-room Python simulation without executing the autotools build.
- **Out-of-contract callers and modified-build configurations:** `[GRV-054812]` and `[GRV-062347]` depend on in-contract limb headroom (`arch_32` `< 2^29`, 64-bit `<= 2^60`), `[GRV-062603]` holds only for `point_valid` inputs (manually constructed invalid structs such as `(1, 0, 1, 0)` break `p->t == 0 <=> point_eq(p, identity)`), `[GRV-051327]` leaves non-default `COMBS_S` redefinitions (`s = 0` wrapping `s - 1` in release builds without `assert`) outside the pinned build, and `[GRV-053780]` assumes normally initialized fixed-output SHA3 contexts with non-overlapping buffers.
- **External/downstream caller impact of header attributes, `O_CLOEXEC`, and upstream C++ wrappers:** `[GRV-063831]` verified zero status-dropping callers inside `otrv4/libgoldilocks` without auditing external downstream callers of `ed448.h` (or `shake.h`), `[GRV-054237]` and `[GRV-054397]` leave multithreaded `fork+exec` `O_CLOEXEC` exposure and downstream caller handling of `SpongeRng` exceptions/symlinks to external integration checks (alongside non-member `FND-080658` and `FND-074406`), `[GRV-052214]` did not assess downstream reachability of the five C++ wrapper items retained in `libdecaf` v1.0.5, and `[GRV-084542]` leaves downstream Ed448 verification impact of `y = +-1` rejection to non-member `FND-079155`.
