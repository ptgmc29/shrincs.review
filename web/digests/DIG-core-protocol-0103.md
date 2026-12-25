---
id: "DIG-core-protocol-0103"
type: "web-digest"
title: "P-448 field code typing and shifts, Decaf448 interfaces, P-521 multipliers, and signature-vector coverage"
summary: "Digest of 40 R4 records: 1 accepted low finding on Bouncy Castle NAF digits for negative scalars, 1 refuted finding, and 38 accepted graveyard records on Fiat-Crypto P-448 typing, shifts and barriers, Decaf448 and Schnorr448 interfaces, P-521 multipliers, and SHRINCS signature vectors."
authors: [80006453]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
task: "TASK-942273"
lease: "LSE-188783"
baseline: "R4"
stratum: "core-protocol"
targets:
  - "COD-bip-vectors-signatures"
  - "COD-ext-fiat-crypto-p448"
  - "COD-ext-bc-java-p521-secp521r1"
  - "COD-ext-botan-p521-pcurve"
themes:
  - "signature-vector-coverage"
  - "stateful-verification-inputs"
  - "bc-java-wnaf-negative-scalars"
  - "p521-scalar-recoding"
  - "fiat-crypto-p448"
  - "signed-right-shift"
  - "carry-bit-type"
  - "sanitizer-instrumentation"
  - "value-barrier-cmovznz"
  - "stack-residency"
  - "decaf448-interfaces"
  - "goldilocks-scalarmul"
links:
  - type: "about"
    target: "COD-bip-vectors-signatures"
  - type: "about"
    target: "COD-ext-fiat-crypto-p448"
  - type: "about"
    target: "COD-ext-bc-java-p521-secp521r1"
  - type: "about"
    target: "COD-ext-botan-p521-pcurve"
  - type: "cites"
    target: "FND-161592"
inputs_merkle_root: "1d0c4772d025dd81660e3fee6b7f5fcd837b79d1fec25a1eafe084230c88a788"
records:
  - id: "FND-161592"
    sha256: "df6ad3d09ce6359c19f82922bb9c242c44fcefcefef110dcf04f1b37b33867d5"
    state: "accepted"
    severity: "low"
  - id: "FND-161879"
    sha256: "d108bf494d409c8cca16f9f572a347d68b6d4511697d6f806f3145e279b50912"
    state: "refuted"
    severity: "low"
  - id: "GRV-060961"
    sha256: "45ee92b08fb165efcf5db5a743aaefe4c020c1b9f4bbd8450b52cdbcb49543a3"
    state: "accepted"
  - id: "GRV-060968"
    sha256: "4d025d69698d11f560481bf354b9a22b1804eade81329f7e347496d62e606c19"
    state: "accepted"
  - id: "GRV-061119"
    sha256: "8fb8931c0309a76049468cb1ab753f2d5672e089d66a4e95ec0a1f9f1e2ed8fa"
    state: "accepted"
  - id: "GRV-061200"
    sha256: "e6134d4a2f34efde63a16606133aab25ea058701d4763ea3a562e1ec71fedc2f"
    state: "accepted"
  - id: "GRV-061242"
    sha256: "c9c9ed07d131832f64f314c6cd66296a8c8a89be6e8fbf3b2a82c3591628c600"
    state: "accepted"
  - id: "GRV-061255"
    sha256: "f0a56ac60a112fcb1a4f6c7206d2138c6fc5e70f54c154c4ac1dd1245685630f"
    state: "accepted"
  - id: "GRV-061266"
    sha256: "a5af0ebf6aaf948e125905394696bf0dd347a45cc96c251002f72b2964da1a6a"
    state: "accepted"
  - id: "GRV-061280"
    sha256: "b1e36ff7a9c858f62ea123a0d52012326fc21b4bebb822cdb0472244ecbd3173"
    state: "accepted"
  - id: "GRV-061327"
    sha256: "ae9290b2ef4cde486352838b1491b3509e26f3e77def9a2a951f6bf1b7e24f38"
    state: "accepted"
  - id: "GRV-061392"
    sha256: "87f8775615dba8e060c0c196376c48f67015557fcc8f06e573a3697b4ec86325"
    state: "accepted"
  - id: "GRV-061581"
    sha256: "9af261093c62b24d753598c5b4202f14a8291102252e5ee778eab67dcd0da3aa"
    state: "accepted"
  - id: "GRV-061589"
    sha256: "fce7f7cf9734973de0653020cf5006a790cff268a532bb0982e0d929a0cf9192"
    state: "accepted"
  - id: "GRV-061593"
    sha256: "ebdfca40b7ebaca33878cb4245b64e50cd4ee0273400b468c6d6c15abb0a09b6"
    state: "accepted"
  - id: "GRV-061614"
    sha256: "89e902d0974d7a928e4b00f6eab598b4fe735756ca20e7c694542e9d5f80935d"
    state: "accepted"
  - id: "GRV-061624"
    sha256: "39ab65c13791207bf6e545031336d18c4aea2ae243d8fafa2a23b457f0dcbc5f"
    state: "accepted"
  - id: "GRV-061652"
    sha256: "e659f7ae0751c4f81e0d5a3671b64efde01f8e3cbe38c605785130c35b779d9c"
    state: "accepted"
  - id: "GRV-061702"
    sha256: "6002ac32077055c5786db7f74853c132f8a49428850b584b7fa52e94dbaf902e"
    state: "accepted"
  - id: "GRV-061755"
    sha256: "0b997ef372fe79f3ff272fb5a0153eb6c0203537a4fa0816b8fc848295b52a72"
    state: "accepted"
  - id: "GRV-061816"
    sha256: "afc8e6626a7567665ff774f238e61df0e25d6d6f0df3333b35aaac1dad54464f"
    state: "accepted"
  - id: "GRV-061878"
    sha256: "1315d72cbdcc2abf9b9e8af8736397774cbebd59e6b80ec999adbf4ee8e4ff13"
    state: "accepted"
  - id: "GRV-061881"
    sha256: "b330c815be0b36ef7a4ddf7d3f84767e219e6f2e8180f489d5d8dc54f6185998"
    state: "accepted"
  - id: "GRV-061895"
    sha256: "007f26d89b0f1d625209165a1d6ba01659904e0a529a852b9a9520569c250f46"
    state: "accepted"
  - id: "GRV-061906"
    sha256: "dd0f33d785ebf8af2c6742c898e5131aac8ad5af9d8da96bd1438f5666c162c2"
    state: "accepted"
  - id: "GRV-061943"
    sha256: "1568bcff0515c469e2f51e849c6f814d1319b3fd0ba8ac5b654b5c5ba4e2b2ab"
    state: "accepted"
  - id: "GRV-062023"
    sha256: "988e78a9f27ece2b6f20d7edd4f3c5161a5c95e4040631ed6f53f28a33e5a8fe"
    state: "accepted"
  - id: "GRV-062056"
    sha256: "e3f4850312d6e89f9bb740210af6adc483a4b93ec860463d53e0ac689894824f"
    state: "accepted"
  - id: "GRV-062065"
    sha256: "44db1b9568dc4dac71ecb90aca98b9f384925784d50f86735adb571ea59a9b38"
    state: "accepted"
  - id: "GRV-062221"
    sha256: "872a3f89d33741c0eecc4faaa519ea3168557d6203cbad5b2d0ef715bdff4a6f"
    state: "accepted"
  - id: "GRV-062241"
    sha256: "f2ab59677a7145fc7835abcefa9e19cc6d682fff2add8a284567c1bdf186e19e"
    state: "accepted"
  - id: "GRV-094016"
    sha256: "4050201330d8f8a44e57451c6526086a4d93a23e211ba3a7722ba506df8c78e1"
    state: "accepted"
  - id: "GRV-094181"
    sha256: "eca26cbe4b08baf10567a9c46bb1b1e465f37ef7c813ea6a122ec5b414d00729"
    state: "accepted"
  - id: "GRV-100448"
    sha256: "8455de954c5702e2a99408d598ddc4055d759b745ea814df138f89509eade1a4"
    state: "accepted"
  - id: "GRV-100475"
    sha256: "f578432db8306449c5a31cdc7a4473dfd0e76397a1ca7c323afdbe47be59b715"
    state: "accepted"
  - id: "GRV-100499"
    sha256: "e62eadd961dbc20fb2bf6a0fad3df79e1c4f3236b4298190d2a2b66d586e2e5d"
    state: "accepted"
  - id: "GRV-101055"
    sha256: "68059c074b6201cfe1154ea16cef8b113e58259aed0851ccf520b7c845de8a79"
    state: "accepted"
  - id: "GRV-101068"
    sha256: "86861451182ec53f8980741dcd363949cdbaf0925a91b6b8578786b4343f41e2"
    state: "accepted"
  - id: "GRV-101143"
    sha256: "c0a47a1901ceb9d52bfec10b93e1ab85821c5de427bfcdff3745db60693d9b15"
    state: "accepted"
  - id: "GRV-105569"
    sha256: "872c9efc0557831cd3ff5c78835553e22e31818485b2f3216b989a0d694d035c"
    state: "accepted"
---
## Scope

This digest covers the 40 merged records of its manifest, all at baseline R4: 2 findings and 38 `accepted` graveyard records.

- 4 graveyard records have the subject `COD-bip-vectors-signatures`, the target named by the task. They concern `tools/gen_test_vectors.py` and `vectors/signatures_valid.csv` at `PIN-R4-bip-vectors` and the stateful verification path of `impl/shrincs.py` at `PIN-R4-bip-impl`.
- 2 findings and 4 graveyard records concern the P-521 code of Bouncy Castle at `PIN-EXT-ext-bc-java-p521`: [FND-161592] is `accepted` at `low`; [FND-161879] is `refuted` and is kept out of the confirmed discrepancies.
- 1 graveyard record concerns the P-521 field element of Botan at `PIN-EXT-ext-botan-p521`.
- 29 graveyard records have the subject `COD-ext-fiat-crypto-p448`. They concern the generated P-448 field files `fiat-c/src/p448_solinas_32.c` and `fiat-c/src/p448_solinas_64.c` at `PIN-EXT-ext-fiat-crypto` and, where a question reached past field arithmetic, the Goldilocks point code at `PIN-EXT-ext-libdecaf` and the Decaf448 and Schnorr448 code at `PIN-EXT-ext-schnorr448`.
- Reason codes of the 38 graveyard records: 23 `claim-survived`, 7 `already-known`, 6 `other`, 2 `wrong-assumption`.
- Kinds of evidence, by the records' own titles, summaries and method notes: at least 9 graveyard records compiled code or ran arithmetic ([GRV-060968], [GRV-061200], [GRV-061266], [GRV-061280], [GRV-061593], [GRV-061816], [GRV-061878], [GRV-094181], [GRV-101068]); the rest are source readings or derivations. [GRV-062221] states that its spill measurement was not made, and [GRV-101068] states that the pinned source was not available to it.
- Seven graveyard records carry no `pins` entry in their front matter ([GRV-060961], [GRV-061119], [GRV-061392], [GRV-061652], [GRV-062056], [GRV-062221], [GRV-101068]).

## Confirmed discrepancies

- **Wrong NAF digits for negative scalars (`low`).** In Bouncy Castle `WNafUtil.java` at commit `bf18de6e`, `generateNaf` and `generateCompactNaf` test only `signum() == 0`, so a negative `BigInteger` scalar yields, without an error, the digits of a different non-negative value: `generateNaf(-3)` returns the digits of 5 and `generateCompactNaf(-6)` those of 10. `generateWindowNaf` is correct for widths 3 to 8, and width 2 delegates to the affected routine. Three reviews judged it valid at `low`; one compiled the pinned methods and found every scalar from -1 to -512 decoded wrongly. [FND-161592]

## Verified invariants

### SHRINCS signature vectors and the inputs of stateful verification

- At R4 the generator `tools/gen_test_vectors.py` still has no valid-signature row for a balanced tree at counter 0 or at counter `2^depth - 1`; the generator file is unchanged from R1 to R4, and the omission is already recorded by the accepted finding `FND-028430`. The record also traces the per-level concatenation order in `fxmss_pubkey_from_sig` for counters 0, 22 and 31 at depth 5. Recorded as already known. [GRV-100448]
- All five stateful rows of the generator pass `opt_rand=None`, and `shrincs_sign` does not use `opt_rand` on the stateful path, so the vectors cannot show that a stateful signature is independent of it. Recorded as already known, with `FND-000154` among the earlier records. [GRV-100475]
- `fxmss_pubkey_from_sig` needs neither `tree_shape` nor `tree_depth`: verification reads the leaf height from the indicator byte and climbs to the fixed root height `FXMSS_HEIGHT = 255`, while shape and depth enter only the signer's secret-chain addresses and leaf traversal. [GRV-100499]
- `vectors/signatures_valid.csv` has 7 columns and none for the grinding counter. The counter is the 2-byte prefix of the FXMSS part of a stateful signature, at offset `17 + ceil(min(depth, 64) / 8)`; a stateless signature has none. Adding a column changes the file's SHA-256, so the fingerprint files would have to change with it. [GRV-105569]

### P-521 scalar multiplication in Bouncy Castle and field reduction in Botan

- No signer or verifier inside Bouncy Castle calls `ECAlgorithms.shamirsTrick`; the internal double-multiplication routes go through `implShamirsTrickWNaf`, which normalizes negative scalars. The record confines the effect of the accepted finding `FND-125874` to external callers. [GRV-094016]
- Every public entry that reaches `WNafUtil.precompute` ends in a curve check of its result (`implCheckResult` in `sumOfTwoMultiplies` and `sumOfMultiplies`, `checkResult` for `ECPoint.multiply`), and the WNaf helper methods are package-private. [GRV-101055]
- For P-521 (width 6, size 522, 87 digits) `ECConstantTimeMultiplier` recodes every valid scalar into 87 odd digits in `[-63, 63]` with a top digit in `{1, 3, ..., 63}` and a table index in `[0, 63]`; shown algebraically and on 2,022 scalars including 1, `n - 1` and `2^521 - 1`. [GRV-094181]
- Because the P-521 group order is prime, no point other than infinity has an odd table multiple below the order equal to infinity, for wNAF widths 2 to 13. An arithmetic check only. [GRV-101068]
- In Botan at commit `4d839c1` no P-521 `FieldElement` path can set the top word `z[2N-1]` of the reduction input: products of canonical values stay below `2^1042` and `from_wide_bytes` is capped at 130 bytes, while that word starts at bit 1056 (32-bit) or 1088 (64-bit). [GRV-101143]

### P-448 field files: the signed right shift and its guard

- In the 32-bit file the right shift of a negative `int32_t` at L97 is implementation-defined in C99 and C11, not undefined, and GCC, Clang and MSVC shift arithmetically; the case of a logical shift is the accepted finding `FND-074746`. Recorded as already known. [GRV-061392]
- The guard at L37-39 of the 32-bit file tests the bit pattern of -1 in preprocessor arithmetic and says nothing about how L97 shifts a negative value; the record's own model gives a borrow of 241 instead of 1 under a logical shift. Recorded as already known. [GRV-061581]
- In the 64-bit file `#if (-1 & 3) != 3` at L37 likewise checks the two's-complement representation only; the shift `x1 >> 56` at L97 is separately implementation-defined in C99 to C17 and arithmetic on GCC, Clang and MSVC. [GRV-061589]
- A second reading of the 64-bit file reaches the same result and adds that the shift is arithmetic by definition in C++20. [GRV-062023]
- The files contain no static assertion on the shift. An assertion proposed in an earlier follow-up tests a `long long` constant shifted by one, whereas the code shifts an `int64_t` by 56, and a constant test establishes one result for one implementation only. [GRV-061652]

### P-448 field files: carry type, additions and subtraction

- `fiat_p448_uint1` is `unsigned char` for every compiler (32-bit file L14-15); only the 128-bit type and the inline attributes are conditional. In `x334 + x292` the one-bit value is promoted to `int` and then `uint32_t`, an ordinary addition. [GRV-061624]
- No backend or command-line flag at the pin produces `_Bool` or a bit-field for the one-bit carry: the C printer always writes `unsigned char`, Rust uses `u8`, Go `uint64`, Java `int`, Zig a native `u1`, and 207 generated files contain neither. [GRV-061755]
- Line 1798 of the 32-bit file lies in `fiat_p448_carry_square`. GCC 16.2 and 15.2.1 and Clang 22.1.8 emit no conditional branch for that function at `-O0` to `-Os` on x86-64 and ARM64, and a probe with the exact types is branch-free on i386 and ARMv7 as well; the whole file does not compile for 32-bit targets, and MSVC was not run. [GRV-061878]
- With Clang's unsigned-overflow instrumentation both additions of the carry step receive a check, and neither wraps for valid arguments. An input that breaks only the 28-bit bound can leave both sums representable, so the instrumentation does not replace a check of the input contract. [GRV-060968]
- All 16 limb subtractions fit for tight inputs, with the smallest margin at index 8. Removing redundant parentheses left result and diagnostics unchanged, while an explicit regrouping introduced an intermediate wrap. [GRV-061266]
- Passing the loose output of `fiat_p448_sub` to `fiat_p448_add` breaks the tight-input contract in the same way on both files: the next `fiat_p448_carry_mul` is already wrong after one such addition. A limb wrap specific to the 32-bit file would need 6 worst-case summands, so there is no failure that only the 32-bit file shows. [GRV-061119]
- The two fallback macros do not select another wide type: on the 32-bit control targets the file is rejected at the first 128-bit typedef with either macro setting, and on the supported targets inlining still happens with the fallback. [GRV-061816]

### P-448 field files: selects, barriers and stack use

- The 64-bit file (1,470 lines) has no C control-flow statement. The names `MAP`, `CT_SELECT` and `CT_ABS` belong to the RFC 9496 pseudocode, not to this file, whose lines 768-775 are inside `fiat_p448_add`; `fiat_p448_selectznz` and `fiat_p448_cmovznz_u64` select through the value barrier. [GRV-060961]
- `fiat_p448_selectznz` in the 32-bit file passes `arg2[i]` and `arg3[i]` by value for every limb, so both loads happen on every call at addresses that do not depend on the condition. [GRV-061327]
- `fiat_p448_value_barrier_u32` (L42-45) is reached only through `fiat_p448_cmovznz_u32`: 16 calls in `fiat_p448_selectznz` and 1 in `fiat_p448_to_bytes`. The multiplication and squaring paths never reach it, the file has no loop, and the `asm` has no memory operand. Reason code `wrong-assumption`. [GRV-061895]
- On arm64 at `-O2` and `-Os` a repeated squaring inlines the 123-local square into a loop with a 128-byte frame; each iteration has one 16-byte spill and two 8-byte reloads, and the frame is reused. [GRV-061280]
- `fiat_p448_carry_mul` in the 32-bit file (L133-1114) declares 482 locals (442 `uint64_t`, 27 `uint32_t`, 11 128-bit, 2 one-bit), 3,822 bytes before optimization, and nothing is zeroized. [GRV-062221]

### Decaf448, Schnorr448 and Goldilocks interfaces

- The Decaf448 key wrappers have alignment 1, size 56 and field offset 0 on AArch64 Linux in Zig, C11 and C++20. The record adds that this does not by itself permit treating an arbitrary buffer as a wrapper object. [GRV-061200]
- In `decaf448.zig` at `af7a0c50`, `Scalar.fromBytesCanonical`, `isZero` and `Element.scalarMulBase` are table-free and branch-free at source level; they are not part of the Fiat-Crypto file the question named. [GRV-061242]
- Built with Zig 0.17.1 in `ReleaseFast` for x86-64 and AArch64, `scalarMul` has only the branch of its fixed 446-iteration loop, and the inlined `Point.ctSelect` and `Scalar.isZero` are branch-free. [GRV-061593]
- Every `Scalar` constructor of `decaf448.zig` returns limbs below the group order, so bits 446 and 447 are zero; only a hand-written limb literal can set them, which no pinned path does. Recorded as already known. [GRV-061614]
- The Schnorr448 C header leaves the identity value of R unmentioned in four places, while the implementation rejects it with `SCHNORR448_ERR_INVALID_SIG` (-100) before the equation check; the documentation gap is the accepted finding `FND-072341`. Recorded as already known. [GRV-061255]
- A representation `(0, 0, z, t)` would satisfy `x1*y2 == y1*x2` against any point, but it is not a point of the curve and `Decode` never returns one; the line the question cited belongs to the RFC 9496 text, and the Fiat-Crypto files have no point or equality code. [GRV-062241]
- C and C++ callers can always fill a transparent struct such as `point_t` or a field element by hand; the Decaf448 C interfaces rely on taking 56-byte encodings and decoding them canonically at each entry point. [GRV-061906]
- In the Booth recoding at libgoldilocks `src/goldilocks.c` L860-862 (and the matching lines of OpenSSL `curve448.c`) `tab` stays in `[0, 31]`, so no signed shift is undefined; `tab ^= invert` converts an unsigned mask to `int`, which is implementation-defined. [GRV-061702]
- Neither Fiat-Crypto file contains `goldilocks_x448`. In the matching libgoldilocks loop the top-bit assignment touches only the selected bit for widths 9 to 448; the pinned width of 448 is within that range. Reason code `wrong-assumption`. [GRV-061881]
- In libgoldilocks `direct_scalarmul` with `short_circuit` false, a failed decode substitutes the base point, so the output receives the scalar times the generator while failure is returned. The header says nothing about the output on failure, and the short-circuit return at L897 skips the `point_destroy` of the normal path. Recorded as already known, with those two additions. [GRV-061943]
- That early return happens before the scalar is read at L899, so the skipped wipe concerns only the decode of the public base, and no pinned caller relies on the wipe at L901. [GRV-062065]

## Unverified boundaries

- **Refuted member.** [FND-161879] (state `refuted`, claimed `low`) reports that Bouncy Castle `ECCurve.checkOrderAndCofactor` bounds only the bit length and accepts a non-positive order or cofactor. Its five reviews split 2 `valid` to 3 `out-of-scope`; the out-of-scope reviews confirm the described behaviour at `bf18de6e` and reject it because the library is a production third-party pin. This digest therefore records no conclusion on it under either heading above.
- **Callers of the affected NAF routines.** [GRV-094016] and [GRV-101055] show that the double-multiplication routes normalize negative scalars and check their results. No member traces which callers inside the library can pass a negative scalar to `generateNaf` or `generateCompactNaf`, the routines of [FND-161592].
- **Vector coverage.** [GRV-100448] and [GRV-100475] restate two known gaps, and [GRV-105569] finds that a grinding-counter column is feasible. Whether the vectors should gain rows for balanced boundary counters, a non-`None` `opt_rand` on the stateful path, or a counter column is a matter for the vector authors; no member tests an implementation against such rows.
- **Use of the output after a failed decode.** [GRV-061943] shows the header is silent, and [GRV-062056] is a recommendation, not a check: it proposes documenting both return modes without turning either the preserved buffer or the substituted value into a promise. What a caller may rely on remains undocumented at the pin.
- **Signed shift on other implementations.** [GRV-061392], [GRV-061581], [GRV-061589], [GRV-062023] and [GRV-061652] agree that the guard does not test the shift and that the result is arithmetic on GCC, Clang and MSVC. No member compiles either file for an implementation with a logical shift of negative values; the consequence there is known only from the model in [GRV-061581] and from `FND-074746`.
- **Stack contents.** [GRV-061280] measured one loop on arm64, and [GRV-062221] counted declarations but did not measure spills. How many bytes of the 482 locals of `fiat_p448_carry_mul` reach the stack under optimization, and on which targets, is open.
- **Native 32-bit builds.** [GRV-061816] and [GRV-061878] meet the same limit: the 32-bit file is rejected where the 128-bit type is missing, so results for i386 and ARMv7 come from a probe with the same types, not from the file.
- **Arithmetic without the source.** [GRV-101068] is a computation on the group order and states that the pinned Bouncy Castle checkout was not available to it; it does not show how the library builds or uses its table.
- **Records without a pin entry.** The seven records listed under Scope cite files and lines in prose only.
- **Composition of this manifest.** Only four members concern the task's named target. This digest supports no statement about the signature vectors beyond those four records.
