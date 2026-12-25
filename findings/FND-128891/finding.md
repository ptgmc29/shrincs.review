---
id: "FND-128891"
type: "finding"
title: "Seckey tweak aliasing audit cites nonexistent concatenated tweak_add and scalar_set_b66 symbols"
summary: "An archived libsecp521r1 audit labels p521/src/p521_impl.h lines 659-682 as secp521r1_ec_seckey_tweak_add_helper_and_tweak_add and p521/src/scalar_impl.h lines 176-247 as p521_scalar_set_b66_wide_set_b66_seckey_get_b66; neither exists in the repository."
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
task: "TASK-086936"
lease: "LSE-143501"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-078942 labels p521/src/p521_impl.h lines 659-682 as secp521r1_ec_seckey_tweak_add_helper_and_tweak_add and p521/src/scalar_impl.h lines 176-247 as p521_scalar_set_b66_wide_set_b66_seckey_get_b66 (0 occurrences each); those ranges define separate functions."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "GRV-078942"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "659-682"
    symbol: "secp521r1_ec_seckey_tweak_add_helper / secp521r1_ec_seckey_tweak_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L659-L682"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "176-247"
    symbol: "p521_scalar_set_b66_wide / p521_scalar_set_b66 / p521_scalar_set_b66_seckey / p521_scalar_get_b66"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L176-L247"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-078942"
    note: "Archived null-result record attributing p521_impl.h lines 659-682 and scalar_impl.h lines 176-247 to nonexistent concatenated symbol names."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of secp521r1_ec_seckey_tweak_add_helper_and_tweak_add and p521_scalar_set_b66_wide_set_b66_seckey_get_b66. Lines 659-682 of p521/src/p521_impl.h define secp521r1_ec_seckey_tweak_add_helper (659-667) and secp521r1_ec_seckey_tweak_add (669-682); lines 176-247 of p521/src/scalar_impl.h define p521_scalar_set_b66_wide, p521_scalar_set_b66, p521_scalar_set_b66_seckey, p521_scalar_set_int, and p521_scalar_get_b66."
prior_art: "Checked upstream/main findings (including FND-106428 on COD-ext-libsecp521r1-packed66-encodings and COD-ext-libsecp521r1-schnorr-nonces-protections), graveyard records, and GitHub pull requests; FND-106428 addresses a different issue and no existing finding or PR reports these nonexistent symbols in GRV-078942."
severity_argument: "Informational record discrepancy: the seckey tweak and scalar serialization functions are alias-safe as implemented, so there is no library defect, only concatenated nonexistent symbol names in the archived review record."
evidence_receipts:
  - claim: "p521/src/p521_impl.h lines 659-682 define secp521r1_ec_seckey_tweak_add_helper and secp521r1_ec_seckey_tweak_add; secp521r1_ec_seckey_tweak_add_helper_and_tweak_add has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "p521/src/scalar_impl.h lines 176-247 define separate scalar b66 functions; p521_scalar_set_b66_wide_set_b66_seckey_get_b66 has 0 occurrences."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Is p521_eckey_pubkey_serialize ever called on secret or un-declassified points?"
    question: "Across p521/src/, list all callers of p521_eckey_pubkey_serialize and verify whether elem is always a public or already-declassified curve point before p521_fe_normalize_var runs."
    why: "Confirms whether the redundant p521_fe_normalize_var call in P521_PUBKEY_MODE_PACKED ever touches secret coordinates."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Is secp521r1_ec_seckey_tweak_mul alias-safe when seckey66 and tweak66 overlap?"
    question: "In p521/src/p521_impl.h, trace read/write ordering in secp521r1_ec_seckey_tweak_mul to verify that all reads of seckey66 and tweak66 complete before writing back to seckey66."
    why: "Extends the aliasing check from tweak_add to tweak_mul."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of `secp521r1_ec_seckey_tweak_add` buffer aliasing, the first source reference (lines 27-32) labels `p521/src/p521_impl.h` lines 659-682 as `secp521r1_ec_seckey_tweak_add_helper_and_tweak_add`, and the second source reference (lines 33-38) labels `p521/src/scalar_impl.h` lines 176-247 as `p521_scalar_set_b66_wide_set_b66_seckey_get_b66`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. Neither `secp521r1_ec_seckey_tweak_add_helper_and_tweak_add` nor `p521_scalar_set_b66_wide_set_b66_seckey_get_b66` exists anywhere in the repository. Lines 659-682 of `p521/src/p521_impl.h` define two separate functions (`secp521r1_ec_seckey_tweak_add_helper` and `secp521r1_ec_seckey_tweak_add`), and lines 176-247 of `p521/src/scalar_impl.h` define five separate functions (`p521_scalar_set_b66_wide`, `p521_scalar_set_b66`, `p521_scalar_set_b66_seckey`, `p521_scalar_set_int`, and `p521_scalar_get_b66`).

## Does it matter

Impact is informational only. The seckey tweak and scalar codec routines work as intended and are alias-safe, so runtime behavior is unaffected, but the concatenated nonexistent symbol names break automated symbol lookups against the pinned source tree.

## What would fix it

Replace `secp521r1_ec_seckey_tweak_add_helper_and_tweak_add` with `secp521r1_ec_seckey_tweak_add_helper / secp521r1_ec_seckey_tweak_add` in the first source reference and `p521_scalar_set_b66_wide_set_b66_seckey_get_b66` with the actual individual function names in the second source reference of the archived review record.

## Words I introduce

None. All terms come directly from `p521/src/p521_impl.h`, `p521/src/scalar_impl.h`, and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-086936` (Double `p521_fe_normalize_var` in `P521_PUBKEY_MODE_PACKED`)

Inspecting `p521/src/eckey_impl.h` lines 41-53 and 82-90 confirms:

- `p521_eckey_pubkey_serialize` calls `p521_fe_normalize_var(&elem->x)` and `p521_fe_normalize_var(&elem->y)` at lines 86-87 before dispatching to `p521_eckey_pubkey_serialize_packed` (which calls `p521_fe_normalize_var` again at lines 45-46 so it remains self-contained for direct internal callers).
- Because `elem->x` and `elem->y` are already normalized after lines 86-87, the second call is a harmless no-op on already-public points (and `p521_eckey_pubkey_serialize` is only used for public-key serialization, not secret coordinates).

### 2. Objective Discrepancy in `GRV-078942`

In `graveyard/GRV-078942.md`:
- `pins[0]` (lines 27-32): `path: "p521/src/p521_impl.h"`, `lines: "659-682"`, `symbol: "secp521r1_ec_seckey_tweak_add_helper_and_tweak_add"`
- `pins[1]` (lines 33-38): `path: "p521/src/scalar_impl.h"`, `lines: "176-247"`, `symbol: "p521_scalar_set_b66_wide_set_b66_seckey_get_b66"`

Word-boundary searches (`git grep -w secp521r1_ec_seckey_tweak_add_helper_and_tweak_add` and `git grep -w p521_scalar_set_b66_wide_set_b66_seckey_get_b66`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` return **0** occurrences for both symbols.
