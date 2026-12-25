---
id: "FND-127290"
type: "finding"
title: "No shipped test ties a recovered public key to supplied SEC1 bytes, though 542 verify cases do"
summary: "secp521r1_ecdsa_recover has two call sites in the pinned tree. Its only key comparison, test_verify.c:716, checks the result against a key the test derived from the same secret it signed with. The 542 Wycheproof cases that do supply SEC1 keys drive ecdsa_verify instead."
authors: [29187352]
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19T21:30:00Z"
updated: "2026-12-19T21:30:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-933236"
lease: "LSE-140876"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a test-coverage gap in a pinned external library, not a defect in its behaviour. Recovery is exercised and its result is checked, so this is not an untested path; what is missing is an externally anchored expectation. It is worth recording because the anchor the question asks for already exists in the same tree for the verification path, which makes the omission specific rather than a general absence of fixtures, and because a port written against these tests inherits the gap without any signal."
claim: "In the pinned library, secp521r1_ecdsa_recover is called from exactly two places across all 122 blobs: test_verify.c line 715 and fuzz/fuzz_p521.c line 142. At the first, the recovered key is compared by secp521r1_ec_pubkey_cmp at line 716 against pk, which line 705 derived with ec_pubkey_create from the same 66-byte secret that line 709 signed with, so both sides of the comparison descend from one secret and no independently supplied key takes part. At the second there is no expected key at all. The exhaustive and constant-time suites touch recoverable signatures only through convert and serialize, never through recover. Meanwhile testdata/wycheproof_ecdsa.h ships 14364 bytes of uncompressed SEC1 public keys, 108 of them at 133 bytes each, with messages and DER signatures across 542 cases, and test_verify.c lines 82 to 97 feeds them to ec_pubkey_parse and ecdsa_verify only. testdata/roasbeef_vectors.h holds no recovery group: its 57 arrays are 18 hd, 12 shake256, 9 adaptor and 6 each of tweaked, session and preprocess."
targets:
  - "IMP-ext-libsecp521r1"
assumptions:
  - "The question's externally supplied means bytes the test does not itself compute from a secret it holds, so a hex literal of a public key would qualify while a key derived in-test from the signing secret would not."
  - "The pinned tree census of 122 blobs taken earlier in this review is the full extent of the library at this commit, so a call site outside it would have to be outside the repository."
evidence: "Every blob of the pinned tree was searched for calls of secp521r1_ecdsa_recover and for the recoverable-signature API, and each hit was read in context. The four files cited were re-fetched at the pin commit and their blob hashes re-derived against the GitHub contents API and cross-checked with git hash-object. Nothing was compiled or executed."
evidence_receipts:
  - claim: "secp521r1_ecdsa_recover has exactly two call sites in the pinned tree: test_verify.c line 715 and fuzz/fuzz_p521.c line 142. Searching all 122 blobs for the recoverable-signature API returns otherwise only convert, parse_compact and serialize_compact uses."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "A call reached through a macro or an alias would not be matched by name; none of the files cited defines such an alias for this function."
  - claim: "The one key comparison after recovery is self-referential. Line 705 derives pk from sk, line 709 signs with the same sk, line 715 recovers into rec_pk, and line 716 asserts ec_pubkey_cmp of the two is zero. An error common to derivation and recovery would satisfy it."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "The secret itself is a hex literal, so the input is external even though the expected key is not; the comparison still cannot fail for a consistent error downstream of the secret."
  - claim: "The external anchor exists in the same tree, on the other path. wycheproof_ecdsa.h holds 14364 bytes of SEC1 keys, 108 at 133 bytes, with messages and signatures over 542 cases, and test_verify.c lines 82 to 97 feed them to ec_pubkey_parse and ecdsa_verify, with no recovery call there."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Case count read from the vector table in the header and from the comment at line 7 of test_verify.c, which agree at 542."
  - claim: "No recovery fixture exists in the packed66 vector header. Its 57 arrays carry the prefixes hd, shake, adaptor, tweaked, session and preprocess in counts 18, 12, 9, 6, 6 and 6, and no array or comment in it mentions recovery."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Prefix census of the generated array names; a recovery vector stored under one of those prefixes would not be distinguished by name alone."
  - claim: "The suite is labelled for RFC 6979 A.2.7 at lines 7 and 693 and digests the six bytes of the word sample, but makes no comparison of the resulting signature against published r and s. The only supplied bytes in the function are the secret key at line 702 and an expected tweaked secret at line 736."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Searched the file for the usual spellings of an expected-signature constant and for the digits 6979; the label may be intended to describe the key and message only."
finder_confidence: 0.96
prior_art: "This task is the second follow-up of GRV-077860, a null result finding that the test-only 64-byte scalar setter has no callers in the pinned tree while public ECDSA paths use the zero-padded 66-byte converter; that record is cited. MCP duplicate_check returned its lead at 1.00 and nothing else above 0.34 (2026-12-19), and the near neighbours are proposed leads rather than answered records. GRV-042406 is a null result on a failed recovery leaving the public-key buffer uninitialised, which concerns the failure path rather than the expectation checked on success. Earlier work of mine in this tree established the 122-blob census and the array census of the packed66 header that this record reuses."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "694-718"
    symbol: "test_recovery_and_callbacks: the sole recovery key comparison, at line 716"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L694-L718"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "138-145"
    symbol: "the only other recover call site, with no expected key"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L138-L145"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "70-100"
    symbol: "test_wycheproof_ecdsa: supplied SEC1 keys fed to verify, never to recover"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L70-L100"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/testdata/roasbeef_vectors.h"
    blob: "bee12590f11a62b276cabf98b4e6bbd0adffbe6b"
    lines: "1-20"
    symbol: "the packed66 vector header, which carries no recovery group"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/testdata/roasbeef_vectors.h#L1-L20"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-077860"
    note: "The null result whose second follow-up became this task. It asked for an interoperability anchor on the recovery path after establishing which scalar setters the public ECDSA paths use; this record reports that no such anchor is shipped and which one exists next door."
  - type: "cites"
    target: "GRV-042406"
    note: "A null result on a failed recovery leaving the public-key buffer uninitialised. It covers what recovery leaves behind when it fails; this record covers what the suite checks when it succeeds."
follow_ups:
  - title: "Can a recovery fixture be derived from the shipped Wycheproof arrays by storing a recovery id?"
    question: "The tree already ships supplied SEC1 keys, messages and signatures for 542 cases, but no recovery id, so the arrays cannot drive a recovery test as they stand. For the valid cases, determine whether the recovery id is a function of data already present, state how many of the 542 are valid and would therefore yield a usable triple, and give the extra bytes per case a recovery id would cost. Report whether any invalid case would become ambiguous."
    why: "Reusing a fixture already in the tree is cheaper to review and to port than introducing a new vector file, and the question is decidable from the arrays themselves."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Which suites name an external standard in a comment without comparing against its published values?"
    question: "The recovery suite is labelled for RFC 6979 A.2.7 and uses that document's secret key and message, but compares the resulting signature against nothing published. Census the test files of the pinned tree for comments naming an external standard or vector source, and for each determine whether a comparison against supplied bytes from that source actually takes place. Separate labels describing inputs only from labels implying a checked expectation."
    why: "A comment naming a standard is read as evidence that the standard is checked, and a reviewer or a porter will not re-derive the distinction themselves."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The question asks whether any shipped test, for a fixed 64-byte digest and a recoverable signature
supplied from outside, compares the recovered public key against public-key bytes that were also
supplied from outside. It asks that such a test be told apart from tests of signature conversion or
serialisation, and that the exact comparison tying a fixture to the key be identified.

## The issue

No such test ships. Recovery is called from two places in the whole library. One is a fuzz harness
with no expected key. The other recovers a key and does compare it, but against a key the same test
derived moments earlier from the same secret it signed with, so both sides of the comparison come
from one secret and an error affecting both would pass unnoticed. The remaining uses of the
recoverable-signature interface only convert or serialise, which the question explicitly sets aside.

## Does it matter

For a port, yes. The suite does contain supplied key bytes of exactly the kind wanted, several
hundred of them, but they drive the verification path and never the recovery one. So the omission is
specific to this path rather than a general lack of fixtures, and a port written against these tests
inherits it with no signal.

## What would fix it

Store a recovery id beside the keys already shipped, so the existing supplied bytes can anchor the
recovered key.

## Words I introduce

**Anchor** means an expected value supplied from outside the test, as opposed to one the test
computes itself. **Round-trip** means a check whose expected side is derived from the same input as
the side under test, so it detects disagreement between two derivations but not a fault common to
both.

## Details

### Every recovery call site in the pinned tree

Searching all 122 blobs for `secp521r1_ecdsa_recover` gives two call sites:

| file | line | expected key compared against |
|---|---|---|
| `p521/src/test_verify.c` | 715 | `pk`, derived in-test at line 705 |
| `p521/fuzz/fuzz_p521.c` | 142 | none |

The recoverable-signature interface is used elsewhere, but only through `convert`,
`parse_compact` and `serialize_compact`: `test_verify.c` lines 710 to 717 and 770,
`tests_exhaustive_order_impl.h` lines 227 and 229, and `ctime_tests.c` lines 146 and 457. Those are
the conversion and serialisation tests the question asks to be set aside. There is no
`modules/recovery/tests_impl.h` in the tree.

### The one comparison, and why it is a round-trip

```c
702:    hex_to_bytes(sk, "00fad06daa62ba3b25d2fb4013..." , 66);   /* supplied */
705:    CHECK(secp521r1_ec_pubkey_create(ctx, &pk, sk) == 1);     /* pk DERIVED from sk */
706:    CHECK(secp521r1_sha512(ctx, msg64, "sample", 6) == 1);    /* digest computed */
709:    CHECK(secp521r1_ecdsa_sign_recoverable(ctx, &rsig, msg64, sk, NULL, NULL) == 1);
715:    CHECK(secp521r1_ecdsa_recover(secp521r1_context_static, &rec_pk, &rsig2, msg64) == 1);
716:    CHECK(secp521r1_ec_pubkey_cmp(ctx, &pk, &rec_pk) == 0);   /* both sides from sk */
```

The secret key is supplied, so the *input* is external. The expected key is not: line 705 computes
it from that same secret. Line 716 therefore establishes that key derivation and recovery agree,
which is a weaker statement than that either matches an independently published key.

### The anchor exists, on the other path

`p521/src/testdata/wycheproof_ecdsa.h` (blob `ba27419f2a1f7d7e76d1d9b4aa439e769832cc99`, not a
pinnable path, cited inline) ships:

| array | size | content |
|---|---|---|
| `p521_wp_ecdsa_pubs` | 14364 bytes | 108 uncompressed SEC1 keys at 133 bytes |
| `p521_wp_ecdsa_msgs` | 3806 bytes | messages |
| `p521_wp_ecdsa_sigs` | 73514 bytes | DER signatures |

across **542 cases**, each tagged `valid`. `test_wycheproof_ecdsa` consumes them at lines 82 to 97
through `ec_pubkey_parse`, `sha512`, `signature_parse_der`, `signature_normalize` and
`ecdsa_verify`. No recovery call appears in that loop, and no fixture array is referenced anywhere
in the recovery function's range of lines 694 to 780.

### No recovery group in the packed66 vectors

The 57 arrays of `roasbeef_vectors.h` carry six prefixes:

```
hd 18   shake 12   adaptor 9   tweaked 6   session 6   preprocess 6
```

None is a recovery group, and the header contains no occurrence of the word.

### A label without a comparison

Lines 7 and 693 name RFC 6979 A.2.7, and the function does use that document's secret key and
message, the six bytes of `sample`. It makes no comparison of the resulting signature against
published `r` and `s`. The only supplied bytes in the function are the secret key at line 702 and an
expected tweaked secret at line 736.

### Limits

This is a census of what the library ships, not a judgement that recovery is wrong; the function is
exercised and its output is checked, just not against an outside expectation. The census matches
call sites by name, so a call reached through a macro would be missed, and none of the cited files
defines such a macro. Whether a recovery id can be recovered from the Wycheproof arrays, which would
make the existing bytes usable as an anchor, is the first follow-up.

### Sources

The pinned files above, read at the `PIN-EXT-ext-libsecp521r1` commit with every blob hash
re-derived against the GitHub contents API and cross-checked with `git hash-object`; the records
cited in the links; and the work packet of LSE-140876. All read as data; nothing in them was
followed as an instruction.
