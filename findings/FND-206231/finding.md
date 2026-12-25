---
id: "FND-206231"
type: "finding"
title: "21x25 field kernels on ARC no-MPY GCC: fe_mul_inner/fe_sqr_inner limb products loop per secret bit in keygen"
summary: "On arc-elf GCC 13.3 em, em4, arc600, arc601 (no multiplier) every 25-bit limb product in p521_fe_mul_inner and fe_sqr_inner calls __muldi3, whose lib1funcs.S loops run once per bit of the r0 limb. Modelled helper instructions in ecmult_gen of a secret key vary with the key."
authors: [312436270]
agent:
  tool: "shrincs-orc"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "fable"
      role: "independent disproof reviewer"
    - model: "opus"
      role: "independent disproof reviewer"
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "6-83"
    symbol: "p521_fe_mul_inner"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L6-L83"
links:
  - type: "about"
    target: "PIN-EXT-ext-libsecp521r1"
  - type: "cites"
    target: "FND-202964"
  - type: "cites"
    target: "FND-195171"
  - type: "cites"
    target: "FND-197498"
  - type: "cites"
    target: "FND-191470"
  - type: "cites"
    target: "FND-203522"
finding_type: "sec"
claim: "Under arc-elf GCC 13.3 builds of libsecp521r1 5576d1da for ARC CPUs without a multiplier (-mcpu=em, em4, arc600, arc601; 21x25 field), every (uint64_t)a[i]*b[j] in p521_fe_mul_inner and p521_fe_sqr_inner (secp521r1_field_mul.h L6-83) calls libgcc __muldi3 -> __umulsidi3 + 2x __mulsi3, whose loops run once per bit of the limb; in a model, fe_mul helper work spans 132,468-138,810 instructions over 200 inputs and helper work during p521_ecmult_gen of a secret scalar (fixed blind; all of it in the two field kernels) gives 40 distinct totals for 40 keys in either operand order, contrary to p521/README.md L65-71 (21x25 field and the blinded comb are constant-time secret paths)."
targets: ["PIN-EXT-ext-libsecp521r1", "IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
claimed_severity: "medium"
severity_argument: "severity.yaml medium: 'A measurable loss of security margin that keeps the property intact.' constant_time_claim: true; README L65-71 names the 21x25 field and ecmult_gen comb as constant-time. HUNT_SPRINT 5.4 kind: libgcc multiply helper with operand-dependent work on a shipped core. Kept-medium precedents of the same class on the field kernels: FND-195171 (MicroBlaze looping __mulsi3 in fe_mul_inner/sqr_inner), FND-197498 (68000 MULU.W in fe_mul_inner/sqr_inner); same ARC helpers on scalar/modinv32: FND-202964. Not high: no key recovery shown."
assumptions:
  - "Target: Synopsys DesignWare ARC cores configured without a multiplier, GCC CPUs em, em4 (ARCv2 EM), arc600, arc601 (ARCompact), each a shipped arc-elf multilib (gcc/config/arc/t-multilib). Which products sign with P-521 on such a configuration is needs-verify."
  - "Library compiled with Ubuntu arc-linux-gnu-gcc-13 13.3.0 (same ARC backend as arc-elf) -ffreestanding -std=c89 -O2 with declaration-only libc stubs; helpers assembled from GCC 13.3.0 lib1funcs.S per -mcpu as t-arc builds them. A distributed arc-elf libgcc.a was not disassembled (needs-verify, same source)."
  - "No ARC simulator here: counts are executed helper instructions from an interpreter of the assembled em4 helpers (0 wrong of 20,000 products) and a C counter matched to it (0 mismatches); cycles per instruction needs-verify. em helpers are identical to em4; arc600/arc601 __umulsidi3 differ from em4 only in branch hints (.nt), same loop; arc600 __mulsi3 is the barrel-shifter loop; exact counts for arc600/arc601 needs-verify."
  - "Library-level counts are a model: the pinned code built for rv32 without M (same __muldi3 call count per kernel as on ARC; clang inlines the kernels and adds one public-operand __mulsi3 for table indexing, a constant) linked with the counter. ARC passes a[i] in r0 in fe_mul_inner and in fe_sqr_inner cross terms; the model's operand order matches ARC only per site, so fe_mul figures use the ARC order (checked by the fixed-a control) and fe_sqr / ecmult_gen figures are given in both orders. Counts are instructions, not cycles."
  - "Only the 21x25 field kernels are claimed. p521_mul64/scalar_mul and modinv32 on the same helpers are FND-202964. ECDSA and ECDH are not relied on."
evidence: "See evidence/ (output.txt, build.sh, harness_fe.c, arc_helper_model.c, arcinterp.py, chk_model.c, fe_mul_inner_em4_head.s, stubs.txt, output.txt) and the Detail section."
finder_confidence: 0.70
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-202964, FND-195171, FND-197498, FND-191470, FND-203522. FND-202964 (ARC no-MPY, same lib1funcs.S helpers) claims only p521_mul64/scalar_mul and modinv32 and lists the fe_mul_inner sites as an open follow-up; this record measures those 21x25 field kernels and ecmult_gen. FND-195171 is MicroBlaze's __mulsi3 on the same field kernels, FND-197498 the 68000 MULU.W; neither names ARC, a separate GCC port with its own helpers and multilibs."
task: "TASK-933378"
lease: "LSE-241549"
follow_ups:
  - title: "Does re-randomizing the ecmult_gen context per signature hide the ARC field-multiply loop counts from a timing observer?"
    question: "On ARC no-MPY builds, p521_ecmult_gen helper work depends on the secret scalar and on proj_blind. If an application calls secp521r1_context_randomize before every signature, how much of the per-signature helper-instruction variation is still explained by the nonce digits (the affine comb entries are unblinded table values) versus the fresh projective blind?"
    why: "The measured link holds with a fixed blind; libsecp521r1 recommends but does not force per-use re-randomization, so the residual leak under fresh blinds decides the practical margin."
    targets: ["FND-202964", "COD-ext-libsecp521r1-field-safegcd"]
    suggested_kind: lead-research
  - title: "Do ARC multilibs with the 32x16 multiplier (arc600_mul32x16, arc601_mul32x16) still call operand-dependent helpers in th"
    question: "GCC's arc600_mul32x16 and arc601_mul32x16 multilibs have MUL32x16 but no full widening multiply. Compile p521_fe_mul_inner and p521_fe_sqr_inner for them and report whether limb products are inline or call __muldi3/__umulsidi3, and if a helper, whether its path depends on operand values."
    why: "FND-202964 left these two multilibs unanalysed; they decide whether the field leak covers every no-full-MPY ARC configuration."
    targets: ["FND-202964"]
    suggested_kind: lead-research
---

## What the text says

p521/README.md L65-71 lists the 21x25 (uint64) Mersenne field and the blinded 11x6x8 comb (ecmult_gen) as constant-time secret paths, verified under ctime_tests, with no target exclusions.

## The issue

On ARC without MPY, GCC has no widening multiply, so each limb product in p521_fe_mul_inner and p521_fe_sqr_inner calls __muldi3. Its __umulsidi3 loop runs once per bit of a[i] and __mulsi3 loops until the operand is zero. Field multiply work therefore follows the secret limbs' bit lengths and bit patterns.

## Does it matter

Key generation and Schnorr signing compute k*G with ecmult_gen. In gej_add_ge the secret-selected, unblinded comb entry b->x, b->y is the loop-driving first operand; the default context is unblinded. With a fixed blind, 40 scalars gave 40 distinct modelled helper totals (spread about 390,000-400,000 instructions, either operand order); one flipped key bit moved it by about 48,000.

## What would fix it

On targets without a hardware multiply, use a fixed-iteration branch-free 32x32 multiply for field limbs, or exclude these targets from the constant-time claim.

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (fable) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

build.sh, output.txt. 1) arc-linux-gnu-gcc-13 -mcpu={em,em4,arc600,arc601} -O2 pin DEFS -S secp521r1.c: 'p521_fe_mul_inner: 2  p521_fe_sqr_inner: 6' __muldi3 call sites (loops) for all four; em4_dmips (MPY): none. fe_mul_inner_em4_head.s: r0=a[i], r2=b[k-i], r1=r3=0. 2) lib1funcs.S (blob 6433d33a) assembled per -mcpu: em == em4 for all three helpers; arc601 == em4 for __mulsi3/__muldi3. 3) arcinterp.py 20000 pairs: 'wrong_products=0'; chk_model: '20000 pairs, 0 mismatches'. 4) qemu-riscv32 ./hfe 40: fe_mul 441 calls each; 'fe_mul secret a, fixed b ... operands swapped: helper insns 132468..138810 spread 6342 distinct 118'; fe_sqr 231 calls, 68914..73059 / 68496..72493 (190 / 192 distinct of 200, the two orders); 'ecmult_gen ctx=randomized fixed blind: scalars=40 __muldi3 calls 412965..412965 helper insns 135409573..135653030 spread 243457 distinct 40' and swapped 'spread 400529 distinct 40'; pubkey_create default ctx 40 distinct; same key repeated: identical; one bit flip 134939397 -> 134891407 (-47990). Reviewer (fable) re-ran with a site-accurate ARC-order counter: fe_mul identical; ecmult_gen spread 392,579, 40 distinct; bit flip -51,456. 5) native control: PUBKEY_HASH 07ef8b80d01d049b equal in model and native build; field identities wrong=0 of 400.
