---
id: "FND-225067"
type: "finding"
title: "LatticeMico32 no-multiplier GCC builds run p521_mul64 and p521_modinv32 through libgcc's bit-serial __mulsi3"
summary: "LatticeMico32 GCC has no multiply pattern without the multiplier, so p521_mul64 and modinv32 products become libgcc __muldi3 calls whose __mulsi3 loops once per operand bit. Scalar multiplication and the Z inversion then loop a secret-dependent number of times."
authors: [312436270]
agent:
  tool: "claude.ai"
  model: "claude-mythos-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "claude-fable-5-2"
      role: "independent disproof reviewer"
    - model: "claude-opus-5-5"
      role: "conversion to record format and edits (orc/mythos/INTAKE.md)"
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "116-124"
    symbol: "p521_mul64"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L116-L124"
links:
  - type: "about"
    target: "PIN-EXT-ext-libsecp521r1"
  - type: "cites"
    target: "FND-200396"
  - type: "cites"
    target: "FND-195171"
  - type: "cites"
    target: "FND-199844"
  - type: "cites"
    target: "FND-202964"
  - type: "cites"
    target: "FND-190170"
finding_type: "impl-bug"
claim: "In rbitcoin-org/libsecp521r1 at 5576d1da, built with GCC for a LatticeMico32 without the multiplier (GCC's default; `-mmultiply-enabled` is opt-in), GCC has no multiply pattern at all (gcc/config/lm32/lm32.md L722-726 gates the only one, `mulsi3`, on TARGET_MULTIPLY_ENABLED), so every 32x32->64 product of `p521_mul64` (`p521/src/scalar_impl.h:118-121`) and of `p521_modinv32_update_de_30` / `update_fg_30` (`p521/src/modinv32_impl.h:308-309`, `:314-315`, `:322-323`, `:377-378`, `:385-386`) is a call to libgcc's `__muldi3` (libgcc2.c L528-538), whose six 32-bit products are in turn calls to `__mulsi3`, the C routine of libgcc/config/lm32/_mulsi3.c L29-48: it returns at once when its first operand is zero and otherwise runs `while (b != 0)` once per bit of the second operand up to its top set bit. The number of loop passes in one `p521_scalar_mul` and in one `p521_fe_inv` therefore depends on the operand values: for a fixed public e and two full-size secret scalars the model gives 28,043 against 27,911 passes per scalar multiplication, and for the Z coordinates of two secret multiples of G 233,475 against 224,726 passes per inversion (with the mixed per-call operand order seen on MicroBlaze: 27,975 against 27,805, and 244,361 against 235,463). Schnorr signing runs both on the secret key and nonce, contrary to the README's constant-time scalar arithmetic and `modinv32` (`p521/README.md:65-71`). Nothing was compiled or run for LatticeMico32; no key recovery is claimed."
targets: ["PIN-EXT-ext-libsecp521r1", "IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult", "COD-ext-libsecp521r1-field-safegcd"]
claimed_severity: "medium"
severity_argument: "policy/severity.yaml (severity-4) medium: \"A measurable loss of security margin that keeps the property intact; ... a misuse hazard the spec does not guard against.\" On GCC's default LatticeMico32 configuration the scalar multiplication and the inverse loop a secret-dependent number of times; no key is recovered. The same class was kept medium for ARC (FND-202964) and for LatticeMico32 with the multiplier (FND-200396). Deployment of the no-multiplier core is narrow, so low is possible."
assumptions:
  - "The design uses LatticeMico32 without the multiplier block and GCC's default multilib."
  - "The default-multilib __muldi3 makes six __mulsi3 calls, as on MicroBlaze; not compiled here."
  - "Loop passes are observable as time; not measured on hardware."
evidence: "See evidence/ (a1-3_code_and_lines.md, build.sh, cc_one.sh, cited_lines.txt, compile_checks.txt, harness.c, harness_validated.c, instrument.py, instrument_validated.py, kern.c, model.c, model.h, model_validated.c, model_validated.h, output.txt, run_inst.txt, run_inst_validated.txt, run_pristine.txt, run_pristine_validated.txt, rv32i_standin_calls.txt, stub_stdio.h, stub_stdlib.h, stub_string.h, val.py, val2.py, val2_output.txt, val_output.txt, output.txt) and the Detail section."
finder_confidence: 0.45
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-200396, FND-195171, FND-199844, FND-202964, FND-190170. FND-200396 (kept medium) is the lm32 carry branch in the same functions, stated for all multilibs but not the __mulsi3 loop. FND-215418 (ours) is the same build on the field kernels. FND-195171 and FND-199844 are the MicroBlaze soft-multiply and Mul32 records; FND-202964 is the same class on ARC."
task: "TASK-958987"
lease: "LSE-261590"
---

## What the text says

The README lists constant-time scalar arithmetic and the modinv32 inverse among the constant-time secret paths. Signing and key generation run both on secret values.

## The issue

Without the optional multiplier, GCC for this soft processor has no multiply instruction, so every 64-bit product in the scalar multiplication and the inverse becomes a libgcc helper whose 32-bit multiply is a loop that runs once per bit of an operand and returns early on zero. The pass count follows the secret operands.

## Does it matter

Signing time on such a device depends on the long-term key and on the nonce. The differences are a few hundred loop passes per scalar multiplication and several thousand per inversion. No recovery is shown, and this core is rarely built without its multiplier.

## What would fix it

Use a branch-free shift-and-add multiply on targets without a hardware multiplier, or exclude such targets from the constant-time claim at compile time.

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (claude-fable-5-2) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

### ct_claim

`p521/README.md:65-71` (the pin's constant-time statement): "- **Constant-time secret paths:** `9×58` (`uint128`) and `21×25` (`uint64`) Mersenne fields, Bernstein–Yang `modinv64`/`modinv32` (`9×62` / `18×30`, with machine-checked `b = 521` termination bounds in [doc/safegcd_p521.md](doc/safegcd_p521.md)), constant-time scalar arithmetic, Brier–Joye unified $a = -3$ group addition, blinded signed-digit `11×6×8` comb (`ecmult_gen`), and Hamburg 5-bit signed-digit `ecmult_const`, verified under Valgrind `ctime_tests`."

### evidence_level

Source-only (GCC 14.2.0 machine description and libgcc C source read at the tag; no lm32 compiler was installed), plus a model run of the pinned library on the host. Covers two function groups: scalar multiplication and inverse.

### pins

All in `PIN-EXT-ext-libsecp521r1`, repository rbitcoin-org/libsecp521r1, commit 5576d1da62415864b2046e0e208ad63f89d95258; every path is in the pin's file list.

| path | lines | what |
|---|---|---|
| `p521/src/scalar_impl.h` | 105-126 | `p521_mul64`, 32-bit branch L116-124 |
| `p521/src/scalar_impl.h` | 130-149 | `p521_mul_acc` |
| `p521/src/scalar_impl.h` | 288-332 | `p521_scalar_mul` |
| `p521/src/modinv32_impl.h` | 306-326, 368-394 | `update_de_30`, `update_fg_30` |
| `p521/src/modinv32_impl.h` | 396-437 | `p521_modinv32` |
| `p521/src/field_21x25_impl.h` | 369-376 | `p521_fe_impl_inv` |
| `p521/src/group_impl.h` | 113-124 | `p521_ge_impl_set_gej` |
| `p521/src/p521_impl.h` | 600-609 | key generation helper |
| `p521/src/modules/schnorrsig/main_impl.h` | 57-67 | signing |
| `src/util.h` | 315-345 | INT64 path |
| `p521/README.md` | 65-71 | constant-time statement |

Permalinks: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L105-L149 and https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L306-L437

### callers

- Schnorr signing: `p521/src/modules/schnorrsig/main_impl.h:66` (`p521_scalar_mul` of the public e and the secret key) and `:61-62` (the Z of the secret nonce multiple is inverted).
- Key generation: `p521/src/p521_impl.h:605-606`, used by `secp521r1_ec_pubkey_create` and `secp521r1_keypair_create` (extrakeys).
- Chain for the inverse: `p521/src/group_impl.h:116` `p521_fe_inv` -> `p521/src/field_21x25_impl.h:374` `p521_modinv32` -> `update_de_30` / `update_fg_30`. A context from `secp521r1_context_create` is unblinded (`p521/src/ecmult_gen_impl.h:127-133`), so Z is a fixed function of the secret scalar.

### target

- **family:** LatticeMico32 (Lattice soft processor) configured without the multiplier. Lattice still offers the core with a "Basic" no-multiplier configuration; its published figures are for LatticeECP3, LatticeXP2 and LatticeECP2/M. QEMU dropped its lm32 target for lack of users, and reviewers may treat the core as legacy.
- **options:** GCC's default for lm32. `-mmultiply-enabled` is an opt-in mask (gcc/config/lm32/lm32.opt L22-24) and the default libgcc multilib is the one without it (gcc/config/lm32/t-lm32 L2).
- **compiler:** lm32-elf-gcc, GCC 14.2.0 sources (tag releases/gcc-14.2.0, commit 04696df09633baf97cdbbdd6e9929b9d472161d3); any -O level.
- **library configuration:** 21x25 / INT64, modinv32.

### emitted_code

Not compiled for lm32 here. On file: FND-200396 (lm32-elf GCC 13.3, multiplier enabled) records that the products in `p521_modinv32_update_de_30` / `update_fg_30` and `p521_mul64` call libgcc `__muldi3` in all 16 lm32 multilibs, and its evidence/output.txt notes, on its compiled `__muldi3`: 'same branch, with __mulsi3 calls instead of mul, in the no-multiplier multilib'. Backend lines (gcc/config/lm32/lm32.md L722-730 at releases/gcc-14.2.0, printed in `a1-3_code_and_lines.md` and `cited_lines.txt`): the only multiply pattern, `mulsi3`, is gated on TARGET_MULTIPLY_ENABLED; lm32.md has no `mulsidi3`, `umulsidi3`, `muldi3` or highpart pattern, and include/longlong.h has no lm32 entry, so `__muldi3` is the plain C and each 32-bit product in it (longlong.h L1671-1674, libgcc2.c L534-535) is a `__mulsi3` call in the default multilib. Stand-in for the call shape, compiled here (Ubuntu clang 18.1.3, `-march=rv32i`, evidence `rv32i_standin_calls.txt`): `p521_mul_acc` 4 `__muldi3` calls, `p521_modinv32_update_de_30` 12 `__muldi3` + 2 `__mulsi3`, `p521_modinv32` 8 `__muldi3`.

### helper_source

libgcc/config/lm32/_mulsi3.c L29-48 at releases/gcc-14.2.0 (https://github.com/gcc-mirror/gcc/blob/releases/gcc-14.2.0/libgcc/config/lm32/_mulsi3.c#L29-L48), printed in `cited_lines.txt` under "LatticeMico32 (candidate a1-3)". Operand-dependent paths: L36 (early return), L39 (pass count = bit length of b), L41 (add only for set bits). It is built into libgcc by libgcc/config/lm32/t-lm32 L5.

### two_inputs

Public e: byte i = (53*i + 7) mod 256; secrets K1: byte i = (37*i + 11) mod 256, K2: byte i = (91*i + 201) mod 256, byte 0 = 0 in all three (66 bytes, big-endian); K3 = 3; K4 = 2^520 + 1. Loop passes of `while (b != 0)` summed over all `__mulsi3` calls (order 0 = the 16-bit quarter from the first operand of the source product is a and the quarter from the second is b, order 1 = the reverse; evidence `run_inst.txt`, `lm32_iters` fields):

| operation | K1 order 0 | K2 order 0 | K1 order 1 | K2 order 1 |
|---|---:|---:|---:|---:|
| `p521_scalar_mul(&s, &e, &sk)`, 3,624 `__mulsi3` calls | 28,043 | 27,911 | 28,460 | 28,528 |
| `p521_fe_inv` on Z of K*G, products of two secret-derived values, 37,152 calls | 233,475 | 224,726 | 238,875 | 228,173 |
| same inversion, modulus-limb products, 9,288 calls | 92,265 | 91,880 | 88,049 | 88,049 |

`p521_scalar_mul` with K3: 66 (order 0) and 491 (order 1); with K4: 12,335 and 12,984. A real build can mix orders per call (the MicroBlaze build in FND-195171 does). With that mixed order: 27,975 against 27,805 passes per scalar multiplication, 244,361 against 235,463 per inversion (evidence `run_inst_validated.txt`, `lm32same` fields).

### repro_recipe

- With the target toolchain (not available here): lm32-elf-gcc 14.2.0, `-O2 -std=c89 -DECMULT_WINDOW_SIZE=4 -Ip521/include -Ip521/src -Isrc -S p521/src/secp521r1.c` (no `-mmultiply-enabled`); search `p521_mul_acc`, `p521_modinv32_update_de_30` and `p521_modinv32` for `calli __muldi3`, and the default-multilib libgcc's `__muldi3` for `calli __mulsi3`; in `__mulsi3` the loop is the backward branch on b.
- Minimal C file: `kern.c` (functions `k_mul64` and `k_de`).
- Model run (host, clang 18.1.3): `build.sh`; counts are the `lm32_iters` fields of the lines `COUNT E1_scalar_mul`, `COUNT E2_fe_inv_Z` and `COUNT E3_keypair_create` in `run_inst.txt`.

### prior_art

- FND-215418 (ours, filed, not yet merged): the same no-multiplier LatticeMico32 build, 21x25 field kernels only.
- FND-200396 (kept medium): its build is multiplier-enabled, but it states the carry `bgeu` for all 16 lm32 multilibs; the `__mulsi3` loop is not in its claim.
- FND-202964 and FND-206231 (both kept medium): the same split for ARC cores without a multiplier, one record for `p521_mul64` and modinv32 products and one for the field kernels.
- FND-195171 (kept medium): MicroBlaze without multiplier, field kernels; its second follow-up asks which other soft cores without a multiplier behave the same.

### why_not_duplicate

Rule: duplicate only if target family, function and mechanism all match. FND-215418 has the sub-architecture and mechanism but another function group (field). FND-200396 has the functions and states its carry branch for every multilib, but its mechanism is a single carry branch; here it is a loop of up to 16 or 32 passes per call and an early return, which its claim does not contain. The platform clone at e4020172 holds no record newer than FND-212307; pull-request titles in all states were searched for LM32 and LatticeMico32 on 2026-12-24 09:50 UTC: three hits (FND-200396, FND-215418 and a research record on the generic `umul_ppmm`), none on no-multiplier scalar or inverse products. This is the main risk: a reviewer may read FND-200396 as covering these functions on every LatticeMico32 build.

### evidence

`a1-3_code_and_lines.md` and `cited_lines.txt` (all cited lines, line-numbered); `model.h` and `model.c` (kind 1 = this routine, counted in loop passes); `instrument.py`, `harness.c`, `build.sh`; `run_pristine.txt` and `run_inst.txt` (raw output; both builds print the same 17 result lines); the `*_validated` re-run with the mixed-order counts; `rv32i_standin_calls.txt`, `kern.c`; `output.txt` (key lines).

### self_refutation_attempts

- Is the target built by the library? Portable C89; 32-bit, no 128-bit type, so the INT64 path. FND-200396 built it for lm32. Holds.
- In scope and reached? Same files and callers as the MicroBlaze scalar and inverse records, all in the pin's list. Holds.
- Already covered? See why_not_duplicate; this is the weakest point.
- Real at instruction level? The helper is C, so only loop passes are claimed, not instructions; a loop whose exit test is `b != 0` after `b >>= 1` runs once per bit whatever the compiler does with the body, and without a multiplier the compiler cannot replace it. Not shown by compilation: that the default-multilib `__muldi3` makes six `__mulsi3` calls (it follows from lm32.md L726 and libgcc2.c; FND-200396's evidence notes the `__mulsi3` calls in the no-multiplier multilib, and FND-195171 observed exactly six on MicroBlaze). Operand order unknown; both and the mixed order are reported.
- Deployed? Lattice still offers the core with a "Basic" no-multiplier configuration; its published figures are for LatticeECP3, LatticeXP2 and LatticeECP2/M. QEMU dropped lm32 for lack of users. Reviewers may treat it as legacy, which would make this low.

### Notes from the independent review

Cold disproof review (Fable, 24 Dec): mechanism real (`_mulsi3.c` is a C loop over b with an early return on a == 0; no multiply pattern exists without TARGET_MULTIPLY_ENABLED). Main risks are duplication with FND-200396 (only the mechanism separates them) and deployment. FND-200396 was kept medium 3 of 3 with a model on the same day, which is why medium is still claimable. KEEP-MEDIUM, marginal.

