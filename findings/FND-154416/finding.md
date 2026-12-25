---
id: "FND-154416"
type: "finding"
title: "schnorr448 C API contract and unit test omit R identity rejection enforced by verify"
summary: "include/schnorr448.h and src/schnorr.zig docs/tests describe signature R as any canonical Decaf448 element and omit identity rejection, whereas src/schnorr.zig:120-122 rejects identity R = 0x00^56 with SCHNORR448_ERR_INVALID_SIG per BIP-Schnorr448SF step V3."
authors: [81634424]
created: "2026-12-21T02:10:00Z"
updated: "2026-12-21T02:10:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-929569"
lease: "LSE-174975"
finding_type: "discrepancy"
claimed_severity: "low"
severity_argument: "Low per policy/severity.yaml: an API-contract and unit-test discrepancy on the Decaf448 identity-rejection boundary. Consensus verification enforces step V3 correctly in src/schnorr.zig:120-122, but the public header contract and test suite misstate R validity as plain RFC 9496 element decoding, leading downstream signature wrappers to accept identity R = 0x00^56 at construction time."
claim: "In BP-WG/schnorr448 at pinned commit 96710ea251ec, src/schnorr.zig:120-122 separates RFC 9496 element decoding from Schnorr448 identity policy and rejects the canonical identity encoding R = 0x00^56 with error.InvalidSignature (SCHNORR448_ERR_INVALID_SIG) per bip-schnorr448sf.md:132 (Algorithm V step V3). However, the public C ABI header include/schnorr448.h explicitly states identity rejection for pk (L19-21, L106, L225-226) and MuSig2 nonces (L114) while defining signature R as any 56-byte canonical Decaf448 element encoding (L26-28) and documenting SCHNORR448_ERR_INVALID_SIG (L108) and schnorr448_verify (L227-228) as rejecting only non-canonical R or s >= l. The same omission appears in src/schnorr.zig:113 and in the bit-flip test at src/schnorr.zig:419-422, which maps every decaf448.Element.decode-valid R to error.VerificationFailed instead of checking !r.isIdentity()."
targets:
  - "COD-ext-schnorr448-c-api"
  - "SPC-golditree-schnorr448"
  - "CON-ecc-primitives-p521-vs-decaf448"
assumptions:
  - "RFC 9496 Section 5.3.1 treats the all-zero 56-byte string 0x00^56 as the canonical encoding of the Decaf448 identity element, so decaf448.Element.decode and decaf448_element_validate succeed on 0x00^56."
  - "Static inspection of pinned BP-WG/schnorr448 (96710ea251ec) and BP-WG/bips golditree (f0a434df688d)."
evidence: "Pinned BP-WG/schnorr448 at 96710ea251eceb396934b4457f611421f7b0b9f8 and BP-WG/bips at f0a434df688dda169b894e5f37ddb7bd65920ae7. (1) bip-schnorr448sf.md:131-132 requires Algorithm V to reject is_identity(P) for pk and is_identity(R) for sig[0:56]. (2) src/schnorr.zig:117-122 implements both checks, returning error.InvalidPublicKey on p.isIdentity() and error.InvalidSignature on r.isIdentity(). (3) Contrast include/schnorr448.h:19-21, L106, L225-226 (explicitly states identity is rejected for pk) against L26-28 ('R is a 56-byte canonical Decaf448 element encoding'), L108 ('Signature has non-canonical R or s >= l'), and L227 ('SCHNORR448_ERR_INVALID_SIG if R is non-canonical or s >= l'). (4) src/schnorr.zig:113 repeats 'non-canonical R' without identity, and the unit test at L419-422 expects error.VerificationFailed whenever decaf448.Element.decode(bad_sig[0..56].*) succeeds, omitting !r.isIdentity()."
finder_confidence: 0.99
prior_art: "MCP duplicate_check returned duplicate:false (nearest similarity 0.267). Prior findings on COD-ext-schnorr448-c-api (FND-072276, FND-081334) covered signing self-verification and scalar s boundary tests; none reported the identity-policy discrepancy on signature R between include/schnorr448.h, src/schnorr.zig:113/419-422, and src/schnorr.zig:120-122."
pins:
  - pin: "PIN-EXT-ext-schnorr448"
    path: "include/schnorr448.h"
    blob: "56882da8c8b8f608b5ac078170f5919a707eefa6"
    lines: "19-28"
    symbol: "schnorr448_sig_t"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/include/schnorr448.h#L19-L28"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "include/schnorr448.h"
    blob: "56882da8c8b8f608b5ac078170f5919a707eefa6"
    lines: "103-118"
    symbol: "schnorr448_status_t"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/include/schnorr448.h#L103-L118"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "include/schnorr448.h"
    blob: "56882da8c8b8f608b5ac078170f5919a707eefa6"
    lines: "224-234"
    symbol: "schnorr448_verify"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/include/schnorr448.h#L224-L234"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/schnorr.zig"
    blob: "23fa60ecdb375b0c8efcee25f505cf06657b0232"
    lines: "108-130"
    symbol: "verify"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/schnorr.zig#L108-L130"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/schnorr.zig"
    blob: "23fa60ecdb375b0c8efcee25f505cf06657b0232"
    lines: "416-423"
    symbol: "verify unit test"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/schnorr.zig#L416-L423"
  - pin: "PIN-EXT-ext-golditree-bips"
    path: "bip-schnorr448sf.md"
    blob: "f0986d9d1f83e722cb301fcee5c70125d835bca6"
    lines: "127-134"
    symbol: "Algorithm V"
    permalink: "https://github.com/BP-WG/bips/blob/f0a434df688dda169b894e5f37ddb7bd65920ae7/bip-schnorr448sf.md#L127-L134"
evidence_receipts:
  - claim: "include/schnorr448.h states identity rejection for pk but omits identity rejection for signature R across L26-28, L108, and L227."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static inspection of include/schnorr448.h L19-28, L103-118, and L224-234 at the pinned commit."
  - claim: "src/schnorr.zig:120-122 rejects identity R with error.InvalidSignature per bip-schnorr448sf.md:132 while L113 and the unit test at L419-422 omit the identity check."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static inspection of src/schnorr.zig L108-130, L416-423 and bip-schnorr448sf.md L127-134; no Zig compiler invoked."
links:
  - type: "about"
    target: "COD-ext-schnorr448-c-api"
  - type: "about"
    target: "SPC-golditree-schnorr448"
  - type: "about"
    target: "CON-ecc-primitives-p521-vs-decaf448"
  - type: "cites"
    target: "FND-081334"
    note: "Prior verification-boundary audit on this implementation checked scalar boundaries; this finding documents the separate R identity-policy contract and test discrepancy."
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
---

## What the text says

The draft signature specification separates group element decoding from protocol identity policy and requires verification to reject the identity element for both the public key and the signature nonce commitment. In the library's public C header, the comments explicitly document identity rejection for public keys and multi-signature nonces, but describe the signature nonce commitment only as a canonical group element encoding and list only non-canonical encodings or out-of-range scalars as invalid-signature errors.

## The issue

The verification code itself rejects an all-zero identity nonce commitment as an invalid signature, matching the draft specification, whereas the public C header contract, the verification function's own doc comment, and the bit-flip verification unit test all omit that rule and treat any canonical group element encoding as a syntactically valid nonce commitment.

## Does it matter

Because canonical group element decoding accepts the all-zero identity encoding, callers and language wrappers built against the public C header validate signature nonce commitments using element decoding instead of non-identity key validation. As a result, wrapper signature constructors accept all-zero nonce commitments as valid objects that later fail unexpectedly with an invalid-signature error during verification.

## What would fix it

Update the public C header overview, error-code comment, verification return-code contract, and verifier doc comment to state explicitly that the signature nonce commitment must be canonical and non-identity, and update the bit-flip unit test to expect an invalid-signature error whenever a flipped commitment decodes to the identity element.

## Words I introduce

- **Identity policy**: The protocol-level rule deciding whether the group's neutral element (encoded as fifty-six zero bytes) is rejected even though group decoding accepts it as canonical.
- **Nonce commitment**: The first fifty-six bytes of a signature representing the ephemeral curve point committed before computing the challenge scalar.

## Technical details

### Contract vs. implementation comparison

| Location | Public key (`pk`) policy | Signature nonce commitment (`R`) policy |
| --- | --- | --- |
| `bip-schnorr448sf.md:131-132` | `decode(pk)` and `!is_identity(P)` | `decode(sig[0:56])` and `!is_identity(R)` |
| `src/schnorr.zig:117-122` | Rejects non-canonical or `p.isIdentity()` with `InvalidPublicKey` | Rejects non-canonical or `r.isIdentity()` with `InvalidSignature` |
| `include/schnorr448.h:19-28` | Non-identity group element (identity rejected) | "56-byte canonical Decaf448 element encoding" (omits non-identity) |
| `include/schnorr448.h:106, 108` | `INVALID_KEY`: invalid, zero, or identity | `INVALID_SIG`: "non-canonical R or s >= l" (omits identity) |
| `include/schnorr448.h:225-228` | `INVALID_KEY` if non-canonical or identity | `INVALID_SIG` if "R is non-canonical or s >= l" (omits identity) |
| `src/schnorr.zig:113, 419-422` | Rejects identity `pk` | Doc comment omits identity; test maps any `Element.decode`-valid `R` to `VerificationFailed` |

### Downstream binding divergence

Following the header contract in `include/schnorr448.h`, all five language-binding signature parsers in the same commit (`rust/schnorr448/src/schnorr.rs:53`, `python/src/schnorr448/schnorr.py:51`, `js/src/schnorr.js:45`, `swift/Sources/Schnorr448/Schnorr.swift:27`, and `kotlin/src/main/kotlin/org/lnpbp/schnorr448/Schnorr.kt:33`) validate `R` with `decaf448_element_validate` (which accepts `0x00^56`) rather than `decaf448_pubkey_validate`, whereas the same bindings use `decaf448_pubkey_validate` for `PublicKey` and `PubNonce`.
