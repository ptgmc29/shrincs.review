---
id: "FND-122409"
type: "finding"
title: "secp521r1_hd_xpriv_seckey has zero negative, out-of-range, or NULL-pointer unit tests"
summary: "In rbitcoin-org/libsecp521r1, secp521r1_hd_xpriv_seckey (hd/main_impl.h:257-273) is called only once across all tests (test_verify.c:181, valid master xpriv). Zero tests cover d = 0, d >= n, non-zero high bits in data[80], NULL seckey66/xpriv, or output zeroing on failure."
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
task: "TASK-107007"
lease: "LSE-134735"
finding_type: "vector-gap"
claimed_severity: "informational"
claim: "At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_hd_xpriv_seckey (p521/src/modules/hd/main_impl.h:257-273) has exactly one call site across the entire repository test suite: p521/src/test_verify.c:181, which passes a valid master xpriv and checks return == 1. Neither test_verify.c, tests.c, tests_exhaustive.c, tests_exhaustive_order_impl.h, ctime_tests.c, nor fuzz_p521.c ever invokes secp521r1_hd_xpriv_seckey with d == 0, d >= n, non-zero top 7 bits in xpriv->data[80] (>= 0x02), invalid header/depth-0 metadata, seckey66 == NULL, or xpriv == NULL. Consequently, the entire rejection path at main_impl.h:266-269, both ARG_CHECK guards at lines 261 and 263, and the guarantee that seckey66 is zeroed on every failure (line 262) have zero test execution."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "FND-120340"
  - type: "cites"
    target: "FND-120691"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1); no repository code was compiled or executed."
  - "Static inspection shows lines 261-273 reject invalid scalars via p521_hd_validate_xpriv -> p521_scalar_set_b66_seckey and zero seckey66 at line 262 (non-overlapping buffers); this is strictly a missing-test coverage gap (separate from overlap issue FND-119281)."
evidence: "Repository-wide git grep for secp521r1_hd_xpriv_seckey returns only its declaration (secp521r1_hd.h:65), definition (hd/main_impl.h:257), and a single happy-path test call (test_verify.c:181), leaving all failure branches and NULL guards untested."
finder_confidence: 0.99
prior_art: "Answers TASK-107007 directly. Parallels accepted vector-gap findings FND-120340 (secp521r1_hd_xpub_pubkey) and FND-120691 (secp521r1_hd_xpriv_serialize) for sibling function secp521r1_hd_xpriv_seckey, and is distinct from FND-119281 (overlapping buffer corruption) and FND-118879 (leading-zero happy-path vector). Verified via git grep, GitHub PR search, and MCP duplicate_check."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "257-273"
    symbol: "secp521r1_hd_xpriv_seckey"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L257-L273"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "176-185"
    symbol: "secp521r1_hd_xpriv_seckey sole test call"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L176-L185"
follow_ups:
  - title: "Does any test exercise secp521r1_hd_derive_priv at depth == 255 overflow rejection?"
    question: "In p521/src/modules/hd/main_impl.h:153, secp521r1_hd_derive_priv rejects parent keys with parent->data[7] == 255 to prevent depth wraparound. Do unit tests in p521/src/test_verify.c ever construct a depth-255 xpriv and verify secp521r1_hd_derive_priv returns 0?"
    why: "Depth-255 wraparound to 0 would turn a child key into a bogus master-depth key unless the rejection guard is verified by a unit test."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does any unit test exercise secp521r1_hd_master with seedlen < 32, seedlen > 64, or NULL?"
    question: "In p521/src/modules/hd/main_impl.h:54-59, secp521r1_hd_master checks ARG_CHECK(xpriv != NULL), ARG_CHECK(seed != NULL), and seedlen < 32 || seedlen > 64. Do tests in p521/src/test_verify.c verify rejection for seedlen 31, seedlen 65, and NULL arguments?"
    why: "Confirms whether the HD master seed-length bounds and NULL guards have direct negative test coverage."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `rbitcoin-org/libsecp521r1`, `secp521r1_hd_xpriv_seckey` (`p521/src/modules/hd/main_impl.h`, lines 257-273) guards against `NULL` pointers (`seckey66` at line 261, `xpriv` at line 263), zeroes `seckey66` (line 262), validates `xpriv` via `p521_hd_validate_xpriv` (line 264), and returns `0` on invalid headers or out-of-range scalars (lines 266-269).

## The issue

This is about the `libsecp521r1` HD unit test suite, not the SHRINCS scheme itself. Across all test files and the fuzz harness, `secp521r1_hd_xpriv_seckey` is called only once: in `p521/src/test_verify.c` (line 181), on a single valid master extended private key. No test ever calls it with `d = 0`, `d >= n`, non-zero top 7 bits in `xpriv->data[80]`, `seckey66 == NULL`, or `xpriv == NULL`, nor verifies that `seckey66` is all zeros after a rejected call.

## Does it matter

There is no new runtime bug on non-overlapping inputs because `p521_hd_validate_xpriv` delegates scalar bounds checking to `p521_scalar_set_b66_seckey` and line 262 clears `seckey66`. However, the entire rejection branch (lines 266-269), both `ARG_CHECK` guards (lines 261 and 263), and the failure-zeroing guarantee have zero test execution.

## What would fix it

Add negative unit tests in `p521/src/test_verify.c` calling `secp521r1_hd_xpriv_seckey` with pre-filled `seckey66` on `d = 0`, `d = n`, `xpriv->data[80] = 0x02`, bad headers, and `NULL` arguments, asserting return `0` and all-zero `seckey66`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Repository-Wide Call-Site Audit

Searching the entire pinned `rbitcoin-org/libsecp521r1` checkout (`5576d1da62415864b2046e0e208ad63f89d95258`) for `secp521r1_hd_xpriv_seckey` yields exactly three lines:

1. `p521/include/secp521r1_hd.h:65` — public declaration.
2. `p521/src/modules/hd/main_impl.h:257-273` — definition.
3. `p521/src/test_verify.c:181` — sole test call (`CHECK(secp521r1_hd_xpriv_seckey(ctx, sk_out, &m) == 1);` on the valid master xpriv `m`).

Zero calls exist in `p521/src/tests.c`, `p521/src/tests_exhaustive.c`, `p521/src/tests_exhaustive_order_impl.h`, `p521/src/ctime_tests.c`, or `p521/fuzz/fuzz_p521.c`.

### 2. Untested Paths in `p521/src/modules/hd/main_impl.h:261-273`

Because the single test call always passes valid non-NULL arguments and succeeds (`ok == 1`):
- `ARG_CHECK(seckey66 != NULL)` (line 261) and `ARG_CHECK(xpriv != NULL)` (line 263) are never triggered.
- Failure branch `if (!ok) { p521_scalar_clear(&d); return 0; }` (lines 266-269) is never executed for `d == 0`, `d == n`, `xpriv->data[80] >= 0x02`, or bad header/depth-0 metadata.
- Output zeroing of a pre-filled `seckey66` buffer on failure (line 262) is never asserted.
