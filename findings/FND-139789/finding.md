---
id: "FND-139789"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin places p521_sc_csub_n at scalar_impl.h:13-15 instead of L90"
summary: "Record GRV-079849 pins p521_sc_csub_n at p521/src/scalar_impl.h:13-15 under PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, but p521_sc_csub_n does not appear in lines 13-15 and first occurs 75 lines later at line 90."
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
task: "TASK-936100"
lease: "LSE-158779"
targets:
  - "IMP-ext-libsecp521r1"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line span misses the named symbol by 75 lines without affecting elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-079849 pins symbol p521_sc_csub_n at p521/src/scalar_impl.h:13-15 (blob 8278df4baf268279963cdadd4825db7f699ccb2d) under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas p521_sc_csub_n does not occur anywhere in lines 13-15; its first occurrence in p521/src/scalar_impl.h is at line 90 (static void p521_sc_csub_n(uint64_t *r, const uint64_t *a, int cond) {), 75 lines after line 15."
assumptions:
  - "Static source-line verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-079849.md."
evidence: "In upstream/main graveyard/GRV-079849.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/scalar_impl.h lines 13-15 for symbol p521_sc_csub_n. Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d) confirms zero occurrences of p521_sc_csub_n in lines 13-15; the first occurrence is at line 90 (75 lines later)."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-136363, FND-136409; no prior finding documents the mis-pointed p521_sc_csub_n line span in GRV-079849."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "90-95"
    symbol: "p521_sc_csub_n"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L90-L95"
evidence_receipts:
  - claim: "p521/src/scalar_impl.h at commit 5576d1da62415864b2046e0e208ad63f89d95258 has no occurrence of p521_sc_csub_n in lines 13-15; p521_sc_csub_n first appears at line 90 (75 lines later)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-span and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-079849"
follow_ups: []
---

## What the text says

A previously merged graveyard record pins a named symbol in the elliptic-curve C library to lines 13 through 15.

## The issue

At the pinned repository commit, that symbol does not appear anywhere in lines 13 through 15. Its earliest occurrence in the file is at line 90, which is 75 lines past the end of the cited span.

## Does it matter

Mis-pointed line spans and permalinks break automated excerpt verification and mislead reviewers inspecting the cited code region, though they do not alter elliptic-curve arithmetic or library behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range covers line 90 where the symbol actually appears at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-079849.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/scalar_impl.h` (blob `8278df4baf268279963cdadd4825db7f699ccb2d`)
- **Pinned symbol**: `p521_sc_csub_n`
- **Cited span**: `13-15` (0 occurrences of `p521_sc_csub_n`)
- **First actual occurrence**: line `90` (`75` lines after line `15`)
