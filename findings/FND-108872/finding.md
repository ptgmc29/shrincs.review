---
id: "FND-108872"
type: "finding"
title: "21x25 p521_fe_mul_inner and p521_fe_sqr_inner leave the result in an uncleared local array t"
summary: "In rbitcoin-org/libsecp521r1 the 21x25 p521_fe_mul_inner and p521_fe_sqr_inner build the whole result in a local array t and never clear it, unlike five sibling functions. After a caller clears its result, 20 or 21 of the 21 limbs are still on the stack (compiled and run, gcc and clang)."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19T00:24:40Z"
updated: "2026-12-19T00:24:40Z"
license: "MIT"
baseline: "R4"
task: "TASK-085446"
lease: "LSE-119408"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml (a deviation with no plausible path to a broken property; defence-in-depth). Reading the leftover needs a separate way to read stack memory that is no longer in use, and no key is recovered from it here. It is above informational because p521/README.md L74-75 states that secret temporaries are wiped, the same field file wipes the same kind of array in five functions, and with clang 19.1.7 -O2 a value that secp521r1_context_randomize wipes from its own locals (the y coordinate of ge_offset) stays on the stack only because of this array."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, when the field has 21 limbs of 25 bits (SECP256K1_WIDEMUL_INT64), p521_fe_mul_inner (p521/src/curves/secp521r1_field_mul.h L6-36) and p521_fe_sqr_inner (L38-83) compute the complete result in a local array uint32_t t[21] (L9, L41), copy it to the output (L33-35, L80-82) and return without clearing t, contrary to p521/README.md L74-75 (secret temporaries are wiped via secp256k1_memclear_explicit) and to the five functions of p521/src/field_21x25_impl.h that clear their own array t (L67, L81, L108, L127, L418). Under the condition that a caller clears its copy of a product or square, 20 or 21 of the 21 limbs of that value remain in stack memory after the caller returns."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "SPC-net-node-p521-schnorr"
assumptions:
  - "The library is built with the 21x25 field: a target without a 128-bit integer type, or any target with -DUSE_FORCE_WIDEMUL_INT64 (the README's portable 32-bit backend)."
  - "Someone can read stack memory of the process that is no longer in use. The finding does not show how; it shows what is there to be read."
  - "Measured on one machine (x86-64 Linux) with gcc 14.2.0 at -O1, -O2, -O3, -Os, gcc -m32 at -O2 and -Os, and clang 19.1.7 at -O1, -O2, -O3, -Os. Which value is left at the return of a public function differs between these builds; no 32-bit ARM or RISC-V build was tested."
evidence: "Compiled and ran my own test programs against the pinned source (findings/FND-108872/evidence/, results in results.txt). Field level, all ten compiler settings: after p521_fe_impl_mul or p521_fe_impl_sqr followed by p521_fe_clear of result and inputs, the limbs of the result are found on the dead stack (20 of 21 limbs with gcc -O2 and -O3 on x86-64, 21 of 21 in the other eight settings); after p521_fe_normalize followed by p521_fe_clear none are found; with one secp256k1_memclear_explicit(t, sizeof(t)) added at the end of each of the two functions none are found. Public API, same method, comparing the unmodified library with the one that has the two clears: gcc -O2, -O3, -Os and -m32 leave only one extra copy of the public key y after secp521r1_keypair_create; gcc -O1 and clang -O2 and -O3 leave the y coordinate of the new ge_offset after secp521r1_context_randomize; clang -O1, -O3 and -Os leave the last square or product made inside p521_ecmult_gen after secp521r1_keypair_create. Public key, signature and silent payments output are identical in both builds."
evidence_receipts:
  - claim: "p521_fe_mul_inner and p521_fe_sqr_inner hold the full result in a local array t and return without clearing it."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Reading of L6-83 of the 21x25 branch only; the 9x58 branch uses nine scalar locals and was not examined."
  - claim: "After the caller clears result and inputs, 20 or 21 of 21 limbs of a product or square are still on the stack; none after the two clears are added."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "x86-64 Linux, gcc 14.2.0 and clang 19.1.7, four optimisation levels each, plus gcc -m32; no 32-bit ARM or RISC-V build."
    evidence_path: "findings/FND-108872/evidence/results.txt"
  - claim: "The five 21x25 functions that copy limbs into a local array t clear it before returning."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Control run for p521_fe_impl_normalize only; the other four were read, not run."
  - claim: "After secp521r1_context_randomize the y coordinate of the new ge_offset is on the dead stack only because of the array (clang -O2, -O3, gcc -O1)."
    pin_index: 3
    method: "runner"
    result: "supports"
    limitations: "Compiler dependent: not seen with gcc -O2, -O3, -Os, gcc -m32 or clang -O1 and -Os. One fixed seed and context."
    evidence_path: "findings/FND-108872/evidence/results.txt"
finder_confidence: 0.9
prior_art: "MCP duplicate_check on the title (nearest similarity 0.26, no duplicate), MCP search for p521_fe_mul_inner, p521_fe_sqr_inner and adaptor/stack clearing records, and gh pr list --state all on shrincsnet/shrincs.review for p521_fe_mul_inner, p521_fe_sqr_inner, secp521r1_field_mul, memclear, scrub, stack, residue and wipe with libsecp521r1 (2026-12-19). Merged records on the same library: GRV-071936 (the 9-limb p521_fe_impl_normalize copies limbs into scalars and does not clear them; read only), GRV-072040 (p521_gej_impl_rescale leaves local zz), GRV-071947 (p521_ge_impl_table_set_globalz leaves local zs). Open pull requests 87264, 87361, 87503, 86996 and 87279 in shrincsnet/shrincs.review report uncleared p521_fe locals of p521_gej_impl_add_ge, p521_gej_impl_double, p521_ge_impl_set_gej and p521_gej_impl_rescale. None of these names the array inside the two field functions. This finding differs in the place (the callee of every multiplication and squaring, in a generated header), in the consequence (clearing the caller's variables, which is the remedy those records propose, does not remove this copy; the field-level test clears everything the caller owns) and in the method (compiled and run, with a control and a patched build)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "5-83"
    symbol: "p521_fe_mul_inner, p521_fe_sqr_inner (SECP256K1_WIDEMUL_INT64 branch)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L5-L83"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "41-130"
    symbol: "p521_fe_impl_normalize, _normalize_weak, _normalize_var, _normalizes_to_zero (clears at L67, L81, L108, L127; p521_fe_impl_half at L418)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L41-L130"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "74-75"
    symbol: "Security Highlights: Explicit stack scrubbing"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L74-L75"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "116-173"
    symbol: "p521_ecmult_gen_blind (ge_offset set at L161, gb cleared at L168)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L116-L173"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/tools/gen_curve.py"
    blob: "6e467acfad26909f08b2526063b4dc77e17cf932"
    lines: "351-434"
    symbol: "emit_mul32"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/tools/gen_curve.py#L351-L434"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "113-124"
    symbol: "p521_ge_impl_set_gej"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L113-L124"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-071936"
    note: "Read the 9-limb p521_fe_impl_normalize without compiling and found no clear of its scalar locals. This finding is about the 21-limb multiply and square, whose local is an array, and was compiled and run."
  - type: "cites"
    target: "GRV-072040"
    note: "Uncleared local zz of p521_gej_impl_rescale: a caller-side variable. Here the copy is inside the field functions that every caller uses, so clearing caller variables does not remove it."
  - type: "cites"
    target: "GRV-071947"
    note: "Uncleared local zs of p521_ge_impl_table_set_globalz; same relation as above."
follow_ups:
  - title: "Do the 9x58 p521_fe_mul_inner and p521_fe_sqr_inner leave result limbs t0..t8 on the stack after the caller clears?"
    question: "In p521/src/curves/secp521r1_field_mul.h, the 9x58 p521_fe_mul_inner and p521_fe_sqr_inner (native and struct 128-bit variants) hold the result in nine uint64_t locals t0..t8 before storing it to r. For a build with the 9x58 field, compile the pinned source, run p521_fe_mul and p521_fe_sqr on a separately allocated zero-filled stack, clear the result and the inputs in the caller, and search the dead stack for the 72 bytes of the result limbs. Do any limbs remain, and with which compilers and optimisation levels?"
    why: "The 21x25 field leaves 20 or 21 of 21 limbs because its local is an array in memory. The 9x58 locals are scalars that a compiler may keep in registers or spill; whether the default 64-bit build has the same leftover is not settled by reading."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does any libsecp521r1 test check memory no longer in use for limbs after a secret-path call, as the README implies?"
    question: "p521/README.md lines 74-75 state that secret temporaries are wiped via secp256k1_memclear_explicit. In p521/src/tests.c, p521/src/test_verify.c and p521/src/ctime_tests.c at the pinned commit, is there any test that runs a secret-path function (p521_ecmult_gen, p521_ecmult_const, secp521r1_schnorrsig_sign, secp521r1_context_randomize) and then checks memory that is no longer in use for leftovers, or any build option that poisons cleared memory and detects a read of it? If not, which of the library's clears are exercised by no test at all?"
    why: "A stated property with no test can regress silently: the generated 21x25 multiply and square never had the clear that the hand-written functions of the same file have, and nothing in the test suite noticed."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

`p521/README.md`, lines 74-75, says that secret temporaries are wiped with `secp256k1_memclear_explicit`. In `p521/src/field_21x25_impl.h`, the five functions that copy limbs into a local array `t` clear that array before they return (lines 67, 81, 108, 127 and 418).

## The issue

This is not about SHRINCS; it is about the P-521 library libsecp521r1. In `p521/src/curves/secp521r1_field_mul.h`, lines 6-36 and 38-83, the 21x25 `p521_fe_mul_inner` and `p521_fe_sqr_inner` build the whole result in a local array `t` (lines 9 and 41), copy it to `r` and return without clearing `t`. A caller that clears its result afterwards still leaves a copy: in a compiled test, 20 or 21 of the 21 limbs were still on the stack.

## Does it matter

Only as defence in depth. Reading the copy needs a separate way to read stack memory that is no longer in use. Which value is left when a public function returns depends on the compiler. With gcc 14.2 at `-O2` it was only the y coordinate of the public key. With clang 19.1.7 at `-O2`, after `secp521r1_context_randomize`, it was the y coordinate of the new `ge_offset`, which that function clears from its own locals.

## What would fix it

Clear the array with `secp256k1_memclear_explicit(t, sizeof(t))` after the final copy loop in both functions. The header is generated, so the change belongs in `emit_mul32` in `p521/tools/gen_curve.py`.

## Words I introduce

None.

## Details

### What this is about, and what it is not

The subject is `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`), and only its field with 21 limbs of 25 bits. `p521/src/field.h` L28-34 selects that field when `SECP256K1_WIDEMUL_INT64` is defined, which happens on a target without a 128-bit integer type or with `-DUSE_FORCE_WIDEMUL_INT64`. The README calls it the portable 32-bit backend. The default 64-bit build uses the 9x58 field, whose two inner functions keep the result in nine scalar locals; that case was not examined (first follow-up question).

The finding answers the question of `TASK-085446` in part: the clear at `field_21x25_impl.h` L67 does its job for the array of `p521_fe_impl_normalize`, but it cannot cover the copies that the multiply and square leave. The closing record of the lease gives the full answer.

### The code

In `p521/src/curves/secp521r1_field_mul.h` (blob `4a66ff61`), inside `#if defined(SECP256K1_WIDEMUL_INT64)`:

- `p521_fe_mul_inner` (L6-36) declares `uint32_t t[21]` at L9, fills `t[0]` to `t[20]` in the loop at L12-29, applies the last carry to `t[0]` and `t[1]` at L30-32, copies `t` to `r` at L33-35 and ends at L36.
- `p521_fe_sqr_inner` (L38-83) does the same with the array declared at L41 and the copy at L80-82.

The array is needed: `r` may be the same object as an input (in-place squaring is used throughout), so the result cannot be written to `r` while the inputs are still being read. Neither function calls `secp256k1_memclear_explicit`, and the string does not occur in the file.

In `p521/src/field_21x25_impl.h` (blob `0ba766e7`) every other function that keeps limbs in a local array `t` clears it: `p521_fe_impl_normalize` at L67, `p521_fe_impl_normalize_weak` at L81, `p521_fe_impl_normalize_var` at L108, `p521_fe_impl_normalizes_to_zero` at L127 and `p521_fe_impl_half` at L418. `p521_fe_impl_mul` and `p521_fe_impl_sqr` (L254-260) only forward to the two inner functions.

The header starts with a comment saying that it is generated by `p521/tools/gen_curve.py` and must not be edited. The generator's `emit_mul32` (L351-434) emits the two functions; the lines for the array are at L357 and L389 and the copy loops end at L382-383 and L429-430. No clear is emitted.

### What was run

Everything is in `findings/FND-108872/evidence/`; `README.txt` there describes the method and `results.txt` holds the output. In short:

- A test job runs on its own zero-filled stack. After it has returned, nothing on that stack is in use, so any non-zero byte is a leftover. The stack is searched for the limbs of known field values.
- **Field level.** The job multiplies (or squares) fixed inputs through the library's out-of-line `p521_fe_impl_mul` / `p521_fe_impl_sqr`, clears the result and the inputs with `p521_fe_clear`, and returns. Control: the same with `p521_fe_normalize`.
- **Public API.** `secp521r1_keypair_create`, `secp521r1_schnorrsig_sign`, `secp521r1_silentpayments_sender_create_outputs` and `secp521r1_context_randomize` each run once on a fresh stack, against the library object built with the library's own Makefile flags. A separate recorder build lists every product and square these calls compute and where it was made. The dead stack is searched for each of them.
- Each run is done twice: with the unmodified source, and with a copy in which one `secp256k1_memclear_explicit(t, sizeof(t))` is added at the end of each of the two functions. A value found in the first run and not in the second is on the stack only because of the array.

Results (x86-64 Linux; "limbs left" is for the field-level job after the caller cleared everything it owns):

| Compiler | Limbs left, mul / sqr | With the two clears | Found at the return of a public function with the unmodified source and not (or at fewer places) with the two clears |
|---|---|---|---|
| gcc 14.2.0 `-O1` | 21 / 21 of 21 | 0 / 0 | `context_randomize`: y of the new `ge_offset` |
| gcc 14.2.0 `-O2`, `-O3` | 20 / 20 | 0 / 0 | nothing secret |
| gcc 14.2.0 `-Os` | 21 / 21 | 0 / 0 | nothing secret |
| gcc 14.2.0 `-m32` `-O2`, `-Os` | 21 / 21 | 0 / 0 | nothing secret |
| clang 19.1.7 `-O1` | 21 / 21 | 0 / 0 | `keypair_create` and `context_randomize`: the last square made inside `p521_ecmult_gen`; `Z^-2` |
| clang 19.1.7 `-O2` | 21 / 21 | 0 / 0 | `context_randomize`: y of the new `ge_offset`; `Z^-2` |
| clang 19.1.7 `-O3` | 21 / 21 | 0 / 0 | `context_randomize`: y of the new `ge_offset`; both calls: the last product made inside `p521_ecmult_gen`; `Z^-2` |
| clang 19.1.7 `-Os` | 21 / 21 | 0 / 0 | both calls: the last product made inside `p521_ecmult_gen`; `Z^-2`; `context_randomize`: `Z^-3` |

In all ten settings `secp521r1_keypair_create` also leaves one more copy of the public key's y coordinate with the unmodified source; that value is public. `Z^-2` and `Z^-3` are the powers of the inverted Jacobian `Z` that `p521_ge_impl_set_gej` computes; "both calls" means `secp521r1_keypair_create` and `secp521r1_context_randomize`. `results.txt` has the exact lines.

The control (`p521_fe_normalize`, then `p521_fe_clear`) left no limbs in any setting. With gcc `-O2` and `-O3` on x86-64 the top limb of `t` stays in a register, which is why 20 limbs (500 of 521 bits) are found there and not 21.

### The `ge_offset` case

`p521_ecmult_gen_blind` (`p521/src/ecmult_gen_impl.h` L116-173), reached from `secp521r1_context_randomize`, computes the new blinding point `b * G` into the local `gb` (L160), converts it with `p521_ge_set_gej(&ecmult_gen_ctx->ge_offset, &gb)` (L161) and clears `gb` at L168. `p521_ge_impl_set_gej` (`p521/src/group_impl.h` L113-124) writes the affine coordinates into its argument, so the `gb.y` that L168 clears is the product of the last multiplication of the whole call. That same product is what `p521_fe_mul_inner` leaves in `t`. The recorder build confirms the identity (it compares the last recorded product with `ge_offset.y` in the context), and with clang `-O2`, `-O3` and gcc `-O1` all 21 limbs of it are found on the dead stack with the unmodified source and not with the two clears.

With the other settings later calls happen to overwrite that place. That is an effect of frame layout and call order, not something the source arranges.

### Checks made against this finding

1. *Is the leftover the caller's copy, or the test's own?* The expected value is computed on the ordinary stack before the job starts; the job stack is separate and zero-filled; the job clears its result and both inputs. Adding the clear to the two inner functions and changing nothing else removes the leftover.
2. *Is it one compiler's habit?* Ten settings of two compilers, including a native 32-bit build, show it at field level.
3. *Does it reach a public function?* Compiler dependent, as the table shows. With gcc at `-O2` (the optimisation level the library's Makefile uses by default) the only value left through the array is a second copy of the public key's y coordinate, which is not secret.
4. *Are secret-dependent values on the dead stack for other reasons?* Yes. In every setting several products made inside `p521_ecmult_gen` and `p521_ge_set_gej` are found with both builds; they sit in locals of the group functions. Those are the subject of other records (see `prior_art`) and are not claimed here. The table lists only values whose presence depends on the array.
5. *Did the two builds compute the same thing?* Public key, signature and silent payments output are byte-identical in both.
6. *Silent payments.* The last product made inside `p521_sp_create_shared_secret` is the y coordinate of the shared-secret point (checked by the recorder). In all ten settings it was overwritten by the output-key computation that follows, so it is not on the stack when `secp521r1_silentpayments_sender_create_outputs` returns. In two settings (clang `-O2`, `-O3`) an earlier product from that function is found with the patched library and not with the unmodified one: a leftover in a caller's frame whose survival changed with the frame layout.

### Limits

- One machine and two compilers. The field is meant for 32-bit targets; no ARM or RISC-V build was tested, and frame layout there will differ.
- Four public functions, one fixed input each.
- No key or scalar is recovered. The claim is that the library's stated wiping of secret temporaries has a gap in the 21x25 field, shown by measurement, and that the gap can keep a value on the stack that the calling code took care to clear.
- The programs ran in a disposable container. No container without network was available, so they were started through a small launcher that denies socket system calls (`nonet.c`).

### Sources

All from `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`, MIT, read only, blobs checked with `git hash-object` against `PIN-EXT-ext-libsecp521r1`: `p521/src/curves/secp521r1_field_mul.h`, `p521/src/field_21x25_impl.h`, `p521/src/field.h`, `p521/src/field_impl.h`, `p521/src/group_impl.h`, `p521/src/ecmult_gen_impl.h`, `p521/src/ecmult_const_impl.h`, `p521/src/modules/schnorrsig/main_impl.h`, `p521/src/modules/extrakeys/main_impl.h`, `p521/src/modules/silentpayments/main_impl.h`, `p521/tools/gen_curve.py`, `p521/README.md`, `p521/Makefile`, `src/util.h`. No upstream file is copied into this repository.
