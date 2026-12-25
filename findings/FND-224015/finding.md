---
id: FND-224015
type: finding
title: Unbarriered in_range zero-test mask lowers to a branch on PowerPC and s390x
summary: LLVM 19 turns the unbarriered equality mask in code/small/rust/src/modulus.rs lines 92-94 into a select; powerpc64, powerpc and s390x then emit a branch on whether the secret words are zero. Rejected inputs zero and the modulus share the failed status but take different paths.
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
task: TASK-145004
lease: LSE-260524
finding_type: impl-bug
claim: At anthropics/crypto-notes a9d52cd (PIN-R4-anthropic-000002), code/small/rust/src/modulus.rs L92-94 forms the in_range zero-test mask (or | or.wrapping_neg()) >> 63 and uses it in a bitwise and with no opaque barrier; code/small/rust/src/words.rs L39-41 wraps only the result after in_range returns. LLVM 19.1.7 folds the mask into a select, which powerpc64, powerpc and s390x lower to a secret-dependent branch on whether all words of x are zero, contradicting modulus.rs L1 ("All runs in constant time unless it says otherwise") and writeup/13-constant-time.md L320 ("We apply a barrier to each mask after it is formed").
targets:
- SPC-anthropic-000002-proofs-soundness
- SPC-anthropic-000002-implementations
claimed_severity: low
severity_argument: 'Low: on powerpc64, powerpc and s390x builds of the portable Rust code, the executed check takes a secret-dependent branch on whether all nine words of the checked number are zero; x=0 and x=m both return the same failed mask 0 but execute different blocks, so timing reveals whether a rejected key or nonce is exactly zero beyond the status. Accepted keys and nonces are nonzero and never take the branch, so no bits of a valid secret leak. This fits the low row: a concrete defect on untested portable targets with no path to a broken property for accepted keys; the Rust README also says those targets were not timed (lines 5, 122).'
assumptions:
- All pinned text was read from PIN-R4-anthropic-000002 at commit a9d52cd52f439085d5bcb306a8c318cd258878e9; cited blobs were verified by git hash-object; no pinned source or shared clone was modified.
- The pinned crate declares Rust 1.89 but only rustc 1.85.1 (LLVM 19.1.7) is installed; a working copy changed only rust-version metadata to 1.85, and the copied crate's release LLVM IR was emitted without changing logic.
- Non-x86_64 targets were compiled by clang 19.1.7 (same LLVM version as rustc) from rustc-emitted helper LLVM IR because no cross-target Rust core libraries are installed.
- The harness passes a[9] all zero except a[0]=0,1,2 and modulus m[0]=2; both x=0 and x=m=2 are rejected and return the same failed mask 0, while x=1 returns the passing nonzero mask.
- Only the linked powerpc64, powerpc and s390x executables were run, under qemu-user-static 10.0.13 built with target GCC 14.2.0; no hardware timing measurements or full-crate cross builds were made.
evidence: 'Pinned files and blobs (git hash-object): code/small/rust/src/modulus.rs 16f77eaa6b3296f43c35e1c2e60b36702b13f81c (L1, L91-95); words.rs 3c53fae2b6d58ed9bdd20fbb14214ecbf0508e45 (L39-41, L55); other.rs fc3097403067591f88a311f55d8ac16853f58246 (L1-8, L24-29); lib.rs 0968066d5f0e8b90304c00cfbd02b740bd2758ee (L74-80); rust/README.md 365b04755457f76734e065b46afef9fa003b2582 (L5, L111-122); writeup/13-constant-time.md 5aa4666f15f4cad29d7c73f3b3886c5642b535e1 (L312-324); proofs/NistP/Small/Aeneas/README.md c5c4f1873b640426dee6705e7267daeb44380244 (L3-9, L72-75). Built a copy in work/small and ran cargo rustc --release --no-default-features -- --emit=llvm-ir; t_ir_portable/release/deps/fastp-581487b6d2658c0e.ll L38602-38666 shows define noundef range(i64 0, 2) ... in_range and select i1 %.not, i64 0, i64 %37; L46312-46316 shows the select followed by an x86 asm barrier and and. Isolated helper helpers.rs (copy of module logic) with rustc 1.85.1 --crate-type=lib --emit=llvm-ir -C opt-level=3
  gives helpers3.ll L281 and L377 select before the asm sideeffect barrier. clang 19.1.7 --target=powerpc64-unknown-linux-gnu -O3 -c helpers3.ll, linked by powerpc64-linux-gnu-gcc 14.2.0 -static, gives check at 10000e78: beq 10000e80; 10000e7c: mr r4,r5; 10000e80: std r4,-48(r1), addi/ld, empty asm barrier; s390x check has 1001062: cgije %r1,0,100106c; 1001068: lgr %r0,%r3; powerpc32 has 1000103c and 10001044: beq ...; mr fallthrough. x86-64 h3_x86_64.s check has orq %rcx,%rdx; cmoveq %rdi,%r10; AArch64 h3_a64.s has cmp x8,#0; csel x8,xzr,x9,eq; riscv64 h3_rv64.s has seqz/addi/and. Harness main_ppc.c (a[0]=0/1/2, m[0]=2, ok=~0) called the clang-linked Rust helper check and was run under qemu-ppc64-static, qemu-ppc-static and qemu-s390x-static (10.0.13) with -d exec,nochain. Inputs 0 and 2 both returned failed mask 0 (exit 0), input 1 returned passing mask (exit 1); after-check trace blocks were 0x10000e80 for 0 and 0x10000e7c for 1 and 2 on powerpc64; 0x100106c for 0 and 0x1001068 for 1
  and 2 on s390x; 0x10001044/0x1000104c for 0 and 0x10001040/0x10001048 for 1 and 2 on powerpc32. m68k disassembly showed beqs but execution was not validated. Not tested: full-crate cross builds, rustc 1.89/1.99, LTO, x86-64/AArch64 timing, Windows, ARM, RISC-V execution, MIPS, SPARC, WASM.'
finder_confidence: 0.9
prior_art: 'FND-199560 and FND-200275 are on the same pin and implementation target but concern code/small/rust/src/x86_64.rs drain() writing below RSP on Windows/no-red-zone x86-64 targets; neither examines modulus.rs, in_range, LLVM select lowering, or any non-x86 target. TASK-144884 (closest open task, similarity 0.345, duplicate=false) asks whether LLVM lowers Rust mask helpers on ARM or 32-bit targets; this check differs in site, mechanism and target: the unbarriered mask at modulus.rs L92-94 is folded to a select and executed as a branch on powerpc64, powerpc and s390x, while x86-64/AArch64 keep a branchless select and rv64 keeps seqz/addi/and. No record read reports this defect.'
follow_ups:
- title: Would wrapping the zero-test mask at modulus.rs line 94 in opaque remove the branch?
  question: If the expression (or | or.wrapping_neg()) >> 63 at code/small/rust/src/modulus.rs line 94 is passed through opaque before the bitwise and, do clang 19 and rustc 1.89 or later keep the zero test branchless on powerpc64, powerpc, s390x and m68k, or can LTO still turn it into a select and branch?
  why: The proposed fix is a barrier on the mask itself rather than on the result after in_range returns; if the branch survives that barrier, a different formulation of in_range is needed.
  targets:
  - SPC-anthropic-000002-implementations
  severity_guess: low
  suggested_kind: lead-research
- title: Do the opaque masks in p384.rs and machine.rs also become branches on these targets?
  question: Do the opaque calls at code/small/rust/src/p384.rs line 11 and code/small/rust/src/machine.rs line 95 survive LLVM lowering on powerpc64, powerpc, s390x, m68k and riscv32, or do those masks also become conditional branches on secret data?
  why: This check executed only the equality mask in code/small/rust/src/modulus.rs lines 92-94; if other barrier-protected masks lower to branches on the same targets, the scope of the portable-target problem is wider than one line.
  targets:
  - SPC-anthropic-000002-implementations
  - SPC-anthropic-000002-proofs-soundness
  severity_guess: low
  suggested_kind: lead-research
pins:
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/rust/src/modulus.rs
  blob: 16f77eaa6b3296f43c35e1c2e60b36702b13f81c
  lines: 91-95
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/rust/src/modulus.rs#L91-L95
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/rust/src/words.rs
  blob: 3c53fae2b6d58ed9bdd20fbb14214ecbf0508e45
  lines: 39-41
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/rust/src/words.rs#L39-L41
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/rust/src/other.rs
  blob: fc3097403067591f88a311f55d8ac16853f58246
  lines: 1-8
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/rust/src/other.rs#L1-L8
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/rust/src/lib.rs
  blob: 0968066d5f0e8b90304c00cfbd02b740bd2758ee
  lines: 74-80
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/rust/src/lib.rs#L74-L80
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/rust/README.md
  blob: 365b04755457f76734e065b46afef9fa003b2582
  lines: 5-6
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/rust/README.md#L5-L6
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/rust/README.md
  blob: 365b04755457f76734e065b46afef9fa003b2582
  lines: 111-122
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/rust/README.md#L111-L122
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/writeup/13-constant-time.md
  blob: 5aa4666f15f4cad29d7c73f3b3886c5642b535e1
  lines: 312-324
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/13-constant-time.md#L312-L324
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/proofs/NistP/Small/Aeneas/README.md
  blob: c5c4f1873b640426dee6705e7267daeb44380244
  lines: 3-9
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/NistP/Small/Aeneas/README.md#L3-L9
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/proofs/NistP/Small/Aeneas/README.md
  blob: c5c4f1873b640426dee6705e7267daeb44380244
  lines: 72-75
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/NistP/Small/Aeneas/README.md#L72-L75
links:
- type: about
  target: SPC-anthropic-000002-proofs-soundness
- type: cites
  target: FND-199560
- type: cites
  target: FND-200275
---

# Unbarriered in_range zero-test mask lowers to a branch on PowerPC and s390x

## What the text says

The constant-time note says a barrier is applied to each mask after it is formed, at full width and inside the loop, and the Rust modulus source says all its runs are constant time unless it says otherwise (writeup/13-constant-time.md line 320; code/small/rust/src/modulus.rs line 1).

## The issue

This is about the Rust implementation, not the scheme. code/small/rust/src/modulus.rs lines 92-94 form the zero-test mask (or | or.wrapping_neg()) >> 63 and use it in a bitwise and with the borrow, with no opaque call on that mask; code/small/rust/src/words.rs lines 39-41 wrap only the result after in_range returns. LLVM folds the mask arithmetic into a select between zero and the borrow. On powerpc64, powerpc and s390x the compiler then emits a conditional branch on whether all words of the checked number are zero; on x86-64 and AArch64 the same select has no branch.

## Does it matter

Portable Rust builds on those targets execute different control flow for two rejected secrets with the same failed status: a zero word array takes the branch and a nonzero out-of-range number does not. The branch reveals whether a rejected key or nonce is zero, beyond the returned status, and breaks the stated barrier rule. Accepted keys are nonzero, so no bits of an accepted key leak.

## What would fix it

Pass the zero-test mask in code/small/rust/src/modulus.rs line 94 through opaque before the bitwise and, as the table-scan mask in code/small/rust/src/words.rs line 55 does, so the compiler cannot turn the equality test into a select or a branch.

## Words I introduce

zero-test mask: the expression that is one when all nine words of a number are zero.

# TASK-145004 working notes

Pin: `PIN-R4-anthropic-000002`, anthropics/crypto-notes at
`a9d52cd52f439085d5bcb306a8c318cd258878e9`, note `notes/000002-fast-p521-p384`.

## Answer in one line

Yes, on this pin LLVM 19.1.7 removes the equality mask in the portable Rust
`modulus::in_range` helper (`code/small/rust/src/modulus.rs` L92-94): it becomes
a `select`, and on powerpc64, powerpc and s390x the backend emits a conditional
branch on whether all words of the checked number are zero. On x86-64 and
AArch64 the same select is branchless (`cmov`/`csel`); on riscv64 it remains
`seqz`/`addi`/`and`. The branch is executed and traced under qemu-user-static
for powerpc64, powerpc and s390x.

## Pinned sources read and blobs

Verified with `git hash-object` against the pin tree:

- `notes/000002-fast-p521-p384/code/small/rust/src/modulus.rs`
  `16f77eaa6b3296f43c35e1c2e60b36702b13f81c`
  - L1: `//! Numbers of nine words, and arithmetic modulo p or n. All runs in constant time unless it says otherwise.`
  - L91-95: `/// Returns 1 if 0 < x < m and 0 if not.`; `pub fn in_range`; `let or = differs(x, 0);`; `sub(x, m).1 & (or | or.wrapping_neg()) >> 63`
  - L97-100: `reduce` with `opaque(borrow.wrapping_neg())`
- `notes/000002-fast-p521-p384/code/small/rust/src/words.rs`
  `3c53fae2b6d58ed9bdd20fbb14214ecbf0508e45`
  - L39-41: `fn check(ok, a, m) { ok & opaque(w::in_range(a, m).wrapping_neg()) }`
  - L51-56: table `scan` applies `opaque(...)` to each mask after forming it
  - L64-66: `flip` applies `opaque` to its mask
  - L93-116: interpreter `steps`; `CHECK => ok = check(...)`
- `notes/000002-fast-p521-p384/code/small/rust/src/other.rs`
  `fc3097403067591f88a311f55d8ac16853f58246`
  - L1-8: elsewhere `opaque` is `core::hint::black_box`; module comment says
    black_box is a hint, registers are not cleared, nothing was timed, and on
    RV32 carries of secrets branch.
  - L24-29: `sbb` uses `u128::wrapping_sub` and `(t >> 64) & 1`
- `notes/000002-fast-p521-p384/code/small/rust/src/lib.rs`
  `0968066d5f0e8b90304c00cfbd02b740bd2758ee`
  - L74-80: non-x86-64/non-aarch64 (or Miri) selects `other as arch`
- `notes/000002-fast-p521-p384/code/small/rust/README.md`
  `365b04755457f76734e065b46afef9fa003b2582`
  - L5: tests of compiled Rust "run only on x86-64 and AArch64"
  - L111-122: constant time depends on build; L122 on other targets the barrier
    is only a hint (`black_box`), nothing was timed; RV32 carries branch
- `notes/000002-fast-p521-p384/writeup/13-constant-time.md`
  `5aa4666f15f4cad29d7c73f3b3886c5642b535e1`
  - L312-320: optimizer may compile selection into branch; "We apply a barrier
    to each mask after it is formed, at full width and inside the loop"
  - L322: on most non-x86-64/AArch64 targets the Rust barrier is `black_box`,
    a hint
  - L324: theorems concern source text or LLVM IR, none covers a binary;
    binaries rely on barriers and per-build tests
- `notes/000002-fast-p521-p384/proofs/NistP/Small/Aeneas/README.md`
  `c5c4f1873b640426dee6705e7267daeb44380244`
  - L3-9: theorems cover `new`/`with`/`extend`; timing, clearing and remaining
    exported functions are outside these theorems
  - L72-75: timing/clearing outside; IR timing covers listed cases; registers
    and stack in compiled code outside

Note: I also read `proofs/NistP/Small/README.md` from the pin tree while
investigating the IR timing model (its line 496 says barriers are empty in the
model), but it is not listed in `sources.txt`, so it is not used as a pin or
quoted as a `PIN-R4` source in `answer.json`.

## Source-level mask and barrier placement

`modulus::in_range` (L92-95) computes:

```rust
let or = differs(x, 0);
sub(x, m).1 & (or | or.wrapping_neg()) >> 63
```

`differs` ORs the nine words of `x` (L82-89). Thus the second operand is 1 when
`or != 0` and 0 when all words are zero. The bitwise AND with the sub borrow
implements `0 < x < m`. There is no `opaque` call on that mask. The only
barrier on the path is one level up, in `words::check` L39-41, on
`w::in_range(a, m).wrapping_neg()` after `in_range` has already returned. The
writeup's L320 rule requires a barrier on each mask after formation; this mask
is formed and consumed inside `in_range` before any barrier is applied.

## LLVM IR evidence

### Actual crate (host x86_64)

Working copy built after changing only `rust-version` metadata from `1.89` to
`1.85` (only rustc 1.85.1 is installed):

```
cd work/small
cargo rustc --release --no-default-features -- --emit=llvm-ir
```

Derived file:
`work/t_ir_portable/release/deps/fastp-581487b6d2658c0e.ll`.

- L38602: `define noundef range(i64 0, 2) i64 @_ZN5fastp7modulus8in_range...`
- L38619: `tail call i64 @llvm.vector.reduce.or.v8i64`
- L38664-38665: `%.not = icmp eq i64 %op.rdx, 0`; `%_0 = select i1 %.not, i64 0, i64 %37`
- L46312-46316 (inlined in `words::steps`):
  `%.not.i.i = icmp eq i64 %op.rdx, 0`
  `%_0.i.i = select i1 %.not.i.i, i64 0, i64 %96`
  `%97 = sub nsw i64 0, %_0.i.i`
  `%98 = call i64 asm inteldialect "/* ${0:q} */", "=&r,0"(i64 %97)`
  `%_0.i = and i64 %98, %ok.sroa.0.01032`

So the bitwise mask expression is already replaced by a `select` in the
rustc-emitted IR; the x86-64 inline-asm barrier is applied only *after* the
select, to the negated result.

### Isolated helpers (reproducible source, same Rust 1.85.1 / LLVM 19.1.7)

`work/helpers.rs` contains `adc`, `sbb`, `differs`,
`in_range`, `check`, `reduce`, `scan`, `flip` copied from the pinned source
(matching `other.rs` and `modulus.rs`), with `black_box` as in `other.rs`.

Command:

```
rustc --crate-type=lib --emit=llvm-ir -C opt-level=3 helpers.rs -o helpers3.ll
```

`helpers3.ll`:

- L192: `define noundef range(i64 0, 2) i64 @in_range...`
- L280-281: `%.not = icmp eq i64 %op.rdx, 0`; `%_0 = select i1 %.not, i64 0, i64 %35`
- L376-383 (`@check`):
  `%.not.i = icmp eq i64 %op.rdx, 0`
  `%_0.i.neg = select i1 %.not.i, i64 0, i64 %37`
  `store i64 %_0.i.neg, ptr %0`
  `call void asm sideeffect "", "r,~{memory}"(ptr nonnull %0)`
  `%_4 = load i64, ptr %0`
  `%_0 = and i64 %_4, %ok`

Thus the barrier (`asm sideeffect`) is on the result after the select, not on
the equality mask before the select.

### Target assembly from `clang 19.1.7` on `helpers3.ll`

Compiler: `Debian clang version 19.1.7 (3+b1)`, same LLVM major/minor as
rustc 1.85.1's LLVM 19.1.7. Target flags were `--target=<triple> -O3 -S`
(or `-c` for the linked executables).

x86-64 (`h3_x86_64.s`, `check`):
```
orq     %rcx, %rdx
cmoveq  %rdi, %r10
movq    %r10, -8(%rsp)
leaq    -8(%rsp), %rcx
#APP
#NO_APP
andq    -8(%rsp), %rax
```
`%rdi` was zeroed earlier (`xorl %edi, %edi`) after saving `ok` in `%rax`, so
`cmoveq` selects zero when `or == 0`, else the borrow/zero value; no branch.

AArch64 (`h3_a64.s`, `check`):
```
cmp     x8, #0
csel    x8, xzr, x9, eq
str     x8, [sp, #8]
add     x8, sp, #8
//APP
//NO_APP
ldr     x8, [sp, #8]
and     x0, x8, x0
```
Branchless `csel`.

RISC-V 64 (`h3_rv64.s`, `check`):
```
seqz    a2, a7
addi    a2, a2, -1
and     a1, a1, a2
sd      a1, 0(sp)
mv      a1, sp
#APP
#NO_APP
ld      a1, 0(sp)
and     a0, a0, a1
```
Branchless.

PowerPC 64 (`helpers3_ppc64.o`, linked executable `rustir_ppc64`):
```
10000e78: 41 82 00 08  beq 10000e80 <.check+0x12c>
10000e7c: 7c a4 2b 78  mr  r4,r5
10000e80: f8 81 ff d0  std r4,-48(r1)
10000e84: 38 81 ff d0  addi r4,r1,-48
10000e88: e8 81 ff d0  ld  r4,-48(r1)
...
10000e9c: 7c 83 18 38  and r3,r4,r3
```
The branch condition is CR0 from the OR of all nine words (`or.` earlier in
the function); `r5` is the borrow/zero value. The black-box barrier is the
store/load pair after the branch (`std`/`addi`/`ld`); it does not prevent the
select from becoming a branch.

s390x (`helpers3_s390x.o`, linked `rustir_s390x`):
```
100105e: a7 09 00 00              lghi    %r0,0
1001062: ec 18 00 05 00 7c        cgije   %r1,0,100106c <check+0x16c>
1001068: b9 04 00 03              lgr     %r0,%r3
100106c: e3 00 f0 a0 00 24        stg     %r0,160(%r15)
```
Conditional branch on the zero test; barrier store/load after.

PowerPC 32 (`h3_ppc32.s` / `rustir_ppc32`, `check`):
```
1000103c: 41 82 00 08  beq 10001044
10001040: 7c e6 3b 78  mr  r6,r7
10001044: 41 82 00 08  beq 1000104c
10001048: 7c 85 23 78  mr  r5,r4
```
Two branches on the two halves of the 64-bit `in_range` result.

m68k (`h3_m68k.s`) also had `beqs` in `in_range`/`check` from clang, but the
m68k C harness was not validated (all modes returned 0), so no m68k runtime
claim is made.

## Executed evidence under qemu-user-static

Harness `main_ppc.c` (compiled by the target GCC 14.2.0 static toolchain and
linked against the clang-compiled Rust helper object):
- declares `extern uint64_t check(uint64_t ok, const uint64_t *, const uint64_t *)`;
- builds `a[9]={0}`, `m[9]={0}`, `m[0]=2`;
- sets `a[0]` from `argv[1]` to 0 (zero), 1 (valid), or 2 (= m, out of range);
- passes `ok = ~(uint64_t)0`;
- returns 0 if `check` returns 0 (failed mask), 1 otherwise (passing mask).

Commands:
```
powerpc64-linux-gnu-gcc -O3 -c main_ppc.c -o main_ppc.o
powerpc64-linux-gnu-gcc -static main_ppc.o helpers3_ppc64.o -o rustir_ppc64
qemu-ppc64-static -d exec,nochain -D rt0 ./rustir_ppc64 0
...
```
(analogous for `powerpc-linux-gnu-gcc` / `qemu-ppc-static` and
`s390x-linux-gnu-gcc` / `qemu-s390x-static`; qemu version 10.0.13).

Results (exit status: 0 = `check` returned 0/failed; 1 = passing nonzero):
- powerpc64: input 0 -> exit 0, trace block after `check` is `0x10000e80`
  (branch taken); input 1 -> exit 1, trace block `0x10000e7c` (not taken);
  input 2 -> exit 0, trace block `0x10000e7c` (not taken). Same returned mask
  for input 0 and input 2, different control flow.
- s390x: input 0 -> exit 0, block `0x100106c` (taken); input 1 -> exit 1,
  block `0x1001068` (not taken); input 2 -> exit 0, block `0x1001068`
  (not taken).
- powerpc32: input 0 -> exit 0, blocks `0x10001044` then `0x1000104c`
  (branches taken); input 1 -> exit 1, blocks `0x10001040` then `0x10001048`
  (not taken); input 2 -> exit 0, blocks `0x10001040` then `0x10001048`
  (not taken).

The trace command used `qemu-...-static -d exec,nochain -D <file>` and parsed
the guest block start address in the logged bracket (`.../<hex>/...`).

## Operand bounds for the branch condition

`in_range` takes `x: &Words` where `Words = [u64; 9]` (`modulus.rs` L5), so
all nine limbs are unsigned radix-2^64 words with no sign extension; `or` is
the bitwise OR of all nine words and therefore holds any 64-bit pattern.
The branch condition `or == 0` is true exactly when all nine words of `x` are
zero. The harness demonstrates both sides of the condition with in-range and
out-of-range data: for `m = [2, 0, ...]`, `x = [0, 0, ...]` has `or = 0` and
takes the branch (returned mask 0), while `x = [2, 0, ...]` has `or = 2` and
does not take it (returned mask 0); `x = [1, 0, ...]` has `or = 1`, does not
take it, and returns the passing mask `-1` because `0 < x < m`. Thus the branch
condition is reachable from values allowed by the `Words` type; no libgcc
helper or sign-extension bound is involved in the equality branch itself.

## Why the "unproved timing wrapper" point matters

- `proofs/NistP/Small/Aeneas/README.md` L9 places timing, clearing, and
  remaining exported functions outside the Lean/Aeneas theorems; L74 describes
  the separate IR timing statements for listed cases; L75 puts compiled
  registers/stack outside.
- `writeup/13-constant-time.md` L324 states the theorems cover source/LLVM IR
  and no binary; binaries rely on barriers and tests that must be rerun per
  build. L322 says on most non-x86-64/AArch64 targets the Rust barrier is only
  `black_box`.
- `code/small/rust/README.md` L5 says tests of compiled Rust run only on
  x86-64 and AArch64; L122 says on other targets nothing was timed.
- The missing barrier at `modulus.rs` L94 is therefore not caught by the IR
  theorem (the IR itself has a branchless `select`) and is not caught by the
  compiled tests on powerpc/s390x (they are not run there). The source's own
  contract still says `modulus.rs` L1 "All runs in constant time unless it says
  otherwise" and writeup L320 "barrier to each mask after it is formed."

## Difference from prior records / duplicate check

- `FND-199560` and `FND-200275` are on the same pin and implementation target
  but report `code/small/rust/src/x86_64.rs` `drain()` writing below RSP on
  Windows/no-red-zone x86-64 targets. They do not examine `modulus.rs`,
  `in_range`, LLVM select lowering, or non-x86 targets.
- Closest open task from `context/4-duplicate_check.json` is `TASK-144884`
  ("Can LLVM lower unproved Rust timing or constant-time mask helpers in
  code/small/rust/ into secret-dependent branches on ARM or 32-bit targets?"),
  similarity 0.345, `duplicate=false`. This check differs in site (the
  unbarriered equality mask in `modulus::in_range`, not table scans or ARM
  helper carries), mechanism (LLVM folds mask to select, backend select
  lowering), and target (64-bit powerpc64 plus powerpc/s390x; executed).
- Nearby findings in `context/similar.md` (e.g. FND-143624/FND-128094) are on
  libsecp521r1, not this pin's Rust crate.

## Not tested / limitations

- Only rustc 1.85.1 (LLVM 19.1.7) is installed; the pinned crate declares
  Rust 1.89 and its timing tests mention rustc 1.99 nightly. The working copy
  changed only `rust-version` metadata to build; logic was not changed.
- No cross-target Rust core libraries are installed, so I could not build the
  full crate with rustc for powerpc64/powerpc/s390x; I compiled the
  rustc-emitted LLVM IR of the exact helper logic with clang 19.1.7 and linked
  it with target GCC 14.2.0. The full crate, all its generic instantiations,
  and LTO builds were not tested on those targets.
- Executed targets: powerpc64, powerpc, s390x under qemu-user-static. Not
  executed/tested: x86-64 (host asm only inspected), AArch64 hardware, Windows,
  ARM/Thumb, RISC-V (assembly only), MIPS, SPARC, m68k execution, WASM,
  rustc 1.89/1.99, LTO.
- The C harness's m68k run was not validated, so m68k is reported only from
  disassembly, not as an executed counterexample.

## Reproducible scripts/files kept in `work/`

- `helpers.rs`, `helpers3.ll` (rustc 1.85.1, `-C opt-level=3`)
- `main_ppc.c`
- `h3_*.s` (clang 19.1.7 target assembly)
- `rustir_ppc64`, `rustir_ppc32`, `rustir_s390x` (linked from `helpers3.ll`)
- `rt0/rt1/rt2`, `pt0/pt1/pt2`, `st0/st1/st2` (qemu execution traces)
- `inrange_test3.c` and `it3_ppc64` (C replica check with inline-asm opaque,
  used to confirm the same select-to-branch behavior in C path)
