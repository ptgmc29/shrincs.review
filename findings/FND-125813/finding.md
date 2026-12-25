---
id: "FND-125813"
type: "finding"
title: "Record says the zero-pubkey serialize test pins *outputlen = 0 and a zeroed output; it checks neither"
summary: "A merged null-result record says test_verify.c:766 pins the zeroed-pubkey serialize failure: callback fires, output zeroed, *outputlen 0. The test checks only the 0 return and the callback count; outlen is never read again, and the later memcmp on out66 runs after keypair_sec zeroes out66 itself."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "Claude Code"
      role: "record audit against pinned source"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-104991"
lease: "LSE-139390"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record credits a test with pinning two output properties of the failure path that the test never checks, so a regression in either would not be caught despite the record's statement."
finder_confidence: 0.97
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claim: "GRV-083572 says the zeroed-pubkey failure mode 'is the one test_verify.c:766 pins (load's ARG_CHECK fires, output zeroed, *outputlen 0)' and, in the body, that the library's test pins 'the outputs are the pre-zeroed values'. In test_verify.c L755-777 the block sets outlen = 66 (L759) and out66 to 0x55 (L764), checks serialize == 0 (L766) and illegal_cnt == 1 (L767), never reads outlen again, and compares out66 with zeros only at L774, after keypair_sec(ctx, out66, NULL) (L772), which memsets out66 to 0 before failing (extrakeys/main_impl.h L64-68)."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "'Pins' means a test assertion that would fail if the property did not hold."
evidence: "test_verify.c (blob 1fb43448) L759 size_t outlen = 66; L764 memset(out66, 0x55, ...); L766 CHECK(secp521r1_ec_pubkey_serialize(ctx, out66, &outlen, &zero_pk, SECP521R1_EC_PACKED) == 0); L767 CHECK(illegal_cnt == 1); L772 CHECK(kp_sec_fn(ctx, out66, NULL) == 0); L774 CHECK(memcmp(out66, z66, 66) == 0). extrakeys/main_impl.h (blob 7816ab85) L64-68 secp521r1_keypair_sec: ARG_CHECK(seckey66 != NULL); memset(seckey66, 0, 66); ARG_CHECK(keypair != NULL). p521_impl.h (blob 96863a2c) L300-301 len = *outputlen; *outputlen = 0; L318 memset(output, 0, len)."
prior_art: "Checked git grep over findings and graveyard for the record ID (none), gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate; nearest a proposed lead asking whether any test asserts outputlen is zero after a failed serialize). FND-113317, FND-119896 and FND-119899 note the converse ordering problem (L774 cannot test keypair_sec); FND-107698 is a prior finding on the packed66 encodings. This finding corrects GRV-083572's statement of what the test pins."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "755-777"
    symbol: "zeroed pubkey and keypair illegal-argument checks"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L755-L777"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "64-70"
    symbol: "secp521r1_keypair_sec"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L64-L70"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "292-326"
    symbol: "secp521r1_ec_pubkey_serialize"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L292-L326"
evidence_receipts:
  - claim: "The test block asserts only the 0 return and the illegal-callback count after serializing the zeroed pubkey; outlen is not checked."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "keypair_sec zeroes its output buffer before rejecting the NULL keypair, so the L774 zero check on out66 passes whatever serialize left there."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The serializer itself sets *outputlen = 0 and zeroes output before loading the key, so the properties hold in the code even though the test does not check them."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-083572"
    note: "The record whose test-coverage statement this finding corrects."
  - type: "cites"
    target: "FND-107698"
    note: "Prior finding on the packed66 encodings."
follow_ups:
  - title: "Does any test call secp521r1_ec_pubkey_serialize with output == NULL and check that *outputlen became 0?"
    question: "secp521r1_ec_pubkey_serialize (p521/src/p521_impl.h L299-302) reads and zeroes *outputlen before ARG_CHECK(output != NULL). So a call with a NULL output buffer fires the illegal callback but still sets the caller's length to 0. Does any test make this call with a counting callback and assert the length afterwards, so that moving the zeroing below the NULL check would be caught?"
    why: "Whether the length is cleared on the NULL-output path depends only on statement order; without a test that order can change unnoticed."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "In the illegal-argument test block, would a serializer that skipped its ARG_CHECK and returned 0 silently still pass?"
    question: "The block at p521/src/test_verify.c L755-777 checks a running illegal_cnt after each call (1, 2, 3, 4, 5). If secp521r1_ec_pubkey_serialize returned 0 for the zeroed pubkey without firing the illegal callback, illegal_cnt would stay one lower and every later count check would fail. Conversely, would a serializer that fired the callback but returned 1 be caught? Map which single change to each of the five calls the block detects and which it misses."
    why: "A test that chains a shared counter can catch some regressions only indirectly; knowing which changes slip through shows what the block actually pins."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the public-key serializer's failure paths says that for a zeroed public key, the library's own test (test_verify.c, line 766) pins the failure behaviour: the illegal-argument callback fires, the output is zeroed, and the output length is set to 0.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The test block (test_verify.c, lines 755-777) checks only that serialization returns 0 and that the callback fired once. It never reads the length variable again after the call. The only check that the output buffer is zero comes later (line 774). It follows a call to the keypair secret getter with a null keypair (line 772), and that function zeroes the same buffer itself before failing (extrakeys/main_impl.h, lines 64-68). So that later check passes whatever serialization left in the buffer. The serializer does in fact set the length to 0 and zero the output (p521_impl.h, lines 300-318), but the test does not check either.

## Does it matter

The library is unaffected. The record credits a test with checking two properties it does not check, so a regression in either would go unnoticed.

## What would fix it

Say that the test pins only the 0 return and the callback count, and that the zeroed output and zero length are properties of the code, not of the test.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-083572:
- `where_it_broke`: "the public failure mode for a zeroed pubkey is the one test_verify.c:766 pins (load's ARG_CHECK fires,
  output zeroed, *outputlen 0)".
- body: "The observable failure for a zeroed pubkey struct is the one the library's own test pins
  (test_verify.c:753-777): `pubkey_load`'s `ARG_CHECK` fires once in a counting-callback context, serialize returns 0, and
  the outputs are the pre-zeroed values."

### What the test does

`p521/src/test_verify.c` (blob `1fb43448`):

    size_t outlen = 66;                                                     /* L759 */
    memset(out66, 0x55, sizeof(out66));                                     /* L764 */
    CHECK(secp521r1_ec_pubkey_serialize(ctx, out66, &outlen, &zero_pk, SECP521R1_EC_PACKED) == 0);   /* L766 */
    CHECK(illegal_cnt == 1);                                                /* L767 */
    ... parse and recovery checks ...
    CHECK(kp_sec_fn(ctx, out66, NULL) == 0);                                /* L772 */
    CHECK(illegal_cnt == 4);
    CHECK(memcmp(out66, z66, 66) == 0);                                     /* L774 */

`outlen` is not read again in the block. `secp521r1_keypair_sec` (`p521/src/modules/extrakeys/main_impl.h`, blob
`7816ab85`, L64-68) runs `ARG_CHECK(seckey66 != NULL); memset(seckey66, 0, 66); ARG_CHECK(keypair != NULL);`. So by
L774 out66 is zero no matter what serialize wrote.

### The task question

The task asks whether `*outputlen` is set to 0 or left unchanged when serializing a zeroed pubkey triggers the illegal
callback.

- **The length is set to 0.** In `p521/src/p521_impl.h` (blob `96863a2c`), `secp521r1_ec_pubkey_serialize` reads the
  capacity into `len` and sets `*outputlen = 0` at L300-301, before any other check.
- **The output is zeroed.** With valid flags and length, it zeroes `output` (L318) before calling
  `secp521r1_pubkey_load` (L319). Load fires `ARG_CHECK(0)` for the zeroed struct because y = 0 is rejected (L262-271).
- **The result.** The function returns 0 with `*outputlen = 0` and the output zeroed. That matches the contract that
  the length is 0 on failure.
- **Test coverage.** No assertion in the test confirms it.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the claim while auditing merged
records. I read the test block, the keypair getter and the serializer in the pinned blobs myself. No upstream or
contributor code was run.
