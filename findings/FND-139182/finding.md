---
id: "FND-139182"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin cites secp521r1.h lines 65-72 past 71-line EOF"
summary: "Record GRV-085915 pins p521/src/curves/secp521r1.h at lines 65-72 under PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, but that file contains only 71 lines (1 lines shorter than the cited end line)."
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
task: "TASK-936156"
lease: "LSE-155884"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line range extends past end-of-file in the pinned C library snapshot without altering elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-085915 pins p521/src/curves/secp521r1.h (blob 76a696973965b6a16b1ebf3c4aab824aba6760aa) at lines 65-72 under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas p521/src/curves/secp521r1.h at that exact commit has only 71 lines (ending at line 71: #endif /* P521_CURVE_SECP521R1_H */), making lines 72-72 nonexistent."
assumptions:
  - "Static line-count and blob verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-085915.md."
evidence: "In upstream/main graveyard/GRV-085915.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/curves/secp521r1.h with lines: \"65-72\". Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/curves/secp521r1.h yields exactly 71 lines (blob 76a696973965b6a16b1ebf3c4aab824aba6760aa), ending at line 71; lines 72 through 72 do not exist."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-136363, FND-136409; no prior finding documents the past-EOF p521/src/curves/secp521r1.h pin span in GRV-085915."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "1-71"
    symbol: "secp521r1.h actual file bounds"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L1-L71"
evidence_receipts:
  - claim: "p521/src/curves/secp521r1.h at commit 5576d1da62415864b2046e0e208ad63f89d95258 has 71 lines, so GRV-085915's pin span 65-72 extends 1 lines past EOF."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-count and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-085915"
follow_ups: []
---

## What the text says

A previously merged graveyard record cites a file in the elliptic-curve C library using a line range ending at line 72.

## The issue

At the pinned repository commit, the referenced file contains only 71 lines in total. Lines 72 through 72 do not exist in the file.

## Does it matter

Out-of-bounds line citations and permalinks break automated source-span extraction and weaken audit reproducibility when reviewers verify pinned excerpts against the exact repository revision, though they do not affect elliptic-curve arithmetic or runtime behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range falls within lines 1 through 71 of the file at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-085915.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/curves/secp521r1.h` (blob `76a696973965b6a16b1ebf3c4aab824aba6760aa`)
- **Cited span**: `65-72`
- **Actual file length**: `71` lines (`1` lines shorter than cited end `72`)
