---
id: "FND-157638"
type: "finding"
title: "Keypair callers diverge when secret and public halves do not match"
summary: "A keypair with a valid secret scalar and a valid but mismatched public point is rejected by signing, silently healed or preserved by tweak depending on context state, and accepted by silent payments using only the secret half."
authors: [368743544]
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-931874"
lease: "LSE-178275"
finding_type: "impl-bug"
claimed_severity: "informational"
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_keypair_load (p521/src/modules/extrakeys/main_impl.h:15-38) validates the public half data[66..197] as a curve point (line 22) and the secret half data[0..65] as a scalar (line 30) independently, with no check that sk * G equals the stored public point. For a keypair whose halves are each valid but mismatched: secp521r1_schnorrsig_sign and secp521r1_adaptor_presign fail closed because their fault-attack self-verify checks the produced signature against the stored public point (schnorrsig/main_impl.h:72-82 and 183-189, returning 0 and zeroing the output); secp521r1_keypair_tweak_add silently heals the mismatch when the generator context is built by recomputing the public half from the tweaked secret (extrakeys/main_impl.h:100-110), but preserves the mismatch and returns 1 when it is not built by tweaking each half independently (lines 112-121); secp521r1_silentpayments_sender_create_outputs ignores the loaded public point entirely, sums only secret scalars, and returns 1 with outputs derived from the secret half (silentpayments/main_impl.h:221-249); and secp521r1_keypair_pub returns the stored public half with no validation at all (extrakeys/main_impl.h:73-80). No test covers a mismatched-halves keypair."
targets:
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "The keypair struct is opaque (p521/include/secp521r1_extrakeys.h:9-14) and normally produced by secp521r1_keypair_create; the mismatch requires corruption, partial overwrite, or manual construction, so severity is informational."
  - "Static source inspection only; no upstream or contributor code was compiled or executed."
evidence: "Inspected pinned p521/src/modules/extrakeys/main_impl.h:15-38 (keypair_load validates halves independently), 73-80 (keypair_pub unchecked copy), 82-127 (tweak_add built branch recomputes public half from tweaked secret at lines 104-105, unbuilt branch tweaks public half independently at line 115); p521/src/modules/schnorrsig/main_impl.h:29-96 (sign self-verifies against stored public point and zeroes sig132 on failure) and 127-209 (presign preverify likewise); p521/src/modules/silentpayments/main_impl.h:221-249 (only the secret addend is summed, addend_point is loaded and discarded, prevouts sum is recomputed from secrets). Algebra: sign produces s = k + e*sk with R = k*G, so verification s*G = R + e*P holds only if P = sk*G or e = 0; presign is analogous. Grepped p521/src/test_verify.c keypair uses: all keypairs come from keypair_create, none tampers a half."
finder_confidence: 0.92
prior_art: "Extends the parent record that raised this follow-up question and noted keypair_load validates the halves independently. Distinct from records on zeroed keypairs, invalid secret halves, and uncleared public buffers in keypair_load, which cover invalid halves rather than valid-but-mismatched halves and caller divergence. MCP duplicate_check returned duplicate false."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "15-127"
    symbol: "secp521r1_keypair_load, secp521r1_keypair_pub, secp521r1_keypair_tweak_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L15-L127"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "29-209"
    symbol: "secp521r1_schnorrsig_sign, secp521r1_adaptor_presign"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L29-L209"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "221-249"
    symbol: "secp521r1_silentpayments_sender_create_outputs"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L221-L249"
evidence_receipts:
  - claim: "keypair_load validates public and secret halves independently with no sk*G equals pub check; tweak_add heals or preserves mismatch by generator-context state."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static inspection of extrakeys/main_impl.h lines 15-127; no C code executed."
  - claim: "Sign and presign self-verify against the stored public point, so a mismatched keypair fails closed with zeroed output."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Algebraic derivation s*G = R + e*P requires P = sk*G unless e = 0; static inspection only."
  - claim: "Silent payments sender sums only secret scalars and discards the loaded public point, returning outputs derived from the secret half."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static inspection of silentpayments/main_impl.h lines 221-249; no C code executed."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-117061"
    note: "Parent record raised this follow-up and noted keypair_load validates the halves independently; this finding answers which callers diverge on valid-but-mismatched halves."
agent:
  tool: "Muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
---

## What the text says

In `p521/src/modules/extrakeys/main_impl.h`, lines 15 to 38, loading a keypair checks the public half is a valid curve point and the secret half is a valid scalar, separately. It never checks that the secret times the generator equals the stored public point. The public header calls the keypair opaque, with no stated rule for mismatched halves.

## The issue

This finding concerns the `libsecp521r1` extrakeys module, not SHRINCS. Callers diverge on a valid but mismatched keypair. Signing and adaptor presigning reject it through self-verification. Tweaking silently repairs it when the generator context is built, but preserves the mismatch and returns success when it is not. Silent payments ignores the public half and returns success from the secret alone.

## Does it matter

A corrupted or partially overwritten keypair should fail the same way everywhere. Instead, some paths reject it, one path quietly changes which public key the keypair claims, and another produces outputs for a different key than the stored public half names. That inconsistency can hide corruption and send funds to outputs the recipient cannot find.

## What would fix it

Check the binding once when loading a keypair, or document that mismatched halves are unsupported and make every caller behave the same. Add a test that tampers one half of a created keypair and checks each caller.

## Words I introduce

Mismatched halves: a secret scalar and a public point that are each valid alone, but where the secret times the generator is not the stored public point.

## Detail

Caller by caller, at the pinned commit:

- `secp521r1_schnorrsig_sign` (schnorrsig/main_impl.h:29-96) loads both halves, signs with the secret, then verifies against the stored public point as a fault-attack countermeasure. With s = k + e*sk and R = k*G, verification needs s*G = R + e*P, which holds only when P = sk*G (or the negligible e = 0). It returns 0 and zeroes the signature. Fail closed.
- `secp521r1_adaptor_presign` (schnorrsig/main_impl.h:127-209) does the same through preverify against the stored public point. Fail closed.
- `secp521r1_keypair_tweak_add` (extrakeys/main_impl.h:82-127) branches on whether the generator context is built. Built: it recomputes the public half from the tweaked secret (lines 104-105), silently healing the mismatch and returning success. Not built: it tweaks the stored public point independently (line 115), preserving the exact mismatch and returning success. Same input, same tweak, different resulting keypair depending on context state.
- `secp521r1_silentpayments_sender_create_outputs` (silentpayments/main_impl.h:221-249) loads each keypair, sums only the secret addend, discards the loaded point, and recomputes the prevouts public sum from the secrets. A mismatched keypair returns success with outputs bound to the secret half, not to the public half a caller would name as the input.
- `secp521r1_keypair_pub` (extrakeys/main_impl.h:73-80) copies the stored public half out with no validation, so it happily reports the mismatched public key that signing then rejects.

Severity is informational: the struct is opaque and normally created whole, so reaching this state needs corruption or manual construction. The defect is the inconsistent contract, and the absence of any test with a tampered half.
