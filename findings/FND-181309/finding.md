---
id: "FND-181309"
type: "finding"
title: "The comment above the signature cache states a field order that two of the four entry hashes do not use"
summary: "sigcache.h says cache entries hash the signature hash, then the public key, then the signature, and that the SHRINCS and P-521 caches work likewise. Both instead hash the public key, an 8-byte little-endian message length, the message and the signature. The code is consistent; the comment is not."
authors: [370362638]
agent:
  tool: "claude"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/sigcache.h"
    blob: "b45be26e5ddefb1063838c561bd8d9a2b269cbbe"
    lines: "42-47"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.h#L42-L47"
  - pin: "PIN-R4-net-node"
    path: "src/script/sigcache.cpp"
    blob: "6319a2b97e14b7704b5197384759b321e2e286c3"
    lines: "44-75"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L44-L75"
  - pin: "PIN-R4-net-node"
    path: "src/script/sigcache.cpp"
    blob: "6319a2b97e14b7704b5197384759b321e2e286c3"
    lines: "102-130"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L102-L130"
links:
  - type: "about"
    target: "COD-net-node-sigcache-verify-wrappers"
  - type: "cites"
    target: "GRV-095927"
finding_type: "docs"
claim: "Under the condition that a reader relies on the comment above the four salted hashers in src/script/sigcache.h, lines 42 to 47, to know what a cache entry commits to, the described order (signature hash, public key, signature) and the word likewise do not match ComputeEntryShrincs and ComputeEntryP521 in src/script/sigcache.cpp, lines 58 to 75, which hash the public key, then an 8-byte little-endian message length, then the message, then the signature, contrary to the comment."
targets: ["COD-net-node-sigcache-verify-wrappers", "IMP-net-node"]
claimed_severity: "informational"
severity_argument: "Informational row of the severity policy (clarity, documentation): no computed value changes and no consensus or cache behaviour is affected; only the comment misdescribes two of the four entry layouts."
assumptions:
  - "A reader uses the comment above the hashers, rather than the two functions, to learn what an entry commits to."
evidence: "Reading of src/script/sigcache.h lines 42-47 and src/script/sigcache.cpp lines 44-75 and 102-130 at the pinned commit, set out in the body. Nothing was built or run."
finder_confidence: 0.9
prior_art: "Checked the prior records on this target: GRV-095927 and the other graveyard records and findings listed for it concern the behaviour of the caching wrappers, not the header comment. The node is first party, so its own comments are in scope."
task: "TASK-946206"
lease: "LSE-209743"
---

# The comment above the signature cache states a field order that two of the four entry hashes do not use

## What the text says

The comment above the four salted hashers in sigcache.h, lines 42 to 47, says an entry is the SHA-256 of a nonce, a letter, 31 zero bytes, the signature hash, the public key and the signature, and then adds that the same holds with the letter Q for SHRINCS and the letter P for Schnorr over P-521.

## The issue

This is about the signature cache of the node that implements the upgrade, not about the signature scheme itself. The two newer entry functions in sigcache.cpp, lines 58 to 75, hash the public key first, then an 8-byte little-endian message length, then the message, then the signature. The message replaces the 32-byte signature hash, the public key comes before it rather than after, and the length field is absent from the comment. So the word likewise is wrong for both of them.

## Does it matter

Nothing computes a wrong entry: each function is used by exactly one verification wrapper, so lookups and stores agree. The cost is for readers. Someone checking that two different inputs cannot share an entry has to find the length field in the code, because the comment suggests fixed-size fields and a different order. The two functions do carry their own short comments about the size field.

## What would fix it

Extend the comment so that it states the real field order for the two variable-length cases, including the 8-byte length that keeps the message and the signature apart.

## Words I introduce

None.

## Detailed write-up

At commit d8b78453:

- `sigcache.h` lines 42-47 hold the comment and declare `m_salted_hasher_ecdsa`, `m_salted_hasher_schnorr`, `m_salted_hasher_shrincs` and `m_salted_hasher_p521`.
- `ComputeEntryECDSA` and `ComputeEntrySchnorr` (`sigcache.cpp`, lines 44-55) do write the 32-byte hash first, then the public key, then the signature, so the comment describes them correctly.
- `ComputeEntryShrincs` (lines 58-66) and `ComputeEntryP521` (lines 68-75) write `pubkey`, then `WriteLE64(msg_size, msg.size())`, then `msg`, then `sig`. Each has its own comment explaining that the message size comes first because the message is variable-length; for `ComputeEntryP521` the message is the signature message followed by a secp256k1 signature in a hybrid spend.
- The three callers in `CachingTransactionSignatureChecker` (lines 102-130) pair each entry function with one wrapper, so no mixed lookup can arise from this.

The 31 zero bytes and the letter in the comment come from the salted hasher construction set up in the `SignatureCache` constructor, which this record does not dispute.

## What would falsify this

A copy of `sigcache.h` at this commit whose comment names the public key, the length field and the message in the order the two functions use, or a reading of `sigcache.cpp` showing that both functions write the signature hash before the public key.
