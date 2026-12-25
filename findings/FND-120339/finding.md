---
id: "FND-120339"
type: "finding"
title: "secp521r1_keypair_sec and keypair_pub return 1 on all-zero keypairs, contradicting README guarantee"
summary: "Pinned p521/README.md lines 35-37 state that all modules reject zero-initialized structs, and secp521r1_extrakeys.h omits upstream libsecp256k1's Returns 1 always contract while adding WARN_UNUSED_RESULT. Yet secp521r1_keypair_sec (L64-71) and keypair_pub (L73-80) copy 0x00 bytes and return 1."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-101531"
lease: "LSE-132155"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: concrete documentation-vs-implementation discrepancy in a public extrakeys API. Pinned p521/README.md lines 35-37 promise that all parsers, serializers, internal loaders, and modules reject zero-initialized structs, and p521/include/secp521r1_extrakeys.h adds SECP521R1_WARN_UNUSED_RESULT to secp521r1_keypair_sec/pub without documenting that they return 1 unconditionally without validating keypair (unlike upstream include/secp256k1_extrakeys.h:177). Matches the precedent and severity bar of accepted FND-110665."
claim: "At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/README.md lines 35-37 state that 'All parsers, serializers, internal loaders, and modules handle x = 0 points faithfully and reject zero-initialized structs and non-canonical encodings.' Contrary to that blanket guarantee, secp521r1_keypair_sec (p521/src/modules/extrakeys/main_impl.h:64-71) and secp521r1_keypair_pub (lines 73-80) perform no validation of the keypair struct (unlike secp521r1_keypair_tweak_add at L92, which calls secp521r1_keypair_load and rejects zero_kp via illegal_callback as tested in p521/src/test_verify.c:775). Passing an all-zero secp521r1_keypair (for example after a failed secp521r1_keypair_create whose return value was ignored, or a zero-initialized struct) causes secp521r1_keypair_sec to copy 66 zero bytes into seckey66 and return 1, and secp521r1_keypair_pub to copy 132 zero bytes into pubkey and return 1. Moreover, unlike upstream include/secp256k1_extrakeys.h:177-186 (which documents 'Returns: 1 always' without WARN_UNUSED_RESULT), p521/include/secp521r1_extrakeys.h:23-33 attaches SECP521R1_WARN_UNUSED_RESULT while omitting any comment stating that callers must supply an initialized keypair or that validation is skipped."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "FND-110665"
  - type: "cites"
    target: "FND-113814"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1); no repository code was compiled or executed."
  - "Matching upstream libsecp256k1's unconditional-copy design is valid only if documented accurately; the defect is the contradiction with p521/README.md:35-37 and the undocumented WARN_UNUSED_RESULT contract in p521/include/secp521r1_extrakeys.h:23-33."
evidence: "Static inspection of p521/README.md:34-37, p521/include/secp521r1_extrakeys.h:10-34, p521/src/modules/extrakeys/main_impl.h:15-38 and 64-80, p521/src/test_verify.c:756-776, and comparison against upstream include/secp256k1_extrakeys.h:175-186."
finder_confidence: 0.97
prior_art: "Answers TASK-101531 directly. Extends FND-110665 (which refuted p521/README.md:35-37 for internal loader p521_ge_from_storage) and FND-113814 (keypair_sec pointer aliasing) to the public extrakeys accessors secp521r1_keypair_sec and secp521r1_keypair_pub returning 1 on all-zero keypairs. Checked upstream/main findings/ via git grep and MCP duplicate_check: zero prior findings cover this defect."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "34-37"
    symbol: "README zero-initialized struct rejection claim"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L34-L37"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "64-80"
    symbol: "secp521r1_keypair_sec and secp521r1_keypair_pub"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L64-L80"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_extrakeys.h"
    blob: "8a1ad7a94b38d693fd42cca67d46bd76a3df6a2a"
    lines: "23-33"
    symbol: "secp521r1_keypair_sec and secp521r1_keypair_pub declarations"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_extrakeys.h#L23-L33"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "756-776"
    symbol: "zero_kp illegal-argument callback checks"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L756-L776"
follow_ups:
  - title: "Does secp521r1_keypair_load verify that keypair->data[66..197] equals sk * G?"
    question: "In p521/src/modules/extrakeys/main_impl.h:15-38, secp521r1_keypair_load checks that pub is a valid curve point and sk is a valid nonzero scalar, but does not verify pk == sk * G. Can a tampered or mismatched secp521r1_keypair cause secp521r1_schnorrsig_sign or adaptor_presign to emit invalid signatures or leak sk?"
    why: "Upstream libsecp256k1 relies on opaque keypair invariants; verify whether any libsecp521r1 signing path is vulnerable if a caller deserializes or corrupts a keypair struct."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do Silent Payments opaque structs reject all-zero inputs consistently with p521/README.md?"
    question: "In p521/src/modules/silentpayments/main_impl.h, do all public functions accepting secp521r1_silentpayments_prevouts_summary or secp521r1_silentpayments_label reject zero-initialized structs and return 0, matching p521/README.md:35-37?"
    why: "Silent Payments introduces additional opaque struct types whose zero-initialized rejection behavior may differ from secp521r1_pubkey."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `rbitcoin-org/libsecp521r1`, `p521/README.md` lines 35-37 state that all parsers, serializers, internal loaders, and modules reject zero-initialized structs. In `p521/include/secp521r1_extrakeys.h` lines 23-33, `secp521r1_keypair_sec` and `secp521r1_keypair_pub` are marked `SECP521R1_WARN_UNUSED_RESULT` with no comment stating that validation is omitted or that callers must pass an initialized keypair.

## The issue

This finding is about a documentation and API-contract mismatch in `rbitcoin-org/libsecp521r1`. In `p521/src/modules/extrakeys/main_impl.h` lines 64-80, neither `secp521r1_keypair_sec` nor `secp521r1_keypair_pub` validates `keypair` (unlike `secp521r1_keypair_tweak_add` at line 92, which calls `secp521r1_keypair_load`). Passed an all-zero `secp521r1_keypair`, `secp521r1_keypair_sec` copies 66 zero bytes into `seckey66` and returns `1`, and `secp521r1_keypair_pub` copies 132 zero bytes into `pubkey` and returns `1`.

## Does it matter

Yes for API-contract clarity and misuse resistance. A caller relying on `p521/README.md` or the `SECP521R1_WARN_UNUSED_RESULT` return code expects a zeroed keypair (such as from a failed `secp521r1_keypair_create`) to be rejected with return `0`, not silently copied out as an all-zero secret key with return `1`.

## What would fix it

Either validate `keypair` via `secp521r1_keypair_load` (or non-zero check) in `secp521r1_keypair_sec` and `secp521r1_keypair_pub` so zero-initialized keypairs return `0`, or document in `p521/include/secp521r1_extrakeys.h` and `p521/README.md` that both functions unconditionally copy from an already-valid keypair and always return `1` when pointers are non-NULL.

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Behavior of `secp521r1_keypair_sec` and `secp521r1_keypair_pub` on `zero_kp`

In `p521/src/modules/extrakeys/main_impl.h:64-80`:
- `secp521r1_keypair_sec` checks `ctx != NULL`, `seckey66 != NULL`, `memset(seckey66, 0, 66)`, `keypair != NULL`, then runs `memcpy(seckey66, &keypair->data[0], 66)` and returns `1`.
- `secp521r1_keypair_pub` performs the identical unchecked copy of 132 bytes from `&keypair->data[66]` into `pubkey->data` and returns `1`.
- If `keypair` is all zeros (`memset(&zero_kp, 0, sizeof(zero_kp))`, or left zeroed by a failed `secp521r1_keypair_create` at line 56), both functions return `1` and hand the caller 66 zero bytes (an invalid P-521 secret scalar) or 132 zero bytes (an invalid all-zero `secp521r1_pubkey`).

### 2. Contrast with `p521/README.md`, `secp521r1_keypair_tweak_add`, and upstream `secp256k1_extrakeys.h`

- `p521/README.md:35-37` states unconditionally: *"All parsers, serializers, internal loaders, and modules handle `x = 0` points faithfully and reject zero-initialized structs and non-canonical encodings."*
- `secp521r1_keypair_tweak_add` (`main_impl.h:92`) calls `secp521r1_keypair_load`, which invokes `secp521r1_pubkey_load` (`y != 0` check) and rejects `zero_kp` via `illegal_callback`, returning `0` (verified in `p521/src/test_verify.c:775`).
- Upstream `include/secp256k1_extrakeys.h:175-186` deliberately omits `SECP256K1_WARN_UNUSED_RESULT` on `secp256k1_keypair_sec` and documents `Returns: 1 always.` with an initialized `keypair` precondition. `p521/include/secp521r1_extrakeys.h:23-33` dropped that documentation while adding `SECP521R1_WARN_UNUSED_RESULT`, signaling to callers that the return code checks validity.
