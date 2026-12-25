---
id: "FND-139973"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin places p521_ecmult at p521_impl.h:857-874 instead of L885"
summary: "Record GRV-081260 pins p521_ecmult at p521/src/p521_impl.h:857-874 under PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, but p521_ecmult does not appear anywhere in lines 857-874 (closest occurrence is 11 lines away; first occurrence at line 885)."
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
task: "TASK-099837"
lease: "LSE-158959"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line span misses the named symbol by 11 lines without affecting elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-081260 pins symbol p521_ecmult at p521/src/p521_impl.h:857-874 (blob 96863a2cd061c76388cd4fe181b1edc6cbefa648) under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas p521_ecmult does not occur anywhere in lines 857-874; the closest occurrence in p521/src/p521_impl.h is 11 lines away (first occurrence at line 885: p521_ecmult(&rj, &pj, &neg_e, s);)."
assumptions:
  - "Static source-line verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-081260.md."
evidence: "In upstream/main graveyard/GRV-081260.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/p521_impl.h lines 857-874 for symbol p521_ecmult. Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/p521_impl.h (blob 96863a2cd061c76388cd4fe181b1edc6cbefa648) confirms zero occurrences of p521_ecmult in lines 857-874; the nearest occurrence is 11 lines away (first at line 885)."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-106146, FND-136363, FND-136409; no prior finding documents the mis-pointed p521_ecmult line span in GRV-081260."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "885-890"
    symbol: "p521_ecmult"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L885-L890"
evidence_receipts:
  - claim: "p521/src/p521_impl.h at commit 5576d1da62415864b2046e0e208ad63f89d95258 has no occurrence of p521_ecmult in lines 857-874; the nearest occurrence is 11 lines away (first at line 885)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-span and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-081260"
follow_ups:
  - title: "Retarget GRV-081260 p521_ecmult pin in p521/src/p521_impl.h from 857-874 to L885"
    question: "Should GRV-081260 update its p521/src/p521_impl.h pin for p521_ecmult from lines 857-874 to cover line 885 at commit 5576d1da?"
    why: "Symbol p521_ecmult does not appear in lines 857-874 of p521/src/p521_impl.h (nearest occurrence is 11 lines away)."
    targets: ["IMP-ext-libsecp521r1"]
  - title: "Audit TASK-099837 sibling p521_impl.h pins for shifted p521_ecmult line spans"
    question: "Do other records associated with TASK-099837 cite shifted line spans for p521_ecmult in p521/src/p521_impl.h?"
    why: "Verifying TASK-099837 sibling p521_impl.h citations prevents recurring mis-pointed symbol spans."
    targets: ["IMP-ext-libsecp521r1"]
---

## What the text says

A previously merged graveyard record pins a named symbol in the elliptic-curve C library to lines 857 through 874.

## The issue

At the pinned repository commit, that symbol does not appear anywhere in lines 857 through 874. The closest occurrence of the symbol in the file is 11 lines away (with its first occurrence at line 885).

## Does it matter

Mis-pointed line spans and permalinks break automated excerpt verification and mislead reviewers inspecting the cited code region, though they do not alter elliptic-curve arithmetic or library behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range covers line 885 where the symbol actually appears at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-081260.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/p521_impl.h` (blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`)
- **Pinned symbol**: `p521_ecmult`
- **Cited span**: `857-874` (0 occurrences of `p521_ecmult`)
- **Nearest occurrence distance**: `11` lines (first occurrence at line `885`)
