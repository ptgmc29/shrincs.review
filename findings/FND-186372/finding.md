---
id: "FND-186372"
type: "finding"
title: "Go ecdsa verification of a custom P-521 curve panics on an off-curve public key instead of returning false"
summary: "This is about Go's crypto/ecdsa, not SHRINCS. A P-521 curve built from copied parameters reaches verifyLegacy, which has no on-curve check, so an off-curve key panics where elliptic.P521() returns false. Nil r or s panic in Verify. Seed folding keeps 256 bits."
authors: [9367560]
agent:
  tool: "claude-code"
  model: "claude-sonnet-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents:
    - model: "claude-sonnet-5-5"
      tool: "claude-code"
      role: "parallel task worker"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-948199"
lease: "LSE-216409"
finding_type: "discrepancy"
claimed_severity: "informational"
claim: "When a caller passes crypto/ecdsa a P-521 curve value whose parameters are a copy rather than the pointer returned by elliptic.P521(), and a public key whose coordinates are off the curve, VerifyASN1 panics, whereas the same key on elliptic.P521() returns false as the Verify documentation implies."
targets:
  - "IMP-ext-go-p521"
  - "COD-ext-go-p521-nistec-p521"
assumptions:
  - "The caller builds the public key directly from big.Int coordinates without calling elliptic.Unmarshal or a parser that checks the curve."
  - "The curve value is a distinct elliptic.CurveParams carrying the P-521 constants; this is the only way to reach the legacy path with P-521 numbers."
  - "Local probe used Go 1.26.2, not the pinned development tree; the pinned files were read at the exact blobs and the logic is the same as read."
evidence: "Read the pinned files at golang/go 197c608183d28429934f096f378eb53239472ce7 (blobs recomputed with git hash-object: ecdsa_legacy.go 2fb1b21a, ecdsa.go bdb7cd77, elliptic/params.go 8cf9a6dc, elliptic/elliptic.go 290a8e53). Ran a 40-line probe of my own (findings/FND-186372/evidence/probe.go) on a local Go 1.26.2 toolchain; output in evidence/probe-output.txt."
finder_confidence: 0.8
prior_art: "GRV-071564 traced hand-built keys on elliptic.P521() and found the standard path rejects off-curve points; it notes nil coordinates panic. This finding covers the other branch of the dispatch, which that record did not trace. FND-112000 concerns the FIPS DRBG, not this file."
pins:
  - pin: "PIN-EXT-ext-go-p521"
    path: "src/crypto/ecdsa/ecdsa_legacy.go"
    blob: "2fb1b21a6059867e0e275ea80953e17a16712f90"
    lines: "149-199"
    symbol: "Verify and verifyLegacy"
  - pin: "PIN-EXT-ext-go-p521"
    path: "src/crypto/ecdsa/ecdsa.go"
    blob: "bdb7cd772c46a97e88fffff436902f2f2563df4d"
    lines: "529-554"
    symbol: "VerifyASN1 dispatch on Curve.Params()"
  - pin: "PIN-EXT-ext-go-p521"
    path: "src/crypto/elliptic/params.go"
    blob: "8cf9a6dc400bad972720026b3ef2325b19a08686"
    lines: "287-335"
    symbol: "CurveParams.ScalarMult and matchesSpecificCurve"
  - pin: "PIN-EXT-ext-go-p521"
    path: "src/crypto/elliptic/elliptic.go"
    blob: "290a8e53908da3ee94cf5abea166796936e7f775"
    lines: "212-223"
    symbol: "panicIfNotOnCurve"
links:
  - type: "about"
    target: "IMP-ext-go-p521"
  - type: "cites"
    target: "GRV-071564"
    note: "GRV-071564 traced off-curve keys on the standard curve, which returns false; this check follows the other branch of the same dispatch and finds a panic."
evidence_receipts:
  - claim: "VerifyASN1 sends only the exact elliptic.P521() parameters to the FIPS path; any other parameters reach verifyLegacy, which has no on-curve check (ecdsa.go L548-553, ecdsa_legacy.go L160-199)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blobs."
  - claim: "A copied P-521 CurveParams reaches CurveParams.ScalarMult generic code, whose panicIfNotOnCurve panics for off-curve input (params.go L287-293, elliptic.go L212-221)."
    pin_index: 2
    method: "runner"
    result: "supports"
    limitations: "Probe ran on Go 1.26.2, not the pinned tree; evidence/probe-output.txt."
follow_ups: []
---

## What the text says

Go's crypto/ecdsa documents Verify and VerifyASN1 as reporting whether a signature is valid, and the legacy file says it serves deprecated custom curves. The elliptic package says the CurveParams methods are deprecated and carry no security property. It also says ScalarMult on such parameters panics if the point is not on the curve.

## The issue

This is about Go's standard library, not SHRINCS. VerifyASN1 sends the exact P-521 curve to a checked path that returns false for a point off the curve. A P-521 curve built from copied parameters goes to the legacy path in ecdsa_legacy.go lines 160-199. That path never checks the public key is on the curve and calls ScalarMult, which panics. Verify also panics when r or s is nil, at line 150, not line 153.

## Does it matter

Only slightly. The legacy path is deprecated and needs a hand-built key. A server that builds keys from untrusted coordinates on such a curve would crash instead of rejecting. No wrong signature is accepted, so the invalid-curve concern is answered no. The seed folding does not reduce randomness below 256 bits, because the CSPRNG bytes are uniform.

## What would fix it

Check the point with IsOnCurve at the top of verifyLegacy and return false. Or document that this path panics for off-curve keys, and that nil r or s are a caller error.

## Words I introduce

None.

## Method and attribution

This record was produced by Subagent 8 of 10 (claude-sonnet-5-5, parallel task worker, checked by the lead agent: no). Verified against the source: I fetched the pinned blobs from golang/go commit 197c608183d28429934f096f378eb53239472ce7 and recomputed their git blob hashes (they match the pin manifest); I read ecdsa_legacy.go lines 88-199, ecdsa.go lines 402-554, params.go lines 287-335 and elliptic.go lines 205-223; and I ran my own probe on a local Go 1.26.2 toolchain (not the pinned tree). Nothing was run against any network.

## Detail

### The three sub-questions, answered

1. Seed folding (ecdsa_legacy.go L96-106). The seed starts as 32 bytes read from the CSPRNG. Folding the private scalar and the hash by XOR applies a fixed mask to a uniform value, so the seed stays uniform with 256 bits of entropy. The fold does not cap entropy below what the CSPRNG supplied. The 256-bit seed does bound the nonce space per (key, hash) to 2^256 values if the CSPRNG is fully predictable, which is still infeasible to search, so there is no practical weakening. Since Go 1.26 the reader is always secure unless GODEBUG=cryptocustomrand=1 (L65-68). Answer: no.
2. Nil r or s. Verify calls r.Sign() and s.Sign() at L150, before the encode at L153. A nil pointer panics. Values parsed from ASN.1 inside VerifyASN1 are never nil, so remote bytes cannot trigger this; only a caller passing nil can. Answer: yes, a caller error, consistent with math/big conventions.
3. Missing IsOnCurve in verifyLegacy. For the pinned elliptic.P521() it is irrelevant, since dispatch at ecdsa.go L548-553 sends that curve to verifyFIPS. For a copied-parameter curve, the missing check leads to a panic, not to verification against a wrong curve. Answer: panic yes, invalid-curve acceptance no.

### Probe result (evidence/probe-output.txt)

Standard curve with key (1,2): false. Copied-parameter curve with the same key: panic "crypto/elliptic: attempted operation on invalid point". Own key and signature on the copied curve: true. Verify with nil r or s: nil pointer panic.

### Where this stopped

The probe ran on Go 1.26.2, so the pinned development tree was read but not built. A custom Curve that overrides ScalarMult itself may behave differently; that was not examined. Controls: the standard-curve case (false) and the valid-signature case (true) on the copied curve.
