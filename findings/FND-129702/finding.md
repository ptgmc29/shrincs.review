---
id: "FND-129702"
type: "finding"
title: "Scalar-low audit cites nonexistent unprefixed ec_seckey_negate, ec_seckey_tweak_add, and ec_seckey_tweak_mul"
summary: "An archived libsecp521r1 audit labels p521/src/p521_impl.h lines 630-642, 669-682, and 710-726 as ec_seckey_negate, ec_seckey_tweak_add, and ec_seckey_tweak_mul (0 occurrences each); the real functions carry the secp521r1_ prefix."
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
task: "TASK-087252"
lease: "LSE-144344"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-076695 labels p521/src/p521_impl.h lines 630-642, 669-682, and 710-726 with nonexistent unprefixed symbols ec_seckey_negate, ec_seckey_tweak_add, and ec_seckey_tweak_mul (0 occurrences each); the actual functions are secp521r1_ec_seckey_negate, secp521r1_ec_seckey_tweak_add, and secp521r1_ec_seckey_tweak_mul."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "GRV-076695"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "630-726"
    symbol: "secp521r1_ec_seckey_tweak_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L630-L726"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-076695"
    note: "Archived null-result record attributing p521/src/p521_impl.h lines 630-642, 669-682, and 710-726 to nonexistent unprefixed symbols."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary searches find zero occurrences of ec_seckey_negate, ec_seckey_tweak_add, and ec_seckey_tweak_mul. In p521/src/p521_impl.h (blob 96863a2cd061c76388cd4fe181b1edc6cbefa648), those ranges define secp521r1_ec_seckey_negate, secp521r1_ec_seckey_tweak_add, and secp521r1_ec_seckey_tweak_mul."
prior_art: "Checked upstream/main findings (including FND-106428 on COD-ext-libsecp521r1-schnorr-nonces-protections), graveyard records, and GitHub pull requests; FND-106428 addresses a different issue and no existing finding or PR reports these nonexistent unprefixed symbols in GRV-076695."
severity_argument: "Informational record discrepancy: secp521r1_ec_seckey_negate, secp521r1_ec_seckey_tweak_add, and secp521r1_ec_seckey_tweak_mul compile and execute normally, so there is no library defect, only omitted secp521r1_ prefixes in the archived review record."
evidence_receipts:
  - claim: "p521/src/p521_impl.h lines 630-726 define secp521r1_ec_seckey_negate/tweak_add/tweak_mul; the unprefixed names have 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-076695 pin symbol fixes to secp521r1_ec_seckey_negate, tweak_add, and tweak_mul"
    question: "Confirm that adding the secp521r1_ prefix to GRV-076695 pins[21..23] resolves all symbol references in GRV-076695."
    why: "Ensures GRV-076695 pins resolve cleanly against p521/src/p521_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify all callers of p521_eckey_pubkey_parse_packed supply only public key inputs"
    question: "Across p521/src/p521_impl.h and module callers of p521_eckey_pubkey_parse_packed, confirm no caller passes secret-derived point bytes without prior declassification."
    why: "Confirms variable-time packed66 parsing only operates on public inputs."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of `EXHAUSTIVE_TEST_ORDER` scalar behavior, three source references (lines 188-205) label `p521/src/p521_impl.h` lines 630-642, 669-682, and 710-726 with the symbols `ec_seckey_negate`, `ec_seckey_tweak_add`, and `ec_seckey_tweak_mul`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. None of the unprefixed identifiers `ec_seckey_negate`, `ec_seckey_tweak_add`, or `ec_seckey_tweak_mul` exist anywhere in the repository. Those three line ranges in `p521/src/p521_impl.h` define `secp521r1_ec_seckey_negate`, `secp521r1_ec_seckey_tweak_add`, and `secp521r1_ec_seckey_tweak_mul`.

## Does it matter

Impact is informational only. All three public secret-key API functions compile and run normally, so library behavior is unaffected, but the nonexistent unprefixed names break automated symbol lookups against the pinned source tree.

## What would fix it

Add the `secp521r1_` prefix to `ec_seckey_negate`, `ec_seckey_tweak_add`, and `ec_seckey_tweak_mul` in those three source references of the archived review record.

## Words I introduce

None. All terms come directly from `p521/src/p521_impl.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-087252` (`p521_eckey_pubkey_parse_packed` public-input assumption)

Inspecting `p521/src/eckey_impl.h` lines 23-39 and its callers confirms that `p521_eckey_pubkey_parse_packed` is a variable-time public-key decoder called only on public wire encodings (public keys in `secp521r1_ec_pubkey_parse`, Schnorr `R`/`pk` in `secp521r1_schnorrsig_verify`, and HD `xpub` keys in `p521_hd_validate_xpub`). No internal caller passes secret key material into `p521_eckey_pubkey_parse_packed`.

### 2. Objective Discrepancy in `GRV-076695`

In `graveyard/GRV-076695.md`:
- `pins[21]` (lines 188-193): `path: "p521/src/p521_impl.h"`, `lines: "630-642"`, `symbol: "ec_seckey_negate"`
- `pins[22]` (lines 194-199): `path: "p521/src/p521_impl.h"`, `lines: "669-682"`, `symbol: "ec_seckey_tweak_add"`
- `pins[23]` (lines 200-205): `path: "p521/src/p521_impl.h"`, `lines: "710-726"`, `symbol: "ec_seckey_tweak_mul"`

Word-boundary searches (`git grep -w`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` return **0** occurrences for all three unprefixed names. The actual functions in `p521/src/p521_impl.h` (blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`) are `secp521r1_ec_seckey_negate`, `secp521r1_ec_seckey_tweak_add`, and `secp521r1_ec_seckey_tweak_mul`.
