---
id: "FND-139921"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin places p521_scalar_get_b66 at ctime_tests.c:182-197 instead of L449"
summary: "Record GRV-078847 pins p521_scalar_get_b66 at p521/src/ctime_tests.c:182-197 under PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, but p521_scalar_get_b66 does not appear in lines 182-197 and first occurs 252 lines later at line 449."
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
task: "TASK-102728"
lease: "LSE-158909"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line span misses the named symbol by 252 lines without affecting elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-078847 pins symbol p521_scalar_get_b66 at p521/src/ctime_tests.c:182-197 (blob ae2df246c225fc0d39776ca1858ed25c598b32b4) under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas p521_scalar_get_b66 does not occur anywhere in lines 182-197; its first occurrence in p521/src/ctime_tests.c is at line 449 (p521_scalar_get_b66(bad_keys[1], &n_m1);), 252 lines after line 197."
assumptions:
  - "Static source-line verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-078847.md."
evidence: "In upstream/main graveyard/GRV-078847.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/ctime_tests.c lines 182-197 for symbol p521_scalar_get_b66. Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/ctime_tests.c (blob ae2df246c225fc0d39776ca1858ed25c598b32b4) confirms zero occurrences of p521_scalar_get_b66 in lines 182-197; the first occurrence is at line 449 (252 lines later)."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-136363, FND-136409; no prior finding documents the mis-pointed p521_scalar_get_b66 line span in GRV-078847."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "449-454"
    symbol: "p521_scalar_get_b66"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L449-L454"
evidence_receipts:
  - claim: "p521/src/ctime_tests.c at commit 5576d1da62415864b2046e0e208ad63f89d95258 has no occurrence of p521_scalar_get_b66 in lines 182-197; p521_scalar_get_b66 first appears at line 449 (252 lines later)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-span and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-078847"
follow_ups:
  - title: "Retarget GRV-078847 p521_scalar_get_b66 pin in p521/src/ctime_tests.c from 182-197 to L449"
    question: "Should GRV-078847 update its p521/src/ctime_tests.c pin for p521_scalar_get_b66 from lines 182-197 to line 449 at commit 5576d1da?"
    why: "Symbol p521_scalar_get_b66 does not appear in lines 182-197 of p521/src/ctime_tests.c and first occurs 252 lines later at line 449."
    targets: ["IMP-ext-libsecp521r1"]
  - title: "Audit TASK-102728 sibling ctime_tests.c pins for shifted p521_scalar_get_b66 line spans"
    question: "Do other records associated with TASK-102728 cite shifted line spans for p521_scalar_get_b66 in p521/src/ctime_tests.c?"
    why: "Verifying TASK-102728 sibling ctime_tests.c citations prevents recurring mis-pointed symbol spans."
    targets: ["IMP-ext-libsecp521r1"]
---

## What the text says

A previously merged graveyard record pins a named symbol in the elliptic-curve C library to lines 182 through 197.

## The issue

At the pinned repository commit, that symbol does not appear anywhere in lines 182 through 197. Its earliest occurrence in the file is at line 449, which is 252 lines past the end of the cited span.

## Does it matter

Mis-pointed line spans and permalinks break automated excerpt verification and mislead reviewers inspecting the cited code region, though they do not alter elliptic-curve arithmetic or library behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range covers line 449 where the symbol actually appears at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-078847.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/ctime_tests.c` (blob `ae2df246c225fc0d39776ca1858ed25c598b32b4`)
- **Pinned symbol**: `p521_scalar_get_b66`
- **Cited span**: `182-197` (0 occurrences of `p521_scalar_get_b66`)
- **First actual occurrence**: line `449` (`252` lines after line `197`)
