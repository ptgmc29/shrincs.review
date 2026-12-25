---
id: "FND-139863"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin places P521_SCALAR_VERIFY at scalar.h:30-32 instead of L62"
summary: "Record GRV-078859 pins P521_SCALAR_VERIFY at p521/src/scalar.h:30-32 under PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, but P521_SCALAR_VERIFY does not appear in lines 30-32 and first occurs 30 lines later at line 62."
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
task: "TASK-105631"
lease: "LSE-158849"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line span misses the named symbol by 30 lines without affecting elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-078859 pins symbol P521_SCALAR_VERIFY at p521/src/scalar.h:30-32 (blob 164c97e260fc3186ec65b413963686a74d06971b) under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas P521_SCALAR_VERIFY does not occur anywhere in lines 30-32; its first occurrence in p521/src/scalar.h is at line 62 (#define P521_SCALAR_VERIFY(r) p521_scalar_verify(r)), 30 lines after line 32."
assumptions:
  - "Static source-line verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-078859.md."
evidence: "In upstream/main graveyard/GRV-078859.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/scalar.h lines 30-32 for symbol P521_SCALAR_VERIFY. Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/scalar.h (blob 164c97e260fc3186ec65b413963686a74d06971b) confirms zero occurrences of P521_SCALAR_VERIFY in lines 30-32; the first occurrence is at line 62 (30 lines later)."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-136363, FND-136409; no prior finding documents the mis-pointed P521_SCALAR_VERIFY line span in GRV-078859."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar.h"
    blob: "164c97e260fc3186ec65b413963686a74d06971b"
    lines: "62-67"
    symbol: "P521_SCALAR_VERIFY"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar.h#L62-L67"
evidence_receipts:
  - claim: "p521/src/scalar.h at commit 5576d1da62415864b2046e0e208ad63f89d95258 has no occurrence of P521_SCALAR_VERIFY in lines 30-32; P521_SCALAR_VERIFY first appears at line 62 (30 lines later)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-span and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-078859"
follow_ups:
  - title: "Retarget GRV-078859 P521_SCALAR_VERIFY pin in p521/src/scalar.h from 30-32"
    question: "Should GRV-078859 relocate its p521/src/scalar.h pin for P521_SCALAR_VERIFY from lines 30-32 to its actual declaration?"
    why: "P521_SCALAR_VERIFY is absent from lines 30-32 of p521/src/scalar.h at commit 5576d1da."
    targets: ["IMP-ext-libsecp521r1"]
  - title: "Audit TASK-105631 scalar.h header line spans for shifted macro offsets"
    question: "Do other header pins linked to TASK-105631 mis-locate P521_SCALAR_VERIFY in p521/src/scalar.h?"
    why: "Verifying TASK-105631 header spans avoids stale line offsets across scalar.h citations."
    targets: ["IMP-ext-libsecp521r1"]
---

## What the text says

A previously merged graveyard record pins a named symbol in the elliptic-curve C library to lines 30 through 32.

## The issue

At the pinned repository commit, that symbol does not appear anywhere in lines 30 through 32. Its earliest occurrence in the file is at line 62, which is 30 lines past the end of the cited span.

## Does it matter

Mis-pointed line spans and permalinks break automated excerpt verification and mislead reviewers inspecting the cited code region, though they do not alter elliptic-curve arithmetic or library behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range covers line 62 where the symbol actually appears at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-078859.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/scalar.h` (blob `164c97e260fc3186ec65b413963686a74d06971b`)
- **Pinned symbol**: `P521_SCALAR_VERIFY`
- **Cited span**: `30-32` (0 occurrences of `P521_SCALAR_VERIFY`)
- **First actual occurrence**: line `62` (`30` lines after line `32`)
