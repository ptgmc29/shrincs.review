---
id: "FND-121135"
type: "finding"
title: "No test covers p521_fe_cmp_var self-aliasing, equal values, or lower-limb boundaries"
summary: "p521/src/tests.c:216 is the sole test call to p521_fe_cmp_var across the entire repository and only compares two distinct random field elements. Self-aliasing (&a, &a), deterministic equality (return 0), and single-limb differences where upper limbs match are completely untested."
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
task: "TASK-106112"
lease: "LSE-133164"
finding_type: "vector-gap"
claimed_severity: "informational"
claim: "At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, exhaustive git grep for fe_cmp_var finds only one test call site in the entire repository: p521/src/tests.c:216 inside the randomized loop (4 * g_count = 256 iterations), which compares two distinct stack variables &a and &b drawn independently via random_fe (L168-169). Consequently: (1) self-aliasing p521_fe_cmp_var(&a, &a) is never tested; (2) no deterministic test exercises equal normalized inputs returning 0 (field_9x58_impl.h:217, field_21x25_impl.h:162); and (3) no deterministic test constructs pairs matching on upper limbs and differing only in lower limbs (e.g. limb 0, 2^58 - 1 vs 2^58, or 2^25 - 1 vs 2^25), so the descending limb loop (i = 8..0 on 9x58; i = 20..0 on 21x25) almost always exits on the top limb. (VERIFY_CHECK(a->normalized) and VERIFY_CHECK(b->normalized) at field_impl.h:162-163 are fatal debug aborts and are intentionally not triggered by unit tests.)"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "FND-108311"
  - type: "cites"
    target: "FND-115600"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1); no repository code was compiled or executed."
  - "Static inspection confirms p521_fe_impl_cmp_var on both 9x58 (L211-218) and 21x25 (L157-164) is read-only and scans all limbs from top down to 0, so there is no runtime defect today; this finding reports only the missing test coverage."
evidence: "Exhaustive git grep for fe_cmp_var across p521/ at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns only one test call (tests.c:216 on independent random &a, &b) and two production calls (ecdsa_impl.h:172, recovery/main_impl.h:88)."
finder_confidence: 0.99
prior_art: "Answers TASK-106112 directly. Distinct from merged GRVs on TASK-086119 and TASK-091276 (which verified callers pre-normalize operands) and FND-115600 (p521_fe_is_zero coverage). Verified via git grep, GitHub PR search, and MCP duplicate_check: no prior finding reports missing aliasing, equality, and lower-limb boundary tests for p521_fe_cmp_var."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "158-165"
    symbol: "p521_fe_cmp_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L158-L165"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "211-218"
    symbol: "p521_fe_impl_cmp_var (9x58)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L211-L218"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "157-164"
    symbol: "p521_fe_impl_cmp_var (21x25)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L157-L164"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "212-222"
    symbol: "run_field_tests sole p521_fe_cmp_var test"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L212-L222"
follow_ups:
  - title: "Do tests in p521/src/tests.c verify p521_fe_equal on pairs differing by exactly 1 at every limb boundary?"
    question: "In p521/src/tests.c, p521_fe_equal is called on equal values throughout run_field_tests, but are there deterministic negative tests asserting p521_fe_equal == 0 on near-equal field elements (e.g., 0 vs 1, p-1 vs 0, or single-bit limb differences)?"
    why: "If p521_fe_equal is only asserted to return 1 on equal values, a broken constant-time equality check returning 1 unconditionally could pass field vector tests."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do tests in p521/src/tests.c verify p521_fe_storage_cmov and p521_fe_cmov with self-aliasing r == a?"
    question: "In p521/src/tests.c:171-184, p521_fe_storage_cmov and p521_fe_cmov are tested only with distinct buffers (&sa, &sb and &c, &b). Does any test cover in-place aliasing r == a for flag in {0, 1}?"
    why: "Verifying aliasing behavior on constant-time conditional moves ensures no future refactor introduces overlap corruption."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `libsecp521r1`, `p521_fe_cmp_var` (`p521/src/field_impl.h`, lines 158-165) compares two normalized field elements by scanning limbs from most significant to least significant (`p521/src/field_9x58_impl.h`, lines 211-218; `p521/src/field_21x25_impl.h`, lines 157-164), returning `1`, `-1`, or `0`. In `VERIFY` builds it checks `a->normalized` and `b->normalized` via `VERIFY_CHECK`.

## The issue

This is a test-coverage gap in `libsecp521r1`. The entire repository has only one test call to `p521_fe_cmp_var` (`p521/src/tests.c`, line 216), inside a randomized loop comparing two distinct variables `&a` and `&b`. No test checks self-aliasing (`&a, &a`), deterministic equality returning `0`, or pairs whose upper limbs match and differ only at lower-limb boundaries (such as `2^58 - 1` vs `2^58`, `2^25 - 1` vs `2^25`, `0` vs `1`, or `p - 2` vs `p - 1`).

## Does it matter

The implementation currently handles all limbs and aliasing properly, so there is no runtime flaw today. However, because independent random 521-bit elements almost always differ in the top limb, the descending loop exits on its first step, so a regression stopping before limb 0 or mishandling equality would pass all tests undetected. (`VERIFY_CHECK` aborts are intentionally not triggered in unit tests.)

## What would fix it

Add deterministic checks in `p521/src/tests.c` calling `p521_fe_cmp_var` on `(&a, &a)` and equal distinct copies (expecting `0`), `0` vs `1`, `p - 2` vs `p - 1`, and pairs matching in all upper limbs and differing by `1` across each 58-bit and 25-bit limb boundary.

## Words I introduce

None.

## Detailed verification

### 1. Exhaustive call-site inventory

`git grep -n "fe_cmp_var" -- p521/` at commit `5576d1da62415864b2046e0e208ad63f89d95258` finds:
- Wrapper: `p521/src/field_impl.h:158-165` (enforces `VERIFY_CHECK(a->normalized)` and `VERIFY_CHECK(b->normalized)`).
- Backends: `p521/src/field_9x58_impl.h:211-218` (`for (i = 8; i >= 0; i--)`), `p521/src/field_21x25_impl.h:157-164` (`for (i = 20; i >= 0; i--)`).
- Production callers: `p521/src/ecdsa_impl.h:172` and `p521/src/modules/recovery/main_impl.h:88`.
- **Sole test caller:** `p521/src/tests.c:216` (`int cmp1 = p521_fe_cmp_var(&a, &b);`), inside `for (iter = 0; iter < 4 * g_count; iter++)` (`256` iterations) where `a` and `b` are independent outputs of `random_fe()` (`L168-169`).

### 2. Uncovered test dimensions

1. **Self-aliasing (`a == b` pointer):** `&a` and `&b` at `tests.c:216` are distinct locals; `p521_fe_cmp_var(&a, &a)` is never called.
2. **Equal values (`return 0`):** Independent outputs of `p521_testrand_b66_test` collide with probability `< 10^-5` across 256 iterations, so the final `return 0` (`field_9x58_impl.h:217`, `field_21x25_impl.h:162`) has no deterministic test.
3. **Lower-limb boundaries (`i < 8` on 9x58, `i < 20` on 21x25):** Two random 521-bit elements almost always differ in their most significant limb (`i = 8` or `i = 20`), exiting the loop on iteration 0. An off-by-one bug (`i > 0` instead of `i >= 0`) would fail only when all upper 463 bits (9x58) or 496 bits (21x25) match—never caught by `tests.c:216`.
4. **VERIFY traps:** `VERIFY_CHECK(a->normalized)` and `VERIFY_CHECK(b->normalized)` at `field_impl.h:162-163` abort by design in debug builds and are appropriately not triggered by unit tests.
