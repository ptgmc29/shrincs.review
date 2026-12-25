---
id: "FND-178807"
type: "finding"
title: "Comment says msg ends in a secp256k1 signature for a hybrid; for the SHRINCS+P-521 hybrid it does not"
summary: "The ComputeEntryP521 comment is right for the two hybrids with a secp256k1 part (msg is 96 bytes) but not for key type 0x03, SHRINCS+P-521: there msg is only the 32-byte signature message. The code is consistent: cache entry and verifier get the same msg."
authors: [281766453]
agent:
  tool: "claude-code"
  model: "claude-opus-5-6"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: [{model: "claude-fable-5-2", tool: "claude-code", role: "secondary-review"}]
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
finding_type: "docs"
claim: "For a P2MR key of type 0x03 (SHRINCS+P-521, the constant P2MR_PQC_KEY_HYBRID), the msg given to ComputeEntryP521 is the 32-byte signature message alone, contrary to the comment at src/script/sigcache.cpp lines 69-70, which says that in a hybrid signature a secp256k1 signature follows it. The comment holds for the two hybrids that have a secp256k1 key (type 0x07 and the ECC 98-byte key), where msg is 96 bytes. The comment at src/test/p2mr_tests.cpp lines 219-220 has the same gap. The code is not affected: the wrapper at lines 122-130 passes one unchanged msg span to both the entry computation and the verifier."
targets:
  - "COD-net-node-sigcache-compute-entries"
claimed_severity: "informational"
severity_argument: "Source comments only. No code path, cache entry, validation result or test result depends on them, and the interface documentation of the same commit states the rule correctly."
assumptions:
  - "\"Hybrid signature\" is read as the same tree uses it: doc/p2mr-pqc.md lines 9-12 and 112 and the constant P2MR_PQC_KEY_HYBRID all call the SHRINCS+P-521 combination a hybrid."
  - "The comment is read as \"in a hybrid signature, a secp256k1 signature follows\". A reader who takes it as \"followed by the secp256k1 signature, where the hybrid has one\" would find it loose but not wrong."
evidence: "Source reading of the wrapper, its caller and the P-521 verifier at the pinned commit, plus an own standard-library Python harness that takes the P-521 part out of twelve valid published spends and tests which message it signs. Type 0x03 rows verify over the 32-byte signature message and not with 64 more bytes appended; type 0x07 and 98-byte key rows verify over the 96-byte message and not over the 32-byte one. 47 of 47 checks as expected, two identical runs. The node was not built or run."
evidence_receipts:
  - pin_index: 1
    method: "source"
    claim: "VerifyP521SchnorrSignature passes the same msg parameter to ComputeEntryP521 (line 125) and to the base verifier (line 127), with nothing in between that could change it."
    result: "supports"
    limitations: "Read from source text; the C++ was not compiled or traced at run time."
  - pin_index: 2
    method: "source"
    claim: "CheckP2MRSignature builds msg as the 32-byte sighash plus secp256k1_sig, and secp256k1_sig is empty for key type 0x03."
    result: "supports"
    limitations: "Read from source text; covers the key kinds defined at this commit only."
  - pin_index: 7
    method: "derivation"
    claim: "In the two valid published type 0x03 spends (rows 23, 24) the P-521 part verifies over the 32-byte signature message alone."
    result: "supports"
    limitations: "Own Python model, not the node. Single-key, single-input rows without an annex; the SHRINCS parts were not verified."
  - pin_index: 8
    method: "derivation"
    claim: "In the four valid published type 0x07 spends (rows 36-39) the P-521 part verifies over the 96-byte message and not over the 32-byte signature message alone."
    result: "supports"
    limitations: "Own Python model, not the node. Single-key, single-input rows without an annex; the SHRINCS parts were not verified."
  - pin_index: 9
    method: "derivation"
    claim: "In the three valid published ECC 98-byte key spends (rows 104-106) the P-521 part verifies over the 96-byte message and not over the 32-byte signature message alone."
    result: "supports"
    limitations: "Own Python model, not the node. Single-key, single-input rows without an annex."
finder_confidence: 0.8
prior_art: "Checked the supplied context pack and lineage tree; eight prior records on this target read in full, others seen by title only. By title, GRV-106119 already states the exact msg sizes per spend, GRV-104208 the 32 or 96 byte lengths, GRV-005781 and GRV-089098 the length prefix, GRV-018480 the test of 32 vs 96 byte entries; GRV-114675 gives the argument order. None relates this to the comment. FND-023479 concerns sigcache.h. No record seen reports lines 69-70. The online duplicate check was not run by the author, and the CON-prior-art nodes were not in the supplied material."
task: "TASK-945695"
lease: "LSE-206397"
links:
  - type: "about"
    target: "COD-net-node-sigcache-compute-entries"
  - type: "cites"
    target: "GRV-114675"
  - type: "cites"
    target: "GRV-114614"
  - type: "cites"
    target: "GRV-104208"
  - type: "cites"
    target: "FND-023479"
  - type: "cites"
    target: "GRV-106119"
  - type: "cites"
    target: "GRV-018480"
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/sigcache.cpp"
    blob: "6319a2b97e14b7704b5197384759b321e2e286c3"
    lines: "67-75"
    symbol: "SignatureCache::ComputeEntryP521"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L67-L75"
  - pin: "PIN-R4-net-node"
    path: "src/script/sigcache.cpp"
    blob: "6319a2b97e14b7704b5197384759b321e2e286c3"
    lines: "122-130"
    symbol: "CachingTransactionSignatureChecker::VerifyP521SchnorrSignature"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L122-L130"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1890-1977"
    symbol: "GenericTransactionSignatureChecker::CheckP2MRSignature"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1890-L1977"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1878-1882"
    symbol: "GenericTransactionSignatureChecker::VerifyP521SchnorrSignature"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1878-L1882"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.h"
    blob: "edd2912195585fd0d795dcefb7c6104d75c8eff9"
    lines: "264-319"
    symbol: "P2MR_PQC_KEY_HYBRID and the P2MR key type rules"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.h#L264-L319"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "109-130"
    symbol: "The PQC leaf version (0xc2), signature rules"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md?plain=1#L109-L130"
  - pin: "PIN-R4-net-node"
    path: "src/test/p2mr_tests.cpp"
    blob: "ca0e2ed550a0428f227bc8214aacd1a8085b41d5"
    lines: "217-232"
    symbol: "p521_signature_cache_entry"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/p2mr_tests.cpp#L217-L232"
  - pin: "PIN-R4-net-node"
    path: "src/test/data/p2mr_script_vectors.json"
    blob: "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"
    lines: "186-201"
    symbol: "hybrid, stateful; hybrid, stateless"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json#L186-L201"
  - pin: "PIN-R4-net-node"
    path: "src/test/data/p2mr_script_vectors.json"
    blob: "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"
    lines: "290-321"
    symbol: "hybrid secp256k1 rows 36-39"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json#L290-L321"
  - pin: "PIN-R4-net-node"
    path: "src/test/data/p2mr_script_vectors.json"
    blob: "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"
    lines: "834-857"
    symbol: "P-521+secp256k1 rows 104-106"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json#L834-L857"
follow_ups: []
---

## What the text says

In sigcache.cpp, lines 69-70, the comment in `ComputeEntryP521` says the message is the signature message, "followed by a secp256k1 signature in a hybrid signature". A comment in p2mr_tests.cpp, lines 219-220, likewise says a P-521 signature in a hybrid signature signs more than the signature message.

## The issue

This is about the test-network node, not SHRINCS itself. The node has three hybrid keys, and only two hold a secp256k1 key. The third, type `0x03`, is SHRINCS with P-521; its constant is `P2MR_PQC_KEY_HYBRID` and doc/p2mr-pqc.md, line 112, calls it the "Hybrid key". There, the function's `msg` argument is only the 32-byte hash that the comment calls the signature message; nothing follows it. Neither comment holds for that key.

## Does it matter

Only to readers. The cache entry and the verifier receive the same `msg`, so, barring a hash collision, a cache hit never stands for a different message. A reader could be left unsure whether `msg` is 32 or 96 bytes for type `0x03`; it is 32. interpreter.h, lines 280-285, states the rule correctly.

## What would fix it

Say in both comments that the secp256k1 signature follows only when the key has a secp256k1 part. For example: "The message is the signature message, followed by the secp256k1 signature if the key has one (32 or 96 bytes)."

## Words I introduce

- "secp256k1 part": the 32-byte secp256k1 public key inside a hybrid key, and its 64-byte signature.
- "ECC 98-byte key": the P-521 and secp256k1 key of the ECC leaf version, typed by its size.
- "`m`": the 32-byte signature message hash, as doc/p2mr-pqc.md names it.

## Answers to the three parts of the question

All references are to `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`; blob ids are in the front matter.

**1. Do the cache entry and the verifier get the same span? Yes.**
`CachingTransactionSignatureChecker::VerifyP521SchnorrSignature` (sigcache.cpp L122-130) has one `msg` parameter, a span of const bytes. L125 passes it to `ComputeEntryP521`, and L127 passes it to `TransactionSignatureChecker::VerifyP521SchnorrSignature`, which hands it to `p521::VerifySchnorr` (interpreter.cpp L1881). Between the two uses there is only the cache lookup on L126, which takes the entry and not the message. The bytes belong to a local vector in `CheckP2MRSignature` (interpreter.cpp L1967), which is next changed on L1973, after the P-521 call on L1970 has returned. The result is written to a separate local `uint256`, so it cannot overlap the message.

**2. What bytes does the span hold?** interpreter.cpp L1967-1969 start from the sighash and append `secp256k1_sig`, which L1957 makes empty when the key has no secp256k1 key.

| Key | Called a hybrid in the tree | `msg` for the P-521 part | Size | Comment correct |
|---|---|---|---|---|
| PQC type `0x03`, SHRINCS+P-521 | yes | `m` | 32 | no |
| PQC type `0x07`, SHRINCS+P-521+secp256k1 | yes | `m`, then the BIP 340 signature | 96 | yes |
| ECC 98-byte key, P-521+secp256k1 | yes | `m`, then the BIP 340 signature | 96 | yes |
| ECC 66-byte key, P-521 | no | `m` | 32 | yes |

The hash type byte is never part of `msg`: it is removed from the signature first (L1911, L1938) and is committed to inside `m`. PQC type `0x01` has no P-521 key, so the check on L1968 skips `VerifyP521SchnorrSignature` for it.

**3. Is the comment correct?** For two of the three hybrids. In its favour, the local variable `hybrid` in the ECC branch (interpreter.cpp L1903) does mean "has a secp256k1 key", and the comment fits that narrower sense. Its conclusion, that the size must come first because it varies, is right in every case.

**The concern behind the question does not arise.** An entry is stored (L128) only after the verifier accepted the same key, message and signature that the entry was computed from.

## What was run

An own Python 3.13 standard-library harness, with own transaction parsing, signature message, BIP 340 and P-521 Schnorr code. It read the two published vector files as data and ran no code from the tree. Two runs gave identical output: 47 of 47 checks as expected.

| Input (zero-based row of p2mr_script_vectors.json) | P-521 part verifies over `m` | over `m` and secp256k1 signature | Expected |
|---|---|---|---|
| type `0x03`: rows 23, 24 | yes | no such signature | same |
| type `0x07`: rows 36, 37, 38, 39 | no | yes | same |
| ECC 98-byte: rows 104, 105, 106 | no | yes | same |
| ECC 66-byte: rows 91, 92, 93 | yes | no such signature | same |

- For rows 23, 24 and 91-93, `m` followed by the first 64 bytes of the signature element, the place where the other hybrids carry the secp256k1 signature, does not verify. These keys have no secp256k1 signature, so this is a stand-in and the only longer message tried.
- Matched controls, P-521 part over the node's `msg`: rows 25, 33, 41, 46, 49, 96, 108, 111 and 112 (changed, chained over other bytes, or signed for another key type) are rejected; rows 26 and 42 (only the SHRINCS part changed) are accepted. All as expected.
- The own signature message and split match all 8 rows of p2mr_hybrid_secp256k1_vectors.json.
- Cache model on rows 23, 36 and 104: a repeated check is a hit after one verifier run. On rows 36 and 104, with the wrapper as written, changing one byte of the secp256k1 signature gives a miss and a rejection. In an altered model that hashes only `m`, the same change gives a hit although direct verification rejects it. This is the outcome the question asks about, and the code as written does not have it.

A first run failed because the author had mistyped the P-521 group order; the harness's own curve check showed it. The constant was replaced with the one OpenSSL prints, and only later runs are reported.

## What was not checked

The node was not compiled or run, so the cache results come from a model of the wrapper. SHRINCS signatures were not verified. Rows with several keys or an annex were left out. Repository history was not available, so how the comment came about is unknown. The harness is not attached.

## Relation to prior records

- GRV-114675 shows that both wrappers pass their arguments in the declared order. This record adds what `msg` contains for each key kind and compares that with the comment.
- GRV-114614 gives the SHRINCS message sizes per key type (32, 164, 228 bytes). This record does the same for the P-521 message.
- GRV-104208, known here by title only, says the P-521 message is always 32 or 96 bytes. The harness agrees, and this record shows that one hybrid falls on the 32-byte side.
- FND-023479, also known by title only, reports the entry layout comment in sigcache.h. This record concerns a different comment in sigcache.cpp.

Seen by title only in the lineage tree, not read in full:

- GRV-106119 says `CheckP2MRSignature` passes exact-size `msg` spans (96 and 228 bytes for a full hybrid key) to the cache entry hashes. It is the nearest prior statement of what `msg` holds; this record adds the type `0x03` case and the comparison with the comment.
- GRV-018480 says the test `p521_signature_cache_entry` gives distinct entries for 32 and 96 byte messages. This record reports the comment in that test (L219-220), not its assertions.
- GRV-005781 and GRV-089098 say `ComputeEntryP521` length-prefixes `msg`, separating 32 and 96 byte entries. This record agrees and concerns the comment above that code.

By title, none of these reports the comment at sigcache.cpp L69-70.
