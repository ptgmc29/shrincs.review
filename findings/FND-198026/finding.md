---
id: "FND-198026"
type: "finding"
title: "ARM7TDMI SMLAL early termination on SafeGCD transition-matrix entries makes p521_modinv32 cycles vary by input"
summary: "ARM7TDMI-built libsecp521r1 runs p521_modinv32's products as inline SMULL/SMLAL. In the update_fg_30 loop Rs is a transition-matrix entry (u,q,v,r), and the core's multiplier stops early by Rs magnitude, so scalar_inverse(k) and fe_inv take input-dependent time."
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
created: "2026-12-23"
updated: "2026-12-23"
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
    target: "FND-129881"
  - type: "cites"
    target: "FND-196267"
  - type: "cites"
    target: "FND-190198"
  - type: "cites"
    target: "FND-189960"
  - type: "cites"
    target: "FND-195570"
finding_type: "impl-bug"
claim: "Under zig 0.17.1 clang -target arm-linux-musleabi -mcpu=arm7tdmi -marm at -O2 or -Os with the pin's defines (32-bit, SECP256K1_WIDEMUL_INT64, modinv32), p521_modinv32's update_fg_30 loop (inlined, L385-386) issues SMLAL with Rs = u, q, v, r and update_de_30 SMULL/SMLAL with secret operands as Rs; ARM DDI 0210C s6.20 sets m=1..4 by Rs magnitude, so a fixed 7,843 multiplies per p521_scalar_inverse cost a modelled 18,316-19,664 multiplier cycles over 194 random scalars (sd 190), deterministic per input, contrary to p521/README.md's constant-time modinv32."
targets: ["PIN-EXT-ext-libsecp521r1", "IMP-ext-libsecp521r1"]
claimed_severity: "medium"
severity_argument: "policy/severity.yaml medium: 'A measurable loss of security margin that keeps the property intact'. The pin claims constant time (constant_time_claim: true; p521/README.md L65-71 lists modinv32). The variation is deterministic (same input, same count) and driven by secret divstep matrices; p521_scalar_inverse runs on the ECDSA nonce, fe_inv on secret coordinates. ARM documents the early termination for the shipped, cacheless ARM7TDMI (DDI 0210C s6.20), so the instruction-level model is exact up to the core's fixed costs. One aggregate time per call is not a key break, so medium, not high. HUNT_SPRINT 5.4 kind: hardware multiplier with operand-dependent cycles on a shipped core; FND-190198 (ARM7TDMI fe_mul) and FND-196267 (Ibex modinv32) cover other function/core pairs."
assumptions:
  - "Target: ARM7TDMI (ARMv4T) in ARM state; the TRM multiply-cycle rule (m from Rs[31:8], [31:16], [31:24] all zero or all one for signed) applies to every SMULL/SMLAL/MUL/MLA."
  - "Cycles are modelled per executed multiply in a Unicorn run of the compiled pinned code; no silicon trace was taken."
  - "Thumb-state builds call __aeabi_lmul instead (covered by FND-125301/FND-173229 for other function groups); this finding is ARM state only."
  - "The attacker can time signing, keygen or ECDH on the device (local or co-resident timing)."
  - "Instruction count is fixed: every input executes the same 92,569 instructions and 7,843 multiplies (reviewer re-run), so only multiplier cycles vary on a cacheless core."
evidence: "See evidence/ (output.txt, harness.c, stubs.c, trace_mull.py, rs_site.py, output.txt) and the Detail section."
finder_confidence: 0.70
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-129881, FND-196267, FND-190198, FND-189960, FND-195570. FND-129881 (Cortex-M3, Thumb-2) counts variable-cycle multiplies statically on another core. FND-196267 is the same function group on Ibex RV32MSlow (MUL time by bitlen(rs2)), a different core and instruction. FND-190198 (fe_mul) and FND-195570 (scalar_mul) are ARM7TDMI but other function groups; neither covers SafeGCD."
task: "TASK-950774"
lease: "LSE-231739"
follow_ups:
  - title: "Does ARM7TDMI SMLAL early termination in update_de_30 leak the sign masks md/me on each SafeGCD step?"
    question: "In p521_modinv32_update_de_30 on ARM7TDMI ARM-state builds, which of u, v, q, r, md, me and the d/e limbs is Rs at each SMULL/SMLAL, and do md/me (which depend on the sign of d and e) change the per-step multiplier cycles on their own?"
    why: "This finding measured the total over the whole inversion; a per-step split would show whether sign bits of d/e are separately visible, which matters for nonce-bit recovery."
    targets: ["FND-196267", "FND-129881"]
    suggested_kind: lead-research
  - title: "Do ARM9TDMI/ARM920T parts (same ARMv4T multiplier rule) run the same ARM-state p521_modinv32 code with the same cycle sp"
    question: "ARM920T (e.g. Samsung S3C2410) documents the same Rs-based early termination as ARM7TDMI. Is the gcc/clang ARMv4T ARM-state code for p521_modinv32 identical there, and does its 5-stage pipeline add result-use interlocks that change the spread?"
    why: "Widely shipped ARM9 parts would extend the affected set without new code; interlocks could make the measured spread larger or smaller than the ARM7TDMI model."
    targets: ["FND-190198", "FND-195570"]
    suggested_kind: lead-research
---

## What the text says

p521/README.md L65-71 lists 'Bernstein-Yang modinv64/modinv32' among the 'Constant-time secret paths', and modinv32_impl.h L396 says p521_modinv32 is 'constant time in x'.

## The issue

On ARM7TDMI the compiler keeps every 32x32->64 product inline as SMULL/SMLAL. In the update_fg_30 loop the Rs register holds a transition-matrix entry, repeated for all 17 limbs, and the core's multiplier stops 1-3 cycles early when that entry is small. The 43 matrices come from the secret input, so the time of each inversion follows it.

## Does it matter

p521_scalar_inverse runs on the ECDSA nonce with no blinding (ecdsa_impl.h L202); fe_inv also runs on secret coordinates. The library promises constant time here and gives no multiplier caveat, so an ARM7TDMI device signing with it leaks nonce-dependent timing.

## What would fix it

Document a fixed-latency multiplier requirement, or on early-terminating cores split products so Rs is a public or fixed-size value (for example force the top Rs bits set and correct afterwards).

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (fable) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

1) Build (pin 5576d1da, p521/): python3 -m ziglang cc -target arm-linux-musleabi -mcpu=arm7tdmi -marm -O2 (and -Os) -std=c89 -Iinclude -Isrc -I../src -DECMULT_WINDOW_SIZE=13 <Makefile P521_MODULES>; harness.c includes src/secp521r1.c, linked freestanding with stubs.c. 2) asm (-O2 -g): inlined update_fg_30 loop 'smlal r1, r2, r7, r12' (L385 u*fi), 'smlal r0, r3, r7, r10' (L386 q*fi), 'smlal r1, r2, r4, r8' (v*gi), 'smlal r0, r3, r4, r9' (r*gi): Rs = r12/r10/r8/r9. 3) rs_site.py: at those sites Rs repeats over 17 limbs per outer step (e.g. -52080, 2111, -23984, -19645), m histogram differs by input. 4) trace_mull.py h_O2.elf scalar 200 7: 7,843 multiplies per call for every input, sum m 18,316..19,664 over 194 random scalars (167 distinct, sd 190), repeats identical, x*out=1 mod n on all rows; -Os 7,846 multiplies, 18,271..19,619. fe 100 8: 7,842 multiplies, 17,466..18,707 (sd 218).
