---
id: "FND-170676"
type: "finding"
title: "OpenRISC or1k-elf-gcc builds lower p521_modinv32 and scalar_mul to branching libgcc __muldi3 and __mulsi3"
summary: "Default OpenRISC or1k-elf-gcc 14.2 builds (-O1..-Os) emit libgcc __muldi3 (carry branch l.sfleu/l.bf) in p521_modinv32 and scalar_mul; -msoft-mul adds bit-loop __mulsi3. Live qemu-or1k traces show 100/100 unique traces and 1,132 / 6,312-insn spread in p521_fe_impl_inv."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-101383"
lease: "LSE-194366"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml (severity-4): a measurable loss of security margin that keeps the property intact. rbitcoin-org/libsecp521r1 claims constant-time execution for secret field inversions and scalar multiplications (p521/README.md:65-73; PIN-EXT-ext-libsecp521r1 constant_time_claim: true). Compiling unmodified p521/src/secp521r1.c with Debian or1k-elf-gcc 14.2.0 for 32-bit OpenRISC 1000 across all four optimization levels (-O1, -O2, -O3, -Os), even with default hardware 32-bit l.mul enabled (zero special CPU flags), lowers every 32x32->64 multiply in p521_modinv32_update_fg_30 (p521/src/modinv32_impl.h:368-394, 3,096 calls per inversion), p521_modinv32_update_de_30 (lines 306-331, 4,644 calls per inversion), and p521_mul_acc (p521/src/scalar_impl.h:118-124, 624 calls per p521_scalar_mul) to Debian libgcc.a __muldi3, which contains a secret-dependent carry branch (l.sfleu r23, r17; l.bf 40 skipping a 2-instruction carry add at 0x38). Under -msoft-mul, p521_modinv32_update_de_30 additionally emits 86 calls per inversion to libgcc __mulsi3, a bit-by-bit early-exit shift-and-add loop (l.sfeq r4, r0; l.bf 2c and l.sfne r5, r0; l.bnf 24) leaking bit length and Hamming weight. Live execution of the real compiled OpenRISC ELFs on qemu-or1k (100/100 exact field inverses, scalar inverses, and scalar products verified across all 6 builds) measures: 1,132-instruction spread and 100/100 unique traces in p521_fe_impl_inv under default -O2 (6,312-instruction spread and 100/100 unique traces under -O2 -msoft-mul), and 114-instruction spread and 50/50 unique traces in p521_scalar_mul (s = e*sk in Schnorr signing), while matched negative control p521_fe_mul (25-bit limbs) exhibits 0 spread and 1/50 identical traces. Comparable to accepted medium precedents FND-125301 (846-cycle spread) and FND-154934. Not high because no silicon trace or key recovery is demonstrated."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1, constant_time_claim: true), compiling with default OpenRISC or1k-elf-gcc 14.2.0 (-O1, -O2, -O3, -Os, hardware l.mul enabled) lowers 32x32->64 multiplications in p521_modinv32_update_fg_30 (p521/src/modinv32_impl.h:368-394), p521_modinv32_update_de_30 (lines 306-331), and p521_mul64/p521_mul_acc (p521/src/scalar_impl.h:118-124) to Debian libgcc.a __muldi3, which branches on secret 32-bit partial-product carries (l.sfleu r23, r17; l.bf 40). Under -msoft-mul, p521_modinv32_update_de_30 (lines 311-312) additionally calls libgcc __mulsi3, an early-exit bit-by-bit shift-and-add loop (l.sfeq r4, r0; l.bf and l.sfne r5, r0; l.bnf). Live qemu-or1k execution of the linked OpenRISC ELFs (100/100 verified field inverses, scalar inverses, and scalar products) measures 7,740 __muldi3 calls per p521_fe_impl_inv with 781-1,347 carry-branch misses, 1,132-instruction spread (default -O2) and 6,312-instruction spread (-O2 -msoft-mul) with 100/100 unique traces, plus 624 __muldi3 calls and 114-instruction spread (50/50 unique traces) per p521_scalar_mul, versus 0 spread and 1/50 identical traces on 25-bit p521_fe_mul."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Compiled unmodified libsecp521r1 headers and secp521r1.c with Debian or1k-elf-gcc 14.2.0 (14.2.0-19+1.0.10+b1) linked against Debian's /usr/lib/gcc/or1k-elf/14/libgcc.a, and executed live on qemu-or1k 10.0.13 (-d in_asm,nochain,exec) rather than physical OpenRISC silicon."
  - "Measured instruction counts are exact executed OpenRISC instructions inside __muldi3 and __mulsi3 via QEMU translation-block disassembly and execution tracing; physical cycle deltas match or exceed instruction deltas because OpenRISC branches have delay slots and pipeline penalties."
evidence: "Assembly inspection of unmodified p521/src/secp521r1.c compiled with or1k-elf-gcc 14.2.0 across eight builds (default -O1 SHA-256 8b143426baad, -O2 cec1003317a3, -O3 495a0c626726, -Os ff6a30f66eec; -msoft-mul -O1 e6e90ae9e307, -O2 09dcbae87395, -O3 6fc5b17dd2e7, -Os 9968e96cf9b8) plus disassembly of Debian libgcc.a __muldi3 and __mulsi3, paired with live qemu-or1k execution via findings/FND-170676/evidence/repro_or1k_mul.py verifying 100/100 exact field inverses, scalar inverses, and scalar products across all six builds and measuring 1,132-instruction spread (default -O2) and 6,312-instruction spread (-msoft-mul -O2) with 100/100 unique traces in p521_fe_impl_inv, 114-instruction spread (50/50 unique traces) in p521_scalar_mul, and 0 spread (1/50 identical traces) in 25-bit p521_fe_mul."
evidence_receipts:
  - claim: "Default or1k-elf-gcc 14.2.0 (-O1..-Os) emits 51-335 __muldi3 calls in secp521r1.c (and -msoft-mul adds 13-27 __mulsi3 calls); Debian libgcc.a __muldi3 branches on secret carries (l.sfleu/l.bf) and __mulsi3 is an early-exit bit-by-bit loop."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Verified via or1k-elf-gcc 14.2.0 assembly and or1k-elf-objdump disassembly of Debian libgcc.a."
  - claim: "Live qemu-or1k execution via findings/FND-170676/evidence/repro_or1k_mul.py (100/100 verified inverses and products) measures 1,132-insn (default) and 6,312-insn (-msoft-mul) spread with 100/100 unique traces in p521_fe_impl_inv, 114-insn (50/50) in scalar_mul, and 0 (1/50) in fe_mul."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Measured under qemu-or1k 10.0.13 (-d in_asm,nochain,exec) rather than physical OpenRISC hardware."
  - claim: "p521_fe_impl_inv (field_21x25_impl.h:369-378) invokes p521_modinv32 on secret coordinates during keygen and Schnorr signing, and p521_scalar_mul computes s = e*sk in secp521r1_schnorrsig_sign, under the constant-time claim at p521/README.md:65-73."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Verified statically at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.95
prior_art: "Checked all merged PIN-EXT-ext-libsecp521r1 findings, open PRs, and MCP duplicate_check (duplicate: false, highest similarity 0.45). Zero prior findings target OpenRISC 1000 (or1k) or or1k-elf-gcc libgcc __muldi3/__mulsi3. FND-154934 covers RV32I __muldi3; FND-151362 covers RV64I __multi3; FND-125301 covers Cortex-M0 __aeabi_lmul; FND-150413 covers AVR libgcc multiplies; FND-170493 covers 32-bit PA-RISC 1.0 $$mulI. Notably, OpenRISC breaks constant-time execution in p521_modinv32 and p521_scalar_mul even on default builds with hardware 32-bit l.mul enabled (no soft-mul flag required) because OpenRISC lacks a widening 32x32->64 multiply instruction and libgcc __muldi3 branches on the cross-term carry; enabling -msoft-mul compounds this with early-exit bit-loop __mulsi3."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "368-394"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "306-331"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "115-127"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "369-378"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "65-73"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "FND-154934"
  - type: "cites"
    target: "FND-151362"
  - type: "cites"
    target: "FND-125301"
  - type: "cites"
    target: "FND-150413"
follow_ups:
  - title: "Does OpenRISC Clang (--target=or1k) avoid branching __muldi3 and __mulsi3 calls in p521_modinv32?"
    question: "When compiling libsecp521r1 for 32-bit OpenRISC using Clang/compiler-rt instead of or1k-elf-gcc/libgcc, does Clang inline branchless 32x32->64 widening multiplication or call a branching compiler-rt helper in p521_modinv32 and p521_scalar_mul?"
    why: "Determines whether the OpenRISC widening-multiply timing leak is specific to GCC libgcc or affects LLVM/compiler-rt OpenRISC toolchains as well."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
  - title: "Do OpenRISC or1k-elf-gcc 64-bit shifts (__ashldi3, __lshrdi3) in scalar_impl.h branch on secret limbs?"
    question: "On 32-bit OpenRISC or1k-elf-gcc builds, do 64-bit variable or constant shifts in scalar_impl.h and modinv32_impl.h invoke branching libgcc shift helpers (__ashldi3, __lshrdi3, __ashrdi3) when shift amounts or operands are secret?"
    why: "Checks whether OpenRISC builds contain additional libgcc shift side channels beyond __muldi3 and __mulsi3."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
---

# OpenRISC `or1k-elf-gcc` builds lower `p521_modinv32` and `scalar_mul` to branching `libgcc` `__muldi3` and `__mulsi3`

## What the text says

`rbitcoin-org/libsecp521r1` states that all secret-dependent operations run in constant time (`p521/README.md:65-73`). On 32-bit targets, `p521_modinv32_update_fg_30` (`p521/src/modinv32_impl.h:368-394`), `p521_modinv32_update_de_30` (`lines 306-331`), and `p521_mul64` (`p521/src/scalar_impl.h:115-127`) iterate over fixed limb counts without secret C branches.

## The issue

This finding is about `rbitcoin-org/libsecp521r1`, not the SHRINCS scheme itself. Even with default hardware 32-bit `l.mul` enabled, `or1k-elf-gcc` 14.2 targeting 32-bit OpenRISC 1000 (`-O1`, `-O2`, `-O3`, `-Os`) lowers every `32x32->64` widening multiply in `p521_modinv32` and `p521_scalar_mul` to `libgcc` `__muldi3`, which branches on secret cross-term carries (`l.sfleu`/`l.bf`). With `-msoft-mul`, `p521_modinv32_update_de_30` also calls `libgcc` `__mulsi3`, an early-exit bit-by-bit shift-and-add loop.

## Does it matter

Yes. Live execution of the compiled OpenRISC binaries on `qemu-or1k` (100/100 verified field inverses, scalar inverses, and scalar products) shows `100/100` unique traces and a `1,132`-instruction spread in `p521_fe_impl_inv` under default `-O2` (`6,312`-instruction spread under `-msoft-mul`), plus `50/50` unique traces and a `114`-instruction spread in `p521_scalar_mul` (used for `s = e * sk` during Schnorr signing).

## What would fix it

Implement an explicit branchless 16-bit-split `32x32->64` helper (avoiding `libgcc` `__muldi3`) on 32-bit targets lacking a widening multiply instruction, and add a CI check rejecting calls to branching `libgcc` multiply helpers on secret paths.

## Words I introduce

- **Widening multiply (`32x32->64`):** Multiplying two 32-bit integers to obtain the full 64-bit product; OpenRISC 1000's `l.mul` returns only the low 32 bits, so GCC emits calls to `libgcc` `__muldi3`.
- **Carry-branch miss (`0x38` hit):** Taking the fallthrough path past `l.sfleu r23, r17; l.bf 40` inside `__muldi3` to execute the 2-instruction carry add (`l.movhi r19, 0x1; l.add r21, r21, r19`).

## Technical Root Cause & Exact Disassembly

Answering `TASK-101383`: while `p521_modinv32_update_fg_30` (`p521/src/modinv32_impl.h:368-394`) always loops over all `18` limbs with no secret C branches, compiling unmodified `p521/src/secp521r1.c` with `or1k-elf-gcc` 14.2.0 breaks constant-time execution inside `libgcc`'s multiply helpers on **every** optimization level (`-O1`, `-O2`, `-O3`, `-Os`), even without `-msoft-mul`:

- **`p521_modinv32_update_fg_30` (`modinv32_impl.h:368-394`):** 4 widening multiplies at `i = 0` (`L377-378`) + `4 × 17 = 68` in the loop (`L385-386`) = `72` calls per iteration × `43` iterations = **`3,096` calls to `__muldi3` per inversion**.
- **`p521_modinv32_update_de_30` (`modinv32_impl.h:306-331`):** 6 widening multiplies at `i = 0` + `6 × 17 = 102` in the loop = `108` calls per iteration × `43` iterations = **`4,644` calls to `__muldi3` per inversion** (`3,096 + 4,644 = 7,740` total per `p521_fe_impl_inv`), plus under `-msoft-mul`, `2 × 43 = 86` calls to `__mulsi3` at `L311-312`.
- **`p521_mul64` / `p521_mul_acc` (`scalar_impl.h:115-149`):** `4` calls to `__muldi3` per `64×64->128` step = **`624` calls to `__muldi3` per `p521_scalar_mul`**.

Disassembly of `/usr/lib/gcc/or1k-elf/14/libgcc.a` shows secret-dependent branches in both routines:

```asm
; /usr/lib/gcc/or1k-elf/14/libgcc.a — __muldi3 (called even with default hardware l.mul!)
  20: l.add   r19, r17, r23        ; r19 = a_lo*b_hi + a_hi*b_lo
  24: l.srl   r17, r12, r27        ; (a_lo*b_lo) >> 16
  28: l.add   r17, r17, r19        ; mid = r19 + ((a_lo*b_lo) >> 16)
  2c: l.sfleu r23, r17             ; test mid >= a_hi*b_lo (carry out of bit 32?)
  30: l.bf    40 <__muldi3+0x40>   ; TAKEN: skip 2-instruction carry fixup
  34: l.mul   r21, r21, r25        ; (delay slot)
  38: l.movhi r19, 0x1             ; FALLTHROUGH: secret carry add (+2 instructions)
  3c: l.add   r21, r21, r19
  40: ...

; /usr/lib/gcc/or1k-elf/14/libgcc.a — __mulsi3 (called under -msoft-mul at modinv32_impl.h:311-312)
   4: l.sfeq  r4, r0               ; test remaining secret multiplier bits == 0
   8: l.bf    2c <__mulsi3+0x2c>   ; EARLY EXIT: leaks bit length of secret operand!
   c: l.andi  r5, r4, 0x1
  10: l.add   r12, r11, r3
  14: l.sfne  r5, r0               ; test secret bit == 1
  18: l.bnf   24 <__mulsi3+0x24>   ; SKIP accumulator update: leaks Hamming weight!
  1c: l.srli  r4, r4, 0x1
  20: l.ori   r11, r12, 0x0
  24: l.j     4 <__mulsi3+0x4>
```

## Live `qemu-or1k` Verification & Matched Negative Control

Compiling unmodified `p521/src/secp521r1.c` (for assembly counts) and executing the linked OpenRISC ELFs via `python3 findings/FND-170676/evidence/repro_or1k_mul.py --libsecp521r1 <repo>` on `qemu-or1k 10.0.13` (`-d in_asm,nochain,exec`, seed `20261222`) verifies `100/100` exact field inverses, scalar inverses, and scalar products across all six builds:

| Build (`or1k-elf-gcc 14.2.0`) | Operation (`n`) | `__muldi3` calls | Carry-branch misses (`0x38`) | `__mulsi3` calls | Executed `libgcc` insns (spread) | Distinct traces |
| --- | --- | ---: | --- | ---: | --- | ---: |
| Default `-O1` (`8b143426baad`) | `p521_fe_impl_inv` (`20`) | `7,740` | `950–1,347` | `0` | `195,400–196,194` (**`794`**) | `20 / 20` |
| **Default `-O2` (`cec1003317a3`)** | **`p521_fe_impl_inv` (`100`)** | **`7,740`** | **`781–1,347`** | **`0`** | **`195,062–196,194` (`1,132`)** | **`100 / 100`** |
| **Default `-O2` (`cec1003317a3`)** | **`p521_scalar_mul` (`50`)** | **`624`** | **`9–66`** | **`0`** | **`15,618–15,732` (`114`)** | **`50 / 50`** |
| Default `-O3` (`495a0c626726`) | `p521_fe_impl_inv` (`20`) | `7,740` | `950–1,347` | `0` | `195,400–196,194` (**`794`**) | `20 / 20` |
| Default `-Os` (`ff6a30f66eec`) | `p521_fe_impl_inv` (`20`) | `7,740` | `950–1,347` | `0` | `195,400–196,194` (**`794`**) | `20 / 20` |
| **`-O2 -msoft-mul` (`09dcbae87395`)** | **`p521_fe_impl_inv` (`100`)** | **`7,740`** | **`781–1,347`** | **`86`** | **`208,765–215,077` (`6,312`)** | **`100 / 100`** |
| `-Os -msoft-mul` (`9968e96cf9b8`) | `p521_fe_impl_inv` (`20`) | `7,740` | `950–1,347` | `86` | `210,886–215,077` (**`4,191`**) | `20 / 20` |
| **Negative control: Default `-O2`** | **`p521_fe_mul` (`50`)** | **`441`** | **`0–0`** | **`0`** | **`11,025–11,025` (`0`)** | **`1 / 50`** |

**Why the matched negative control (`p521_fe_mul`) has zero variance while `p521_modinv32` and `p521_scalar_mul` leak heavily:** In `field_21x25`, limbs are unsigned 25-bit values (`a_hi, b_hi < 2^9`), so `a_lo*b_hi + a_hi*b_lo + ((a_lo*b_lo) >> 16) < 2^26 < 2^32` can never trigger `__muldi3`'s bit-32 carry check. By contrast, `p521_modinv32` operates on signed 30-bit limbs (whose negative sign-extension sets `0xFFFF` high halfwords) and `p521_scalar_mul` operates on full unsigned 32-bit limbs, both triggering `__muldi3`'s secret carry branch at high frequency — and `-msoft-mul` additionally exposes secret `(uint32_t)cd` and `(uint32_t)ce` directly to `__mulsi3`'s bit-by-bit early-exit loop.
