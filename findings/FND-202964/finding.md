---
id: "FND-202964"
type: "finding"
title: "On ARC GCC builds without a multiplier, secret-key products run libgcc loops whose length follows the key"
summary: "GCC 13.3 arc-elf multilibs em, em4, arc600, arc601 (and _norm) have no multiply instruction, so libsecp521r1 p521_mul64 and modinv32 products become __muldi3 calls whose lib1funcs.S loops stop when an operand runs out of set bits. Schnorr signing time follows secret key bit lengths."
authors: [261497626]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "claude-fable-5-2"
      tool: "claude-code"
      role: "independent gate verification"
    - model: "gemini-neon-medium"
      tool: "antigravity"
      role: "independent cross-check review"
created: "2026-12-23T16:27:20Z"
updated: "2026-12-23T16:27:20Z"
license: "MIT"
baseline: "R4"
task: "TASK-142111"
lease: "LSE-237878"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-field-safegcd"
finding_type: "impl-bug"
claimed_severity: "medium"
finder_confidence: 0.7
severity_argument: "policy/severity.yaml (severity-4) medium row: 'A measurable loss of security margin that keeps the property intact'. This is the row and level under which the same mechanism on other targets was accepted: FND-125301 (GCC Cortex-M0 __aeabi_lmul), FND-129080 (RV32I __muldi3/__mulsi3) and FND-150413 (AVR libgcc multiply routines), all accepted at medium on this pin. The pin has constant_time_claim: true and is kept in review scope by the out_of_scope third-party-zero-days entry, so timing-on-non-ct-pins does not apply. The affected code paths are in-scope secret paths (Schnorr signing including adaptor presign, keypair creation, keypair tweak), and the affected configurations are multilibs that GCC builds and ships for every arc*-*-elf* toolchain. Signatures stay correct and no key recovery is shown, so it is not high. It is narrower than the siblings in one respect: the default CPU (hs38_linux) and the multiplier multilibs are not affected."
claim: "In rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258, p521/README.md lines 65-71 lists constant-time scalar arithmetic and modinv32 as constant-time secret paths. When the library is built with GCC 13.3.0 for an arc-elf multilib whose CPU has no multiplier (-mcpu=em, em4, arc600, arc600_norm, arc601, arc601_norm), every 32x32->64 product in p521_mul64 (p521/src/scalar_impl.h lines 118-121) and in p521_modinv32_update_de_30 / update_fg_30 (p521/src/modinv32_impl.h lines 308-309, 314-315, 322-323, 377-378, 385-386) can only be emitted as a call to libgcc __muldi3, because arc.md gates mulsi3, mulsidi3 and umulsidi3 on TARGET_ANY_MPY and has no muldi3 pattern. The ARC asm __muldi3 calls __umulsidi3 and __mulsi3, whose no-multiplier loops run until the operand's remaining bits are zero. In p521_scalar_mul(&s, &e, &sk) during Schnorr signing (p521/src/modules/schnorrsig/main_impl.h line 66, adaptor presign line 179) e is public, so each product's run time depends on the bit length (and in one operand order also the bit pattern) of a secret 32-bit key half, contrary to the README claim."
assumptions:
  - "libsecp521r1 is built for a 32-bit ARC target with arc-elf GCC 13.3.0 and linked with one of the no-multiplier multilibs em, em4, arc600, arc600_norm, arc601 or arc601_norm. GCC has no __int128 on 32-bit ARC, so SECP256K1_WIDEMUL_INT128 is not defined and scalar_impl.h lines 16-21 select modinv32 and the 32-bit branch of p521_mul64."
  - "The -mcpu=hs multilib (baseline ARCv2 HS ISA, no MPY option) is affected by the same code, but shipped HS cores normally include the multiplier, so it is listed only as a baseline-ISA multilib. The default CPU hs38_linux (FL_MPYOPT_9) and the multilibs whose CPU has MPY or MUL64 (arcem, em4_dmips, archs, hs34, hs38, hs4x*, arc600_mul64, arc601_mul64) are not affected. The arc600_mul32x16 and arc601_mul32x16 multilibs were not analysed. em_mini (RF16) is excluded because its asm __muldi3 is compiled out (lib1funcs.S line 239)."
  - "An observer can measure the execution time (or power or EM trace) of Schnorr signing, adaptor presigning, keypair creation or keypair tweak on the device."
  - "No ARC toolchain is installed on the machine used and none was downloaded, so the library was not compiled or disassembled for ARC and nothing was run on ARC hardware or a simulator. The libcall lowering is read from GCC's arc.md and the loop counts come from a self-written python3 -I model of lib1funcs.S."
  - "ECDSA and ECDH are out of this pin's review scope and are not relied on. scalar_inverse is not used for the impact argument."
evidence: "External evidence (not a pinned repository): gcc-mirror/gcc tag releases/gcc-13.3.0 (tag object 953536524a198efa932ee2cccf5d29d4fc1d24f3), files fetched with the GitHub API and hashed with git hash-object. gcc/config/arc/arc.md (blob c51ce173) lines 2139-2143 mulsi3, 2368-2372 mulsidi3 and 2578-2582 umulsidi3 all have condition TARGET_ANY_MPY, and no muldi3 pattern exists. gcc/config/arc/arc.h (blob c3756394) lines 1592-1601 define TARGET_MPYW, TARGET_MULTI, TARGET_MPY and TARGET_ANY_MPY (MPY, MUL64 or MUL32x16 needed); lines 36-37 make hs38_linux the default CPU. gcc/config/arc/arc-opts.h line 85 sets DEFAULT_arc_mpy_option -1 and gcc/config/arc/arc.cc (blob 50d89c24) lines 1398-1418 set the multiplier options only from the CPU flags and arch default flags. gcc/config/arc/arc-cpus.def (blob 8f2d806f) lines 51, 54, 60, 69, 70, 73, 74 (em 0, em4 FL_CD, hs 0, arc600 FL_BS, arc600_norm FL_BS|FL_NORM, arc601 0, arc601_norm FL_NORM) carry no FL_MPYOPT, FL_MUL64 or FL_MUL32x16; line 64 gives hs38_linux FL_MPYOPT_9. gcc/config/arc/arc-arches.def (blob d0e8072f) lines 41-49: default flags are 0 for arcem and arc6xx and FL_CD|FL_ATOMIC|FL_BS|FL_NORM|FL_SWAP for archs. gcc/config/arc/arc-c.def (blob 1ee74411) line 27 __ARC_NORM__ (TARGET_NORM), line 28 __ARC_MUL64__ (TARGET_MUL64_SET), line 34 __ARC_BARREL_SHIFTER__, line 37 __ARC_MPY__ (TARGET_MPY). gcc/config/arc/t-multilib (blob 61234d5d) line 24 lists all of these CPUs in MULTILIB_OPTIONS; gcc/config.gcc (blob c3b73d05) lines 1235-1237 use arc/t-multilib for arc*-*-elf*. libgcc/config/arc/t-arc (blob 98fc10ac) line 24 LIB1ASMFUNCS includes _mulsi3 _umulsidi3 _muldi3; libgcc/config.host lines 464-465. libgcc/config/arc/lib1funcs.S (blob 6433d33a): __muldi3 lines 244-291 (little-endian lines 245-266) calls __umulsidi3(a_lo, b_lo) at line 251, __mulsi3(a_lo, b_hi) at line 256 and __mulsi3(b_lo, a_hi) at line 260. __umulsidi3 no-multiplier branch lines 207-230 loops with bbit1.d (line 213), breq r0,0 (line 217), bbit0.d r0,1 (line 220) and brne.d r0,0 (line 225), so it runs once per bit of its first operand up to the top set bit and takes a shorter path on 0 bits. __mulsi3 lines 92-104 (__ARC_NORM__: hs, arc600_norm, arc601_norm) sets lp_count from norm of the operand, so the lpnz loop runs bit-length times; lines 105-125 (barrel shifter, arc600) and lines 126-142 (em, em4, arc601) loop with bne.d (lines 122, 139) until the shifted operand is zero. libgcc is built without -Os, so the -Os variant at lines 143-157 is not used. Pinned library lines and the model are in the body and in evidence/."
evidence_receipts:
  - claim: "p521_mul64 (scalar_impl.h 118-121) and modinv32 update_de_30/update_fg_30 compute 32x32->64 products with C multiplies; on a target without SECP256K1_WIDEMUL_INT128 these are the code used."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read at the pinned blobs. No ARC compile or disassembly was done because no ARC toolchain is installed; the libcall lowering is inferred from GCC 13.3.0 arc.md."
  - claim: "With e public, each secret 32-bit key half drives at least one lib1funcs.S loop whose count is its bit length; modelled scalar_mul totals vary with sk (e.g. em: 20 to 291 distinct counts over 2000 keys)."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Instruction counts from a self-written python3 -I model of lib1funcs.S, not cycles and not measured on ARC hardware or a simulator."
    evidence_path: "findings/FND-202964/evidence/arc_count.py"
prior_art: "Prior-art index of all 9377 findings (path and keyword query plus a regex over every title and claim for Synopsys, ARC, ARCv2, ARC EM, ARC HS, ARC600, ARC601, ARC700, arc-elf, ARCompact, lpnz, DesignWare): no ARC record. MCP duplicate_check: duplicate false, nearest FND-170676 at 0.234. MCP search_open_issues for ARC/arc600/Synopsys: none. Open and closed PRs searched for ARC, Synopsys, arc600, ARC EM, arc-elf and lib1funcs: no ARC finding (lib1funcs hits are reviews of other targets). The same mechanism is accepted on other targets: FND-125301 (Cortex-M0), FND-129080 (RV32I) and FND-150413 (AVR), all medium. Related in-review records cover further ISAs: FND-170676 (OpenRISC), FND-170781 (SH-1), FND-199844 (MicroBlaze), FND-200396 (LatticeMico32), FND-201255 (CRIS), FND-197147 (C-SKY), FND-191575 (SPARC V7). This record differs by target: GCC's ARC port has its own arc.md gating and its own lib1funcs.S loops, which no record has examined."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "105-127"
    symbol: "p521_mul64, 32-bit branch with p00/p01/p10/p11 products at L118-121; modinv32 selection at L16-21"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L105-L127"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "288-296"
    symbol: "p521_scalar_mul calls p521_mul_acc(prod, 18, a->d, 9, b->d, 9) at L296 (p521_mul_acc calls p521_mul64 at L136)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L288-L296"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "288-323"
    symbol: "p521_modinv32_update_de_30 signed products at L308-309, L314-315, L322-323"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L288-L323"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "368-386"
    symbol: "p521_modinv32_update_fg_30 signed products at L377-378, L385-386"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L368-L386"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "61-66"
    symbol: "secp521r1_schnorrsig_sign: ecmult_gen of nonce, ge_set_gej (L61-62), p521_scalar_mul(&s, &e, &sk) (L66); adaptor presign L164, L170, L179"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L61-L66"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "113-116"
    symbol: "p521_ge_impl_set_gej calls p521_fe_inv on Z (L116)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L113-L116"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "369-374"
    symbol: "p521_fe_impl_inv calls p521_modinv32 (L374)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L369-L374"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "52-105"
    symbol: "keypair_create calls secp521r1_ec_pubkey_create_helper (L52); keypair_tweak_add runs ecmult_gen of the tweaked secret and ge_set_gej (L104-105)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L52-L105"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "600-606"
    symbol: "secp521r1_ec_pubkey_create_helper: ecmult_gen of the secret key (L605) then ge_set_gej (L606)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L600-L606"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "65-71"
    symbol: "Constant-time secret paths: 21x25 field, modinv32, constant-time scalar arithmetic"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L65-L71"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
    note: "Constant-time behaviour of scalar and modinv32 products on no-multiplier ARC GCC multilibs."
  - type: "cites"
    target: "FND-125301"
    note: "Accepted medium: same pin, GCC Cortex-M0 __aeabi_lmul in p521_scalar_mul and modinv32. This record covers GCC's ARC port and its own lib1funcs.S loops."
  - type: "cites"
    target: "FND-129080"
    note: "Accepted medium: same pin, RV32I __muldi3/__mulsi3. Same class of mechanism, different target and helper code."
  - type: "cites"
    target: "FND-150413"
    note: "Accepted medium: same pin, AVR libgcc multiply routines on modinv32 and scalar_mul. Different target."
  - type: "cites"
    target: "FND-201255"
    note: "In review: CRIS lib1funcs helpers; its follow-up asks which other ports have value-dependent multiply helpers. ARC is one."
follow_ups:
  - title: "Do p521_fe_mul_inner field products also call ARC __muldi3 on no-multiplier multilibs during nonce ecmult_gen?"
    question: "On arc-elf GCC 13.3.0 multilibs em, em4, arc600 and arc601 (no multiplier), the (uint64_t)a[i] * b[j] products in p521/src/curves/secp521r1_field_mul.h have no multiply pattern either. Does every field multiply and square in p521_ecmult_gen of the secret nonce then run the operand-length lib1funcs.S loops, and does the comb's projective blinding remove the link between those loop counts and the nonce?"
    why: "If field products are affected too, the leak reaches the nonce through ecmult_gen, not only the key through scalar_mul, and the blinding argument decides whether that adds anything."
    targets: ["COD-ext-libsecp521r1-scalar-group-ecmult", "IMP-ext-libsecp521r1"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
  - title: "Does a constant-time 16x16 split multiply in p521_mul64 and modinv32 remove all libgcc calls on ARC em and arc601?"
    question: "Replace each 32x32->64 product in p521_mul64 (p521/src/scalar_impl.h) and modinv32 update_de_30/update_fg_30 with a portable product built from 16-bit halves. On arc-elf GCC 13.3.0 -mcpu=em and -mcpu=arc601, which have no 16x16 multiply either, does the result still call __mulsi3, and if so which multiply form, if any, keeps these paths free of operand-dependent loops?"
    why: "A fix has to avoid libgcc's loops on cores without any multiply instruction; a 16-bit split that still calls __mulsi3 would not help, so the remedy needs to be confirmed for this target class."
    targets: ["COD-ext-libsecp521r1-field-safegcd", "IMP-ext-libsecp521r1"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

The library's p521/README.md, lines 65-71, lists "Constant-time secret paths", naming the 21x25 field, the 32-bit modular inverse and constant-time scalar arithmetic.

## The issue

This is about libsecp521r1 built for Synopsys ARC processors, not about SHRINCS itself. When GCC 13.3 targets an ARC core without a multiply instruction (the em, em4, arc600 and arc601 library variants it ships), every 32 by 32 bit product in the scalar multiply and the modular inverse becomes a call to a library routine. That routine multiplies by shift and add and stops as soon as the remaining operand bits are zero, so its run time follows the operand. In Schnorr signing the key is one operand.

## Does it matter

Signing time then depends on the bit lengths of the secret key's 32-bit halves, which breaks the README's constant-time promise on these builds. Signatures remain correct. The default ARC configuration and cores with a multiplier are not affected.

## What would fix it

Use a branch-free multiply for these products on cores without a multiplier (a fixed-length shift-and-mask loop), or document that such ARC builds are not constant-time and reject them at build time.

## Words I introduce

- shift and add: multiplying by testing one bit of an operand at a time and adding the other operand when the bit is set.
- library variant: one of the per-CPU builds of GCC's runtime support library (libgcc) that the compiler selects with -mcpu.

## Detailed write-up

### Scope

In scope and relied on: Schnorr signing (secp521r1_schnorrsig_sign), adaptor presigning (secp521r1_adaptor_presign), keypair creation (secp521r1_keypair_create) and keypair tweak (secp521r1_keypair_tweak_add). ECDSA and ECDH are outside this pin's review scope and are not relied on. The claim is deliberately narrow: only the no-multiplier ARC multilibs listed below are affected, the default CPU is not.

### Which multilibs

GCC 13.3.0 builds libgcc for every CPU in gcc/config/arc/t-multilib line 24 when configured for arc*-*-elf* (config.gcc lines 1235-1237). For these CPUs TARGET_ANY_MPY is false (arc-cpus.def rows carry no multiplier flag and the arch default flags add none):

| -mcpu | arc-cpus.def line | __mulsi3 variant in lib1funcs.S | __mulsi3 loop count follows |
|---|---|---|---|
| em | 51 | lines 126-142 (no barrel shifter, no NORM) | bit length, 3 bits per iteration |
| em4 | 54 | lines 126-142 | bit length, 3 bits per iteration |
| arc601 | 73 | lines 126-142 | bit length, 3 bits per iteration |
| arc600 | 69 | lines 105-125 (barrel shifter) | position of the top set bits, about 4 bits per iteration |
| arc600_norm | 70 | lines 92-104 (NORM, lpnz) | exact bit length |
| arc601_norm | 74 | lines 92-104 | exact bit length |
| hs (baseline-ISA multilib only) | 60 | lines 92-104 (TARGET_NORM is set for HS) | exact bit length |

Shipped HS cores normally have the multiplier option, so hs is listed only as a baseline-ISA multilib. Not affected: hs38_linux (the default CPU, arc.h lines 36-37, FL_MPYOPT_9 at arc-cpus.def line 64) and the CPUs with MPY or MUL64 (arcem, em4_dmips, archs, hs34, hs38, hs4x*, arc600_mul64, arc601_mul64), which get multiply instructions from arc.md and the multiplier paths of lib1funcs.S. The *_mul32x16 variants were not analysed. em_mini is excluded because lib1funcs.S line 239 compiles the asm __muldi3 out under RF16.

The __umulsidi3 no-multiplier loop (lib1funcs.S lines 207-230) is the same for all of the CPUs above: one iteration per bit of its first operand up to the top set bit, with a shorter path for 0 bits, so it follows both the bit length and the bit pattern.

### Lowering

arc.md has mulsi3, mulsidi3 and umulsidi3 expanders only under TARGET_ANY_MPY and no muldi3 pattern, so a 64-bit product is a call to __muldi3 (t-arc line 24 takes the asm version). The ARC __muldi3 (lines 244-291) computes __umulsidi3(a_lo, b_lo) + (__mulsi3(a_lo, b_hi) + __mulsi3(b_lo, a_hi)) << 32. Every __mulsi3 call loops over its first argument even when the other argument is 0, so both low words drive a loop whatever the high words are.

### Leak model for p521_scalar_mul(&s, &e, &sk)

p521_mul_acc(prod, 18, a->d, 9, b->d, 9) calls p521_mul64(a[i], b[j]) with a = e (public challenge) and b = sk (secret key). p521_mul64 splits both into 32-bit halves and forms four products (uint64_t)x * y with x a half of e and y a half of sk. For one product, __muldi3(x:0, y:0) runs:

- if GCC passes e's half first (source order): __umulsidi3(x, y) and __mulsi3(x, 0) loop over the public half; __mulsi3(y, 0) loops over the secret half. Secret leak: the bit length of each sk half (granularity per the table above).
- if GCC passes sk's half first: __umulsidi3 loops over the secret half (bit length and bit pattern, so popcount affects time), and __mulsi3(y, 0) also loops over it (bit length); the public half drives the other __mulsi3.

The libcall operand order was not checked by compiling, so both cases are stated. In either case each secret 32-bit key half drives at least one loop whose count is its bit length. About half of uniformly random 32-bit halves are shorter than 32 bits.

### modinv32 products

update_de_30 and update_fg_30 compute (int64_t)u * di and similar signed products. Both operands are sign-extended to 64 bits before the __muldi3 call; a negative operand has bit 31 set and runs the full loop, a small positive one runs a short loop. The operands are transition-matrix entries and limbs derived from the value being inverted. In signing and keypair creation that value is the Z coordinate of ecmult_gen's output for the secret nonce or key (group_impl.h line 116, field_21x25_impl.h line 374). The comb blinds the projective coordinates, so this leg is a secret-dependent but randomized intermediate; the impact argument rests on the scalar_mul leg above, and this leg is reported only as a second affected constant-time path.

### Own model

A self-written model (evidence/arc_count.py, run with python3 -I, output evidence/out.txt) counts executed instructions in the lib1funcs.S paths above. It is a model of the source text, not a measurement: no ARC toolchain, simulator or hardware was available, and none was downloaded. Results for scalar_mul with one fixed random e and 2000 random sk (324 __muldi3 calls per product pass):

| multilib group | sk half passed first | min | max | distinct totals | corr with sum of sk-half bit lengths |
|---|---|---|---|---|---|
| em, em4, arc601 | no | 115434 | 118314 | 20 | 0.907 |
| em, em4, arc601 | yes | 112536 | 120528 | 291 | 0.919 |
| arc600 | no | 108414 | 110214 | 19 | 0.304 |
| arc600 | yes | 105372 | 111942 | 257 | 0.812 |
| arc600_norm, arc601_norm, hs | no | 121752 | 124128 | 41 | 1.000 |
| arc600_norm, arc601_norm, hs | yes | 118710 | 126342 | 279 | 0.928 |

With e fixed, a constant-time product would give one total; the model gives 19 to 291 distinct totals that track the key halves' bit lengths.

### Not done

- No compile or disassembly of libsecp521r1 for ARC (no arc-elf toolchain installed, downloads not allowed). The __muldi3 lowering is read from arc.md. A reviewer with an arc-elf32 GCC 13.3 can check for calls to __muldi3 in p521_mul64 and update_de_30 at -O2 -mcpu=em.
- No cycle-accurate timing and no hardware measurement.

### Method

The candidate was found and drafted by claude-opus-5-5. Before filing it was checked independently, each without seeing the others' verdicts, by a separate claude-opus-5-5 session, by claude-fable-5-2 (given the candidate and asked to re-verify every GCC and library line, the prior art and the severity) and by gemini-neon-medium (given the same candidate and asked to try to refute it on the arc.md gating, lib1funcs.S loops, multilib list, in-scope paths and prior records). All three said it holds. They asked for corrections, which are applied here: lead with the narrower in-scope paths, cite p521/README.md instead of the root README, correct the arc-c.def lines to 28 and 37, exclude em_mini, list hs only as a baseline-ISA multilib, and state which operand is secret in scalar_mul. All GCC and library lines above were re-read from the fetched files for this record.
