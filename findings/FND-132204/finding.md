---
id: "FND-132204"
type: "finding"
title: "Jacobian homogeneity audit cites nonexistent unprefixed double_var"
summary: "An archived libsecp521r1 audit labels p521/src/group_impl.h lines 461-584 with 'double_var and add_var branch on infinity before reading z'; double_var does not exist in the repository (actual: p521_gej_double_var)."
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
task: "TASK-097591"
lease: "LSE-147044"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-082912 labels p521/src/group_impl.h lines 461-584 with nonexistent unprefixed function name double_var (0 occurrences in the repository); line 522 defines p521_gej_double_var."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "GRV-082912"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "461-584"
    symbol: "p521_gej_double_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L461-L584"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-082912"
    note: "Archived null-result record attributing group_impl.h line 522 to nonexistent unprefixed name double_var."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of double_var. In p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7), line 522 defines p521_gej_double_var."
prior_art: "Checked upstream/main findings (including FND-106430, FND-106428, FND-106146, and FND-107468), graveyard records, and GitHub pull requests; those records address different issues and no existing finding or PR reports the nonexistent unprefixed symbol double_var in GRV-082912."
severity_argument: "Informational record discrepancy: p521_gej_double_var compiles and executes normally inside group_impl.h, so there is no library defect, only an omitted p521_gej_ prefix in the archived review record."
evidence_receipts:
  - claim: "p521/src/group_impl.h line 522 defines p521_gej_double_var; double_var has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-082912 pin symbol fix from double_var to p521_gej_double_var"
    question: "Confirm that updating GRV-082912 pins[3] from double_var to p521_gej_double_var resolves the unprefixed symbol in GRV-082912."
    why: "Ensures GRV-082912 pins resolve cleanly against p521/src/group_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify pass-2 carry invariant in 9x58 p521_fe_impl_normalize"
    question: "Confirm that VERIFY_CHECK((t8 >> 57) == x) holds in pass 2 of p521_fe_impl_normalize for all valid input magnitudes."
    why: "Confirms canonical 9x58 reduction invariant under VERIFY builds."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of Jacobian infinity handling and homogeneity, the fourth source reference (lines 132-137) labels `p521/src/group_impl.h` lines 461-584 with `gej double copies flag and is homogeneous (z=y*z); double_var and add_var branch on infinity before reading z`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The unprefixed identifier `double_var` does not exist anywhere in the repository. At line 522 of `p521/src/group_impl.h`, the function is defined as `p521_gej_double_var`.

## Does it matter

Impact is informational only. `p521_gej_double_var` compiles and executes normally, so library behavior is unaffected, but the nonexistent unprefixed name `double_var` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `double_var` with `p521_gej_double_var` (and `add_var` with `p521_gej_add_var`) in the fourth source reference of the archived review record.

## Words I introduce

None. All terms come directly from `p521/src/group_impl.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-097591` (`VERIFY_CHECK((t8 >> 57) == x)` in `p521_fe_impl_normalize`)

In `p521/src/field_9x58_impl.h`, after pass 1 reduces `t0..t7 < 2^58` and `t8 < 2^57`, adding `x` (which is `1` iff the value equals `p = 2^521 - 1`, else `0`) propagates a carry of `1` out of `t8 >> 57` if and only if `x == 1`, so `(t8 >> 57) == x` always holds.

### 2. Objective Discrepancy in `GRV-082912`

In `graveyard/GRV-082912.md`:
- `pins[3]` (lines 132-137): `path: "p521/src/group_impl.h"`, `lines: "461-584"`, `symbol: "gej double copies flag and is homogeneous (z=y*z); double_var and add_var branch on infinity before reading z"`

Word-boundary search (`git grep -w double_var`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences.
