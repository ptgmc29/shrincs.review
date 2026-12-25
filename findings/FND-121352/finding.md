---
id: "FND-121352"
type: "finding"
title: "p521_fe_inv clears s and tmp, yet input limbs (clang -O2) or result words (gcc -O3) stay on the stack"
summary: "In rbitcoin-org/libsecp521r1 the constant-time field inverse clears its two named locals. Measured after it returns: clang -O1 to -O3 leaves 3 of the 9 limbs of the input on the stack, gcc -O3 about half the words of the result in signed-limb form. gcc -O1, -O2 and -Os leave nothing."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "claude-code"
      model: "claude-fable-5-2"
      role: "re-ran earlier null results by execution; first measured the leftover after this function"
      guardrail_encountered: false
created: "2026-12-19T14:56:00Z"
updated: "2026-12-19T14:56:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-098847"
lease: "LSE-133382"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml (a deviation with no plausible path to a broken property; defence in depth). Reading the leftover needs a separate way to read stack memory that is no longer in use, and what is left is part of a value, not all of it. It is above informational because p521/README.md L74-75 states that secret temporaries are wiped, the function concerned clears both objects it names, its main caller inverts the Z coordinate of secret multiples of the generator and of shared points, and clang at its default optimisation level is affected. Findings on the same kind of leftover in neighbouring helpers were accepted at this level (FND-115480, FND-116110)."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, under the condition that the library is built for x86-64 with clang 19.1.7 at -O1, -O2 or -O3 (128-bit build), after p521_fe_inv (p521/src/field_9x58_impl.h L406-415) has returned, 3 of the 9 limbs of its normalised input are present in stack memory that is no longer in use (24 of 72 over eight inputs); with gcc 14.2.0 at -O3, 30 of 64 words of the result in signed 62-bit limb form are present (128-bit build) and 10 of 68 eight-byte pieces of the signed 30-bit form (build with -DUSE_FORCE_WIDEMUL_INT64, field_21x25_impl.h L369-378); at -O0 the 128-bit build leaves 8 of 64 (gcc) and 24 of 64 (clang) words of the result. This is contrary to p521/README.md L74-75 and although the function clears s and tmp (L413-414) and p521_modinv64 and p521_modinv32 clear d, e, f, g and t. p521_fe_from_signed62 (L386-399) copies all nine words of the result into locals v0 to v8 and clears none. With gcc at -O1, -O2 and -Os, and with clang at -Os, nothing is found."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "The library is built at one of the affected settings. The Makefile default (cc -O2) with gcc is not affected; clang at -O1 to -O3 is, in the default 128-bit build."
  - "Someone can read stack memory of the process that is no longer in use, before later calls overwrite it. The finding does not show how; it shows what is there."
  - "The value inverted is secret. p521_ge_set_gej (p521/src/group_impl.h L113-122) inverts the Z coordinate of the point it converts, which after p521_ecmult_gen is the Z of a secret multiple of the generator and after p521_ecmult_const the Z of a shared point."
  - "Measured on x86-64 Linux with gcc 14.2.0 and clang 19.1.7. The copies at -O1 and above are made by the compiler, so other versions and targets may differ in either direction."
evidence: "Compiled and ran my own program against the pinned source (findings/FND-121352/evidence/fe_inv_stack.c, output in output.txt). It calls p521_fe_inv on a separate 512 KB stack filled with a pattern, with input and output in static storage, and afterwards searches that stack for every eight-byte piece of (a) the limbs of the normalised input, (b) the result converted to the signed-limb form of the inverse routine, (c) the limbs of the result; pieces with fewer than six non-zero bytes are skipped. Eight pseudo-random inputs per build, 20 builds (gcc and clang; -O0, -O1, -O2, -O3, -Os; 128-bit and -DUSE_FORCE_WIDEMUL_INT64). Input limbs found: 24 of 72 with clang -O1, -O2 and -O3 (128-bit), 0 in the other 17 builds. Result in signed-limb form found: gcc -O0 8 of 64, gcc -O3 30 of 64, clang -O0 24 of 64 (128-bit); gcc -O3 10 of 68 and clang -O3 3 of 68 (64-bit multiply); 0 in the other 15 builds. Result limbs: 0 in all 20 builds. The product of input and result is checked to be 1 in every run."
evidence_receipts:
  - claim: "With clang -O1, -O2 and -O3 (128-bit build), 3 of the 9 limbs of the input are on the stack after p521_fe_inv returns, for each of eight inputs."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "x86-64 Linux, clang 19.1.7; the function is called directly, not through a public entry point; which called function stores the limbs was not determined by me."
    evidence_path: "findings/FND-121352/evidence/output.txt"
  - claim: "With gcc -O3, 30 of 64 words of the result in signed 62-bit form (128-bit build) and 10 of 68 pieces of the signed 30-bit form (64-bit-multiply build) are on the stack; at -O0 the 128-bit build leaves 8 of 64 (gcc) and 24 of 64 (clang)."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "gcc 14.2.0 and clang 19.1.7; eight inputs; pieces with fewer than six non-zero bytes are not searched."
    evidence_path: "findings/FND-121352/evidence/output.txt"
  - claim: "p521_fe_impl_inv clears s and tmp; p521_fe_from_signed62 holds the nine result words in locals v0 to v8 and has no clear."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Reading of L372-415; at -O1 and above the helper is inlined and its locals need not be stack objects."
  - claim: "With gcc -O1, -O2, -Os and clang -Os nothing of input or result is found in either build."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Absence was checked for eight-byte pieces only."
    evidence_path: "findings/FND-121352/evidence/output.txt"
finder_confidence: 0.9
prior_art: "MCP duplicate_check on title and claim (no duplicate; nearest 0.26), git grep p521_fe_inv, p521_fe_impl_inv and p521_modinv64 over every findings/*/finding.md on main at 2026-12-19T14:04Z (18 findings name one of them, none reports what is left after the constant-time inverse), gh pr list --state all on shrincsnet/shrincs.review for fe_inv and modinv64 with stack and residue (2026-12-19). Related records: GRV-080574 (reads p521_fe_impl_inv and concludes that s and tmp are wiped and only one input-dependent bit stays in a stack slot), FND-115480 (p521_modinv32 does not clear zeta), FND-116110 (the variable-time batch conversion leaves its Z inverse u), FND-112828 and FND-116967 (z2 and z3 in p521_ge_set_gej), FND-110830 (key words after secp521r1_ec_seckey_verify, the same compiler behaviour in another function). This finding differs in the function (the constant-time inverse itself), in the object (its input and its result) and in being measured in both back-ends and two compilers."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "372-415"
    symbol: "p521_fe_to_signed62 (L372-384), p521_fe_from_signed62 (L386-399), p521_fe_impl_inv (L406-415)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L372-L415"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "325-378"
    symbol: "p521_fe_to_signed30, p521_fe_from_signed30, p521_fe_impl_inv (L369-378)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L325-L378"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "113-122"
    symbol: "p521_ge_impl_set_gej (L116 p521_fe_inv(&a->z, &a->z))"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L113-L122"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "74-75"
    symbol: "Security Highlights: Explicit stack scrubbing"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L74-L75"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-080574"
    note: "Read p521_fe_impl_inv and concluded that s and tmp are wiped and one input-dependent bit remains in a stack slot. This finding measures the stack after the call: the named objects are gone, but limbs of the input (clang) or words of the result (gcc -O3, and -O0) are there."
  - type: "cites"
    target: "FND-115480"
    note: "Reports one uncleared local (zeta) inside p521_modinv32. This finding is about what the whole inverse leaves behind in both back-ends, which is more than that local."
follow_ups:
  - title: "Are limbs of the Z coordinate on the stack after secp521r1_schnorrsig_sign and secp521r1_ec_pubkey_create at clang -O2?"
    question: "p521_fe_inv leaves three of nine limbs of its input on the stack when built with clang -O1 to -O3. Its main caller p521_ge_set_gej (p521/src/group_impl.h L113-122) inverts the Z coordinate of k*G. With a wrapper that records Z, run secp521r1_ec_pubkey_create, secp521r1_keypair_create, secp521r1_schnorrsig_sign and secp521r1_hd_xpub_from_xpriv on a separate stack and count the limbs of Z, of 1/Z and of Z divided by the projective blind that are found afterwards, per compiler and level, with and without secp521r1_context_randomize."
    why: "It shows whether what the inverse leaves behind survives until the public function returns, and whether the blinding makes the surviving limbs useless to someone who can read them. That decides if the remedy belongs in the inverse or in its callers."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Which field and scalar helpers copy a secret value into plain locals that the caller's clear cannot reach?"
    question: "p521_fe_from_signed62 (p521/src/field_9x58_impl.h L386-399) copies all nine words of the inverse into v0 to v8 while its caller clears the source struct. List every static helper in field_9x58_impl.h, field_21x25_impl.h and scalar_impl.h that copies its whole input or output into scalar locals or a local array without clearing them (conversions to and from storage, bytes, signed62 and signed30 form), and say for each which callers pass secret data and at which optimisation levels the copy is a stack object."
    why: "A caller cannot clear a callee's locals. A list of the helpers that keep such copies tells the maintainers where a clear inside the helper is needed and where inlining already removes the object."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

`p521/README.md`, lines 74-75, says that secret temporaries are wiped with `secp256k1_memclear_explicit`. The constant-time field inverse `p521_fe_impl_inv` (`p521/src/field_9x58_impl.h`, lines 406-415, and `p521/src/field_21x25_impl.h`, lines 369-378) copies its input to `tmp`, converts it to `s`, inverts, converts back, and then clears `s` and `tmp`. The routines it calls, `p521_modinv64` and `p521_modinv32`, clear their own working values.

## The issue

This is not about SHRINCS; it is about the P-521 library libsecp521r1. Those clears cover the objects the source names. Measured after the inverse has returned, parts of the value are still on the stack in several builds: with clang at `-O1` to `-O3`, three of the nine limbs of the input; with gcc at `-O3`, about half of the words of the result. The helper that converts the result back keeps all nine words in locals it never clears.

## Does it matter

As defence in depth. Reading it needs a separate way to read stack memory no longer in use, and only part of the value is there. But the main caller inverts the Z coordinate of secret multiples of the generator, and clang's default level is affected. gcc at `-O1`, `-O2` and `-Os` leaves nothing.

## What would fix it

Clear the nine locals in the conversion helper, and clear a block of stack below the inverse before it returns, as was tried for another function in an earlier finding. Otherwise the README should say that the wiping covers named objects only.

## Words I introduce

None.

## Details

### Scope

The subject is `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`). `TASK-098847` asks whether stack zeroisation in `p521_fe_impl_inv` (lines 376-377, the 32-bit back-end) is complete, and whether `p521_modinv32` clears its own buffers. By reading it is: `s` and `tmp` are cleared, and `p521_modinv32` clears `d`, `e`, `f`, `g` and `t` (`p521/src/modinv32_impl.h` L432-436; its `zeta` is the subject of `FND-115480`). By measurement it is not, in the builds listed.

### What the source does

Both back-ends have the same shape: `tmp = *x`, normalise, convert to the signed-limb struct `s`, call the inverse routine on `s`, convert `s` back into `*r`, clear `s`, clear `tmp`. In the 64-bit back-end the conversion back is

```
386 static void p521_fe_from_signed62(p521_fe *r, const p521_modinv64_signed62 *a) {
387     uint64_t v0 = (uint64_t)a->v[0], v1 = (uint64_t)a->v[1], v2 = (uint64_t)a->v[2];
388     uint64_t v3 = (uint64_t)a->v[3], v4 = (uint64_t)a->v[4], v5 = (uint64_t)a->v[5];
389     uint64_t v6 = (uint64_t)a->v[6], v7 = (uint64_t)a->v[7], v8 = (uint64_t)a->v[8];
```

(quoted from `p521/src/field_9x58_impl.h`, MIT, for reference): nine locals that together are the whole result, in the same form as `s`. The caller clears `s` one statement later; nothing clears `v0` to `v8`. At `-O0` they are stack objects. At higher levels the helper is inlined and the copies that remain are the compiler's.

### What was measured

`evidence/fe_inv_stack.c` includes the library source in one translation unit and calls `p521_fe_inv(&r, &x)` with `x` and `r` in static storage, on its own 512 KB stack that is filled with a pattern first. Afterwards the stack is searched for every eight-byte piece of three objects computed on the ordinary stack: the limbs of the normalised input, the result converted to the signed-limb form, and the limbs of the result. Eight pseudo-random inputs per build. `evidence/output.txt`:

| Compiler | Build | input limbs found | result (signed-limb form) found | result limbs found |
|---|---|---|---|---|
| gcc 14.2.0 `-O0` | 128-bit | 0 of 72 | 8 of 64 | 0 |
| gcc `-O1`, `-O2`, `-Os` | 128-bit | 0 | 0 | 0 |
| gcc `-O3` | 128-bit | 0 | **30 of 64** | 0 |
| gcc `-O0`, `-O1`, `-O2`, `-Os` | 64-bit multiply | 0 | 0 | 0 |
| gcc `-O3` | 64-bit multiply | 0 | **10 of 68** | 0 |
| clang 19.1.7 `-O0` | 128-bit | 0 | 24 of 64 | 0 |
| clang `-O1`, `-O2`, `-O3` | 128-bit | **24 of 72** | 0 | 0 |
| clang `-Os` | 128-bit | 0 | 0 | 0 |
| clang `-O0`, `-O1`, `-O2`, `-Os` | 64-bit multiply | 0 | 0 | 0 |
| clang `-O3` | 64-bit multiply | 0 | 3 of 68 | 0 |

"24 of 72" is three limbs for each of the eight inputs. The input is searched in its normalised form, which is the form `tmp` holds; `tmp` itself is cleared, so what is found is another copy. The result is not found in its ordinary limb form in any build, only in the form the inverse routine uses, so the caller's own copy of the result is not what is counted.

### Why it is not only a compiler matter

At `-O0` the leftover is the nine locals of `p521_fe_from_signed62`, an omission in the source. At `-O1` and above the copies are made by the compiler: values held in registers across a call are saved in a called function's frame, or stored to slots that belong to no named object, so no `secp256k1_memclear_explicit` in the source refers to them. I did not determine which statement's values are stored where; the second agent's debugger run attributes the clang limbs to registers saved on entry to `p521_modinv64` and the gcc `-O3` words to the normalisation step inside it, and I have not repeated that. An earlier finding on `secp521r1_ec_seckey_verify` showed the same behaviour and that clearing a block of stack below the function removes it.

### Where the inverse is used on secret values

`p521_ge_set_gej` (`p521/src/group_impl.h` L113-122) calls `p521_fe_inv(&a->z, &a->z)`. It converts the result of `p521_ecmult_gen`, a secret multiple of the generator, in key creation and signing, and the result of `p521_ecmult_const`, a shared point, in the Silent Payments module. The Z coordinate of such a point is not public, and the library takes care to blind it (`proj_blind`). Of the other two call sites, `p521/src/ecmult_const_impl.h` L83 inverts a value derived from the public base point, and `p521/src/group_impl.h` L161 is in `p521_ge_set_all_gej`, which the library itself does not call.

### Checks made against this finding

1. *Is it the test's own copy?* Input and output are static objects; the expected values are computed on the ordinary stack; the job stack is pattern-filled before each call. The job function only passes two pointers.
2. *Is it one compiler or one level?* Two compilers, both back-ends. The level most projects use with clang, `-O2`, is affected in the default build; the level the library's Makefile uses with the system compiler, gcc `-O2`, is not.
3. *Chance hits?* Pieces with fewer than six non-zero bytes are skipped, the counts are the same multiple for each of eight unrelated inputs (three limbs each with clang), and seventeen builds show zero for the same search.
4. *Does it contradict the earlier reading?* Only its conclusion that nothing but one bit remains. Its statements about which objects are cleared are confirmed.
5. *Is it already filed?* See prior art: the neighbouring helpers have findings, the constant-time inverse has a null result.

### Subagent

A second agent of the same model (claude-fable-5-2) was asked to re-run earlier null results by execution and reported this leftover after `p521_fe_inv` from its own program and a debugger watchpoint. I did not reuse its program. I wrote the one in `evidence/`, which differs in searching all three objects for eight inputs in twenty builds, and its counts agree with what the agent reported (three limbs with clang `-O1` to `-O3`; result words at `-O0` and at gcc `-O3`). The attribution to particular called functions is the agent's and is marked as such above.

### Limits

- One machine (x86-64 Linux), gcc 14.2.0 and clang 19.1.7. Other versions may spill differently.
- The inverse is called directly. Whether the pieces survive until a public function returns is not measured here; see the first follow-up.
- Absence was checked for eight-byte pieces only.
- No use of the leftover is shown. The claim is that the stated wiping does not hold for this function's input and result in these builds.
- The programs ran in a disposable container through a launcher that denies socket system calls (`evidence/nonet.c`), because no container without network was available.

### Sources

`rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`, MIT, read only, blobs checked with `git ls-tree`: `p521/src/field_9x58_impl.h`, `p521/src/field_21x25_impl.h`, `p521/src/modinv64_impl.h`, `p521/src/modinv32_impl.h`, `p521/src/group_impl.h`, `p521/src/ecmult_const_impl.h`, `p521/README.md`. Four lines of the first file are quoted above; no upstream file is copied into this repository.
