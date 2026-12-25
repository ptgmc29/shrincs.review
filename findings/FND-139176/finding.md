---
id: "FND-139176"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin places P521_GE_VERIFY at group_impl.h:34-40 instead of L65"
summary: "Record GRV-086480 pins P521_GE_VERIFY at p521/src/group_impl.h:34-40 under PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, but P521_GE_VERIFY does not appear in lines 34-40 and first occurs 25 lines later at line 65."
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
task: "TASK-936157"
lease: "LSE-155878"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line span misses the named symbol by 25 lines without affecting elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-086480 pins symbol P521_GE_VERIFY at p521/src/group_impl.h:34-40 (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas P521_GE_VERIFY does not occur anywhere in lines 34-40; its first occurrence in p521/src/group_impl.h is at line 65 (P521_GE_VERIFY(r);), 25 lines after line 40."
assumptions:
  - "Static source-line verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-086480.md."
evidence: "In upstream/main graveyard/GRV-086480.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/group_impl.h lines 34-40 for symbol P521_GE_VERIFY. Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) confirms zero occurrences of P521_GE_VERIFY in lines 34-40; the first occurrence is at line 65 (25 lines later)."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-107468, FND-136363, FND-136409; no prior finding documents the mis-pointed P521_GE_VERIFY line span in GRV-086480."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "65-70"
    symbol: "P521_GE_VERIFY"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L65-L70"
evidence_receipts:
  - claim: "p521/src/group_impl.h at commit 5576d1da62415864b2046e0e208ad63f89d95258 has no occurrence of P521_GE_VERIFY in lines 34-40; P521_GE_VERIFY first appears at line 65 (25 lines later)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-span and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-086480"
follow_ups: []
---

## What the text says

A previously merged graveyard record pins a named symbol in the elliptic-curve C library to lines 34 through 40.

## The issue

At the pinned repository commit, that symbol does not appear anywhere in lines 34 through 40. Its earliest occurrence in the file is at line 65, which is 25 lines past the end of the cited span.

## Does it matter

Mis-pointed line spans and permalinks break automated excerpt verification and mislead reviewers inspecting the cited code region, though they do not alter elliptic-curve arithmetic or library behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range covers line 65 where the symbol actually appears at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-086480.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/group_impl.h` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`)
- **Pinned symbol**: `P521_GE_VERIFY`
- **Cited span**: `34-40` (0 occurrences of `P521_GE_VERIFY`)
- **First actual occurrence**: line `65` (`25` lines after line `40`)
