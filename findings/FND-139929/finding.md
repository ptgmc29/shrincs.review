---
id: "FND-139929"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin places p521_fe_sqrt at field.h:50-77 instead of L113"
summary: "Record GRV-078023 pins p521_fe_sqrt at p521/src/field.h:50-77 under PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, but p521_fe_sqrt does not appear in lines 50-77 and first occurs 36 lines later at line 113."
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
task: "TASK-102726"
lease: "LSE-158915"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line span misses the named symbol by 36 lines without affecting elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-078023 pins symbol p521_fe_sqrt at p521/src/field.h:50-77 (blob efe0d041af7df28dacd3845e060377612aa9033d) under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas p521_fe_sqrt does not occur anywhere in lines 50-77; its first occurrence in p521/src/field.h is at line 113 (static int p521_fe_sqrt(p521_fe * SECP256K1_RESTRICT r, const p521_fe ), 36 lines after line 77."
assumptions:
  - "Static source-line verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-078023.md."
evidence: "In upstream/main graveyard/GRV-078023.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/field.h lines 50-77 for symbol p521_fe_sqrt. Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/field.h (blob efe0d041af7df28dacd3845e060377612aa9033d) confirms zero occurrences of p521_fe_sqrt in lines 50-77; the first occurrence is at line 113 (36 lines later)."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-136363, FND-136409; no prior finding documents the mis-pointed p521_fe_sqrt line span in GRV-078023."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "113-118"
    symbol: "p521_fe_sqrt"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field.h#L113-L118"
evidence_receipts:
  - claim: "p521/src/field.h at commit 5576d1da62415864b2046e0e208ad63f89d95258 has no occurrence of p521_fe_sqrt in lines 50-77; p521_fe_sqrt first appears at line 113 (36 lines later)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-span and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-078023"
follow_ups:
  - title: "Retarget GRV-078023 p521_fe_sqrt pin in p521/src/field.h from 50-77 to L113"
    question: "Should GRV-078023 update its p521/src/field.h pin for p521_fe_sqrt from lines 50-77 to line 113 at commit 5576d1da?"
    why: "Symbol p521_fe_sqrt does not appear in lines 50-77 of p521/src/field.h and first occurs 36 lines later at line 113."
    targets: ["IMP-ext-libsecp521r1"]
  - title: "Audit TASK-102726 sibling field.h pins for shifted p521_fe_sqrt line spans"
    question: "Do other records associated with TASK-102726 cite shifted line spans for p521_fe_sqrt in p521/src/field.h?"
    why: "Verifying TASK-102726 sibling field.h citations prevents recurring mis-pointed symbol spans."
    targets: ["IMP-ext-libsecp521r1"]
---

## What the text says

A previously merged graveyard record pins a named symbol in the elliptic-curve C library to lines 50 through 77.

## The issue

At the pinned repository commit, that symbol does not appear anywhere in lines 50 through 77. Its earliest occurrence in the file is at line 113, which is 36 lines past the end of the cited span.

## Does it matter

Mis-pointed line spans and permalinks break automated excerpt verification and mislead reviewers inspecting the cited code region, though they do not alter elliptic-curve arithmetic or library behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range covers line 113 where the symbol actually appears at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-078023.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/field.h` (blob `efe0d041af7df28dacd3845e060377612aa9033d`)
- **Pinned symbol**: `p521_fe_sqrt`
- **Cited span**: `50-77` (0 occurrences of `p521_fe_sqrt`)
- **First actual occurrence**: line `113` (`36` lines after line `77`)
