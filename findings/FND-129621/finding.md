---
id: "FND-129621"
type: "finding"
title: "SHAKE256 out_len audit cites nonexistent schnorr_v4_calls in schnorrsig/main_impl.h"
summary: "An archived libsecp521r1 audit labels p521/src/modules/schnorrsig/main_impl.h lines 19-55 as schnorr_v4_calls, which does not exist in the repository; those lines span p521_schnorr_mask_secret (lines 12-27) and secp521r1_schnorrsig_sign (lines 29-96)."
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
task: "TASK-087249"
lease: "LSE-144264"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-075493 labels p521/src/modules/schnorrsig/main_impl.h lines 19-55 with nonexistent symbol schnorr_v4_calls (0 occurrences in the repository); those lines span static void p521_schnorr_mask_secret (lines 12-27) and int secp521r1_schnorrsig_sign (lines 29-96)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-075493"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "12-56"
    symbol: "p521_schnorr_mask_secret"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L12-L56"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-075493"
    note: "Archived null-result record attributing p521/src/modules/schnorrsig/main_impl.h lines 19-55 to nonexistent symbol schnorr_v4_calls."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of schnorr_v4_calls. In p521/src/modules/schnorrsig/main_impl.h (blob 1388b9f9aba2f0ae14d5b561a090cee6b1fba50e), lines 19-55 span static void p521_schnorr_mask_secret (lines 12-27) and int secp521r1_schnorrsig_sign (lines 29-96)."
prior_art: "Checked upstream/main findings (including FND-106146 on COD-ext-libsecp521r1-packed66-encodings), graveyard records, and GitHub pull requests; FND-106146 addresses a different issue and no existing finding or PR reports the nonexistent symbol schnorr_v4_calls in GRV-075493."
severity_argument: "Informational record discrepancy: p521_schnorr_mask_secret and secp521r1_schnorrsig_sign call p521_shake256_v4_init normally, so there is no library defect, only a nonexistent symbol name in the archived review record."
evidence_receipts:
  - claim: "p521/src/modules/schnorrsig/main_impl.h lines 19-55 span p521_schnorr_mask_secret and secp521r1_schnorrsig_sign; schnorr_v4_calls has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-075493 pin symbol fix from schnorr_v4_calls to real Schnorr functions"
    question: "Confirm that updating GRV-075493 pins[2] from schnorr_v4_calls to p521_schnorr_mask_secret and secp521r1_schnorrsig_sign resolves all symbol references in GRV-075493."
    why: "Ensures GRV-075493 pins resolve cleanly against p521/src/modules/schnorrsig/main_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify secp521r1_ec_seckey_tweak_add zeroing on failure matches secp256k1 contract"
    question: "In p521/src/eckey_impl.h lines 106-109 and p521/src/p521_impl.h callers, confirm that leaving key zeroed when p521_eckey_privkey_tweak_add returns 0 matches the documented secp521r1_ec_seckey_tweak_add invalidation contract."
    why: "Confirms consistent secret-key invalidation semantics on additive tweak failure."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of `p521_shake256_v4_init` output-length widening on 32-bit platforms, the third source reference (lines 39-44) labels `p521/src/modules/schnorrsig/main_impl.h` lines 19-55 with the symbol `schnorr_v4_calls`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The identifier `schnorr_v4_calls` does not exist anywhere in the repository. Lines 19-55 of `p521/src/modules/schnorrsig/main_impl.h` span two distinct functions: `static void p521_schnorr_mask_secret` (lines 12-27) and `int secp521r1_schnorrsig_sign` (lines 29-96).

## Does it matter

Impact is informational only. Both `p521_schnorr_mask_secret` and `secp521r1_schnorrsig_sign` compile and invoke `p521_shake256_v4_init` normally, so library behavior is unaffected, but the nonexistent symbol name `schnorr_v4_calls` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `schnorr_v4_calls` with `p521_schnorr_mask_secret` (for lines 19-21) and `secp521r1_schnorrsig_sign` (for lines 51-55) in the archived review record's third source reference.

## Words I introduce

None. All terms come directly from `p521/src/modules/schnorrsig/main_impl.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-087249` (`p521_eckey_privkey_tweak_add` leaving `key == 0` on return 0)

Inspecting `p521/src/eckey_impl.h` lines 106-109 confirms that `p521_eckey_privkey_tweak_add` adds `tweak` to `key` in place and returns `!p521_scalar_is_zero(key)`. Leaving `key == 0` when `key + tweak == 0 mod n` matches upstream `libsecp256k1` (`secp256k1_eckey_privkey_tweak_add`) and the public API contract in `secp521r1_ec_seckey_tweak_add`, which explicitly zeroes the caller's 66-byte secret-key buffer on failure so an invalid secret key is never silently retained.

### 2. Objective Discrepancy in `GRV-075493`

In `graveyard/GRV-075493.md`:
- `pins[2]` (lines 39-44): `path: "p521/src/modules/schnorrsig/main_impl.h"`, `lines: "19-55"`, `symbol: "schnorr_v4_calls"`

Word-boundary search (`git grep -w schnorr_v4_calls`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences. Lines 19-55 of `p521/src/modules/schnorrsig/main_impl.h` (blob `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e`) span `static void p521_schnorr_mask_secret` (lines 12-27) and `int secp521r1_schnorrsig_sign` (lines 29-96).
