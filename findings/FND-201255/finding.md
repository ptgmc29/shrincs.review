---
id: "FND-201255"
type: "finding"
title: "CRIS (ETRAX) GCC: SafeGCD inverse products reach libgcc __umulsidi3/__Mul asm that skips work on small inputs"
summary: "Below CRIS v10 GCC has no multiply, so libsecp521r1's int64 products in p521_modinv32 become libgcc __muldi3 calls into the CRIS asm __umulsidi3 and __Mul, which branch on operand size, zero halves and sign; scalar_inverse(k) runs 1.19-1.28M helper instructions by nonce."
authors: [312436270]
agent:
  tool: "shrincs-orc"
  model: "claude-opus-5-6"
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
    lines: "288-336"
    symbol: "p521_modinv32_update_de_30"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L288-L336"
links:
  - type: "about"
    target: "PIN-EXT-ext-libsecp521r1"
  - type: "cites"
    target: "FND-170781"
  - type: "cites"
    target: "FND-174277"
  - type: "cites"
    target: "FND-129881"
  - type: "cites"
    target: "FND-196267"
  - type: "cites"
    target: "FND-190170"
finding_type: "sec"
claim: "Under cris-elf GCC 13.3 builds of libsecp521r1 5576d1da for CRIS before v10 (default v0, -march=v3 and -march=v8/etrax100, -O2), p521_modinv32's int64 product call sites (8 in p521_modinv32 with update_fg_30 inlined, 12 in update_de_30; 7,740 executed calls per inversion) call libgcc __muldi3, which calls the asm __umulsidi3 and twice __Mul; these run 15-93 and 28-65 instructions depending on whether an operand is below 2^16, has a zero low half, or is negative, so in a model p521_scalar_inverse(k) executes 1,185,285-1,282,828 helper instructions (cycles needs-verify) over 198 random nonces (all distinct), contrary to p521/README.md L65-71."
targets: ["PIN-EXT-ext-libsecp521r1", "IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
claimed_severity: "medium"
severity_argument: "severity.yaml medium: 'A measurable loss of security margin that keeps the property intact.' The pin promises constant-time modinv32 (README L65-71; constant_time_claim: true). HUNT_SPRINT 5.4 kind: libgcc multiply helper with operand-dependent work on a shipped core (Axis ETRAX 100, CRIS v8). Kept-medium precedents of early-exit helper multiplies on other cores: FND-170781 (SH-1 ___mulsi3 16-bit early exit), FND-174277 (AVR early-exit __mulsi3), FND-129881 (Cortex-M3 early-terminating UMULL). Not high: no key recovery shown."
assumptions:
  - "Target: Axis CRIS before v10 (ETRAX 4 = v3, ETRAX 100 = v8; plain cris-elf-gcc defaults to v0) with the stock cris-elf libgcc; which products run P-521 signing on such a part is needs-verify. v10/v32 (ETRAX 100LX, FS) have mulu.d and are not affected (control in output.txt A)."
  - "No CRIS assembler or simulator was available here (sourceware binutils unreachable), so the two asm helpers were executed by an instruction-level interpreter of their preprocessed GCC 13.3.0 source (cris_sim.py: delay slots, N/Z/C), checked against exact products on 37,440 operand pairs per version; per-instruction cycle cost on ETRAX is needs-verify (counts are executed instructions)."
  - "Library counts are a model: the pinned code built for rv32ia (no M), whose __muldi3/__mulsi3 libcall sites match the cris-elf build (output.txt A vs D), with each call charged the exact CRIS v8 helper-instruction cost of its operands. Argument order of each product may differ between GCC-CRIS and clang-rv32; __umulsidi3's cost is order-sensitive by at most one instruction."
evidence: "See evidence/ (output.txt, build.sh, cris_sim.py, paths.py, check_cost.py, cris_cost.c, model_helpers.c, harness.c, libwrap.c, cris_muldi3_libgcc.c, sites.py, output.txt) and the Detail section."
finder_confidence: 0.80
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-170781, FND-174277, FND-129881, FND-196267, FND-190170. Same operand-size early-exit class kept on other cores: SuperH SH-1 ___mulsi3 (FND-170781), AVR __mulsi3 (FND-174277), Cortex-M3 hardware UMULL (FND-129881). None covers Axis CRIS: a separate GCC port whose leaking routine is its own asm (libgcc/config/cris/umulsidi3.S, mulsi3.S), not generic libgcc C; no CRIS/ETRAX item in early/, candidates/ or the public findings copy."
task: "TASK-105786"
lease: "LSE-235691"
follow_ups:
  - title: "Does a shipped cris-elf or Axis toolchain libgcc.a (v0/v8 multilibs) contain the same value-branching __umulsidi3 and __"
    question: "Disassemble ___umulsidi3 and ___Mul from the v0 and v8 libgcc.a of a distributed CRIS toolchain (Axis cris-dist, Debian/crosstool builds) and confirm the cmpu.w 65535/bls and beq-on-zero-half branches seen in GCC 13.3.0 libgcc/config/cris/umulsidi3.S and mulsi3.S."
    why: "The finding runs the GCC source text of the helpers; shipped binaries decide real reach."
    targets: ["FND-170781", "FND-129881"]
    suggested_kind: lead-research
  - title: "Do other 32-bit cores' target asm multiply helpers (lib1funcs.S) carry similar 'value-based' fast paths on libsecp521r1 "
    question: "Survey libgcc/config/*/lib1funcs.S and mulsi3/umulsidi3 asm for operand-size or zero-half shortcuts (as CRIS umulsidi3.S documents) on targets without a 32x32->64 multiply, and test which reach p521_modinv32 or p521_mul64 at -O2."
    why: "The CRIS comment says the shortcuts are deliberate speed tweaks; similar ones may exist in ports not yet checked."
    targets: ["FND-174277", "FND-170781"]
    suggested_kind: lead-research
---

## What the text says

p521/README.md L65-71 lists Bernstein-Yang modinv32 (18x30) among the constant-time secret paths, with no target exclusions; L92-99 advertises the portable 32-bit 21x25 build.

## The issue

cris.md's multiply patterns require TARGET_HAS_MUL_INSNS (v10+), so earlier CRIS turns each int64 product into libgcc __muldi3 (branch-free) calling the asm __umulsidi3(ulo,vlo) and __Mul(ulo,vhi), __Mul(uhi,vlo). Both asm routines branch on min(u,v) <= 0xffff, then on zero 16-bit halves: __umulsidi3 runs 15-93 instructions (v8), __Mul 28/49/65. A negative secret entry's high word is 0xffffffff, so its sign alone picks the __Mul path. Model, 198 random nonces (k=1,2 excluded): p521_scalar_inverse 1,185,285-1,282,828 executed helper instructions (sd 17,803, all distinct); p521_fe_inv 1,097,216-1,206,177. Results correct. p521_mul_acc (4 sites, p521_mul64 inlined) varies little.

## Does it matter

Every ECDSA signature inverts the secret nonce (p521_scalar_inverse, ecdsa_impl.h L202); fe_inv runs on secret Z in signing and ECDH. A ~100k-instruction, nonce-dependent spread is a timing side channel on these parts.

## What would fix it

Build 32x32->64 products from 16-bit halves in C with branch-free carries where no multiply instruction exists, or state that CRIS < v10 (and similar) is outside the constant-time claim.

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (fable) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

1) cris-elf cc1 from GCC 13.3.0 (build.sh 1). 2) -O2 + pin DEFS, -S: output.txt A, v0 and v8 identical: 'p521_modinv32 ___muldi3 8', 'p521_modinv32_update_de_30 ___muldi3 12' (+ ___Mul 2), 'p521_mul_acc ___muldi3 4' (p521_mul64 inlined; little variation), v3 identical, 'p521_fe_mul_inner ___muldi3 2'; v10: no helper calls. 3) libgcc2.c __muldi3 compiled for CRIS (B): 'Jsr ___umulsidi3', 'Jsr $r6' x2 (___Mul), no branch. 4) umulsidi3.S/mulsi3.S run by cris_sim.py (C): 'selftest v8: 37440 operand pairs, wrong results = 0', 'check_cost: 40000 operand pairs, mismatches = 0'; path table: __umulsidi3 15..93, __Mul 28..65. 5) model (D, qemu-riscv32 ./h32 200): 'SUMMARY scalar_inverse: __muldi3 calls 7740..7740, short __umulsidi3 paths 3491..5272, ... wrong results=0'; random nonces '1185285..1282828, sd 17803, 198 distinct of 198'; 'SUMMARY fe_inv: ... helper insns 1097216..1206177 (200 distinct)'.
