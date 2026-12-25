---
id: "FND-138938"
type: "finding"
finding_type: "discrepancy"
title: "libshrincs graveyard pin cites wots.c lines 202-253 past 250-line EOF"
summary: "Record GRV-035458 pins src/wots.c at lines 202-253 under PIN-R4-libshrincs commit e33b4a62a686330f68b043e1c75ff70deeb8db71, but that file contains only 250 lines (3 lines shorter than the cited end line)."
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
task: "TASK-935910"
lease: "LSE-155645"
targets:
  - "COD-libshrincs-c-sha256"
  - "IMP-libshrincs"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line range extends past end-of-file in the pinned repository snapshot without altering C implementation or proof soundness."
claim: "Merged graveyard record GRV-035458 pins src/wots.c (blob d0db3c28eadc26b2223f9b7ed020b97979503176) at lines 202-253 under PIN-R4-libshrincs (SHRINCS/libshrincs commit e33b4a62a686330f68b043e1c75ff70deeb8db71), whereas src/wots.c at that exact commit has only 250 lines (ending at line 250: }), making lines 251-253 nonexistent."
assumptions:
  - "Static line-count and blob verification against SHRINCS/libshrincs commit e33b4a62a686330f68b043e1c75ff70deeb8db71 and upstream/main graveyard/GRV-035458.md."
evidence: "In upstream/main graveyard/GRV-035458.md, a PIN-R4-libshrincs pin cites path src/wots.c with lines: \"202-253\". Inspecting git show e33b4a62a686330f68b043e1c75ff70deeb8db71:src/wots.c yields exactly 250 lines (blob d0db3c28eadc26b2223f9b7ed020b97979503176), ending at line 250; lines 251 through 253 do not exist."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-032742, FND-080813, FND-130565; no prior finding documents the past-EOF src/wots.c pin span in GRV-035458."
pins:
  - pin: "PIN-R4-libshrincs"
    path: "src/wots.c"
    blob: "d0db3c28eadc26b2223f9b7ed020b97979503176"
    lines: "1-250"
    symbol: "wots.c actual file bounds"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/src/wots.c#L1-L250"
evidence_receipts:
  - claim: "src/wots.c at commit e33b4a62a686330f68b043e1c75ff70deeb8db71 has 250 lines, so GRV-035458's pin span 202-253 extends 3 lines past EOF."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-count and blob verification only."
links:
  - type: "about"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "GRV-035458"
follow_ups: []
---

## What the text says

A previously merged graveyard record cites a source or proof file in the hash-based signature library using a line range ending at line 253.

## The issue

At the pinned repository commit, the referenced file contains only 250 lines in total. Lines 251 through 253 do not exist in the file.

## Does it matter

Out-of-bounds line citations and permalinks break automated source-span extraction and weaken audit reproducibility when reviewers verify pinned excerpts against the exact repository revision, though they do not affect runtime code or formal proofs.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range falls within lines 1 through 250 of the file at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-035458.md`
- **Pinned commit**: `PIN-R4-libshrincs` (`e33b4a62a686330f68b043e1c75ff70deeb8db71`)
- **Pinned file**: `src/wots.c` (blob `d0db3c28eadc26b2223f9b7ed020b97979503176`)
- **Cited span**: `202-253`
- **Actual file length**: `250` lines (`3` lines shorter than cited end `253`)
