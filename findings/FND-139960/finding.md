---
id: "FND-139960"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin cites secp521r1_extrakeys.h lines 10-47 past 46-line EOF"
summary: "Record GRV-072391 pins p521/include/secp521r1_extrakeys.h at lines 10-47 under PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, but that file contains only 46 lines (1 lines shorter than the cited end line)."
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
task: "TASK-099829"
lease: "LSE-158946"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line range extends past end-of-file in the pinned C library snapshot without altering elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-072391 pins p521/include/secp521r1_extrakeys.h (blob 8a1ad7a94b38d693fd42cca67d46bd76a3df6a2a) at lines 10-47 under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas p521/include/secp521r1_extrakeys.h at that exact commit has only 46 lines (ending at line 46: #endif /* SECP521R1_EXTRAKEYS_H */), making lines 47-47 nonexistent."
assumptions:
  - "Static line-count and blob verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-072391.md."
evidence: "In upstream/main graveyard/GRV-072391.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/include/secp521r1_extrakeys.h with lines: \"10-47\". Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/include/secp521r1_extrakeys.h yields exactly 46 lines (blob 8a1ad7a94b38d693fd42cca67d46bd76a3df6a2a), ending at line 46; lines 47 through 47 do not exist."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-136363, FND-136409; no prior finding documents the past-EOF p521/include/secp521r1_extrakeys.h pin span in GRV-072391."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_extrakeys.h"
    blob: "8a1ad7a94b38d693fd42cca67d46bd76a3df6a2a"
    lines: "1-46"
    symbol: "secp521r1_extrakeys.h actual file bounds"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_extrakeys.h#L1-L46"
evidence_receipts:
  - claim: "p521/include/secp521r1_extrakeys.h at commit 5576d1da62415864b2046e0e208ad63f89d95258 has 46 lines, so GRV-072391's pin span 10-47 extends 1 lines past EOF."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-count and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-072391"
follow_ups:
  - title: "Clamp GRV-072391 pin on p521/include/secp521r1_extrakeys.h from 10-47 to 1-46"
    question: "Should GRV-072391 clamp its p521/include/secp521r1_extrakeys.h pin end line from 47 to 46 at commit 5576d1da?"
    why: "Lines 47-47 do not exist in p521/include/secp521r1_extrakeys.h (46 lines total), breaking automated span extraction."
    targets: ["IMP-ext-libsecp521r1"]
  - title: "Audit TASK-099829 sibling secp521r1_extrakeys.h pins for past-EOF bounds"
    question: "Do other records linked to TASK-099829 exceed the 46-line EOF of p521/include/secp521r1_extrakeys.h?"
    why: "Checking TASK-099829 sibling secp521r1_extrakeys.h citations avoids recurring past-EOF line ranges."
    targets: ["IMP-ext-libsecp521r1"]
---

## What the text says

A previously merged graveyard record cites a file in the elliptic-curve C library using a line range ending at line 47.

## The issue

At the pinned repository commit, the referenced file contains only 46 lines in total. Lines 47 through 47 do not exist in the file.

## Does it matter

Out-of-bounds line citations and permalinks break automated source-span extraction and weaken audit reproducibility when reviewers verify pinned excerpts against the exact repository revision, though they do not affect elliptic-curve arithmetic or runtime behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range falls within lines 1 through 46 of the file at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-072391.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/include/secp521r1_extrakeys.h` (blob `8a1ad7a94b38d693fd42cca67d46bd76a3df6a2a`)
- **Cited span**: `10-47`
- **Actual file length**: `46` lines (`1` lines shorter than cited end `47`)
