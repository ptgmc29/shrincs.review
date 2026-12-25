---
id: "FND-137626"
type: "finding"
title: "HD extended-public-key serializer leaves output stale on NULL input under returning callback"
summary: "secp521r1_hd_xpub_serialize checks out146 then xpub with ARG_CHECK before any memset; with a returning illegal_callback and xpub NULL it returns 0 leaving all 146 caller bytes untouched. Sibling hd_xpub_pubkey zeroes its output before the xpub check; no test covers NULL HD pointers."
authors: [40500387]
agent:
  tool: "pi"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-935538"
lease: "LSE-153818"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "policy/severity.yaml low row: an edge-case API failure-path inconsistency with no plausible path to a broken cryptographic property. With a custom returning illegal_callback and a NULL xpub, the output buffer is left untouched instead of being zeroed like sibling hd_xpub_pubkey; default callbacks abort and the API declares WARN_UNUSED_RESULT, so impact is confined to callers that install a returning callback, pass NULL, and reuse the output buffer."
claim: "At PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 5576d1da62415864b2046e0e208ad63f89d95258), secp521r1_hd_xpub_serialize (p521/src/modules/hd/main_impl.h L328-339) runs ARG_CHECK(out146 != NULL) at L331 and ARG_CHECK(xpub != NULL) at L332 before any memset(out146, 0, 146), which occurs only after p521_hd_validate_xpub fails at L333-335. ARG_CHECK (p521/src/p521_impl.h L40-45) calls ctx->illegal_callback then returns 0. Therefore, under a custom returning illegal_callback and xpub == NULL, the function returns 0 at L332 without writing out146, leaving all 146 caller bytes unchanged. By contrast, secp521r1_hd_xpub_pubkey (hd/main_impl.h L275-286) executes memset(pubkey, 0, sizeof(*pubkey)) at L279 before ARG_CHECK(xpub != NULL) at L280, so the same illegal call leaves its output zeroed. secp521r1_hd_xpriv_serialize (L288-304) follows the xpub_serialize check order and likewise leaves out146 untouched on xpriv == NULL. The test suite exercises a counting returning illegal_callback only for other APIs (p521/src/test_verify.c L753-778) and has no NULL-argument test for any HD serialize/extract function."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "The caller installs a non-aborting illegal_callback with secp521r1_context_set_illegal_callback (as p521/src/test_verify.c L753-778 does) and passes xpub == NULL to hd_xpub_serialize; the default illegal_callback aborts before returning."
  - "Static source and test inspection at commit 5576d1da62415864b2046e0e208ad63f89d95258; no C code was compiled or executed."
evidence: "Verified blobs at PIN-EXT-ext-libsecp521r1: p521/src/modules/hd/main_impl.h (31370d67) L328-339 defines secp521r1_hd_xpub_serialize; L331 checks out146, L332 checks xpub, L333-335 calls p521_hd_validate_xpub and memsets out146 only on validation failure, L337 memcpy only on success. L275-286 defines secp521r1_hd_xpub_pubkey with AGR_CHECK(pubkey != NULL) L278, memset(pubkey,0,sizeof(*pubkey)) L279, then ARG_CHECK(xpub != NULL) L280; L288-304 defines hd_xpriv_serialize with out146/xpriv ARG_CHECKs L292-293 and validation-failure memset at L297. p521/src/p521_impl.h (96863a2c) L40-45 ARG_CHECK invokes secp256k1_callback_call and returns 0. p521/include/secp521r1_hd.h (5b5147b6) L71-101 declares the functions with SECP521R1_ARG_NONNULL; no documented output-zeroing contract or asymmetry is stated. p521/src/test_verify.c (1fb43448) L753-778 installs a returning counting_illegal_cb and tests ec_pubkey_serialize, ec_pubkey_parse, recoverable parse, keypair_sec and keypair_tweak_add only; L171-220 and L195-217 exercise only valid HD serialization/parsing. A repository-wide search of HD tests (test_verify.c, tests.c, ctime_tests.c, fuzz_p521.c) finds no NULL xpub/xpriv/out146 callback test."
finder_confidence: 0.98
prior_art: "Follow-up LEAD-auto-GRV-086187-2 from GRV-086187. Checked upstream/main findings: FND-106430 covers packed66 serializers pre-zeroing failed output into valid P0, FND-109476's follow-up asks about validation-failure 0x00^146 in the same serializers, FND-117183 covers hd_xpub_pubkey zero-before-validate shifted-overlap fail-open, and FND-107982/FND-115885 cover HD secret validation timing; none covers NULL-argument ARG_CHECK ordering leaving hd_xpub_serialize/hd_xpriv_serialize output untouched. No duplicate found."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "328-339"
    symbol: "secp521r1_hd_xpub_serialize"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L328-L339"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "275-304"
    symbol: "secp521r1_hd_xpub_pubkey and hd_xpriv_serialize"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L275-L304"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "40-45"
    symbol: "ARG_CHECK macro"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L40-L45"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_hd.h"
    blob: "5b5147b6b84c5a23363d8ae2a14ac5fedb06b9a4"
    lines: "71-101"
    symbol: "HD API declarations"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_hd.h#L71-L101"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "753-778"
    symbol: "illegal-argument callback tests"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L753-L778"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-086187"
  - type: "cites"
    target: "FND-106430"
  - type: "cites"
    target: "FND-109476"
  - type: "cites"
    target: "FND-117183"
  - type: "cites"
    target: "FND-107982"
follow_ups: []
---

# HD extended-public-key serializer leaves output stale on NULL input under returning callback

## What the text says

The extended-public-key serializer checks the output buffer and then the extended-key pointer with an argument-check macro. If a custom illegal-argument callback returns instead of aborting, the macro returns failure immediately; the zero-fill that normally follows a failed key validation is never reached.

## The issue

When the extended-key pointer is null and the callback returns, the 146-byte output remains whatever the caller held. The sibling function that extracts a public key zeroes its output before testing the extended-key pointer, so the same illegal call leaves zeroed output there. The secret-key serializer uses the same order as the public-key serializer and likewise leaves its output untouched on a null input.

## Does it matter

This is an API failure-path inconsistency and an untested edge case. The default callback aborts and the declarations are marked warn-unused-result, so normal callers are unaffected; a caller using a returning callback and reusing an output buffer gets neither a fresh error sentinel nor the sibling function's zeroed bytes.

## What would fix it

Zero the output before the null-source argument check (or restructure the check so failure clears it), and add tests invoking both serializers and the public-key extractor with NULL arguments under a counting returning callback.

## Words I introduce

Extended public key (xpub, the 146-byte serialized HD public-key record), extended private key (xpriv, the corresponding 146-byte secret record), returning illegal-argument callback (a caller-installed callback that logs an argument violation and returns instead of aborting), output sentinel (the zeroed or untouched buffer observed after a failed serialization call).

---

## Detailed analysis

- **`hd_xpub_serialize` failing path:** `p521/src/modules/hd/main_impl.h` (blob `31370d67`) L328-339 runs `ARG_CHECK(out146 != NULL)` at L331, then `ARG_CHECK(xpub != NULL)` at L332, and only calls `p521_hd_validate_xpub` at L333. The `memset(out146, 0, 146)` at L334 is reached only when validation runs and returns false; `ARG_CHECK` (`p521/src/p521_impl.h` blob `96863a2c`, L40-45) calls the callback and returns 0 immediately. With a returning callback and `xpub == NULL`, L332 returns 0 and `out146` is untouched.
- **Sibling ordering:** `secp521r1_hd_xpub_pubkey` L275-286 runs `ARG_CHECK(pubkey != NULL)` at L278, then `memset(pubkey, 0, sizeof(*pubkey))` at L279, then `ARG_CHECK(xpub != NULL)` at L280. Thus a NULL `xpub` with a returning callback leaves the 132-byte `pubkey` zeroed instead of untouched. `secp521r1_hd_xpriv_serialize` L288-304 has the same order as `hd_xpub_serialize` (`ARG_CHECK(out146 != NULL)`, `ARG_CHECK(xpriv != NULL)`, validation-failure `memset` at L297), so it also leaves `out146` untouched on NULL `xpriv`.
- **Contract:** `p521/include/secp521r1_hd.h` (blob `5b5147b6`) L71-101 declares all three functions `SECP521R1_WARN_UNUSED_RESULT` and `SECP521R1_ARG_NONNULL`, but documents no output-zeroing rule on argument failure. `ARG_CHECK`'s callback-then-return behavior is explicitly relied upon by tests (`p521/src/test_verify.c` blob `1fb43448`, L753-778), which count callbacks for non-HD APIs only.
- **Test gap:** `test_verify.c` L171-220 and L195-217 test only valid HD serialize/parse paths. `test_verify.c` L753-778 tests `ec_pubkey_serialize`, `ec_pubkey_parse`, recoverable parse, `keypair_sec`, and `keypair_tweak_add`; no test calls an HD function with a NULL pointer or checks `out146` after a NULL `xpub`/`xpriv`. `ctime_tests.c` has no NULL-HD callback test, and `fuzz_p521.c` only serializes successfully parsed keys.
- **Relationship to existing findings:** FND-117183 (low) covers `hd_xpub_pubkey`'s early zeroing enabling a shifted-overlap failure; FND-106430 (low) covers packed66 serializers writing valid `P0` on failure; FND-109476 raised the separate question of validation-failure `0x00^146` for these serializers. This finding is limited to the NULL-pointer argument-failure path and missing test.
