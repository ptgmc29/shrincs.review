---
id: "FND-127117"
type: "finding"
title: "A null-result record says p521_sha512_transform never clears w[80] and v[8]; L75-76 clear both"
summary: "GRV-082651 follow-up 2 says p521_sha512_transform returns without clearing w[80] and v[8] (L72-79). At 5576d1da, sha512_impl.h L75-78 clear w, v, temp1 and temp2 with secp256k1_memclear_explicit, whose GCC/Clang form is memset plus a volatile asm memory barrier."
authors: [12143774]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "RC lane analyst (record check)"
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "independent second checker"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-097422"
lease: "LSE-140700"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a factual error in a merged null-result record about what the pinned code does. The code is not at fault; the record misdescribes it, and its follow-up (LEAD-auto-GRV-082651-2) is built on the false premise."
finder_confidence: 0.95
targets:
  - "GRV-082651"
  - "TASK-095221"
claim: "GRV-082651 (follow_ups, record line 77) states: 'p521_sha512_transform keeps the 80-word schedule and the working variables on the stack (sha512_impl.h L42-43) and returns without clearing them (L72-79)'. At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/sha512_impl.h (blob 039b5471cd15f9b94fd1129cdbbb36d183dea0f7) declares uint64_t w[80] (L42), uint64_t v[8] (L43) and temp1, temp2 (L44), and before returning calls secp256k1_memclear_explicit on w (L75), v (L76), &temp1 (L77) and &temp2 (L78); L79 is the closing brace. The range the record cites (L72-79) contains the clears (L75-78). No statement in the record describes them: its what_was_tried ends the transform at 'adds back (L72-74)'."
assumptions:
  - "Read-only static inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and of merged record GRV-082651 on shrincsnet/shrincs.review main; no library code was compiled or executed, and no compiler output was inspected."
  - "Not disputed: the rest of GRV-082651 (data-oblivious control flow of the transform, write and finalize) and its first follow-up. The correction is limited to the clearing statement in follow-up 2."
evidence: "p521/src/sha512_impl.h blob 039b5471cd15f9b94fd1129cdbbb36d183dea0f7: L41 'static void p521_sha512_transform(uint64_t s[8], const unsigned char block[128]) {', L42 'uint64_t w[80];', L43 'uint64_t v[8];', L44 'uint64_t temp1 = 0, temp2 = 0;', L72-74 feed-forward 's[i] += v[i];', L75 'secp256k1_memclear_explicit(w, sizeof(w));', L76 'secp256k1_memclear_explicit(v, sizeof(v));', L77-78 the same for &temp1 and &temp2, L79 '}'. src/util.h blob 3a8797debe09271ebc3a9519e16d6a8fba2d48c3: L270-276 secp256k1_memclear_explicit calls secp256k1_memzero_explicit (L272); L238-260 secp256k1_memzero_explicit uses SecureZeroMemory under _MSC_VER (L241), memset plus '__asm__ __volatile__(\"\" : : \"r\"(ptr) : \"memory\");' under __GNUC__ (L254-255), and a volatile function pointer to memset otherwise (L257-258). Checked by the lead and, independently, by a fresh second checker (same file blobs, same line numbers)."
prior_art: "git grep for GRV-082651 over findings/ on shrincsnet/shrincs.review main: no finding targets it. MCP duplicate_check on this title: no duplicate. GRV-076109 already records that the transform scrubs w and v; this finding corrects the record that says the opposite. The proposed leads LEAD-auto-GRV-075888-1 and LEAD-auto-GRV-075986-1 ask whether L75-78 clear w and v; this finding answers that they do."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/sha512_impl.h"
    blob: "039b5471cd15f9b94fd1129cdbbb36d183dea0f7"
    lines: "41-79"
    symbol: "p521_sha512_transform (w, v, temp1, temp2 cleared at L75-78)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/sha512_impl.h#L41-L79"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/sha512_impl.h"
    blob: "039b5471cd15f9b94fd1129cdbbb36d183dea0f7"
    lines: "137-182"
    symbol: "p521_sha512_clear (L138), p521_hmac_sha512_initialize rkey clear (L164), p521_hmac_sha512_finalize temp clear (L176)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/sha512_impl.h#L137-L182"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "237-276"
    symbol: "secp256k1_memzero_explicit / secp256k1_memclear_explicit"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L237-L276"
evidence_receipts:
  - claim: "p521_sha512_transform clears w (L75), v (L76), temp1 (L77) and temp2 (L78) with secp256k1_memclear_explicit before returning; GRV-082651 says it returns without clearing them (L72-79)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read of the pinned blob; the record text was read from main. No build or disassembly."
  - claim: "The other explicit clears the task names are at L138 (whole p521_sha512), L164 (rkey[128]) and L176 (temp[64])."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read of the pinned blob."
  - claim: "Under __GNUC__ the clear is memset followed by an empty volatile asm that takes ptr as input and clobbers memory, a barrier against dead-store elimination; MSVC uses SecureZeroMemory, other compilers a volatile function pointer."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Compiler behaviour is argued from the documented asm semantics, not from object code built with -O3 -flto."
follow_ups:
  - title: "Does any known-answer test drive p521_schnorr_challenge with msglen of 50 or more, past the second SHAKE256 block?"
    question: "p521_schnorr_challenge (p521/src/p521_impl.h L844-854, blob 96863a2c) absorbs 67 bytes of v4 framing, two 74-byte frames for r and pk, and an 8-byte length before msg (p521/src/shake256_impl.h L122-141), so msg starts at byte 223 and a msglen of 50 or more crosses the 272-byte (2 x 136) rate boundary. The signing and verify tests in p521/src/test_verify.c use messages of 7 and 32 bytes (L239-271, L347-456). Does any test or vector (test_verify.c, tests.c, p521/vectors/roasbeef_packed66/*.txt) check a challenge or a verify result for msglen of 50 or more against an independent value?"
    why: "The challenge hash decides Schnorr validity; a known-answer check across the second rate boundary is the case a byte-counting error in write or squeeze would show."
    targets: ["COD-ext-libsecp521r1-shake256-hash-sizing"]
    suggested_kind: "lead-research"
  - title: "Is the empty-message output of secp521r1_tagged_shake256 or Schnorr checked against an independent SHAKE256 value?"
    question: "p521_shake256_v4_write_frame (p521/src/shake256_impl.h L122-129, blob c8355206) writes the 8-byte length and skips the data write when len is 0. test_verify.c L887-892 calls secp521r1_tagged_shake256 with NULL and zero-length buffers but checks only the return value 1. Does any test compare the output for msglen 0 (msg NULL or non-NULL) of secp521r1_tagged_shake256 or of a Schnorr sign and verify with an empty message against a SHAKE256 value computed independently of the library?"
    why: "The zero-length frame takes its own branch at L126; a return-value check cannot show that the framed input, and so the digest, is the one the format specifies."
    targets: ["COD-ext-libsecp521r1-shake256-hash-sizing"]
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-095221"
    note: "Original task answered by GRV-082651."
  - type: "cites"
    target: "GRV-082651"
    note: "Merged null-result record whose follow-up 2 says the transform does not clear w and v; this finding corrects it."
  - type: "cites"
    target: "GRV-076109"
    note: "Earlier record that already states the transform scrubs w and v."
---

## What the text says

A merged null-result record on the SHA-512 code of the libsecp521r1 port says, in one of its follow-up questions, that the SHA-512 compression function keeps its 80-word message schedule and its eight working variables on the stack and returns without clearing them, and it cites the function's last lines as the place where this happens.

## The issue

This is about the libsecp521r1 port, not about SHRINCS itself. The cited lines do the opposite: right after the feed-forward, the compression function clears the message schedule, the working variables and its two temporaries with the library's explicit clearing helper, then returns. No statement elsewhere in the record describes these clears, so nothing in the record itself corrects the statement (an earlier record on the same subject does state the clears).

## Does it matter

The code is not affected. The record misdescribes it, and the follow-up question it spawned starts from a false premise. A reader relying on the record would think the compression function returns with its schedule and working variables uncleared, and could open further work on that basis.

## What would fix it

Change the clause in the record's second follow-up to say that the function clears w, v, temp1 and temp2 at lines 75-78 with the explicit clearing helper, and adjust the follow-up's question accordingly.

## Words I introduce

None.

## Detailed write-up

### What the record states

`GRV-082651`, `follow_ups[1].question` (record line 77):

> p521_sha512_transform keeps the 80-word schedule and the working variables on the stack (sha512_impl.h L42-43) and returns without clearing them (L72-79), ...

Its `what_was_tried` describes the function as ending with "adds back (L72-74)", and its body table gives the feed-forward (L72-74) as the last step of the function body. No statement in the record describes lines 75-78, although its cited ranges L41-79 and L72-79 include them.

### What the pinned source does

`rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/sha512_impl.h` (blob `039b5471cd15f9b94fd1129cdbbb36d183dea0f7`):

```c
41: static void p521_sha512_transform(uint64_t s[8], const unsigned char block[128]) {
42:     uint64_t w[80];
43:     uint64_t v[8];
44:     uint64_t temp1 = 0, temp2 = 0;
...
72:     for (i = 0; i < 8; i++) {
73:         s[i] += v[i];
74:     }
75:     secp256k1_memclear_explicit(w, sizeof(w));
76:     secp256k1_memclear_explicit(v, sizeof(v));
77:     secp256k1_memclear_explicit(&temp1, sizeof(temp1));
78:     secp256k1_memclear_explicit(&temp2, sizeof(temp2));
79: }
```

### The task question: can -O3 or LTO elide these clears?

`TASK-097422` asks whether `secp256k1_memclear_explicit` at `sha512_impl.h` L75-78, L138, L164 and L176 can be optimised away under `-O3 -flto`, and whether the helper uses a barrier or a volatile write. All seven call sites the task names exist at those lines: L75-78 in the transform, L138 in `p521_sha512_clear` (the whole context), L164 for `rkey[128]` in `p521_hmac_sha512_initialize`, L176 for `temp[64]` in `p521_hmac_sha512_finalize`. One more call in the file, at L245, uses the same helper; the answer below applies to it unchanged.

`secp256k1_memclear_explicit` (`src/util.h` L270-276, blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`) calls `secp256k1_memzero_explicit` (L238-260), which has three forms:

- MSVC (`_MSC_VER`): `SecureZeroMemory(ptr, len)`, which Microsoft documents as not removed by the optimiser (the comment at L240 says the same).
- GCC and Clang (`__GNUC__`): `memset(ptr, 0, len);` followed by `__asm__ __volatile__("" : : "r"(ptr) : "memory");`. The asm statement is volatile, takes the pointer as an input and declares a memory clobber, so the compiler must assume it may read the cleared bytes through `ptr`. The memset's stores are therefore not dead and cannot be removed. Link-time optimisation does not change this: the asm stays opaque to the optimiser in every pass, whether the call is inlined in the same unit or across units.
- Any other compiler: a call through a `volatile` function pointer to `memset`, which a compiler in practice cannot resolve and so does not drop. This is the conventional technique, not a guarantee of the C standard.

So, as far as the source shows, the answer to the task is no: none of these clears can be removed by `-O3` or LTO under GCC, Clang or MSVC. What this answer does not cover: it is argued from the source and the documented semantics of the asm, not from object code; it is about the objects passed to the helper, so it does not extend to the per-round temporaries declared inside the loops (L51-52, L61-64), which are not passed to it; and no C-level clear reaches copies a compiler keeps in registers.

### Second method

The claim was checked by the lane analyst that found it, again by a fresh second checker that had not seen the analyst's reasoning, and by an independent refutation pass on this draft. All three read the same blobs at the pinned commit and found the four clears at L75-78 and no statement about them anywhere in `GRV-082651`. The refutation pass also modelled the pinned transform, write and finalize in Python and matched SHA-512 for every message length from 0 to 399.
