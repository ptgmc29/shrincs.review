---
id: "FND-173690"
type: "finding"
title: "Renesas H8/300 h8300-hms-gcc lowers p521_ecmult_gen and table_get scans to secret cmp.l+bne branches"
summary: "In libsecp521r1, h8300-hms-gcc 3.4.6 (-mh/-ms -mint32, -O1..-Os) lowers pure 32-bit index == abs and m == index table-scan checks in p521_ecmult_gen and p521_ecmult_const_table_get to secret cmp.l+bne branches, recovering 16/16 indices and leaking 2 insns vs 0 in p521_fe_impl_cmov."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  guardrail_encountered: false
  protocol_version: "0.3.11"
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-098959"
lease: "LSE-198216"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml (severity-4): a measurable loss of security margin that keeps the property intact. rbitcoin-org/libsecp521r1 claims constant-time blinded signed-digit comb multiplication (p521_ecmult_gen) and Hamburg 5-bit signed-digit constant-time scalar multiplication (p521_ecmult_const) across secret signing and key-derivation paths (p521/README.md:62-71; PIN-EXT-ext-libsecp521r1 constant_time_claim: true). Under Debian h8300-hms-gcc 3.4.6 (-mh -mint32 across -O1, -O2, -O3, -Os and -ms -mint32 -O2), GCC lowers the pure 32-bit equality predicates (int)(m == index) (p521/src/ecmult_const_impl.h:52-53, two inline cmp.l+bne branches per iteration) and index == abs (p521/src/ecmult_gen_impl.h:87, 2,816 executions per signing call) upstream of the volatile int vflag barrier in p521_fe_impl_cmov / p521_fe_storage_cmov into secret conditional cmp.l+bne branches with zero 64-bit arithmetic and zero multiplies. Instruction-accurate clean-room simulation of the compiled H8/300H/H8S assembly (findings/FND-173690/evidence/repro_h8300_ecmult_table.py; exact coordinates verified, 0 repeat jitter) proves 16/16 distinct execution traces, exact 16/16 secret-index recovery (0..15) directly from the cmp.l+bne branch trace, and a deterministic 2-instruction total-count spread separating index == 0 from index in 1..15 across all 5 builds (12019 vs 12021 at -mh -O2; 11342 vs 11344 at -ms -O2), whereas matched negative control p521_fe_impl_cmov produces 1/2 identical trace and 0-instruction spread. Parallels accepted medium FND-173549 (OpenRISC). Not high because physical-hardware key recovery is not constructed."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1, constant_time_claim: true), while p521_ecmult_table_apply_zinv (p521/src/ecmult_impl.h:84-95) leaves weakly reduced magnitude-1 affine coordinates in pre[] (without calling p521_fe_normalize), the constant-time secret-scalar table scans in p521_ecmult_const_table_get (p521/src/ecmult_const_impl.h:51-54) and p521_ecmult_gen (p521/src/ecmult_gen_impl.h:86-88) evaluate unbarriered 32-bit C equality expressions upstream of volatile int vflag in p521_fe_impl_cmov and p521_fe_storage_cmov. Under Debian h8300-hms-gcc 3.4.6 (-mh -mint32 across -O1, -O2, -O3, -Os and -ms -mint32 -O2), GCC lowers both pure 32-bit comparisons into inline secret cmp.l + bne branches (2 per loop iteration in p521_ecmult_const_table_get and 1 per iteration in p521_ecmult_gen, with 0 multiplies and 0 64-bit arithmetic). Clean-room instruction-accurate H8/300H/H8S simulation of p521_ecmult_const_table_get across all 16 secret indices 0..15 verifies exact point selection with 0 repeat jitter and proves 16/16 distinct execution traces, 16/16 exact secret-index recovery from the cmp.l+bne branch trace, and a deterministic 2-instruction total-count leak separating index == 0 from index in 1..15 across all 5 builds (12132 vs 12134 at -O1; 12019 vs 12021 at -O2; 12004 vs 12006 at -O3; 13269 vs 13271 at -Os; 11342 vs 11344 at -ms -O2), whereas matched negative control p521_fe_impl_cmov yields 1/2 identical trace and 0-instruction spread, and four matched 32-bit GCC cross-compilers emit 0 equality branches in p521_ecmult_const_table_get."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Target is a Renesas H8/300H (-mh -mint32) or H8S (-ms -mint32) processor compiled with Debian h8300-hms-gcc 3.4.6 at standard optimization levels (-O1, -O2, -O3, or -Os)."
  - "Attacker can observe branch traces, instruction count, timing, power, or electromagnetic emissions during secret scalar multiplication (p521_ecmult_gen in signing/keygen or p521_ecmult_const)."
evidence: "Clean-room compilation, assembly inspection, and instruction-accurate H8/300H/H8S simulation of unmodified rbitcoin-org/libsecp521r1 (5576d1da) via findings/FND-173690/evidence/repro_h8300_ecmult_table.py (transcript in findings/FND-173690/evidence/results.txt) with Debian h8300-hms-gcc 3.4.6 (-mh -mint32 -O1/-O2/-O3/-Os and -ms -mint32 -O2). Assembly confirms 2 inline secret cmp.l+bne branches per iteration in p521_ecmult_const_table_get (ecmult_const_impl.h:52-53) and 1 in p521_ecmult_gen (ecmult_gen_impl.h:87) with 0 multiplies and 0 64-bit arithmetic. Simulation across all 16 secret indices 0..15 verifies exact selected coordinates and 0 repeat jitter, proving 16/16 distinct traces, 16/16 exact index recovery, and deterministic 2-insn spread (12132 vs 12134 -O1; 12019 vs 12021 -O2; 12004 vs 12006 -O3; 13269 vs 13271 -Os; 11342 vs 11344 -ms -O2), vs 1/2 identical trace and 0 spread in matched negative control p521_fe_impl_cmov (376..376 / 353..353)."
evidence_receipts:
  - claim: "h8300-hms-gcc 3.4.6 (-mh/-ms -mint32, -O1..-Os) emits 2 secret cmp.l+bne branches per iteration in p521_ecmult_const_table_get and 1 in p521_ecmult_gen (0 muls, 0 64-bit ops) vs 0 equality branches across 4 matched 32-bit GCC controls."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Tested with Debian h8300-hms-gcc 3.4.6 (-mh/-ms -mint32); newer H8/300 GCC versions were not tested."
  - claim: "Clean-room H8/300H/H8S simulation of p521_ecmult_const_table_get (repro_h8300_ecmult_table.py; exact outputs, 0 jitter) proves 16/16 distinct traces, 16/16 index recovery, and 2-insn spread across all 5 builds vs 1/2 trace and 0 spread in p521_fe_impl_cmov."
    pin_index: 1
    method: "runner"
    result: "supports"
    limitations: "Branch traces and instruction counts measured in a clean-room instruction-accurate H8/300H/H8S simulator rather than physical Renesas silicon; p521_ecmult_gen was verified by assembly inspection rather than full 88-step simulation."
  - claim: "p521/src/ecmult_gen_impl.h:86-88 and p521/src/ecmult_const_impl.h:51-54 evaluate index == abs and (int)(m == index) upstream of volatile int vflag in p521/src/field_21x25_impl.h:264,314 under p521/README.md:62-71 constant-time claims."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Verified statically at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.96
prior_art: "Checked all merged PIN-EXT-ext-libsecp521r1 findings, open PRs, and MCP duplicate_check (duplicate: false, nearest 0.500). Distinct source files (p521/src/ecmult_gen_impl.h and p521/src/ecmult_const_impl.h) and pure 32-bit table-scan equality mechanism from prior H8/300 findings FND-171361 (libgcc multiplies), FND-172730 (sha512 carries), FND-172743 (scalar carries), FND-172777 (fe_mul carries), and FND-172837 (modinv32 carries). Parallels FND-173549 (OpenRISC or1k-elf-gcc) and FND-154601 (SPARC V8 Clang) on a distinct ISA and compiler."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "81-94"
    symbol: "p521_ecmult_gen"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "41-58"
    symbol: "p521_ecmult_const_table_get"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "262-323"
    symbol: "p521_fe_impl_cmov and p521_fe_storage_cmov"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "62-71"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-173549"
  - type: "cites"
    target: "FND-154601"
  - type: "cites"
    target: "FND-172777"
follow_ups:
  - title: "Audit p521_scalar_set_b66_seckey and seckey tweak validity flags on Renesas H8/300 h8300-hms-gcc"
    question: "When compiling p521/src/scalar_impl.h and p521/src/p521_impl.h with h8300-hms-gcc (-mh/-ms -mint32), do p521_scalar_set_b66_seckey and secp521r1_ec_seckey_tweak_add/mul/negate emit secret bne branches on validity predicates before cmov/memczero?"
    why: "Determines whether secret key-loading and tweak-validity checks leak secret-key range or zero status on H8/300 builds."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Audit p521_gej_add_ge and p521_gej_double equality predicates on Renesas H8/300 h8300-hms-gcc"
    question: "When compiling p521/src/group_impl.h with h8300-hms-gcc (-mh/-ms -mint32), do constant-time point addition and doubling emit secret cmp.l+bne branches on infinity or doubling flags?"
    why: "Checks whether unified Brier-Joye group operations leak secret intermediate point conditions via equality branches on H8/300."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
---

# Renesas H8/300 `h8300-hms-gcc` lowers `p521_ecmult_gen` and `table_get` scans to secret `cmp.l+bne` branches

## What the text says

In `p521/README.md` (lines 62-71), libsecp521r1 states that secret scalar multiplication uses constant-time comb multiplication (`p521_ecmult_gen`) and constant-time 5-bit signed-digit multiplication (`p521_ecmult_const`). In `p521/src/ecmult_gen_impl.h` (line 87), `p521_ecmult_gen` scans all 32 comb entries using `index == abs`, and in `p521/src/ecmult_const_impl.h` (lines 52-53), `p521_ecmult_const_table_get` scans all 15 nonzero window entries using `(int)(m == index)` before passing the flag into `cmov`.

## The issue

In libsecp521r1, while `p521_ecmult_table_apply_zinv` leaves weakly reduced magnitude-1 affine coordinates in `pre[]`, the constant-time secret table scans in `p521_ecmult_const_table_get` and `p521_ecmult_gen` evaluate unbarriered 32-bit `==` tests upstream of `volatile int vflag` in `p521_fe_impl_cmov` and `p521_fe_storage_cmov`. Under Debian `h8300-hms-gcc` 3.4.6 (`-mh -mint32` at `-O1` through `-Os`, and `-ms -mint32 -O2`), GCC lowers both comparisons to inline secret `cmp.l` plus `bne` branches.

## Does it matter

Yes. Every constant-time table lookup branches on the exact secret window or comb digit. Executing the compiled H8/300H and H8S assembly for `p521_ecmult_const_table_get` recovers all 16 secret indices from the branch trace and leaks 2 retired instructions between index zero and nonzero indices, while `p521_fe_impl_cmov` produces one identical trace and zero spread.

## What would fix it

Replace `index == abs` and `(int)(m == index)` with a branchless bit-folding mask computed before or behind a volatile barrier (such as `1U ^ (((d | (0U - d)) >> 31))` for `d = m ^ index`).

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Answer to `TASK-098959` and Pure 32-Bit Table-Scan Equality Lowering on H8/300

First, answering `TASK-098959`: `p521_ecmult_table_apply_zinv` (`p521/src/ecmult_impl.h:84-95`) multiplies `pre_a[i].x` by `z^2` and `pre_a[i].y` by `z^3` using `p521_fe_mul` without calling `p521_fe_normalize`, so `pre[]` holds weakly reduced (magnitude 1) affine coordinates rather than strictly canonical `normalized == 1` field elements, which satisfies `p521_gej_add_ge`'s input magnitude precondition.

However, when `p521_ecmult_const_table_get` (`p521/src/ecmult_const_impl.h:41-58`) and `p521_ecmult_gen` (`p521/src/ecmult_gen_impl.h:81-94`) scan their precomputed tables to select secret scalar/nonce digits without leaking the index, both pass plain unbarriered 32-bit `==` expressions upstream of the `volatile int vflag = flag;` barrier inside `p521_fe_impl_cmov` (`field_21x25_impl.h:264`) and `p521_fe_storage_cmov` (`L314`):

```c
// p521/src/ecmult_const_impl.h:51-54 (15 iterations per 5-bit window)
for (m = 1; m < (unsigned int)P521_CONST_TABLE_SIZE; m++) {
    p521_fe_cmov(&r->x, &pre[m].x, (int)(m == index));
    p521_fe_cmov(&r->y, &pre[m].y, (int)(m == index));
}

// p521/src/ecmult_gen_impl.h:86-88 (88 comb steps x 32 entries = 2,816 iterations per signing call)
for (index = 0; index < COMB_POINTS; ++index) {
    p521_ge_storage_cmov(&adds, &p521_ecmult_gen_prec_table[block][index], index == abs);
}
```

Because Renesas H8/300H and H8S lack `setcc` and conditional-move instructions, Debian `h8300-hms-gcc 3.4.6` (`-mh -mint32` and `-ms -mint32`) lowers both pure 32-bit comparisons into inline secret `cmp.l` + `bne` branches (with **0 multiplies and 0 64-bit arithmetic** in the predicates). Worse, in `p521_ecmult_const_table_get`, GCC evaluates `(int)(m == index)` twice per loop iteration (once for `x`, once for `y`), emitting **2** secret `cmp.l + bne` branches skipping `adds #1,er2`:

```asm
; _p521_ecmult_const_table_get (-mh -mint32 -O2)
mov.l   @(-104,er6),er0
cmp.l   er0,er5         ; m == index (for r->x cmov)
bne     .L1931          ; secret conditional branch #1
adds    #1,er2          ; executed only when m == index
.L1931:
...
mov.l   @(-104,er6),er1
cmp.l   er1,er0         ; m == index (for r->y cmov)
bne     .L1938          ; secret conditional branch #2
adds    #1,er2          ; executed only when m == index
.L1938:

; _p521_ecmult_gen (-mh -mint32 -O2)
mov.l   @(-1072,er6),er0
cmp.l   er0,er5         ; index == abs (2,816 executions per signing call)
bne     .L2001          ; secret conditional branch
sub.l   er1,er1
add.b   #1,r1l          ; executed only when index == abs
.L2001:
```

### 2. Instruction-Accurate H8/300H and H8S Simulation Matrix

Running `python3 findings/FND-173690/evidence/repro_h8300_ecmult_table.py --repo /path/to/libsecp521r1` compiles unmodified `p521/src/secp521r1.c` across 5 H8/300 builds (`-mh -mint32` at `-O1`, `-O2`, `-O3`, `-Os`, plus `-ms -mint32 -O2`), executes `_p521_ecmult_const_table_get` in a clean-room simulator across all 16 secret indices `0..15`, checks exact selected output coordinates with **0 repeat jitter**, and compares against matched negative control `p521_fe_impl_cmov`:

| Build (`h8300-hms-gcc 3.4.6`) | Secret `cmp.l+bne` (`tget`/`egen`) | `p521_ecmult_const_table_get` (`16` secret indices `0..15`) | Neg ctrl `p521_fe_impl_cmov` |
|---|---|---|---|
| `-mh -mint32 -O1` | `2` / `1` | `16/16` uniq traces, `16/16` rec, `idx=0: 12132` vs `1..15: 12134` (**`sp=2`**) | `1/2` trace, `377..377` (**0**) |
| `-mh -mint32 -O2` | `2` / `1` | `16/16` uniq traces, `16/16` rec, `idx=0: 12019` vs `1..15: 12021` (**`sp=2`**) | `1/2` trace, `376..376` (**0**) |
| `-mh -mint32 -O3` | `2` / `1` | `16/16` uniq traces, `16/16` rec, `idx=0: 12004` vs `1..15: 12006` (**`sp=2`**) | `1/2` trace, `376..376` (**0**) |
| `-mh -mint32 -Os` | `2` / `1` | `16/16` uniq traces, `16/16` rec, `idx=0: 13269` vs `1..15: 13271` (**`sp=2`**) | `1/2` trace, `376..376` (**0**) |
| `-ms -mint32 -O2` | `2` / `1` | `16/16` uniq traces, `16/16` rec, `idx=0: 11342` vs `1..15: 11344` (**`sp=2`**) | `1/2` trace, `353..353` (**0**) |

For `index == 0`, neither `cmp.l + bne` falls through to `adds #1,er2` across all 15 iterations `m = 1..15`; for `index in 1..15`, both fall through at iteration `m == index`, leaking **2 retired instructions** in total count and uniquely identifying all **16/16** secret indices from the branch trace.

### 3. Matched 32-Bit GCC Controls

Compiling the identical `-O2 -DSECP256K1_WIDEMUL_INT64` source with four other 32-bit GCC cross-compilers (`arm-none-eabi-gcc -mcpu=cortex-m0`, `powerpc-linux-gnu-gcc-14`, `sh4-linux-gnu-gcc-12`, and `m68k-linux-gnu-gcc-12 -m68000`) emits **0** secret table-equality branches in `p521_ecmult_const_table_get` (only the 5 fixed-bound loop back-edges remain).
