---
id: "FND-138946"
type: "finding"
finding_type: "discrepancy"
title: "libshrincs graveyard pin cites spec.v lines 192-233 past 230-line EOF"
summary: "Record GRV-036245 pins proof/spec.v at lines 192-233 under PIN-R4-libshrincs commit e33b4a62a686330f68b043e1c75ff70deeb8db71, but that file contains only 230 lines (3 lines shorter than the cited end line)."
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
task: "TASK-935909"
lease: "LSE-155648"
targets:
  - "COD-libshrincs-c-sha256"
  - "IMP-libshrincs"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line range extends past end-of-file in the pinned repository snapshot without altering C implementation or proof soundness."
claim: "Merged graveyard record GRV-036245 pins proof/spec.v (blob 448f38ad3e399b423066553b7f4d096eaab8f8c9) at lines 192-233 under PIN-R4-libshrincs (SHRINCS/libshrincs commit e33b4a62a686330f68b043e1c75ff70deeb8db71), whereas proof/spec.v at that exact commit has only 230 lines (ending at line 230: else None.), making lines 231-233 nonexistent."
assumptions:
  - "Static line-count and blob verification against SHRINCS/libshrincs commit e33b4a62a686330f68b043e1c75ff70deeb8db71 and upstream/main graveyard/GRV-036245.md."
evidence: "In upstream/main graveyard/GRV-036245.md, a PIN-R4-libshrincs pin cites path proof/spec.v with lines: \"192-233\". Inspecting git show e33b4a62a686330f68b043e1c75ff70deeb8db71:proof/spec.v yields exactly 230 lines (blob 448f38ad3e399b423066553b7f4d096eaab8f8c9), ending at line 230; lines 231 through 233 do not exist."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-032742, FND-080813, FND-130565; no prior finding documents the past-EOF proof/spec.v pin span in GRV-036245."
pins:
  - pin: "PIN-R4-libshrincs"
    path: "proof/spec.v"
    blob: "448f38ad3e399b423066553b7f4d096eaab8f8c9"
    lines: "1-230"
    symbol: "spec.v actual file bounds"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/spec.v#L1-L230"
evidence_receipts:
  - claim: "proof/spec.v at commit e33b4a62a686330f68b043e1c75ff70deeb8db71 has 230 lines, so GRV-036245's pin span 192-233 extends 3 lines past EOF."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-count and blob verification only."
links:
  - type: "about"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "GRV-036245"
follow_ups: []
---

## What the text says

A previously merged graveyard record cites a source or proof file in the hash-based signature library using a line range ending at line 233.

## The issue

At the pinned repository commit, the referenced file contains only 230 lines in total. Lines 231 through 233 do not exist in the file.

## Does it matter

Out-of-bounds line citations and permalinks break automated source-span extraction and weaken audit reproducibility when reviewers verify pinned excerpts against the exact repository revision, though they do not affect runtime code or formal proofs.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range falls within lines 1 through 230 of the file at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-036245.md`
- **Pinned commit**: `PIN-R4-libshrincs` (`e33b4a62a686330f68b043e1c75ff70deeb8db71`)
- **Pinned file**: `proof/spec.v` (blob `448f38ad3e399b423066553b7f4d096eaab8f8c9`)
- **Cited span**: `192-233`
- **Actual file length**: `230` lines (`3` lines shorter than cited end `233`)
