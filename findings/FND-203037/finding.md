---
id: "FND-203037"
type: "finding"
title: "Motorola M-CORE GCC: secret SafeGCD and scalar products call libgcc __muldi3, whose cmphs/jbt carry skip leaks"
summary: "GCC's mcore port multiplies only 32x32->32, so libsecp521r1's int64 products in p521_modinv32 (update_fg_30, update_de_30) and p521_mul64 call libgcc's generic C __muldi3; its umul_ppmm carry step compiles to cmphs + jbt on secret partial products for every mcore flag set."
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
    lines: "368-394"
    symbol: "p521_modinv32_update_fg_30"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L368-L394"
links:
  - type: "about"
    target: "PIN-EXT-ext-libsecp521r1"
  - type: "cites"
    target: "FND-199844"
  - type: "cites"
    target: "FND-197147"
  - type: "cites"
    target: "FND-200396"
  - type: "cites"
    target: "FND-170676"
  - type: "cites"
    target: "FND-170781"
finding_type: "impl-bug"
claim: "Under mcore-elf GCC 13.3 builds of libsecp521r1 5576d1da (-O2, 21x25/INT64), the 20 int64 product sites of each SafeGCD step in p521_modinv32 (update_fg_30 8, update_de_30 12) and the 4 in p521_mul64 call libgcc __muldi3, which branches (cmphs r7,r6; jbt .L2) on whether the secret middle partial-product sum carries; in a model p521_scalar_inverse(k) takes 668-1005 carry branches over 200 nonces, contrary to p521/README.md L65-71."
targets: ["PIN-EXT-ext-libsecp521r1", "IMP-ext-libsecp521r1"]
claimed_severity: "medium"
severity_argument: "severity.yaml medium: 'A measurable loss of security margin that keeps the property intact.' The pin promises constant-time modinv32 and scalar arithmetic (README L65-71; constant_time_claim: true). HUNT_SPRINT 5.4 kind: libgcc multiply helper branching on secret operands on a shipped core. Kept precedents of this generic-umul_ppmm carry class on other cores: FND-199844 (MicroBlaze MUL32, valid x3), FND-197147 (C-SKY), FND-200396 (LatticeMico32). Not high: no key recovery shown."
assumptions:
  - "Target: Motorola/Freescale M-CORE (M210/M340 cores; MMC2001 with external bus, MMC2107/MMC2114 with up to 256 KB flash), long discontinued; no P-521 deployment on it is known (needs-verify). Footprint: the full pin does not fit internal flash (precomputed_ecmult.c verify table 557,056 B, fixed at 2048 entries); a signing-only link with section GC (~81 KB mcore code + 47,872 B comb table, ~130 KB) fits MMC2114, or the full library in external memory on MMC2001."
  - "libgcc __muldi3 was compiled here from libgcc2.c L_muldi3 (L526) + longlong.h generic umul_ppmm (L1659-1684) with the mcore cc1 at -O3 (t-mcore HOST_LIBGCC2_CFLAGS) and also -O2/-O1/-Os, for default, -m210, -m340, -mlittle-endian: each has the one cmphs+jbt. A distributed libgcc.a was not disassembled (needs-verify, same source)."
  - "No mcore assembler or simulator was used, so counts are a model: the pinned code built for rv32ia (no M), where the same int64 products are __muldi3 libcalls, linked with the same helper C instrumented to count the carry branch. Per-branch cycle cost on M-CORE, and whether the M-CORE MULT instruction itself is data-dependent, are needs-verify; the claim is about the executed instruction path. A reviewer recalled (unverified) that M-CORE MULT may itself terminate early by operand value; that would be a separate, larger channel and is not claimed here."
  - "The same compile also puts __muldi3 calls in p521_fe_mul_inner (2) and p521_fe_sqr_inner (6); this finding does not claim or model those sites (needs-verify whether their partial sums can carry)."
evidence: "See evidence/ (build.sh, output.txt, model_out.txt, harness.c, muldi3_model.c, mcore_muldi3_libgcc.c, mcore_muldi3_O3.s, stubs.txt, output.txt) and the Detail section."
finder_confidence: 0.80
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-199844, FND-197147, FND-200396, FND-170676, FND-170781. Same generic-libgcc-umul_ppmm carry class reviewed on other ISAs: MicroBlaze MUL32 (FND-199844), C-SKY (FND-197147), LatticeMico32 (FND-200396), OpenRISC (FND-170676), SuperH SH-1 (FND-170781). None covers Motorola M-CORE (mcore-elf): a different ISA, GCC backend and libgcc multilib; no finding names M-CORE."
task: "TASK-103311"
lease: "LSE-237965"
follow_ups:
  - title: "Is the Motorola M-CORE MULT instruction itself data-dependent in latency?"
    question: "The M210/M340 MULT (32x32->32) is used for every __muldi3 partial product and for 32-bit products in the 21x25 field code. Does the M-CORE reference manual give a fixed or an operand-dependent (early-out) cycle count for MULT, and if operand-dependent, which pinned constant-time functions feed it secret operands?"
    why: "This finding only shows the libgcc carry branch; if MULT also terminates early, fe_mul_inner/fe_sqr_inner and every SafeGCD product leak on M-CORE independently of __muldi3."
    targets: ["FND-199844"]
    suggested_kind: lead-research
  - title: "Should libsecp521r1 provide a branch-free 32x32->64 helper for ports without a widening multiply?"
    question: "Across M-CORE, M32R, LatticeMico32, MicroBlaze MUL32 and C-SKY, the same generic libgcc umul_ppmm carry test leaks. Would a library-local branch-free 16-bit-half product in p521_mul64 and the modinv32 updates remove all of these at once, and what does it cost on targets that have a widening multiply?"
    why: "One library-side fix would close a whole class of per-ISA findings instead of relying on each compiler port."
    targets: ["FND-197147", "FND-200396"]
    suggested_kind: lead-research
---

## What the text says

p521/README.md L65-71 lists Bernstein-Yang modinv32 and constant-time scalar arithmetic among the constant-time secret paths, with no target exclusions.

## The issue

GCC's mcore port has only mulsi3 (mcore.md L935, 32x32->32 MULT), no widening multiply, so each int64 product becomes a __muldi3 call: 8 in update_fg_30 and 12 in update_de_30 (inside p521_modinv32 at -O2) and 4 in p521_mul64 (inlined into p521_mul_acc). longlong.h has no mcore umul_ppmm and t-mcore adds only div/mod asm, so libgcc ships the generic C helper; it skips the 2^16 carry add with cmphs + jbt unless the middle partial sum overflows. Signed SafeGCD operands and full-word scalar halves make that secret-dependent. Model, 200 nonces: 7,740 calls each, 668-1005 carry fall-throughs (133 distinct counts); fe_inv 841-1402; scalar_mul 0-63. All inverses correct.

## Does it matter

Every ECDSA signature inverts the secret nonce (p521_scalar_inverse) and multiplies by the secret key (p521_scalar_mul); fe_inv runs on secret Z in signing and ECDH.

## What would fix it

Where no widening multiply exists, form 32x32->64 products from 16-bit halves with branch-free carry (mask arithmetic), or state such targets are outside the constant-time claim.

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (fable) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

1) mcore-elf cc1 from GCC 13.3.0 (build.sh step 1; stub headers in stubs.txt). 2) xgcc -ffreestanding -std=c89 -O2 + pin DEFS -S src/secp521r1.c: output.txt A: 'p521_modinv32 8', 'p521_modinv32_update_de_30 12', 'p521_mul_acc 4'; -fno-inline: 'update_fg_30.isra.0 8', 'update_de_30.isra.0 12', 'p521_mul64 4'. 3) libgcc helper (mcore_muldi3_libgcc.c) at -O3/-O2/-O1/-Os x default/-m210/-m340/-mlittle-endian: output.txt B: 'cmphs r7,r6; jbt .L2;' in all 20; B2 full listing: jbt .L2 skips 'bgeni r6,16' / 'addu r15,r6'. 4) model (build.sh step 4, qemu-riscv32 ./h32 200): 'SUMMARY scalar_inverse: calls min=7740 max=7740, carry fall-throughs min=668 max=1005, wrong results=0'; 'SUMMARY fe_inv: ... min=841 max=1402'; 133 distinct counts.
