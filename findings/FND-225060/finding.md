---
id: "FND-225060"
type: "finding"
title: "MicroBlaze soft-multiply GCC builds run SafeGCD p521_modinv32 through libgcc's looping __mulsi3 on secret Z"
summary: "Without the hardware multiplier, GCC turns the SafeGCD products of p521_modinv32 into libgcc __muldi3 calls whose __mulsi3 loops per operand bit. Inverting Z of a secret multiple of G in key generation and signing then takes a secret-dependent instruction count."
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
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "306-326"
    symbol: "p521_modinv32_update_de_30"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L306-L326"
links:
  - type: "about"
    target: "PIN-EXT-ext-libsecp521r1"
  - type: "cites"
    target: "FND-195171"
  - type: "cites"
    target: "FND-199844"
  - type: "cites"
    target: "FND-198288"
  - type: "cites"
    target: "FND-197364"
  - type: "cites"
    target: "FND-204188"
finding_type: "impl-bug"
claim: "In rbitcoin-org/libsecp521r1 at 5576d1da, built with GCC for a MicroBlaze without the hardware multiplier (GCC's default `-mxl-soft-mul`), the signed 32x32->64 products of `p521_modinv32_update_de_30` (`p521/src/modinv32_impl.h:308-309`, `:314-315`, `:322-323`) and `p521_modinv32_update_fg_30` (`:377-378`, `:385-386`) are calls to libgcc's `__muldi3`, and the two 32-bit products at `:311-312` are calls to `__mulsi3`. The soft-multiply `__muldi3` is the plain C of libgcc2.c L528-538 and makes six calls to `__mulsi3`, the assembly routine of libgcc/config/microblaze/mulsi3.S L44-74, which returns early on a zero operand, negates negative operands, and loops once per bit of its second operand up to the top set bit with two more instructions per set bit. One `p521_fe_inv` makes 7,740 such `__muldi3` calls with operands that are limbs of the secret-derived d, e, f, g and entries of the divstep transition matrix, so the number of instructions executed depends on the inverted value. On a context from `secp521r1_context_create` (unblinded: Z is a fixed function of the secret scalar), for the Z coordinates of two different secret multiples of G the modelled count inside `__mulsi3` differs by tens of thousands of instructions (1,207,966 against 1,176,312 for the products of two secret-derived values alone). Key generation and Schnorr signing invert this Z (`p521/src/group_impl.h:116`), contrary to the README's constant-time `modinv32` (`p521/README.md:65-71`) and to `p521/src/modinv32_impl.h:396`. No nonce or key recovery is claimed and nothing was run on MicroBlaze hardware."
targets: ["PIN-EXT-ext-libsecp521r1", "IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
claimed_severity: "medium"
severity_argument: "policy/severity.yaml (severity-4) medium: \"A measurable loss of security margin that keeps the property intact; ... a misuse hazard the spec does not guard against.\" The inverse the library documents as constant time in x runs a secret-dependent number of instructions on a documented MicroBlaze configuration (GCC's default soft multiply), per key generation and per signature; no key or nonce is recovered. The same class was kept medium on this build's field kernels (FND-195171) and on the same function for another core (FND-197364)."
assumptions:
  - "The design uses MicroBlaze with C_USE_HW_MUL = 0 and GCC's default soft-multiply multilib."
  - "The context is used as created (not randomized); after randomization the count follows Z times a secret blinding factor."
  - "The call sites and six __mulsi3 calls per __muldi3 are as compiled in FND-195171; not measured on hardware."
evidence: "See evidence/ (a1-2_code_and_lines.md, a1-2_de_min.c, a1-2_extra_cited.txt, build.sh, cc_one.sh, cited_lines.txt, compile_checks.txt, harness.c, harness_validated.c, instrument.py, instrument_validated.py, kern.c, model.c, model.h, model_validated.c, model_validated.h, output.txt, run_inst.txt, run_inst_validated.txt, run_pristine.txt, run_pristine_validated.txt, rv32i_standin_calls.txt, stub_stdio.h, stub_stdlib.h, stub_string.h, val.py, val2.py, val2_output.txt, val_output.txt, output.txt) and the Detail section."
finder_confidence: 0.55
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-195171, FND-199844, FND-198288, FND-197364, FND-204188. FND-195171 (kept medium) is the same soft-multiply build on the field kernels; its accepted follow-up asks this. FND-199844 is the Mul32 carry branch and FND-198288 an inline sign branch in the same function. FND-197364 and FND-204188 are the same class on other cores."
task: "TASK-959699"
lease: "LSE-261583"
---

## What the text says

The README lists the modinv32 inverse among the constant-time secret paths, and the function itself says it runs in constant time in its input. Key generation and signing use it to invert the Z coordinate of a secret multiple of the generator.

## The issue

On a MicroBlaze built without the hardware multiplier, GCC's default, each 64-bit product in the inverse becomes a libgcc helper call whose 32-bit multiply loops once per operand bit and skips work for zero bits. The operands come from the value being inverted, so the instruction count changes with it.

## Does it matter

With a context that was never randomized, the inverted value is a fixed function of the secret key or nonce, so the inversion time follows that secret, once per key generation and once per signature. Two keys differ by tens of thousands of instructions. No recovery is shown.

## What would fix it

Use a branch-free multiply for the inverse's products on targets without a hardware multiplier, or exclude such targets from the constant-time claim at compile time.

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (claude-fable-5-2) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

### ct_claim

`p521/README.md:65-71` (the pin's constant-time statement): "- **Constant-time secret paths:** `9×58` (`uint128`) and `21×25` (`uint64`) Mersenne fields, Bernstein–Yang `modinv64`/`modinv32` (`9×62` / `18×30`, with machine-checked `b = 521` termination bounds in [doc/safegcd_p521.md](doc/safegcd_p521.md)), constant-time scalar arithmetic, Brier–Joye unified $a = -3$ group addition, blinded signed-digit `11×6×8` comb (`ecmult_gen`), and Hamburg 5-bit signed-digit `ecmult_const`, verified under Valgrind `ctime_tests`."

`p521/src/modinv32_impl.h:396`: "Compute the inverse of x modulo modinfo->modulus, and replace x with it (constant time in x)."

### evidence_level

Source-only for the MicroBlaze toolchain (GCC 14.2.0 machine description and libgcc assembly read at the tag; no MicroBlaze compiler was installed), plus a model run of the pinned library on the host and one compiled stand-in for the call shape. The emitted calls for this exact target are on file in FND-195171. The model reproduces exactly all 12 qemu-measured `__mulsi3` counts for `p521_fe_mul_inner` in FND-195171 evidence/output.txt (139,734 … 65,688) with one per-call operand order (evidence val2.py, val2_output.txt; the two uniform orders do not: val_output.txt).

### pins

All in `PIN-EXT-ext-libsecp521r1`, repository rbitcoin-org/libsecp521r1, commit 5576d1da62415864b2046e0e208ad63f89d95258; every path is in the pin's file list.

| path | lines | what |
|---|---|---|
| `p521/src/modinv32_impl.h` | 306-326 | `p521_modinv32_update_de_30` products |
| `p521/src/modinv32_impl.h` | 368-394 | `p521_modinv32_update_fg_30` |
| `p521/src/modinv32_impl.h` | 396-437 | `p521_modinv32` ("constant time in x") |
| `p521/src/field_21x25_impl.h` | 369-376 | `p521_fe_impl_inv` calls `p521_modinv32` |
| `p521/src/group_impl.h` | 113-124 | `p521_ge_impl_set_gej` inverts Z at L116 |
| `p521/src/p521_impl.h` | 600-609 | `secp521r1_ec_pubkey_create_helper`: `p521_ecmult_gen` then `p521_ge_set_gej` |
| `p521/src/p521_impl.h` | 169 | `secp521r1_context_create` builds the generator context |
| `p521/src/ecmult_gen_impl.h` | 18 | context build calls the blinding setup with no seed |
| `p521/src/ecmult_gen_impl.h` | 96 | `p521_gej_rescale` by `proj_blind` |
| `p521/src/ecmult_gen_impl.h` | 127-133 | unblinded initial state, `proj_blind = 1` |
| `p521/src/modules/schnorrsig/main_impl.h` | 57-67 | nonce point at L61-62 |
| `src/util.h` | 315-345 | INT64 path for 32-bit targets |
| `p521/README.md` | 65-71 | constant-time statement |

Permalinks: https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L306-L437 and https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L127-L133

### callers

- Key generation: `secp521r1_ec_pubkey_create_helper`, `p521/src/p521_impl.h:605-606` (`p521_ecmult_gen` on the secret key, then `p521_ge_set_gej`), used by `secp521r1_ec_pubkey_create` and `secp521r1_keypair_create` (extrakeys).
- Schnorr signing: `p521/src/modules/schnorrsig/main_impl.h:61-62` (`p521_ecmult_gen` on the secret nonce k, then `p521_ge_set_gej`).
- Chain: `p521_ge_impl_set_gej` (`p521/src/group_impl.h:116`, `p521_fe_inv` on Z) -> `p521_fe_impl_inv` (`p521/src/field_21x25_impl.h:374`) -> `p521_modinv32_update_de_30` and `p521_modinv32_update_fg_30`. The inverted value is the Jacobian Z of the secret multiple of G.
- Blinding: a context that was never randomized is unblinded. `p521/src/ecmult_gen_impl.h:128` states the initial state is unblinded with `proj_blind = 1`; it is built by `secp521r1_context_create` (`p521/src/p521_impl.h:169`, `p521/src/ecmult_gen_impl.h:18`). Z is then a fixed function of the secret scalar. After `secp521r1_context_randomize`, Z carries a secret random factor (`:96`) and the count follows that product.

### target

- **family:** MicroBlaze (AMD/Xilinx soft processor) configured without the hardware multiplier, C_USE_HW_MUL = 0. Still shipped with current Vivado/Vitis for Spartan-7, Artix-7 and newer FPGA families. The MicroBlaze reference guide (UG984, 2026.2) documents C_USE_HW_MUL = 0 (None) as a setting; the IP default is C_USE_HW_MUL = 1 (Mul32).
- **options:** GCC's default for MicroBlaze, `-mxl-soft-mul` (gcc/config/microblaze/microblaze.opt L66-68; microblaze.h L59 puts MASK_SOFT_MUL in TARGET_DEFAULT). The default libgcc multilib is the soft-multiply one (gcc/config/microblaze/t-microblaze L1; `-mno-xl-soft-mul` is a separate multilib).
- **compiler:** microblaze-elf-gcc, GCC 14.2.0 sources (tag releases/gcc-14.2.0, commit 04696df09633baf97cdbbdd6e9929b9d472161d3); -O1, -O2, -O3 or -Os (the lowering does not depend on the level).
- **library configuration:** 21x25 / INT64 (32-bit target, no 128-bit integer type; `src/util.h:341-344`).

### emitted_code

gcc/config/microblaze/microblaze.md at releases/gcc-14.2.0: the `mulsi3` pattern (L547-551) is gated on `!TARGET_SOFT_MUL`, and the widening patterns `mulsidi3` (L560-565) and `umulsidi3` (L571-576) on `!TARGET_SOFT_MUL && TARGET_MULTIPLY_HIGH`. With TARGET_SOFT_MUL set there is no 32-bit, widening or 64-bit multiply pattern, so a 64-bit product becomes a call of `__muldi3` and a 32-bit product a call of `__mulsi3`. libgcc/config/microblaze/t-microblaze L1 and L8 replace the generic `_mulsi3` by mulsi3.S. For this exact target the call sites are on file in FND-195171 (microblaze-elf-gcc 14.2, -O2, default soft multiply): its first follow-up reports 12 `__muldi3` calls in `p521_modinv32_update_de_30`, 8 in `p521_modinv32` and 4 in `p521_mul_acc`, and its body that `__muldi3` makes six `__mulsi3` calls on 16-bit halves. Stand-in for the call shape compiled here (Ubuntu clang 18.1.3, `--target=riscv32-unknown-elf -march=rv32i -mabi=ilp32 -S -O2 -ffreestanding -fno-builtin -std=c89`, unit `p521/src/secp521r1.c`): evidence `rv32i_standin_calls.txt`. The 12 and 8 are the static sites of the source: `update_de_30` has 4 (L308-309) + 2 (L314-315) + 6 (L322-323), `update_fg_30` (inlined into `p521_modinv32`) has 4 (L377-378) + 4 (L385-386). The stand-in gives 12 `__muldi3` and 2 `__mulsi3` calls in `p521_modinv32_update_de_30` and 8 `__muldi3` in `p521_modinv32`, with both arguments sign-extended.

### helper_source

libgcc/config/microblaze/mulsi3.S L44-74 at releases/gcc-14.2.0 (https://github.com/gcc-mirror/gcc/blob/releases/gcc-14.2.0/libgcc/config/microblaze/mulsi3.S#L44-L74), printed with line numbers in evidence `a1-*_code_and_lines.md` and `cited_lines.txt`. Operand-dependent paths: L47 and L48 return early on a zero operand (4 or 5 instructions); L62 skips the add when the current bit of r6 is 0; L63 loops until r6 has no set bit left. For two non-negative, non-zero operands the routine executes 9 + 4n + 2p instructions, n = bit length of r6, p = number of set bits of r6. Its caller `__muldi3` is the plain C of libgcc/libgcc2.c L528-538 with the plain-C `umul_ppmm` of include/longlong.h L1661-1683 (longlong.h has no MicroBlaze entry): four 16-bit quarter products and two 32-bit cross products, six `__mulsi3` calls per `__muldi3`. Negative operands take one more instruction each (`RSUBI` at L51 or L54) and the result is negated at L65-70.

### two_inputs

Two secret scalars: K1 byte i = (37*i + 11) mod 256, K2 byte i = (91*i + 201) mod 256, byte 0 = 0 in both (66 bytes, big-endian). For each, Z is the Jacobian Z of K*G as `p521_ecmult_gen` returns it for a context from `secp521r1_context_create(SECP521R1_CONTEXT_NONE)`, and one `p521_fe_inv(&zi, &Z)` is counted. Call counts are the same for every input (6,192 + 1,548 `__muldi3`, 46,526 `__mulsi3`). Instructions executed inside `__mulsi3`, with the per-call operand order that reproduces FND-195171's measured counts; the call site's order is not known, so both columns are given (evidence `run_inst_validated.txt`, lines `WORLD E2_fe_inv_Z`):

| product site | K1 first as u | K1 second as u | K2 first as u | K2 second as u |
|---|---:|---:|---:|---:|
| two secret-derived values (L308-309, L322-323, L377-378, L385-386) | 1,207,966 | 1,198,576 | 1,176,312 | 1,166,078 |
| modulus limb times secret-derived md, me (L314-315, L322-323) | 393,026 | 418,138 | 392,194 | 416,690 |
| 32-bit modulus_inv30 products (L311-312, direct `__mulsi3` calls, order unknown: order 0 / order 1) | 7,836 | 11,100 | 8,628 | 12,409 |

Two further secrets (the values 3 and 2^520 + 1) give 1,174,181 and 1,104,152 in the first row, first column. The same numbers appear inside `secp521r1_keypair_create` for K1 and K2 (`WORLD E3_keypair_create` lines), since key generation performs exactly this inversion.

### repro_recipe

- With the target toolchain (not available here): microblaze-elf-gcc 14.2.0, `-O2 -mxl-soft-mul -std=c89 -DECMULT_WINDOW_SIZE=4 -Ip521/include -Ip521/src -Isrc -S p521/src/secp521r1.c`; search `p521_modinv32_update_de_30` and `p521_modinv32` for `brlid r15,__muldi3` and `brlid r15,__mulsi3`, and the linked libgcc's `__muldi3` for `brlid r15,__mulsi3`; in `__mulsi3` the branches are `beqi r7` and `bneid r6`.
- Minimal C file for the same lowering: evidence `a1-2_de_min.c`.
- Model run (host, clang 18.1.3): `build.sh`; counts are the lines `COUNT E2_fe_inv_Z` and `COUNT E3_keypair_create` in `run_inst.txt`, and the validated `WORLD` lines in `run_inst_validated.txt`.

### prior_art

- FND-195171 (kept medium): same build, 21x25 field kernels only. Its accepted first follow-up asks whether the `p521_modinv32` and scalar multiplication products of the same build also reach the looping `__mulsi3` with secret operands; this record answers that for `p521_modinv32`.
- FND-199844 (kept medium): MicroBlaze with the 32-bit hardware multiplier and no multiply-high; carry test of the plain-C `umul_ppmm` in `p521_modinv32` and `p521_mul64`, no loop.
- FND-198288 (kept medium): MicroBlaze GCC builds the high word of a sign extension in `p521_modinv32` with an inline branch on the sign bit; another mechanism, inside the function, not in a helper.
- FND-197364 (kept medium): the SafeGCD inverse on a core whose multiply takes a value-dependent pass count; same function and caller chain, another target.
- FND-204188 (kept medium): the same class for RL78, shown from GCC sources and a model.

### why_not_duplicate

Rule: duplicate only if target family, function and mechanism all match. FND-195171 has the target and the mechanism but another function. FND-199844 has the function but another sub-architecture (hardware multiplier present) and another mechanism. FND-198288 has the function on all MicroBlaze builds but an inline branch, not the helper loop. The platform clone at e4020172 holds no record newer than FND-212307. Pull-request titles in all states were searched for MicroBlaze on 2026-12-24 09:50 UTC: five hits, none on soft-multiply scalar or inverse products. The scalar multiplication on the same build is a separate record (different function, secret: per-signature nonce here against long-term key there, and operand type).

### evidence

- `a1-2_code_and_lines.md`, `cited_lines.txt`, `a1-2_extra_cited.txt`: every cited range of the target and of GCC 14.2.0, line-numbered, and the emitted-code and helper listings moved out of this body.
- `model.h`, `model.c`, `instrument.py`, `harness.c`, `build.sh`, `run_pristine.txt`, `run_inst.txt`: the model run (the instrumented build prints the same 17 result lines as the pristine one).
- `model_validated.c` and the other `*_validated` files, `val.py`, `val2.py`, `val_output.txt`, `val2_output.txt`: the reviewer's fresh-clone re-run and the order check against FND-195171's measured counts.
- `rv32i_standin_calls.txt`, `compile_checks.txt`, `kern.c`, `cc_one.sh`, `stub_*.h`: compiled checks. `output.txt`: the key lines.

### self_refutation_attempts

- Is the target built by the library? Portable C89; FND-195171 compiled this unit with microblaze-elf-gcc 14.2; 32-bit targets get modinv32 (`p521/src/scalar_impl.h:17-22`, `src/util.h:341-344`). Holds.
- Is the function in scope and reached by an in-scope caller? `modinv32_impl.h`, `field_21x25_impl.h`, `group_impl.h`, `p521_impl.h`, `ecmult_gen_impl.h` and `schnorrsig/main_impl.h` are in the pin's file list; key generation and signing invert the Z of a secret multiple of G. Holds.
- Is Z secret and is it blinded? A context that was never randomized is unblinded (`p521/src/ecmult_gen_impl.h:128`, built by `secp521r1_context_create`, `p521/src/p521_impl.h:169`, `p521/src/ecmult_gen_impl.h:18`). Z is then a fixed function of the secret scalar. After `secp521r1_context_randomize`, Z carries a secret random factor (`p521/src/ecmult_gen_impl.h:96`) and the count follows that product.
- Already covered? See why_not_duplicate. Holds; the graveyard folder was not cloned.
- Real at instruction level? The loop, the zero returns and the sign steps are explicit in mulsi3.S. Nothing was compiled or run for MicroBlaze here; the call sites and the six `__mulsi3` calls per `__muldi3` are taken from FND-195171, and the mulsi3.S transcription reproduces FND-195171's 12 measured counts exactly with one per-call order. The products with a modulus limb might be reduced to shifts if a compiler propagates the constant modulus, so they are listed separately and the claim rests on the first row.
- Severity: no nonce or key is recovered. The effect is per signature and follows a secret that changes per signature, which is the kind FND-197364 was kept at medium for. A design with the hardware multiplier enabled is not affected by this mechanism.
- Deployed? MicroBlaze is a current AMD product. The MicroBlaze reference guide (UG984, 2026.2) documents C_USE_HW_MUL = 0 (None) as a setting; the IP default is C_USE_HW_MUL = 1 (Mul32).

### Notes from the independent review

Cold disproof review (Fable, 24 Dec): mechanism real, including the sign path for negative operands. Z is not blinded by default, which answers the objection an ARC reviewer raised against an inverse leg ("inputs are blinded"). Not a duplicate under the rule: FND-198288 is an inline sign branch, FND-199844 the Mul32 carry branch. Numbers corrected to the validated per-call order; every cited library and GCC 14.2.0 line re-checked.

