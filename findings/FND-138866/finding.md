---
id: "FND-138866"
type: "finding"
finding_type: "discrepancy"
title: "net-wallet graveyard pin cites upstream_vectors.rs lines 74-115 past 114-line EOF"
summary: "Record GRV-045089 pins crates/shrincs/tests/upstream_vectors.rs at lines 74-115 under PIN-R4-net-wallet commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab, but that file contains only 114 lines (1 lines shorter than the cited end line)."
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
task: "TASK-935994"
lease: "LSE-155573"
targets:
  - "COD-net-wallet-p2mr-pqc"
  - "COD-net-wallet-p2mr-ecc"
  - "IMP-net-wallet"
  - "CON-p2mr"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line range extends past end-of-file in the pinned repository snapshot without altering wallet signing or verification behavior."
claim: "Merged graveyard record GRV-045089 pins crates/shrincs/tests/upstream_vectors.rs (blob 18214c4b60d3ba4dc7bd3828e59f9485129aad6c) at lines 74-115 under PIN-R4-net-wallet (shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab), whereas crates/shrincs/tests/upstream_vectors.rs at that exact commit has only 114 lines (ending at line 114: }), making lines 115-115 nonexistent."
assumptions:
  - "Static line-count and blob verification against shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab and upstream/main graveyard/GRV-045089.md."
evidence: "In upstream/main graveyard/GRV-045089.md, a PIN-R4-net-wallet pin cites path crates/shrincs/tests/upstream_vectors.rs with lines: \"74-115\". Inspecting git show 88a2202a87c4cce92db474c5c0c4997ada2d4cab:crates/shrincs/tests/upstream_vectors.rs yields exactly 114 lines (blob 18214c4b60d3ba4dc7bd3828e59f9485129aad6c), ending at line 114; lines 115 through 115 do not exist."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-001105, FND-080813, FND-130565; no prior finding documents the past-EOF crates/shrincs/tests/upstream_vectors.rs pin span in GRV-045089."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/tests/upstream_vectors.rs"
    blob: "18214c4b60d3ba4dc7bd3828e59f9485129aad6c"
    lines: "1-114"
    symbol: "upstream_vectors.rs actual file bounds"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/upstream_vectors.rs#L1-L114"
evidence_receipts:
  - claim: "crates/shrincs/tests/upstream_vectors.rs at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab has 114 lines, so GRV-045089's pin span 74-115 extends 1 lines past EOF."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-count and blob verification only."
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "GRV-045089"
follow_ups: []
---

## What the text says

A previously merged graveyard record cites a file in the wallet implementation repository using a line range ending at line 115.

## The issue

At the pinned repository commit, the referenced file contains only 114 lines in total. Lines 115 through 115 do not exist in the file.

## Does it matter

Out-of-bounds line citations and permalinks break automated source-span extraction and weaken audit reproducibility when reviewers verify pinned excerpts against the exact repository revision, though they do not affect wallet signing or verification behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range falls within lines 1 through 114 of the file at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-045089.md`
- **Pinned commit**: `PIN-R4-net-wallet` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`)
- **Pinned file**: `crates/shrincs/tests/upstream_vectors.rs` (blob `18214c4b60d3ba4dc7bd3828e59f9485129aad6c`)
- **Cited span**: `74-115`
- **Actual file length**: `114` lines (`1` lines shorter than cited end `115`)
