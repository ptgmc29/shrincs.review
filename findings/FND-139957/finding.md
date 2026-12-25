---
id: "FND-139957"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin places p521_scalar_inverse at ctime_tests.c:44-57 instead of L109"
summary: "Record GRV-075836 pins p521_scalar_inverse at p521/src/ctime_tests.c:44-57 under PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, but p521_scalar_inverse does not appear in lines 44-57 and first occurs 52 lines later at line 109."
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
task: "TASK-099828"
lease: "LSE-158943"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line span misses the named symbol by 52 lines without affecting elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-075836 pins symbol p521_scalar_inverse at p521/src/ctime_tests.c:44-57 (blob ae2df246c225fc0d39776ca1858ed25c598b32b4) under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas p521_scalar_inverse does not occur anywhere in lines 44-57; its first occurrence in p521/src/ctime_tests.c is at line 109 (p521_scalar_inverse(&r, &a);), 52 lines after line 57."
assumptions:
  - "Static source-line verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-075836.md."
evidence: "In upstream/main graveyard/GRV-075836.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/ctime_tests.c lines 44-57 for symbol p521_scalar_inverse. Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/ctime_tests.c (blob ae2df246c225fc0d39776ca1858ed25c598b32b4) confirms zero occurrences of p521_scalar_inverse in lines 44-57; the first occurrence is at line 109 (52 lines later)."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-106146, FND-136363, FND-136409; no prior finding documents the mis-pointed p521_scalar_inverse line span in GRV-075836."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "109-114"
    symbol: "p521_scalar_inverse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L109-L114"
evidence_receipts:
  - claim: "p521/src/ctime_tests.c at commit 5576d1da62415864b2046e0e208ad63f89d95258 has no occurrence of p521_scalar_inverse in lines 44-57; p521_scalar_inverse first appears at line 109 (52 lines later)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-span and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-075836"
follow_ups:
  - title: "Retarget GRV-075836 p521_scalar_inverse pin in p521/src/ctime_tests.c from 44-57 to L109"
    question: "Should GRV-075836 update its p521/src/ctime_tests.c pin for p521_scalar_inverse from lines 44-57 to cover line 109 at commit 5576d1da?"
    why: "Symbol p521_scalar_inverse does not appear in lines 44-57 of p521/src/ctime_tests.c and first occurs 52 lines later at line 109."
    targets: ["IMP-ext-libsecp521r1"]
  - title: "Audit TASK-099828 sibling ctime_tests.c pins for shifted p521_scalar_inverse line spans"
    question: "Do other records associated with TASK-099828 cite shifted line spans for p521_scalar_inverse in p521/src/ctime_tests.c?"
    why: "Verifying TASK-099828 sibling ctime_tests.c citations prevents recurring mis-pointed symbol spans."
    targets: ["IMP-ext-libsecp521r1"]
---

## What the text says

A previously merged graveyard record pins a named symbol in the elliptic-curve C library to lines 44 through 57.

## The issue

At the pinned repository commit, that symbol does not appear anywhere in lines 44 through 57. Its earliest occurrence in the file is at line 109, which is 52 lines past the end of the cited span.

## Does it matter

Mis-pointed line spans and permalinks break automated excerpt verification and mislead reviewers inspecting the cited code region, though they do not alter elliptic-curve arithmetic or library behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range covers line 109 where the symbol actually appears at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-075836.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/ctime_tests.c` (blob `ae2df246c225fc0d39776ca1858ed25c598b32b4`)
- **Pinned symbol**: `p521_scalar_inverse`
- **Cited span**: `44-57` (0 occurrences of `p521_scalar_inverse`)
- **First actual occurrence**: line `109` (`52` lines after line `57`)
