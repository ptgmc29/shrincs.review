---
id: "FND-170781"
type: "finding"
title: "SuperH SH-1 sh-elf-gcc builds lower modinv32, fe_mul, and scalar_mul to branching ___muldi3 and ___mulsi3"
summary: "SuperH SH-1 sh-elf-gcc 13.3 builds (-m1 -O1..-Os) lower p521_modinv32, p521_fe_mul, and p521_scalar_mul to libgcc ___muldi3 (carry branch) and ___mulsi3 (16-bit early exit). Live qemu-sh4 traces show 11,560-insn spread (100/100 traces) in fe_inv and 26,620+ insn gap for scalar_inv(0)."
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
task: "TASK-099263"
lease: "LSE-194505"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml (severity-4): a measurable loss of security margin that keeps the property intact. rbitcoin-org/libsecp521r1 claims constant-time secret handling for p521_scalar_inverse, p521_fe_impl_inv, p521_scalar_mul, and p521_fe_mul (p521/README.md:65-73; PIN-EXT-ext-libsecp521r1 constant_time_claim: true). While p521_scalar_inverse(0) correctly returns 0 without UB or an infinite loop, compiling unmodified p521/src/secp521r1.c with Debian sh-elf-gcc 13.3.0 for 32-bit SuperH SH-1 (-m1 -ml across -O1, -O2, -O3, -Os) lowers every 32x32->64 multiply to libgcc ___muldi3 (which contains a secret-dependent carry branch cmp/hi r0, r12; bf 4e AND calls ___mulsi3 six times per call) and lowers 32x32->32 multiplies in p521_modinv32_update_de_30 to ___mulsi3 directly, where ___mulsi3 executes an early-exit rts shortcut (tst r3, r3; bf hiset) whenever both operands fit in 16 bits, skipping 7 instructions per shortcut. Live execution of the real compiled SuperH ELFs on qemu-sh4 (100/100 verified field inverses, scalar inverses including a=0 -> 0, and scalar products across all builds) measures: (1) p521_scalar_inverse(0) executes 917,411 libgcc instructions vs 944,031-954,252 for 50 random nonzero scalars (a 26,620-36,841 instruction gap distinguishing zero from nonzero, and a 10,221-instruction spread with 50/50 unique traces among nonzero scalars); (2) p521_fe_impl_inv (reached on Schnorr signing and keygen) exhibits an 11,560-instruction spread (939,179-950,739) and 100/100 unique traces; (3) p521_fe_mul (25-bit limbs) exhibits a 147-instruction spread (7/50 distinct traces) via ___mulsi3 hiset; and (4) p521_scalar_mul exhibits a 114-instruction spread (50/50 unique traces). The matched SuperH SH-2 control (-m2 -ml -O2) emits 0 ___muldi3/___mulsi3 calls and 1/20 identical modinv32 traces. Exceeds the 9,083-cycle spread of accepted medium precedent FND-150413. Not high because no silicon trace or key recovery is demonstrated and SH-2+ builds with dmulu.l are unaffected."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1, constant_time_claim: true), although p521_scalar_inverse(0) (p521/src/scalar.h:39, scalar_impl.h:436-444) returns 0 without UB or an infinite loop, compiling with sh-elf-gcc 13.3.0 targeting 32-bit SuperH SH-1 (-m1 -ml across -O1, -O2, -O3, -Os) breaks constant-time execution in p521_scalar_inverse, p521_fe_impl_inv, p521_scalar_mul, and p521_fe_mul because every 32x32->64 multiply lowers to Debian libgcc.a ___muldi3 (which branches on secret carries at cmp/hi r0, r12; bf 4e and invokes ___mulsi3 six times per call) and 32x32->32 multiplies in p521_modinv32_update_de_30 lower directly to ___mulsi3 (which early-exits via tst r3, r3; bf hiset; rts whenever both operands are < 2^16). Live qemu-sh4 execution of the compiled ELFs (100/100 verified inverses and products) measures a 26,620-36,841 instruction gap between p521_scalar_inverse(0) (917,411 insns) and 50 random nonzero scalars (944,031-954,252, 10,221 spread, 50/50 unique traces), an 11,560-instruction spread (939,179-950,739, 100/100 unique traces) in p521_fe_impl_inv, a 147-instruction spread in 25-bit p521_fe_mul, and a 114-instruction spread (50/50 unique traces) in p521_scalar_mul, versus 0 calls and 1/20 identical modinv32 traces on the matched SH-2 (-m2) control."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Compiled unmodified libsecp521r1 headers and secp521r1.c with Debian sh-elf-gcc 13.3.0 (13.3.0-16+8.2+b3) targeting little-endian SuperH SH-1 (-m1 -ml) and SH-2 (-m2 -ml), linked against Debian's /usr/lib/gcc/sh-elf/13/ml/libgcc.a, and executed live under qemu-sh4 10.0.13 (-d in_asm,nochain,exec)."
  - "SH-1 lacks the 32x32->64 dmulu.l/dmuls.l instructions introduced in SH-2; matched SH-2 (-m2) builds emit zero ___muldi3 and zero ___mulsi3 calls and execute a single identical trace across all tested secret inputs."
evidence: "Assembly inspection of unmodified p521/src/secp521r1.c across sh-elf-gcc -m1 -ml (-O1 SHA-256 25d377c5a41f, -O2 c3ca89f9df9f, -O3 e50de9cd856c, -Os ad08ba5eff2e) vs -m2 -ml controls (0 multiply libcalls across all four opt levels) plus disassembly of Debian libgcc.a ___muldi3 and ___mulsi3 (<hiset>), paired with live qemu-sh4 execution via findings/FND-170781/evidence/repro_sh1_mul.py verifying 100/100 exact field inverses, scalar inverses (including a=0 -> 0), and scalar products and measuring 11,560-insn spread (100/100 unique traces) in fe_inv, 26,620-36,841 insn gap for scalar_inv(0) vs 50 nonzero scalars (10,221 spread, 50/50 unique traces), 147-insn spread in fe_mul, and 114-insn spread (50/50 unique traces) in scalar_mul."
evidence_receipts:
  - claim: "sh-elf-gcc 13.3.0 -m1 -ml (-O1..-Os) emits 10-12 ___muldi3 and 2-3 ___mulsi3 calls in secp521r1.c (vs 0 on -m2); Debian libgcc.a ___muldi3 branches on carries (cmp/hi; bf) and calls ___mulsi3 6x, which early-exits (tst; bf hiset; rts) when both operands < 2^16."
    pin_index: 1
    method: "runner"
    result: "supports"
    limitations: "Verified via sh-elf-gcc 13.3.0 assembly and sh-elf-objdump disassembly of Debian libgcc.a."
  - claim: "Live qemu-sh4 execution via findings/FND-170781/evidence/repro_sh1_mul.py (100/100 verified) shows scalar_inv(0)->0 takes 917,411 insns vs 944,031-954,252 for 50 nonzero scalars (10,221 spread, 50/50), fe_inv has 11,560 spread (100/100), fe_mul 147, scalar_mul 114, vs 0 on -m2."
    pin_index: 1
    method: "runner"
    result: "supports"
    limitations: "Executed under qemu-sh4 10.0.13 (-d in_asm,nochain,exec); instruction counts reflect executed SuperH instructions in ___muldi3/___mulsi3 rather than physical SH-1 silicon wall-clock cycles."
  - claim: "p521_scalar_inverse (scalar.h:39, scalar_impl.h:436-444) and p521_fe_impl_inv (field_21x25_impl.h:369-378) invoke p521_modinv32 on secret inputs under the constant-time claim at p521/README.md:65-73."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Verified statically at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.95
prior_art: "Checked all merged PIN-EXT-ext-libsecp521r1 findings, open PRs, and MCP duplicate_check (duplicate: false, highest similarity 0.421). Zero prior findings target SuperH (SH-1/SH-2) or sh-elf-gcc libgcc ___muldi3/___mulsi3. FND-150413 covers AVR libgcc multiplies (9,083-cycle spread); FND-154934 covers RV32I __muldi3; FND-125301 covers Cortex-M0 __aeabi_lmul; FND-170493 covers PA-RISC 1.0 $$mulI; FND-170676 covers OpenRISC __muldi3/__mulsi3. Unlike OpenRISC (where 25-bit p521_fe_mul has 0 spread because bit-32 carries never occur), SuperH SH-1's ___mulsi3 16-bit early-exit shortcut causes even 25-bit p521_fe_mul to leak (147-instruction spread) and produces an 11,560-instruction spread in p521_fe_impl_inv and a 26,620+ instruction gap for p521_scalar_inverse(0)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar.h"
    blob: "164c97e260fc3186ec65b413963686a74d06971b"
    lines: "37-42"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "115-127"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "306-394"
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
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-150413"
  - type: "cites"
    target: "FND-154934"
  - type: "cites"
    target: "FND-125301"
follow_ups:
  - title: "Does SuperH SH-2A/SH-4 sh-elf-gcc emit any secret-dependent branches in 64-bit carry or shift helpers?"
    question: "Although SuperH SH-2 (-m2) eliminates ___muldi3 and ___mulsi3 calls via hardware dmulu.l, do SH-2, SH-2A, or SH-4 sh-elf-gcc builds introduce secret-dependent branches in 64-bit carry/borrow helpers (scalar_impl.h) or 64-bit shifts?"
    why: "Verifies whether upgrading from SH-1 to SH-2/SH-4 restores complete constant-time execution across all scalar and field operations."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Does big-endian sh-elf-gcc -m1 exhibit the same ___mulsi3 early-exit leak in p521_scalar_inverse?"
    question: "When compiling libsecp521r1 for default big-endian SuperH SH-1 (sh-elf-gcc -m1 without -ml) and executing under qemu-sh4eb, does big-endian libgcc ___muldi3/___mulsi3 produce the same 10,000+ instruction timing spread and zero-scalar distinction?"
    why: "Confirms whether the SuperH SH-1 libgcc multiply side channel holds identically across both endianness multilibs shipped with sh-elf-gcc."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
---

# SuperH SH-1 `sh-elf-gcc` builds lower `modinv32`, `fe_mul`, and `scalar_mul` to branching `___muldi3` and `___mulsi3`

## What the text says

`rbitcoin-org/libsecp521r1` states that all secret-dependent operations run in constant time (`p521/README.md:65-73`). On 32-bit builds, `p521_scalar_inverse` (`p521/src/scalar.h:39`, `p521/src/scalar_impl.h:436-444`), `p521_fe_impl_inv` (`p521/src/field_21x25_impl.h:369-378`), `p521_scalar_mul`, and `p521_fe_mul` avoid secret C branches so inversion and multiplication run in fixed time, including when `a = 0`.

## The issue

This finding is about `rbitcoin-org/libsecp521r1`, not the SHRINCS scheme itself. Although `p521_scalar_inverse(0)` correctly returns `0` without UB or an infinite loop, compiling with `sh-elf-gcc` 13.3 for 32-bit SuperH SH-1 (`-m1 -ml` across `-O1`, `-O2`, `-O3`, `-Os`) lowers every `32x32->64` multiply to `libgcc` `___muldi3` (which branches on secret carries and calls `___mulsi3` six times) and lowers `32x32->32` multiplies directly to `___mulsi3`, which takes an early-exit `rts` shortcut whenever both operands fit in 16 bits.

## Does it matter

Yes. Live `qemu-sh4` execution of the compiled SH-1 binaries (100/100 verified inverses and products) shows `p521_scalar_inverse(0)` executes `26,620–36,841` fewer `libgcc` instructions than random nonzero scalars (`917,411` vs `944,031–954,252`, `50/50` unique traces), `p521_fe_impl_inv` varies by `11,560` instructions (`100/100` unique traces), and even 25-bit `p521_fe_mul` varies by `147` instructions, whereas the SH-2 (`-m2`) control has zero variance.

## What would fix it

Implement an explicit branchless 16-bit-split `32x32->64` multiply helper on 32-bit targets lacking hardware widening multiply instructions, or reject `___muldi3`/`___mulsi3` calls on secret paths in CI constant-time checks.

## Words I introduce

- **16-bit early-exit shortcut (`<hiset>`):** The branch `tst r3, r3; bf hiset; rts` inside SuperH `libgcc` `___mulsi3` that returns immediately after a single 16×16 `mulu.w` when both 32-bit operands are `< 2^16`, skipping 7 instructions in `<hiset>`.
- **Carry-branch miss (`0x4a` hit):** Falling through `cmp/hi r0, r12; bf 4e` inside `___muldi3` to add `0x10000` into the high product word (+2 instructions).

## Technical Root Cause & Exact Disassembly

Answering `TASK-099263`: `p521_scalar_inverse` (`p521/src/scalar_impl.h:436-444`) converts `a = 0` to `s = 0`, invokes `p521_modinv32(&s, &p521_const_modinfo_scalar)` for a fixed 43 iterations of 30 divsteps (never looping infinitely or triggering UB), and returns `0`. However, on 32-bit SuperH SH-1 (`sh-elf-gcc 13.3.0 -m1 -ml`), SH-1 lacks the `32×32->64` `dmulu.l`/`dmuls.l` instructions introduced in SH-2, so GCC lowers every `32×32->64` multiply in `p521_modinv32`, `p521_fe_mul_inner`, `p521_fe_sqr_inner`, and `p521_mul_acc` to Debian `libgcc.a` `___muldi3` (which calls `___mulsi3` 6 times per call) and lowers `modinv32_impl.h:311-312` directly to `___mulsi3`:

```asm
; /usr/lib/gcc/sh-elf/13/ml/libgcc.a — ___mulsi3 (called 46,526x per inversion, 2,646x per fe_mul!)
   0: mulu.w  r4, r5               ; low16(a) * low16(b)
   2: mov     r5, r3
   4: swap.w  r4, r2               ; r2 = high16(a) | (low16(a) << 16)
   6: xtrct   r2, r3               ; r3 = (high16(a) << 16) | high16(b)
   8: tst     r3, r3               ; test if BOTH operands fit in 16 bits!
   a: bf      10 <hiset>           ; NOT TAKEN -> early exit!
   c: rts                          ; immediate return (skips 7 instructions in <hiset>!)
   e: sts     macl, r0
  10 <hiset>:                      ; slow path when either operand >= 2^16 (+7 insns)
  10: sts     macl, r0
  12: mulu.w  r2, r5
  14: sts     macl, r1
  16: mulu.w  r3, r4
  18: sts     macl, r2
  1a: add     r1, r2
  1c: shll16  r2
  1e: rts
  20: add     r2, r0

; /usr/lib/gcc/sh-elf/13/ml/libgcc.a — ___muldi3 (called 7,740x per inversion, 624x per scalar_mul)
  46: cmp/hi  r0, r12              ; secret carry out of bit 32?
  48: bf      4e <___muldi3+0x4e>  ; TAKEN: skip 2-instruction carry add
  4a: mov.l   @(...), r1           ; r1 = 0x10000
  4c: add     r1, r11              ; +2 instructions on secret carry
```

## Live `qemu-sh4` Verification & SH-2 Matched Control

Running `python3 findings/FND-170781/evidence/repro_sh1_mul.py --libsecp521r1 <repo>` verifies `100/100` exact field inverses, scalar inverses (including `a = 0 -> 0`), and scalar products across all five builds on `qemu-sh4 10.0.13` (`-d in_asm,nochain,exec`, seed `20261222`):

| Build (`sh-elf-gcc 13.3.0`) | Operation (`n`) | `___muldi3` calls (carries) | `___mulsi3` calls (`<hiset>` hits) | Executed `libgcc` insns (spread) | Distinct traces |
| --- | --- | --- | --- | --- | ---: |
| `-m1 -ml -O1` (`25d377c5a41f`) | `p521_fe_impl_inv` (`20`) | `7,740` (`950–1,347`) | `46,526` (`10,006–11,531`) | `939,606–950,739` (**`11,133`**) | `20 / 20` |
| **`-m1 -ml -O2` (`c3ca89f9df9f`)** | **`p521_fe_impl_inv` (`100`)** | **`7,740` (`781–1,347`)** | **`46,526` (`9,966–11,531`)** | **`939,179–950,739` (`11,560`)** | **`100 / 100`** |
| **`-m1 -ml -O2` (`c3ca89f9df9f`)** | **`p521_scalar_inverse` (`50` nonzero)** | **`7,750` (`694–1,048`)** | **`46,586` (`10,565–11,950`)** | **`944,031–954,252` (`10,221`)** | **`50 / 50`** |
| **`-m1 -ml -O2` (`c3ca89f9df9f`)** | **`p521_scalar_inverse(0)` (`a=0->0`)** | **`7,750` (`166`)** | **`46,586` (`6,913`)** | **`917,411` (`-26,620`..`-36,841` vs nonzero!)** | **`1 / 1`** |
| `-m1 -ml -O2` (`c3ca89f9df9f`) | `p521_fe_mul` (`50`) | `441` (`0–0`) | `2,646` (`861–882`) | `55,419–55,566` (**`147`**) | `7 / 50` |
| `-m1 -ml -O2` (`c3ca89f9df9f`) | `p521_scalar_mul` (`50`) | `624` (`9–66`) | `3,744` (`1,056–1,056`) | `77,298–77,412` (**`114`**) | `50 / 50` |
| `-m1 -ml -O3` (`e50de9cd856c`) | `p521_fe_impl_inv` (`20`) | `7,740` (`950–1,347`) | `46,526` (`10,006–11,531`) | `939,606–950,739` (**`11,133`**) | `20 / 20` |
| `-m1 -ml -Os` (`ad08ba5eff2e`) | `p521_fe_impl_inv` (`20`) | `7,740` (`950–1,347`) | `46,526` (`10,006–11,531`) | `939,606–950,739` (**`11,133`**) | `20 / 20` |
| **Control: `-m2 -ml -O2` (`3c953ffabab3`)** | **`p521_fe_impl_inv` (`20`)** | **`0`** | **`0`** | **`6,263` fixed TB visits (`0`)** | **`1 / 20`** |

Because `p521_fe_impl_inv` is reached during `p521_ge_impl_set_gej` in `secp521r1_schnorrsig_sign`, `secp521r1_ec_pubkey_create`, `secp521r1_keypair_create`, `secp521r1_hd_derive_priv`, and Silent Payments — and `p521_fe_mul` and `p521_scalar_mul` execute on secret point coordinates, keys, and nonces — SuperH SH-1 builds break constant-time execution across all core curve operations.
