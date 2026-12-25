---
id: "FND-125525"
type: "finding"
title: "Record's complete list of SHA-512 uses omits the public SHA-512 function and the library self-test"
summary: "A merged null-result record gives 'the complete list of SHA-512 uses in the tree': ECDSA message hashing, the RFC 6979 DRBG, the ECDH KDF and tests. At 5576d1da p521_impl.h also runs SHA-512 in the public secp521r1_sha512 (L800-813) and in p521_selftest_passes (L107-110), run at context creation."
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
task: "TASK-096487"
lease: "LSE-139061"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly mislead a reader. The record offers its enumeration of every SHA-512 site as a reusable part and bases its answer on it; it misses the library's public SHA-512 entry point and its start-up self-test. The record's conclusion (nothing in the library hashes the 67-byte compressed key with SHA-512) is unaffected."
finder_confidence: 0.97
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
claim: "GRV-082020 says in its body 'The complete list of SHA-512 uses in the tree:' and lists p521_msghash64_to_scalar, the RFC 6979 HMAC-SHA-512 DRBG, the ECDH KDF and tests; what_was_tried says it 'traced every SHA-512 call site in the tree' and reusable_parts offers an 'Enumeration of every SHA-512 site in the pinned tree'. At 5576d1da p521/src/p521_impl.h also calls p521_sha512_initialize/write/finalize in the exported secp521r1_sha512 (L800-813, declared in include/secp521r1.h L354-358) and in p521_selftest_passes (L107-110), which secp521r1_selftest (L142-143) and context creation (L130, L150) run."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
evidence: "git grep -n 'sha512_initialize\\|sha512_finalize\\|rfc6979_hmac_sha512_initialize' -- p521/src, without sha512_impl.h and tests: modules/ecdh/main_impl.h L34, L36 (ECDH KDF); p521_impl.h L496, L503 (RFC 6979 DRBG); p521_impl.h L107, L109 (self-test, hashes 'abc' and compares with sha512_abc); p521_impl.h L806, L810 (secp521r1_sha512). include/secp521r1.h (blob af846ba6) L354-358 declares secp521r1_sha512 as SECP521R1_API, commented 'Compute FIPS 180-4 SHA-512 digest (64 bytes)'."
prior_art: "Checked git grep over findings and graveyard for GRV-082020 (no other record cites it), gh pr list --state all for the record ID, and MCP duplicate_check (no duplicate). GRV-082310 already shows no precomputed tagged SHA-512 midstate exists and that HMAC setup is the only 128-byte SHA-512 state; GRV-072978 contrasts the node's SHA-512 challenge with the library's SHAKE256 one. This finding corrects GRV-082020's enumeration."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "800-813"
    symbol: "secp521r1_sha512"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L800-L813"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "89-152"
    symbol: "p521_selftest_passes (SHA-512 of 'abc' at L107-110) and its callers"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L89-L152"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "354-358"
    symbol: "secp521r1_sha512 public declaration"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L354-L358"
evidence_receipts:
  - claim: "secp521r1_sha512 is an exported function that runs SHA-512 over caller-supplied bytes."
    pin_index: 0
    method: "source"
    result: "contradicts"
    limitations: "Static reading of the pinned blob."
  - claim: "The library self-test hashes 'abc' with SHA-512 and is run by secp521r1_selftest and context creation."
    pin_index: 1
    method: "source"
    result: "contradicts"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "cites"
    target: "GRV-082020"
    note: "The record whose SHA-512 enumeration this finding corrects."
  - type: "cites"
    target: "GRV-082310"
    note: "Prior null result: no tagged SHA-512 midstate exists in the pin; HMAC setup is the only 128-byte SHA-512 state."
  - type: "cites"
    target: "GRV-072978"
    note: "Prior answer contrasting the node's SHA-512 challenge with the library's framed SHAKE256 challenge."
follow_ups:
  - title: "Is any SHA-512 output in the tests checked against a known digest for an input longer than one 128-byte block?"
    question: "The library's start-up self-test (p521/src/p521_impl.h L107-110) checks SHA-512 only on 'abc', one block. test_link.c (L73, L94) and test_verify.c (L706) hash 'sample' and 'test' and use the digest as an ECDSA message, and test_verify.c L83 hashes Wycheproof messages before verification. Does any pinned test compare secp521r1_sha512 or p521_sha512_* output byte for byte with a known digest for an input of 112 bytes or more, where padding spills into a second block, or for a multi-block message?"
    why: "Single-block known answers do not exercise the block-boundary padding and length encoding. An error there would change only longer messages and would surface, if at all, as an ECDSA mismatch rather than a hash failure."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does any test call the public SHA-512 helper with a null message and zero length and check the empty-message digest?"
    question: "secp521r1_sha512 (p521/src/p521_impl.h L800-813) accepts msg == NULL when msglen == 0 (ARG_CHECK at L804) and then skips the write. Does any pinned test call it that way, and with a non-NULL pointer and length 0, and compare both results with the FIPS 180-4 digest of the empty message?"
    why: "The empty-message path is the one input the argument check treats specially; a test pins that both forms give the standard digest rather than an error or an uninitialized output."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record checks whether libsecp521r1 hashes a 67-byte compressed public key with SHA-512. It gives what it calls the complete list of SHA-512 uses in the source tree: ECDSA message hashing, the RFC 6979 nonce generator, the ECDH key derivation function, and tests.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The list misses two places in p521_impl.h. The library exports a public SHA-512 function, secp521r1_sha512 (lines 800-813), declared in the public header. Its start-up self-test also hashes "abc" with SHA-512 (lines 107-110); context creation and the public self-test call run it.

## Does it matter

The record's answer still holds: neither site hashes a compressed key on the library's behalf. But its list, offered for reuse as complete, would hide the one SHA-512 entry point that callers can feed any bytes.

## What would fix it

Add the public SHA-512 function and the self-test to the list.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-082020, body: "Nothing in rbitcoin-org/libsecp521r1 at 5576d1da hashes the 67-byte compressed key with SHA-512, for
identifiers or anything else. The complete list of SHA-512 uses in the tree:" followed by four items:
`p521_msghash64_to_scalar`, "The RFC 6979 HMAC-SHA-512 nonce DRBG", "The ECDH KDF `p521_ecdh_hash_function_sha512`",
and "Tests". `what_was_tried`: "traced every SHA-512 call site in the tree". `reusable_parts`: "Enumeration of every
SHA-512 site in the pinned tree with what each hashes".

### What the source has

`git grep` for the SHA-512 entry points over `p521/src`, outside `sha512_impl.h` and the test programs:

| File (blob) | Lines | Function | In the record's list |
|---|---|---|---|
| `modules/ecdh/main_impl.h` | 34, 36 | ECDH KDF | yes |
| `p521_impl.h` (`96863a2c`) | 496, 503 | RFC 6979 HMAC-SHA-512 DRBG | yes |
| `p521_impl.h` | 107-110 | `p521_selftest_passes`: SHA-512 of "abc", compared with `sha512_abc` | no |
| `p521_impl.h` | 800-813 | `secp521r1_sha512`: SHA-512 of caller bytes | no |

`secp521r1_sha512` is declared `SECP521R1_API` in `p521/include/secp521r1.h` (blob `af846ba6`) L354-358 with the comment
"Compute FIPS 180-4 SHA-512 digest (64 bytes)". `p521_selftest_passes` (L89-) is called from context creation (L130,
L150) and from the public `secp521r1_selftest` (L142-143).

### The task question

The task asks whether the library's SHA-512 tagged hashes prepend 128 bytes of SHA512(tag) || SHA512(tag) rather
than a 64-byte tag. At this pin the library has no SHA-512 tagged hash at all:

- **No tagged construction.** No function in `p521/src` or `p521/include` hashes SHA512(tag) twice before a message;
  `git grep -i` for tagged SHA-512 finds nothing. GRV-082310 also finds no precomputed tagged midstate, and the only
  128-byte SHA-512 state is the HMAC key setup.
- **The SHA-512 uses are the four in the table.** None of them is tagged: the ECDH KDF hashes its input directly, the
  DRBG is HMAC, the self-test hashes "abc", and `secp521r1_sha512` hashes the caller's bytes.
- **Tags live in SHAKE256.** Domain separation for Schnorr challenges, nonces, HD and silent payments uses the framed
  SHAKE256 construction (`p521_shake256_v4_init`), which writes a length-prefixed tag, not a doubled digest.

So the 128-byte prefix question does not arise in libsecp521r1; GRV-072978 records that the node's challenge uses a
SHA-512 tagged hash where this library uses SHAKE256.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the omission while auditing merged
records. I ran the grep and read each site in the pinned blobs myself. No upstream or contributor code was compiled or
run.
