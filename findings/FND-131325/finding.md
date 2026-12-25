---
id: "FND-131325"
type: "finding"
title: "HD private derivation audit cites nonexistent unprefixed hd_derive_priv"
summary: "An archived libsecp521r1 audit labels p521/src/modules/hd/main_impl.h lines 166-184 with 'hd_derive_priv index encoding, hd/hardened v4 init/frames/finish 130 and set_b66_wide'; hd_derive_priv does not exist in the repository (actual: secp521r1_hd_derive_priv)."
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
task: "TASK-088480"
lease: "LSE-146164"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-085564 labels p521/src/modules/hd/main_impl.h lines 166-184 with nonexistent unprefixed function name hd_derive_priv (0 occurrences in the repository); line 139 defines secp521r1_hd_derive_priv."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "GRV-085564"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "139-184"
    symbol: "secp521r1_hd_derive_priv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L139-L184"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "cites"
    target: "GRV-085564"
    note: "Archived null-result record attributing hd/main_impl.h lines 166-184 to nonexistent unprefixed name hd_derive_priv."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of hd_derive_priv. In p521/src/modules/hd/main_impl.h (blob 31370d670de098ffc26d7814324f28f8257b9b87), line 139 defines the enclosing function as secp521r1_hd_derive_priv."
prior_art: "Checked upstream/main findings (including FND-106430, FND-106428, and FND-106146), graveyard records, and GitHub pull requests; those records address different issues and no existing finding or PR reports the nonexistent unprefixed symbol hd_derive_priv in GRV-085564."
severity_argument: "Informational record discrepancy: secp521r1_hd_derive_priv compiles and executes normally, so there is no library defect, only an omitted secp521r1_ prefix in the archived review record."
evidence_receipts:
  - claim: "p521/src/modules/hd/main_impl.h line 139 defines secp521r1_hd_derive_priv; hd_derive_priv has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-085564 pin symbol fix from hd_derive_priv to secp521r1_hd_derive_priv"
    question: "Confirm that updating GRV-085564 pins[0] from hd_derive_priv to secp521r1_hd_derive_priv resolves the unprefixed symbol in GRV-085564."
    why: "Ensures GRV-085564 pins resolve cleanly against p521/src/modules/hd/main_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify 66-byte vs 82B/98B SHAKE256 squeeze trade-off in ecmult_gen_impl.h"
    question: "Confirm how 66-byte p521_scalar_set_b66_wide in ecmult_gen_impl.h lines 155-156 compares against RFC 9380 82B/98B expansion within SHAKE256's 136-byte rate."
    why: "Documents the single-block SHAKE256 squeeze and modular-reduction bias trade-off for blinding scalars."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of HD private key derivation, the first source reference (lines 63-68) labels `p521/src/modules/hd/main_impl.h` lines 166-184 with `hd_derive_priv index encoding, hd/hardened v4 init/frames/finish 130 and set_b66_wide`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The unprefixed identifier `hd_derive_priv` does not exist anywhere in the repository. At line 139 of `p521/src/modules/hd/main_impl.h`, the enclosing function is defined as `secp521r1_hd_derive_priv`.

## Does it matter

Impact is informational only. `secp521r1_hd_derive_priv` compiles and executes normally, so library behavior is unaffected, but the nonexistent unprefixed name `hd_derive_priv` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `hd_derive_priv` with `secp521r1_hd_derive_priv` in the first source reference of the archived review record.

## Words I introduce

None. All terms come directly from `p521/src/modules/hd/main_impl.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-088480` (66-byte `p521_scalar_set_b66_wide` vs RFC 9380 82B/98B under SHAKE256's 136-byte rate)

In `p521/src/ecmult_gen_impl.h` lines 155-156, squeezing 66 bytes (528 bits) for `p521_scalar_set_b66_wide` fits inside a single 136-byte SHAKE256 permutation block just like 82-byte or 98-byte RFC 9380 wide expansion, avoiding a second Keccak permutation while trading the extra statistical-distance margin of 82B/98B reduction against a smaller stack buffer for internal blinding.

### 2. Objective Discrepancy in `GRV-085564`

In `graveyard/GRV-085564.md`:
- `pins[0]` (lines 63-68): `path: "p521/src/modules/hd/main_impl.h"`, `lines: "166-184"`, `symbol: "hd_derive_priv index encoding, hd/hardened v4 init/frames/finish 130 and set_b66_wide"`

Word-boundary search (`git grep -w hd_derive_priv`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences.
