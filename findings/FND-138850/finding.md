---
id: "FND-138850"
type: "finding"
finding_type: "discrepancy"
title: "net-wallet graveyard pin cites wots.rs lines 26-250 past 245-line EOF"
summary: "Record GRV-034951 pins crates/shrincs/src/wots.rs at lines 26-250 under PIN-R4-net-wallet commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab, but that file contains only 245 lines (5 lines shorter than the cited end line)."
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
task: "TASK-935923"
lease: "LSE-155557"
targets:
  - "COD-net-wallet-fxmss-node"
  - "COD-net-wallet-structure"
  - "IMP-net-wallet"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line range extends past end-of-file in the pinned repository snapshot without altering wallet signing or verification behavior."
claim: "Merged graveyard record GRV-034951 pins crates/shrincs/src/wots.rs (blob 3b0d213eefd015cb38d0e433f6d4969aacf0a25b) at lines 26-250 under PIN-R4-net-wallet (shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab), whereas crates/shrincs/src/wots.rs at that exact commit has only 245 lines (ending at line 245: }), making lines 246-250 nonexistent."
assumptions:
  - "Static line-count and blob verification against shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab and upstream/main graveyard/GRV-034951.md."
evidence: "In upstream/main graveyard/GRV-034951.md, a PIN-R4-net-wallet pin cites path crates/shrincs/src/wots.rs with lines: \"26-250\". Inspecting git show 88a2202a87c4cce92db474c5c0c4997ada2d4cab:crates/shrincs/src/wots.rs yields exactly 245 lines (blob 3b0d213eefd015cb38d0e433f6d4969aacf0a25b), ending at line 245; lines 246 through 250 do not exist."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-001739, FND-080813, FND-130565; no prior finding documents the past-EOF crates/shrincs/src/wots.rs pin span in GRV-034951."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/wots.rs"
    blob: "3b0d213eefd015cb38d0e433f6d4969aacf0a25b"
    lines: "1-245"
    symbol: "wots.rs actual file bounds"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/wots.rs#L1-L245"
evidence_receipts:
  - claim: "crates/shrincs/src/wots.rs at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab has 245 lines, so GRV-034951's pin span 26-250 extends 5 lines past EOF."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-count and blob verification only."
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "GRV-034951"
follow_ups: []
---

## What the text says

A previously merged graveyard record cites a file in the wallet implementation repository using a line range ending at line 250.

## The issue

At the pinned repository commit, the referenced file contains only 245 lines in total. Lines 246 through 250 do not exist in the file.

## Does it matter

Out-of-bounds line citations and permalinks break automated source-span extraction and weaken audit reproducibility when reviewers verify pinned excerpts against the exact repository revision, though they do not affect wallet signing or verification behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range falls within lines 1 through 245 of the file at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-034951.md`
- **Pinned commit**: `PIN-R4-net-wallet` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`)
- **Pinned file**: `crates/shrincs/src/wots.rs` (blob `3b0d213eefd015cb38d0e433f6d4969aacf0a25b`)
- **Cited span**: `26-250`
- **Actual file length**: `245` lines (`5` lines shorter than cited end `250`)
