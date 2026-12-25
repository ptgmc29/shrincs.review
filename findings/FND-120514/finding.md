---
id: "FND-120514"
type: "finding"
title: "secp521r1_ec_pubkey_sort never validates loaded pubkeys, returning 1 on all-zero pubkeys"
summary: "In rbitcoin-org/libsecp521r1, secp521r1_ec_pubkey_sort checks only NULL pointers and never validates loaded pubkeys. With n_pubkeys == 1 and an all-zero pubkey it never invokes illegal_callback and returns 1; with n >= 2 under a returning callback it still returns 1, contradicting README:35-37."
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
task: "TASK-104995"
lease: "LSE-132354"
finding_type: "impl-bug"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: concrete API-validation discrepancy and test-coverage gap in secp521r1_ec_pubkey_sort. Pinned p521/README.md lines 35-37 promise that all parsers, serializers, internal loaders, and modules reject zero-initialized structs, and p521/include/secp521r1.h:191 adds SECP521R1_WARN_UNUSED_RESULT to secp521r1_ec_pubkey_sort. Yet secp521r1_ec_pubkey_sort checks only NULL pointers, silently returns 1 with zero illegal_callback invocations when n_pubkeys == 1 contains a zero-initialized pubkey, and still returns 1 for n_pubkeys >= 2 under a non-aborting callback; moreover no test exercises NULL or zero_pk inputs on secp521r1_ec_pubkey_sort."
claim: "At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_ec_pubkey_sort (p521/src/p521_impl.h:353-362) validates only pubkeys != NULL (L356) and pubkeys[i] != NULL (L358) before calling secp256k1_hsort (L360) and unconditionally returning 1 (L361): (1) when n_pubkeys == 1 and pubkeys[0] points to an all-zero secp521r1_pubkey (zero_pk), secp256k1_hsort performs zero comparisons, so secp521r1_ec_pubkey_cmp / secp521r1_pubkey_load is never invoked, illegal_callback is never called, and secp521r1_ec_pubkey_sort returns 1; (2) when n_pubkeys >= 2 and an element is zero_pk under a non-aborting custom illegal_callback, p521_pubkey_sort_cmp invokes secp521r1_ec_pubkey_cmp (L329-345), which catches the failed secp521r1_ec_pubkey_serialize call, zeroes out[i] to 0x00^66 (aliasing valid P-521 point (0, +sqrt(b)) as noted in FND-106209), continues sorting, and secp521r1_ec_pubkey_sort still returns 1 rather than 0; (3) this contradicts p521/README.md:35-37 ('reject zero-initialized structs'), while p521/include/secp521r1.h:191-195 adds SECP521R1_WARN_UNUSED_RESULT with no comment explaining that elements are unvalidated; and (4) no test in p521/src/test_verify.c:847-849 or p521/src/test_link.c:149 passes NULL pubkeys, NULL elements, or zero_pk to secp521r1_ec_pubkey_sort."
targets:
  - "IMP-ext-libsecp521r1"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-106209"
  - type: "cites"
    target: "FND-110665"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1); no repository code was compiled or executed."
  - "Matches upstream src/secp256k1.c:346-362 in skipping upfront element loading, but p521/README.md:35-37 adds an explicit blanket guarantee that zero-initialized structs are rejected and p521/include/secp521r1.h:191 adds SECP521R1_WARN_UNUSED_RESULT while dropping upstream's doc comment."
evidence: "Static inspection of p521/src/p521_impl.h:328-362, p521/include/secp521r1.h:191-195, p521/README.md:34-37, p521/src/test_verify.c:840-851, and p521/src/test_link.c:149, plus exhaustive git grep for secp521r1_ec_pubkey_sort across p521/ confirming only four valid-array test calls exist."
finder_confidence: 0.98
prior_art: "Answers TASK-104995 directly. Distinct from FND-106209 (which documented secp521r1_ec_pubkey_cmp aliasing failed keys to (0, y_even) via 0x00^66 zero-fill) and FND-110665 (p521_ge_from_storage vs README); this finding establishes that secp521r1_ec_pubkey_sort never pre-validates pubkeys[i], skips illegal_callback completely for n_pubkeys == 1 with zero_pk, always returns 1 on zero_pk for n_pubkeys >= 2 under a returning callback, and lacks all NULL/zero_pk tests. Checked upstream/main findings/ via git grep and MCP duplicate_check: zero prior findings target secp521r1_ec_pubkey_sort validation."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "328-362"
    symbol: "secp521r1_ec_pubkey_cmp and secp521r1_ec_pubkey_sort"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L328-L362"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "191-195"
    symbol: "secp521r1_ec_pubkey_sort declaration"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L191-L195"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "34-37"
    symbol: "README zero-initialized struct rejection claim"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L34-L37"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "840-851"
    symbol: "test_negative_and_boundary_apis (ec_pubkey_sort checks)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L840-L851"
follow_ups:
  - title: "Does secp521r1_ec_pubkey_sort accept n_pubkeys == 0 with pubkeys == NULL?"
    question: "In p521/src/p521_impl.h:353-362, secp521r1_ec_pubkey_sort runs ARG_CHECK(pubkeys != NULL) unconditionally before checking n_pubkeys == 0, unlike secp521r1_tagged_shake256 (which allows NULL with zero length). Is rejecting (NULL, 0) documented and tested?"
    why: "Callers sorting an empty slice (for example C++ std::vector::data() when empty) may pass NULL with n_pubkeys == 0 and unexpectedly trigger illegal_callback."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_sp_recipient_sort reject invalid or zero-initialized recipient pubkeys when n == 1?"
    question: "In p521/src/modules/silentpayments/main_impl.h:38-47, p521_sp_recipient_sort uses secp256k1_hsort with a comparator that calls secp521r1_ec_pubkey_cmp. Does sender_create_outputs validate all recipient scan/spend pubkeys before sorting, or can a single zero-initialized recipient bypass validation?"
    why: "Single-element sorting skips all comparator invocations, so upfront validation before hsort is necessary to guarantee rejection of zero-initialized pubkeys."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `rbitcoin-org/libsecp521r1`, `p521/README.md` lines 35-37 state that all parsers, serializers, internal loaders, and modules reject zero-initialized structs. In `p521/src/p521_impl.h` lines 353-362, `secp521r1_ec_pubkey_sort` checks `pubkeys != NULL` and `pubkeys[i] != NULL` for `0 <= i < n_pubkeys`, calls `secp256k1_hsort`, and returns `1`.

## The issue

This finding is about an input-validation and test-coverage gap in `rbitcoin-org/libsecp521r1`. `secp521r1_ec_pubkey_sort` never validates each `pubkeys[i]` with `secp521r1_pubkey_load` before sorting. When `n_pubkeys == 1` and `pubkeys[0]` is a zero-initialized struct, `secp256k1_hsort` performs zero comparisons, so `illegal_callback` never fires and `secp521r1_ec_pubkey_sort` returns `1`. Even when `n_pubkeys >= 2` under a returning custom `illegal_callback`, `secp521r1_ec_pubkey_cmp` masks the failed serialize as `0x00^66` and `secp521r1_ec_pubkey_sort` still returns `1`. No test passes `NULL` or zero-initialized pubkeys to `secp521r1_ec_pubkey_sort`.

## Does it matter

Yes for API-contract consistency and regression coverage. Callers relying on `p521/README.md` or the `SECP521R1_WARN_UNUSED_RESULT` return value expect `secp521r1_ec_pubkey_sort` to reject zero-initialized public keys with `illegal_callback` and return `0`, not silently return `1`.

## What would fix it

Either load-validate every `pubkeys[i]` via `secp521r1_pubkey_load` inside the pre-sort loop at `p521/src/p521_impl.h` lines 357-359 (returning `0` on failure) and add `NULL` and `zero_pk` tests in `p521/src/test_verify.c`, or document explicitly in `p521/include/secp521r1.h` and `p521/README.md` that `secp521r1_ec_pubkey_sort` assumes pre-validated pubkeys and returns `1` whenever pointers are non-NULL.

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Code trace (`p521/src/p521_impl.h:328-362`)

- Lines 355-359 validate `ctx != NULL`, `pubkeys != NULL`, and `pubkeys[i] != NULL` for each `i < n_pubkeys`, returning `0` via `ARG_CHECK` on NULL pointers.
- Line 360 runs `secp256k1_hsort(pubkeys, n_pubkeys, sizeof(*pubkeys), p521_pubkey_sort_cmp, (void *)ctx)`.
  - If `n_pubkeys == 1` and `pubkeys[0] == &zero_pk`, `secp256k1_hsort` invokes `p521_pubkey_sort_cmp` zero times; `secp521r1_pubkey_load` is never reached, `illegal_callback` is never called, and line 361 returns `1`.
  - If `n_pubkeys >= 2` and an element is `zero_pk`, `p521_pubkey_sort_cmp` calls `secp521r1_ec_pubkey_cmp` (lines 329-345), which calls `secp521r1_ec_pubkey_serialize` -> `secp521r1_pubkey_load` (triggering `illegal_callback`). If the caller installed a returning `illegal_callback`, lines 338-342 replace the failed serialization with `0x00^66` (which aliases valid point `(0, +sqrt(b))`), sorting proceeds, and line 361 still returns `1`.
- Compare `secp521r1_ec_pubkey_combine` (lines 772-776), which validates every input via `secp521r1_pubkey_load` and returns `0` on invalid/zeroed pubkeys.

### 2. Test-coverage audit

Exhaustive `git grep secp521r1_ec_pubkey_sort` across `p521/` finds only four test calls:
- `p521/src/test_verify.c:847-849`: `n = 0, 1, 2` on valid `{&pk, &pk_neg}` only.
- `p521/src/test_link.c:149`: `n = 2` on valid `{&pk, &pk2}` only.
Zero tests pass `pubkeys == NULL`, `pubkeys[i] == NULL`, or `zero_pk` to `secp521r1_ec_pubkey_sort`.
