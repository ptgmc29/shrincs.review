---
id: "FND-130185"
type: "finding"
title: "HD t == 0 audit cites nonexistent unprefixed hd_derive_priv and hd_derive_pub in hd/main_impl.h"
summary: "An archived libsecp521r1 audit labels p521/src/modules/hd/main_impl.h lines 180-198 and 236-254 with nonexistent unprefixed names hd_derive_priv and hd_derive_pub (actual: secp521r1_hd_derive_priv and secp521r1_hd_derive_pub)."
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
task: "TASK-087515"
lease: "LSE-144806"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-072704 labels p521/src/modules/hd/main_impl.h lines 180-198 and 236-254 with nonexistent unprefixed function names hd_derive_priv and hd_derive_pub (0 occurrences each in the repository); the actual functions are secp521r1_hd_derive_priv and secp521r1_hd_derive_pub."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "GRV-072704"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "180-254"
    symbol: "secp521r1_hd_derive_priv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L180-L254"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "cites"
    target: "GRV-072704"
    note: "Archived null-result record attributing hd/main_impl.h lines 180-198 and 236-254 to nonexistent unprefixed names hd_derive_priv and hd_derive_pub."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary searches find zero occurrences of hd_derive_priv and hd_derive_pub. In p521/src/modules/hd/main_impl.h (blob 31370d670de098ffc26d7814324f28f8257b9b87), those ranges reside inside secp521r1_hd_derive_priv and secp521r1_hd_derive_pub."
prior_art: "Checked upstream/main findings (including FND-107468 on COD-ext-libsecp521r1-field-safegcd), graveyard records, and GitHub pull requests; FND-107468 addresses a different issue and no existing finding or PR reports these nonexistent unprefixed symbols in GRV-072704."
severity_argument: "Informational record discrepancy: secp521r1_hd_derive_priv and secp521r1_hd_derive_pub compile and handle t == 0 normally, so there is no library defect, only omitted secp521r1_ prefixes in the archived review record."
evidence_receipts:
  - claim: "p521/src/modules/hd/main_impl.h lines 180-198 and 236-254 sit inside secp521r1_hd_derive_priv and secp521r1_hd_derive_pub; the unprefixed names have 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-072704 pin symbol fixes to secp521r1_hd_derive_priv and secp521r1_hd_derive_pub"
    question: "Confirm that adding the secp521r1_ prefix to GRV-072704 pins[0] and pins[1] resolves all unprefixed symbols in GRV-072704."
    why: "Ensures GRV-072704 pins resolve cleanly against p521/src/modules/hd/main_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_fe_impl_set_int(0) in 21x25 backend preserves valid x = 0 point handling"
    question: "In p521/src/field_21x25_impl.h lines 136-140 and p521/src/p521_impl.h, confirm that valid P-521 x = 0 points (0, +/-sqrt(b)) are accepted while y = 0 is rejected."
    why: "Confirms valid x = 0 finite points are never conflated with infinity."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of HD derivation when `t == 0`, the first and second source references (lines 28-39) label `p521/src/modules/hd/main_impl.h` lines 180-198 with `hd_derive_priv` and lines 236-254 with `hd_derive_pub`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. Neither `hd_derive_priv` nor `hd_derive_pub` exists as an unprefixed identifier anywhere in the repository. Those line ranges in `p521/src/modules/hd/main_impl.h` reside inside `secp521r1_hd_derive_priv` and `secp521r1_hd_derive_pub`.

## Does it matter

Impact is informational only. Both `secp521r1_hd_derive_priv` and `secp521r1_hd_derive_pub` compile and execute normally, so library behavior is unaffected, but the nonexistent unprefixed names break automated symbol lookups against the pinned source tree.

## What would fix it

Add the `secp521r1_` prefix to `hd_derive_priv` and `hd_derive_pub` in the archived review record's first and second source references.

## Words I introduce

None. All terms come directly from `p521/src/modules/hd/main_impl.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-087515` (`p521_fe_impl_set_int` and valid `x = 0` point handling)

Inspecting `p521/src/field_21x25_impl.h` lines 136-140, `p521/src/group_impl.h`, and `p521/src/p521_impl.h` confirms that `p521_fe_impl_set_int` initializes `r->n[0] = a` and zeroes limbs `1..20`, while point loaders (`secp521r1_pubkey_load`, `p521_eckey_pubkey_parse_packed`) reject `y == 0` (which has no solution on P-521) and accept valid `x = 0` points `(0, +/-sqrt(b))` (`0x00^66` and `0x80 || 0x00^65`).

### 2. Objective Discrepancy in `GRV-072704`

In `graveyard/GRV-072704.md`:
- `pins[0]` (lines 28-33): `path: "p521/src/modules/hd/main_impl.h"`, `lines: "180-198"`, `symbol: "hd_derive_priv intentionally permits t == 0 ..."`
- `pins[1]` (lines 34-39): `path: "p521/src/modules/hd/main_impl.h"`, `lines: "236-254"`, `symbol: "hd_derive_pub mirrors t == 0 acceptance ..."`

Word-boundary searches (`git grep -w hd_derive_priv` and `git grep -w hd_derive_pub`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` return **0** occurrences for both names.
