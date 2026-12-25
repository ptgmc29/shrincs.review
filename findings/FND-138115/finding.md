---
id: "FND-138115"
type: "finding"
finding_type: "discrepancy"
title: "libshrincs graveyard pin cites thash.c lines 44-80 past 76-line EOF"
summary: "Record GRV-047659 pins src/thash.c at lines 44-80 under PIN-R4-libshrincs commit e33b4a62a686330f68b043e1c75ff70deeb8db71, but that file contains only 76 lines (4 lines shorter than the cited end line)."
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
task: "TASK-935906"
lease: "LSE-154696"
targets:
  - "COD-libshrincs-c-sha256"
  - "IMP-libshrincs"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line range extends past end-of-file in the pinned repository snapshot without altering C implementation or proof soundness."
claim: "Merged graveyard record GRV-047659 pins src/thash.c (blob 6a8ec13a6345620d144a56056629e4587ce85068) at lines 44-80 under PIN-R4-libshrincs (SHRINCS/libshrincs commit e33b4a62a686330f68b043e1c75ff70deeb8db71), whereas src/thash.c at that exact commit has only 76 lines (ending at line 76: }), making lines 77-80 nonexistent."
assumptions:
  - "Static line-count and blob verification against SHRINCS/libshrincs commit e33b4a62a686330f68b043e1c75ff70deeb8db71 and upstream/main graveyard/GRV-047659.md."
evidence: "In upstream/main graveyard/GRV-047659.md, a PIN-R4-libshrincs pin cites path src/thash.c with lines: \"44-80\". Inspecting git show e33b4a62a686330f68b043e1c75ff70deeb8db71:src/thash.c yields exactly 76 lines (blob 6a8ec13a6345620d144a56056629e4587ce85068), ending at line 76; lines 77 through 80 do not exist."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-032742, FND-080813, FND-130565; no prior finding documents the past-EOF src/thash.c pin span in GRV-047659."
pins:
  - pin: "PIN-R4-libshrincs"
    path: "src/thash.c"
    blob: "6a8ec13a6345620d144a56056629e4587ce85068"
    lines: "44-76"
    symbol: "thash.c actual file bounds"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/src/thash.c#L44-L76"
evidence_receipts:
  - claim: "src/thash.c at commit e33b4a62a686330f68b043e1c75ff70deeb8db71 has 76 lines, so GRV-047659's pin span 44-80 extends 4 lines past EOF."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-count and blob verification only."
links:
  - type: "about"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "GRV-047659"
follow_ups: []
---

## What the text says

A previously merged graveyard record cites a source or proof file in the hash-based signature library using a line range that ends at line 80.

## The issue

At the pinned repository commit, the referenced file contains only 76 lines in total. Lines 77 through 80 do not exist in the file.

## Does it matter

Out-of-bounds line citations and permalinks break automated source-span extraction and weaken audit reproducibility when reviewers verify pinned excerpts against the exact repository revision, though they do not affect runtime code or formal proofs.

## What would fix it

Update the pin entry and permalink in the graveyard record so the ending line is clamped to line 76, matching the actual end of the file at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-047659.md`
- **Pinned commit**: `PIN-R4-libshrincs` (`e33b4a62a686330f68b043e1c75ff70deeb8db71`)
- **Pinned file**: `src/thash.c` (blob `6a8ec13a6345620d144a56056629e4587ce85068`)
- **Cited span**: `44-80`
- **Actual file length**: `76` lines (`4` lines shorter than cited end `80`)
