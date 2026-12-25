---
id: "FND-199844"
type: "finding"
title: "MicroBlaze MUL32 GCC: libgcc's generic umul_ppmm carry test branches on secret SafeGCD and scalar_mul operands"
summary: "On MicroBlaze with a 32-bit multiplier but no multiply-high (-mno-xl-soft-mul), int64 products in the constant-time p521_modinv32 and p521_mul64 call libgcc's generic __muldi3, whose umul_ppmm carry is cmpu+bgeid. qemu: 765..924 carry paths per scalar inverse, 0..79 per scalar_mul over 12 inputs."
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
    lines: "288-323"
    symbol: "p521_modinv32_update_de_30"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L288-L323"
links:
  - type: "about"
    target: "PIN-EXT-ext-libsecp521r1"
  - type: "cites"
    target: "FND-198288"
  - type: "cites"
    target: "FND-195171"
  - type: "cites"
    target: "FND-190170"
  - type: "cites"
    target: "FND-197147"
  - type: "cites"
    target: "FND-191575"
finding_type: "impl-bug"
claim: "Under a MicroBlaze build of libsecp521r1 5576d1da with GCC 14.2 -O2 -mno-xl-soft-mul without -mxl-multiply-high (21x25/INT64 config), p521_modinv32/p521_modinv32_update_de_30 and p521_scalar_mul (via p521_mul64) compute their int64 products in libgcc __muldi3, whose generic umul_ppmm carry test is a conditional branch on secret partial products, so the ECDSA nonce inverse and scalar products take a secret-dependent branch trace (and a small secret-dependent time difference), contrary to README.md:65-71 and modinv32_impl.h:396 (constant time in x)."
targets: ["PIN-EXT-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd", "COD-ext-libsecp521r1-scalar-group-ecmult"]
claimed_severity: "medium"
severity_argument: "severity.yaml constant-time row for libsecp521r1 (constant_time_claim: true): secret-dependent branch in functions the README calls constant-time, on a shipped soft core (AMD/Xilinx MicroBlaze). HUNT_SPRINT 5.4: libgcc helper branches claimed medium were kept medium; the same generic libgcc2 __muldi3/umul_ppmm carry branch was kept valid at medium on C-SKY (FND-197147), and FND-198288 (MicroBlaze, same functions, other mechanism) was kept valid at medium. No key recovery is built."
assumptions:
  - "A MicroBlaze with C_USE_HW_MUL=1 (MUL32, no multiply-high) built with microblaze-elf-gcc and an -mno-xl-soft-mul libgcc (GCC's t-microblaze lists that multilib; this test built multilib-disabled libgcc and recompiled _muldi3 with the flag). FND-195171 states MUL32 is the UG984 default (not re-checked here)."
  - "The 21x25/INT64 configuration 32-bit targets get (no __int128)."
  - "qemu gives instruction counts, not silicon cycles; a carry runs 2 extra instructions and the branch is not taken, about one cycle net per carry (not measured on silicon)."
  - "Only GCC 14.2 was run."
  - "21x25 field products (25-bit limbs) were not measured; the question notes they cannot reach the carry."
evidence: "See evidence/ (output.txt, h.c, h2.c, lc_real.c, start.S, count2.py, count3.py, inputs.h, output.txt) and the Detail section."
finder_confidence: 0.75
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-198288, FND-195171, FND-190170, FND-197147, FND-191575. FND-198288 (ours, MicroBlaze modinv32) is GCC's own extendsidi2 sign-bit branch, measured with a branch-free __muldi3 substituted, and lists this helper as an open follow-up; this is the stock libgcc __muldi3 carry branch, a different mechanism, and also covers p521_scalar_mul. FND-195171 is the soft-multiply __mulsi3 loop in fe_mul (C_USE_HW_MUL=0); this needs a hardware multiplier. FND-197147 is the same generic umul_ppmm carry on C-SKY; FND-190170 is ColdFire's own longlong.h umul_ppmm. Neither is MicroBlaze."
task: "TASK-106171"
lease: "LSE-233989"
follow_ups:
  - title: "Do MicroBlaze MUL32 builds also leak through __muldi3 in ECDH, HD derivation and MuSig scalar products?"
    question: "p521_mul64 feeds every p521_scalar_mul. Which secret-key operations beyond ECDSA/Schnorr signing (ECDH, BIP32-style HD tweaks, MuSig partial signatures, Silent Payments tweaks) run p521_scalar_mul on secret operands, and how many __muldi3 carry paths do they take per call on MicroBlaze MUL32?"
    why: "The carry leak sits under p521_mul64, so every module that multiplies secret scalars inherits it; the scope of affected APIs sets the fix priority."
    targets: ["FND-198288", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    suggested_kind: lead-research
  - title: "Does the 9x58 build path avoid __muldi3 on any 32-bit MicroBlaze configuration?"
    question: "The 9x58 field needs uint128; on MicroBlaze GCC has no __int128, so 21x25 is forced. Is there any configuration knob (USE_FORCE_WIDEMUL_*, a MicroBlaze-specific mul helper) that would let a MicroBlaze build avoid libgcc __muldi3 for secret products without -mxl-multiply-high?"
    why: "If no supported configuration avoids the helper, the fix must be in library code rather than build guidance."
    targets: ["FND-198288", "COD-ext-libsecp521r1-field-safegcd"]
    suggested_kind: lead-research
---

## What the text says

README.md:65-71 lists Bernstein-Yang modinv32 and scalar arithmetic among the constant-time secret paths. modinv32_impl.h:396: p521_modinv32 computes the inverse 'constant time in x'.

## The issue

Without multiply-high GCC calls __muldi3 for every int64 product: 12 sites in update_de_30, 8 in p521_modinv32, 4 in p521_mul_acc. MicroBlaze libgcc has no asm __muldi3 (t-microblaze; muldi3_hard.S only defines muldi3_hardproc), so libgcc2.c's generic umul_ppmm links; its carry test 'if (__x1 < __x2)' becomes cmpu + bgeid. Sign-extended negative SafeGCD values and full 32-bit scalar halves reach it. qemu: carry path 765..924 times per p521_scalar_inverse over 12 scalars; p521_scalar_mul 3..21 for random operands (0 for inputs 1 and 2); results match the host.

## Does it matter

ECDSA inverts the secret nonce here and Schnorr/ECDSA multiply secret scalars. Which of the 7,750 calls carry follows secret values: a branch trace for power or EM analysis on a common MicroBlaze configuration, plus about one cycle per carry.

## What would fix it

Do not rely on libgcc for secret 64-bit products on this target: build them from 16-bit halves in C with branch-free carries, or require -mxl-multiply-high; add a MicroBlaze ctime check.

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (fable) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

1) binutils 2.42 + GCC 14.2.0 built from Ubuntu source packages, --target=microblaze-elf, plus make all-target-libgcc; libgcc2.c _muldi3 recompiled with libgcc's own command line and -mno-xl-soft-mul (the 'm' multilib): cmpu r18,r11,r9; bgeid r18,16 at the umul_ppmm carry. 2) microblaze-elf-gcc -O2 -mno-xl-soft-mul -S secp521r1.c with the Makefile DEFS: __muldi3 calls update_de_30 12, modinv32 8, mul_acc 4; 0 with -mxl-multiply-high. 3) start.S + h.c (scalar_inverse) or h2.c (scalar_mul) + lc_real.c + that __muldi3, run under qemu-microblaze -one-insn-per-tb -d nochain,exec; count2.py / count3.py count __muldi3 calls and carry-path executions; 12 inputs (inputs.h); every exit code matches a host -DUSE_FORCE_WIDEMUL_INT64 build. Key lines: scalar_inverse 7,750 calls, carry 765..924 (the 1,121,332..1,121,594 instruction totals also include FND-198288's sign-extension branches; inside __muldi3 alone the carries add 2 x 159 = 318); scalar_mul 624 calls, carry 0..79 (0 only for inputs 1 and 2, 3..21 for random). evidence/output.txt.
