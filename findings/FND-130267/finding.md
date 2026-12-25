---
id: "FND-130267"
type: "finding"
title: "Zeroed-pubkey audit cites nonexistent unprefixed type fe_storage in group.h"
summary: "An archived libsecp521r1 audit labels p521/src/group.h lines 12-32 with 'p521_ge_storage {fe_storage x, y}'; fe_storage does not exist in the repository, where p521_ge_storage uses p521_fe_storage."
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
task: "TASK-087531"
lease: "LSE-144899"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-075381 labels p521/src/group.h lines 12-32 with nonexistent unprefixed type name fe_storage (0 occurrences in the repository); p521_ge_storage declares fields of type p521_fe_storage."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "GRV-075381"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group.h"
    blob: "ea63f532c92c0a352832d950a1f1f738dd79a781"
    lines: "12-32"
    symbol: "p521_ge_storage"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group.h#L12-L32"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-075381"
    note: "Archived null-result record attributing group.h lines 12-32 to nonexistent unprefixed type fe_storage."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of fe_storage. In p521/src/group.h (blob ea63f532c92c0a352832d950a1f1f738dd79a781), p521_ge_storage uses p521_fe_storage."
prior_art: "Checked upstream/main findings (including FND-106428 on COD-ext-libsecp521r1-schnorr-nonces-protections), graveyard records, and GitHub pull requests; FND-106428 addresses a different issue and no existing finding or PR reports the nonexistent unprefixed symbol fe_storage in GRV-075381."
severity_argument: "Informational record discrepancy: p521_ge_storage and p521_fe_storage compile normally, so there is no library defect, only an omitted p521_ prefix in the archived review record."
evidence_receipts:
  - claim: "p521/src/group.h lines 12-32 define p521_ge_storage using p521_fe_storage; fe_storage has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-075381 pin symbol fix from fe_storage to p521_fe_storage"
    question: "Confirm that updating GRV-075381 pins[5] from fe_storage to p521_fe_storage resolves the unprefixed type name in GRV-075381."
    why: "Ensures GRV-075381 pins resolve cleanly against p521/src/group.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify secp521r1_ec_pubkey_combine omits Qj and Q clearing strictly under public-input contract"
    question: "In p521/src/p521_impl.h lines 762-785, confirm that omitting p521_gej_clear(&Qj) and p521_ge_clear(&Q) matches upstream libsecp256k1 because pubkey_combine operates strictly on public keys."
    why: "Clarifies public-only stack-clearing policy in secp521r1_ec_pubkey_combine."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of zeroed public key rejection, the sixth source reference (lines 57-62) labels `p521/src/group.h` lines 12-32 with `p521_ge {x, y, infinity}, p521_gej {x, y, z, infinity}, P521_GEJ_CONST_INFINITY zero coords with flag 1, p521_ge_storage {fe_storage x, y}`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The unprefixed type name `fe_storage` does not exist anywhere in the repository. In `p521/src/group.h` lines 12-32, `p521_ge_storage` declares its `x` and `y` fields with type `p521_fe_storage`.

## Does it matter

Impact is informational only. Both `p521_ge_storage` and `p521_fe_storage` compile normally, so library behavior is unaffected, but the nonexistent unprefixed type name `fe_storage` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `fe_storage` with `p521_fe_storage` in the archived review record's sixth source reference.

## Words I introduce

None. All terms come directly from `p521/src/group.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-087531` (`secp521r1_ec_pubkey_combine` omitting `Qj`/`Q` clearing at `p521/src/p521_impl.h:762-785`)

Inspecting `p521/src/p521_impl.h` lines 762-785 confirms that `secp521r1_ec_pubkey_combine` takes strictly public `secp521r1_pubkey` inputs (and uses variable-time `p521_gej_add_ge_var` and `p521_ge_set_gej_var`), so omitting `p521_gej_clear(&Qj)` and `p521_ge_clear(&Q)` follows the same public-input contract as upstream `libsecp256k1`.

### 2. Objective Discrepancy in `GRV-075381`

In `graveyard/GRV-075381.md`:
- `pins[5]` (lines 57-62): `path: "p521/src/group.h"`, `lines: "12-32"`, `symbol: "... p521_ge_storage {fe_storage x, y}"`

Word-boundary search (`git grep -w fe_storage`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences.
