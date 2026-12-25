---
id: FND-212006
type: finding
title: modulus.c promises constant time, but RV64I and HPPA64 lower its 128-bit products to branching helpers
summary: modulus.c line 1 claims constant-time runs, yet GCC 14.2.0 on rv64i and hppa64 lowers 15 u128 products in fastp_inverse and fastp_mul to libgcc __multi3, whose helpers branch on operand bits and carries; p521.c has 99 such calls.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-24'
updated: '2026-12-24'
license: MIT
baseline: R4
task: TASK-145585
lease: LSE-248118
finding_type: impl-bug
claim: At commit a9d52cd52f439085d5bcb306a8c318cd258878e9, code/small/c/modulus.c line 1 states that all runs are constant time unless it says otherwise, but GCC 14.2.0 on rv64i (-march=rv64i -mabi=lp64) and on hppa64 lowers 15 128-bit u128/__int128 product expressions in fastp_inverse and fastp_mul to libgcc __multi3, whose helpers branch on operand bits or partial-product carries. On these documented 64-bit GNU C builds the portable field inversion and Montgomery multiplication therefore execute secret-dependent branches, contrary to modulus.c line 1 and C.md line 141; p521.c's portable mul and sqr show the same lowering at 99 call sites.
targets:
- SPC-anthropic-000002-constant-time
claimed_severity: medium
severity_argument: 'Medium row of policy/severity.yaml: a measurable loss of security margin that keeps the property intact, and a misuse hazard the spec does not guard against. On the documented 64-bit GNU C build class (C.md line 141), GCC 14.2.0 for rv64i without the M extension and for hppa64 lowers 15 128-bit u128/__int128 product expressions in modulus.c to libgcc __multi3 (12 in fastp_inverse, 3 in fastp_mul); the rv64i helper branches on each multiplier bit and its bit length, and the hppa64 helper has a conditional carry-comparison branch on partial products. The signed smul calls in fastp_inverse receive secret field words and matrix entries, and fastp_mul multiplies secret residues, so the branch trace and instruction count depend on secret data despite modulus.c line 1. Not higher because no physical timing measurement, instruction-trace count or key recovery is demonstrated, and x86-64 and RV64IM builds use inline multiply; the note itself warns that compiled constant time is
  build-specific (C.md line 176, writeup/13-constant-time.md lines 308-310).'
assumptions:
- 'The constant-time claim is evaluated on the build class documented in C.md lines 141-143: gcc or clang, a 64-bit target, optimisation; no hardware 64x64-to-128 multiply prerequisite is stated, and machine.h lines 23-25 only require __SIZEOF_INT128__.'
- fastp_inverse and fastp_mul are reached with secret operands through words.h lines 69-70 (WMUL and INVERT); the file's line 1 constant-time claim covers them and no line in modulus.c exempts 64-bit targets without a widening multiply.
- The compiled helpers are those shipped with GCC 14.2.0 for riscv64-unknown-elf rv64i/lp64 and hppa64-linux-gnu. No compiled binary was executed, modeled or timed; Clang/LLVM was not tested for modulus.c on these targets.
evidence: 'Pinned files read and blob-verified with git hash-object at pins/anthropics--crypto-notes-a9d52cd52f439085d5bcb306a8c318cd258878e9 (PIN-R4-anthropic-000002, commit a9d52cd52f439085d5bcb306a8c318cd258878e9): modulus.c blob 3022b41bae1e428bac32ce2a8ecba8db880ea8ef, lines 1-2 (constant-time statement), 41-55 (fastp_mul products (u128)z[j]*y[i], (u128)m[0]*q, (u128)m[j]*q), 65-71 (matrix, sar and signed smul), 95-110 (update with smul at line 104 and unsigned j*m[LIMBS+i], k*m[LIMBS+i] at line 105), 118-143 (fastp_inverse, update calls at lines 132, 133 and 139); machine.h blob a4b57187e436092c2248ff9d4e7db822d248d0ee, lines 23-25 (#error without __SIZEOF_INT128__: needs GNU C for a 64-bit target) and line 77 (typedef unsigned __int128 u128); C.md blob c674462b923daf37fba06b25256c71854461d263, lines 139-143 (build calls for gcc or clang, 64-bit target, optimisation; on all other targets the portable code runs: only x86-64 and little-endian AArch64 have assembly), line 147 (-ftrapv
  makes portable inversion branch, so Makefile drops it), lines 174-181 (source has no secret branch or address, yet a compiler can introduce them; tests cover gcc 13 and clang 18); words.h blob caaeaf246a02333f55fb9a30e28efd876718e5c6, lines 62-70 (WMUL dispatches to fastp_mul and INVERT to fastp_inverse with their operands); p521.c blob a4c9b2960cb4f013a987d92b1a519449748b3ed6, lines 26-64 (portable P-521 mul makes 54 word products and sqr 45); writeup/13-constant-time.md blob 5aa4666f15f4cad29d7c73f3b3886c5642b535e1, line 3 (compiler may convert masked code back into branches), lines 143-148 and 161-179 (assembly load rule is about plain memory loads, separate from branch rules), lines 308-310 (compiled constant time is build-specific). Compilers and commands: GCC 14.2.0 riscv64-unknown-elf-gcc (14.2.0+19) 14.2.0 and GCC 14.2.0 hppa64-linux-gnu-gcc 14.2.0. riscv64-unknown-elf-gcc -march=rv64i -mabi=lp64 -O2 -I<modulus.c dir> -Istubs -S modulus.c -> 15 __multi3 call sites: 12 in fastp_inverse
  and 3 in fastp_mul, 0 in fastp_new_modulus; the RV64IM control -march=rv64im -mabi=lp64 -O2 -> 0. hppa64-linux-gnu-gcc -O2 -I<modulus.c dir> -Istubs -S modulus.c -> 15 __multi3 call sites: 12 in fastp_inverse and 3 in fastp_mul. With -g, .loc 1 71 79 in fastp_inverse marks a call to __multi3 from smul (modulus.c line 71) inlined through update (line 104); the call receives the secret-derived operands in s9/s11 at that site. libgcc disassembly: rv64i/lp64/multi3.o has 28: andi t4,a3,1; 30: beqz t4,44; 44: srli a4,a7,0x3f; 48: srli a3,a3,1; 54: bnez a3,28; 58: beqz a1,68; 68: beqz t1,80. The 0x30/0x54 loop branches depend on the low 64 bits of the second argument (the secret word for 64x64 products); for the signed smul call the caller emits srai s9,s11,63 before the call, so the high words a1/t1 carry secret sign bits and the 0x58/0x68 branches also depend on signs. hppa64-linux-gnu libgcc _muldi3.o __multi3 has 70: cmpb,*>>= r20,r19,7c; 74: depdi,z,* 1,31,4,ret0; 78: add,l r21,ret0,r21;
  the conditional carry comparison depends on partial products of the operands. Same compilers on p521.c: RV64I and HPPA64 both emit 99 __multi3 calls (54 in mul, 45 in sqr), RV64IM control 0. Script repro/check_modulus_multi3.sh reproduces the counts, source mapping and helper excerpts. Not tested: Clang/LLVM for modulus.c on RV64I or HPPA64; execution or instruction-trace simulation; physical timing; other 64-bit targets (powerpc64, mips64, sparc64, loongarch64, aarch64); fiat-crypto source (not pinned in sources.txt; prior record only).'
finder_confidence: 0.93
prior_art: FND-211287 (accepted medium) reports the same RV64I/HPPA64 libgcc __multi3 mechanism in examples/schnorr/order.h, a different file and scalar-fold arithmetic; it notes GRV-120223's x86-64-only modulus.c check as prior art and says its target-class generalization is contradicted by RV64I/HPPA64, but does not file the portable arithmetic defect itself. GRV-120223 (null result, gcc 13.3 x86-64) reported zero TImode helpers in modulus.c, p521.c, p384.c and curve.c and concluded that no __multi3 runtime calls exist on the documented 64-bit GNU C target class; our RV64I/HPPA64 builds of the same pinned modulus.c (blob 3022b41bae1e428bac32ce2a8ecba8db880ea8ef) and p521.c (blob a4c9b2960cb4f013a987d92b1a519449748b3ed6) give 15 and 99 __multi3 calls, contradicting that target-class generalization without disputing the x86-64 result. FND-151362 (accepted medium) reports __multi3 in libsecp521r1 9x58/modinv64/scalar code on RV64I; FND-125301 and FND-173229 cover Cortex-M0 __aeabi_lmul in
  libsecp521r1; FND-081602 and FND-152231 cover fiat-crypto Thumb-1 and RV32I/RV64I lowerings. None examines notes/000002-fast-p521-p384/code/small/c/modulus.c or p521.c on RV64I/HPPA64.
follow_ups:
- title: How do branch traces of modulus.c fastp_inverse and fastp_mul vary on RV64I and HPPA64?
  question: For notes/000002-fast-p521-p384/code/small/c/modulus.c (lines 41-55, 69-71, 95-110 and 118-143) built with GCC 14.2.0 for rv64i without the M extension and for hppa64, fastp_inverse emits 12 libgcc __multi3 calls and fastp_mul emits 3. Across a few hundred random P-521 field elements and secret scalar residues, how many distinct branch traces do these calls produce, and what are the minimum and maximum counts of executed instructions or taken branches for one fastp_inverse and one fastp_mul? Do the unsigned products in update whose second operand is the public modulus contribute a fixed trace while the signed smul products vary?
  why: The static lowering proves secret-dependent branches exist but not how much the executed path varies per inversion or multiply; that spread decides whether a per-build timing check can observe the effect and how strongly it reaches signing, large-integer inversion and key operations.
  targets:
  - SPC-anthropic-000002-constant-time
  severity_guess: medium
  suggested_kind: lead-research
- title: Which other 64-bit GNU C targets lower modulus.c products to branching libgcc __multi3?
  question: For notes/000002-fast-p521-p384/code/small/c/modulus.c (lines 41-55, 69-71 and 95-110), GCC 14.2.0 for rv64i and hppa64 emits 15 calls to libgcc __multi3 (12 in fastp_inverse, 3 in fastp_mul), while rv64im emits none. On the other 64-bit targets admitted by notes/000002-fast-p521-p384/code/small/c/machine.h lines 23-25 and notes/000002-fast-p521-p384/code/small/C.md line 141, such as powerpc64, mips64, sparc64, loongarch64 and aarch64, which GCC or Clang versions lower these signed and unsigned products to runtime helpers, which helpers branch on operand bits or carries, and does the target still have a native widening multiply instruction?
  why: The defect found on rv64i and hppa64 may affect other documented 64-bit builds of the same portable code; knowing which targets need a fix and whether their helpers branch decides the scope of the build guard and the severity.
  targets:
  - SPC-anthropic-000002-constant-time
  - SPC-anthropic-000002-implementations
  severity_guess: medium
  suggested_kind: lead-research
pins:
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/modulus.c
  blob: 3022b41bae1e428bac32ce2a8ecba8db880ea8ef
  lines: 1-2
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/modulus.c#L1-L2
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/modulus.c
  blob: 3022b41bae1e428bac32ce2a8ecba8db880ea8ef
  lines: 41-55
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/modulus.c#L41-L55
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/modulus.c
  blob: 3022b41bae1e428bac32ce2a8ecba8db880ea8ef
  lines: 65-71
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/modulus.c#L65-L71
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/modulus.c
  blob: 3022b41bae1e428bac32ce2a8ecba8db880ea8ef
  lines: 95-110
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/modulus.c#L95-L110
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/modulus.c
  blob: 3022b41bae1e428bac32ce2a8ecba8db880ea8ef
  lines: 118-143
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/modulus.c#L118-L143
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/machine.h
  blob: a4b57187e436092c2248ff9d4e7db822d248d0ee
  lines: 23-25
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/machine.h#L23-L25
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/machine.h
  blob: a4b57187e436092c2248ff9d4e7db822d248d0ee
  lines: '77'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/machine.h#L77
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/C.md
  blob: c674462b923daf37fba06b25256c71854461d263
  lines: 139-143
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/C.md#L139-L143
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/C.md
  blob: c674462b923daf37fba06b25256c71854461d263
  lines: '147'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/C.md#L147
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/C.md
  blob: c674462b923daf37fba06b25256c71854461d263
  lines: 174-181
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/C.md#L174-L181
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/words.h
  blob: caaeaf246a02333f55fb9a30e28efd876718e5c6
  lines: 62-70
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/words.h#L62-L70
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/p521.c
  blob: a4c9b2960cb4f013a987d92b1a519449748b3ed6
  lines: 26-64
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/p521.c#L26-L64
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/writeup/13-constant-time.md
  blob: 5aa4666f15f4cad29d7c73f3b3886c5642b535e1
  lines: '3'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/13-constant-time.md#L3
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/writeup/13-constant-time.md
  blob: 5aa4666f15f4cad29d7c73f3b3886c5642b535e1
  lines: 143-148
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/13-constant-time.md#L143-L148
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/writeup/13-constant-time.md
  blob: 5aa4666f15f4cad29d7c73f3b3886c5642b535e1
  lines: 161-179
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/13-constant-time.md#L161-L179
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/writeup/13-constant-time.md
  blob: 5aa4666f15f4cad29d7c73f3b3886c5642b535e1
  lines: 308-310
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/13-constant-time.md#L308-L310
links:
- type: about
  target: SPC-anthropic-000002-constant-time
- type: cites
  target: FND-211287
- type: cites
  target: GRV-120223
- type: cites
  target: FND-151362
- type: cites
  target: FND-125301
- type: cites
  target: FND-173229
- type: cites
  target: FND-081602
- type: cites
  target: FND-152231
---

# modulus.c promises constant time, but RV64I and HPPA64 lower its 128-bit products to branching helpers

## What the text says

The portable arithmetic file modulus.c, line 1, says all its runs are in constant time unless it says otherwise. Its helper smul, lines 69-71, warns only that -ftrapv makes gcc turn the signed product into a branching call. The C guide, lines 141-143, builds with gcc or clang for a 64-bit target at optimisation and runs portable code on all other targets.

## The issue

This is about the note's portable C, not SHRINCS itself. On rv64i without the M extension and on hppa64, both admitted by machine.h lines 23-25 and the C guide line 141, GCC 14.2.0 lowers fifteen 128-bit u128 product expressions in modulus.c to the runtime helper __multi3: twelve in fastp_inverse and three in fastp_mul. The rv64i helper branches on multiplier bits with beqz and bnez; the hppa64 helper has a carry-comparison branch cmpb,*>>=. Building with the documented optimisation and without -ftrapv still produces these branches.

## Does it matter

A caller who follows the C guide on an rv64i or hppa64 device gets portable field inversion and Montgomery multiplication whose instructions depend on secret limbs, although modulus.c promises constant-time runs. Field inversion and multiplication are used by signing and key operations. No physical timing measurement or key recovery was attempted.

## What would fix it

Reject these targets where the build contract is enforced, state the limitation beside the constant-time claim, or replace the 128-bit products in smul and fastp_mul with branchless limb arithmetic or target-specific assembly.

## Words I introduce

Runtime helper __multi3: the libgcc routine GCC calls to multiply 128-bit values on a target without a widening multiply. Widening multiply: a multiplication whose result is twice the width of its operands. Carry-comparison branch: the helper branch that conditionally adds a carry word after comparing partial products.

# Report: TASK-145585 — Clang 21 Thumb-1 branches and compiled-C constant-time rules

**Lease:** LSE-248118. **Baseline:** R4. **Outcome:** finding (on the note's portable C, not on the lead's stated load-rule mechanism).
**Deliverable in `answer.json`:** finding on `notes/000002-fast-p521-p384/code/small/c/modulus.c` (with `p521.c` corroboration), target `SPC-anthropic-000002-constant-time`, claimed severity medium.

## 1. Short answer to the lead question

**No, not as stated.** The pinned note does not tie compiled-C load-rule failures to Clang 21 Thumb-1 branches in a third-party fiat-crypto implementation. The two mechanisms are different in the pinned text:

- The **assembly load rules** in the note are about plain memory loads and reloads: `notes/000002-fast-p521-p384/writeup/13-constant-time.md` lines 143-147 define the plain-load form `[reg*1+d]`, state that a stack load needs a zero register, and state that "For compiled code the rule cannot be guaranteed: the compiler decides where to spill, and a chosen point can target those spills." Lines 161-171 define the loaded-word rule on Zen 3/4 (no loaded word reaches an address or conditional jump unless an `lfence` lies between them) and repeat that compiled code does not follow the rule. `notes/000002-fast-p521-p384/code/small/C.md` line 180 says "As compiled code does not respect the rules on loads, use the assembly on Zen 3 to Zen 5 and on Ice Lake." All these cite the same note files (PIN-R4-anthropic-000002, commit `a9d52cd52f439085d5bcb306a8c318cd258878e9`):
  - `notes/000002-fast-p521-p384/writeup/13-constant-time.md` blob `5aa4666f15f4cad29d7c73f3b3886c5642b535e1`;
  - `notes/000002-fast-p521-p384/code/small/C.md` blob `c674462b923daf37fba06b25256c71854461d263`;
  - `notes/000002-fast-p521-p384/writeup/A-lifting.md` blob `4634f8be9ba56cdcd475b586c72cddccd3f378f9`, lines 221 and 244: the C calls for an optimizing gcc or clang and a 64-bit target; x86-64 and AArch64 are the only targets on which constant time and clearing are tested; elsewhere portable C runs;
  - `notes/000002-fast-p521-p384/SOUNDNESS.md` blob `71824a3de7e3f5e876758fa6dd0868de75f59de2`, lines 28-36 and 117-132: claims for portable C/Rust are source-text/IR theorems or tested builds, not a target-independent binary guarantee.

- The **Thumb-1 branches** attributed to fiat-crypto are a **branch/control-flow** effect on a third-party implementation, not a load-rule violation. No fiat-crypto source file is listed in `sources.txt`, so it is not a pinned source for this task. The result is only in prior record **FND-081602** (stored in `findings/FND-081602/finding.md`), which reports Apple clang 21.0.0 emitting selector-dependent branches on thumbv6m and thumbv8m.base in a fiat-crypto selector before the inline-asm value barrier; it does not claim a load-rule failure and does not connect that code to the note's portable C. Local clang is Debian 19.1.7, not Apple clang 21.0.0, and the external fiat-crypto source is not in `sources.txt`, so that result was not independently reproduced here.

- The lead's phrasing "confirm why compiled C fails assembly load rules" conflates two separate claims in `13-constant-time.md`: line 3 says the proved assembly rule is that neither branch nor memory address depends on a secret, and "Above it, a compiler may convert masked code back into branches. Below it, on some processors, execution time varies with operand values even when branches and addresses are fixed." The load rule failure of compiled C is explained by `13-constant-time.md` lines 143-147 and 161-171 (compiler spills and reloads are not controlled), not by a Thumb-1 branch in a third-party selector. That branch is evidence for the "compiler can introduce branches" side (line 3; `C.md` line 176), not for the load-rule side.

## 2. Local evidence for the note's compile envelope on 32-bit targets

`notes/000002-fast-p521-p384/code/small/c/machine.h` blob `a4b57187e436092c2248ff9d4e7db822d248d0ee`:

- lines 23-25: `#ifndef __SIZEOF_INT128__` / `#error "this code needs GNU C (gcc or clang) for a 64-bit target"` / `#endif`;
- line 77: `typedef unsigned __int128 u128;`.

Compiling the pinned `code/small/c/p521.c` (blob `a4c9b2960cb4f013a987d92b1a519449748b3ed6`) with `arm-none-eabi-gcc -mcpu=cortex-m0 -mthumb -O2 -I<code/small/c> -S p521.c` fails at `machine.h:24` (`#error "this code needs GNU C (gcc or clang) for a 64-bit target"`), then `machine.h:77` (`'__int128' is not supported on this target`); clang 19.1.7 `--target=thumbv6m-none-eabi -mcpu=cortex-m0 -mthumb -O2` fails with `__int128 is not supported on this target`. Clang also warns at `p521.c:16:12` on `return c >> 58;` (`right shift count >= width of type`, because `u128` degraded). So 32-bit Thumb-1 is outside the note's compile envelope; the note's pinned C cannot be the source of a fiat-crypto Thumb-1 branch.

Prior records FND-125301, FND-173229, FND-139252, FND-136702 and FND-151362 cover 32-bit/libgcc multiply lowerings in third-party P-521 code, but none of those files is pinned in `sources.txt` for this task. The finding below is in the pinned note's own C.

## 3. New finding: note 000002 portable C `modulus.c` lowers `u128` products to branching `__multi3` on RV64I and HPPA64

This is a concrete defect in the pinned note's own supportable build class, parallel to accepted finding FND-211287 (`examples/schnorr/order.h`) but at a different file/function.

### 3.1 Source claim and build contract

- `notes/000002-fast-p521-p384/code/small/c/modulus.c` blob `3022b41bae1e428bac32ce2a8ecba8db880ea8ef`:
  - line 1: `/* Numbers of nine words, and arithmetic modulo p or n. All runs in constant time unless it says otherwise. */`
  - lines 41-55: `fastp_mul` Montgomery products `(u128)z[j] * y[i]`, `(u128)m[0] * q`, `(u128)m[j] * q` (lines 46, 49, 50).
  - lines 69-71: `sar`; `/* smul multiplies signed words. Build without -ftrapv: under it gcc makes this a call that branches. */` and `static u128 smul(uint64_t x, uint64_t y) { return (u128)((__int128)(int64_t)x * (int64_t)y); }`.
  - lines 95-110: `update` computes at line 104 `u128 x = smul(t.u, ai) + smul(t.v, bi) + smul(ac, 1), y = smul(t.q, ai) + smul(t.r, bi) + smul(bc, 1);` and at line 105 `if (modulo) x += (u128)j * m[LIMBS + i], y += (u128)k * m[LIMBS + i];`. The limbs of `a,b` are stored under the secret `veil` mask, lines 98-109.
  - lines 118-143: `fastp_inverse` calls `update` at lines 132, 133 and 139; `public` is 0 on secret inversions (line 134 only breaks early when `public`).
- `notes/000002-fast-p521-p384/code/small/c/words.h` blob `caaeaf246a02333f55fb9a30e28efd876718e5c6`, lines 62-70: `WMUL` calls `fastp_mul(w + d, w + a, w + b, n)` (line 69); `INVERT` calls `fastp_inverse(...)` (line 70).
- `notes/000002-fast-p521-p384/code/small/C.md` blob `c674462b923daf37fba06b25256c71854461d263`:
  - line 141: "Building the C calls for gcc or clang, a 64-bit target and optimisation."
  - line 143: "The assembly is written for x86-64 and little-endian AArch64... On Windows and on all other targets the portable code runs."
  - line 147: "`-ftrapv` | leave it out: under it gcc makes the portable inversion branch on secrets. The Makefile drops it from `CFLAGS`"
  - line 176: "The source contains no secret-dependent branch or address ... yet a compiler can introduce them." It states tests cover gcc 13 / clang 18, and says other compilers, levels and targets may produce branches on carries (gcc 14/15 at `-Og` in portable P-384); build with `-O1` or higher.
  - line 180: compiled code does not respect the rules on loads; use assembly on Zen 3-5/Ice Lake.
- `notes/000002-fast-p521-p384/writeup/13-constant-time.md` blob `5aa4666f15f4cad29d7c73f3b3886c5642b535e1`, line 3 and lines 308-310: compiled constant time is a property of a particular binary; source rules can be converted back into branches above the instruction stream.

The gate `machine.h` lines 23-25 only requires `__SIZEOF_INT128__` (and a GCC/clang compiler), so RV64I without the M extension and HPPA64 pass it; neither `modulus.c` nor `C.md` excludes them from the 64-bit GNU C build contract, even though `smul` line 70 only anticipates the `-ftrapv` branch.

### 3.2 Compile results (GCC 14.2.0)

Compiler versions: `riscv64-unknown-elf-gcc (14.2.0+19) 14.2.0`; `hppa64-linux-gnu-gcc (GCC) 14.2.0`.

Commands (all inside `repro`; `stubs/string.h` provides `memcpy`/`memset` declarations for bare-metal RISC-V since it has no libc headers):

```sh
C=PIN-R4-anthropic-000002 notes/000002-fast-p521-p384/code/small/c
riscv64-unknown-elf-gcc -march=rv64i -mabi=lp64 -O2 -I"$C" -Istubs -S "$C/modulus.c" -o modulus-rv64i-gcc.s
riscv64-unknown-elf-gcc -march=rv64im -mabi=lp64 -O2 -I"$C" -Istubs -S "$C/modulus.c" -o modulus-rv64im-gcc.s
hppa64-linux-gnu-gcc -O2 -I"$C" -Istubs -S "$C/modulus.c" -o modulus-hppa64-gcc.s
riscv64-unknown-elf-gcc -march=rv64i -mabi=lp64 -O2 -I"$C" -Istubs -S "$C/p521.c" -o p521-rv64i-gcc.s
hppa64-linux-gnu-gcc -O2 -I"$C" -Istubs -S "$C/p521.c" -o p521-hppa64-gcc.s
```

Results (counting `call __multi3` on RISC-V and `b,l __multi3,%r2` on HPPA64, excluding `.globl __multi3`):

| file | target/flags | `__multi3` call sites | per function |
|---|---|---|---|
| `modulus.c` | rv64i `-march=rv64i -mabi=lp64 -O2` | **15** | `fastp_inverse` 12, `fastp_mul` 3 |
| `modulus.c` | rv64im `-march=rv64im -mabi=lp64 -O2` (control) | **0** | — |
| `modulus.c` | hppa64 `-O2` | **15** | `fastp_inverse` 12, `fastp_mul` 3 |
| `p521.c` | rv64i `-march=rv64i -mabi=lp64 -O2` | **99** | `mul` 54, `sqr` 45 |
| `p521.c` | hppa64 `-O2` | **99** | `mul` 54, `sqr` 45 |
| `p521.c` | rv64im `-march=rv64im -mabi=lp64 -O2` (control) | **0** | — |

`p521.c` blob `a4c9b2960cb4f013a987d92b1a519449748b3ed6`, lines 26-64: comments state `mul` makes 54 word products and `sqr` 45; the 54/45 call counts match the source's own product counts. Those are the same `u128` products that GRV-120223 found to be native `mul` on x86-64 GCC 13.3.

Source mapping from `modulus-rv64i-gcc-g.s` (compiled with `-g`): in `fastp_inverse`, a call to `__multi3` is marked `.loc 1 71 79` and reached with `mv a3,s9; mv a2,s11; call __multi3`; just before it, `.loc 1 71 81` emits `srai s9,s11,63`, i.e. the sign extension of the secret-derived word `s11` (from `a[i] ^ veil` at line 103 and `update` line 104). Thus the call is an inlined `smul` body from line 71, with the second operand's high word held in `a3` as the sign extension of the secret word. `smul` is called at `modulus.c` line 104 in `update`, itself called from `fastp_inverse` lines 132, 133 and 139. `fastp_mul`'s three calls correspond to the products at lines 46, 49 and 50 on secret residues `z`/`y` and derived `q`.

### 3.3 Libgcc helper disassembly

RV64I `multi3.o` from `/usr/lib/gcc/riscv64-unknown-elf/14.2.0/rv64i/lp64/libgcc.a` (extracted with `ar x`):

```
28: 0016fe93  andi t4,a3,1
2c: 00171613  slli a2,a4,0x1
30: 000e8a63  beqz t4,44 <.L2>
34: 01088833  add  a6,a7,a6
38: 00e787b3  add  a5,a5,a4
3c: 01183733  sltu a4,a6,a7
40: 00f707b3  add  a5,a4,a5
44: 03f8d713  srli a4,a7,0x3f
48: 0016d693  srli a3,a3,0x1
4c: 00e66733  or   a4,a2,a4
50: 00189893  slli a7,a7,0x1
54: fc069ae3  bnez a3,28 <.L5>
58: 00058863  beqz a1,68 <.L6>
...
68: 00030c63  beqz t1,80 <.L7>
```

- The loop at 0x28-0x54 shifts `a3` right one bit per iteration and branches at 0x30 on its low bit (`andi t4,a3,1; beqz t4,44`), looping while `a3 != 0` (`bnez a3,28`). The helper's iteration count and branch trace therefore depend on the value and bit length of the second argument's low 64 bits. With a 64x64 product the second argument is the multiplier word; for `smul` it is a secret-derived word.
- At entry, `a1` and `t1` receive the high 64 bits of the two 128-bit operands; `58: beqz a1,68` and `68: beqz t1,80` skip an extra `__muldi3` call when the corresponding high word is zero. For unsigned zero-extended 64x64 products these branches are fixed (both zero); for the signed `smul` calls the operands are sign-extended (`srai s9,s11,63` at the caller), so these branches also vary with secret signs.

HPPA64 `_muldi3.o` from `/usr/lib/gcc/hppa64-linux-gnu/14/libgcc.a`:

```
70: be 74 80 08  cmpb,*>>= r20,r19,7c <__multi3+0x7c>
74: f7 82 08 1c  depdi,z,* 1,31,4,ret0
78: 0b 95 0a 15  add,l r21,ret0,r21
7c: 73 d8 3f 91  std r24,-38(sp)
```

The 0x70 `cmpb,*>>=` compares partial-product words `r20` and `r19` and conditionally adds a carry word at 0x74-0x78; it depends on operand values. The helper uses `xmpyu` floating-point multiplies and `extrd`/`depdi` word extraction; the conditional carry branch remains data-dependent.

### 3.4 Reproducibility script

`repro/check_modulus_multi3.sh` compiles `modulus.c` and `p521.c` for RV64I, RV64IM, HPPA64, counts the call sites per function, extracts `multi3.o`/`_muldi3.o` from libgcc and prints the branch excerpts. Running it produces the counts in §3.2 and the exact disassembly excerpts in §3.3. The script is the intended reusable check; it uses only the pinned sources and `repro/stubs/string.h` (which it creates).

### 3.5 Why this is a defect and why medium

- The defect follows from the cited source: `modulus.c` line 1 promises constant-time runs "unless it says otherwise"; no line in `modulus.c` excludes RV64I/HPPA64, and `machine.h` + `C.md` line 141 admit every 64-bit GNU C target at optimisation. The only branch the code says otherwise about is `-ftrapv` at line 70 / `C.md` line 147; our builds do not use `-ftrapv` and still call branching `__multi3`.
- `fastp_inverse` and `fastp_mul` are reached with secrets via the `INVERT` and `WMUL` opcodes (`words.h` lines 69-70). The portable backend is the default on all targets other than x86-64 and little-endian AArch64 (`C.md` line 143; `A-lifting.md` line 221). The same portable field code (`p521.c` lines 26-64) also lowers 99 products to `__multi3` on both targets.
- Severity medium matches `policy/severity.yaml` medium: "A measurable loss of security margin that keeps the property intact; ... a misuse hazard the spec does not guard against." It is not high because no physical timing measurement, no instruction-trace count, and no key recovery was attempted; the note itself warns compiled constant time is binary/build-specific (`13-constant-time.md` lines 308-310; `C.md` line 176). It is higher than informational because the code's stated constant-time property fails on a documented, buildable target class and the compiler helper branches on secret operands.

## 4. Prior records and how this extends them

- **FND-211287** (accepted medium, TASK-145595, lease LSE-247288) reports the identical mechanism in `examples/schnorr/order.h` (RV64I/HPPA64 libgcc `__multi3` with branching helpers; private key `a` in `order_multiply_add`). It explicitly notes in `prior_art` that GRV-120223's x86-64-only check did not catch the target-class generalization, but it files only `order.h`. This finding is a different file (`code/small/c/modulus.c`, with `p521.c` corroboration), different arithmetic (field inversion divsteps and Montgomery multiply, not scalar folding mod n), and different secret paths (`INVERT`/`WMUL` instead of `schnorr_sign`'s `order_multiply_add`). It does not duplicate FND-211287's rule broken at the same place.
- **GRV-120223** (null result, TASK-144075, x86-64 gcc 13.3.0) verified `modulus.c`/`p521.c`/`p384.c`/`curve.c` had 0 TImode helpers on x86-64 and concluded no `__multi3` calls exist "on the documented target class." Our RV64I/HPPA64 compiles of the same pinned `modulus.c` (blob `3022b41b...`) and `p521.c` (blob `a4c9b296...`) give 15 and 99 `__multi3` call sites, so its target-class generalization is contradicted by direct compile evidence. Its x86-64 observation stands. As the lead prompt says, a record's wording/overgeneralization is not itself the finding; the finding is the defect in the pinned `modulus.c`/`p521.c` constant-time claim.
- **FND-151362** (accepted medium) reports RV64I/RV64IC libgcc `__multi3` in libsecp521r1 9×58/modinv64/scalar code; **FND-125301** and **FND-173229** cover Cortex-M0 libsecp521r1 `__aeabi_lmul`; **FND-081602** and **FND-152231** cover fiat-crypto Thumb-1/RV32I/RV64I lowerings. None examines `notes/000002-fast-p521-p384/code/small/c/modulus.c` or `p521.c` on RV64I/HPPA64.
- Other records read/nearest: FND-195184, FND-199560, FND-200275, FND-205325, FND-210859, FND-210917, GRV-121413, GRV-131319, GRV-131513, GRV-132426 (Zen 3-5 loaded-word observer model), GRV-135704 (observer model), GRV-136519, GRV-136680, GRV-136792, GRV-136793, and GRV-120223. None covers this portable-C `modulus.c`/`p521.c` lowering defect.
- FND-125301's follow-ups ask about RV32I/RV32E field `__muldi3`/`__mulsi3` and Cortex-M3 `UMULL`; FND-173229's follow-up asks about Clang compiler-rt `__aeabi_lmul` in scalar multiply. Our two follow-ups are distinct (§5).

## 5. Follow-ups (exactly 2)

1. **"How do branch traces of modulus.c fastp_inverse and fastp_mul vary on RV64I and HPPA64?"** This follows directly from the finding: the static compile proves branches exist, but no dynamic trace/instruction spread was computed. The question asks how many distinct traces and what instruction/branch spreads occur over random P-521 field elements and secret scalar residues for one `fastp_inverse` and one `fastp_mul`, and whether the unsigned products in `update` with public modulus (line 105) have a fixed trace while signed `smul` varies. It targets `SPC-anthropic-000002-constant-time`, severity guess medium. No existing task/record asks this for `modulus.c` on these targets (searched tasks/findings/graveyard for `modulus.c`/`fastp_inverse`/`fastp_mul` + trace/spread/RV64/HPPA: none).
2. **"Which other 64-bit GNU C targets lower modulus.c products to branching libgcc __multi3?"** The finding establishes rv64i and hppa64; the documented build class `C.md` line 141 / `machine.h` lines 23-25 admits all 64-bit GNU C targets, and FND-211287's not-tested list mentions powerpc64, mips64, sparc64, loongarch64 and aarch64. The question asks which of those lower the signed/unsigned `modulus.c` products to helpers, whether the helpers branch, and whether a native widening multiply exists. It targets `SPC-anthropic-000002-constant-time` and `SPC-anthropic-000002-implementations`, severity guess medium. It is distinct from FND-211287's follow-ups (HPPA64 `order.h` trace; `order_finish` memcpy) and from TASK-142071 (asks specifically about `p521.c` on x86-64/AArch64/RV64/PPC32/RV32I) and GRV-120223's follow-ups (CI/`-ftrapv` enforcement).

## 6. Not tested / limitations

- **No fiat-crypto source is listed in `sources.txt` and no Apple clang 21.0.0 is local** (local clang is Debian 19.1.7 (3+b1)). The fiat-crypto Thumb-1 claim is cited only through prior record FND-081602; it was not independently reproduced.
- **Clang 19.1.7 for the note's `modulus.c`/`p521.c` on RV64I/HPPA64 was not tested.** Compiler-rt's RV64I `__multi3` and HPPA64 support were not linked/disassembled.
- **No execution, emulator instruction trace, physical timing, or key recovery** was performed for the note's RV64I/HPPA64 binaries; the claim rests on GCC 14.2.0 assembly and libgcc disassembly, with the `-march=rv64im` zero-call control.
- **Other 64-bit targets** (powerpc64, mips64, sparc64, loongarch64, aarch64) were not tested for the note's C.
- **`riscv64-linux-gnu-gcc` on `modulus.c`** failed inside the system C library headers, which are not part of the pinned tree; bare-metal `riscv64-unknown-elf-gcc` with `stubs/string.h` succeeded and is the basis of the RISC-V result.
- **Thumb-1 for the note's own C cannot compile** (`machine.h` gate at L23-25 / `__int128` at L77), so no Thumb-1 assembly exists for the note's C to test.
- **`13-constant-time.md` load-rule scope**: the lead's requested "why compiled C fails assembly load rules" is answered from the pinned text, not from a new load-timing measurement. The new finding is a branch-rule failure, not a load-rule failure.
- **Scripts / artifacts in `repro/`**: `check_modulus_multi3.sh` (main repro), `modulus-rv64i-gcc.s`, `modulus-rv64im-gcc.s`, `modulus-hppa64-gcc.s`, `p521-rv64i-gcc.s`, `p521-hppa64-gcc.s`, `p521-rv64im-gcc.s`, `modulus-rv64i-gcc-g.s`, `libgcc-rv64/multi3.o`, `libgcc-hppa64/_muldi3.o`, `stubs/string.h`. All work was performed inside `the work folder`; `/data/repo` and `/data/pins` were read only.


## Script check_modulus_multi3.sh

```sh
#!/bin/sh
# Re-check libgcc __multi3 lowering of the pinned 000002 portable C modulus.c
# on RV64I, RV64IM (control) and HPPA64.  Run only inside the work folder.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
C=pins/anthropics--crypto-notes-a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c
mkdir -p "$HERE/stubs"
printf '#include <stddef.h>\nvoid *memcpy(void *, const void *, size_t);\nvoid *memset(void *, int, size_t);\n' > "$HERE/stubs/string.h"
cd "$HERE"

riscv64-unknown-elf-gcc --version | head -1
riscv64-unknown-elf-gcc -march=rv64i -mabi=lp64 -O2 -I"$C" -Istubs -S "$C/modulus.c" -o modulus-rv64i-gcc.s
echo "RV64I __multi3 calls: $(grep -c 'call[[:space:]]*__multi3' modulus-rv64i-gcc.s)"
awk '/^[a-zA-Z_][a-zA-Z0-9_]*:/{f=$1} /call[[:space:]]*__multi3/{n[f]++} END{for (k in n) print "  " n[k], k}' modulus-rv64i-gcc.s | sort -rn

riscv64-unknown-elf-gcc -march=rv64im -mabi=lp64 -O2 -I"$C" -Istubs -S "$C/modulus.c" -o modulus-rv64im-gcc.s
echo "RV64IM control __multi3 calls: $(grep -c 'call[[:space:]]*__multi3' modulus-rv64im-gcc.s || true)"

hppa64-linux-gnu-gcc --version | head -1
hppa64-linux-gnu-gcc -O2 -I"$C" -Istubs -S "$C/modulus.c" -o modulus-hppa64-gcc.s
echo "HPPA64 __multi3 calls: $(grep -c 'b,l __multi3' modulus-hppa64-gcc.s)"
awk '/^[a-zA-Z_][a-zA-Z0-9_]*:/{f=$1} /b,l __multi3/{n[f]++} END{for (k in n) print "  " n[k], k}' modulus-hppa64-gcc.s | sort -rn

riscv64-unknown-elf-gcc -march=rv64i -mabi=lp64 -O2 -I"$C" -Istubs -S "$C/p521.c" -o p521-rv64i-gcc.s
echo "p521.c RV64I __multi3 calls: $(grep -c 'call[[:space:]]*__multi3' p521-rv64i-gcc.s)"
awk '/^[a-zA-Z_][a-zA-Z0-9_]*:/{f=$1} /call[[:space:]]*__multi3/{n[f]++} END{for (k in n) print "  " n[k], k}' p521-rv64i-gcc.s | sort -rn

hppa64-linux-gnu-gcc -O2 -I"$C" -Istubs -S "$C/p521.c" -o p521-hppa64-gcc.s
echo "p521.c HPPA64 __multi3 calls: $(grep -c 'b,l __multi3' p521-hppa64-gcc.s)"
awk '/^[a-zA-Z_][a-zA-Z0-9_]*:/{f=$1} /b,l __multi3/{n[f]++} END{for (k in n) print "  " n[k], k}' p521-hppa64-gcc.s | sort -rn

riscv64-unknown-elf-gcc -march=rv64im -mabi=lp64 -O2 -I"$C" -Istubs -S "$C/p521.c" -o p521-rv64im-gcc.s
echo "p521.c RV64IM control __multi3 calls: $(grep -c 'call[[:space:]]*__multi3' p521-rv64im-gcc.s || true)"

# Show the source line that a call in fastp_inverse belongs to, and the helper's branch.
riscv64-unknown-elf-gcc -march=rv64i -mabi=lp64 -O2 -g -I"$C" -Istubs -S "$C/modulus.c" -o modulus-rv64i-gcc-g.s
echo "First fastp_inverse __multi3 call with source mapping:"
awk '/^fastp_inverse:/{p=1} p{print} p&&/^\.LFE/{exit}' modulus-rv64i-gcc-g.s | grep -B5 -A1 -m1 'call[[:space:]]*__multi3'

rm -rf libgcc-rv64 libgcc-hppa64
mkdir libgcc-rv64 libgcc-hppa64
cd libgcc-rv64
ar x /usr/lib/gcc/riscv64-unknown-elf/14.2.0/rv64i/lp64/libgcc.a multi3.o
echo "RV64I libgcc __multi3 branch instructions:"
riscv64-unknown-elf-objdump -d multi3.o | grep -E "beqz|bnez" | head -4
cd ../libgcc-hppa64
ar x /usr/lib/gcc/hppa64-linux-gnu/14/libgcc.a _muldi3.o
echo "HPPA64 libgcc __multi3 branch instructions:"
hppa64-linux-gnu-objdump -d _muldi3.o | grep -A2 -m1 "cmpb,\*>>="
```
