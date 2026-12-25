---
id: "FND-177550"
type: "finding"
title: "Tests never build a mismatched ecmult_gen blinding context"
summary: "All pinned test suites use healthy contexts: tests.c runs field/scalar/group tests only, ctime_tests randomizes before signing, tests_exhaustive, fuzz and test_verify never desynchronise scalar_offset/ge_offset, so the closing check's failure branch is untested."
authors: [6951694]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-932705"
lease: "LSE-204735"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a test-coverage gap in the pinned library tests, not a runtime defect. The context offsets are consistent in production; no pinned test constructs a mismatched context or asserts that signing rejects it."
claim: "At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_ecmult_gen_context holds scalar_offset and ge_offset (p521/src/ecmult_gen.h L13-18); p521_ecmult_gen_blind installs ge_offset = b*G and scalar_offset = diff - b (p521/src/ecmult_gen_impl.h L159-164), and p521_ecmult_gen consumes scalar_offset at L61 and ge_offset at L106 with no invariant check (L55-57 only checks the context pointer). Schnorr signing and adaptor pre-signing end with a closing self-verification (p521/src/modules/schnorrsig/main_impl.h L72-82 and L184-193) that rejects a signature generated under a desynchronised context. No pinned test file constructs a mismatched context or asserts that signing fails: tests.c main (L648-661) runs only field, scalar and group tests and has no ecmult_gen call; ctime_tests.c L164-169 randomizes a healthy context and L199-229 signs with it; tests_exhaustive.c L178 creates a healthy context and only calls p521_ecmult_gen on it (L75, 193, 202, 214, 262); fuzz_p521.c L49-55 creates a CONTEXT_NONE context with no ecmult_gen call; test_verify.c includes only public headers and has no ecmult_gen call; p521_impl.h self-test L89-118 checks memcmp, SHA-512, SHAKE256 and G on-curve only. The closing check's failure branch is never entered."
targets:
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "PIN-EXT-ext-libsecp521r1 is rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258; blobs of every cited file were recomputed with git hash-object and match baseline/external/PIN-EXT-ext-libsecp521r1.md."
  - "The context fields scalar_offset, ge_offset and proj_blind are internal; a mismatched context can only be built by including p521_impl.h and writing ctx->ecmult_gen_ctx, as tests_exhaustive.c already does for reads."
  - "Static reading and text search of the pinned files only; nothing in the pinned library was compiled or run under this lease."
evidence: "Census of the pinned test files at commit 5576d1da. (1) Context invariant: p521/src/ecmult_gen.h L13-18 declares scalar_offset, ge_offset, proj_blind and built; p521_ecmult_gen_blind sets ge_offset from p521_ecmult_gen(ctx, &b) at ecmult_gen_impl.h L159-161 and scalar_offset = diff - b at L162-164 (or the unseeded defaults at L128-133); p521_ecmult_gen adds scalar_offset to the input scalar at L61 and adds ge_offset to the result at L106. Its only precondition is VERIFY_CHECK(ecmult_gen_ctx != NULL) at L55-57, so the invariant is not checked at use time. (2) Closing check: secp521r1_schnorrsig_sign calls secp521r1_schnorrsig_verify on its own output at schnorrsig/main_impl.h L72-82 and zeroes sig132 when ret is false (L80-82); secp521r1_adaptor_presign calls secp521r1_adaptor_preverify at L184-193 and zeroes presig132 on failure (L191-193). Both run on the static verification tables, independent of the context offsets. (3) tests.c is the core arithmetic suite: main (L648-661) calls only run_field_tests, run_scalar_tests and run_group_tests; grep for ecmult_gen, context, blind, scalar_offset, ge_offset and proj_blind finds no match in the file. (4) ctime_tests.c main (L538-548) builds a DECLASSIFY context, run_api_ctime_tests randomizes it once at L164-169, then calls keypair_create, schnorrsig_sign (L229, CHECK(ret == 1) and CHECK(verify == 1) at L233-234) and adaptor_presign (L238-246, CHECK(ret == 1)) on that healthy context; no field of ecmult_gen_ctx is written directly. (5) tests_exhaustive.c builds a CONTEXT_NONE context at L178 and calls p521_ecmult_gen on ctx->ecmult_gen_ctx only at L75, L193, L202, L214 and L262, reading its output; the context is never modified. (6) fuzz_p521.c creates a context with SECP521R1_CONTEXT_NONE at L49-55 (fuzz_init) and has no p521_ecmult_gen call; its signing-related branches parse and normalize ECDSA signatures only. (7) test_verify.c includes only the public secp521r1 headers (L13-25) and has no ecmult_gen or context-field reference, so it cannot desynchronise the internal context; p521_impl.h selftest_passes (L89-118) checks memcmp, SHA-512(\"abc\"), SHAKE256(\"\") and p521_ge_is_valid_var(G) only, and p521_ecmult_gen_context_build is called only from context creation (L169) and p521_ecmult_gen_blind only from context_randomize (L754-755). No test deliberately mutates scalar_offset, ge_offset or proj_blind, and none asserts that a signing call under a mismatched context returns 0."
evidence_receipts:
  - claim: "The blinded context carries scalar_offset and ge_offset with invariant ge_offset = b*G, and p521_ecmult_gen does not check the invariant at use time."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read of ecmult_gen.h and ecmult_gen_impl.h; no execution."
  - claim: "The closing self-verification rejects signing output on failure in both schnorr sign and adaptor presign."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static read of the two call sites; the failure branch was not run."
  - claim: "tests.c runs only field, scalar and group tests and contains no ecmult_gen call."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "Static read of main and text search of the file."
  - claim: "ctime_tests and tests_exhaustive use healthy contexts only; fuzz and test_verify cannot construct a mismatched internal context."
    pin_index: 6
    method: "source"
    result: "supports"
    limitations: "Static read and text search of the pinned test files."
  - claim: "The library self-test checks hashes and G on-curve only; context_build and context_randomize are the only writers of the offsets."
    pin_index: 9
    method: "source"
    result: "supports"
    limitations: "Static read of p521_impl.h; no VERIFY build run."
finder_confidence: 0.93
prior_art: "GRV-075205 (parent) proved the closing check catches a desynchronised blinding context and noted the suite never tests the invariant; it did not inspect the test files and raised this follow-up. GRV-099864 differentially checked the invariant after re-blinding in an external harness, not in the pinned test suite. GRV-081314 showed signatures are blinding-invariant. GRV-081657 checked an exhaustive-order edge of blinding. MCP duplicate_check on this title returned duplicate: false (nearest 0.36, the parent follow-up)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen.h"
    blob: "86d4b4fd24d15604e9b2504b498d4ab4f5e7e9d3"
    lines: "13-24"
    symbol: "p521_ecmult_gen_context (scalar_offset, ge_offset, proj_blind)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen.h#L13-L24"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "47-112"
    symbol: "p521_ecmult_gen: scalar_offset add (L61), ge_offset add (L106), no invariant check"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L47-L112"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "116-173"
    symbol: "p521_ecmult_gen_blind: installs ge_offset and scalar_offset"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L116-L173"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "72-82"
    symbol: "schnorr sign closing self-verification and zeroing on failure"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L72-L82"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "184-193"
    symbol: "adaptor presign closing preverify and zeroing on failure"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L184-L193"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "648-661"
    symbol: "main: runs run_field_tests, run_scalar_tests, run_group_tests only"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L648-L661"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "164-169"
    symbol: "run_api_ctime_tests: context_randomize on healthy context"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L164-L169"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive.c"
    blob: "a4103913247912650e4b8c754f15e8a5b29041a9"
    lines: "171-185"
    symbol: "main: healthy CONTEXT_NONE context; ecmult_gen called without mutation"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive.c#L171-L185"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "49-55"
    symbol: "fuzz_init: creates SECP521R1_CONTEXT_NONE context"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L49-L55"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "89-118"
    symbol: "p521_selftest_passes: memcmp, SHA-512, SHAKE256 and G on-curve only"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L89-L118"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-075205"
  - type: "cites"
    target: "GRV-099864"
---

## What the text says

The blinded generator context in libsecp521r1 at commit 5576d1da holds scalar_offset, ge_offset and proj_blind (p521/src/ecmult_gen.h, lines 13-18). The blind routine writes ge_offset and scalar_offset together (p521/src/ecmult_gen_impl.h, lines 128-133 and 159-164), and the generator multiplication reads both (lines 61 and 106) after checking only that the context pointer is non-null (lines 55-57). Schnorr signing and adaptor pre-signing finish by verifying their own output (p521/src/modules/schnorrsig/main_impl.h, lines 72-82 and 184-193).

## The issue

The offset invariant is established by the writer but not checked at use time. The closing self-verification is what turns a desynchronised context into a refusal, and no test constructs a mismatched context or asserts that signing fails. Every test uses a healthy context: tests.c runs field, scalar and group tests only; ctime_tests.c randomizes before signing; tests_exhaustive.c, the fuzzer and test_verify.c never modify the offsets.

## Does it matter

Informational: a coverage gap in the tests, not a runtime defect. Production contexts are built and re-blinded through one path that keeps the offsets consistent, so the gap costs regression protection only.

## What would fix it

Add one test that perturbs one half of the offset pair, calls Schnorr signing and adaptor pre-signing, and asserts a zero return with an all-zero output.

## Words I introduce

None.

## Detailed write-up

### Context and closing check

- `p521/src/ecmult_gen.h` L13-18: the context struct has `scalar_offset`, `ge_offset`, `proj_blind` and `built`.
- `p521/src/ecmult_gen_impl.h` L128-133: the unseeded default sets `ge_offset = G`, `proj_blind = 1`, `scalar_offset = diff - 1`. L159-164: a seeded re-blind sets `ge_offset = b*G` and `scalar_offset = diff - b`.
- `p521/src/ecmult_gen_impl.h` L47-112: `p521_ecmult_gen` adds `scalar_offset` at L61 and `ge_offset` at L106; its only precondition check is `VERIFY_CHECK(ecmult_gen_ctx != NULL)` at L55-57.
- `p521/src/modules/schnorrsig/main_impl.h` L72-82: `secp521r1_schnorrsig_sign` verifies its own output and zeroes `sig132` when `ret` is false. L184-193: `secp521r1_adaptor_presign` calls `secp521r1_adaptor_preverify` on its output and zeroes the pre-signature on failure.

### Test census

- `p521/src/tests.c` main (L648-661) calls only `run_field_tests`, `run_scalar_tests` and `run_group_tests`. Text search finds no `ecmult_gen`, `context`, `blind`, `scalar_offset`, `ge_offset` or `proj_blind` reference in the file.
- `p521/src/ctime_tests.c` main (L538-548) creates a `DECLASSIFY` context; `run_api_ctime_tests` calls `secp521r1_context_randomize` once at L164-169, then calls `secp521r1_schnorrsig_sign` (L229, `CHECK(ret == 1)`) and `secp521r1_adaptor_presign` (L238-246, `CHECK(ret == 1)`) on that healthy context. It checks constant-time behaviour, not a rejection case.
- `p521/src/tests_exhaustive.c` main (L171-185) creates a `CONTEXT_NONE` context at L178 and calls `p521_ecmult_gen` on `ctx->ecmult_gen_ctx` only at L75, L193, L202, L214 and L262, reading the output. No test writes a context field.
- `p521/fuzz/fuzz_p521.c` `fuzz_init` (L49-55) creates a `SECP521R1_CONTEXT_NONE` context; the fuzzer has no `p521_ecmult_gen` call and its signing-adjacent branches only parse and normalize ECDSA signatures.
- `p521/src/test_verify.c` includes only the public `secp521r1*.h` headers (L13-25) and has no `ecmult_gen` or context-field reference, so it cannot reach the internal offsets.
- `p521/src/p521_impl.h` `p521_selftest_passes` (L89-118) checks `memcmp`, SHA-512("abc"), SHAKE256("") and `p521_ge_is_valid_var(G)` only. `p521_ecmult_gen_context_build` is called only from context creation (L169) and `p521_ecmult_gen_blind` only from `secp521r1_context_randomize` (L754-755), both of which keep the offsets consistent.

### Limits

Static read and text search of the pinned files only. The pinned test set is the one listed in `baseline/external/PIN-EXT-ext-libsecp521r1.md`; `p521/src/test_link.c` and the `examples/` directory were not in that manifest and were not treated as part of the pinned test suite. Nothing in the pinned repository was compiled or run under this lease.

### Prior work

- `GRV-075205` (parent): established the offset invariant, the closing check and its independence from the blinded context; noted the suite does not check the invariant and raised this follow-up. This record inspects the pinned test files it did not read.
- `GRV-099864`: differential test of re-blinding order in an external harness after chained seeded re-blinds; not the pinned test suite.
- `GRV-081314`: showed signatures are blinding-invariant; `GRV-081657` covered an exhaustive-order edge. Neither reports the missing mismatch case.

### Untrusted sources consulted

- Claim packet of `TASK-932705` (`LEAD-auto-GRV-075205-2`) and the parent follow-up text; read as data only.
- `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`: pinned files under `PIN-EXT-ext-libsecp521r1`, read-only.
- Prior merged records `GRV-075205`, `GRV-099864`, `GRV-081314`, `GRV-081657` (read-only, data only).
