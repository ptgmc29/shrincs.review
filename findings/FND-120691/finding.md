---
id: "FND-120691"
type: "finding"
title: "No test passes a zero-initialized or malformed xpriv to secp521r1_hd_xpriv_serialize"
summary: "In rbitcoin-org/libsecp521r1, secp521r1_hd_xpriv_serialize round-trip is tested on valid keys (test_verify.c:177-180, fuzz_p521.c:159-161), but zero tests pass an all-zero or malformed xpriv, leaving its entire failure and output-zeroing branch (main_impl.h:296-300) unexecuted."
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
task: "TASK-107028"
lease: "LSE-132557"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: concrete, actionable test-coverage gap leaving the entire rejection and output-zeroing branch of secp521r1_hd_xpriv_serialize (p521/src/modules/hd/main_impl.h:296-300) completely unexecuted across all unit tests and fuzzers. While valid serialize-parse round-trips are verified (test_verify.c:177-180) and production validation via p521_hd_validate_xpriv currently rejects zeroed xprivs, any regression dropping validation or failing to zero out146 on error would pass all tests undetected."
claim: "At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, while secp521r1_hd_xpriv_serialize (p521/src/modules/hd/main_impl.h:288-304) and secp521r1_hd_xpriv_parse (lines 306-326) do have valid round-trip coverage (p521/src/test_verify.c:177-180 verifies serialize -> parse -> memcmp == 0 on master xpriv, and p521/fuzz/fuzz_p521.c:159-161 verifies parse -> serialize -> memcmp == 0 on valid parsed xprivs), no test anywhere in the repository ever invokes secp521r1_hd_xpriv_serialize on a zero-initialized or malformed secp521r1_hd_xpriv: exhaustive git grep finds only three unit-test calls (test_verify.c:177, 196, 209, all valid xprivs expecting 1) and one fuzz call gated behind a successful parse (fuzz_p521.c:160). Consequently, lines 296-300 (if (!ok) { memset(out146, 0, 146); p521_scalar_clear(&d); return 0; }) are never executed by any test or fuzzer."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "FND-120145"
  - type: "cites"
    target: "FND-120340"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1); no repository code was compiled or executed."
  - "Production validation via p521_hd_validate_xpriv at line 294 currently rejects zero-initialized xprivs and line 297 zeroes out146, so there is no runtime flaw today; the defect is strictly the untested failure path."
evidence: "Exhaustive git grep for hd_xpriv_serialize across p521/ at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns only declaration (secp521r1_hd.h:79), definition (hd/main_impl.h:288), three valid-input calls in test_verify.c:177,196,209, and one post-parse valid call in fuzz_p521.c:160."
finder_confidence: 0.99
prior_art: "Answers TASK-107028 directly. Distinct from FND-120145 (aliasing memcpy UB in xpub_serialize/xpriv_serialize) and FND-120340 (zero negative tests on secp521r1_hd_xpub_pubkey); this finding establishes that secp521r1_hd_xpriv_serialize has valid round-trip coverage but zero negative/zeroed-xpriv or failure-zeroing tests. Verified via git grep and MCP duplicate_check: zero prior findings report this test gap."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "288-326"
    symbol: "secp521r1_hd_xpriv_serialize and secp521r1_hd_xpriv_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L288-L326"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "174-213"
    symbol: "test_roasbeef_vectors (all hd_xpriv_serialize calls)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L174-L213"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "155-168"
    symbol: "fuzz_p521.c HD parse/serialize round-trip"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L155-L168"
follow_ups:
  - title: "Do tests ever call secp521r1_hd_xpub_from_xpriv on a zero-initialized or malformed xpriv?"
    question: "In p521/src/modules/hd/main_impl.h:80-137, secp521r1_hd_xpub_from_xpriv validates xpriv and returns 0 with xpub zeroed on failure. Do any repository tests pass a zero-initialized or invalid xpriv to secp521r1_hd_xpub_from_xpriv?"
    why: "secp521r1_hd_xpub_from_xpriv derives an extended public key from a private key and may share the same missing negative-test coverage."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do tests ever call secp521r1_hd_derive_priv or derive_pub at depth 255?"
    question: "In p521/src/modules/hd/main_impl.h:153 and L219, secp521r1_hd_derive_priv and secp521r1_hd_derive_pub reject parent->data[7] == 255 to prevent 8-bit depth wraparound. Do any tests exercise depth 255 rejection on either function?"
    why: "Without a depth-255 boundary test, an off-by-one or removed depth guard would wrap depth 255 to 0 undetected."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `rbitcoin-org/libsecp521r1`, `p521/src/modules/hd/main_impl.h` lines 288-304 define `secp521r1_hd_xpriv_serialize`, which validates `xpriv` via `p521_hd_validate_xpriv` and, on failure (lines 296-300), zeroes `out146`, clears `d`, and returns `0`.

## The issue

This finding is about a test-coverage gap in `rbitcoin-org/libsecp521r1`. Although valid serialize-then-parse round-trips are tested (`p521/src/test_verify.c` lines 177-180 and `p521/fuzz/fuzz_p521.c` lines 159-161), no test anywhere in the repository ever passes a zero-initialized or malformed `secp521r1_hd_xpriv` to `secp521r1_hd_xpriv_serialize`. Every call in the test suite and fuzzer supplies a valid key expecting return `1`, leaving the entire failure and output-zeroing branch (lines 296-300) unexecuted.

## Does it matter

Yes for regression coverage of extended private-key serialization. While `p521_hd_validate_xpriv` currently rejects zeroed or invalid keys and line 297 zeroes `out146`, a regression skipping validation or leaving stale private-key bytes in `out146` on failure would pass every test and fuzzer check.

## What would fix it

Add a negative test in `p521/src/test_verify.c` that pre-fills `out146` with nonzero sentinel bytes, passes a zero-initialized `secp521r1_hd_xpriv` (and a bad-header/out-of-range-scalar `xpriv`) to `secp521r1_hd_xpriv_serialize`, and asserts return `0` and all-zero `out146`.

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Round-trip coverage verified (`test_verify.c:177-180`, `fuzz_p521.c:159-161`)

- `p521/src/test_verify.c:176-180` creates master `m`, calls `secp521r1_hd_xpriv_serialize(ctx, out146, &m) == 1`, checks `out146` against `p521_rv_hd_hd_master_private`, parses `out146` into `parsed_priv` via `secp521r1_hd_xpriv_parse` (line 179), and asserts `memcmp(&parsed_priv, &m, sizeof(m)) == 0` (line 180).
- `p521/fuzz/fuzz_p521.c:159-161` checks `parse -> serialize -> memcmp(out, buf, 146) == 0` whenever `secp521r1_hd_xpriv_parse` returns `1`.

### 2. Complete absence of negative/zeroed-`xpriv` serialization tests

Exhaustive `git grep hd_xpriv_serialize` across `p521/` at commit `5576d1da62415864b2046e0e208ad63f89d95258` finds only four runtime calls across all tests and fuzzers:
- `p521/src/test_verify.c:177` (valid master `m`, `== 1`),
- `p521/src/test_verify.c:196` (valid hardened child `h`, `== 1`),
- `p521/src/test_verify.c:209` (valid normal child `n`, `== 1`),
- `p521/fuzz/fuzz_p521.c:160` (only reached when `secp521r1_hd_xpriv_parse` succeeds, `== 1`).

Zero tests pass an all-zero or malformed `secp521r1_hd_xpriv` to `secp521r1_hd_xpriv_serialize`, so `main_impl.h:296-300` is never executed.
