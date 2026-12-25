---
id: "FND-139226"
type: "finding"
title: "int128_struct_impl.h 64-bit carry tests lower to secret-dependent branches on 32-bit targets"
summary: "In libsecp521r1 under USE_FORCE_WIDEMUL_INT128_STRUCT, bare 64-bit carry comparisons in src/int128_struct_impl.h lower to secret-dependent branches in p521_modinv64, p521_fe_mul_inner, and p521_fe_sqr_inner on 32-bit GCC (Cortex-M0/M0+, RV32IM, PowerPC32) and Clang RV32IM builds."
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon-high"
      role: "independent adversarial refuter"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-932468"
lease: "LSE-156199"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: a constant-time deviation under an explicitly supported and CI-tested build option (-DUSE_FORCE_WIDEMUL_INT128_STRUCT in src/util.h:315-318, p521/ci/check_repro.sh:95, p521/ci/ci.sh:84) that is not selected by default on 32-bit targets (which default to SECP256K1_WIDEMUL_INT64 at src/util.h:341-343) and emits zero branches on 64-bit targets, but introduces hundreds of secret-dependent carry branches in constant-time SafeGCD inversion and 9x58 field arithmetic whenever that option is enabled on affected 32-bit toolchains."
claim: "Under rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 compiled with -DUSE_FORCE_WIDEMUL_INT128_STRUCT (src/util.h:315-318), bare 64-bit unsigned carry comparisons r->lo < lo and r->lo < a in secp256k1_u128_accum_mul (src/int128_struct_impl.h:66), secp256k1_u128_accum_u64 (line 71), and secp256k1_i128_accum_mul (line 127) are lowered into secret-dependent conditional branches across constant-time p521_modinv64 (p521_fe_inv, p521_scalar_inverse) and 9x58 p521_fe_mul_inner / p521_fe_sqr_inner on 32-bit GCC (Cortex-M0/M0+, RV32IM with hardware M multiply, PowerPC32: 426 secret-path branches at -O2; 12 at -Os) and Clang RV32IM (142 secret-path branches at -O1/-O2/-Os; 4 at -Oz), contradicting the constant-time contract of p521_modinv64 and the library's own warning at p521/src/scalar_impl.h:28-30."
targets:
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "The library is compiled with -DUSE_FORCE_WIDEMUL_INT128_STRUCT (supported by src/util.h:315-318 and exercised by p521/ci/check_repro.sh:95 and p521/ci/ci.sh:84) for an affected 32-bit target (GCC 14.2.1 Cortex-M0/M0+, GCC 14.2.0 RV32IM, GCC 15.2.0 PowerPC32, or Clang 21.1.8 RV32IM)."
  - "An observer can measure timing, branch counts, or instruction-level side channels during constant-time field inversion, scalar inversion, or 9x58 field multiplication/squaring."
  - "All source checks are read-only at commit 5576d1da62415864b2046e0e208ad63f89d95258; compilers were invoked compile-only (-ffreestanding -std=c89 -g -S) without linking or executing any upstream binary."
evidence: "Compile-only (-ffreestanding -std=c89 -g -S) inspection of p521/src/secp521r1.c with -DUSE_FORCE_WIDEMUL_INT128_STRUCT across 32-bit and 64-bit targets, plus a word-exact stdlib Python model of src/int128_struct_impl.h running full 22-iteration p521_modinv64. On GCC 14.2.1 Cortex-M0 (-O1/-O2), GCC 14.2.0 RV32IM (-O1/-O2, hardware mul/mulhu, zero __muldi3 calls), and GCC 15.2.0 PowerPC32 (-O2), all 142 constant-time call sites (81 in p521_fe_mul_inner, 45 in p521_fe_sqr_inner, 6 in p521_modinv64, 10 in p521_modinv64_update_de_62; excluding variable-time p521_modinv64_var) emit 3 conditional branches each = 426 secret-path branches (393 on Cortex-M0+ -O2; 126/132 at -O3; 12 at -Os). On Clang 21.1.8 RV32IM (-O1/-O2/-Os), all 142 sites emit 142 secret-path beq branches (4 at -Oz). In the Python model across 10 random mod-p and 5 random mod-n inputs, struct arithmetic matches exact 128-bit signed arithmetic bit-for-bit across all 22 iterations (answering TASK-932468), while GCC's r->lo < lo carry branch fires 369-422/1144 (DE) and 192-288/748 (FG) mod-p (522-551/1144 DE and 210-258/748 FG mod-n), and Clang RV32IM's hi32-equality beq fires 382-475/1144 (DE) and 243-366/748 (FG) mod-p (212-230/1144 DE and 253-332/748 FG mod-n). Controls: 0 branches on GCC Cortex-M3, Clang Cortex-M0/PPC32/i486/MIPSEL, and all tested 64-bit targets; clean-room 32-bit-halves carry helper compiles with 0 branches on both GCC Cortex-M0 and Clang RV32IM."
evidence_receipts:
  - claim: "src/int128_struct_impl.h lines 66, 71, and 127 compute 64-bit carries using bare r->lo < lo and r->lo < a comparisons."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only inspection of pinned header."
  - claim: "Compile-only (-ffreestanding -S) builds with -DUSE_FORCE_WIDEMUL_INT128_STRUCT emit 426 secret-path carry branches on 32-bit GCC (Cortex-M0, RV32IM, PowerPC32 at -O2) and 142 on Clang 21.1.8 RV32IM (-O1/-O2/-Os), excluding p521_modinv64_var."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Compile-only assembly audit with minimal freestanding stdlib/string/stdio stubs; no upstream binary linked or executed."
  - claim: "Word-exact Python model of 22-iteration p521_modinv64 confirms bit-exact agreement with exact 128-bit arithmetic and shows r->lo < lo and Clang RV32IM hi32-equality branches fire on 212-551/1144 DE and 192-366/748 FG sites per inversion."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Clean-room Python simulation of p521_modinv64_impl.h and src/int128_struct_impl.h across 17 mod-p and 7 mod-n inputs."
  - claim: "p521/src/scalar_impl.h:28-30 explicitly warns against bare 64-bit '<' carry tests on 32-bit compilers, and src/util.h:315-318 exposes USE_FORCE_WIDEMUL_INT128_STRUCT on all targets."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "CI (p521/ci/check_repro.sh:95) tests only host 64-bit x86_64/arm64 where 64-bit '<' lowers branchlessly."
finder_confidence: 0.96
prior_art: "Checked upstream/main findings/ via git grep and MCP duplicate_check (duplicate: false). Builds on GRV-074082 (parent of TASK-932468, which verified modinv64 limb bounds for exact 128-bit arithmetic and left int128_struct unmodelled), GRV-072801 (SafeGCD constant-time analysis), and GRV-077005. Distinct from FND-122570 (Clang Cortex-M0/PPC32 branches in 32-bit p521_u64_subb in scalar_impl.h:66), FND-125301 (GCC Cortex-M0 __aeabi_lmul in p521_scalar_mul and p521_modinv32), and FND-129080 (Clang RV32I without M extension calling __muldi3/__mulsi3): our finding affects src/int128_struct_impl.h carry comparisons under -DUSE_FORCE_WIDEMUL_INT128_STRUCT, fires on RV32IM WITH hardware M multiply (zero __muldi3/__mulsi3 calls) and on PowerPC32 GCC, and occurs in p521_modinv64 and 9x58 field multiplication."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/int128_struct_impl.h"
    blob: "962a71d13bc3a15016ce83cf7f1e800ec8d00803"
    lines: "62-140"
    symbol: "secp256k1_u128_accum_mul, secp256k1_u128_accum_u64, secp256k1_i128_accum_mul"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/int128_struct_impl.h#L62-L140"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "315-344"
    symbol: "USE_FORCE_WIDEMUL_INT128_STRUCT"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L315-L344"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "384-484"
    symbol: "p521_modinv64_update_de_62, p521_modinv64_update_fg_62"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L384-L484"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "156-245"
    symbol: "p521_fe_mul_inner, p521_fe_sqr_inner"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L156-L245"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "28-30"
    symbol: "p521_u64_addc"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L28-L30"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-074082"
    note: "Answers LEAD-auto-GRV-074082-1 (confirming bit-exact arithmetic equivalence of int128_struct in p521_modinv64) and uncovers secret-dependent carry branches in src/int128_struct_impl.h on 32-bit builds."
  - type: "cites"
    target: "GRV-072801"
    note: "Extends SafeGCD constant-time analysis from source-level control flow to compiler-lowered assembly under USE_FORCE_WIDEMUL_INT128_STRUCT."
  - type: "cites"
    target: "GRV-077005"
    note: "Related wide-multiply backend audit; this finding isolates branch lowering in src/int128_struct_impl.h on 32-bit toolchains."
  - type: "cites"
    target: "FND-122570"
    note: "Distinct code path and compilers: FND-122570 covers Clang 32-bit p521_u64_subb in scalar_impl.h, whereas this finding covers GCC and Clang RV32IM carry branches in src/int128_struct_impl.h."
  - type: "cites"
    target: "FND-125301"
    note: "Distinct mechanism: FND-125301 covers GCC Cortex-M0 __aeabi_lmul runtime calls; our branches persist on RV32IM with hardware multiply and zero libgcc multiply calls."
  - type: "cites"
    target: "FND-129080"
    note: "Distinct mechanism: FND-129080 covers Clang RV32I without M calling __muldi3/__mulsi3; our Clang RV32IM branches occur with hardware M multiply enabled."
follow_ups: []
---

## What the text says

In `src/util.h`, lines 315 to 318, `USE_FORCE_WIDEMUL_INT128_STRUCT` selects the emulated two-word 128-bit backend in `src/int128_struct_impl.h`, which `p521/ci/check_repro.sh`, line 95, tests under Valgrind constant-time checks. In `p521/src/scalar_impl.h`, lines 28 to 30, the library warns that 32-bit compilers lower 64-bit unsigned `<` carry tests into secret-dependent branches.

## The issue

This finding concerns `libsecp521r1`, not SHRINCS itself. While `src/int128_struct_impl.h` matches exact 128-bit arithmetic bit-for-bit in `p521_modinv64`, its helpers `secp256k1_u128_accum_mul` (line 66), `secp256k1_u128_accum_u64` (line 71), and `secp256k1_i128_accum_mul` (line 127) compute 64-bit carries using bare `r->lo < lo` and `r->lo < a` comparisons. When compiled with `USE_FORCE_WIDEMUL_INT128_STRUCT` on 32-bit GCC (Cortex-M0, Cortex-M0+, RV32IM, PowerPC32) or Clang for RV32IM, those comparisons lower into conditional branches on secret field and inversion accumulators across `p521_modinv64`, `p521_fe_mul_inner`, and `p521_fe_sqr_inner`.

## Does it matter

Default 32-bit builds select the 64-bit-wide backend instead, and 64-bit builds lower the same comparisons without branches, so default builds are unaffected. However, any 32-bit build enabling the documented `USE_FORCE_WIDEMUL_INT128_STRUCT` option silently violates the constant-time guarantee of `p521_modinv64` and `9x58` field arithmetic, firing hundreds of secret-dependent carry branches per inversion.

## What would fix it

Replace bare 64-bit `<` carry tests in `src/int128_struct_impl.h` with 32-bit-halves carry propagation (as `p521_u64_addc` does in `p521/src/scalar_impl.h`), or reject `USE_FORCE_WIDEMUL_INT128_STRUCT` on 32-bit targets via a compile-time assertion.

## Words I introduce

None.

## Technical details

### 1. Direct answer to `TASK-932468` (`LEAD-auto-GRV-074082-1`)
`TASK-932468` asks whether a word-exact model of `src/int128_struct_impl.h` (`secp256k1_i128_mul`, `secp256k1_i128_accum_mul`, `secp256k1_i128_rshift`, `secp256k1_i128_to_i64`) matches exact 128-bit signed arithmetic in all nine 62-bit limbs of `d`, `e`, `f`, and `g` after every iteration of `p521_modinv64` (`p521/src/modinv64_impl.h:363-488`, 22 iterations of 62 divsteps for `p = 2^521 - 1`).

1. **Arithmetic equivalence holds.** A clean-room word-exact Python 3 model implementing `(lo, hi)` `uint64_t` pairs and `secp256k1_mul128` (via `secp256k1_umul128` 32x32->64 decomposition and two's-complement sign adjustment) was run against an independent arbitrary-precision exact 128-bit signed reference across 17 mod-`p` inputs (`0`, `1`, `p - 1`, `2`, `2^62`, `2^260`, `2^520`, and 10 pseudorandom values) and 7 mod-`n` inputs (`1`, `n - 1`, and 5 pseudorandom values):
   - **0 mismatches** across all `17 * 22 = 374` mod-`p` iterations and `7 * 22 = 154` mod-`n` iterations in every limb of `d`, `e`, `f`, and `g`.
   - Every `VERIFY_CHECK` in `secp256k1_i128_accum_mul` (lines 133, 138), `p521_modinv64_update_de_62` (lines 395-396), `p521_modinv64_update_fg_62` (lines 474-475), and `secp256k1_i128_to_i64` (line 185: `a->hi == -(a->lo >> 63)`) passed on every call.
   - Observed accumulator statistics over the 17 mod-`p` runs: maximum `|c|` reached `125` bits (`< 2^125.6`, well below `2^127`); `2,830 / 6,732` `secp256k1_i128_rshift(..., 62)` calls operated on negative accumulators (with `((1U * r->hi) << 2) | (r->lo >> 62)` and arithmetic right shift `(int64_t)r->hi >> 62` matching exact floor division by `2^62` because `(r->lo & M62) == 0`).
2. **Side-channel defect uncovered during the same inspection.** While inspecting `secp256k1_i128_accum_mul` (`src/int128_struct_impl.h:127`) and its unsigned siblings (`lines 66, 71`), we found that their bare 64-bit `<` carry comparisons lower to secret-dependent conditional branches on 32-bit GCC and Clang RV32IM targets under `-DUSE_FORCE_WIDEMUL_INT128_STRUCT`.

### 2. Root cause and provenance
`src/int128_struct_impl.h` is inherited from upstream `libsecp256k1` (noted in `p521/UPSTREAM.md:16-28`) and pinned in `PIN-EXT-ext-libsecp521r1`. Three inline helpers add a 64-bit low word and compute carry via bare 64-bit unsigned comparison:
- `secp256k1_u128_accum_mul` (`src/int128_struct_impl.h:65-66`): `r->lo += lo; r->hi += hi + (r->lo < lo);` — called 80 times in `p521_fe_mul_inner` and 44 times in `p521_fe_sqr_inner` (`p521/src/curves/secp521r1_field_mul.h:156-245`).
- `secp256k1_u128_accum_u64` (`src/int128_struct_impl.h:70-71`): `r->lo += a; r->hi += r->lo < a;` — called once each in `p521_fe_mul_inner` and `p521_fe_sqr_inner`.
- `secp256k1_i128_accum_mul` (`src/int128_struct_impl.h:126-127`): `r->lo += lo; hi += r->lo < lo;` — called 10 static sites in `p521_modinv64_update_de_62` (`p521/src/modinv64_impl.h:385-406`, 52 dynamic calls per iteration = 1,144 per inversion) and 6 static sites in `p521_modinv64_update_fg_62` (`lines 471-482`, inlined into `p521_modinv64`, 34 dynamic calls per iteration = 748 per inversion).

In total, there are `80 + 1 + 44 + 1 + 10 + 6 = 142` static secret-path call sites (explicitly excluding the 6 static sites in variable-time `p521_modinv64_var`).

`src/util.h:315-318` exposes `-DUSE_FORCE_WIDEMUL_INT128_STRUCT` unconditionally on all platforms (without guarding `SIZE_MAX > 0xffffffff`), and both `p521/ci/check_repro.sh:95` and `p521/ci/ci.sh:84` exercise `-DUSE_FORCE_WIDEMUL_INT128_STRUCT` as a supported constant-time backend. Yet `p521/src/scalar_impl.h:28-30` specifically comments that 32-bit compilers lower bare 64-bit `<` carry tests into secret-dependent branches; that mitigation was applied to `p521_u64_addc`, not to `src/int128_struct_impl.h`.

### 3. Compile-only assembly matrix (`p521/src/secp521r1.c`, `-ffreestanding -std=c89 -g -S -DUSE_FORCE_WIDEMUL_INT128_STRUCT`)
All counts below cover **constant-time secret paths only** (`p521_fe_mul_inner`/`p521_fe_impl_mul`, `p521_fe_sqr_inner`/`p521_fe_impl_sqr`, `p521_modinv64`, `p521_modinv64_update_de_62`, and out-of-line `secp256k1_{u,i}128_accum_mul` when not inlined), strictly excluding variable-time `p521_modinv64_var` (which adds 18 GCC / 6 Clang branches).

| Compiler & Target | Flags | Secret-path carry branches | Breakdown (fe_mul / fe_sqr / modinv64 / update_de_62 / out-of-line) |
|---|---|---:|---|
| `arm-none-eabi-gcc 14.2.1` Cortex-M0 | `-mcpu=cortex-m0 -mthumb -O1` or `-O2` | **426** | 243 / 135 / 18 / 30 / 0 (`142 * 3`: `cmp; bhi; bne; cmp; bhi`) |
| `arm-none-eabi-gcc 14.2.1` Cortex-M0+ | `-mcpu=cortex-m0plus -mthumb -O2` | **393** | 216 / 129 / 18 / 30 / 0 |
| `arm-none-eabi-gcc 14.2.1` Cortex-M0 | `-mcpu=cortex-m0 -mthumb -O3` | **126** | 3 / 3 / 18 / 30 / 72 (`u128_accum_mul` outlined) |
| `arm-none-eabi-gcc 14.2.1` Cortex-M0 | `-mcpu=cortex-m0 -mthumb -Os` | **12** | 3 (L71) / 3 (L71) / 0 / 0 / 6 (3 each in `u128_accum_mul`, `i128_accum_mul`) |
| `riscv64-unknown-elf-gcc 14.2.0` RV32IM | `-march=rv32im -mabi=ilp32 -O1` or `-O2` | **426** | 243 / 135 / 18 / 30 / 0 (`bgtu; beq; bgtu`, **0 `__muldi3`/`__mulsi3` calls**) |
| `riscv64-unknown-elf-gcc 14.2.0` RV32IM | `-march=rv32im -mabi=ilp32 -O3` | **132** | 3 / 3 / 18 / 30 / 78 |
| `riscv64-unknown-elf-gcc 14.2.0` RV32IM | `-march=rv32im -mabi=ilp32 -Os` | **12** | 3 (L71) / 3 (L71) / 0 / 0 / 6 |
| `powerpc-linux-gnu-gcc 15.2.0` PPC32 | `-O2` | **426** | 243 / 135 / 18 / 30 / 0 (`cmplw; bgt; beq; cmplw; bgt`) |
| `powerpc-linux-gnu-gcc 15.2.0` PPC32 | `-Os` | **12** | 3 (L71) / 3 (L71) / 0 / 0 / 6 |
| `Ubuntu clang 21.1.8` RV32IM | `--target=riscv32-unknown-elf -march=rv32im -mabi=ilp32 -O1/-O2/-Os` | **142** | 81 / 45 / 6 / 10 / 0 (`beq hi32_new, hi32_old` anchored at L65/L70/L126; **0 `__muldi3` calls**) |
| `Ubuntu clang 21.1.8` RV32IM | `--target=riscv32-unknown-elf -march=rv32im -mabi=ilp32 -Oz` | **4** | 1 (L70) / 1 (L70) / 0 / 0 / 2 (1 each in `u128_accum_mul`, `i128_accum_mul`) |

**Representative assembly excerpts in `p521_modinv64_update_de_62` at `-O2` (`src/int128_struct_impl.h:126-127`):**
- `arm-none-eabi-gcc 14.2.1 -mcpu=cortex-m0 -mthumb -O2`:
  ```asm
  movs r2, #1
  cmp  r7, r1        @ compare hi32(lo) vs hi32(r->lo)
  bhi  .L490
  bne  .LCB15199
  bl   .L512         @ compare lo32(lo) vs lo32(r->lo)
  ```
- `riscv64-unknown-elf-gcc 14.2.0 -march=rv32im -mabi=ilp32 -O2` (uses hardware `mul`/`mulhu`, zero soft-multiply calls):
  ```asm
  bgtu t0, a7, .L486
  beq  t0, a7, .L509 @ tie-breaker compares lo32 via bgtu
  li   s1, 0
  ```
- `powerpc-linux-gnu-gcc 15.2.0 -O2`:
  ```asm
  bgt  0, .L600
  beq  0, .L624
  li   3, 0
  ```
- `Ubuntu clang 21.1.8 --target=riscv32-unknown-elf -march=rv32im -mabi=ilp32 -O2`:
  ```asm
  beq  t0, s0, .LBB128_2   @ branches when hi32(r->lo_new) == hi32(r->lo_old) to select sltu on lo32 vs hi32
  ```

**Negative controls (0 carry branches emitted at `src/int128_struct_impl.h:65-71,126-127`):**
- 32-bit targets with 0 branches: `arm-none-eabi-gcc 14.2.1 -mcpu=cortex-m3 -O2` (uses `adcs`/`sbcs`), `Ubuntu clang 21.1.8` on Cortex-M0, PowerPC32, i486, and MIPSEL at `-O2`.
- 64-bit targets with 0 branches: `gcc`/`clang` on x86_64 (`-O0/-Og/-O2/-Os`), RV64 (`-O2`), and `clang` on MIPS64, PowerPC64, PowerPC64LE, s390x, and SPARC64 (`-O2`).

### 4. Dynamic reachability of secret-dependent carry branches in `p521_modinv64`
Every `p521_fe_inv` (called during Jacobian-to-affine conversion for secret key/nonce points) and `p521_scalar_inverse` executes 22 fixed iterations of `p521_modinv64`, performing `1,144` `secp256k1_i128_accum_mul` calls in `update_de_62` and `748` in `update_fg_62` (`1,892` calls per inversion). Measuring the exact branch conditions in our Python model:
- **GCC `r->lo < lo` (64-bit unsigned carry = 1):**
  - Across 10 random mod-`p` inputs: fires `369..422 / 1,144` times in `update_de_62` (~34%) and `192..288 / 748` times in `update_fg_62` (~32%), varying directly with secret operands.
  - Across 5 random mod-`n` inputs: fires `522..551 / 1,144` times in `update_de_62` (~47%) and `210..258 / 748` times in `update_fg_62` (~31%).
- **Clang RV32IM `hi32(r->lo_new) == hi32(r->lo_old)` (`beq`):**
  - Across 10 random mod-`p` inputs: fires `382..475 / 1,144` times in `update_de_62` (~37%) and `243..366 / 748` times in `update_fg_62` (~41%) because many sparse `modulus` limbs and small transition products have zero upper 32 bits, triggering the `beq` tie-breaker at high frequency.
  - Across 5 random mod-`n` inputs: fires `212..230 / 1,144` times in `update_de_62` (~19%) and `253..332 / 748` times in `update_fg_62` (~39%).
  - By contrast, in `p521_fe_mul_inner`/`p521_fe_sqr_inner`, GCC's `r->lo < lo` fires on ~50% of 58x58 accumulations while Clang RV32IM's `beq` fires rarely (~`2^-32` on uniform 58-bit limbs, or deterministically when a limb product has upper 32 bits of `lo` equal to zero).

### 5. Verified remediation
Replacing the 64-bit `<` carry test with 32-bit-halves carry extraction:
```c
uint64_t lo_lo = (r->lo & 0xffffffffULL) + (lo & 0xffffffffULL);
uint64_t lo_hi = (r->lo >> 32) + (lo >> 32) + (lo_lo >> 32);
r->lo = (lo_hi << 32) | (lo_lo & 0xffffffffULL);
hi += lo_hi >> 32;
```
was compiled in a clean-room test harness (`-ffreestanding -std=c89 -O2 -S`) on both `arm-none-eabi-gcc 14.2.1 -mcpu=cortex-m0 -mthumb` and `Ubuntu clang 21.1.8 --target=riscv32-unknown-elf -march=rv32im -mabi=ilp32` and emitted **0 conditional branches** on both targets. Alternatively, if `USE_FORCE_WIDEMUL_INT128_STRUCT` is intended only for 64-bit hosts without native `__int128` (as `src/util.h:335-340` implies for auto-selection), rejecting `SECP256K1_INT128_STRUCT` when `SIZE_MAX <= 0xffffffff` via `STATIC_ASSERT` eliminates the 32-bit hazard at compile time.
