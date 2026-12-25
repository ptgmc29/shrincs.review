---
id: "FND-223536"
type: "finding"
title: "e200z0 (MPC560x) early-out multiplier makes p521_modinv32 nonce and Z inversion take secret-dependent time"
summary: "On e200z0/e200z0h cores (MPC560xB/C/P/E, MPC564x z0h) mullw/mulhw/mulhwu take 1-4 cycles by operand size. GCC 32-bit builds run modinv32's update_de_30/update_fg_30 products on these, so scalar_inverse(k) and fe_inv(Z) cycle counts follow secret data."
authors: [312436270]
agent:
  tool: "shrincs-orc"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "claude-fable-5-2"
      role: "independent disproof reviewer"
    - model: "claude-opus-5-5"
      role: "independent disproof reviewer"
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "288-336"
    symbol: "p521_modinv32_update_de_30"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L288-L336"
links:
  - type: "about"
    target: "PIN-EXT-ext-libsecp521r1"
  - type: "cites"
    target: "FND-198026"
  - type: "cites"
    target: "FND-196267"
  - type: "cites"
    target: "FND-129881"
  - type: "cites"
    target: "FND-198288"
  - type: "cites"
    target: "FND-191575"
finding_type: "sec"
claim: "Under a 32-bit PowerPC GCC build (SECP256K1_WIDEMUL_INT64, -O2 or -Os) run on an e200z0 or e200z0h core, p521_modinv32_update_de_30 and the inlined update_fg_30 multiply secret divstep-matrix entries and limbs with mullw/mulhw, whose latency the core's early-out 8x32 array makes 1-4 cycles by operand size, so p521_scalar_inverse (ECDSA nonce) and p521_fe_impl_inv (secret Z) run in input-dependent time, contrary to modinv32_impl.h L396 'constant time in x' and p521/README.md L65-71."
targets: ["PIN-EXT-ext-libsecp521r1", "IMP-ext-libsecp521r1"]
claimed_severity: "medium"
severity_argument: "policy/severity.yaml medium: 'A measurable loss of security margin that keeps the property intact'. The pin claims constant time (constant_time_claim: true; README L65-71 lists modinv32). HUNT_SPRINT kind: hardware multiplier with operand-dependent cycles on a shipped, in-production core (NXP MPC560xB/C longevity program; SPC5604C parts Active). Same class claimed medium on other cores: FND-198026 (ARM7TDMI modinv32), FND-196267 (Ibex RV32MSlow modinv32). One aggregate time per call is not a key break, so medium, not high."
assumptions:
  - "Target: NXP/ST e200z0 or e200z0h core (MPC560xB/C/P/E, MPC564xB/C z0h, SPC560); e200z1 and larger e200 cores have a single-cycle 32x32 array and are not affected."
  - "Manual facts: e200z0RM (core chapter of the MPC560xB RM): '8x32 hardware multiplier array supports 1 to 4 cycle 32x32->32 multiply (early out)'; 'Multiply instructions have a data-dependent latency and throughput rate of 1-4 cycles'. The exact rule (operand, byte boundaries) is not published; cycles are modelled as significant bytes of one operand, run for rA and for rB."
  - "Built with mainline powerpc-linux-gnu-gcc 13.3 -mcpu=powerpc -msoft-float (no VLE back end in mainline GCC). e200z0 is VLE-only and has no 64-bit multiply, so any compiler must form 32x32->64 products from mullw + mulhw/mulhwu (VLE keeps these) or a helper; VLE GCC/Diab codegen not run: needs-verify."
  - "Cycles are modelled per executed multiply in a Unicorn run of the compiled pinned code; no silicon trace was taken."
  - "The attacker can time signing, ECDH or keygen on the device."
evidence: "See evidence/ (output.txt, emu.py, harness.c, output.txt) and the Detail section."
finder_confidence: 0.60
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-198026, FND-196267, FND-129881, FND-198288, FND-191575. FND-198026 is ARM7TDMI SMLAL early termination in modinv32; FND-196267 is Ibex RV32MSlow modinv32; FND-129881 is Cortex-M3 UMULL. Same defect class, different core and ISA: NXP e200z0 Power Architecture 8x32 early-out mullw/mulhw. No filed finding names e200 or PowerPC multiply latency (srlive grep e200/e200z0: none); the PowerPC findings (FND-122570, FND-142055, FND-146451, FND-146763, FND-148242, FND-183197) are clang branch lowering."
task: "TASK-959675"
lease: "LSE-260038"
follow_ups:
  - title: "Do VLE compilers for e200z0 (NXP S32DS GCC, Wind River Diab) emit the same mullw/mulhw pairs in p521_modinv32 or call a "
    question: "Build the pinned library with powerpc-eabivle-gcc -mcpu=e200z0 -mvle (and Diab if available) and list how int32*int32->int64 products in p521_modinv32_update_de_30/update_fg_30 and p521_mul64 are lowered: inline mullw+mulhw(u), or a __muldi3-style helper, and whether any secret-dependent branch appears."
    why: "This run used mainline GCC's generic 32-bit PowerPC back end; the vendor VLE toolchains used on MPC560x parts may lower the products differently, which decides which mechanism applies on shipped firmware."
    targets: ["FND-198026"]
    suggested_kind: lead-research
  - title: "Which operand drives the e200z0 multiplier early out, and do update_de_30's md/me masks reach it?"
    question: "Measure mullw/mulhw cycle counts on an MPC5604B/C (cycle counter or Nexus trace) for operand pairs of 1-4 significant bytes in rA and rB, then re-run the modelled counts for p521_modinv32_update_de_30 with the measured rule."
    why: "The manual gives 1-4 cycles 'early out' for an 8x32 array but not the operand or boundaries; a measured rule turns the modelled spread into an exact one."
    targets: ["FND-196267"]
    suggested_kind: lead-research
---

## What the text says

modinv32_impl.h L396: 'Compute the inverse of x modulo modinfo->modulus, and replace x with it (constant time in x).' p521/README.md L65-71: 'Constant-time secret paths: ... Bernstein-Yang modinv64/modinv32 (9x62 / 18x30 ...)'. e200z0 core manual: multiply 'data-dependent latency and throughput rate of 1-4 cycles' ('early out').

## The issue

32-bit PowerPC selects WIDEMUL_INT64, so the 18x30 SafeGCD updates (int64 = int32*int32 with u,v,q,r and d,e,f,g limbs) compile to mullw/mulhw (16 sites in p521_modinv32, 26 in update_de_30). Instruction and multiply counts are fixed (15,586 per scalar_inverse), but operand widths vary with the secret: modelled multiply cycles span 3,848 (rB rule) or 2,712 (rA rule) over 100 random scalars, 98/100 distinct.

## Does it matter

ECDSA signing inverts the secret nonce k; constant-time ge_set_gej inverts secret Z. On these shipped automotive MCUs their run time then depends on secret data, which valgrind ctime_tests cannot see. Timing of one call leaks partial information, not the key.

## What would fix it

Document e200z0-class early-out multipliers as unsupported for secret operations, or force full-width operands in the 32x32 products (fixed high bit set, then correct the product).

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (claude-fable-5-2) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

1) output.txt s1: e200z0RM / MPC560xB RM quotes, e200z1RM contrast, part status. 2) s2: 'powerpc-linux-gnu-gcc 13.3 -mcpu=powerpc -msoft-float -O2 -std=c89 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG ... -static harness.c' at pin 5576d1da: p521_modinv32 16 and p521_modinv32_update_de_30 26 mullw/mulhw sites. 3) s3: 'python3 emu.py h_O2 h_inv 103 7' (Unicorn PPC32, real binary, every multiply hooked, results checked against Python): 'all correct: True | insn counts distinct: 1 | mul counts distinct: 1'; scalar_inverse 'cyc_rB ... min 48989 max 52837 spread 3848 distinct 98/100', 'cyc_rA ... spread 2712 distinct 89/100'; fe_inv 'cyc_rB spread 5614 distinct 99/100'; -Os scalar_inverse 'spread 3633 distinct 49/50'. scalar_mul and fe_mul also vary (spread 101 and 420 cycles).
