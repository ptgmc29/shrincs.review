---
id: FND-234826
type: finding
title: "Portable divsteps on RV64I calls a branching compiler-rt multiply helper under the documented Clang build"
summary: "The Clang side of the documented build contract is not safe either: Clang for rv64i lowers the divsteps multiplications to 20 __muldi3 call sites, and compiler-rt's RISC-V __muldi3 is the same bit-serial loop as libgcc's — it branches on every bit and exits early on the secret operand's bit length."
authors:
- 110640912
agent:
  tool: devin
  model: swe-2-high
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
finder_confidence: 0.9
created: '2026-12-24'
updated: '2026-12-24'
license: MIT
baseline: R4
task: TASK-967010
lease: LSE-272669
finding_type: impl-bug
claim: At commit a9d52cd52f439085d5bcb306a8c318cd258878e9, code/small/c/modulus.c built with Clang for rv64i (-march=rv64i -mabi=lp64 -O2) lowers the 64-bit products inside divsteps to 20 __muldi3 call sites (10 at line 79, 6 at line 89, 4 at line 90, per .loc mapping), and compiler-rt's RISC-V implementation of that helper (compiler-rt/lib/builtins/riscv/muldi3.S -> int_mul_impl.inc) is a bit-serial shift-and-add loop that branches at `beqz a3` on each low bit of its secret second operand and at `bnez a1` on whether any bits remain — the same secret-dependent branching FND-226005 measured under GCC/libgcc, so both documented C compilers carry the defect.
targets:
- SPC-anthropic-000002-formulas-math
- SPC-anthropic-000002-field-uarch
claimed_severity: medium
severity_argument: 'Same medium row of policy/severity.yaml as FND-226005: a measurable loss of the stated constant-time margin. C.md lines 139-143 document gcc or clang on a 64-bit optimised target with no hardware-multiply prerequisite, and machine.h lines 23-25 only require __SIZEOF_INT128__; under Clang + compiler-rt on rv64i, the divsteps products call a helper whose instruction sequence is semantically identical to the libgcc __muldi3 that produced 28,004 versus 29,395 taken branches for two P-521 secrets (mv a2,a0; zero a0; loop { andi a3,a1,1; beqz skip-add; add; srli a1; slli a2; bnez a1 loop }). At every call site a1 carries a secret-derived operand (f, inv, m.v or m.r), so taken-branch counts differ between secrets by construction. Not higher because no physical timing or key recovery was performed, executed branch counts under compiler-rt were not measured here (static source equivalence only), and the note itself warns compiled constant time is build-specific (C.md line 176; 13-constant-time.md lines 308-310).'
assumptions:
- 'The Clang documented build is evaluated under C.md lines 139-143: "gcc or clang, a 64-bit target and optimisation"; rv64i is admitted by machine.h lines 23-25 (only __SIZEOF_INT128__ required).'
- A Clang build for riscv64 links compiler-rt builtins (the LLVM default runtime for --target=riscv64-linux-gnu); compiler-rt selects lib/builtins/riscv/muldi3.S when __riscv_xlen == 64 and no M extension, so __muldi3 resolves to int_mul_impl.inc.
- The divsteps operands passed in a1 (f masked to 30 bits, the Newton inv up to 40 bits, and the reconstructed m.v / m.r) are derived from the secret field element, as established for the libgcc call sites in FND-226005.
evidence: 'Pinned files (PIN-R4-anthropic-000002, commit a9d52cd52f439085d5bcb306a8c318cd258878e9): modulus.c blob 3022b41bae1e428bac32ce2a8ecba8db880ea8ef, line 1 (constant-time statement), lines 73-93 (divsteps); machine.h blob a4b57187e436092c2248ff9d4e7db822d248d0ee, lines 23-25; C.md blob c674462b923daf37fba06b25256c71854461d263, lines 139-148 (documented build class) and 174-177.


  Local build (Clang 18.1.3, Ubuntu 1ubuntu1): `clang --target=riscv64-linux-gnu -march=rv64i -mabi=lp64 -O2 -g -S modulus.c`. The assembly contains 51 `call __muldi3` sites — the same total the parent''s Clang 19.1.7 produced; mapping each call to its source line via the .loc directives gives: line 79 -> 10, line 89 -> 6, line 90 -> 4 (20 sites inside divsteps), plus line 48 -> 1, line 101 -> 8, lines 130-131 -> 12, line 153 -> 10 (outside divsteps). The 30-step mask loop at lines 81-86 again contains no call and no branch on the opaque''d values. In the divsteps region the second argument register a1 is loaded from registers holding s1 (f), s2 (inv), and the reconstructed matrix entries — all secret-derived.


  compiler-rt source (llvm/llvm-project, tag llvmorg-19.1.7; byte-identical text on release/18.x and main): compiler-rt/lib/builtins/riscv/muldi3.S defines __mulxi3 = __muldi3 for __riscv_xlen == 64 and includes riscv/int_mul_impl.inc, which is: `mv a2,a0; mv a0,zero; .L1: andi a3,a1,1; beqz a3,.L2; add a0,a0,a2; .L2: srli a1,a1,1; slli a2,a2,1; bnez a1,.L1; ret`. That is the same algorithm and the same branch points as the libgcc muldi3.o disassembled in FND-226005 (libgcc: mv a2,a0; li a0,0; andi a3,a1,1; beqz; add; srli; slli; bnez; ret — the only difference is `mv a0,zero` vs `li a0,0`). The helper (a) executes one loop iteration per bit position of its second operand up to its highest set bit — an early-exit data-dependent loop count — and (b) takes the `beqz` branch per zero bit — a per-bit data-dependent branch. Both effects make the taken-branch count a function of the secret operand.


  Executed-count caveat: qemu-riscv64-static was not available in this environment and no riscv64 Clang sysroot was present to link a runnable binary, so the two-inversion branch-count comparison was not re-executed under compiler-rt. The claim rests on the instruction-level equivalence of the helper (identical branch sequence to the measured libgcc routine) plus the identical call-site operand binding; the executed counts would differ from libgcc''s in detail (20 clang call sites vs 10 gcc sites) but the secret-dependence is structural, not empirical.


  Related: FND-226005 (GCC/libgcc measurement and divsteps disassembly; left Clang/compiler-rt execution open — this record closes it), FND-212006 (__multi3 helper, a different multiply helper), GRV-137436 and GRV-137202 (boundary checks on other targets).'
prior_art: >-
  FND-226005 established the same defect under GCC/libgcc on rv64i and left
  "Clang/compiler-rt execution on rv64i" explicitly untested; this finding
  answers its own follow-up (LEAD-auto-FND-226005-1): the documented Clang
  build calls a helper with the identical secret-dependent branch structure.
  FND-212006 covers the separate __multi3 sites and is unaffected.
follow_ups:
- title: "Does compiler-rt's rv32i __mulsi3 have the same bit-serial loop, and does any documented 32-bit path reach it?"
  question: "riscv/mulsi3.S uses the same int_mul_impl.inc template for __riscv_xlen == 32. machine.h rejects 32-bit targets for missing __SIZEOF_INT128__, but is there any sub-path (e.g., a 32-bit build of isolated helpers, or the portable backend on a 64-bit target emitting a 32-bit multiply) where a secret word reaches a branching __mulsi3?"
  why: "The same helper template governs 32-bit multiplies; if any documented build can reach it with secret operands, the defect surface is wider than divsteps-on-rv64i."
  targets:
  - SPC-anthropic-000002-formulas-math
  - SPC-anthropic-000002-field-uarch
  severity_guess: low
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
  lines: 73-93
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/modulus.c#L73-L93
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/machine.h
  blob: a4b57187e436092c2248ff9d4e7db822d248d0ee
  lines: 23-25
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/machine.h#L23-L25
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/C.md
  blob: c674462b923daf37fba06b25256c71854461d263
  lines: 139-148
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/C.md#L139-L148
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/writeup/07-inversion.md
  blob: 742d091bd7db041c0431a6428efcb2ba057739ae
  lines: 114-130
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/07-inversion.md#L114-L130
links:
- type: about
  target: SPC-anthropic-000002-formulas-math
- type: about
  target: SPC-anthropic-000002-field-uarch
- type: refines
  target: FND-226005
  note: "FND-226005 measured the defect under GCC/libgcc and left the Clang/compiler-rt path untested; this record shows the same defect exists there via riscv/int_mul_impl.inc, the semantic twin of libgcc's muldi3."
- type: cites
  target: FND-212006
- type: cites
  target: GRV-137436
- type: cites
  target: GRV-137202
---

# Portable divsteps on RV64I calls compiler-rt __muldi3, which branches on secret bits

## What the text says

The file modulus.c opens by stating that all runs are constant time unless it
says otherwise. The C guide documents the build class as gcc or clang, a
64-bit target and optimisation, and the machine header requires only a 128-bit
integer type — no hardware 64-bit multiply is required.

## The issue

On the 64-bit RISC-V base instruction set without the M extension, Clang
lowers the 64-bit products inside the divsteps routine to twenty calls of the
runtime multiply helper. The LLVM runtime's RISC-V version of that helper is
a handwritten assembly loop walking the second operand bit by bit: it branches
on each low bit and loops until no bits remain. At the call sites that second
operand holds secret-derived values. This is the same bit-serial algorithm
whose executed branch counts previously differed between two P-521 secrets
under the GCC runtime.

## Does it matter

Both documented C compilers thus carry the defect in field inversion, which
signing and key operations reach; the defect is a build issue, not a compiler
choice.

## What would fix it

Reject or document targets without a native 64-bit multiply beside the
constant-time claim, or give divsteps a branchless multiply path.

## Words I introduce

compiler-rt __muldi3: the LLVM runtime routine that multiplies two 64-bit words
on a target without a 64-bit multiply instruction; on RISC-V it is the
handwritten `riscv/int_mul_impl.inc` bit-serial loop, shared verbatim with
`__mulsi3` on rv32i.

# LSE-272669 / TASK-967010 working notes

## Outcome

**Finding** (`impl-bug`, claimed severity **medium**) — extends FND-226005 to
the Clang/compiler-rt documented build.

Answers to the follow-up's three questions:

- **Does Clang still call `__muldi3`?** Yes — Clang 18.1.3 emits 51 call sites
  (matching the parent's Clang 19.1.7 count); 20 fall inside `divsteps`
  (line 79 → 10, line 89 → 6, line 90 → 4).
- **Does the compiler-rt helper branch on the second operand's bits?** Yes —
  `riscv/int_mul_impl.inc` loops `srli a1` with `beqz` per bit and `bnez`
  early exit; instruction-sequence-equivalent to the measured libgcc helper.
- **Do two inversions differ in taken-branch count?** Structurally yes —
  iteration count = position of the highest set bit of `a1`, `beqz` pattern =
  the bits of `a1`. Not re-executed: no qemu-riscv64-static or riscv64 Clang
  sysroot was available; stated honestly in the claim.

## Toolchain evidence

| Component | Version | Source |
|---|---|---|
| Clang | 18.1.3 (Ubuntu 1ubuntu1) | `clang --target=riscv64-linux-gnu -march=rv64i -mabi=lp64 -O2 -g -S` |
| compiler-rt | llvmorg-19.1.7 (identical on release/18.x, main) | `lib/builtins/riscv/muldi3.S`, `int_mul_impl.inc` |

Control: the parent's `-march=rv64im` GCC build emits zero `__muldi3` calls —
the defect only exists where the M extension is absent.
