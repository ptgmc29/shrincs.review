---
id: "FND-138395"
type: "finding"
finding_type: "discrepancy"
title: "net-node graveyard pin cites p2mr-pqc.md lines 309-333 past 325-line EOF"
summary: "Record GRV-052700 pins doc/p2mr-pqc.md at lines 309-333 under PIN-R4-net-node commit d8b78453361927175ce9c3c4465bd9294659f26a, but that file contains only 325 lines (8 lines shorter than the cited end line)."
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
task: "TASK-935920"
lease: "LSE-155086"
targets:
  - "IMP-net-node"
  - "SPC-net-node-p2mr-spending"
  - "CON-p2mr"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line range extends past end-of-file in the pinned node repository snapshot without altering consensus or script execution."
claim: "Merged graveyard record GRV-052700 pins doc/p2mr-pqc.md (blob 3b020bd70810c933a4b8315e2915e1bd0ffa10ea) at lines 309-333 under PIN-R4-net-node (shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a), whereas doc/p2mr-pqc.md at that exact commit has only 325 lines (ending at line 325: [mux]: https://github.com/pqc-workgroup/CHECKSIGMUX), making lines 326-333 nonexistent."
assumptions:
  - "Static line-count and blob verification against shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a and upstream/main graveyard/GRV-052700.md."
evidence: "In upstream/main graveyard/GRV-052700.md, a PIN-R4-net-node pin cites path doc/p2mr-pqc.md with lines: \"309-333\". Inspecting git show d8b78453361927175ce9c3c4465bd9294659f26a:doc/p2mr-pqc.md yields exactly 325 lines (blob 3b020bd70810c933a4b8315e2915e1bd0ffa10ea), ending at line 325; lines 326 through 333 do not exist."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-032107, FND-080813, FND-130565; no prior finding documents the past-EOF doc/p2mr-pqc.md pin span in GRV-052700."
pins:
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "1-325"
    symbol: "p2mr-pqc.md actual file bounds"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L1-L325"
evidence_receipts:
  - claim: "doc/p2mr-pqc.md at commit d8b78453361927175ce9c3c4465bd9294659f26a has 325 lines, so GRV-052700's pin span 309-333 extends 8 lines past EOF."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-count and blob verification only."
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "GRV-052700"
follow_ups: []
---

## What the text says

A previously merged graveyard record cites a file in the node implementation repository using a line range ending at line 333.

## The issue

At the pinned repository commit, the referenced file contains only 325 lines in total. Lines 326 through 333 do not exist in the file.

## Does it matter

Out-of-bounds line citations and permalinks break automated source-span extraction and weaken audit reproducibility when reviewers verify pinned excerpts against the exact repository revision, though they do not affect node consensus or runtime behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range falls within lines 1 through 325 of the file at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-052700.md`
- **Pinned commit**: `PIN-R4-net-node` (`d8b78453361927175ce9c3c4465bd9294659f26a`)
- **Pinned file**: `doc/p2mr-pqc.md` (blob `3b020bd70810c933a4b8315e2915e1bd0ffa10ea`)
- **Cited span**: `309-333`
- **Actual file length**: `325` lines (`8` lines shorter than cited end `333`)
