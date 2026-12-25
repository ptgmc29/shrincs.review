---
id: "FND-191470"
type: "finding"
title: "SPARC V7 GCC builds route 21x25 p521_fe_mul_inner and sqr_inner limb products to branching libgcc .umul"
summary: "On SPARC V7 (gcc -mcpu=v7/leon3v7), 21x25 field multiply and square limb products call libgcc __muldi3, whose .umul takes a 13-step path when a secret limb is below 4096. Per k*G, 0..~340 secret-dependent short paths remain under randomized blinding."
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
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "6-82"
    symbol: "p521_fe_sqr_inner"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L6-L82"
links:
  - type: "about"
    target: "PIN-EXT-ext-libsecp521r1"
  - type: "cites"
    target: "FND-173067"
  - type: "cites"
    target: "FND-174049"
  - type: "cites"
    target: "FND-170781"
  - type: "cites"
    target: "FND-157628"
  - type: "cites"
    target: "FND-189232"
finding_type: "impl-bug"
claim: "Under a SPARC V7 build of libsecp521r1 at 5576d1da (sparc gcc 14.2 -m32 -mcpu=v7, also leon3v7, -O1..-Os; 21x25 field), p521_fe_mul_inner and p521_fe_sqr_inner compute each limb product through libgcc __muldi3, whose .umul calls branch to a shorter path when a secret limb is below 4096, so p521_ecmult_gen runs in secret-dependent time, contrary to README.md:65-71."
targets: ["PIN-EXT-ext-libsecp521r1", "IMP-ext-libsecp521r1"]
claimed_severity: "medium"
severity_argument: "severity.yaml severity-4 medium row: measurable loss of security margin (secret-scalar-dependent execution in the documented constant-time field multiply used by key generation and signing) with the property intact. Same kind as kept-medium FND-173067 (SH-1 libgcc ___muldi3 in 21x25 fe_mul_inner) and FND-174049 (AVR libgcc __muldi3 in fe_mul_inner/sqr_inner): a libgcc multiply helper branching on secret limbs on a shipped core. Pin constant_time_claim: true. Unlike FND-173067/174049 the per-multiply trigger is rare (a limb below 4096), but the leak is secret-dependent control flow in a documented constant-time function, and it survives randomized blinding."
assumptions:
  - "Target is a SPARC V7-class core without integer multiply (TSC695 ERC32, LEON3 built without MUL/DIV = -mcpu=leon3v7), built with GCC for the portable 21x25 backend (no __int128)."
  - "libgcc for sparc-*-elf (non-LEON3), sparc-*-rtems (incl. the leon3v7 multilib) and 32-bit non-LEON3 sparc-linux uses lb1spc.S .umul (libgcc/config.host t-softmul); the run rebuilds that .umul (two counters added, branch unchanged) and libgcc2.c __muldi3 from GCC 14.2 sources for v7, not a shipped libgcc.a."
  - "The main run uses p521_ecmult_gen_context_build (default blinding); reviewer reruns with p521_ecmult_gen_blind(seed) gave 441..740 (scalar- and seed-dependent). Only instruction paths are measured (qemu-sparc), 17 fewer instructions per short path; the spread is about 0.01% of a k*G, so the signal is in trace position more than in total time."
  - "Attacker can time or power-trace key generation, signing or ECDH."
evidence: "See evidence/ (output.txt, build.sh, run_ecmult_gen.py, attr.py, harness.c, main_attr.c, muldi3_attr.c, umul_count.S, libc_stub.c, start2.S, output.txt) and the Detail section."
finder_confidence: 0.65
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-173067, FND-174049, FND-170781, FND-157628, FND-189232. FND-173067 (SH-1), FND-174049 (AVR) and FND-170781 (SH-1) are the same helper kind on other chips; none names SPARC, ERC32, leon3v7 or .umul. SPARC V8 findings (FND-157628, FND-147807) are clang branch lowerings in normalize/normalizes_to_zero; V8 has hardware umul. A separate draft covers p521_modinv32 on SPARC V7; this one covers only the field multiply and square."
task: "TASK-933416"
lease: "LSE-222965"
follow_ups:
  - title: "Do other 32-bit SPARC targets without a hardware multiply route field limb products to libgcc .umul?"
    question: "SPARC V7 GCC builds call the branching libgcc .umul helper for the 21x25 limb products in p521_fe_mul_inner and sqr_inner. Do SPARClite and LEON configurations built without hardware multiply generate the same helper calls in these functions?"
    why: "If they do, the documented constant-time promise fails on more shipped SPARC parts than V7 alone."
    targets: ["FND-174049", "FND-173067"]
    suggested_kind: lead-research
  - title: "Does scalar multiplication on SPARC V7 reach the same branching multiply helper?"
    question: "Beyond the field multiply and square, does the secp521r1 scalar arithmetic built for SPARC V7 call libgcc .umul or .mul on secret operands?"
    why: "Scalar arithmetic handles the secret key and nonce directly, so a size-dependent helper there would matter as much as in the field code."
    targets: ["FND-174049", "FND-170781"]
    suggested_kind: lead-research
---

## What the text says

README.md:65-71: 'Constant-time secret paths: 9x58 (uint128) and 21x25 (uint64) Mersenne fields', alongside the comb ecmult_gen and Hamburg ecmult_const.

## The issue

SPARC V7 has no multiply instruction, so GCC emits each 32x32->64 limb product in fe_mul_inner (L16, L19) and fe_sqr_inner (L51-65) as a __muldi3 call. Its two cross products call libgcc .umul, which tests (a|b) & ~0xfff and takes a 13-step path instead of 33 steps, exactly when a limb is below 4096. In qemu-sparc, p521_ecmult_gen over 30 secret scalars took 5367..5644 short paths, all from these two functions. About 5,367 of them are fixed (constant blinding limbs); the secret part, from intermediates and from the 4 table entries with a small limb, stays with randomized blinding (441..740). v8/leon3 builds call no helper.

## Does it matter

Each event is a localized burst of 21-22 short multiplies that marks a small limb of a secret intermediate, or which table entry the secret digit selected. That is visible in a power trace on space and embedded signers. It is rare per multiply (about 2^-13 per limb).

## What would fix it

On no-multiply SPARC, compute 32x32 products with a fixed mulscc sequence (as longlong.h umul_ppmm does) instead of __muldi3, or document these targets as not constant time.

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (fable) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

1) sparc64-linux-gnu-gcc-14 -m32 -mcpu=v7 -O2 -g, objdump -dlr: fe_mul_inner 2 and fe_sqr_inner 6 __muldi3 call sites (secp521r1_field_mul.h L16, L19, L51-65); same at -O1/-O3/-Os and leon3v7; none at v8. 2) lb1spc.S:19-24 .umul 'andncc %o4,0xfff; be mul_shortway'; libgcc2.c:527-538 __muldi3 calls .umul twice. 3) build.sh + run_ecmult_gen.py in qemu-sparc, short paths attributed per __muldi3 call site: k*G 5367..5644 (fe_mul_inner 3969..4158, sqr 1386..1474) over 30 scalars; fe_mul products checked correct. See output.txt.
