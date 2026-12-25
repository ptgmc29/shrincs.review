---
id: "FND-125436"
type: "finding"
title: "Record says p521_fe_set_bytes_mod is called only in unit tests; the generator blinding in ecmult_gen calls it"
summary: "A merged null-result record says p521_fe_set_bytes_mod is 'called ONLY in tests.c:105, 116, 122' and 'never called outside unit tests'. At 5576d1da ecmult_gen_impl.h L150 calls it in p521_ecmult_gen_blind to turn SHAKE256 output into the projective blind; ctime_tests.c calls it twice."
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
task: "TASK-107629"
lease: "LSE-138891"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record presents 'never called outside unit tests' as its extension over prior work; a reader relying on it would miss the production use in generator blinding when reviewing the reducing decoder."
finder_confidence: 0.98
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-083355 says 'p521_fe_set_bytes_mod is called ONLY in tests.c:105, 116, 122' and that its audit confirms 'p521_fe_set_bytes_mod is never called outside unit tests'. At 5576d1da, p521/src/ecmult_gen_impl.h L150 'p521_fe_set_bytes_mod(&f, blind_out);' in p521_ecmult_gen_blind reduces SHAKE256 output into the projective blind used by every p521_ecmult_gen call, and p521/src/ctime_tests.c L78 and L88 call it too. Out-of-scope ECDSA and ellsq code also call it."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "The ECDSA (ecdsa_impl.h L166) and ellsq (ellsq/main_impl.h L236, L237, L268) callers are outside this review's scope and are listed only for completeness."
evidence: "grep -rn 'p521_fe_set_bytes_mod(' p521 at the pinned commit, excluding the definition: ctime_tests.c (blob ae2df246) L78, L88; ecdsa_impl.h L166; ecmult_gen_impl.h (blob 4aff7f1c) L150; ellsq/main_impl.h L236, L237, L268; tests.c (blob d6e5dcc2) L105, L116, L122. ecmult_gen_impl.h L123 declares unsigned char blind_out[132]; L145-146 squeeze 132 bytes; L149-151 '/* Nonzero projective blind f. */ p521_fe_set_bytes_mod(&f, blind_out); p521_fe_cmov(&f, &p521_fe_one, p521_fe_normalizes_to_zero(&f));'."
prior_art: "Checked git grep over findings and graveyard for the record ID, gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate; nearest FND-124816 at 0.31). FND-121384 and FND-124816 correct similar caller claims in other records (GRV-078258, GRV-076393, GRV-081539, GRV-072638); this finding corrects GRV-083355, which neither cites."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "116-155"
    symbol: "p521_ecmult_gen_blind (set_bytes_mod at L150)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L116-L155"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "70-90"
    symbol: "constant-time test calls to p521_fe_set_bytes_mod"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L70-L90"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "166-173"
    symbol: "p521_fe_set_bytes_mod wrapper"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L166-L173"
evidence_receipts:
  - claim: "p521_ecmult_gen_blind calls p521_fe_set_bytes_mod on its 132-byte SHAKE256 output to form the projective blind."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "ctime_tests.c calls p521_fe_set_bytes_mod on 66-byte buffers at L78 and L88."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The wrapper reads exactly 66 bytes through the backend and marks the result magnitude 1, not normalized."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading; the backend bodies read 66 bytes in both layouts."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-083355"
    note: "The record whose caller claim this finding corrects."
  - type: "cites"
    target: "FND-121384"
    note: "Corrects similar set_bytes_mod caller claims in other records."
follow_ups:
  - title: "Does p521_ecmult_gen apply proj_blind by rescaling Z after the comb, and is that rescale correct for f = 1?"
    question: "p521_ecmult_gen_blind stores the projective blind f in ecmult_gen_ctx->proj_blind (p521/src/ecmult_gen_impl.h L150-152), replacing a zero result by 1. Where does p521_ecmult_gen use proj_blind, does it rescale the accumulated Jacobian point by f (multiplying X by f^2, Y by f^3, Z by f), and is that rescale the identity when f = 1, the unblinded value set by context_build?"
    why: "If the blind were applied to only some coordinates, results would be wrong only after randomization, which few tests exercise."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does any test check that context randomization changes the blinding but not the results of key generation?"
    question: "p521_ecmult_gen_blind (p521/src/ecmult_gen_impl.h L139-163) mixes the previous scalar_offset and seed32 into new proj_blind and scalar_offset values. Does any test in p521/src/tests.c randomize a context twice with different seeds, check that the stored blinding values differ, and check that secp521r1_ec_pubkey_create gives the same public key before and after each randomization?"
    why: "A blinding update that silently did nothing, or that changed results, would only be caught by a test that checks both properties."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about decoding 66-byte field values says the reducing decoder (the one that accepts values at or above p and reduces them) is "called ONLY in tests.c:105, 116, 122". As its extension over earlier records, it says the decoder "is never called outside unit tests".

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The generator-multiplication blinding code calls the reducing decoder in production (ecmult_gen_impl.h, line 150). It turns 66 bytes of hash output into the random projective blind used by every generator multiplication. The constant-time test program also calls it (ctime_tests.c, lines 78 and 88). Out-of-scope ECDSA and Elligator code call it as well.

## Does it matter

The library is unaffected: that use reduces hash output rather than decoding an input, so the record's point that key and point parsers reject values at or above p still holds. The caller claim it offers as its extension is wrong.

## What would fix it

Replace "called only in tests" with the full caller list, and note that the production use (generator blinding) reduces hash output rather than parsing input.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-083355:
- body: "`p521_fe_set_bytes_mod` is called ONLY in `tests.c:105, 116, 122`."
- prior-work relation: "... confirming `p521_fe_set_bytes_mod` is never called outside unit tests."
- reusable parts: "Call-site audit showing every production 66-byte field/key decoder routes exclusively through
  p521_fe_set_bytes_limit."

### What the source has

`grep -rn 'p521_fe_set_bytes_mod(' p521` at the pinned commit, excluding the definition:

| file | lines | context | scope |
|---|---|---|---|
| `src/ecmult_gen_impl.h` (blob `4aff7f1c`) | 150 | `p521_ecmult_gen_blind`: projective blind from SHAKE256 output | in scope, production |
| `src/ctime_tests.c` (blob `ae2df246`) | 78, 88 | constant-time test | test |
| `src/tests.c` (blob `d6e5dcc2`) | 105, 116, 122 | unit tests | test |
| `src/ecdsa_impl.h` | 166 | ECDSA r reduction | out of scope |
| `src/modules/ellsq/main_impl.h` | 236, 237, 268 | Elligator decoding | out of scope |

`ecmult_gen_impl.h`:

    unsigned char blind_out[132];                                        /* L123 */
    ...
    p521_shake256_squeeze(&st, blind_out, sizeof(blind_out));            /* L146 */
    /* Nonzero projective blind f. */
    p521_fe_set_bytes_mod(&f, blind_out);                                /* L150 */
    p521_fe_cmov(&f, &p521_fe_one, p521_fe_normalizes_to_zero(&f));      /* L151 */

The record's reusable claim that every production 66-byte field or key *decoder* uses `set_bytes_limit` remains true
for in-scope input parsing. The generator-blinding call reduces hash output, not caller-supplied encodings.

### The task question

The task asks whether every caller of `p521_fe_set_bytes_mod` supplies at least 66 bytes. The wrapper
(`field_impl.h`, blob `9f6f1c1b`, L166-173) and both backends read exactly 66 bytes.

| caller | buffer | size |
|---|---|---|
| ecmult_gen L150 | `blind_out` | 132 |
| ctime_tests L78 | `buf` | 66 |
| ctime_tests L88 | `over_buf` | 66 |
| tests.c L105, L116, L122 | `buf` | 66 |

So every in-scope caller passes at least 66 bytes. The out-of-scope ECDSA and ellsq callers were not part of this
check.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the claim while auditing merged
records. I re-ran the grep on the pinned tree and read each caller and buffer declaration myself. No upstream or
contributor code was run.
