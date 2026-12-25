---
id: "FND-200396"
type: "finding"
title: "LatticeMico32 GCC: p521_scalar_inverse and scalar_mul instruction paths follow secret libgcc __muldi3 carries"
summary: "The LM32 ISA has no high-word multiply, so libsecp521r1's 64-bit products in SafeGCD p521_modinv32 and 32-bit p521_mul64 call libgcc's generic __muldi3, which skips a carry add with bgeu in every lm32 multilib. The path taken depends on secrets: ECDSA nonce k, keys, secret Z."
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
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "288-394"
    symbol: "p521_modinv32_update_de_30"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L288-L394"
links:
  - type: "about"
    target: "PIN-EXT-ext-libsecp521r1"
  - type: "cites"
    target: "FND-170676"
  - type: "cites"
    target: "FND-190170"
  - type: "cites"
    target: "FND-170781"
  - type: "cites"
    target: "FND-197147"
  - type: "cites"
    target: "FND-191470"
finding_type: "impl-bug"
claim: "Under lm32-elf GCC 13.3 builds of libsecp521r1 5576d1da (-O2, multiplier enabled, INT64/21x25), the (int64_t) products in p521_modinv32_update_de_30/update_fg_30 and p521_mul64 call libgcc __muldi3, whose generic umul_ppmm carry test is a bgeu on secret partial products in all 16 lm32 multilibs; in a model run p521_scalar_inverse(k) takes 668-1005 carry fall-throughs over 200 nonces (7,740 calls each), contrary to p521/README.md L65-71."
targets: ["PIN-EXT-ext-libsecp521r1", "IMP-ext-libsecp521r1"]
claimed_severity: "medium"
severity_argument: "severity.yaml medium row: 'A measurable loss of security margin that keeps the property intact.' The pin claims constant-time modinv32 and scalar arithmetic (README L65-71; constant_time_claim: true). HUNT_SPRINT 5.4 kind: libgcc multiply helper branching on secret operands. Kept-medium precedents of this exact helper class on other cores: FND-170676 (OpenRISC __muldi3, 2 of 3 reviewers medium) and FND-170781 (SuperH SH-1, 3 of 3 medium). The ECDSA nonce inverse runs on every signature. Not high: no key recovery shown; only total time is observed."
assumptions:
  - "Target is a LatticeMico32 soft core (Lattice LatticeMico32 IP; used for example in the CERN White Rabbit PTP core) built with lm32-elf GCC and its stock libgcc; which deployments would run P-521 signing on it is needs-verify."
  - "The lm32 libgcc __muldi3 was compiled here from libgcc2.c L_muldi3 plus include/longlong.h generic umul_ppmm with lm32 cc1 at -O2 -G 0 for all 16 MULTILIB_OPTIONS combinations (each has the bgeu; with barrel shift the routine is straight-line apart from it); a distributed libgcc.a was not disassembled (needs-verify, same source)."
  - "No lm32 emulator exists in current QEMU, so the count is a model: the pinned code built for rv32ia (same __muldi3 sites, checked 12/8/4) linked with the same helper C counting fall-throughs. Only the executed instruction path is shown (2 instructions differ per event); the LM32 cycle cost of a taken versus untaken bgeu, and so the net cycles per event, is needs-verify."
  - "The attacker can time signing or ECDH on the device."
evidence: "See evidence/ (output.txt, harness.c, lm32_muldi3_model.c, lm32_muldi3_libgcc.c, lm32_muldi3_mulenabled.s, build.sh, output.txt) and the Detail section."
finder_confidence: 0.70
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-170676, FND-190170, FND-170781, FND-197147, FND-191470. FND-170676 (OpenRISC or1k), FND-170781 (SuperH SH-1) and FND-190170 (ColdFire) show the same libgcc umul_ppmm carry class on other cores; none covers LatticeMico32, whose GCC port lacks any widening multiply even with the hardware multiplier enabled, so the helper is reached in the realistic -mmultiply-enabled configuration."
task: "TASK-106157"
lease: "LSE-234707"
follow_ups:
  - title: "Do lm32 libgcc.a builds shipped with Lattice or distro toolchains contain the same branching __muldi3?"
    question: "Disassemble __muldi3 from the libgcc.a multilibs of a distributed lm32-elf toolchain (Lattice Diamond LatticeMico32 GCC, Debian/crosstool builds, White Rabbit's toolchain) and confirm the carry test is a conditional branch, as in the GCC 13.3 source compile here."
    why: "The finding compiles libgcc's source with the multilib flags; the shipped binaries decide real reach."
    targets: ["FND-170676", "FND-190170"]
    suggested_kind: lead-research
  - title: "Which other GCC ports without a widening multiply still link generic libgcc2 __muldi3 for libsecp521r1?"
    question: "For each GCC 13/14 port, check whether its machine description lacks umulsidi3/mulsidi3/umulsi3_highpart and its libgcc adds no __muldi3, then compile the generic umul_ppmm for it and look for a branch on the carry test."
    why: "The leak class depends on the compiler port, not the library code, so a port list would close it at once."
    targets: ["FND-170781", "FND-170676"]
    suggested_kind: lead-research
---

## What the text says

p521/README.md L65-71 lists Bernstein-Yang modinv32 and constant-time scalar arithmetic among the constant-time secret paths, with no target scoping (the parent README's 'reasonable hardware/toolchains' hedge applied equally to kept findings on OpenRISC and SH-1).

## The issue

The LM32 ISA's only multiply (mul/muli) returns the low 32 bits and GCC's lm32 port has no widening pattern, so every 64-bit product in p521_modinv32_update_de_30 (12 sites), update_fg_30 (8) and p521_mul64 (4) calls libgcc __muldi3 (in -O2 builds these appear inside p521_modinv32 and p521_mul_acc). Its generic umul_ppmm skips a carry add with bgeu unless the middle partial-product sum overflows. Signed modinv32 operands and full-word scalar words make that happen secret-dependently; 25-bit unsigned field-multiply limbs never carry. Modelled over 200 nonces, p521_scalar_inverse made 7,740 calls every time but 668-1005 fall-throughs (133 distinct counts); p521_fe_inv 841-1402; p521_scalar_mul 0-63. All 200 inverses were correct.

## Does it matter

ECDSA signing inverts the secret nonce with p521_scalar_inverse and multiplies r by the secret key with p521_scalar_mul on every signature; fe_inv takes secret projective Z in signing and ECDH.

## What would fix it

For targets without a widening multiply, build the 32x32->64 products from 16x16 halves in branch-free C, or document that such targets are outside the constant-time claim.

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (fable) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

1) Build lm32-elf cc1 from GCC 13.3.0 (build.sh). 2) xgcc -O2 -G 0 -mmultiply-enabled -mbarrel-shift-enabled -msign-extend-enabled -mdivide-enabled -S src/secp521r1.c with the Makefile DEFS (and -fno-inline): output.txt A lists '__muldi3' calls: p521_modinv32_update_de_30 12, p521_modinv32_update_fg_30 8, p521_mul64 4. 3) xgcc -O2 -G 0 -msign-extend-enabled -mmultiply-enabled -S lm32_muldi3_libgcc.c: output.txt B shows 'bgeu   r13,r18,.L2' then 'orhi r1, r0, hi(65536); add r12, r12, r1'. 4) Model (build.sh step 4, qemu-riscv32 ./h32 200): 'SUMMARY scalar_inverse: calls min=7740 max=7740, carry fall-throughs min=668 max=1005, wrong results=0'; 'SUMMARY fe_inv: calls min=7740 max=7740, carry fall-throughs min=841 max=1402'; 133 distinct counts over 200 nonces; scalar_mul(k^-1,k) 604 calls, 0..63 fall-throughs.
