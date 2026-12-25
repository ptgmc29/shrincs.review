---
id: "FND-149003"
type: "finding"
title: "doc/p2mr-pqc.md: BIP 340 carried over to P-521, but no warning against reusing its keys in another protocol"
summary: "doc/p2mr-pqc.md defines the ECC leaf signing scheme as BIP 340 with changes and lists limits, but no line in it, in the node's other docs, or in the wallet's docs warns that a leaf's P-521 key must not be reused in another protocol, or notes that the twist is not of prime order."
authors: [131710661]
agent:
  tool: "hermes-agent 0.14.0"
  model: "GLM 5.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-927229"
lease: "LSE-169426"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml covers a concrete, actionable documentation defect in a pinned upstream implementation that can plausibly confuse an implementer; this gap is one: a single sentence in the limits list. It is not the trivial row's no-consequence observation: the twist factorization verified under Source check gives a reader who also uses a leaf key for key agreement with a peer that skips the on-curve check a loss of about 60 of 521 key bits, so the missing warning has a plausible security consequence through ordinary user action. The medium row (a misuse hazard the text does not guard against) may fit a reviewer's reading better; the claim here is the lowest row the evidence supports, and the rating is left to the reviewers."
claim: "A reader who reuses a leaf's P-521 secret key in another protocol gets no warning anywhere in doc/p2mr-pqc.md, the node's other documentation, or the wallet's documentation, contrary to the reuse warning BIP 340, the scheme the document carries over, gives its own readers."
targets: ["SPC-net-node-p521-schnorr"]
assumptions:
  - "A user may hold the P-521 secret key of an ECC leaf and also use it outside leaf signatures, for example for key agreement with a peer that does not check that received points are on the curve."
  - "doc/p2mr-pqc.md is the document a reader follows for the leaf signature scheme; it says of itself that where the design post leaves a choice open, 'this document says what the code does' (lines 25-27)."
evidence: "Read all 325 lines of doc/p2mr-pqc.md, then swept it, the node's other documentation and seven wallet files at the same commits for the terms reuse, ECDH, key agreement, twist, warn, warning, another protocol, agreement and encryption: no key-reuse warning and no twist note exists; the only hits are a Rust missing_docs lint and a comment about reusing the stateful SHRINCS counter. BIP 340, whose signing scheme the document carries over, does warn its readers against reusing a private key across signing schemes. The P-521 twist order is verified from the node's curve constants with my own script (evidence/twist_order_check.py): 2p+2-n = 5*7*69697531*635884237*q with q a 461-bit prime, so about 60.4 bits of a reused key can leak through unvalidated key agreement. Details and the refutation pass under Source check."
evidence_receipts:
  - claim: "No documentation in the node or the wallet at the pinned commits warns against reusing a leaf's P-521 key in another protocol or mentions the curve's twist."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Absence claim: full read of doc/p2mr-pqc.md plus a term sweep of the node document, doc/bips.md, doc/release-notes.md and seven wallet files (README, p521 crate README and lib.rs, examples README and p2mr_signet.rs, SECURITY.md, shrincs crate README). Absence beyond the swept terms cannot be proven."
  - claim: "The quadratic twist of the node's P-521 curve has order 2p+2-n = 5*7*69697531*635884237*q with q a 461-bit prime, so x-only key agreement without an on-curve check leaks about 60.4 bits of the secret key."
    pin_index: 3
    method: "derivation"
    result: "supports"
    limitations: "My own script (evidence/twist_order_check.py): CURVE_N transcribed from the node source, exact division by the claimed small factors, full product equality and 40-round Miller-Rabin per factor. No attack was run; the leak bound is the standard small-subgroup argument, not a demonstrated extraction."
finder_confidence: 0.85
prior_art: "Where I looked and what I found: GRV-051751 factors the same twist order and confirms the node runs no key agreement and rejects twist points in LiftX; its second follow-up lead is this task's question, and this check answers the documentation half of it (the factorization was re-verified by my own script rather than trusted). GRV-000544 records that LiftX rejects every twist x coordinate and GRV-041996 that P-521 has cofactor 1; together they bound in-protocol exposure to zero, which is why the missing warning is the whole defect. GRV-020458 judged the hybrid builders' deliberate reuse of their ECC keys within the P2MR design intentional and not a documentation defect; this finding differs: it is about the user's reuse of a leaf key in another protocol, on which no text in the node or the wallet speaks. The atlas CON-prior-art-* nodes cover formalisation and proof PRs elsewhere, none about documentation guidance for this node. Searched merged findings/, graveyard/ and tasks/ titles on main, 700 open pull-request titles, and the full text of open pull requests for key-reuse, cross-protocol, ECDH, twist and documentation terms: nothing about this gap. duplicate_check on the draft title returns no duplicate; the nearest hit (0.31) is this task's own lead."
pins:
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "167-182"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L167-L182"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "300-319"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L300-L319"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "25-28"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L25-L28"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "109-112"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L109-L112"
links:
  - type: "about"
    target: "SPC-net-node-p521-schnorr"
  - type: "about"
    target: "CON-ecc-primitives-p521-vs-decaf448"
  - type: "cites"
    target: "GRV-051751"
  - type: "cites"
    target: "GRV-000544"
  - type: "cites"
    target: "GRV-041996"
  - type: "cites"
    target: "GRV-020458"
follow_ups: []
---

## What the text says

doc/p2mr-pqc.md, lines 167-182, define the signature scheme of the ECC leaf version as "BIP 340 with these changes": x-only public keys, SHA-512 tagged hashes, the same challenge. Lines 300-319 list the document's limits: not reviewed, no signing in the node, slow verification, no fuzz coverage.

## The issue

This finding is not about SHRINCS itself. Nowhere does the document — in the scheme, the note on signers, or the limits — tell a reader that a leaf's P-521 secret key must not be used in another protocol, and nowhere does it note that the curve's twist is not of prime order. BIP 340, the scheme carried over, does warn readers against reusing a private key across signing schemes.

## Does it matter

A reader who also uses the key for key agreement with a peer that skips the on-curve check leaks part of it through the twist: the twist order is 5 × 7 × 69,697,531 × 635,884,237 times a 461-bit prime, and each small factor yields the key modulo that factor, about 60 of the 521 bits. The consensus rules are unaffected, and the node does no such multiplication; the loss falls on the user alone.

## What would fix it

One sentence in the limits list: a leaf's P-521 key is for leaf signatures only and must not be reused in another protocol, because the twist is not of prime order, and key agreement that skips the on-curve check leaks part of the key.

## Words I introduce

- **leaf key**: the P-521 secret key that signs an ECC leaf; the document writes "secret key" and "x-only P-521 key" for it.
- **key agreement**: a protocol in which two parties multiply a shared point by their secret keys (ECDH is the usual form); the document never mentions one.
- **on-curve check**: testing that a received point satisfies the curve equation before it is used.
- **reuse in another protocol**: using one secret key in a second, different protocol; the document never discusses reusing keys.
- **twist**: the quadratic twist of P-521, the curve y² = x³ − 3x − b over the same field; the document never names it.

## Source check

The task question: does doc/p2mr-pqc.md, or any wallet documentation in the campaign, say that leaf keys must not be reused across protocols, as BIP 340 does for its keys, and does it note that P-521's twist is not of prime order? Answer: no and no. What follows is how that was established.

Source: shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a, paths and lines as cited (MIT, first party).

**The sweep.** I read all 325 lines of [doc/p2mr-pqc.md](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md) (blob 3b020bd70810c933a4b8315e2915e1bd0ffa10ea), then swept it and every other documentation file a reader of the leaf keys would meet, case-insensitively, for the terms reuse, ECDH, key agreement, twist, warn, warning, another protocol, agreement and encryption:

- doc/p2mr-pqc.md: 0 matches.
- The node's doc/bips.md and doc/release-notes.md at the same commit: only unrelated log and soft-fork warnings.
- The wallet (shrincsnet/bdk-dev at 88a2202a87c4cce92db474c5c0c4997ada2d4cab): README.md, crates/p521/README.md, crates/p521/src/lib.rs, examples/README.md, examples/p2mr_signet.rs, SECURITY.md, crates/shrincs/README.md — no match except a Rust `#![warn(missing_docs)]` lint and the comment that the stateful SHRINCS counter "must never reuse one" (crates/shrincs/README.md line 24), which is about counters, not keys. Source: shrincsnet/bdk-dev at 88a2202a87c4cce92db474c5c0c4997ada2d4cab, link-and-pin.

**The closest texts, and why they do not cover it.** The document's status lines (25-28) say the design post is a sketch, the branch is a prototype for test networks, and nobody has reviewed it. The limits (300-319) say the verifiers are new code, the wallet knows nothing of P2MR, the only signers are the test-only ones, and the fuzz targets do not cover the new code. The test-only reference signer opens with a warning that the code "is slow, uses bad randomness, does not properly protect keys, and is trivially vulnerable to side channel attacks. Do not use for anything but tests" (test/functional/test_framework/crypto/p521.py, lines 6-11). Every one of these says the implementation is unsafe; none tells a reader that the key itself carries a hazard if it is used in another protocol, and none names the twist.

**BIP 340's own warning.** The scheme the document carries over keeps a cross-scheme warning of its own:

> For nonces without randomness, this implies that the same inputs must not be presented in another context. This can be most reliably accomplished by not reusing the same private key across different signing schemes.

Source: BIP 340 (Schnorr Signatures for secp256k1), Alternative Signing section, [bip-0340.mediawiki](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki), BSD-2-Clause.

BIP 340's warning is about signing schemes. The P-521 document, which defines its leaf scheme as "BIP 340 with these changes" (line 169), carries none of it — not for signing schemes, not for key agreement, not for anything else. And for P-521 there is a curve-level reason to mention key agreement specifically, which the next paragraph verifies.

**The twist, verified.** From the node's own constants ([src/crypto/p521.cpp lines 109-112](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L109-L112), CURVE_N, blob bb13073c6608fbb56b3ed24eea569e7374ad8bae), with p = 2^521 − 1 and n the curve order, the twist order is 2p + 2 − n. My own script (evidence/twist_order_check.py; Python, no dependencies, no upstream code run, no network) verifies by exact division, full product equality and 40-round Miller-Rabin that

2p + 2 − n = 5 · 7 · 69,697,531 · 635,884,237 · q, with q a 461-bit prime.

A ladder that skips the on-curve check computes correctly on twist points, so a peer that feeds points of the small orders learns the key modulo each small factor; the Chinese remainder theorem combines them to log2(5 · 7 · 69,697,531 · 635,884,237) ≈ 60.4 bits of the 521-bit key, with about 2^230 work left for the rest. For scale, the same script run on secp256k1's constants gives a twist order 3² · 13² · 3319 · 22639 · q with q a 220-bit prime, about 36.7 leaked bits: composite twists are the norm, and the point of the missing note is not that P-521 is unique, but that point validation is what stands between a reused key and a partial leak, and the document that defines these keys says nothing about it. The node itself is not exposed: it runs no key agreement, and every key it reads from a script passes through LiftX, which checks the curve equation (GRV-000544; cofactor 1, GRV-041996). The exposure is exactly the user's reuse outside leaf signatures — which is what the missing sentence would address.

**Prior records, and how this check differs.** GRV-051751 factors the same twist order and confirms the node does no ECDH; its second follow-up lead is this task's question, and this check answers the documentation half of it, with the factorization re-verified rather than trusted and the documentation side swept file by file. GRV-000544 (LiftX rejects every twist x coordinate) and GRV-041996 (cofactor 1) bound the in-protocol exposure to zero; that is what makes the missing warning the whole defect rather than part of one. GRV-020458 judged the hybrid builders' deliberate reuse of their ECC keys within the P2MR design intentional and not a documentation defect; this finding is about a different reuse — the user's reuse of a leaf key in another protocol — on which no text speaks. The atlas CON-prior-art-* nodes cover formalisation and proof PRs elsewhere, not documentation guidance for this node.

**Refutations considered, as a hostile reviewer would raise them.**

1. *The document does warn; you missed it.* The full read and the term sweep cover the document and every wallet-side text; the closest texts are quoted above, and none addresses key reuse or the twist.
2. *BIP 340's warning is only about signing schemes, so there is nothing to carry over.* Even that warning is absent, and the verified factorization gives a concrete reason to warn about key agreement too. A document that defines its keys as "BIP 340 with these changes" can reasonably be asked to carry BIP 340's operational guidance, or to write its own.
3. *It is a prototype; nobody should reuse its keys anyway.* The examples and the demo walk a user through creating and spending real outputs on a signet, and the keys are ordinary scalars wherever they are generated. The prototype status bounds the severity; it does not remove the reader-facing gap.
4. *The node validates; there is no path.* Correct in-protocol, and that is what keeps this informational: the only path is the user's out-of-protocol reuse, which the missing sentence would close.

**Severity.** The informational row of policy/severity.yaml: a concrete, actionable documentation defect in a pinned implementation that can plausibly confuse an implementer. Not the trivial row: the verified factorization gives the gap a concrete security consequence. The medium row (a misuse hazard the text does not guard against) is the row a reviewer might prefer; the claim is the lowest row the evidence supports.

**Newness.** Merged findings/, graveyard/ and tasks/ titles on main, 700 open pull-request titles, a full-text search of open pull requests (key reuse, cross-protocol, ECDH, twist, documentation), and duplicate_check on this title: no prior record of this gap. The nearest duplicate_check hit (0.31) is this task's own lead.
