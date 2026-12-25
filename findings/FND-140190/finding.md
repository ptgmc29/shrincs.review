---
id: "FND-140190"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin places p521_fe_negate at field_impl.h:196-205 instead of L32"
summary: "Record GRV-087558 pins p521_fe_negate at p521/src/field_impl.h:196-205 under PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, but p521_fe_negate does not appear anywhere in lines 196-205 (closest occurrence is 137 lines away; first occurrence at line 32)."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-101872"
lease: "LSE-159182"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line span misses the named symbol by 137 lines without affecting elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-087558 pins symbol p521_fe_negate at p521/src/field_impl.h:196-205 (blob 9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46) under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas p521_fe_negate does not occur anywhere in lines 196-205; the closest occurrence in p521/src/field_impl.h is 137 lines away (first occurrence at line 32: p521_fe_negate(&na, a, 1);)."
assumptions:
  - "Static source-line verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-087558.md."
evidence: "In upstream/main graveyard/GRV-087558.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/field_impl.h lines 196-205 for symbol p521_fe_negate. Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/field_impl.h (blob 9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46) confirms zero occurrences of p521_fe_negate in lines 196-205; the nearest occurrence is 137 lines away (first at line 32)."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-136363, FND-136409; no prior finding documents the mis-pointed p521_fe_negate line span in GRV-087558."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "32-37"
    symbol: "p521_fe_negate"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L32-L37"
evidence_receipts:
  - claim: "p521/src/field_impl.h at commit 5576d1da62415864b2046e0e208ad63f89d95258 has no occurrence of p521_fe_negate in lines 196-205; the nearest occurrence is 137 lines away (first at line 32)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-span and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-087558"
follow_ups:
  - title: "Retarget GRV-087558 p521_fe_negate pin in p521/src/field_impl.h from 196-205 to L32"
    question: "Should GRV-087558 update its p521/src/field_impl.h pin for p521_fe_negate from lines 196-205 to line 32 at commit 5576d1da?"
    why: "Symbol p521_fe_negate does not appear in lines 196-205 of p521/src/field_impl.h (nearest occurrence is 137 lines away)."
    targets: ["IMP-ext-libsecp521r1"]
  - title: "Audit TASK-101872 sibling field_impl.h pins for shifted p521_fe_negate line spans"
    question: "Do other records associated with TASK-101872 cite shifted line spans for p521_fe_negate in p521/src/field_impl.h?"
    why: "Verifying TASK-101872 sibling field_impl.h citations prevents recurring mis-pointed symbol spans."
    targets: ["IMP-ext-libsecp521r1"]
---

## What the text says

A previously merged graveyard record pins a named symbol in the elliptic-curve C library to lines 196 through 205.

## The issue

At the pinned repository commit, that symbol does not appear anywhere in lines 196 through 205. The closest occurrence of the symbol in the file is 137 lines away (with its first occurrence at line 32).

## Does it matter

Mis-pointed line spans and permalinks break automated excerpt verification and mislead reviewers inspecting the cited code region, though they do not alter elliptic-curve arithmetic or library behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range covers line 32 where the symbol actually appears at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-087558.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/field_impl.h` (blob `9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46`)
- **Pinned symbol**: `p521_fe_negate`
- **Cited span**: `196-205` (0 occurrences of `p521_fe_negate`)
- **Nearest occurrence distance**: `137` lines (first occurrence at line `32`)
