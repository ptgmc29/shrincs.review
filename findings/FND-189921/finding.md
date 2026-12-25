---
id: FND-189921
type: finding
title: Caching P-521 verifier aborts on a size mismatch where the base verifier returns false
summary: At bitcoin-hashstone/bitcoin b469e9c9, base VerifyP521Signature forwards to P521Verify, which returns false unless key is 66 bytes and signature 132 bytes. The public caching override calls ComputeEntryP521 first, whose assert at line 64 of the signature-cache source aborts on any other length.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-23'
updated: '2026-12-23'
license: MIT
baseline: R4
task: TASK-149030
lease: LSE-220972
finding_type: discrepancy
claim: At bitcoin-hashstone/bitcoin PR 7 commit b469e9c9409301429f46a1fbeda005df702e7ca0, GenericTransactionSignatureChecker::VerifyP521Signature (pins[0], L1818-1821) does not itself check lengths but forwards to P521Verify, whose L29 guard (pins[3]) returns false for any pubkey size other than 66 or signature size other than 132 before parsing or library verification. The public override CachingTransactionSignatureChecker::VerifyP521Signature (pins[6], L103-111) calls ComputeEntryP521 (pins[5], L60-67) first, which only asserts those sizes at L64; a direct call with a malformed span therefore aborts in an assertions-enabled build instead of returning false as the base checker does.
targets:
- COD-hashstone-pr7-tapscript-c2
- COD-hashstone-pr7-sigcache
- COD-hashstone-pr6-p521-subtree
- SPC-hashstone-p521-schnorr
claimed_severity: low
severity_argument: The public caching override aborts at line 64 of the signature-cache implementation (pins[5]) when called directly with a non-66-byte key or non-132-byte signature, while the base VerifyP521Signature and P521Verify return false for the same spans; this is an interface precondition divergence (low) because every in-tree script caller gates the sizes before the cache and there is no current consensus path.
assumptions:
- The finding concerns the public caching override as an interface entry point; every in-tree script caller reaches it only through EvalChecksigTapscript and CheckP521Signature, which enforce 66-byte keys and 132-byte signatures after hash-type removal.
- The consequence is evaluated for an assertions-enabled build, including the unit-test build; the signature-cache implementation includes <cassert> at L17 and executes the assert at L64 (pins[5]). If assertions were compiled out, the same direct call would hash unchecked spans before the only runtime guard in P521Verify.
- Only the pinned tree at b469e9c9409301429f46a1fbeda005df702e7ca0 was inspected; no contributor code was compiled or executed.
evidence: 'Read at PIN-EXT-ext-hashstone-rest (bitcoin-hashstone/bitcoin b469e9c9409301429f46a1fbeda005df702e7ca0), with blob hashes recomputed by check_p521_lengths.py: pins[0]-[1], interpreter implementation, blob 49112ff94aa1f95e4c4afdda35a0b3d1d7162330 (L1818-1821 bare forward; L1884-1903 CheckP521Signature gate at L1889, hash-type pop at L1892-1893, verify call at L1901); pins[2], interpreter header, blob f4d6ea0391e301f09bc3eb04680e8da3b3a525ab (L357-362 protected virtual declarations); pins[3], P-521 implementation, blob b67947398fbf1a52fb771aba90e1132b339bd25b (L23-33 P521Verify, guard at L29 before parse L31 and verify L32); pins[4], P-521 header, blob 47290010b5df9298fe87dff55c93e8f3c67519e9 (L13-21 sizes and documented false on other sizes); pins[5]-[6], signature-cache implementation, blob 97e351b85fd6b2c5f683f785d6c9e34c6cf34f75 (L60-67 ComputeEntryP521 assert L64; L103-111 caching override calls it at L106); pins[7], signature-cache header, blob ffb13df3e43093859f67051fc9bbb22eed55452b
  (L75-81 public override); pins[8]-[9], P-521 test source, blob 25a5f59ba526a5bcf89c447cb55fa53303ce40b3 (L103-114 tests P521Verify malformed sizes; L120-158 direct cache tests use only 66/132). Ran check_p521_lengths.py inside the work folder: it confirms all blob hashes, checks the guard lines, enumerates all 19,881 (pubkey size, signature size) pairs 0..140 through the 0xc2 path (only (66,132) and (66,133 with nonzero hash type popped to 132) reach P521Verify''s library calls), and prints base verify false vs caching abort for (65,132), (67,132), (66,131), (66,133).'
finder_confidence: 0.9
prior_art: 'GRV-120668 establishes that P521Verify returns false before the library call unless the key is 66 bytes and signature 132 bytes; GRV-121267 and GRV-121043 establish that CheckP521Signature passes the popped 132-byte signature to VerifyP521Signature and the P cursor cache; GRV-120195 establishes that the cache stores only after P521Verify returns true. None treats the public caching override''s behavior on a direct malformed-size call: it calls ComputeEntryP521 before the base verifier and aborts at its assert instead of returning false like the base wrapper. GRV-120309 shows all in-tree callers gate the sizes and that assertions are not compiled out, but does not record this interface divergence. FND-182004 reports a related public caching-override length-precondition defect on PIN-R4-net-node, where ComputeEntryP521 has no assert and a wrong-width key can return true on a cache hit; this check is at the hashstone PR7 pin, where the assert instead aborts in assertions-enabled
  builds, and it contrasts that behavior with the safe-false base wrapper.'
follow_ups:
- title: Document the bare-signature contract of VerifyP521Signature
  question: At bitcoin-hashstone/bitcoin b469e9c9409301429f46a1fbeda005df702e7ca0, CheckP521Signature (pins[1], L1889-L1901) accepts 132 or 133 signature bytes and strips a trailing hash-type byte before calling VerifyP521Signature, while the public caching override (pins[6], L103-L111) asserts a 132-byte signature at L64 and aborts on the unstripped 133-byte form. Do the interpreter header at pins[2] L360 or the signature-cache header at pins[7] L80 state the required input shape for VerifyP521Signature, or should that contract be documented for direct callers?
  why: A direct caller or test that passes a witness-shaped 133-byte span to the caching override hits the assert rather than returning false; documenting whether the method expects a bare 132-byte signature separates caller preconditions from code defects.
  targets:
  - COD-hashstone-pr7-tapscript-c2
  - COD-hashstone-pr6-p521-subtree
  severity_guess: low
  suggested_kind: lead-research
- title: Check whether P521Verify's self-test can follow the size guard
  question: At bitcoin-hashstone/bitcoin b469e9c9409301429f46a1fbeda005df702e7ca0, P521Verify (pins[3], L23-L33) calls P521Selftest() at L25 before its 66-byte key and 132-byte signature guard at L29. Can the size guard be placed before the self-test so malformed spans return false without triggering the library self-test, and does any caller rely on the self-test running for wrong-size inputs?
  why: The guard returns false before any library parse or verify call, so moving it earlier would avoid running a one-time library self-test for malformed inputs; the answer decides whether the current call order is intentional or can be tightened.
  targets:
  - COD-hashstone-pr6-p521-subtree
  - SPC-hashstone-p521-schnorr
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1818-1821
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1818-L1821
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1884-1903
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1884-L1903
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.h
  blob: f4d6ea0391e301f09bc3eb04680e8da3b3a525ab
  lines: 357-362
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.h#L357-L362
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/p521.cpp
  blob: b67947398fbf1a52fb771aba90e1132b339bd25b
  lines: 23-33
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/p521.cpp#L23-L33
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/p521.h
  blob: 47290010b5df9298fe87dff55c93e8f3c67519e9
  lines: 13-21
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/p521.h#L13-L21
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/sigcache.cpp
  blob: 97e351b85fd6b2c5f683f785d6c9e34c6cf34f75
  lines: 60-67
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/sigcache.cpp#L60-L67
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/sigcache.cpp
  blob: 97e351b85fd6b2c5f683f785d6c9e34c6cf34f75
  lines: 103-111
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/sigcache.cpp#L103-L111
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/sigcache.h
  blob: ffb13df3e43093859f67051fc9bbb22eed55452b
  lines: 75-81
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/sigcache.h#L75-L81
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/p521_tests.cpp
  blob: 25a5f59ba526a5bcf89c447cb55fa53303ce40b3
  lines: 103-114
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/p521_tests.cpp#L103-L114
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/p521_tests.cpp
  blob: 25a5f59ba526a5bcf89c447cb55fa53303ce40b3
  lines: 120-158
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/p521_tests.cpp#L120-L158
links:
- type: about
  target: COD-hashstone-pr7-tapscript-c2
- type: cites
  target: GRV-120668
- type: cites
  target: GRV-121267
- type: cites
  target: GRV-121043
- type: cites
  target: GRV-120195
- type: cites
  target: FND-182004
- type: cites
  target: GRV-120309
---

# Caching P-521 verifier aborts on a size mismatch where the base verifier returns false

## What the text says

The P-521 verifier contract says verification succeeds only for a 66-byte packed public key and a 132-byte signature and returns false for any other sizes. The non-caching signature checker forwards its spans directly to that verifier and returns false on any size mismatch.

## The issue

This is about one implementation, the Bitcoin node checker. The public caching override computes a cache entry before calling the base verifier; that entry function enforces the fixed sizes only with an assertion, so a direct call with a 65- or 67-byte key or a 131- or 133-byte signature aborts instead of returning false. The base checker returns false for the same inputs.

## Does it matter

A direct caller or unit test that reaches the caching override with a malformed span can terminate the process on an assertion failure, while the base interface returns false; no script path does this today because the script checker rejects those sizes before calling either verifier.

## What would fix it

Check the 66-byte key and 132-byte signature sizes at the start of the caching override, or make the entry function accept only fixed-extent spans or return an error, so malformed spans return false before the assertion is reached.

## Words I introduce

Caching override: the public CachingTransactionSignatureChecker::VerifyP521Signature method. Entry function: SignatureCache::ComputeEntryP521. Base checker: TransactionSignatureChecker.

# LSE-220972 / TASK-149030 working notes

## Question

At the merged bitcoin-hashstone picture (bips PR 4 `621d3bb8e3cc`, bitcoin PR 6
`99618baa373e`, bitcoin PR 7 `b469e9c94093`), does
`VerifyP521Signature` enforce `sig.size() == 132` and `pubkey.size() == 66`
before calling `P521Verify` and return false safely on mismatch?

## Answer

There are two `VerifyP521Signature` implementations in the PR 7 tree:

1. **Base virtual (`GenericTransactionSignatureChecker<T>`, protected,
   interpreter header L360 (pins[2]); interpreter implementation L1818-1821
   (pins[0])).** It performs no size test
   itself: its body is exactly `return P521Verify(sig, pubkey, sighash);`.
   `P521Verify` (P-521 implementation L23-33, pins[3], blob
   `b67947398fbf1a52fb771aba90e1132b339bd25b`) performs the runtime guard at
   **L29**:
   `if (pubkey.size() != P521_PUBKEY_SIZE || sig.size() != P521_SIGNATURE_SIZE) return false;`
   (66 and 132 from P-521 header L14-15, pins[4], blob
   `47290010b5df9298fe87dff55c93e8f3c67519e9`). The guard is before
   `secp521r1_ec_pubkey_parse` (L31) and `secp521r1_schnorrsig_verify` (L32).
   Base mismatch therefore returns false with no assertion or invalid read.
   `P521Verify`'s documented contract (P-521 header L17-20) is "Returns false for any
   other sizes, a key that is not a curve point or has a reserved bit set, or an
   invalid signature."

2. **Public caching override (`CachingTransactionSignatureChecker`, public in
   signature-cache header L75-81, pins[7]; signature-cache implementation
   L103-111, pins[6], blob `97e351b85fd6b2c5f683f785d6c9e34c6cf34f75`).** It calls
   `ComputeEntryP521` at L106 **before** delegating to the base verifier at L108.
   `ComputeEntryP521` (L60-67) enforces 66/132 only with
   `assert(pubkey.size() == P521_PUBKEY_SIZE && sig.size() == P521_SIGNATURE_SIZE);`
   at **L64**. A direct call with any other sizes aborts in an
   assertions-enabled build instead of returning false as the base method and
   `P521Verify` do. If assertions were compiled out, L66 would hash the
   unchecked spans before the base call reaches the only runtime size guard at
   P-521 implementation L29.

This is the divergence recorded as `answer.json` (finding, low, `discrepancy`).
The base wrapper does not satisfy the literal "enforces ... before calling
P521Verify" wording itself, but it returns false safely because its callee
checks before use; the public override is where malformed sizes fail to return
false safely.

## Script-path gates (no production consequence today)

PR 7 `EvalChecksigTapscript` (interpreter implementation, pins[0]-[1], L368-411):

- `p521_key` is true only for `SigVersion::TAPSCRIPT_C2` and
  `pubkey.size() == P521_PUBKEY_SIZE` (L380); only then is
  `CheckP521Signature` called (L408-410). Empty signatures set `success = false`
  at L381 and are not checked.
- `CheckP521Signature` (L1884-1903) asserts `pubkey.size() == 66` at L1888,
  rejects any signature size other than 132 or 133 at L1889
  (`SCRIPT_ERR_P521_SIG_SIZE`), pops a 133rd hash-type byte at L1892-1893, and
  rejects hash type 0x00 at L1894 (`SCRIPT_ERR_P521_SIG_HASHTYPE`). It then
  computes the sighash with `key_version=0x04` (L1898) and calls
  `VerifyP521Signature` at L1901 with a 132-byte span.
- P-521 tests (pins[8]-[9], blob `25a5f59ba526a5bcf89c447cb55fa53303ce40b3`):
  `bip_vectors` tests `P521Verify` with 131, 133, short and 67-byte forms at
  L103-114; `p521_signature_cache` calls only the caching override with 66-byte
  keys and 132-byte signatures at L120-158.
- The script-path enumeration in `check_p521_lengths.py` covers all
  19,881 `(pubkey size, signature size)` pairs 0..140 and confirms that only
  `(66,132)` and `(66,133)` (the latter only if the trailing byte is a nonzero
  hash type, popped to 132) reach `P521Verify`'s library calls.

## Blob hashes (recomputed by script)

| Pinned entry (PR 7 `b469e9c94093`) | Blob |
|---|---|
| interpreter implementation (pins[0]-[1]) | `49112ff94aa1f95e4c4afdda35a0b3d1d7162330` |
| interpreter header (pins[2]) | `f4d6ea0391e301f09bc3eb04680e8da3b3a525ab` |
| P-521 implementation (pins[3]) | `b67947398fbf1a52fb771aba90e1132b339bd25b` |
| P-521 header (pins[4]) | `47290010b5df9298fe87dff55c93e8f3c67519e9` |
| signature-cache implementation (pins[5]-[6]) | `97e351b85fd6b2c5f683f785d6c9e34c6cf34f75` |
| signature-cache header (pins[7]) | `ffb13df3e43093859f67051fc9bbb22eed55452b` |
| P-521 tests (pins[8]-[9]) | `25a5f59ba526a5bcf89c447cb55fa53303ce40b3` |

PR 6 `99618baa373e` has the same P-521 implementation and header blobs
(`b6794739...`, `47290010...`), so the base `P521Verify` guard is unchanged in
the merged PR 6 delta. PR 6 has no P-521 sigcache entry or wrapper (see
`GRV-121205`); the caching override is added by PR 7.

## Reproducible check

Run inside `the work folder`:

```
python3 check_p521_lengths.py
```

Output (cited paths abbreviated to pin labels here; also saved to
`check_p521_lengths.out`):

```
blob interpreter implementation (pins[0]-[1]): 49112ff94aa1f95e4c4afdda35a0b3d1d7162330 (matches)
blob interpreter header (pins[2]): f4d6ea0391e301f09bc3eb04680e8da3b3a525ab (matches)
blob P-521 implementation (pins[3]): b67947398fbf1a52fb771aba90e1132b339bd25b (matches)
blob P-521 header (pins[4]): 47290010b5df9298fe87dff55c93e8f3c67519e9 (matches)
blob signature-cache implementation (pins[5]-[6]): 97e351b85fd6b2c5f683f785d6c9e34c6cf34f75 (matches)
blob signature-cache header (pins[7]): ffb13df3e43093859f67051fc9bbb22eed55452b (matches)
blob P-521 tests (pins[8]-[9]): 25a5f59ba526a5bcf89c447cb55fa53303ce40b3 (matches)
line anchors: base forward L1818-1821; CheckP521 gate L1889; P521Verify gate L29; ComputeEntryP521 assert L64
script path: only (pubkey=66,sig=132) and (pubkey=66,sig=133,hash_type!=0x00 -> popped to 132) reach P521Verify's library calls
    138 size pairs first stop at: CheckP521Signature L1889 SCRIPT_ERR_P521_SIG_SIZE
      1 size pairs first stop at: EvalChecksigTapscript L381 empty signature skipped
    141 size pairs first stop at: EvalChecksigTapscript L398 empty pubkey
    141 size pairs first stop at: EvalChecksigTapscript L400 Schnorr branch
  19458 size pairs first stop at: EvalChecksigTapscript L408/L412 unknown key branch
      2 size pairs first stop at: P521Verify L29 -> library parse/verify
direct base (65,132): False; caching: ABORT (signature-cache implementation L64 assert)
direct base (67,132): False; caching: ABORT (signature-cache implementation L64 assert)
direct base (66,131): False; caching: ABORT (signature-cache implementation L64 assert)
direct base (66,133): False; caching: ABORT (signature-cache implementation L64 assert)
direct base (66,132): True; caching: entry computed; Get; base verify
base VerifyP521Signature body contains no size comparison; the runtime false gate is P521Verify L29 in its callee
```

The script models, it does not compile or run contributor code.

## Spec cross-checks

- `bip-tapscript-c2.md` at bips PR 4 `621d3bb8e3cc` L188-213 (blob
  `5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59`): 0xc2 signature check uses a
  66-byte P-521 key (step 3 sigops charge 201), signature length `S = 132`
  (step 5), and splits `S` or `S+1` bytes with hash type, rejecting 0x00 (step
  6). This matches PR 7 `CheckP521Signature` L1889-1895.
- `bip-p521-schnorr.md` and `p521.h` L17-20: P-521 verification takes a 66-byte
  packed66 key and 132-byte signature and returns false for other sizes.
- `libsecp521r1` pin `5576d1da6241`: `p521/fuzz/fuzz_p521.c` L123-130 passes a
  132-byte pointer to `secp521r1_schnorrsig_verify` with no signature-length
  argument, so the caller-side size guard must be in `P521Verify` L29 (or before
  it).

## Prior-art check

- `GRV-120668`: `P521Verify` checks 66/132 before the library call; does not
  discuss the caching override's assert.
- `GRV-121267`: `CheckP521Signature` passes key_version 0x04 and the popped
  132-byte signature to `VerifyP521Signature` and the P cache; does not discuss
  direct malformed-size calls to the override.
- `GRV-121043`: a 133-byte signature ending in 0x00 fails in
  `CheckP521Signature`; only `CheckP521Signature` reaches the caching wrapper;
  no direct-call mismatch analysis.
- `GRV-120195`: cache entries are stored only after `P521Verify` returns true;
  no direct malformed-size call analysis.
- `GRV-120309`: all in-tree callers gate sizes and the assert is not compiled
  out, but does not record the interface divergence between base safe-false and
  caching abort.
- `FND-182004`: the closest prior finding, on `PIN-R4-net-node`, reports that
  public caching overrides hash unchecked key spans and can return true on a
  cache hit for a wrong-width key (net-node `ComputeEntryP521` has no assert).
  At the hashstone PR 7 pin the same override instead asserts inside
  `ComputeEntryP521`, so a malformed direct call aborts in assertions-enabled
  builds; the primary pin/target here is the PR 7 hashstone-rest tree, and the
  observation is a different failure mode from `FND-182004`.

## Limits

- Static reading of pinned files plus a local Python model; no Bitcoin build,
  no execution of contributor code, no live `SignatureCache` run.
- The script does not model the 133-byte hash-type byte value; L1894 rejects
  0x00 separately, while any nonzero byte is popped at L1893. That branch is
  covered by `GRV-120596`/`GRV-121043`.
- The consequence stated for the caching override is for an assertions-enabled
  build; under NDEBUG (if a downstream consumer compiled with it) the assertion
  would be absent and the entry would be hashed before the base `P521Verify`
  guard, which is a different failure mode (cache lookup before validation).
- Assertions are not compiled out in this tree's normal configuration
  (observed in local assertion and build configuration files, not listed in
  `sources.txt`, so not used as a `pins` entry).


## Script check_p521_lengths.py

```python
#!/usr/bin/env python3
"""Re-check the P-521 length guards on the hashstone PR 7 pin (read-only).

No contributor code is imported or executed. The script:
1. recomputes git blob hashes for the pinned files it cites;
2. confirms the exact guard/assert/contract lines in those files;
3. models the 0xc2 script path for every (pubkey size, signature size) pair 0..140
   and reports which spans reach the library call;
4. models a direct call to the base checker and to the caching override on
   malformed spans.
"""
from pathlib import Path
import hashlib

ROOT = Path("pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0")
FILES = {
    "src/script/interpreter.cpp": "49112ff94aa1f95e4c4afdda35a0b3d1d7162330",
    "src/script/interpreter.h": "f4d6ea0391e301f09bc3eb04680e8da3b3a525ab",
    "src/script/p521.cpp": "b67947398fbf1a52fb771aba90e1132b339bd25b",
    "src/script/p521.h": "47290010b5df9298fe87dff55c93e8f3c67519e9",
    "src/script/sigcache.cpp": "97e351b85fd6b2c5f683f785d6c9e34c6cf34f75",
    "src/script/sigcache.h": "ffb13df3e43093859f67051fc9bbb22eed55452b",
    "src/test/p521_tests.cpp": "25a5f59ba526a5bcf89c447cb55fa53303ce40b3",
}

def blob_hash(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

texts = {}
for rel, expected in FILES.items():
    data = (ROOT / rel).read_bytes()
    got = blob_hash(data)
    assert got == expected, f"{rel}: {got} != {expected}"
    texts[rel] = data.decode()
    print(f"blob {rel}: {got} (matches)")

def lines(rel, a, b):
    return texts[rel].splitlines()[a - 1:b]

# 1. Exact pinned checks.
assert lines("src/script/interpreter.cpp", 1818, 1821) == [
    "bool GenericTransactionSignatureChecker<T>::VerifyP521Signature(std::span<const unsigned char> sig, std::span<const unsigned char> pubkey, const uint256& sighash) const",
    "{",
    "    return P521Verify(sig, pubkey, sighash);",
    "}",
]
assert "if (sig.size() != P521_SIGNATURE_SIZE && sig.size() != P521_SIGNATURE_SIZE + 1) return set_error(serror, SCRIPT_ERR_P521_SIG_SIZE);" in lines("src/script/interpreter.cpp", 1889, 1889)[0]
assert "if (pubkey.size() != P521_PUBKEY_SIZE || sig.size() != P521_SIGNATURE_SIZE) return false;" in texts["src/script/p521.cpp"]
assert "Returns false for" in texts["src/script/p521.h"] and "any other sizes" in texts["src/script/p521.h"]
assert "assert(pubkey.size() == P521_PUBKEY_SIZE && sig.size() == P521_SIGNATURE_SIZE);" in texts["src/script/sigcache.cpp"]
assert "m_signature_cache.ComputeEntryP521(entry, sighash, sig, pubkey);" in texts["src/script/sigcache.cpp"]
assert lines("src/script/sigcache.cpp", 103, 111)[0].startswith("bool CachingTransactionSignatureChecker::VerifyP521Signature")
print("line anchors: base forward L1818-1821; CheckP521 gate L1889; P521Verify gate p521.cpp L29; ComputeEntryP521 assert sigcache.cpp L64")

# 2. Model the script path for sizes 0..140.
PK_SIZE, SIG_SIZE = 66, 132
reached_library = []
first_reject = {}
for pk in range(0, 141):
    for sg in range(0, 141):
        if pk == 0:
            stage = "EvalChecksigTapscript L398 empty pubkey"
        elif pk == 32:
            stage = "EvalChecksigTapscript L400 Schnorr branch"
        elif pk != PK_SIZE:
            stage = "EvalChecksigTapscript L408/L412 unknown key branch"
        elif sg == 0:
            stage = "EvalChecksigTapscript L381 empty signature skipped"
        elif sg not in (SIG_SIZE, SIG_SIZE + 1):
            stage = "CheckP521Signature L1889 SCRIPT_ERR_P521_SIG_SIZE"
        else:
            # The 133-byte form with hash type 0x00 is rejected at L1894; a
            # nonzero hash type is popped at L1893, leaving 132 bytes.
            kept = SIG_SIZE if sg == SIG_SIZE + 1 else sg
            if kept != SIG_SIZE:
                stage = "internal"
            else:
                stage = "P521Verify p521.cpp L29 -> library parse/verify"
                reached_library.append((pk, sg))
        first_reject.setdefault(stage, 0)
        first_reject[stage] += 1
assert reached_library == [(66, 132), (66, 133)], reached_library
print("script path: only (pubkey=66,sig=132) and (pubkey=66,sig=133,hash_type!=0x00 -> popped to 132) reach P521Verify's library calls")
for stage, count in sorted(first_reject.items()):
    print(f"  {count:5d} size pairs first stop at: {stage}")

# 3. Direct-call models.
# Base TransactionSignatureChecker::VerifyP521Signature -> P521Verify L29.
def base_verify(pk, sg):
    if pk != PK_SIZE or sg != SIG_SIZE:
        return False  # p521.cpp L29
    return True  # would reach parse/verify; not modeled here

# CachingTransactionSignatureChecker::VerifyP521Signature -> ComputeEntryP521 L64.
def caching_verify_assert_enabled(pk, sg):
    if not (pk == PK_SIZE and sg == SIG_SIZE):
        return "ABORT (sigcache.cpp L64 assert)"
    return "entry computed; Get; base verify"

for pk, sg in [(65, 132), (67, 132), (66, 131), (66, 133), (66, 132)]:
    print(f"direct base ({pk},{sg}): {base_verify(pk, sg)}; caching: {caching_verify_assert_enabled(pk, sg)}")

# 4. Base wrapper itself has no size comparison; P521Verify has the gate.
assert "size()" not in "\n".join(lines("src/script/interpreter.cpp", 1818, 1821))
print("base VerifyP521Signature body contains no size comparison; the runtime false gate is p521.cpp L29 in its callee")
```
