---
id: "FND-119830"
type: "finding"
title: "p521_keccak_f1600 leaves 18 of the 25 SHAKE256 state lanes on the stack when built at -O3"
summary: "In rbitcoin-org/libsecp521r1 built at -O3 (gcc 14.2, clang 19.1), the SHAKE256 permutation keeps 18 of 25 lanes of its result in unwiped stack slots. After secp521r1_tagged_shake256 returns, 56 to 64 of 66 output bytes are still on the stack. -O1, -O2 and -Os builds leave nothing."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19T13:55:00Z"
updated: "2026-12-19T13:55:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-089111"
lease: "LSE-131496"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml (a deviation with no plausible path to a broken property; defence in depth). Reading the leftover needs a separate way to read stack memory that is no longer in use, the Makefile default (-O2) is not affected, and signing nonces are not exposed. It is above informational because p521/README.md states stack scrubbing as a security property, the functions wipe every object they name, and what is left in -O3 builds (the level the project's own benchmark instructions use) is hash output that callers treat as secret, such as the HD chaincode."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, under the condition that the library is built for x86-64 with gcc 14.2.0 or clang 19.1.7 at -O3, 18 of the 25 lanes of the state that p521_keccak_f1600 has just computed remain in stack memory that is no longer in use after the function returns, and after secp521r1_tagged_shake256 returns 56 (gcc) or 64 (clang) of its 66 output bytes remain there, contrary to the statement in p521/README.md lines 74-75 that secret temporaries are wiped. With -O1, -O2 and -Os nothing remains, and after secp521r1_schnorrsig_sign nothing remains at any tested level."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "The library is built at -O3 with one of the two measured compilers. The Makefile default (cc -O2) is not affected."
  - "Someone can read stack memory of the process that is no longer in use, before later calls overwrite it. The finding does not show how; it shows what is there to be read."
  - "Measured on x86-64 Linux with gcc 14.2.0 and clang 19.1.7. The copies are made by the compiler, so other versions and targets may differ in either direction."
evidence: "Compiled and ran my own programs against the pinned source (findings/FND-119830/evidence/, output in results.txt). They recompute every SHAKE256 state a call passes through, keep the lanes as search values in static storage, fill 192 KiB of unused stack with a marker, make the call, and search the same memory for each lane and for 8-byte pieces of the output. A control that stores four known words on purpose is found in every run. Fourteen compiler settings for the public functions, fourteen for the permutation alone, and two changes after which nothing is found."
evidence_receipts:
  - claim: "After p521_keccak_f1600 returns, 18 of 25 lanes of its result are on the stack with gcc -O3 (lanes 1-14, 16-19) and with clang -O3 (lanes 0-11, 13-17, 19); none with either compiler at -O1, -O2, -Os."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "x86-64 Linux, gcc 14.2.0 and clang 19.1.7 only; one input state. clang -O0 leaves lane 0; gcc -O0 leaves none."
    evidence_path: "findings/FND-119830/evidence/results.txt"
  - claim: "After secp521r1_tagged_shake256 with a 66-byte output returns, 18 lanes of the final state and 56 (gcc -O3) or 64 (clang -O3) of the 66 output bytes are on the stack; with a message longer than one block, lanes of the earlier state too."
    pin_index: 2
    method: "runner"
    result: "supports"
    limitations: "Three message lengths (66, 130, 200 bytes), one tag; output bytes are counted only when covered by an 8-byte piece found on the stack."
    evidence_path: "findings/FND-119830/evidence/results.txt"
  - claim: "After secp521r1_hd_master returns, 8 (gcc -O3) or 32 (clang -O3) of the 64 chaincode bytes are on the stack; 16 with gcc -O3 -flto and none with gcc -O3 -march=native."
    pin_index: 3
    method: "runner"
    result: "supports"
    limitations: "One 64-byte seed. With -flto the count depends on the calling program (an earlier, shorter driver gave 0). Words of the master scalar, reported earlier in FND-115788, are not counted here."
    evidence_path: "findings/FND-119830/evidence/results.txt"
  - claim: "After secp521r1_schnorrsig_sign returns, no lane of any state of the hash that gives the signing nonce is on the stack, in all fourteen settings."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "One key, one 32-byte message, auxiliary randomness given. Later work inside the same call reuses the memory; that is an observation, not a guarantee."
    evidence_path: "findings/FND-119830/evidence/results.txt"
  - claim: "The source wipes the objects it names: bc and t at the end of p521_keccak_f1600, and the whole state in p521_shake256_v4_finish."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Reading of shake256_impl.h L39-74 and L118-147; the copies found are not objects named in the source."
  - claim: "With p521_keccak_f1600 alone compiled at O2 by a function attribute (gcc -O3 otherwise), or with clang -O3 -fno-unroll-loops on the unchanged source, no lane and no output byte is found after any of the calls."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "An experiment in a scratch copy (one line changed) and one compiler flag; not a reviewed patch."
    evidence_path: "findings/FND-119830/evidence/results.txt"
finder_confidence: 0.9
prior_art: "MCP duplicate_check on the title (nearest 0.32, an open follow-up question of GRV-075249 asking whether p521_keccak_f1600 leaves round temporaries on the stack; no duplicate) and gh pr list --state all on shrincsnet/shrincs.review for keccak, f1600, sponge stack, SHAKE256 stack, lanes stack and spill SHAKE256 (2026-12-19). GRV-075264 read the same function without running it and named compiler-made copies as the point it could not check; this finding measures them. FND-110830 and FND-115788 measured words of parsed scalars left by the scalar-parsing code at gcc -O3 and clang -O2; here the object is the hash state in another file, the leftover is hash output and unreleased state rather than key words, clang -O2 is clean, and the functions reached differ. FND-108611 measured a table entry left by the generator multiplication at gcc -O3. A probe behind GRV-072880 searched for pieces of 16 or more bytes of the HD stream and found none; single lanes escape that search because the compilers store them out of order."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/shake256_impl.h"
    blob: "c83552060c21676b6322ce9bc6d93e13d68b273c"
    lines: "39-74"
    symbol: "p521_keccak_f1600 (wipes bc and t at L72-73)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/shake256_impl.h#L39-L74"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/shake256_impl.h"
    blob: "c83552060c21676b6322ce9bc6d93e13d68b273c"
    lines: "118-147"
    symbol: "p521_shake256_clear (L118-120), p521_shake256_v4_finish (L143-147)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/shake256_impl.h#L118-L147"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "787-798"
    symbol: "secp521r1_tagged_shake256"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L787-L798"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "47-79"
    symbol: "secp521r1_hd_master (squeezes 130 bytes at L63; chaincode copied at L72)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L47-L79"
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
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-075264"
    note: "That record read p521_keccak_f1600 without running it, found bc and t wiped, and named register and spill copies as lying outside what the C source guarantees. This finding runs the compiled function and reports which lanes are in fact left, in which builds, and after which public calls."
  - type: "cites"
    target: "FND-110830"
    note: "Same kind of measurement for the words of a parsed secret key (scalar_impl.h; gcc -O3, clang -O2 and -O3). This finding concerns another object in another file: the hash state. What is left is hash output and unreleased state, clang -O2 is clean, and the public functions reached are different."
follow_ups:
  - title: "Does the compiled p521_keccak_f1600 leave state lanes on the stack on aarch64 and on 32-bit ARM builds?"
    question: "On x86-64, p521_keccak_f1600 (p521/src/shake256_impl.h lines 39-74) leaves 18 of the 25 lanes of its result on the stack when built at -O3 with gcc 14.2.0 or clang 19.1.7, and none at -O1, -O2 or -Os. Build the pinned source for aarch64 (31 general registers) and for a 32-bit ARM target (where each lane is two machine words), at -O2, -O3 and -Os with gcc and clang, run the permutation on a state held in static storage, and search the unused stack afterwards for each lane of the result. How many lanes are found in each setting?"
    why: "The copies exist because 25 lanes do not fit into the registers of x86-64 once the loops are unrolled. A target with more registers may leave fewer, and a 32-bit target, which the library offers for small devices, may leave them at lower optimisation levels. Neither can be inferred from x86-64."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-shake256-hash-sizing"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "After a silent payments output is created at -O3, are lanes of the hash state that gave its tweak still on the stack?"
    question: "secp521r1_silentpayments_sender_create_outputs derives each output tweak with the library's SHAKE256 code and then multiplies the generator by it (p521/src/modules/silentpayments/main_impl.h). Built at -O3 with gcc 14.2.0 or clang 19.1.7, p521_keccak_f1600 leaves 18 of 25 lanes of its result in unused stack memory, and whether they survive depends on what the caller does afterwards. Recompute the state of the tweak hash for one recipient, run the function, and search the unused stack for each of its 25 lanes, for the last output of a call and for an earlier one. Are any found, and do they include the lanes that hold the tweak?"
    why: "An earlier stack search after this function looked for pieces of 16 or more bytes and found none; lanes are stored singly and out of order, so that search could not see them. The tweak is the secret that links a payment to its recipient."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

`p521/README.md`, lines 74-75, lists explicit stack scrubbing: secret temporaries are wiped with `secp256k1_memclear_explicit`. In `p521/src/shake256_impl.h`, `p521_keccak_f1600` (lines 39-74) ends by wiping its two locals `bc` and `t`, and `p521_shake256_v4_finish` (lines 143-147) wipes the whole state after squeezing.

## The issue

This is about the P-521 library libsecp521r1, not about SHRINCS. Those wipes cover the objects the source names. Built at `-O3` with gcc 14.2 or clang 19.1, the compiled `p521_keccak_f1600` keeps 18 of the 25 lanes of the state it has just computed in unwiped stack slots of its own. After `secp521r1_tagged_shake256` returns, 56 (gcc) or 64 (clang) of its 66 output bytes are still in unused stack memory, together with lanes that were never output.

## Does it matter

As defence in depth. Reading the leftover needs a separate way to read unused stack memory. What is left is hash output that callers treat as secret: after `secp521r1_hd_master`, 8 (gcc) or 32 (clang) of the 64 chaincode bytes. Signing is not affected: nothing was found after `secp521r1_schnorrsig_sign`. Builds at `-O1`, `-O2` (the Makefile default) and `-Os` leave nothing.

## What would fix it

Keep the compiler from unrolling this one function. With `p521_keccak_f1600` alone compiled at O2 through a function attribute (gcc), or with `-fno-unroll-loops` (clang), nothing was left in my runs. Otherwise clear a block of stack after the permutation, or state in the README that wiping covers named objects only.

## Words I introduce

None.

## Details

### Scope

The subject is `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`). The finding was made under `TASK-089111`, which asks whether the SHAKE256 call that derives the generator blinding from secret input is sound. Measuring how the SHAKE256 code treats secret material in memory was part of that work; the closing record of the lease answers the question as asked, and this finding is the part that is not a null result.

### What the source does

`p521_keccak_f1600` (`shake256_impl.h` L39-74) works on the 25 lanes in place through the pointer it is given, uses two locals, `bc[5]` and `t`, and wipes both at L72-73. `p521_shake256_v4_finish` (L143-147) pads, squeezes into the caller's buffer and calls `p521_shake256_clear` (L118-120), which wipes the whole state struct. Every object the source names on this path is cleared. Several earlier records read this code and concluded the same, correctly: the wipes are there and cannot be removed by the compiler.

### What was measured

`evidence/perm_only.c` puts a state in static storage, fills 64 KiB of unused stack with a marker byte, calls `p521_keccak_f1600` once through a function that is not inlined, and searches the same stack memory for each of the 25 lanes of the result and of the input. Because the state itself is not on the stack, any lane found there was stored by the compiled permutation.

Lanes of the result found, of 25 (`results.txt`, part 1):

| Compiler | Setting | Lanes left | Which |
|---|---|---|---|
| gcc 14.2.0 | `-O0`, `-O1`, `-O2`, `-Os` | 0 | |
| gcc 14.2.0 | `-O3` | 18 | 1-14, 16-19 |
| gcc 14.2.0 | `-O3 -fno-tree-vectorize` | 18 | same |
| gcc 14.2.0 | `-O3 -fno-unroll-loops -fno-peel-loops` | 18 | same |
| clang 19.1.7 | `-O1`, `-O2`, `-Os` | 0 | |
| clang 19.1.7 | `-O0` | 1 | 0 |
| clang 19.1.7 | `-O3` | 18 | 0-11, 13-17, 19 |
| clang 19.1.7 | `-O3 -fno-vectorize -fno-slp-vectorize` | 18 | same |
| clang 19.1.7 | `-O3 -fno-unroll-loops` | 0 | |

No lane of the input is found in any setting.

`evidence/shake_residue.c` does the same around public functions. Before each call it recomputes, with the library's own absorb functions, every state the call will pass through: the state after each permutation that happens while absorbing, and the final state, whose first lanes are the output. It also counts how many output bytes are covered by an 8-byte piece of the output found on the stack.

After the call has returned (`results.txt`, part 2):

| Call | gcc `-O3` | clang `-O3` | both, `-O1` `-O2` `-Os` |
|---|---|---|---|
| `secp521r1_tagged_shake256`, 66-byte message: lanes of the final state | 18 | 18 | 0 |
| same call: output bytes, of 66 | 56 | 64 | 0 |
| `secp521r1_tagged_shake256`, 130- and 200-byte message: lanes of the state after the first block | 12 | 1 | 0 |
| `secp521r1_hd_master`: lanes of the final state | 1 | 10 | 0 |
| `secp521r1_hd_master`: chaincode bytes, of 64 | 8 | 32 | 0 |
| `secp521r1_hd_derive_priv`, hardened: chaincode bytes of the child, of 64 | 8 | 32 | 0 |
| `secp521r1_schnorrsig_sign`: lanes of any state of the nonce hash | 0 | 0 | 0 |
| `secp521r1_context_randomize`: lanes of the state of the blinding hash | 0 | 0 | 0 |

With gcc, the lanes left are 1 to 14 and 16 to 19 of the final state. Lanes 1 to 8 hold output bytes 8 to 65, lanes 9 to 16 are the part of the rate that a 66-byte output never releases, and lanes 17 to 19 belong to the capacity. Three further gcc settings leave the `secp521r1_tagged_shake256` rows as they are (18 or 19 lanes, 56 bytes) and differ in the HD rows. With `-O3 -march=native` the chaincode rows are 0 and one lane of the final state remains after `secp521r1_hd_master`. With `-O3 -flto`, 8 lanes and 16 chaincode bytes remain after `secp521r1_hd_master` and none after the hardened child; an earlier run of a shorter version of the same program gave 0 in both HD rows, so with link-time optimisation the result depends on the calling program. The 64-bit-multiply build (`-DUSE_FORCE_WIDEMUL_INT64`) gives the numbers of the first column, except 2 lanes instead of 1 after `secp521r1_hd_master`.

The same program also calls `secp521r1_ecdh` with its default hash, which is this SHAKE256 code with a 32-byte output: 24 (gcc `-O3`) and 32 (clang `-O3`) of the 32 shared-secret bytes are found afterwards, 0 at the lower levels. The ECDH module is outside the files listed for this review; the number is given only to show that the leftover does not depend on which function called the hash.

### Where the copies come from

Not from the vectorisers: switching them off changes nothing with either compiler (table above). At `-O3` both compilers expand the short fixed-count loops of the permutation into straight-line code and treat the 25 lanes as separate values. x86-64 has fewer registers than that, so most lanes are kept in stack slots that belong to no named object, and the last value written to each slot is a lane of the final round. The function then stores the lanes back through the pointer and returns; its two named locals are wiped, the slots are not. The compiled code agrees (`results.txt`, part 4): with gcc `-O2` the function is 140 instructions with its loops intact and 4 stores to stack slots; with gcc `-O3` it is 378 instructions with 2 jumps and 40 stores into 21 distinct stack slots. With clang, `-fno-unroll-loops` removes the copies. With gcc, the switches `-fno-unroll-loops -fno-peel-loops` do not, but compiling this one function at O2 does.

Whether the lanes are still there when a public function returns depends on what that function does after its last hash call. `secp521r1_tagged_shake256` returns at once. `secp521r1_hd_master` only reduces and copies, so part survives. `secp521r1_schnorrsig_sign` hashes the nonce early and then multiplies, hashes again and verifies its own signature, and the later work reuses the memory: nothing was found there in any of the fourteen settings. `secp521r1_context_randomize`, the function the task asks about, hashes first and then multiplies the generator: no lane of its hash state was found in any of the fourteen settings either (last block of each run in part 2).

### The changes that were tried

`run.sh`, part 3, makes a scratch copy of the source in which one line is changed, so that `p521_keccak_f1600` alone carries a function attribute asking gcc to compile it at O2, and builds everything else at `-O3`. It also builds the unchanged source with clang `-O3 -fno-unroll-loops`. In both builds every row of the second table is 0, with the control still found. These are experiments that show a remedy exists, not proposed patches. The attribute is specific to gcc and the flag applies to the whole translation unit.

### Checks made against this finding

1. *Is it the test's own copy?* The search values are in static storage. The recomputation of the states happens before the stack is filled with the marker. In `perm_only.c` the state is in static storage too, so the stack copy cannot be the program's.
2. *Does the search find what is there?* Each run first stores four known words on the stack on purpose and requires all four to be found.
3. *Is it one compiler?* Two compilers, and the same count of 18 lanes, at the level the project's benchmark instructions use (`p521/BENCHMARKING.md` names `-O3` and `CC=clang CFLAGS=-O3`).
4. *Does it contradict earlier executed results?* No. An earlier stack search after signing and after silent payments output creation (the record cited as prior work) found nothing with gcc at `-O0`, `-O2`, `-O3` and `-Os`; this agrees with the zero row for signing, and that search looked for pieces of 16 bytes or more, which single lanes stored out of order cannot match.
5. *Is it already filed?* Earlier findings report words of parsed scalars and one table entry left by compiler-made copies. None concerns the hash state, and several null results state that the SHAKE256 state is fully wiped, which holds for the named object.

### Limits

- One machine (x86-64 Linux), gcc 14.2.0 and clang 19.1.7; one input per call. Other versions and targets may differ.
- A lane counts as found only if all its 8 bytes occur on the stack; partial copies are not searched.
- No use of the leftover is shown. In particular, 18 lanes do not determine the state: seven lanes, among them five of the capacity, are missing with gcc. The claim is that the stated wiping does not hold for hash output in these builds.
- The programs ran in a disposable container, started through a launcher that denies socket system calls, because no container without network was available.

### Sources

`rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`, MIT, read only, blobs checked against `PIN-EXT-ext-libsecp521r1`: `p521/src/shake256_impl.h`, `p521/src/shake256.h`, `p521/src/p521_impl.h`, `p521/src/modules/hd/main_impl.h`, `p521/README.md`; also read at the same commit: `p521/BENCHMARKING.md`, `p521/Makefile`. No upstream file is copied into this repository.
