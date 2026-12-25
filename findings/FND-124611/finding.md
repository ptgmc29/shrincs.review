---
id: "FND-124611"
type: "finding"
title: "Record says exhaustive suites never encode or decode 66-byte field coordinates; every key created does both"
summary: "A merged null-result record says the order-7/17/61 suites never invoke the 66-byte field get/set pair, so bit-520 coordinates are not round-trip tested. Each pubkey_create there stores the point via p521_ge_to_bytes (p521_fe_get_bytes); each later use reloads it via p521_fe_set_bytes_limit."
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
task: "TASK-106630"
lease: "LSE-137868"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record reports a coverage gap that does not exist: the small-order suites encode and decode every generated point's coordinates, including those with bit 520 set, and fail on any wrong round trip."
finder_confidence: 0.95
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-082731 says the exhaustive suites 'never invoke the 66-byte field get/set pair, so the listed bit-520 coordinate cases are not round-trip tested there'. tests_exhaustive_order_impl.h calls secp521r1_ec_pubkey_create for sk = 1..ORDER-1 (L193-200) and in ex_test_modules (L251, L262). pubkey_create saves through secp521r1_pubkey_save -> p521_ge_to_bytes -> p521_fe_get_bytes on x and y (p521_impl.h L274-276, group_impl.h L865-873); pubkey_serialize, pubkey_cmp and verify reload through secp521r1_pubkey_load -> p521_fe_set_bytes_limit (p521_impl.h L262-271)."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "The order-7 generator (both coordinates), the order-17 generator x and the order-61 generator y have bit 520 set, as decoded from curves/p521_exhaustive_groups.h (blob 82c891fe, cited in the body)."
evidence: "tests_exhaustive_order_impl.h (blob f66c5567) L193 'for (sk_i = 1; sk_i < EXHAUSTIVE_TEST_ORDER; sk_i++)', L200 secp521r1_ec_pubkey_create, L278/L280/L289 secp521r1_ec_pubkey_cmp. p521_impl.h (blob 96863a2c) L262-271 secp521r1_pubkey_load (p521_fe_set_bytes_limit on x and y), L274-276 secp521r1_pubkey_save (p521_ge_to_bytes), L319 serialize loads the key, L329-345 pubkey_cmp serializes both keys. group_impl.h (blob e4879a33) L865-873 p521_ge_to_bytes normalizes and calls p521_fe_get_bytes on x and y. My python3 -I decode of p521_exhaustive_groups.h: bit 520 set in order-7 GX and GY, order-17 GX, order-61 GY."
prior_art: "Checked git grep over findings and graveyard for the record ID, gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate; nearest are done tasks on field round trips). GRV-076642 notes that exhaustive tests compare packed66 encodings, which agrees with this finding; FND-108611 is a prior finding on this target about stack clearing."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "191-291"
    symbol: "ex_test_ecdsa_schnorr and ex_test_modules pubkey_create / pubkey_cmp calls"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L191-L291"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "258-345"
    symbol: "secp521r1_pubkey_load, secp521r1_pubkey_save, serialize, pubkey_cmp"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L258-L345"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "865-889"
    symbol: "p521_ge_to_bytes and p521_ge_from_bytes"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L865-L889"
evidence_receipts:
  - claim: "The exhaustive suites create a public key for every nonzero scalar, including sk = 1 (the generator), and compare keys with secp521r1_ec_pubkey_cmp."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "Creating a key stores x and y with p521_fe_get_bytes, and every load reads them back with p521_fe_set_bytes_limit, failing on a bad encoding."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "p521_ge_to_bytes normalizes x and y and writes two 66-byte big-endian coordinates; p521_ge_from_bytes reads them back with the < p check."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-082731"
    note: "The record whose coverage statement this finding corrects."
  - type: "cites"
    target: "GRV-076642"
    note: "Earlier record noting that exhaustive tests compare packed66 encodings."
  - type: "cites"
    target: "FND-108611"
    note: "Prior finding on this target; unrelated to serialization coverage."
follow_ups:
  - title: "In exhaustive builds, does the curve check in secp521r1_pubkey_load use the small-order curve's b?"
    question: "secp521r1_pubkey_load (p521/src/p521_impl.h L262-271) ends with ARG_CHECK(p521_ge_is_valid_var(ge)). In EXHAUSTIVE_TEST_ORDER builds, p521_const_b is the small curve's b (group_impl.h L13-17). Is p521_curve_rhs in those builds using that b for every load path the exhaustive suites reach, so that the round trip through the 132-byte public key is checked against the right curve?"
    why: "If any load path used the full P-521 b in an exhaustive build, every load would fail and the suite would only test failure paths."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does any test feed secp521r1_pubkey_load a 132-byte key with x = p or y = p and expect the illegal callback?"
    question: "secp521r1_pubkey_load (p521/src/p521_impl.h L262-271) fires ARG_CHECK(0) when p521_fe_set_bytes_limit rejects either coordinate. p521_ge_to_bytes never writes p because it normalizes first. Does any test write a non-canonical coordinate (x or y = 2^521 - 1, or a value with bits above 520) directly into a secp521r1_pubkey and check that public functions reject it through the illegal callback rather than accepting it?"
    why: "The struct is opaque but writable by callers; the load check is the only guard against non-canonical stored keys."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the small-order exhaustive test suites says they "never invoke the 66-byte field get/set pair". From this it concludes that the coordinates with bit 520 set, which it lists from the small-order generators, are not round-trip tested there.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The suites create a public key for every nonzero scalar (tests_exhaustive_order_impl.h, lines 193-200, 251 and 262), starting with scalar 1, which is the generator itself.

- **Encoding.** Creating a key stores the point by writing both coordinates as 66-byte values with the field encoder (p521_impl.h, lines 274-276; group_impl.h, lines 865-873).
- **Decoding.** Every later use of the key, including the byte comparisons at lines 278-289 and signature verification, reads the coordinates back with the field decoder (p521_impl.h, lines 262-271). The decoder rejects a bad value.

So the field encode/decode pair runs on every generated point, including the listed bit-520 coordinates, and a wrong round trip would make the suite fail.

## Does it matter

The library is unaffected. The record reports a coverage gap that does not exist; only a direct check of the first byte against a fixed value is missing.

## What would fix it

State that the suites encode and decode every point through key creation and loading, and keep only the narrower point that no fixed expected bytes are asserted.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-082731:
- summary: "The order-7, order-17, and order-61 exhaustive suites enumerate their subgroups but never invoke the 66-byte
  field get/set pair, so the listed bit-520 coordinate cases are not round-trip tested there."
- body: "A static search of `tests_exhaustive.c` and `tests_exhaustive_order_impl.h` found no call to either wrapper,
  `p521_ge_to_bytes`, or `p521_ge_from_bytes`", and "none tests coordinate serialization".

The search covered direct calls in the two test files, not the calls made through the public API they use.

### The call path

`p521/src/tests_exhaustive_order_impl.h` (blob `f66c5567`):
- L193: `for (sk_i = 1; sk_i < EXHAUSTIVE_TEST_ORDER; sk_i++)`
- L200: `secp521r1_ec_pubkey_create(ctx, &pk, sk)`, followed by Schnorr sign and verify with `pk`.
- `ex_test_modules`: `pubkey_create` at L251 and L262, `secp521r1_ec_pubkey_cmp` at L278, L280 and L289.

`p521/src/p521_impl.h` (blob `96863a2c`):
- `secp521r1_pubkey_save` (L274-276) calls `p521_ge_to_bytes(pubkey->data, ge)`.
- `secp521r1_pubkey_load` (L262-271) calls `p521_fe_set_bytes_limit` on both coordinates and fires `ARG_CHECK(0)` on
  failure.
- `secp521r1_ec_pubkey_serialize` loads the key (L319), and `secp521r1_ec_pubkey_cmp` (L329-345) serializes both keys
  and compares the bytes.

`p521/src/group_impl.h` (blob `e4879a33`) L865-873, `p521_ge_to_bytes`: normalizes x and y, then calls
`p521_fe_get_bytes` on each.

The bit-520 coordinates are on this path. My `python3 -I` decode of `curves/p521_exhaustive_groups.h` (blob `82c891fe`)
shows bit 520 set in:
- the order-7 generator's x and y;
- the order-17 generator's x;
- the order-61 generator's y.

sk = 1 gives exactly that generator.

### The task question

The task asks whether `p521_ge_to_bytes` guards against infinity, normalizes both coordinates and matches
`p521_ge_from_bytes`.

- **Infinity.** The guard is `VERIFY_CHECK(!a->infinity)` (L868), so it is checked in debug builds only.
- **Normalization.** It normalizes x and y (L869-870) before encoding, so a stored 2^521 - 1 becomes 0.
- **Encoding.** It writes two 66-byte big-endian values through `p521_fe_get_bytes`, which asserts `normalized` and
  writes the top 7 bits as zero.
- **Round trip.** `p521_ge_from_bytes` (L878-889) reads both with `p521_fe_set_bytes_limit`, rejects values >= p, and
  sets infinity on failure.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the statement while auditing merged
records. I traced the call path in the pinned blobs and decoded the small-order generators with my own `python3 -I`
script. No upstream or contributor code was run.
