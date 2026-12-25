---
id: "FND-139851"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin places P521_SCALAR_VERIFY at scalar_impl.h:73-86 instead of L159"
summary: "Record GRV-078948 pins P521_SCALAR_VERIFY at p521/src/scalar_impl.h:73-86 under PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, but P521_SCALAR_VERIFY does not appear in lines 73-86 and first occurs 73 lines later at line 159."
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
task: "TASK-108088"
lease: "LSE-158841"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line span misses the named symbol by 73 lines without affecting elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-078948 pins symbol P521_SCALAR_VERIFY at p521/src/scalar_impl.h:73-86 (blob 8278df4baf268279963cdadd4825db7f699ccb2d) under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas P521_SCALAR_VERIFY does not occur anywhere in lines 73-86; its first occurrence in p521/src/scalar_impl.h is at line 159 (P521_SCALAR_VERIFY(a);), 73 lines after line 86."
assumptions:
  - "Static source-line verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-078948.md."
evidence: "In upstream/main graveyard/GRV-078948.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/scalar_impl.h lines 73-86 for symbol P521_SCALAR_VERIFY. Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d) confirms zero occurrences of P521_SCALAR_VERIFY in lines 73-86; the first occurrence is at line 159 (73 lines later)."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-106146, FND-136363, FND-136409; no prior finding documents the mis-pointed P521_SCALAR_VERIFY line span in GRV-078948."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "159-164"
    symbol: "P521_SCALAR_VERIFY"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L159-L164"
evidence_receipts:
  - claim: "p521/src/scalar_impl.h at commit 5576d1da62415864b2046e0e208ad63f89d95258 has no occurrence of P521_SCALAR_VERIFY in lines 73-86; P521_SCALAR_VERIFY first appears at line 159 (73 lines later)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-span and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-078948"
follow_ups:
  - title: "Retarget GRV-078948 P521_SCALAR_VERIFY pin in p521/src/scalar_impl.h from 73-86"
    question: "Should GRV-078948 move its p521/src/scalar_impl.h pin for P521_SCALAR_VERIFY off lines 73-86 to its actual occurrence?"
    why: "P521_SCALAR_VERIFY does not appear in lines 73-86 of p521/src/scalar_impl.h at commit 5576d1da."
    targets: ["IMP-ext-libsecp521r1"]
  - title: "Verify TASK-108088 scalar_impl.h macro pin coordinates across sibling GRVs"
    question: "Do sibling graveyard records scoped to TASK-108088 mis-point P521_SCALAR_VERIFY in p521/src/scalar_impl.h?"
    why: "Checking TASK-108088 macro pins keeps scalar verification references accurate."
    targets: ["IMP-ext-libsecp521r1"]
---

## What the text says

A previously merged graveyard record pins a named symbol in the elliptic-curve C library to lines 73 through 86.

## The issue

At the pinned repository commit, that symbol does not appear anywhere in lines 73 through 86. Its earliest occurrence in the file is at line 159, which is 73 lines past the end of the cited span.

## Does it matter

Mis-pointed line spans and permalinks break automated excerpt verification and mislead reviewers inspecting the cited code region, though they do not alter elliptic-curve arithmetic or library behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range covers line 159 where the symbol actually appears at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-078948.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/scalar_impl.h` (blob `8278df4baf268279963cdadd4825db7f699ccb2d`)
- **Pinned symbol**: `P521_SCALAR_VERIFY`
- **Cited span**: `73-86` (0 occurrences of `P521_SCALAR_VERIFY`)
- **First actual occurrence**: line `159` (`73` lines after line `86`)
