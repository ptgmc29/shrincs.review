---
id: "FND-129966"
type: "finding"
title: "SHAKE256 v4 framing audit cites nonexistent unprefixed v4_write_frame and v4_init in shake256_impl.h"
summary: "An archived libsecp521r1 audit labels p521/src/shake256_impl.h lines 122-141 as 'v4_write_frame and v4_init framing'; neither unprefixed identifier exists in the repository, where those lines define p521_shake256_v4_write_frame and p521_shake256_v4_init."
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
task: "TASK-087373"
lease: "LSE-144599"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-071341 labels p521/src/shake256_impl.h lines 122-141 with nonexistent unprefixed function names v4_write_frame and v4_init (0 occurrences each in the repository); those lines define p521_shake256_v4_write_frame (lines 122-129) and p521_shake256_v4_init (lines 131-141)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "GRV-071341"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/shake256_impl.h"
    blob: "c83552060c21676b6322ce9bc6d93e13d68b273c"
    lines: "122-141"
    symbol: "p521_shake256_v4_write_frame"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/shake256_impl.h#L122-L141"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-071341"
    note: "Archived null-result record attributing p521/src/shake256_impl.h lines 122-141 to nonexistent unprefixed names v4_write_frame and v4_init."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary searches find zero occurrences of v4_write_frame and v4_init. In p521/src/shake256_impl.h (blob c83552060c21676b6322ce9bc6d93e13d68b273c), lines 122-141 define p521_shake256_v4_write_frame and p521_shake256_v4_init."
prior_art: "Checked upstream/main findings (including FND-106146 on COD-ext-libsecp521r1-packed66-encodings and FND-107468 on COD-ext-libsecp521r1-field-safegcd), graveyard records, and GitHub pull requests; those records address different issues and no existing finding or PR reports these nonexistent unprefixed symbols in GRV-071341."
severity_argument: "Informational record discrepancy: p521_shake256_v4_write_frame and p521_shake256_v4_init compile and frame domain tags normally, so there is no library defect, only omitted p521_shake256_ prefixes in the archived review record."
evidence_receipts:
  - claim: "p521/src/shake256_impl.h lines 122-141 define p521_shake256_v4_write_frame and p521_shake256_v4_init; v4_write_frame and v4_init have 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-071341 pin symbol fix to p521_shake256_v4_write_frame and p521_shake256_v4_init"
    question: "Confirm that updating GRV-071341 pins[0] to use the full names p521_shake256_v4_write_frame and p521_shake256_v4_init resolves the unprefixed symbols in GRV-071341."
    why: "Ensures GRV-071341 pins resolve cleanly against p521/src/shake256_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify every v4_init caller passes identical out_len to v4_init and v4_finish"
    question: "Across all callers of p521_shake256_v4_init feeding p521_fe_impl_set_bytes_mod or p521_scalar_set_b66_wide, confirm that the BE64(out_len) argument always matches the exact byte count squeezed in p521_shake256_v4_finish."
    why: "Confirms consistent 66-byte output-length domain separation across all callers."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of `libp521/v4` length-framed domain separation, the first source reference (lines 74-79) labels `p521/src/shake256_impl.h` lines 122-141 with the symbol `v4_write_frame and v4_init framing`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. Neither `v4_write_frame` nor `v4_init` exists as an identifier anywhere in the repository. Lines 122-141 of `p521/src/shake256_impl.h` define `static void p521_shake256_v4_write_frame` (lines 122-129) and `static void p521_shake256_v4_init` (lines 131-141).

## Does it matter

Impact is informational only. Both `p521_shake256_v4_write_frame` and `p521_shake256_v4_init` compile and frame domain tags normally, so library behavior is unaffected, but the nonexistent unprefixed names `v4_write_frame` and `v4_init` break automated symbol lookups against the pinned source tree.

## What would fix it

Replace `v4_write_frame` and `v4_init` with `p521_shake256_v4_write_frame` and `p521_shake256_v4_init` in the archived review record's first source reference.

## Words I introduce

None. All terms come directly from `p521/src/shake256_impl.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-087373` (SHAKE256 output sizing into `p521_fe_impl_set_bytes_mod` and scalar wide reduction)

Inspecting `p521/src/shake256_impl.h` lines 131-145, `p521/src/ecmult_gen_impl.h`, and all `p521_shake256_v4_init` callers confirms:
- `p521/gen_blind/1` uses raw SHAKE256 (starting with ASCII `'p'`, `0x70`) to squeeze 132 bytes (66 bytes into `p521_fe_set_bytes_mod` + 66 bytes into `p521_scalar_set_b66_wide`), which is bytewise disjoint from `libp521/v4` (starting with BE64 length `0x000000000000000a`).
- Every `p521_shake256_v4_init` caller feeding 66-byte scalar wide reduction passes `out_len = 66` (`0x42`) to both `v4_init` and `v4_finish`, preserving exact output-length binding and tag disjointness.

### 2. Objective Discrepancy in `GRV-071341`

In `graveyard/GRV-071341.md`:
- `pins[0]` (lines 74-79): `path: "p521/src/shake256_impl.h"`, `lines: "122-141"`, `symbol: "v4_write_frame and v4_init framing"`

Word-boundary searches (`git grep -w v4_write_frame` and `git grep -w v4_init`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` return **0** occurrences for both names.
