---
id: "FND-199763"
type: "finding"
title: "Intel386/486 builds run p521_mul64's 32-bit fallback on early-out MUL, so scalar_mul time follows secret words"
summary: "On 32-bit x86 the pin builds p521_mul64 from four 32x32 MULs whose operands are halves of secret scalar limbs. The 386/486 multiplier stops early by the multiplier's top set bit, so p521_scalar_mul (ECDSA k^-1*rd) and p521_modinv32 take input-dependent clocks."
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
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "105-126"
    symbol: "p521_mul64"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L105-L126"
links:
  - type: "about"
    target: "PIN-EXT-ext-libsecp521r1"
  - type: "cites"
    target: "FND-129881"
  - type: "cites"
    target: "FND-189960"
  - type: "cites"
    target: "FND-195389"
  - type: "cites"
    target: "FND-196267"
  - type: "cites"
    target: "FND-198026"
finding_type: "impl-bug"
claim: "Under clang 18 (-target i386-linux-gnu) or gcc 13 (-m32) with -march=i486 at -O2 or -Os and the pin's defines (32-bit long, SECP256K1_WIDEMUL_INT64), p521_mul64's fallback (scalar_impl.h L116-124) compiles to MUL r/m32 with r/m = 32-bit halves of a secret limb; on Intel386/486 cores, whose MUL/IMUL clocks depend on the multiplier's most significant bit (Intel 80386 PRM ch.17), a fixed 622 multiplies per p521_scalar_mul cost a modelled 20,520-21,268 clocks over 294 random secret scalars, contrary to p521/README.md's constant-time scalar arithmetic."
targets: ["PIN-EXT-ext-libsecp521r1", "IMP-ext-libsecp521r1"]
claimed_severity: "medium"
severity_argument: "policy/severity.yaml medium: 'A measurable loss of security margin that keeps the property intact'. The pin claims constant time (constant_time_claim: true; README L65-71 lists scalar arithmetic and modinv32). The variation is deterministic per input and driven by secret words (ECDSA L203 k^-1 * r*d; p521_scalar_inverse(nonce), fe_inv). Intel documents the early-out rule for the shipped 80386 (and the 486 has the same 13-42 range), so the per-instruction model is the vendor's own formula. One aggregate time per call is not a key break, so medium, not high. HUNT_SPRINT 5.4 kind (hardware multiplier with operand-dependent cycles on a shipped core); kept-medium precedents of this kind on other cores: FND-195389 (Rocket, scalar_mul), FND-196267 (Ibex, modinv32)."
assumptions:
  - "Target: an Intel386-class or Intel486-class core (desktop or embedded parts such as the Intel386 EX); the 386 clock formula is taken from the Intel 80386 Programmer's Reference Manual. The exact Intel486 formula is needs-verify (only its 13-42 clock range was checked, from a secondary table); Pentium Pro and later have fixed-latency multiplies and are not affected."
  - "m is taken as the explicit r/m operand ('EDX:EAX := EAX * r/m'); the HTML manual copies lose the underline that marks it, so output.txt also reports the other operand as m (alt column). In the harness the second operand is a fixed public B, so clang's alt column is flat there; at the real caller ecdsa_impl.h L203 both operands are secret (k^-1 and r*d+m), and modinv32 varies under both readings for both compilers."
  - "Clocks are modelled per executed multiply in a Unicorn run of the compiled pinned code (memory form +3); no silicon timing was taken. The number of multiplies and the instruction path are fixed per call; only multiply clocks vary."
  - "The attacker can time signing, key generation or ECDH on the device (local or co-resident timing)."
evidence: "See evidence/ (output.txt, harness.c, stubs.c, trace_mul386.py, randstats.py, output.txt) and the Detail section."
finder_confidence: 0.70
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-129881, FND-189960, FND-195389, FND-196267, FND-198026. Same mechanism class on other cores and instructions: FND-129881 (Cortex-M3 UMULL/SMULL, static count), FND-189960 (XScale UMULL in this fallback), FND-195389 (Rocket RV64 MUL early-out, native int128 path), FND-196267 (Ibex RV32 slow MUL, modinv32). None covers x86: no finding measures the Intel386/486 early-out MUL/IMUL, which runs this INT64 fallback on every 32-bit x86 build."
task: "TASK-933607"
lease: "LSE-233906"
follow_ups:
  - title: "Does the Intel486 multiplier use the same early-out formula as the 80386 for MUL/IMUL r/m32 on p521_mul64 operands?"
    question: "The 80386 manual gives clocks = max(ceil(log2 m),3)+6 for MUL/IMUL r/m32; Intel486 tables give 13-42 clocks. What is the exact 486 rule (per-bit or per-group early out, which operand is the multiplier), and how does it change the modelled spread of p521_scalar_mul and p521_modinv32 on i486 builds?"
    why: "This finding models the 386 rule; 486-class embedded cores are the more common surviving parts, and a coarser rule would change how many secret bits each multiply exposes."
    targets: ["FND-129881", "FND-189960"]
    suggested_kind: lead-research
  - title: "Which embedded x86 cores still shipping (Vortex86, AMD Elan SC520) keep an early-out multiplier for MUL r/m32?"
    question: "For DM&P Vortex86 SX/DX/MX/EX and AMD Elan SC400/SC520 (Am5x86), does the vendor documentation give an operand-dependent clock count for MUL/IMUL r/m32, and does a 32-bit libsecp521r1 build on them run p521_mul64's INT64 fallback with secret r/m operands?"
    why: "If these current industrial parts keep the 486 early-out multiplier, the leak applies to hardware that is still sold, not only to legacy Intel386/486 parts."
    targets: ["FND-195389", "FND-196267"]
    suggested_kind: lead-research
---

## What the text says

p521/README.md L65-71 lists the 21x25 field, modinv32 and 'constant-time scalar arithmetic' among the 'Constant-time secret paths'; scalar_impl.h L104 calls p521_mul64 a 'Portable 64x64 -> 128 bit multiply helper (works under INT128 native/struct and INT64)'.

## The issue

On 32-bit x86 the INT64 branch of p521_mul64 is built, and each 32x32 product becomes one MUL instruction. On Intel386/486 the multiplier exits early: a 9-bit word costs 15 clocks, a full 32-bit word 38. The operands are halves of secret scalar limbs (the top limb has at most 9 bits), so each call's time tracks their bit lengths.

## Does it matter

ECDSA signing multiplies k^-1 by r*d (ecdsa_impl.h L203) and inverts the nonce with p521_modinv32 (L202), whose matrix and limb products leak the same way (spread 4,917 clocks, sd 1,027, over 194 random nonces). The library promises constant time here and states no multiplier requirement.

## What would fix it

State a fixed-latency multiplier requirement in the README, or on early-out cores force each multiplier operand's top bit (for example multiply by w | 2^31 and subtract the correction) so the clock count is the same for every value.

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (fable) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

1) Pin 5576d1da, p521/: $CC -march=i486 -O2|-Os -std=c89 -ffreestanding -nostdlib -static -Iinclude -Isrc -I../src -DECMULT_WINDOW_SIZE=13 <Makefile P521_MODULES> harness.c stubs.c src/precomputed_ecmult*.c, CC = clang 18.1.3 -target i386-linux-gnu or gcc 13.3 -m32 (4 binaries). 2) asm: scalar_impl.h:118-121 -> clang 'mul %ebp','mul %ebp','mul %ebx','mul %ebx'; gcc 'mull (%esp)','mul %esi','mul %edi'. No libcalls. 3) python3 -I trace_mul386.py h_c_O2.elf smul 300 11: Unicorn run of p521_scalar_mul(secret x, public B), result checked x*B mod n on every row; 622 multiplies per call for every input, modelled clocks 20,520-21,268 over 294 random x (168 distinct, sd 127.5), repeats identical (edge inputs x=1..3 give 6,046, unreachable for k^-1 and shown only as a control). gcc -O2: 946 multiplies, 16,990-24,604 incl. edge inputs. 4) scalar 200 7 (p521_scalar_inverse, modinv32): 7,835 multiplies fixed, 195,586-200,503 clocks over 194 random scalars (sd 1,027); all four builds and fe_inv vary likewise (output.txt).
