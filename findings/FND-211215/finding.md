---
id: FND-211215
type: finding
title: Rust p521 32-bit field multiply on Cortex-M0 calls a branching 64-bit multiply helper
summary: In the Rust p521 32-bit backend, fiat cmov and select lower branchlessly on Thumb-1, but 361 carry_mul and 190 carry_square u64 limb products call libgcc __aeabi_lmul, whose carry branch depends on the secret limbs.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-23'
updated: '2026-12-23'
license: MIT
baseline: R4
task: TASK-131355
lease: LSE-247201
finding_type: impl-bug
claim: At PIN-EXT-ext-rustcrypto-p521 (RustCrypto/elliptic-curves 42d76c29f2663c334b344ed75310259d09223a96), the 32-bit field backend selected by field.rs L34-46 computes its products in u64 in fiat_p521_carry_mul (p521_32.rs L437-907) and fiat_p521_carry_square (L908-1458). On thumbv6m, LLVM lowers those 361 and 190 products to calls to the ARM EABI 64-bit multiply helper; GCC 14.2.1's libgcc __aeabi_lmul contains a conditional branch on carry from the low 32-bit partial products, so control flow depends on secret limb values. The fiat cmov and selectznz themselves are branchless and are not the source of the secret-dependent branch.
targets:
- IMP-ext-rustcrypto-p521
- COD-ext-rustcrypto-p521-p521-crate
- SPC-nist-sp800-186-p521
- SPC-net-node-p521-schnorr
- SPC-anthropic-000011-proposal
claimed_severity: medium
severity_argument: 'Medium row of policy/severity.yaml: a measurable loss of constant-time security margin that keeps the property intact. The pinned RustCrypto p521 pin declares constant_time_claim: true, and P-521 signing multiplies secret field coordinates; on ARMv6-M every 32-bit field multiply and square calls a libgcc 64-bit multiply helper containing a secret-dependent carry branch, exposing timing and instruction-count variation. No full key recovery or physical hardware measurement is demonstrated, and the branch is in the toolchain helper rather than in an LLVM-selected cmov, so medium rather than high.'
assumptions:
- On a 32-bit target the crate's cpubits macro selects p521_32.rs (field.rs L34-46, lines 34-59); the 32-bit fiat backend computes u64 products from 32-bit limbs (p521_32.rs L437-1458).
- Unmodified p521_32.rs was compiled to LLVM IR with rustc 1.85.1 on x86_64-unknown-linux-gnu (LLVM 19.1.7) at -C opt-level=3; the IR was retargeted to thumbv6m and lowered by clang 19.1.7. The rustc thumbv6m target itself was not installed, so a native rustc thumbv6m build was not tested.
- A GCC/libgcc link resolves the calls to the disassembled thumb/v6-m/nofp/libgcc.a __aeabi_lmul; Rust embedded builds may link compiler-builtins instead, which was not inspected.
- An observer can measure instruction timing or count on Cortex-M0 while signing operates on secret field elements; no hardware or simulator measurement was performed.
- 'The bdk crates/p521 wrapper depends on p521 0.13.3 (Cargo.toml L12-14), not the pinned 0.14.1 commit; the finding is against the pinned RustCrypto p521 code in sources.txt, whose pin declares constant_time_claim: true.'
evidence: 'Source pins and blobs: PIN-EXT-ext-rustcrypto-p521 p521/src/arithmetic/field.rs blob 3957c08b34589607f5d2f1231e7c0e9a5d326db4 L34-59 selects field/p521_32.rs for a 32-bit target; p521/src/arithmetic/field/p521_32.rs blob 39f96fc33d9b8e23957fe713286b59f23f3a8912 L220-224 is fiat_p521_cmovznz_u32, L437-907 fiat_p521_carry_mul, L908-1458 fiat_p521_carry_square. p521/src/arithmetic/field/p521_64.rs blob 2d2a736f8c73ba17bdda9025ea9704f951bf6e04 L208-224 and L734-754 were also checked. PIN-R4-net-wallet crates/p521/src/lib.rs blob 0e7cdea5cb02f43d247fb92470c5d188d0f1167b L202-235 has the parity ifs at L204/L220; crates/p521/Cargo.toml blob 8b232ea1990c2a2dd298f6c92c1583d352d62d07 L12-14 requires p521 0.13.3. Toolchain: rustc 1.85.1 (4eb161250 2025-03-15, LLVM 19.1.7), Debian clang 19.1.7, arm-none-eabi-gcc 14.2.1 20241119, GNU objdump 2.44. Commands in work/: copied the pinned p521/src/arithmetic/field/p521_32.rs (blob 39f96fc33d9b8e23957fe713286b59f23f3a8912) verbatim plus extern C
  wrappers into a local Rust source; `rustc --edition=2021 --crate-type=lib --emit=llvm-ir -C opt-level=3 -C panic=abort <local wrapper source> -o fiat_x86.ll` (grep -c '' select '' = 0); patched target triple/datalayout to thumbv6m-unknown-none-eabi in fiat_thumb.ll; `clang -target thumbv6m-none-eabi -mcpu=cortex-m0 -mthumb -O3 -S -x ir fiat_thumb.ll -o fiat_thumb.s`. Results: wrap_cmov 0 conditional branches / 0 helper calls and assembly `rsbs r0,r0,#0; uxtb r0,r0; bics r1,r0; ands r2,r0; adds r0,r2,r1; bx lr`; wrap_select 0/0; wrap_mul 361 `bl __aeabi_lmul` and 0 conditional branches (5 unconditional tail `b` merges); wrap_square 190 `bl __aeabi_lmul` and 0 conditional branches (3 unconditional tail merges); wrap_add, wrap_sub, wrap_to_bytes, wrap_from_bytes 0/0. The same IR route for p521_64.rs gave wrap64_cmov and wrap64_select 0 branches and 0 calls. A C control with `return cond ? a : b;` compiled by clang 19.1.7 for thumbv6m at -O1/-O2/-O3/-Os gave `cmp r0,#0; beq .LBB...; mov r2,r1`,
  showing Thumb-1 lowers LLVM select to a branch because ARMv6-M lacks CSEL/IT; the fiat Rust code instead uses bitwise mask arithmetic (`sub i8 0,arg1; sext i8`). `arm-none-eabi-ar p /usr/lib/gcc/arm-none-eabi/14.2.1/thumb/v6-m/nofp/libgcc.a _muldi3.o > work/_muldi3.o` and `arm-none-eabi-objdump -d work/_muldi3.o` shows __aeabi_lmul at 0x20-0x32: `muls r3,r1; muls r5,r4; muls r1,r0; muls r0,r4; lsrs r4,r5,#16; adds r0,r0,r3; adds r4,r4,r0; mov ip,r1; cmp r3,r4; bls.n 3c`; the branch outcome is the carry out of the low 32-bit partial-product sum and depends on the operand limbs. The direct `rustc --target thumbv6m-none-eabi` attempt failed with E0463 (no std/core target installed).'
finder_confidence: 0.88
prior_art: GRV-054119 scanned the node's src/crypto/p521.cpp and found no cmov/swap/select and public-data-only scope; this check instead examines the pinned Rust p521 crate's 32-bit field backend on Cortex-M0 and finds the fiat cmov branchless while its u64 limb products call a branching libgcc helper. GRV-043090 and GRV-053574 found no source-level leak in the bdk crates/p521 wrapper but did not compile its arithmetic for ARM; GRV-054056 left release-build disassembly open because the p521 dependency is unpinned. FND-081602 established selector-dependent Thumb-1 branches in C fiat-crypto p521_32.c before value barriers under Apple Clang 21.0.0 (C logical ! lowering), a different source and mechanism; FND-152231 found branching __muldi3/__multi3 for C fiat-crypto P-521 on RISC-V. No record found reports the Rust p521 p521_32.rs carry_mul/carry_square helper branch on ARMv6-M.
follow_ups:
- title: Does p521_32's u64 limb multiply call a branching helper in Rust's thumbv6m runtime?
  question: When p521/src/arithmetic/field/p521_32.rs lines 437-1458 is built for thumbv6m with rustc and linked against Rust's compiler-builtins instead of GCC libgcc, does each of the 361 carry_mul and 190 carry_square 64-bit products still call a 64-bit multiply helper that branches on a secret-dependent carry?
  why: The answer decides whether the libgcc __aeabi_lmul branch found with clang 19.1.7 and GCC 14.2.1 also occurs in normal Rust embedded builds of the pinned p521 crate.
  targets:
  - COD-ext-rustcrypto-p521-p521-crate
  - IMP-ext-rustcrypto-p521
  severity_guess: medium
  suggested_kind: lead-research
- title: Can 32-bit partial products remove the secret-dependent helper branch in p521_32.rs?
  question: If fiat_p521_carry_mul and fiat_p521_carry_square in p521/src/arithmetic/field/p521_32.rs lines 437-1458 are rewritten with 32-bit partial products or an explicit branchless multiply sequence, do all 361 and 190 products compile on thumbv6m to code with no secret-dependent branch and with what operation count?
  why: The current 64-bit products route through a branching helper on ARMv6-M, so a concrete branchless rewrite and its cost are needed to judge whether the constant-time claim can be met there.
  targets:
  - COD-ext-rustcrypto-p521-p521-crate
  - SPC-nist-sp800-186-p521
  severity_guess: medium
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-rustcrypto-p521
  path: p521/src/arithmetic/field.rs
  blob: 3957c08b34589607f5d2f1231e7c0e9a5d326db4
  lines: 34-59
  permalink: https://github.com/RustCrypto/elliptic-curves/blob/42d76c29f2663c334b344ed75310259d09223a96/p521/src/arithmetic/field.rs#L34-L59
- pin: PIN-EXT-ext-rustcrypto-p521
  path: p521/src/arithmetic/field/p521_32.rs
  blob: 39f96fc33d9b8e23957fe713286b59f23f3a8912
  lines: 220-224
  permalink: https://github.com/RustCrypto/elliptic-curves/blob/42d76c29f2663c334b344ed75310259d09223a96/p521/src/arithmetic/field/p521_32.rs#L220-L224
- pin: PIN-EXT-ext-rustcrypto-p521
  path: p521/src/arithmetic/field/p521_32.rs
  blob: 39f96fc33d9b8e23957fe713286b59f23f3a8912
  lines: 437-907
  permalink: https://github.com/RustCrypto/elliptic-curves/blob/42d76c29f2663c334b344ed75310259d09223a96/p521/src/arithmetic/field/p521_32.rs#L437-L907
- pin: PIN-EXT-ext-rustcrypto-p521
  path: p521/src/arithmetic/field/p521_32.rs
  blob: 39f96fc33d9b8e23957fe713286b59f23f3a8912
  lines: 908-1458
  permalink: https://github.com/RustCrypto/elliptic-curves/blob/42d76c29f2663c334b344ed75310259d09223a96/p521/src/arithmetic/field/p521_32.rs#L908-L1458
- pin: PIN-R4-net-wallet
  path: crates/p521/src/lib.rs
  blob: 0e7cdea5cb02f43d247fb92470c5d188d0f1167b
  lines: 202-235
  permalink: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/src/lib.rs#L202-L235
- pin: PIN-R4-net-wallet
  path: crates/p521/Cargo.toml
  blob: 8b232ea1990c2a2dd298f6c92c1583d352d62d07
  lines: 12-14
  permalink: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/Cargo.toml#L12-L14
links:
- type: about
  target: IMP-ext-rustcrypto-p521
- type: cites
  target: GRV-054119
- type: cites
  target: FND-081602
- type: cites
  target: FND-152231
- type: cites
  target: GRV-043090
- type: cites
  target: GRV-053574
- type: cites
  target: GRV-054056
---

# Rust p521 32-bit field multiply on Cortex-M0 calls a branching 64-bit multiply helper

## What the text says

The Rust p521 crate's 32-bit field backend is generated from fiat-crypto and says it is designed to keep secret-dependent operations in constant time. Its conditional select forms a bit mask with subtraction, sign extension, and bitwise operations. Its field multiply and square form 64-bit products from 32-bit limbs.

## The issue

This is not about SHRINCS itself but about the Rust p521 crate's 32-bit field backend on ARMv6-M. Compiling the unmodified field file and lowering its intermediate representation for thumbv6m with Clang 19.1.7 leaves the conditional select branchless, but turns 361 products in carry_mul and 190 in carry_square into calls to the ARM EABI 64-bit multiply helper. Disassembly of GCC 14.2.1's libgcc helper shows a conditional branch on a carry from the low 32-bit partial products, so instruction count varies with the secret limb values.

## Does it matter

The crate is marked as constant-time and its field operations run on secret coordinates and during inversion in P-521 signing. On Cortex-M0 an observer of timing or instruction count can learn bits of those operands across many field multiplications.

## What would fix it

Rewrite the 32-bit field multiply and square to use 32-bit partial products or an explicit branchless multiply sequence, or supply a branchless ARMv6-M helper, and verify that the generated code contains no secret-dependent branch.

## Words I introduce

None.

# LSE-247201 working notes — TASK-131355 (baseline R4)

## Lead

Why does LLVM lower constant-time P-521 limb cmov into secret-dependent branches on ARM Cortex-M0 (Thumb-1)? The task text asks which LLVM IR Select or subtle::Choice patterns in `crates/p521` compile into secret-dependent BEQ/BNE branches.

## What I did

- Read `task.md`, `template.md`, `prompt-1.md`, `sources.txt`, `prior.md`, `context/` and `context/records/`.
- Read the pinned bdk wrapper `crates/p521/src/lib.rs` and `Cargo.toml` (PIN-R4-net-wallet) and the pinned RustCrypto p521 crate (PIN-EXT-ext-rustcrypto-p521), especially:
  - `p521/src/arithmetic/field.rs` L34-59 (cpubits 32/64 selects `p521_32.rs` on 32-bit targets);
  - `p521/src/arithmetic/field/p521_32.rs` L220-224 (cmov), L437-907 (carry_mul), L908-1458 (carry_square), L1459-1500 (selectznz);
  - `p521/src/arithmetic/field/p521_64.rs` L208-224 (64-bit cmov), L722-754 (selectznz).
- Checked related records in `/data/repo`: FND-081602 (C fiat-crypto Thumb-1 cmov branch under Apple Clang 21), FND-152231 (RISC-V C fiat-crypto `__muldi3`/`__multi3` branch), GRV-043090, GRV-053574, GRV-054056 (bdk p521 signing source/disassembly), and the required prior list in `prior.md`.
- Built and inspected code in `work/` only (never `/tmp`).

## Toolchain used

- `rustc 1.85.1 (4eb161250 2025-03-15)`, host `x86_64-unknown-linux-gnu`, LLVM 19.1.7.
- `Debian clang version 19.1.7 (3+b1)`.
- `arm-none-eabi-gcc (15:14.2.rel1-1) 14.2.1 20241119`.
- GNU objdump 2.44.
- No `thumbv6m-none-eabi` Rust core/std target is installed: direct `rustc --target thumbv6m-none-eabi` fails with `E0463: can't find crate for std`. This limitation is stated in the answer.

## Results

### 1. Fiat cmov and select are branchless on thumbv6m

Created a local Rust wrapper source in `work/` holding the pinned `p521/src/arithmetic/field/p521_32.rs` (blob 39f96fc33d9b8e23957fe713286b59f23f3a8912) verbatim plus `extern "C"` wrappers (`wrap_cmov`, `wrap_select`, `wrap_add`, `wrap_sub`, `wrap_mul`, `wrap_square`, `wrap_to_bytes`, `wrap_from_bytes`).

```
rustc --edition=2021 --crate-type=lib --emit=llvm-ir -C opt-level=3 -C panic=abort <local wrapper source> -o fiat_x86.ll
grep -c ' select ' fiat_x86.ll
# 0
```

The IR `wrap_cmov` has no `select` and no branch:

```
start:
  %_8 = sub i8 0, %a1
  %_7 = sext i8 %_8 to i32
  %_11 = and i32 %_7, %a3
  %_13 = xor i32 %_7, -1
  %_12 = and i32 %_13, %a2
  %_10 = or disjoint i32 %_11, %_12
  store i32 %_10, ptr %out, align 4
  ret void
```

Retargeted the IR to `thumbv6m-unknown-none-eabi` and lowered with Clang 19.1.7 (`-mcpu=cortex-m0 -mthumb -O1/-O2/-O3/-Os`). `wrap_cmov` at all levels:

```
rsbs r0, r0, #0
uxtb r0, r0
bics r1, r0
ands r2, r0
adds r0, r2, r1
bx lr
```

Counts from `work/fiat_thumb.s` (-O3 lowering):

| wrapper | conditional branches | `bl __aeabi_lmul` |
|---|---:|---:|
| wrap_cmov | 0 | 0 |
| wrap_select | 0 | 0 |
| wrap_mul | 0 | 361 |
| wrap_square | 0 | 190 |
| wrap_add | 0 | 0 |
| wrap_sub | 0 | 0 |
| wrap_to_bytes | 0 | 0 |
| wrap_from_bytes | 0 | 0 |

(There are a few unconditional `b .LBB...` tail merges inside wrap_mul/square; they are not conditional.) The 64-bit backend `p521_64.rs` `fiat_p521_cmovznz_u64` / `selectznz` was also lowered to thumbv6m through the same IR route: 0 branches and 0 helper calls in `wrap64_cmov` / `wrap64_select` (`work/fiat64_thumb.s`).

Why an LLVM `select` can still become a branch on Thumb-1: a local C control with `select32`/`select64` using `return c ? a : b;` compiled with Clang 19.1.7 `-target thumbv6m-none-eabi -mcpu=cortex-m0 -O1/-O2/-O3/-Os` to `cmp r0, #0; beq .LBB...; mov r2, r1` (and two branches for select64). ARMv6-M has no CSEL/IT. The pinned Rust fiat cmov does not use an LLVM select; it uses a mask from `sub i8 0, arg1; sext`. This is also why C fiat-crypto's logical `!` form in FND-081602 can differ from the Rust file's bitwise `!`.

### 2. 32-bit field multiplication calls a branching libgcc helper

`p521_32.rs` computes 32-bit limb products in `u64` (e.g. L438: `let x1: u64 = ((arg1[18] as u64) * (arg2[18] as u64));`). On thumbv6m, Clang lowers these to `bl __aeabi_lmul` (361 in carry_mul, 190 in carry_square).

Extracted the shipped helper and disassembled it (read-only archive extraction into work/):

```
arm-none-eabi-ar p /usr/lib/gcc/arm-none-eabi/14.2.1/thumb/v6-m/nofp/libgcc.a _muldi3.o > work/_muldi3.o
arm-none-eabi-objdump -d work/_muldi3.o
```

At `__aeabi_lmul` 0x20-0x32:

```
20: 434b muls r3, r1
22: 4365 muls r5, r4
24: 4341 muls r1, r0
26: 4360 muls r0, r4
28: 0c2c lsrs r4, r5, #16
2a: 18c0 adds r0, r0, r3
2c: 1824 adds r4, r4, r0
2e: 468c mov ip, r1
30: 42a3 cmp r3, r4
32: d903 bls.n 3c <__aeabi_lmul+0x3c>
34: 2380 movs r3, #128
...
3a: 44c4 add ip, r8
```

The `bls.n` at 0x32 is the carry propagation into the high word; it is taken when the sum of low-half partial products wraps 32 bits. Its outcome depends on the low 32 bits of the 32x32 operand pair, i.e. on the limb values. For `p521_32.rs` carry_mul/carry_square on secret field elements, these limbs are secret. This is the concrete implementation defect: the conditional-time claim of PIN-EXT-ext-rustcrypto-p521 (`constant_time_claim: true`) is not met on ARMv6-M because of 64-bit multiply lowering to libgcc, not because of the cmov.

### 3. `crates/p521` wrapper

`crates/p521/src/lib.rs` L204 and L220 branch on `bool::from(point.y_is_odd())` / `bool::from(nonce_point.y_is_odd())`; GRV-043090 and GRV-053574 already analyzed those parity branches as public-equivalent and noted PIN-R4-net-wallet has `constant_time_claim: false`, so they are not the defect here. `Cargo.toml` L13 requires p521 `0.13.3`, while the pinned RustCrypto pin is 0.14.1; the finding is against the pinned 0.14.1 source, and whether 0.13.3 resolves to the same 32-bit backend is left as a follow-up.

## Limits / where verification stopped

- Did not compile or run with a native `thumbv6m-none-eabi` rustc target (not installed); used rustc x86_64 LLVM IR + Clang 19.1.7 thumbv6m lowering.
- Did not inspect Rust `compiler-builtins`' thumb `__aeabi_lmul`; only GCC 14.2.1 libgcc was disassembled. Rust embedded links may use compiler-builtins.
- Did not run on Cortex-M0 hardware or measure cycles; no timing simulation.
- Did not prove that bdk's resolved p521 0.13.3 source is identical to pinned 0.14.1.
- Did not test ARMv8-M Baseline, MIPS, PowerPC, x86, AArch64, or other targets.

## Answer

Finding: the cmov premise is false for the pinned Rust fiat code (cmov and selectznz lower branchlessly), but the 32-bit field multiply/square reaches a secret-dependent branch in libgcc's `__aeabi_lmul` on ARMv6-M.
