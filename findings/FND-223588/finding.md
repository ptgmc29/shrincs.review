---
id: FND-223588
type: finding
title: hppa64 9x58 field squaring branches in libgcc __multi3 at magnitude 7-8
summary: Native 9x58 p521_fe_mul_inner is branchless and its products never meet the helper carry condition, but on hppa64-linux-gnu-gcc-14 p521_fe_sqr_inner lowers 45 products to __multi3, whose 0x70 carry branch is met by magnitude-7/8 inputs (16/45 at the in-tree magnitude-8 test vector).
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
task: TASK-107936
lease: LSE-260090
finding_type: impl-bug
claim: At commit 5576d1da62415864b2046e0e208ad63f89d95258, native 9x58 p521_fe_mul_inner is branchless on every tested 64-bit target, but hppa64-linux-gnu-gcc-14 (-O1..-Os) lowers all 45 products of p521_fe_sqr_inner to libgcc __multi3 whose 0x70 carry branch is met by accepted magnitude-7/8 inputs (16/45 for the in-tree magnitude-8 b8 test), so p521_fe_sqr_inner is not strictly branchless/constant-time on hppa64.
targets:
- IMP-ext-libsecp521r1
- COD-ext-libsecp521r1-field-safegcd
claimed_severity: low
severity_argument: On hppa64-linux-gnu-gcc-14 (-O1..-Os) the compiled 9x58 square executes a libgcc __multi3 carry branch whose path depends on limb values for accepted magnitude-7/8 inputs, including the in-tree magnitude-8 test vector (16/45 fallthroughs, 29 taken vs 45 taken for normalized inputs). In-scope group/ecmult callers examined keep squaring operands at magnitude <=6, so no secret-dependent signing trace is demonstrated; the consequence is a broken constant-time function contract on PA-RISC for permitted inputs, and any hppa64 caller passing magnitude 7/8 would expose a data-dependent branch trace.
assumptions:
- The target is 64-bit PA-RISC 2.0 with default Debian hppa64-linux-gnu-gcc 14.2.0-19, no special CPU flags; __SIZEOF_INT128__ is defined, so src/util.h:326-329 selects SECP256K1_WIDEMUL_INT128 and SECP256K1_INT128_NATIVE.
- 'The helper branch condition is read from Debian libgcc.a _muldi3.o <__multi3> offsets 0x68-0x78: add,l ret0,r19,r31; add,l r20,r31,r20; cmpb,*>>= r20,r19,7c; delay depdi,z,* 1,31,4,ret0 (2^32); add,l r21,ret0,r21. The fallthrough at 0x78 executes iff a1*b0 + a0*b1 + ((a0*b0)>>32) >= 2^64; branch taken iff < 2^64.'
- Contractual magnitude 8 limbs are <= 16*M (top <= 16*MTOP) per p521_fe_sqr at field_impl.h:270-277 and p521_fe_get_bounds at field_9x58_impl.h:35-41, so q_i = a_i << 2 is at most 2^64-64 and does not wrap.
- qemu-hppa 10.0.13 is a 32-bit only user-mode binary (it rejects ELF64 and has no hppa64-cpu model), so hppa64 execution is unavailable; branch counts are exact deterministic simulation of the disassembled helper condition applied to the exact generated C row terms, the same method accepted for hppa64 in FND-170908.
evidence: 'Pinned files/blobs at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258: p521/README.md blob 7a31248104e815790ffd60f8a6753c8530e94a42 lines 65-71; p521/src/curves/secp521r1_field_mul.h blob 4a66ff6175dba981248e69ecb83a2524588b5e70 lines 85-88 (magnitude-8 invariant), 89-121 (native mul, 81 products), 123-155 (native sqr, 45 products; q_i=a_i<<2 at L130-131); p521/tools/gen_curve.py blob 6e467acfad26909f08b2526063b4dc77e17cf932 lines 215-283 (emitter; line range 241-283 spans the mul tail and square emitter; generated file header is not gen_curve.py); p521/src/field_impl.h blob 9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46 lines 37-55 and 269-277 (sqr/sqrt magnitude<=8); p521/src/field_9x58_impl.h blob 9add48b40288726187fb58d64249f0a3587b246b lines 35-41 (get_bounds m=8 -> 16*M), 332 (impl_sqr calls inner); p521/src/tests.c blob d6e5dcc2728174aebed50d5a26c335980b8f4d4a lines 135-146 (b8=get_bounds(8), p521_fe_mul and p521_fe_sqr(&prod,&b8)); p521/src/group.h blob
  ea63f532c92c0a352832d950a1f1f738dd79a781 lines 34-38 (coordinate magnitude max 1-4); src/util.h blob 3a8797debe09271ebc3a9519e16d6a8fba2d48c3 lines 315-344 (default INT128_NATIVE selection). Compiler: hppa64-linux-gnu-gcc (GCC) 14.2.0 (gcc-14-hppa64-linux-gnu 14.2.0-19, binutils-hppa64 2.44-3). Commands: `hppa64-linux-gnu-gcc -O{1,2,3,s} -c harness.c -o hppa_O*.o` where harness.c includes secp521r1_field_mul.h with SECP256K1_INT128_NATIVE and wraps p521_fe_mul_inner/p521_fe_sqr_inner; `hppa64-linux-gnu-readelf -r hppa_O*.o | grep -c __multi3` gives 126 at every level (81 in wrap_mul, 45 in wrap_sqr, all R_PARISC_PCREL22F __multi3); static branch/cmov/call classification of wrap bodies shows br=0 internal, only the 45/81 call instructions. Full unmodified `hppa64-linux-gnu-gcc -O2 -I p521/src -I p521/include -I src -I . -c p521/src/secp521r1.c` succeeds and has 158 __multi3 relocations; local symbol p521_fe_sqr_inner contains 45 __multi3 calls. Debian libgcc: /usr/lib/gcc/hppa64-linux-gnu/14/libgcc.a
  _muldi3.o <__multi3> has exactly one conditional branch: 0x70 `cmpb,*>>= r20,r19,7c <__multi3+0x7c>`, delay 0x74 `depdi,z,* 1,31,4,ret0` (=2^32), fallthrough 0x78 `add,l r21,ret0,r21`; surrounding 0x68 `add,l ret0,r19,r31`, 0x6c `add,l r20,r31,r20`; return `bve (rp)` only. Exact simulation probe/sim_sqr_hppa64.py (parses all 45 sqr terms and 81 mul terms from pinned header; checks output mod p == A^2 mod p): q_i values at m=8 include 2^64-64; b8=16*M limbs has 16/45 carry fallthroughs (products 2,3,4,5,7,8,9,13,14,15,18,19,24,25,29,35, all q_i*a_j), i.e. cmpb taken 29/45 vs 45/45 for normalized; max-bound m=7 has 9/45 fallthroughs; max-bound m=1..6 and uniform random normalized/m1..m7 have 0/100 fallthroughs; uniform random m8 has min0 max1 mean0.05, 6/100 distinct traces (seed1 0 hits vs seed21 1 hit, taken 45 vs 44). b8 mul has 0/81 fallthroughs. Static controls for native 9x58 bodies: gcc 14.2.0 -O2 on x86_64, aarch64, alpha, mips64el, powerpc64, powerpc64le, riscv64, s390x has 0 __multi3
  refs and 0 branches/cmov in the bodies; clang 19 -O2 on x86_64, aarch64, mips64el, powerpc64, powerpc64le, riscv64, s390x likewise (0 __multi3); clang sparc64 -O2 emits 126 __multi3 call relocations (helper not linked/tested); gcc sparc64 -O2 emits 81/45 __multi3 calls but its libgcc _muldi3.o <__multi3> has 0 conditional branches (uses mulx and one register movcc at 0x48), so branchless. QEMU: static run_harness binaries for aarch64, mips64el, powerpc64le, riscv64, s390x, sparc64, x86_64 produced identical function outputs across seeds and normalized guest-PC+symbol exec traces identical for two seeds; sparc64 trace entered __multi3 126 times with the same sequence. hppa64 was not executed: `qemu-hppa -cpu hppa64-cpu ./hppa_test` reports unable to find CPU model / ELF64 invalid; no qemu-hppa64 binary exists. Not tested: hppa64 physical hardware, clang hppa64 (target unsupported), alpha runtime (cross sysroot lacks libc headers; object compiled with 0 helpers/branches).'
finder_confidence: 0.9
prior_art: FND-151362 (required prior record) covers RV64I libgcc __multi3/__muldi3 sign- and bit-serial branches on 9x58 products, a different target and helper branch shape; FND-170908 reports hppa64 PMODINV64/scalar_mul __multi3 carry branches but used p521_fe_mul only as its negative control and pinned field_mul L89-121, leaving p521_fe_sqr unexamined; GRV-115274 and GRV-114510 (required prior records) check magnitude-8 accumulator headroom and r[1] bounds numerically without compiling any target. This check differs by showing the hppa64 square's q_i=a_i<<2 wrapped terms meet __multi3+0x70 at magnitude 7-8 (16/45 on the in-tree b8 value) while the 81 products of p521_fe_mul_inner never meet it even at magnitude 8, and by covering 10 64-bit targets plus sparc64's branchless libgcc helper. FND-212006 concerns another repository's p521.c and does not report this libsecp521r1 square bound.
follow_ups:
- title: Can an in-scope group path pass magnitude 7 or 8 to field squaring on hppa64?
  question: In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, do any consensus-critical group or ecmult callers of p521_fe_sqr or p521_fe_sqrt (p521/src/field_impl.h:37-55,269-277; p521/src/group_impl.h:278-294) pass a field element of magnitude 7 or 8 on hppa64, or do all in-scope callers stay at magnitude 6 or below?
  why: The reported hppa64 carry branch is reachable at magnitude 7-8; proving whether secret signing or verification paths ever reach that bound decides whether the severity is low or medium.
  targets:
  - IMP-ext-libsecp521r1
  - COD-ext-libsecp521r1-field-safegcd
  severity_guess: low
  suggested_kind: lead-research
- title: Would forcing the 32-bit 21x25 field backend remove the hppa64 helper branch?
  question: In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, when compiling for hppa64-linux-gnu-gcc-14 with USE_FORCE_WIDEMUL_INT64 (src/util.h:323-325), do the 21x25 kernels in p521/src/curves/secp521r1_field_mul.h:5-83 compile to branchless code at their magnitude-32 bound, or do they also call branching libgcc helpers?
  why: If the 32-bit backend is branchless on hppa64 it is a simple build-time mitigation for the square helper branch; if not, a replacement 64x64-to-128 helper is required.
  targets:
  - IMP-ext-libsecp521r1
  - COD-ext-libsecp521r1-field-safegcd
  severity_guess: low
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/README.md
  blob: 7a31248104e815790ffd60f8a6753c8530e94a42
  lines: 65-71
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L65-L71
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/curves/secp521r1_field_mul.h
  blob: 4a66ff6175dba981248e69ecb83a2524588b5e70
  lines: 85-155
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L85-L155
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/field_impl.h
  blob: 9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46
  lines: 269-277
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L269-L277
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/tests.c
  blob: d6e5dcc2728174aebed50d5a26c335980b8f4d4a
  lines: 135-146
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L135-L146
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/field_9x58_impl.h
  blob: 9add48b40288726187fb58d64249f0a3587b246b
  lines: 35-41
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L35-L41
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/src/group.h
  blob: ea63f532c92c0a352832d950a1f1f738dd79a781
  lines: 34-38
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group.h#L34-L38
- pin: PIN-EXT-ext-libsecp521r1
  path: p521/tools/gen_curve.py
  blob: 6e467acfad26909f08b2526063b4dc77e17cf932
  lines: 215-283
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/tools/gen_curve.py#L215-L283
- pin: PIN-EXT-ext-libsecp521r1
  path: src/util.h
  blob: 3a8797debe09271ebc3a9519e16d6a8fba2d48c3
  lines: 315-344
  permalink: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L315-L344
links:
- type: about
  target: IMP-ext-libsecp521r1
- type: cites
  target: FND-151362
- type: cites
  target: FND-170908
- type: cites
  target: GRV-115274
- type: cites
  target: GRV-114510
- type: cites
  target: FND-212006
---

# hppa64 9x58 field squaring branches in libgcc __multi3 at magnitude 7-8

## What the text says

The security highlights promise constant-time secret paths for the 9x58 field arithmetic (p521/README.md, lines 65-71). The generated 9x58 square accepts field elements up to magnitude 8 (p521/src/field_impl.h, lines 269-277; p521/src/curves/secp521r1_field_mul.h, lines 85-155), and the in-tree field test supplies exactly that bound (p521/src/tests.c, lines 135-146).

## The issue

This concerns one implementation, not the scheme. On 64-bit PA-RISC, GCC 14.2.0 at -O1 through -Os lowers every 128-bit product of the 9x58 square to libgcc __multi3. The helper's carry branch at offset 0x70 compares a 64-bit cross-term sum and takes the fallthrough path only when that sum reaches 2^64. In the square, wrapped terms multiply q_i = a_i << 2 by a_j; at magnitude 7 or 8 these operands can satisfy the condition. The magnitude-8 test value meets it in 16 of 45 products.

## Does it matter

A 64-bit PA-RISC build that squares a field element of magnitude 7 or 8, which the function's own bound permits and the in-tree test exercises, executes an input-dependent branch in the multiply helper. The in-scope group paths I checked keep operands at magnitude 6 or below, so I did not demonstrate a secret-dependent trace during signing; the consequence is a broken constant-time contract for accepted inputs.

## What would fix it

Use a branchless widening multiply or a fixed 32-bit-split carry helper for 9x58 squaring on 64-bit PA-RISC, or force a backend whose multiply is branchless at magnitude 8, and reject branch-bearing helper calls in field kernels with a disassembly check.

## Words I introduce

carry branch; cross-term sum; fallthrough path.

# LSE-260090 — TASK-107936 working notes

Question: Are native `p521_fe_mul_inner` and `p521_fe_sqr_inner` strictly branchless and constant-time? (241-283)?

Pinned baseline: `PIN-EXT-ext-libsecp521r1`, commit `5576d1da62415864b2046e0e208ad63f89d95258`.

All paths below are relative to `PIN-EXT-ext-libsecp521r1 `; blob SHAs were computed with `git hash-object` at that commit. No writes were made in `/data/repo`.

## 1. What the source says and what “241-283” is

- `p521/src/curves/secp521r1_field_mul.h` (blob `4a66ff6175dba981248e69ecb83a2524588b5e70`):
  - L85-88: invariant: contractual max input magnitude 8; limbs ≤ `16*M`, top ≤ `16*MTOP`; worst mul/sqr accumulator rows reach `15*2^124 = 93.75%` of `2^128`.
  - L88-121: native (`SECP256K1_INT128_NATIVE`) `p521_fe_mul_inner`, 81 products, `d_i = a_i << 1`.
  - L123-155: native `p521_fe_sqr_inner`, 45 products; L130-131 defines `q1..q7 = a1..a7 << 2`; L128-129 defines `d0..d3,d5..d8 = a_i << 1`.
- `p521/tools/gen_curve.py` (blob `6e467acfad26909f08b2526063b4dc77e17cf932`): `emit_mul64()` starts L215; native mul emitter L234-251; native sqr emitter L253-283. Lines 241-283 of the generator are therefore the wrapped-term tail of the mul emitter plus the whole square emitter; the generated C lives in the header above, not at those line numbers in the header. The generated header itself says `/* Generated by p521/tools/gen_curve.py. Do not edit. */` at L1.
- `p521/src/field_impl.h` (blob `9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46`): L269-277 `p521_fe_sqr` requires `P521_FE_VERIFY_MAGNITUDE(a, 8)` (L272), so magnitude 8 is inside the function's own contract. L37-55 `p521_fe_sqrt` also requires magnitude ≤8 at L47 and calls `p521_fe_sqr` at L49.
- `p521/src/field_9x58_impl.h` (blob `9add48b40288726187fb58d64249f0a3587b246b`): L35-41 `p521_fe_impl_get_bounds(r,m)` sets `r->n[i] = P521_FE_M * (2*m)` and `r->n[8] = P521_FE_TOPM * (2*m)`; at m=8 this is `16*M` / `16*MTOP`. L332 `p521_fe_impl_sqr` calls `p521_fe_sqr_inner`.
- `p521/src/tests.c` (blob `d6e5dcc2728174aebed50d5a26c335980b8f4d4a`): L135-146 stress test creates `b8 = get_bounds(8)`, `b8b = get_bounds(8)`, calls `p521_fe_mul(&prod,&b8,&b8b)` (L140) and `p521_fe_sqr(&prod,&b8)` (L145). Thus the exact magnitude-8 cap vector is an in-tree test input to the square.
- `p521/src/group.h` (blob `ea63f532c92c0a352832d950a1f1f738dd79a781`): L34-38 coordinate magnitude maxima: GE X 4, GE Y 3, GEJ X 4, GEJ Y 4, GEJ Z 1. In-tree group squaring operands therefore stay at magnitude ≤6 (e.g. `group_impl.h` double: `t1 = y + z` magnitude ≤5 at L483-485; `curve_rhs` comment says rhs magnitude ≤6 at L278-287 and passes rhs to `p521_fe_sqrt` at L294).
- `p521/README.md` (blob `7a31248104e815790ffd60f8a6753c8530e94a42`): L65-71 claims constant-time secret paths for 9x58/21x25 fields, modinv, scalar arithmetic, group addition, comb and ecmult_const.
- `src/util.h` (blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`): L326-329 selects `SECP256K1_WIDEMUL_INT128` + `SECP256K1_INT128_NATIVE` when `__SIZEOF_INT128__` is defined; hppa64 GCC defines it (`__SIZEOF_INT128__` = 16), so the native 9x58 path is the default build, not an opt-in.

## 2. Target compilation matrix (GCC 14.2.0 / Clang 19, `-O2`)

Harness `probe/harness.c` includes the pinned header directly with `#define SECP256K1_INT128_NATIVE 1` and `typedef unsigned __int128 secp256k1_uint128`, and wraps both inners in `noinline` functions `wrap_mul`/`wrap_sqr`. Static classification (`ns_*.dis`, `summarize2.py`) counted conditional branches, calls, cmov-like instructions and multiplies in the wrapped native bodies.

- GCC 14.2.0 `-O2` for x86_64, aarch64, alpha, mips64el, powerpc64, powerpc64le, riscv64, s390x: `br=0 call=0 cmov=0`; no `__multi3` relocations (checked with `readelf -r`).
- Clang 19 `-O2` for x86_64, aarch64, mips64el, powerpc64, powerpc64le, riscv64, s390x: same, no branches/cmov/calls inside the bodies and 0 `__multi3` relocations. Clang 19 `-O2` for sparc64 does emit 126 `__multi3` call relocations (81/45) despite no `mulx` instruction count in the wrapper; its runtime helper (compiler-rt or libgcc) was not linked/executed here, whereas the gcc sparc64 libgcc helper was disassembled and is branchless (below).
- GCC 14.2.0 `-O2` for **sparc64**: `wrap_mul` 81 `b,l` calls and `wrap_sqr` 45 `b,l` calls, all `R_SPARC_WPLT30 __multi3` (126 total relocations). Disassembly of `/usr/lib/gcc-cross/sparc64-linux-gnu/14/libgcc.a` `_muldi3.o` shows `<__multi3>` contains **zero conditional branches**: it uses `mulx` and a single register `movcc %xcc,%g0,%g3` at 0x48 (conditional move, not a branch), then straight-line `add`/`srlx`/`sllx`, returning at 0x68 `return %i7+8`. So sparc64's 9x58 square is branchless even though every product calls libgcc. This also answers the open sparc64 question in FND-151362's first follow-up (not filed here).
- GCC 14.2.0 **hppa64** (`hppa64-linux-gnu-gcc (GCC) 14.2.0`, Debian package `gcc-14-hppa64-linux-gnu 14.2.0-19`, binutils 2.44-3): every 128-bit product is a call to libgcc `__multi3`.
  - `hppa64-linux-gnu-gcc -O{1,2,3,s} -c harness.c -o hppa_O*.o` for all four levels gives **126 `R_PARISC_PCREL22F __multi3` relocations** each: 81 inside `<wrap_mul>`, 45 inside `<wrap_sqr>`. There are no other branches inside the wrappers; the only branches are the `b,l` call instructions to `__multi3`.
  - Full unmodified source compile: `hppa64-linux-gnu-gcc -O2 -I p521/src -I p521/include -I src -I . -c p521/src/secp521r1.c -o hppa_full.o` succeeds; `readelf -r` shows 158 `__multi3` relocations in total, and the local symbol `p521_fe_sqr_inner` (`nm -S`: size 0xad0 at 0x1b80) contains 45 `__multi3` call relocations.
  - `hppa64-linux-gnu-gcc -Q --help=target` default is `-march=2.0` (hardware FP `xmpyu` exists, but the full 128-bit multiply still goes through libgcc).

## 3. hppa64 `__multi3` branch and operand bound

Debian `/usr/lib/gcc/hppa64-linux-gnu/14/libgcc.a` contains `_muldi3.o` defining `<__multi3>` at 0x0. Disassembly (raw instructions, no raw bytes):

```asm
  54: extrd,u,* ret1,31,32,r20      ; r20 = high32(a0*b0)
  68: add,l     ret0,r19,r31        ; r31 = p2 + p1 (mod 2^64)
  6c: add,l     r20,r31,r20         ; r20 = p0_hi + p1 + p2 (mod 2^64)
  70: cmpb,*>>= r20,r19,7c          ; ONLY conditional branch in __multi3
  74: depdi,z,* 1,31,4,ret0         ; delay slot: ret0 = 1<<32 (verified with hppa_const.c)
  78: add,l     r21,ret0,r21        ; fallthrough only when bit-64 carry occurred
  7c: ...
 148: bve (rp)
```

Operand mapping at 0x2c-0x54: `p0=a0*b0`, `p1=a1*b0`, `p2=a0*b1`, `p3=a1*b1`, where `a0/a1` and `b0/b1` are the low/high 32-bit halves of the low 64 bits of the two 128-bit arguments (the high 64-bit words of each argument are zero for the `(uint64_t)q_i * a_j` calls, so their contributions vanish). The instruction at 0x70 compares `r20` (value `p0_hi+p1+p2 mod 2^64`) with `r19=p1`; because `p2+p0_hi < 2^64` (each 32-bit-half product is at most `(2^32-1)^2`, and `p0_hi < 2^32`, so their sum is `< 2^64 - 2^32`), `r20 >= p1` iff the 64-bit sum `p0_hi+p1+p2 < 2^64`. Hence:

- `cmpb` **taken** (0x78 skipped) iff `a1*b0 + a0*b1 + ((a0*b0)>>32) < 2^64`.
- **fallthrough** at 0x78 (adds `2^32` to `p3`) iff the sum is `>= 2^64`.

I verified the PA-RISC compare mnemonics with `hppa64-linux-gnu-gcc -O2 -S` on tiny functions (`hppa_cmp.c`): `ge(a,b)` compiles to `cmpb,*<<= %r25,%r26` with args in r26/r25, and `(a+b)<a` compiles to `add,l %r26,%r25,%r25; cmpb,*>> %r26,%r25`; thus `cmpb,*>>= r20,r19` is unsigned `r20 >= r19` (taken), exactly as FND-170908 stated.

### Operand bound for `p521_fe_sqr_inner`

For a field element of magnitude `m`, `field_9x58_impl.h:35-41` gives `a_i <= 2*m*M`, `a_8 <= 2*m*MTOP`, with `M = 2^58-1`, `MTOP=2^57-1`. In `p521_fe_sqr_inner` (header L130-131, L134-150):

- diagonal non-wrapped and doubled terms use `a_i*a_i` or `d_i*a_j` with `d_i=2*a_i` (≤62 bits at m=8);
- wrapped off-diagonal terms use `q_i*a_j` with `q_i=a_i<<2`, `i=1..7`. At m=8, `q_i <= 4*16*M = 2^64-64`, so `q` is a full 64-bit value (high32 can be up to 0xFFFFFFFF); at m=7, `q_i <= 56*M = 7*2^61-56`.
- In contrast `p521_fe_mul_inner` only has `a_i*b_j` and `d_i*b_j` with `d_i <= 2*16*M = 2^63-32`; its 81 products never satisfy the 2^64 condition (confirmed at the exact magnitude-8 cap: 0/81 fallthroughs, agreeing with FND-170908/REV-027676's negative control).

Exact Python model `probe/sim_sqr_hppa64.py` parses the 45 square terms from header L134-150 and the 81 mul terms from L100-116, checks the generated row arithmetic modulo `p`, and applies the exact carry condition above. Output (`sim_sqr_hppa64.out`):

```
terms=45
b8 (tests.c:138-145) carry hits=16/45 trace=011110111000111001100001100010000010000000000
b8 carry product indices (1-based): [2, 3, 4, 5, 7, 8, 9, 13, 14, 15, 18, 19, 24, 25, 29, 35]
   [('q1','a8'),('q2','a7'),('q3','a6'),('q4','a5'),('q2','a8'),('q3','a7'),('q4','a6'),
    ('q3','a8'),('q4','a7'),('q5','a6'),('q4','a8'),('q5','a7'),('q5','a8'),('q6','a7'),
    ('q6','a8'),('q7','a8')]
max-bound mag1..mag6 sqr hits=0/45
max-bound mag7 sqr hits=9/45
max-bound mag8 sqr hits=16/45
b8 mul (same caps) carry hits=0/81
norm/mag1..mag7 uniform random: 0/100 hits, 1 distinct trace
mag8 uniform random: min=0 max=1 mean=0.05, 6/100 distinct traces
secret seed=1 hits=0 (cmpb taken 45/45); secret seed=21 hits=1 (cmpb taken 44/45)
```

The magnitude-8 cap `b8` is `[16*M]*8 + [16*MTOP]`, exactly what `p521_fe_get_bounds(&b8,8)` produces and what `tests.c:145` squares. So at the contractual maximum 16 of 45 products take the `0x70` branch fallthrough (and 29 are taken), whereas every normalized/normal-magnitude square has all 45 taken and never reaches 0x78. At magnitude 7 the exact cap vector also produces 9/45 fallthroughs; for random uniform limbs at magnitude 7/8 the condition is rare because the high and low 32-bit halves must both be near their maxima, but it is definitely met (not merely a theoretical bound).

For the “two different secrets” requirement: I could not execute hppa64 under qemu-user, so the counts above come from the exact deterministic model of the disassembled helper condition on exact C row terms (the method accepted for hppa64 in FND-170908). Two concrete magnitude-8 inputs show a counted difference: seed=1 limbs `[0x246dd6122265b1f5, 0x33584f8cd8f16adf, 0x409f134c386bbc4, 0x78bfae2414c343c, 0x30b39bd17ed4d57b, 0x1e3944187311d8a3, 0x184b9da5a6cecc1b, 0xd6fe64bc9e9c616, 0xf9c859018072e8c]` gives 0 fallthroughs (45/45 taken); seed=21 limbs `[0x1ac068702a3a2107, 0x1ac1013cb09490b8, 0x12001d65a28f5b37, 0x35f846c67aa6540d, 0x3f5797b8374cb756, 0x1e609edecaea0518, 0x3da550aececf8a17, 0xbbfcbc48330550f, 0x10e1acf2814d31e8]` gives 1 fallthrough (44/45 taken). The exact cap vector gives 16 fallthroughs (29/45 taken).

### Why hppa64 was not run under qemu

`qemu-user-static` 10.0.13 provides `/usr/bin/qemu-hppa` (32-bit user mode). `qemu-hppa -cpu help` lists `hppa-cpu` and `hppa64-cpu`, but `qemu-hppa -cpu hppa64-cpu ./hppa_test` reports `unable to find CPU model 'hppa64-cpu'`, and plain `qemu-hppa ./hppa_test` reports `Invalid ELF image for this architecture` (the binary is ELF64 PA-RISC 2.0; `readelf -h` shows Class ELF64, Flags PA-RISC 2.0). No `qemu-hppa64` binary is installed and no qemu-system-hppa is installed. Thus hppa64 execution was impossible in this environment.

### QEMU runs on other 64-bit targets

`run_harness.c` compiled `-static -O2` for aarch64, mips64el, powerpc64le, riscv64, s390x, sparc64 and x86_64; each binary was run under the matching `qemu-*-static` with two different seeds. All produced identical output (md5 `df05243fa4bed5e1ad1a50f5ee14b9fc`) and Python check `toint(r) mod p == A*B mod p`, `toint(q) mod p == A*A mod p` true. `normtrace.py` normalized the `-d exec,nochain` log to guest PC+symbol and compared the two seeds: identical sequences for each target (e.g. sparc64 len 13820, same_seq True; x86_64 len 35928, same_seq True; s390x len 30936, same_seq True). In sparc64 the trace entered `__multi3` 126 times (81 mul + 45 sqr) with exactly identical sequences across the two seeds, consistent with its branchless `mulx`/`movcc` helper. alpha could not be linked/run: the cross sysroot lacks usable C library headers, so the link step fails before any pinned source is involved; its wrapper object compiled with 0 branches/calls.

## 4. Relation to prior records / non-duplication

- FND-151362 (required prior): RV64I/RV64IC libgcc `__multi3` / `__muldi3` bit-serial/sign branches on 9x58 products and modinv64; different target and helper branch shape, not PA-RISC's `cmpb,*>>=` carry branch. Its first follow-up explicitly left SPARC64 `__multi3` open; we checked sparc64 and found it branchless.
- FND-170908: hppa64 `__multi3` carry branch in `p521_modinv64_update_fg_62`/`update_de_62` and `p521_scalar_mul`; its negative control was **p521_fe_mul only** (pins field_mul L89-121, 81 products, 0 hits). It did not analyze `p521_fe_sqr_inner` (L123-155, 45 products with `q_i=a_i<<2`), which is the next defect along in the same helper. Its follow-ups asked about SPARC64/MIPS64 `__multi3` and hppa64 128-bit carry adds in `int128_native_impl.h`, not the square's magnitude-7/8 reachability.
- GRV-115274 / GRV-114510 (required prior): numerical accumulator headroom and r[1] bounds at magnitude 8; explicitly "not checked: compiled code". Our result extends from the abstract integer row bound to the compiled hppa64 helper branch.
- FND-212006 mentions libsecp521r1's `p521.c` in passing while auditing another repository (anthropics/crypto-notes) and explicitly did not run or simulate; not a duplicate or a finding on this pin.

## 5. Severity and scope limits

The branch is only met for magnitude 7/8 near-cap limbs. In-scope in-tree group/ecmult squaring inputs are bounded by `P521_GE/GEJ` coordinate magnitudes ≤4 plus one addition, i.e. ≤5-6 (`group.h:34-38`, `group_impl.h:483-485`, `group_impl.h:278-294`), and `p521_curve_rhs` is ≤6; random magnitude-6 inputs had 0 hits. No secret-dependent signing trace is demonstrated. However `p521_fe_sqr` itself asserts magnitude ≤8 (`field_impl.h:272`), `p521_fe_sqrt` accepts ≤8 (`field_impl.h:47`), and the in-tree magnitude-8 test `tests.c:145` actually hits 16/45 helper fallthroughs on hppa64. This is therefore a real constant-time contract defect on a permitted target/input domain, but low severity absent a reachable in-scope secret path at magnitude 7/8.

Not tested: hppa64 physical hardware/instruction trace; clang for hppa64 (target unsupported); runtime execution of alpha (no libc headers in cross sysroot; wrapper object only); any non-64-bit target except as noted; other compiler versions. No writes were made in `/data/repo`.

## 6. Key compile commands and artifacts

- `harness.c`, `run_harness.c`, `sim_sqr_hppa64.py`, `sim_sqr_hppa64.out`, `ns_*.dis`, `ns_clang_*.dis`, `hppa_O*.o`, `hppa_full.o`, `hppa_cmp.c`, `hppa_const.c`, `normtrace.py`, `t_*.log` are in `probe/`.
- Blob SHAs: README `7a31248104e815790ffd60f8a6753c8530e94a42`; field_mul `4a66ff6175dba981248e69ecb83a2524588b5e70`; gen_curve `6e467acfad26909f08b2526063b4dc77e17cf932`; field_impl `9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46`; field_9x58_impl `9add48b40288726187fb58d64249f0a3587b246b`; field_9x58.h `f674335c7fd63473cfa05f61854f4f1e20b59d88`; field.h `efe0d041af7df28dacd3845e060377612aa9033d`; tests.c `d6e5dcc2728174aebed50d5a26c335980b8f4d4a`; group.h `ea63f532c92c0a352832d950a1f1f738dd79a781`; group_impl.h `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`; util.h `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`; int128_native.h `7c97aafc7491b92b889bbd24eb7a1783a9def296`; int128_native_impl.h `7f02e1590bbea0c446c57ad11162ebaf7c55ce72`; secp521r1.h `76a696973965b6a16b1ebf3c4aab824aba6760aa`.

## Appendix — core of `sim_sqr_hppa64.py`

```python
M = (1 << 58) - 1
MTOP = (1 << 57) - 1

def carry(x, y):
    x0 = x & 0xffffffff; x1 = (x >> 32) & 0xffffffff
    y0 = y & 0xffffffff; y1 = (y >> 32) & 0xffffffff
    return 1 if (x1*y0 + x0*y1 + ((x0*y0) >> 32)) >= (1 << 64) else 0

# TERMS: all 45 (lhs, rhs) pairs parsed from secp521r1_field_mul.h L134-L150
# vals(a): a0..a8, d_i=a_i<<1, q_i=a_i<<2
# trace(a): tuple(carry(v[x], v[y]) for x,y in TERMS)
# b8 = [16*M]*8 + [16*MTOP]  -> sum(trace(b8)) == 16
# max-bound m=7 [14*M]*8+[14*MTOP] -> 9; m<=6 -> 0
# mul: 81 pairs parsed from L100-L116, b8 -> 0
```


## Script normtrace.py

```python
import re,sys,collections
def norm(path):
    out=[]
    for line in open(path,errors='ignore'):
        m=re.match(r'^Trace \d+: (0x[0-9a-f]+) \[[0-9a-f]+/([0-9a-f]+)/.*?\]\s*(.*)$', line.strip())
        if m:
            out.append((m.group(2), m.group(3)))
    return out
a=norm(sys.argv[1]); b=norm(sys.argv[2])
print('len',len(a),len(b),'same_seq',a==b)
if a!=b:
    # print first difference
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y:
            print('diff at',i,'A',x,'B',y); break
    # compare only guest PCs
    pa=[x[0] for x in a]; pb=[x[0] for x in b]
    print('same_pcs',pa==pb)
    if pa!=pb:
        for i,(x,y) in enumerate(zip(pa,pb)):
            if x!=y:
                print('first pc diff',i,x,y, 'A',a[i], 'B',b[i]); break
# print unique symbols executed and counts
ca=collections.Counter(x[1] for x in a)
print('top symbols', ca.most_common(12))
print('wrap_mul entries', sum(1 for x in a if 'wrap_mul' in x[1]), 'wrap_sqr entries', sum(1 for x in a if 'wrap_sqr' in x[1]))
# print sequence around wrap_mul
for i,x in enumerate(a):
    if 'wrap_mul' in x[1]:
        print('around wrap_mul', i, a[max(0,i-2):i+4]); break
```


## Script sim_sqr_hppa64.py

```python
#!/usr/bin/env python3
"""Exact model of Debian hppa64-linux-gnu-gcc-14 libgcc __multi3 carry branch
   (cmpb,*>>= r20,r19,7c at offset 0x70; fallthrough 0x78 iff
    a1*b0 + a0*b1 + ((a0*b0)>>32) >= 2^64) on p521_fe_sqr_inner's 45 products."""
import random, re, sys

HDR = "pins/rbitcoin-org--libsecp521r1-5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h"
M = (1 << 58) - 1
MTOP = (1 << 57) - 1
P = (1 << 521) - 1
CAP = (((1 << 64) - 1) << 64) | ((1 << 64) - 1)  # unused

def extract_terms():
    lines = open(HDR).read().splitlines()
    body = "\n".join(lines[133:150])  # L134-L150 1-indexed
    terms = []
    for line in lines[133:150]:
        for m in re.finditer(r'\(secp256k1_uint128\)\s*([A-Za-z0-9]+)\s*\*\s*([A-Za-z0-9]+)', line):
            terms.append((m.group(1), m.group(2)))
    return terms

TERMS = extract_terms()
assert len(TERMS) == 45, len(TERMS)

def extract_mul_terms():
    lines = open(HDR).read().splitlines()
    terms = []
    for line in lines[99:116]:  # L100-L116
        for m in re.finditer(r'\(secp256k1_uint128\)\s*([A-Za-z0-9]+)\s*\*\s*([A-Za-z0-9]+)', line):
            terms.append((m.group(1), m.group(2)))
    return terms

MUL_TERMS = extract_mul_terms()
assert len(MUL_TERMS) == 81, len(MUL_TERMS)

def vals(a):
    v = {'a%d' % i: a[i] for i in range(9)}
    for i in range(9):
        v['d%d' % i] = (a[i] << 1) & ((1<<64)-1)
    for i in range(1,8):
        v['q%d' % i] = (a[i] << 2) & ((1<<64)-1)
    return v

def carry(x, y):
    x0 = x & 0xffffffff; x1 = (x >> 32) & 0xffffffff
    y0 = y & 0xffffffff; y1 = (y >> 32) & 0xffffffff
    return 1 if (x1*y0 + x0*y1 + ((x0*y0) >> 32)) >= (1 << 64) else 0

def trace(a):
    v = vals(a)
    return tuple(carry(v[x], v[y]) for x, y in TERMS)

def trace_mul(a, b):
    va = vals(a)
    vb = {'b%d' % i: b[i] for i in range(9)}
    return tuple(carry(va[x], vb[y]) for x, y in MUL_TERMS)

def sqr_bigint(a):
    A = sum(a[i] << (58*i) for i in range(9))
    r = [0]*9
    lines = open(HDR).read().splitlines()
    # exact reconstruction using the 45 products per row from L134-L150
    c = 0
    rowlines = lines[133:150]
    row = 0
    for li, line in enumerate(rowlines):
        for m in re.finditer(r'\(secp256k1_uint128\)\s*([A-Za-z0-9]+)\s*\*\s*([A-Za-z0-9]+)', line):
            x, y = m.group(1), m.group(2)
            c += v0[x] * v0[y] if False else 0
    return None

def sqr(a):
    v = vals(a)
    # row product lists from lines 134..150
    rows = []
    for line in open(HDR).read().splitlines()[133:150]:
        row = [(m.group(1), m.group(2)) for m in re.finditer(r'\(secp256k1_uint128\)\s*([A-Za-z0-9]+)\s*\*\s*([A-Za-z0-9]+)', line)]
        if row:
            rows.append(row)
    assert len(rows) == 9, len(rows)
    c = 0
    r = [0]*9
    masks = [M]*8 + [MTOP]
    shifts = [58]*8 + [57]
    for k in range(8):
        for x, y in rows[k]:
            c += v[x] * v[y]
        r[k] = c & masks[k]
        c >>= shifts[k]
    for x, y in rows[8]:
        c += v[x] * v[y]
    r[8] = c & MTOP
    c >>= 57
    c += r[0]
    r[0] = c & M
    r[1] = (r[1] + (c >> 58)) & ((1<<64)-1)
    return r

def toint(limbs):
    return sum(limbs[i] << (58*i) for i in range(9))

def gen_mag8(rng):
    return [rng.randint(0, 16*M) for _ in range(8)] + [rng.randint(0, 16*MTOP)]

def gen_mag(rng, m):
    return [rng.randint(0, 2*m*M) for _ in range(8)] + [rng.randint(0, 2*m*MTOP)]

def gen_norm(rng):
    return [rng.randint(0, M) for _ in range(8)] + [rng.randint(0, MTOP)]

def check(a):
    assert all(a[i] <= 16*M for i in range(8)) and a[8] <= 16*MTOP
    r = sqr(a)
    A = toint(a)
    assert toint(r) % P == (A*A) % P, (a, r)

if __name__ == '__main__':
    rng = random.Random(20261222)
    print("terms=%d" % len(TERMS))
    # exact contract maximum from p521_fe_get_bounds(&b8,8) / tests.c:138,145
    b8 = [16*M]*8 + [16*MTOP]
    check(b8)
    t = trace(b8)
    print("b8 (tests.c:138-145) carry hits=%d/%d trace=%s" % (sum(t), len(t), ''.join(map(str,t))))
    # q-product sites can carry
    print("b8 carry product indices (1-based):", [i+1 for i,x in enumerate(t) if x], [TERMS[i] for i,x in enumerate(t) if x])
    for m in range(1,9):
        a = [2*m*M]*8 + [2*m*MTOP]
        tr = trace(a)
        print("max-bound mag%d sqr hits=%d/45" % (m, sum(tr)))
    mt = trace_mul(b8, b8)
    print("b8 mul (same caps) carry hits=%d/81" % sum(mt))

    for label, gen in [("norm", gen_norm), ("mag1", lambda r: gen_mag(r,1)),
                       ("mag2", lambda r: gen_mag(r,2)), ("mag3", lambda r: gen_mag(r,3)),
                       ("mag4", lambda r: gen_mag(r,4)), ("mag5", lambda r: gen_mag(r,5)),
                       ("mag6", lambda r: gen_mag(r,6)), ("mag7", lambda r: gen_mag(r,7)),
                       ("mag8", gen_mag8)]:
        counts = []
        traces = set()
        for _ in range(100):
            a = gen(rng)
            check(a)
            tr = trace(a)
            counts.append(sum(tr))
            traces.add(tr)
        print("%-5s hits min=%2d max=%2d mean=%.2f distinct_traces=%3d/100" %
              (label, min(counts), max(counts), sum(counts)/100.0, len(traces)))
    # two concrete magnitude-8 secrets with different counts
    found = []
    for seed in range(1, 100):
        r = random.Random(seed)
        a = gen_mag8(r)
        check(a)
        t = trace(a)
        c = sum(t)
        if c not in [x[2] for x in found]:
            found.append((seed, a, c))
        if len(found) >= 2 and found[0][2] != found[-1][2]:
            if len({x[2] for x in found}) >= 3:
                break
    for seed, a, c in found[:3]:
        print("secret seed=%d hits=%d limbs=%s" % (seed, c, [hex(x) for x in a]))
```


## Script summarize2.py

```python
import re,sys,os

def parse(path):
    funcs={}; cur=None
    for line in open(path):
        line=line.rstrip('\n')
        m=re.match(r'^[0-9a-f]+ <([^>]+)>:', line)
        if m:
            cur=m.group(1); funcs[cur]=[]; continue
        if cur is None: continue
        m=re.match(r'^\s+[0-9a-f]+:\s+(.*)$', line)
        if not m: continue
        ins=m.group(1).strip()
        if not ins: continue
        toks=ins.split()
        funcs[cur].append((toks[0], ' '.join(toks[1:])))
    return funcs

# Define per file based on path architecture
def arch_of(path):
    for k in ['x86_64','aarch64','alpha','hppa64','mips64el','powerpc64le','powerpc64','riscv64','s390x','sparc64']:
        if k in path: return k
    return '?'

def classify(arch, op, args):
    o=op.lower()
    if arch=='x86_64':
        if o in ('mulq','mul','imulq','imul'): return 'mul'
        if o.startswith('j') and o not in ('jmp','jmpq'): return 'branch'
        if o in ('call','callq'): return 'call'
        if o.startswith('cmov') or o.startswith('set'): return 'cmov'
        if o=='ret': return 'ret'
        if o in ('jmp','jmpq'): return 'branch'
    elif arch=='aarch64':
        if o in ('mul','umulh','smulh'): return 'mul'
        if o.startswith('b.') or o in ('cbz','cbnz','tbz','tbnz'): return 'branch'
        if o in ('bl','blr'): return 'call'
        if o in ('br',): return 'branch'
        if o=='ret': return 'ret'
        if o in ('csel','csinc','csneg','csinv','cset','csetm'): return 'cmov'
    elif arch=='alpha':
        if o in ('mulq','umulh'): return 'mul'
        if o.startswith('b') and o not in ('bic','bis','bis','bge'): 
            if o in ('bsr','jsr'): return 'call'
            return 'branch'
        if o in ('ret','rets','rti'): return 'ret'
        if o.startswith('cmov'): return 'cmov'
    elif arch=='hppa64':
        if o in ('xmpyu',): return 'mul'
        if o in ('b,l','b','bl','bv'): 
            return 'call' if o=='b,l' else 'branch'
        if o=='bv' or o=='bv,n': return 'ret'
        if o.startswith('comb'): return 'branch'
    elif arch=='mips64el':
        if o in ('dmultu','dmult','multu','mult'): return 'mul'
        if o in ('movz','movn','seleqz','selnez'): return 'cmov'
        if o.startswith('b') and o not in ('bal','b','beqz','bnez'):
            if o in ('bal','jal','jalr'): return 'call'
            return 'branch'
        if o in ('jal','jalr','bal'): return 'call'
        if o=='jr': return 'ret'
        if o=='b': return 'branch'
        if o in ('beqz','bnez'): return 'branch'
    elif arch in ('powerpc64','powerpc64le'):
        if o in ('mulld','mulhdu','mulhd','mulhw','mulhwu'): return 'mul'
        if o in ('isel','setb','setbc','setbcr'): return 'cmov'
        if o=='blr': return 'ret'
        if o in ('bl','bctr'): return 'call' if o=='bl' else 'branch'
        if o in ('b','ba','bc','bcl','bclr','bcctr','bdnz','bdz','bdnzt','bdnzf','bdzt','bdzf'):
            return 'branch'
        if o.startswith('b') and o.endswith('lr'): return 'branch'
    elif arch=='riscv64':
        if o in ('mul','mulhu','mulh','mulhsu','mulw'): return 'mul'
        if o in ('beq','bne','blt','bge','bltu','bgeu','beqz','bnez','blez','bgez','bltz','bgtz','bgt','bgtu','ble','bleu') or o.startswith('c.b'):
            return 'branch'
        if o in ('call','tail','jal'): return 'call'
        if o in ('jalr','jr'):
            return 'ret' if ('ra' in args or 'zero' in args) else 'call'
        if o in ('ret',): return 'ret'
        if o in ('czero.eqz','czero.nez'): return 'cmov'
    elif arch=='s390x':
        if o in ('mlg','mlgr','msgr','msg'): return 'mul'
        if o in ('brasl','bras','basr','bas'): return 'call'
        if o=='br': return 'ret'
        if o.startswith('brc') or o in ('j','jg','je','jne','jl','jh','jhe','jle','jnh','jnl','jz','jnz'): return 'branch'
        if o.startswith('loc') or o in ('selr','selgr','selfhr','selhh'): return 'cmov'
    elif arch=='sparc64':
        if o in ('mulx','umul','smul','mulscc'): return 'mul'
        if o=='call': return 'call'
        if o in ('ret','retl','restore'): return 'ret'
        if o.startswith('mov') and o not in ('mov','movl','movq'): return 'cmov'
        if re.match(r'^(b|fb)[a-z,]*$', o) and o not in ('b','ba'):
            return 'branch'
        if o in ('b','ba'): return 'branch'
    return None

for path in sys.argv[1:]:
    funcs=parse(path); arch=arch_of(path)
    for n,ins in funcs.items():
        if 'wrap_mul' not in n and 'wrap_sqr' not in n: continue
        if not ins: continue
        counts={k:0 for k in ['branch','call','cmov','mul','ret']}
        samples={k:[] for k in counts}
        for op,args in ins:
            c=classify(arch,op,args)
            if c:
                counts[c]+=1
                if len(samples[c])<3: samples[c].append(f'{op} {args}')
        print(f'{os.path.basename(path):45s} {n:16s} n={len(ins):4d} br={counts["branch"]:2d} call={counts["call"]:2d} cmov={counts["cmov"]:2d} mul={counts["mul"]:3d} ret={counts["ret"]:2d}')
        for k in ['branch','call','cmov']:
            if samples[k]: print(f'    {k}: {samples[k]}')
```
