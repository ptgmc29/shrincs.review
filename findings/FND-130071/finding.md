---
id: "FND-130071"
type: "finding"
title: "Silent-payments tweak_add audit cites nonexistent p521_ecmult_wnaf in ecmult_impl.h"
summary: "An archived libsecp521r1 audit labels p521/src/ecmult_impl.h lines 131-257 as 'p521_ecmult_wnaf / p521_ecmult'; p521_ecmult_wnaf does not exist in the repository, where P521_DEFINE_ECMULT_WNAF defines p521_ecmult_wnaf_i8 and p521_ecmult_wnaf_g."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-087452"
lease: "LSE-144699"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-073682 labels p521/src/ecmult_impl.h lines 131-257 with nonexistent function name p521_ecmult_wnaf (0 occurrences in the repository); lines 134-174 define P521_DEFINE_ECMULT_WNAF generating p521_ecmult_wnaf_i8 (line 172) and p521_ecmult_wnaf_g (line 174)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "GRV-073682"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "131-176"
    symbol: "p521_ecmult_wnaf_i8"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L131-L176"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-073682"
    note: "Archived null-result record attributing p521/src/ecmult_impl.h lines 131-257 to nonexistent function p521_ecmult_wnaf."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of p521_ecmult_wnaf. In p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04), P521_DEFINE_ECMULT_WNAF (line 134) instantiates p521_ecmult_wnaf_i8 (line 172) and p521_ecmult_wnaf_g (line 174)."
prior_art: "Checked upstream/main findings (including FND-106428 on COD-ext-libsecp521r1-schnorr-nonces-protections), graveyard records, and GitHub pull requests; FND-106428 addresses a different issue and no existing finding or PR reports the nonexistent symbol p521_ecmult_wnaf in GRV-073682."
severity_argument: "Informational record discrepancy: p521_ecmult_wnaf_i8, p521_ecmult_wnaf_g, and p521_ecmult compile and execute normally, so there is no library defect, only a nonexistent function name in the archived review record."
evidence_receipts:
  - claim: "p521/src/ecmult_impl.h defines p521_ecmult_wnaf_i8 and p521_ecmult_wnaf_g; p521_ecmult_wnaf has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-073682 pin symbol fix from p521_ecmult_wnaf to p521_ecmult_wnaf_i8 and _g"
    question: "Confirm that updating GRV-073682 pins[2] from p521_ecmult_wnaf to p521_ecmult_wnaf_i8 and p521_ecmult_wnaf_g resolves all symbol references in GRV-073682."
    why: "Ensures GRV-073682 pins resolve cleanly against p521/src/ecmult_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify keypair_tweak_add return declassification matches libsecp256k1 API contract"
    question: "In p521/src/modules/extrakeys/main_impl.h lines 103-111, confirm that secp521r1_declassify(&ret) only declassifies the boolean API return status, matching upstream libsecp256k1."
    why: "Confirms constant-time return-status declassification semantics for secret tweaks."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of the `p521_eckey_pubkey_tweak_add` scalar multiplication path, the third source reference (lines 40-44) labels `p521/src/ecmult_impl.h` lines 131-257 with the symbol `p521_ecmult_wnaf / p521_ecmult`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The identifier `p521_ecmult_wnaf` does not exist anywhere in the repository. Lines 134-174 of `p521/src/ecmult_impl.h` define the macro `P521_DEFINE_ECMULT_WNAF`, which instantiates two distinct functions: `p521_ecmult_wnaf_i8` (line 172) and `p521_ecmult_wnaf_g` (line 174).

## Does it matter

Impact is informational only. Both `p521_ecmult_wnaf_i8` and `p521_ecmult_wnaf_g` compile and execute normally inside `p521_ecmult`, so library behavior is unaffected, but the nonexistent function name `p521_ecmult_wnaf` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `p521_ecmult_wnaf` with `p521_ecmult_wnaf_i8, p521_ecmult_wnaf_g` (or `P521_DEFINE_ECMULT_WNAF`) in the archived review record's third source reference.

## Words I introduce

None. All terms come directly from `p521/src/ecmult_impl.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-087452` (`secp521r1_declassify(&ret)` at `extrakeys/main_impl.h:111`)

Inspecting `p521/src/modules/extrakeys/main_impl.h` lines 99-111 confirms that `secp521r1_keypair_tweak_add` performs the scalar addition, conditional move (`p521_scalar_cmov`), generator multiplication, and `secp256k1_memczero` in constant time before calling `secp521r1_declassify(ctx, &ret, sizeof(ret))` at line 111. Declassifying the 1-bit API return value `ret` matches upstream `libsecp256k1` (where the probability of `sk + tweak == 0 mod n` for random inputs is `1/n < 2^-520`).

### 2. Objective Discrepancy in `GRV-073682`

In `graveyard/GRV-073682.md`:
- `pins[2]` (lines 40-44): `path: "p521/src/ecmult_impl.h"`, `lines: "131-257"`, `symbol: "p521_ecmult_wnaf / p521_ecmult"`

Word-boundary search (`git grep -w p521_ecmult_wnaf`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences.
