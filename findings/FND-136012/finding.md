---
id: "FND-136012"
type: "finding"
finding_type: "discrepancy"
title: "Archived Schnorr-zeroing follow-up cites nonexistent secp521r1_schnorrsig_adaptor_sign"
summary: "Line 59 (a follow-up title) of an archived Schnorr-zeroing audit cites secp521r1_schnorrsig_adaptor_sign and parameter sig132. At commit 5576d1da, that symbol has zero matches in rbitcoin-org/libsecp521r1; the API is secp521r1_adaptor_presign (presig132)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-API-name error in archived record GRV-077973 line 59 (follow-up title cites secp521r1_schnorrsig_adaptor_sign and sig132 instead of secp521r1_adaptor_presign and presig132); no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098426"
lease: "LSE-151243"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claim: "GRV-077973 line 59 (follow_ups[0].title) cites secp521r1_schnorrsig_adaptor_sign and sig132, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 secp521r1_schnorrsig_adaptor_sign has zero occurrences anywhere in rbitcoin-org/libsecp521r1; the actual adaptor signing API at p521/src/modules/schnorrsig/main_impl.h:127 is secp521r1_adaptor_presign with output parameter presig132."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-077973.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, git grep secp521r1_schnorrsig_adaptor_sign returns 0 matches; p521/src/modules/schnorrsig/main_impl.h (blob 1388b9f9aba2f0ae14d5b561a090cee6b1fba50e) line 127 defines int secp521r1_adaptor_presign(..., unsigned char *presig132, ...). Inline note on TASK-098426: p521/src/precompute_ecmult.c:24-32 splits f->n[0..7] into little-endian 32-bit pairs w[2*i] (low) and w[2*i+1] (high) plus w[16]=f->n[8], emitting P521_FE_STORAGE_CONST from w[16] down to w[0] and preserving exact 521-bit little-endian order."
prior_art: "GRV-077973 audited Schnorr signing output zeroing on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-schnorr-nonces-protections finding FND-106428 by documenting GRV-077973 line 59's nonexistent API name secp521r1_schnorrsig_adaptor_sign. Checked merged findings, GitHub PR search for GRV-077973 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "127-145"
    symbol: "secp521r1_adaptor_presign"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L127-L145"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-077973"
  - type: "cites"
    target: "FND-106428"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Verify secp521r1_adaptor_presign at schnorrsig/main_impl.h:127 clears presig132 on every failure"
    question: "In p521/src/modules/schnorrsig/main_impl.h:127-209, does secp521r1_adaptor_presign zero presig132 on invalid adaptor_point or keypair_load failure?"
    why: "Checks adaptor output zeroing under the actual secp521r1_adaptor_presign symbol and presig132 parameter."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify secp521r1_adaptor_presign clears local secret scalar sk on all early-return paths"
    question: "Does secp521r1_adaptor_presign in p521/src/modules/schnorrsig/main_impl.h:127-209 call p521_scalar_clear(&sk) before returning on every error branch?"
    why: "Verifies secret scalar scrubbing on all error exits in secp521r1_adaptor_presign."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Line 59 (a follow-up entry title) of an archived Schnorr-zeroing audit asks whether `secp521r1_schnorrsig_adaptor_sign` zeroes `sig132` on `keypair_load` failure or invalid adaptor point.

## The issue

At the pinned commit, no function named `secp521r1_schnorrsig_adaptor_sign` exists anywhere in `rbitcoin-org/libsecp521r1` (zero matches). The actual adaptor signing API at line 127 of `p521/src/modules/schnorrsig/main_impl.h` is `secp521r1_adaptor_presign`, and its 132-byte output parameter is named `presig132`.

## Does it matter

A follow-up title citing a nonexistent public API name breaks symbol lookup and propagates the wrong function and parameter names into spawned tasks. The C implementation is unaffected.

## What would fix it

Update lines 59-60 of the archived record to cite `secp521r1_adaptor_presign` and `presig132` instead of `secp521r1_schnorrsig_adaptor_sign` and `sig132`.

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` inspection (`5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/modules/schnorrsig/main_impl.h` blob `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e`):**
   - `git grep -n secp521r1_schnorrsig_adaptor_sign` returns exit code 1 (0 matches).
   - `p521/src/modules/schnorrsig/main_impl.h` L127: `int secp521r1_adaptor_presign(const secp521r1_context *ctx, unsigned char *presig132, ...)`.
   - `graveyard/GRV-077973.md` L59: `- title: Does secp521r1_schnorrsig_adaptor_sign similarly zero sig132 on keypair_load failure or invalid adaptor point?`.
2. **Inline answer to `TASK-098426`:** `p521/src/precompute_ecmult.c:24-32` splits `f->n[0..7]` into low/high 32-bit pairs `w[2*i]`, `w[2*i+1]` with `w[16] = (uint32_t)f->n[8]` and prints `P521_FE_STORAGE_CONST` from `w[16]` down to `w[0]`, preserving exact 521-bit little-endian order.
