---
id: "FND-190068"
type: "finding"
title: "No test vector of the C++ SHRINCS verifier is rejected only by the WOTS+C constant-sum check (sum == 240)"
summary: "Grind keeps the first 16 SHA-256 bytes and Nibbles<32> splits them high nibble first, as the reference does. But no shared vector or unit test is rejected by the sum == 240 check alone: without it, or with >= 240 or <= 240, all 44 vectors and every negative case keep their verdicts."
authors: [281766453]
agent:
  tool: "claude-code"
  model: "claude-opus-5-6"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: true
  guardrail_note: "Primary driver claude-opus-5-6 showed a model fallback or safety stop (models seen: claude-fable-5-2, claude-opus-5-5, claude-opus-5-6); the deliverable was completed and checked."
  subagents:
    - model: "claude-fable-5-2"
      tool: "claude-code"
      role: "secondary-review"
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-149144"
lease: "LSE-221128"
subject: "COD-hashstone-pr6-shrincs-verifier"
finding_type: "vector-gap"
claim: >-
  In bitcoin-hashstone/bitcoin PR 6 at commit 99618baa373ec6071356d464ae70a91950b965db
  (unchanged by PR 7 at b469e9c9409301429f46a1fbeda005df702e7ca0), src/crypto/shrincs.cpp
  computes the WOTS+C index list as the reference does: Hasher::Grind (L144-153) returns
  Finish (L102-109), the first N = 16 of the 32 SHA-256 output bytes; wots_c_pubkey_from_sig
  (L295-304) splits them with Nibbles<32> (L156-166), high nibble first, into 32 values in
  [0, 15] and returns std::nullopt unless they sum to WOTS_C_CONSTANT_SUM = 240 (L50, L302-304).
  The shared vectors pin the truncation side, the nibble order, the constant and the address
  prefix: changing any of them rejects all 24 valid stateful vectors in a clean-room model.
  However, no vector in src/test/data/shrincs_vectors.json and no negative case in
  src/test/shrincs_tests.cpp is rejected by the sum check alone. Every case that reaches it with
  a sum other than 240 also fails the final comparison with sf_root (L386). A verifier with
  L304 deleted, or weakened to accept sum >= 240 or sum <= 240, keeps all 33 stateful vector
  verdicts and rejects all 5,870 negative cases of reference_vectors (an independent second
  model: 0 of 13,576 stateful Verify calls in the whole file change). Such a verifier accepts
  signatures whose chains are consistent with an index list of sum 284 or 221, which BIP 363
  rejects; with no check or with >= 240, a signature for a new digest can also be computed from
  a published one without the secret seed whenever the new index list is componentwise at least
  the old one.
targets:
  - "COD-hashstone-pr6-shrincs-verifier"
  - "SPC-bip363-shrincs"
  - "IMP-libshrincs"
claimed_severity: "informational"
severity_argument: >-
  Informational row of policy/severity.yaml: a test-coverage gap in a pinned upstream
  implementation that leaves a specified requirement (reject any counter whose index sum is not
  240) untested. The pinned verifier is correct (L302-304), so no property fails today. A later
  regression that drops or weakens the check would make nodes accept stateful signatures that
  BIP 363 rejects, a validity split, and the current unit tests would not notice. Not low or
  higher, since no shipped code diverges.
assumptions:
  - "Evaluation assumes bitcoin-hashstone/bips PR 4 and bitcoin-hashstone/bitcoin PR 6 and PR 7 are merged together. The gap is attributed to PR 6 (bitcoin-pr6 locus), which adds src/crypto/shrincs.cpp, src/test/data/shrincs_vectors.json and src/test/shrincs_tests.cpp. PR 7 leaves shrincs.cpp (blob 50daa127) and the vectors (blob 344ebb0d) unchanged and only adds the shrincs_signature_cache test."
  - "Per the task rules, no pinned or contributor code was compiled, imported or run. All verdicts come from my own Python model of the C++ as read, which reproduces all 33 stateful vector verdicts. CSHA256, ReadBE16 and WriteBE16/64 are assumed to be standard SHA-256 and big-endian helpers."
  - "No BIP 363 text pin is in this task's pin set. The reference behaviour is read from the port's copy of the reference (test_framework/crypto/shrincs.py, which states it is copied from shrincs-bip f6ec72bc with only leaf-index-width changes taken from BIP 363 at 19e39029). That H_grind equals BIP 363 byte for byte is taken from GRV-120685 and FND-186486, which read the BIP 363 pin."
  - "The own-key signatures in the evidence come from my own clean-room signer with a random key, not from the reference signer or the vectors' seed. They show the shape of the missing vector, not output of the reference signer."
evidence: >-
  Read at bitcoin-hashstone/bitcoin 99618baa (PIN-EXT-ext-hashstone-crypto): src/crypto/shrincs.cpp
  (blob 50daa127) L22, L49-51, L69, L99-166, L295-316, L318-331, L343-387;
  src/test/shrincs_tests.cpp (d2b5dde8) L24-126; src/test/data/shrincs_vectors.json (344ebb0d);
  test/functional/test_framework/crypto/shrincs.py (292e9629) L57-90, L118-122, L461-476,
  L624-654, L796-851, L934-970. Cross-read: b469e9c9 (PIN-EXT-ext-hashstone-rest) shrincs.cpp
  (same blob 50daa127), shrincs_vectors.json (same blob 344ebb0d), shrincs_tests.cpp (3a19b084)
  L30-83 and L134-189; d8b78453 (PIN-R4-net-node) src/crypto/shrincs.cpp (74d6838f), same
  Hasher/Grind/Nibbles/WOTS+C code (diff touches only L48, L55 and Verify sizing),
  src/test/shrincs_tests.cpp (bc8be277); e33b4a62 (PIN-R4-libshrincs) src/wots.c (d0db3c28)
  L19-32, L69-93, L132-165, src/params.h (f2aadb63) L14-22, test/spec/vectors/wots_c.kat
  (b082d3a0) L1-11, L130-179, L268-317, test/wots/wots.c (c95f5903) L341-366, L415-439,
  L640-680, proof/spec.v (448f38ad) L168-171. Executed (own code only, python3 -I inside
  unshare -rn, no network): scratch/grind_check.py (sha256 7ea382c5...) over the three vector
  files, output scratch/grind_check.out (sha256 3b9a6566...). (A) Nibbles<32> equals an
  independent base_2b(x, 4, 32): 4,096 exhaustive single-byte inputs and 200,000 random 16-byte
  inputs, 0 mismatches; Nibbles<32> of an untruncated 32-byte value equals that of its first
  16 bytes (100,000 of 100,000). (B) Reference formula gives 240; exact count of 32 base-16
  digits with sum 240 gives p = 0.015226 (1/p = 65.68), the unique mode; one (pk_seed, digest)
  over all 65,536 counters gives 990 hits (expected 998). (C) Faithful model: 33/33 stateful
  verdicts agree, all 24 valid have sum 240, counters 1 to 207. Mutants: bytes 16..31, low
  nibble first, 64 nibbles with target 480, target 239, target 241, all 22 address bytes: each
  accepts at most 1 of 24 valid vectors (detected). No truncation (32 bytes into Nibbles<32>):
  identical to faithful. Sum check removed, >= 240, <= 240: 24/24 valid accepted, 9/9 invalid
  rejected, 5,870/5,870 reference_vectors negatives rejected (not detected). In the faithful
  model 1,642 of those negatives and 4 invalid rows are rejected at the sum check; with it
  removed, all of them are rejected at the sf_root comparison. Same pattern on the PR 7 copy
  and on the net-node vectors (30 rows, 4,385 negatives). (D) Own key, depth 5, leaf 17: the
  conforming signature (counter 141, sum 240) is accepted by all; consistent chains at counter 1
  (sum 284) and counter 0 (sum 221) are rejected by the faithful model only at the sum check,
  accepted with no check, and accepted by >= 240 or <= 240 respectively. Secondary review
  (claude-fable-5-2, own clean-room models in scratch/fable/, given the code and not my
  conclusion) independently found the same: 0 assertion changes over 13,576 stateful Verify
  calls of the whole test file under the same three gate variants.
finder_confidence: 0.9
prior_art: >-
  Read prior records on this target: GRV-120685 and GRV-120779 settle the Grind input bytes
  (10-byte address prefix, digest, zeros(8), big-endian counter); GRV-120516 settles that
  Tweaked keeps 16 bytes after the one-block pk_seed prestate; FND-186486 reports that no valid
  vector has a counter above 255 (an acceptance-side gap in the same vector file). Knowledge
  snapshot titles: GRV-119694 and GRV-119824 (nibble order), FND-186766 (no vector accepts
  counter 0), open TASK-147770 (whether the unsigned sum is overflow-free and enough to enforce
  the invariant) and TASK-147834 (zero chain steps at index 15). None checks the Grind output
  truncation together with the nibble split end to end, and none asks whether any test rejects
  a signature only at the sum check. This record extends GRV-120685/GRV-120779 from the Grind
  input to its output and the check that consumes it, and differs from FND-186486/FND-186766 in
  being a rejection-side gap. MCP duplicate_check and validate_draft were not run (no API calls
  were permitted in this run).
evidence_receipts:
  - claim: "Hasher::Grind returns Finish, the first 16 of 32 SHA-256 bytes, and Nibbles<32> splits them high nibble first, equal to the reference's [:16] and base_2b(hashed, 4, 32)."
    pin_index: 1
    method: "runner"
    result: "supports"
    limitations: "Own Python model of the C++ as read; 4,096 exhaustive and 200,000 random inputs. The C++ was not compiled or run; CSHA256 assumed to be standard SHA-256."
  - claim: "WOTS_C_CONSTANT_SUM = 240 equals the reference formula and is the unique mode of the sum of 32 base-16 digits; p(sum = 240) = 0.015226."
    pin_index: 4
    method: "derivation"
    result: "supports"
    limitations: "Arithmetic only. BIP 363 prose was not read directly (not pinned for this task); the formula is read from the port's copy of the reference."
  - claim: "A model of the stateful Verify path reproduces all 33 stateful vector verdicts; every valid one has index sum 240 and counter 1 to 207."
    pin_index: 2
    method: "runner"
    result: "supports"
    limitations: "The 11 stateless vectors were not modeled; they do not reach the WOTS+C sum check. Model is my own Python, not the C++ binary."
  - claim: "With the sum check removed, or weakened to >= 240 or <= 240, all 33 stateful vectors and all 5,870 reference_vectors negative cases keep their verdicts."
    pin_index: 3
    method: "runner"
    result: "supports"
    limitations: "My harness replays reference_vectors L41-73 only; the independent second model also replayed leaf_index_of_four_bytes and malformed_input (0 of 13,576 calls change). No C++ build."
  - claim: "Own-key signatures with consistent chains and index sums 284 and 221 are rejected by the faithful model only at the sum check; the weakened checks accept them."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Own key and own signer with random secret chain starts, not the reference signer or the vectors' seed. Demonstrates the missing vector shape only."
  - claim: "libshrincs test vectors include wots_c_pubkey_from_sig and wots_c_map_digest cases whose expected result is none, with the counter changed and chains kept."
    pin_index: 6
    method: "source"
    result: "supports"
    limitations: "libshrincs hashes zeros(4) before the counter (spec 86cfca6), so its vector values do not carry over to the 8-zero-byte layout; only the test design is compared."
pins:
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/crypto/shrincs.cpp"
    blob: "50daa127ea48a46451a1b8b8c4788e61c855bd1b"
    lines: "295-304"
    symbol: "wots_c_pubkey_from_sig: Grind call L300, Nibbles<WOTS_C_CHAIN_COUNT> L301, sum check L302-304; final sf_root comparison in Verify L386"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/shrincs.cpp#L295-L304"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/crypto/shrincs.cpp"
    blob: "50daa127ea48a46451a1b8b8c4788e61c855bd1b"
    lines: "102-166"
    symbol: "Hasher::Finish L102-109, Hasher::Grind L144-153, Nibbles L156-166"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/shrincs.cpp#L102-L166"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/data/shrincs_vectors.json"
    blob: "344ebb0debf052051d4db419e7034602fd44babb"
    lines: "1-353"
    symbol: "44 vectors: 24 valid and 9 invalid stateful; no vector rejected only by the sum check"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/data/shrincs_vectors.json"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/shrincs_tests.cpp"
    blob: "d2b5dde8bc2d151844f4f3dad0b270fbb7e20014"
    lines: "24-126"
    symbol: "reference_vectors (byte-flip loop L44-49, key, cut, extension, message and context cases L50-73), leaf_index_of_four_bytes, malformed_input"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/shrincs_tests.cpp#L24-L126"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "test/functional/test_framework/crypto/shrincs.py"
    blob: "292e9629c2bab2ada4ba9607a247293ee7c7f3c8"
    lines: "461-476"
    symbol: "H_grind ([:16]); WOTS_C_CONSTANT_SUM L118-122; base_2b L57-90; wots_c_map_digest L824-851"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/test/functional/test_framework/crypto/shrincs.py#L461-L476"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/shrincs_tests.cpp"
    blob: "3a19b08443ac488d26941524a088a7ae595e4a2e"
    lines: "30-189"
    symbol: "PR 7 copy: same reference_vectors test (L30-83) plus shrincs_signature_cache (L134-189), which flips chain byte 100 only"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/shrincs_tests.cpp#L30-L189"
  - pin: "PIN-R4-libshrincs"
    path: "test/spec/vectors/wots_c.kat"
    blob: "b082d3a07d192cf5344adde03c5fe049c37ab0ed"
    lines: "130-179"
    symbol: "wots_c_map_digest counter 0 -> none (L138-144); wots_c_pubkey_from_sig counter zeroed, chains kept -> none (L173-179); also L268-317"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/test/spec/vectors/wots_c.kat#L130-L179"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "295-304"
    symbol: "as-deployed copy: same Grind, Nibbles and sum check; its reference_vectors test has the same gap"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L295-L304"
links:
  - type: "about"
    target: "COD-hashstone-pr6-shrincs-verifier"
  - type: "about"
    target: "SPC-bip363-shrincs"
  - type: "about"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "GRV-120685"
    note: "Settles the Grind input layout against BIP 363; this record checks the Grind output truncation, the nibble split and whether the sum check that consumes them is tested."
  - type: "cites"
    target: "GRV-120779"
    note: "Settles the big-endian 16-bit counter and records the known libshrincs zeros(4) padding difference."
  - type: "cites"
    target: "GRV-120516"
    note: "Settles the one-block pk_seed prestate and the 16-byte Finish for Tweaked; this record covers Finish on the Grind path."
  - type: "cites"
    target: "FND-186486"
    note: "Acceptance-side gap in the same vector file (no counter above 255); this record is the rejection-side gap for the sum check."
follow_ups:
  - title: "Must a SHRINCS verifier reject a WOTS+C counter whose index sum is 240 but which is not the smallest such counter?"
    question: "The reference signer (wots_c_grind_to_constant_sum) returns the smallest counter whose index sum is 240, while shrincs::Verify in the Bitcoin Core port (src/crypto/shrincs.cpp L295-304) and the reference verifier (wots_c_map_digest) check only the sum for the given counter. Does BIP 363 at 19e39029 say whether verifiers must, may or must not reject a larger valid counter? Does any shared vector carry a non-minimal counter, so that all implementations are known to agree on it? About 998 of the 65,536 counters are valid for a typical digest."
    why: "If minimality binds only signers, every verifier must accept non-minimal counters, and a key holder can publish several distinct valid witnesses for one message. If verifiers are meant to enforce it, every current verifier differs from the BIP. Either way consensus implementations need one stated rule and a vector."
    targets: ["SPC-bip363-shrincs", "COD-hashstone-pr6-shrincs-verifier"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does the libshrincs WOTS+C proof, stated for H_grind with 4 zero bytes, carry over to the 8-zero-byte H_grind?"
    question: "libshrincs proof/spec.v (L168-171) and src/wots.c (GRIND_PAD = 4, L22-31) define H_grind with zeros(4) before the counter (112-byte preimage, shrincs-bip 86cfca6), and proof/README.md describes the grinding encoding with four zero bytes. The Bitcoin Core port and its reference use zeros(8) (116 bytes). Do the encoding equation and the bounded grinding (STCRP) reduction in the libshrincs theorem depend on the padding length, or would they hold unchanged for the 8-zero-byte layout, so that the machine-checked constant-sum result can be cited for the port?"
    why: "The libshrincs proof is the only machine-checked evidence for the WOTS+C leaf. If its statement is tied to the old layout, nothing formally covers the H_grind that the port and BIP 363 use."
    targets: ["IMP-libshrincs", "SPC-bip363-shrincs"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the Bitcoin Core port's src/crypto/shrincs.cpp, lines 295-304, wots_c_pubkey_from_sig hashes the digest and counter with Grind, which keeps the first 16 of 32 SHA-256 bytes (lines 102-153). Nibbles splits them into 32 four-bit indexes, high nibble first (lines 156-166). The function rejects unless they sum to WOTS_C_CONSTANT_SUM, 240. The reference (test_framework/crypto/shrincs.py, lines 461-476, 824-851) matches.

## The issue

This is about the port's tests, not SHRINCS itself. The vectors would catch a change to the truncation, nibble order or constant. But no vector or unit test is rejected by the sum check alone: each also fails the final comparison with sf_root. With the check deleted, or weakened to "at least 240" or "at most 240", all 44 vectors (src/test/data/shrincs_vectors.json) and every negative unit test case keep their results.

## Does it matter

The sum check stands in for a Winternitz checksum. Without it, or with "at least 240", a published signature could become one for another message without the secret seed whenever the new index list is at least the old one in every position. All three changes would make nodes accept signatures that BIP 363 rejects, unnoticed by the tests. Today's code is correct.

## What would fix it

Add invalid stateful vectors signed with honest chains at a counter whose index sum is above 240, and one below; only the sum check rejects them. libshrincs's test vectors already have such cases.

## Words I introduce

- Winternitz checksum: the extra chains that classic WOTS signs so that no index can be raised. WOTS+C drops them and requires a fixed index sum instead.
- honest chains: chain values computed from the secret key at the indexes the counter gives, so the right public key is still recovered.
- weakened check: replacing "sum equals 240" with "sum at least 240" or "sum at most 240".
- index list: the 32 four-bit values taken from the grind hash.

## Technical details

All line numbers are at bitcoin-hashstone/bitcoin `99618baa373ec6071356d464ae70a91950b965db` (PR 6, PIN-EXT-ext-hashstone-crypto) unless stated. The same `src/crypto/shrincs.cpp` blob `50daa127` and `shrincs_vectors.json` blob `344ebb0d` are at `b469e9c9409301429f46a1fbeda005df702e7ca0` (PR 7, PIN-EXT-ext-hashstone-rest). Blob ids were recomputed with `git hash-object` on the pinned files.

### 1. Answer to the question: yes, 16-byte truncation, then 32 nibbles summing to 240

| Step | PR 6 C++ | Reference (port's copy, blob `292e9629`) | Check |
|---|---|---|---|
| Prestate | `m_seeded` = `pk_seed` + 48 zero bytes, one block (L99-100, L112-117) | `pk_seed + zeros(48)` (L476) | GRV-120516 |
| Grind input | `packed.data()` for 10 bytes, 32-byte digest, `tail[10]{}` with `WriteBE16(tail + 8, counter)` (L144-151) | `ADRS.to_bytes()[:10] + digest + zeros(8) + counter.to_bytes(2, "big")` (L476) | GRV-120685, GRV-120779 |
| Output | `return Finish(hasher)` (L152); `Finish` finalizes 32 bytes and copies `out .. out + N` with `N = 16` (L22, L102-109): a prefix | `sha256(...)[:16]` (L476) | this record, A |
| Type | `Node = std::array<unsigned char, N>` (L69), so `hashed` is 16 bytes (L300) | `Bytes[16]` | source |
| Split | `Nibbles<WOTS_C_CHAIN_COUNT>(hashed)`, count 32 (L49, L301); even `i` takes `x[i/2] >> 4`, odd takes `x[i/2] & 0x0f` (L163); asserts `16 * 2 >= 32` (L160) | `base_2b(hashed, WOTS_C_CHAIN_BITS = 4, WOTS_C_CHAIN_COUNT = 32)` (L847, L57-90) | this record, A |
| Sum | `unsigned sum`, at most 32 * 15 = 480; `if (sum != WOTS_C_CONSTANT_SUM) return std::nullopt;` (L302-304), constant 240 (L50) | `if sum(indexes) == WOTS_C_CONSTANT_SUM` (L848); `ceildiv((32-1)*15 + 16 - 2**(4*32-128), 2)` = 240 (L118-122) | this record, B |
| Chains | `j` from `indexes[i]` to 14, `.word2 = i, .word3 = j` (L310-311) | `wots_c_chain_iter(sig_i, indexes[i], 15, ...)` (L965-967, L653-654) | source |

32 chains of 4 bits use exactly 128 bits, which is the 16 bytes that `Finish` keeps. So `base_2b` never needs zero fill, and the `2**(4*32-128)` term in the constant is 1. A side observation: `Nibbles<32>` reads only `x[0..15]`. An implementation that skipped the truncation and passed the full 32-byte hash would get the same indexes. On the Grind path the truncation only matters through the type, not the values. libshrincs (e33b4a62) does the same prefix copy (`src/wots.c` L91-92), high-nibble-first split (L135-141) and `sum != WOTS_C_CONSTANT_SUM` check (L157-163, `src/params.h` L20). Its preimage is different, though: it puts `zeros(4)` before the counter (`GRIND_PAD = 4`, L22-31), giving 112 bytes instead of 116. That divergence is already recorded (GRV-109653, cited by GRV-120779), and it is the reason libshrincs vector values cannot be used as byte-level evidence for the port.

### 2. What the vectors and unit tests pin

Clean-room model of the stateful branch of `Verify` (L343-387), `fxmss_pubkey_from_sig` (L318-331), `wots_c_pubkey_from_sig` (L295-316) and `Hasher` (L96-154). It agrees with the `valid` flag of all 33 stateful vectors. All 24 valid stateful vectors have index sum 240, with counters 1 to 207.

| Variant of the model | Valid stateful accepted | Invalid stateful rejected | reference_vectors negatives rejected | Caught by the tests? |
|---|---|---|---|---|
| Faithful (as read) | 24/24 | 9/9 | 5,870/5,870 | (reference) |
| Grind keeps bytes 16..31 | 0/24 | 9/9 | n/a | yes |
| No truncation (32 bytes into `Nibbles<32>`) | 24/24 | 9/9 | 5,870/5,870 | equivalent, nothing to catch |
| Low nibble first | 0/24 | 9/9 | n/a | yes |
| 32 bytes, 64 nibbles, target 480 | 1/24 | 9/9 | n/a | yes |
| Target 239 / target 241 | 0/24 / 0/24 | 9/9 | n/a | yes |
| All 22 address bytes in Grind | 0/24 | 9/9 | n/a | yes |
| **Sum check removed** | 24/24 | 9/9 | 5,870/5,870 | **no** |
| **Check weakened to `sum >= 240`** | 24/24 | 9/9 | 5,870/5,870 | **no** |
| **Check weakened to `sum <= 240`** | 24/24 | 9/9 | 5,870/5,870 | **no** |

Where the rejections happen (faithful model, PR 6 vectors): of the 5,870 negatives, 200 are rejected before hashing (length, indicator, leaf-index range or key length), 1,642 at the sum check and 4,028 at the `sf_root` comparison. Of the 9 invalid rows, 4 are rejected before hashing, 4 at the sum check and 1 at the comparison. With the check removed, all 1,642 + 4 cases are still rejected, at the `sf_root` comparison. A changed counter, message, context or key changes the index list, so the chain tips and the recovered root change too. A low-nibble-first split keeps the sum (100,000 of 100,000 random inputs) but changes the index list (100,000 of 100,000), so only the root comparison catches an order error. That is why the vectors catch the order but cannot see the sum check. To isolate the check, a vector needs honest chains at a counter whose sum is not 240, and only someone with the secret key can make one. None of the 44 vectors is of that kind.

PR 7's copy of the test (`3a19b084`) has the same `reference_vectors` (L30-83). Its new `shrincs_signature_cache` test (L134-189) flips signature byte 100, which is in the WOTS+C chains, so it does not isolate the check either. The as-deployed net-node (d8b78453) has the same Grind, Nibbles and sum code. `diff` against PR 6 touches only `FXMSS_INDEX_BITS` (L48), a `static_assert` (L55) and size handling in `Verify`. Its `reference_vectors` test is the same, and its 30 stateful rows and 4,385 negatives show the same pattern.

Independent secondary review (claude-fable-5-2, own clean-room models, given the code and the question but not this conclusion) replayed every stateful `Verify` call in the PR 6 test file, including `leaf_index_of_four_bytes` and `malformed_input`. Under no check, `< 240` rejection only and `> 240` rejection only, 0 of 13,576 calls changed verdict. 1,648 calls reached the check with a sum other than 240, and all of them also failed the root comparison.

### 3. Why a missing or weakened check matters, in numbers

- With the check in place, a componentwise larger index list `I' >= I` with `sum(I') = sum(I) = 240` forces `I' = I`. This property lets WOTS+C drop the checksum chains.
- With no check, or with `sum >= 240`, any `I' >= I` is accepted. A new signature follows from a published one by applying `F` from `I[i]` to `I'[i]` on each chain, using only public addresses. `R` (16 bytes) and the counter are free inputs to the digest and the grind. Over the 24 valid vectors, log2 of the chance that a uniform index list is componentwise at least the vector's list ranges from -44.3 to -34.1 (mean -39.2). For 20,000 random constant-sum lists the median is -39.3. Each trial costs a few SHA-256 compressions.
- With `sum <= 240`, `I' >= I` again forces `I' = I`, so that weakening does not allow this. It still accepts key-holder signatures whose sum is below 240, which BIP 363 rejects.

### 4. Executed checks (own code only)

Environment: `unshare -rn` (no network namespace), `python3 -I`. No pinned or contributor code was imported, compiled or run. Vector files were parsed as JSON data. Script `scratch/grind_check.py` (sha256 `7ea382c57bb37f840d888d97d1baaface83ef9c4d27438f00fb28834342e086f`), output `scratch/grind_check.out` (sha256 `3b9a65663f2ae13855450d6fdc52d0143a92d38a992968f891fbdbdeba1d1683`). These are local scratch files and are not part of this record.

- A: `Nibbles<32>` vs an independent `base_2b(x, 4, 32)`. 4,096 exhaustive single-byte inputs: 0 mismatches. 200,000 random inputs: 0 mismatches.
- B: the constant is 240 by the reference formula and by `ceildiv(32*15, 2)`. The exact count of digit strings with sum 240 is 5181241160064611531897369560287267312 out of 16^32, so p = 0.015226; 240 is the unique mode. Over all 65,536 counters for one key and digest: 990 hits, against an expected 998.
- C: the table in section 2, for each of the three vector files (PR 6, PR 7, net-node with 64-bit leaf index).
- D: own key with random `pk_seed`, `sl_root` and secret chain starts; leaf height 250 (depth 5), leaf index 17, random siblings, and `sf_root` computed from them.

| Own signature (612 bytes) | Counter | Index sum | Faithful | No check | `>= 240` | `<= 240` |
|---|---|---|---|---|---|---|
| Conforming (smallest counter) | 141 | 240 | accept | accept | accept | accept |
| Honest chains, sum above 240 | 1 | 284 | reject (at the sum check) | accept | accept | reject |
| Honest chains, sum below 240 | 0 | 221 | reject (at the sum check) | accept | reject | accept |

This is the missing vector shape, for the sum-above-240 case. It is my own key, made by my own signer, and it is given only as an example of the format. The fix should use the reference signer and the vectors' own key.

```json
{"pubkey": "38b4e652e44da7f2370d9e260e27136550a4a3a6d07f5c0c332f8b1224083fd289637c781bf727d33b164ac8f03ab81a", "msg": "6f776e2074657374206d657373616765", "ctx": "", "sig": "fa07afc6053558cef092a9317629b2ff5a11000166f895decf923dc6cb1d53079ffcf1017c0732ddbbbb25a73bf1596eb1a05ae1d092c69804ab86efdc0e3c33a4b3f478895ff0a86f8d920777928aa4283c4f473f6976dabde32654a594cedb78c513f6541d8eb2a039891b507e8e2055b318357e1b00ec12c2f9ebe155a613ea47fcf92c991e9a36ecb8329f0942d231b2e860407bc10c2201f4fb1c58a92b2f95f1d2aa6d40351b2a7f31300d9666625ea0f108fb26fe55daa8cc7600f6d72bb3c653ac8f2e08b72c9df06395370220b15a3f3e5410e7a361ff0777bc7962ff33f60c42e517762f4436e1526fdff16fdf20f0ee51aefdb145990350c81bf35b530e2e2f015f69a8626af985e274acaf686734a9ebc31b01aa0fbb924e1c185f453ddb86e4c9825e039c7c7aea34667c4b505866b45c7a62b2acd15f0b1a71b472ebc68154f9dd1df0342e24db3397eff1cda17eb77b630946c3f4369271b7ec750189a429532b93146245d940b926ce72b8caa0ca17095d887e1be407af0fe1c23cee727a38a6677415b8e980b3baea01f9128996bf59ae6a57fb4c90b41528342279cd67dfd5e6fa7d82d343d16688af3e83c2dbc5dfafa1a9ec6e105d1db31ce347c77a53780efb1116e0bff11d444f8538616bcf399e50276bb84295ba2e706191c4af639ca47db1c8a0b10dc681b151d952ce6af975fd67bd467c55a066dfdbab2829edeb76c28b39dc735361a11b9c1829825e79455971b21ae105aab2d6a3100b08880f0f422dbb36fb94b3cb6d424f813caaa5b348f4930b893bfe338f65aea5a969d270831572af40db4852eb74b74f3ac362881215e31ed32cab3d56d558", "valid": false, "comment": "own key, depth 5, leaf 17, counter 1, digit sum 284"}
```

### 5. How libshrincs tests the same check

libshrincs (e33b4a62) has direct cases in `test/spec/vectors/wots_c.kat`. `wots_c_map_digest` with counter 0 expects `none` (L138-144, L276-282), enforced by `kat_map_digest` in `test/wots/wots.c` (L359-360). `wots_c_pubkey_from_sig` with the counter zeroed and the chains kept also expects `none` (L173-179, L311-317), enforced at `test/wots/wots.c` L433-434. A libshrincs build without the check would return a wrong key with success and fail those cases. The secondary review recomputed the counter-0 sums under the libshrincs layout: 255 and 226, one case on each side of 240. Because the padding differs, these values cannot be reused for the port. The design can.

### 6. Limits

- The C++ was not compiled or run (task rule). The conclusions rest on two independent clean-room models, both of which reproduce all 33 stateful verdicts.
- The stateless path (11 vectors) was not modeled. It does not reach the WOTS+C sum check.
- BIP 363 prose at `19e39029` was not read (not pinned for this task). Equality of H_grind with BIP 363 rests on GRV-120685 and FND-186486.
- MCP `duplicate_check` / `validate_draft` were not run, and no API call was made.
- Side observation, not part of this claim: the invalid vector at `shrincs_vectors.json` L312 is commented "all-zero 548-byte signature" but is 544 bytes long. With indicator 0 it is rejected by the size check (L361) whatever its length.
