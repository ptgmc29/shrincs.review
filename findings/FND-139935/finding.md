---
id: "FND-139935"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin places P521_GE_VERIFY at group_impl.h:33-49 instead of L65"
summary: "Record GRV-077870 pins P521_GE_VERIFY at p521/src/group_impl.h:33-49 under PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, but P521_GE_VERIFY does not appear in lines 33-49 and first occurs 16 lines later at line 65."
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
task: "TASK-102725"
lease: "LSE-158921"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line span misses the named symbol by 16 lines without affecting elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-077870 pins symbol P521_GE_VERIFY at p521/src/group_impl.h:33-49 (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas P521_GE_VERIFY does not occur anywhere in lines 33-49; its first occurrence in p521/src/group_impl.h is at line 65 (P521_GE_VERIFY(r);), 16 lines after line 49."
assumptions:
  - "Static source-line verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-077870.md."
evidence: "In upstream/main graveyard/GRV-077870.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/group_impl.h lines 33-49 for symbol P521_GE_VERIFY. Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) confirms zero occurrences of P521_GE_VERIFY in lines 33-49; the first occurrence is at line 65 (16 lines later)."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-136363, FND-136409; no prior finding documents the mis-pointed P521_GE_VERIFY line span in GRV-077870."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "65-70"
    symbol: "P521_GE_VERIFY"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L65-L70"
evidence_receipts:
  - claim: "p521/src/group_impl.h at commit 5576d1da62415864b2046e0e208ad63f89d95258 has no occurrence of P521_GE_VERIFY in lines 33-49; P521_GE_VERIFY first appears at line 65 (16 lines later)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-span and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-077870"
follow_ups:
  - title: "Retarget GRV-077870 P521_GE_VERIFY pin in p521/src/group_impl.h from 33-49 to L65"
    question: "Should GRV-077870 update its p521/src/group_impl.h pin for P521_GE_VERIFY from lines 33-49 to line 65 at commit 5576d1da?"
    why: "Symbol P521_GE_VERIFY does not appear in lines 33-49 of p521/src/group_impl.h and first occurs 16 lines later at line 65."
    targets: ["IMP-ext-libsecp521r1"]
  - title: "Audit TASK-102725 sibling group_impl.h pins for shifted P521_GE_VERIFY line spans"
    question: "Do other records associated with TASK-102725 cite shifted line spans for P521_GE_VERIFY in p521/src/group_impl.h?"
    why: "Verifying TASK-102725 sibling group_impl.h citations prevents recurring mis-pointed symbol spans."
    targets: ["IMP-ext-libsecp521r1"]
---

## What the text says

A previously merged graveyard record pins a named symbol in the elliptic-curve C library to lines 33 through 49.

## The issue

At the pinned repository commit, that symbol does not appear anywhere in lines 33 through 49. Its earliest occurrence in the file is at line 65, which is 16 lines past the end of the cited span.

## Does it matter

Mis-pointed line spans and permalinks break automated excerpt verification and mislead reviewers inspecting the cited code region, though they do not alter elliptic-curve arithmetic or library behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range covers line 65 where the symbol actually appears at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-077870.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/group_impl.h` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`)
- **Pinned symbol**: `P521_GE_VERIFY`
- **Cited span**: `33-49` (0 occurrences of `P521_GE_VERIFY`)
- **First actual occurrence**: line `65` (`16` lines after line `49`)
