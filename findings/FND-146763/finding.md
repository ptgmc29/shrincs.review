---
id: "FND-146763"
type: "finding"
title: "Clang lowers p521_ecmult_const_table_get window scan to secret-dependent branches on 32-bit PowerPC"
summary: "Answers LEAD-auto-GRV-074437-2: removing volatile from negative (ecmult_const_impl.h:43) adds 0 branches on x86_64/AArch64 (GCC/Clang -O2/-O3), but unmodified code emits secret-dependent bc 12, 2 on (int)(m == index) at L52 under default Clang PPC32 -O2, -O3 (15 unrolled), and -Os."
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-932556"
lease: "LSE-167140"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Rated low under policy/severity.yaml, matching accepted compiler-lowering timing findings FND-142055, FND-139226, and FND-139327: breaks the documented constant-time Hamburg 5-bit ecmult_const guarantee (p521/README.md:65-71 and ecmult_const_impl.h:78-79) on default Clang 21.1.8 32-bit PowerPC builds at -O2, -O3 (15 unrolled branches), and -Os without scalar blinding, executing 1,575 secret-dependent branches per call in Silent Payments and key-tweak paths and exposing 420/525 unblinded window bits to a local timing or branch-predictor observer."
claim: "Answering LEAD-auto-GRV-074437-2 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1): removing volatile from negative at p521/src/ecmult_const_impl.h:43 introduces 0 non-loop branches in L41-58 under GCC 15.2.0 and Clang 21.1.8 at -O2/-O3 on x86_64 and AArch64 (because p521_fe_impl_cmov retains its own volatile int vflag = flag at field_9x58_impl.h:341 and field_21x25_impl.h:264). However, on the unmodified pinned source with volatile unsigned int negative intact, ecmult_const_impl.h:52 evaluates the unbarriered comparison (int)(m == index) before p521_fe_impl_cmov stores into volatile vflag (verified in LLVM IR: icmp eq i32 -> zext i1 to i32 -> store volatile i32). Under Ubuntu Clang 21.1.8 for default 32-bit PowerPC without isel (--target=powerpc-linux-gnu), that equality lowers to cmpw/cmpwi; li 1; bc 12, 2; li 0 at -O2 (1 branch in the m=1..15 loop, clang_ppc32_O2.s:119342-119360), at -O3 (15 unrolled cmpwi + bc 12, 2 branches for m=1..15, clang_ppc32_O3.s:141003-141023), and at -Os on both the 21x25 default backend (clang_ppc32_Os.s:73568-73586) and the 9x58 struct backend (-DUSE_FORCE_WIDEMUL_INT128_STRUCT), whereas -mcpu=e500 -Os emits branchless isel. Because p521_ecmult_const applies no scalar blinding (s = (q + 2^525 - 1)/2 mod n across 105 5-bit windows), bc 12, 2 executes 1,575 times per call across in-scope Silent Payments (p521_sp_create_shared_secret, silentpayments/main_impl.h:76) and key-tweak (eckey_impl.h:135) paths, revealing all 105 unblinded 4-bit window magnitudes (420/525 bits of s), contradicting p521/README.md:65-71 while CI runs no 32-bit PowerPC or PowerPC CTIMETESTS job."
targets:
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Verified read-only at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) via compile-only assembly (-ffreestanding -std=c89 -g -S) and LLVM IR (-emit-llvm -S) with Ubuntu Clang 21.1.8 and GCC 15.2.0 plus two independent clean-room stdlib python3 -I scripts; no upstream C code or compiled binary was executed."
  - "Applies to Clang builds targeting 32-bit PowerPC CPUs without isel (default --target=powerpc-linux-gnu at -O2, -O3, and -Os on 21x25, plus -Os on 9x58 struct); x86_64, AArch64, PowerPC e500 (isel), PowerPC64, s390x, SPARC, MIPS, Cortex-M0, and GCC PPC32 compile L52 branchlessly."
evidence: "Two independent clean-room stdlib python3 -I scripts agree completely: (1) check_m1.py verifies commit 5576d1da and 5/5 git blob SHAs, verifies 7 compile-only no-volatile builds (0 branches on x86_64/aarch64 GCC/Clang -O2/-O3; 1 bc 12, 2 on ppc32 -O2), checks 29 unmodified compile-only builds confirming bc 12, 2 at ecmult_const_impl.h:52 on default powerpc-linux-gnu -O2 (1), -O3 (15 unrolled), -Os (1), -Os struct (1), and -mcpu=7400 -O2/-Os (1) vs isel on -mcpu=e500 -Os and 0 on x86_64/aarch64/gcc/ppc64/s390x/sparc/mips/thumbv6m, confirms icmp eq -> zext i1 -> store volatile in ppc32_O2.ll LLVM IR, and proves a clean-room volatile XOR-zero-test helper emits 0 bc branches at -O2/-O3/-Os; (2) check_m2.py verifies the Hamburg 5-bit recoding identity over 1,000 random P-521 scalars + boundaries (q=0,1,2,n-1; 1,575 bc executions and 420 unblinded bits per call; deterministic witness q=1 vs q=2 diverges at 49/105 windows starting at group 104: 15 vs 14; 1,000/1,000 unique traces), audits both in-scope callers (eckey_impl.h:135, silentpayments/main_impl.h:76) and ctime_tests.c:136 / ci.yml:537-554."
finder_confidence: 0.97
prior_art: "Directly answers terminal follow-up ticket LEAD-auto-GRV-074437-2 (raised in GRV-074437). Distinct from accepted FND-142055 (field_21x25_impl.h:126 normalizes_to_zero), FND-139226 (int128_struct_impl.h), FND-139327/FND-143618 (scalar_impl.h:218,230-231), FND-139340/FND-141513/FND-143612 (scalar_impl.h addc/subb), and our separate p521_ecmult_gen comb scan check (ecmult_gen_impl.h:87, which covers p521_ge_storage_cmov in blinded k*G rather than unblinded Hamburg k*P at default -O2/-O3). Checked upstream/main findings/ via git grep and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "41-58"
    symbol: "p521_ecmult_const_table_get"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L41-L58"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "77-115"
    symbol: "p521_ecmult_const"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L77-L115"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "262-272"
    symbol: "p521_fe_impl_cmov (21x25)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L262-L272"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "339-349"
    symbol: "p521_fe_impl_cmov (9x58)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L339-L349"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "131-139"
    symbol: "ecmult_const Valgrind ctime_tests block"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L131-L139"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "65-71"
    symbol: "Constant-time secret paths claim"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L65-L71"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-074437"
    note: "Source record that raised terminal follow-up question LEAD-auto-GRV-074437-2 answered here."
  - type: "cites"
    target: "FND-142055"
    note: "Distinct prior 32-bit PowerPC no-isel Clang branch finding in field_21x25_impl.h:126 normalizes_to_zero."
---

## What the text says

`p521/README.md` (lines 65-71) and `p521/src/ecmult_const_impl.h` (lines 78-79) document `p521_ecmult_const` as constant-time in the secret scalar `q` with no `q`-dependent branches. `p521_ecmult_const_table_get` (lines 41-58) stores the window sign in `volatile unsigned int negative` (line 43) and loops over `m = 1..15` calling `p521_fe_cmov(..., (int)(m == index))` (lines 51-54).

## The issue

Removing `volatile` from `negative` at line 43 adds zero branches on `x86_64` and `AArch64` under GCC 15.2.0 and Clang 21.1.8 (`-O2`, `-O3`), because `p521_fe_impl_cmov` keeps its own `volatile int vflag = flag;` (`p521/src/field_21x25_impl.h:264`, `p521/src/field_9x58_impl.h:341`). However, on the unmodified source, `(int)(m == index)` at line 52 is evaluated before `vflag`. Under default Clang 21.1.8 for 32-bit PowerPC without `isel`, line 52 lowers to `cmpw`/`cmpwi; li 1; bc 12, 2; li 0` at `-O2`, `-O3` (15 unrolled branches), and `-Os` (both `21x25` and `9x58` backends).

## Does it matter

Yes on 32-bit PowerPC Clang builds: `p521_ecmult_const` uses no scalar blinding and runs on secret scalars in Silent Payments shared-secret derivation (`p521/src/modules/silentpayments/main_impl.h:76`) and key tweaking (`p521/src/eckey_impl.h:135`). The branch executes 1,575 times per call across 105 windows, exposing all 420 unblinded magnitude bits of the recoded scalar to a local timing observer.

## What would fix it

Replace bare `(int)(m == index)` at `p521/src/ecmult_const_impl.h:52-53` with a pre-comparison constant-time equality helper that barriers `m ^ index` before arithmetic zero-testing. Compile-only checks confirm zero `bc` branches at `-O2`, `-O3`, and `-Os` on default 32-bit PowerPC.

## Words I introduce

- **Hamburg 5-bit recoding**: Representing a secret scalar `q` deterministically as `s = (q + 2^525 - 1)/2 mod n` sliced into 105 5-bit windows `(negative, index)` with `index in [0, 15]` and no scalar blinding.
- **`isel` (integer select)**: A PowerPC conditional-move instruction absent on baseline 32-bit PowerPC (`-mcpu=ppc`), causing Clang to lower unbarriered `zext(icmp eq)` to a conditional branch `bc 12, 2`.

## Detailed technical verification

This report answers terminal follow-up `LEAD-auto-GRV-074437-2` (raised in `GRV-074437`, `TASK-932556`) against `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`). All verification was read-only and compile-only (`-ffreestanding -std=c89 -g -S` and `-emit-llvm -S`); no upstream C code or compiled binary was executed.

### 1. Answer to the `volatile unsigned int negative` question (Method 1: `check_m1.py`)

- Removing `volatile` from `negative` at `p521/src/ecmult_const_impl.h:43` in a clean-room compile-only copy yields **0 non-loop branches in lines 41-58** across GCC 15.2.0 (`x86_64`, `-O2`/`-O3`) and Clang 21.1.8 (`x86_64` and `aarch64`, `-O2`/`-O3`): `index = ((0U - negative) ^ bits) & 15` lowers to straight-line shift/sub/xor/and, and `p521_fe_impl_cmov` at `L52`, `L53`, `L56` retains its own `volatile int vflag = flag;` (`field_9x58_impl.h:341`, `field_21x25_impl.h:264`). Thus removing `volatile` from `L43` does not introduce branches on `x86_64` or `AArch64` under these compilers.

### 2. Unmodified pinned source already branches at `L52` on default Clang PPC32 (Method 1: `check_m1.py`)

- Even with `volatile unsigned int negative` kept intact at `L43`, `ecmult_const_impl.h:52` evaluates `(int)(m == index)` **before** `p521_fe_impl_cmov` stores `flag` into `volatile int vflag`.
- LLVM IR (`clang --target=powerpc-linux-gnu -O2 -S -emit-llvm`) confirms `icmp eq i32` -> `zext i1 to i32` -> `store volatile i32` inside `@p521_ecmult_const_table_get`.
- Across 29 unmodified compile-only builds (5/5 git blob SHAs verified):
  - `clang --target=powerpc-linux-gnu -O2`: `cmpw 7, 25; li 10, 1; bc 12, 2, .LBB135_3; li 10, 0` (`clang_ppc32_O2.s:119342-119360`) -> **1 secret-dependent branch** inside the `m = 1..15` loop.
  - `clang --target=powerpc-linux-gnu -O3`: fully unrolled `m = 1..15` -> **15 explicit secret-dependent branches** (`cmpwi 24, 1; li 25, 1; bc 12, 2, .LBB137_2; li 25, 0`, etc., `clang_ppc32_O3.s:141003-141023`).
  - `clang --target=powerpc-linux-gnu -Os` (`21x25` default): `cmpw 7, 25; li 10, 1; bc 12, 2, .LBB151_3; li 10, 0` (`clang_ppc32_Os.s:73568-73586`) -> **1 secret-dependent branch**.
  - `clang --target=powerpc-linux-gnu -Os -DUSE_FORCE_WIDEMUL_INT128_STRUCT` (`9x58` backend): **1 `bc 12, 2` branch**.
  - `clang --target=powerpc-linux-gnu -mcpu=7400` at `-O2` and `-Os`: **1 `bc 12, 2` branch** each.
  - **Control (`-mcpu=e500 -Os`, which has `isel`)**: emits branchless `isel` (`0` branches at `L52`).
  - **Branchless targets (`0` branches at `L52`)**: `x86_64` (GCC/Clang `-O2/-O3/-Os`), `aarch64` (Clang `-O2/-O3/-Os`), `powerpc-linux-gnu-gcc` (`-O2/-Os`), `powerpc64`/`powerpc64le`, `s390x`, `sparc`, `mips`, `thumbv6m`.
- **Fix verification**: A clean-room C89 helper `volatile uint32_t d = a ^ b; uint32_t x = d; return (int)(((x | (0U - x)) >> 31) ^ 1U);` compiles under `clang --target=powerpc-linux-gnu` at `-O2`, `-O3`, and `-Os` with **`0` `bc` conditional branches**.

### 3. Unblinded Hamburg leakage, callers, and CI gap (Method 2: `check_m2.py`)

- From `p521/src/ecmult_const_impl.h:34-39`, `P521_CONST_GROUP_SIZE = 5`, `P521_CONST_GROUPS = 105`, `P521_CONST_BITS = 525`, and `P521_CONST_TABLE_SIZE = 16`.
- `p521_ecmult_const` applies **no scalar blinding**: `s = (q + 2^525 - 1)/2 mod n` is deterministic. Over 1,000 random P-521 scalars plus `q in {0, 1, 2, n - 1}`, the Hamburg identity `sum (2*bits_w - 31) * 2^(5*w) == q (mod n)` holds 1,000/1,000 times, executing `bc 12, 2` `105 * 15 = 1,575` times per call (`0` taken when `index == 0`, unique `m == index` taken when `index in 1..15`), exposing all `105 * 4 = 420` unblinded magnitude bits of `s`.
- Deterministic witness: `q = 1` vs `q = 2` diverge at `49/105` windows (starting at group 104: `index = 15` vs `14`; group 51: `10` vs `5`; group 50: `12` vs `8`; group 49: `14` vs `11`), and 1,000/1,000 random scalars yield 1,000 distinct branch traces.
- **In-scope production callers**: `p521/src/modules/silentpayments/main_impl.h:76` (`p521_sp_create_shared_secret`, invoked by both sender output creation and recipient output scanning) and `p521/src/eckey_impl.h:135` (`p521_eckey_pubkey_tweak_mul`).
- **CI gap**: `p521/src/ctime_tests.c:131-139` exercises `p521_ecmult_const` under Valgrind on `x86_64`/`i686`/`arm64`, while `.github/workflows/ci.yml:537-554` runs only `ppc64le_debian` (`WITH_VALGRIND: 'no'`, `CTIMETESTS: 'no'`) and zero 32-bit `powerpc-linux-gnu` jobs.
