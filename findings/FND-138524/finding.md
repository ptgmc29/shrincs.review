---
id: "FND-138524"
type: "finding"
finding_type: "discrepancy"
title: "net-node graveyard pin cites sigcache.h lines 42-90 past 86-line EOF"
summary: "Record GRV-053640 pins src/script/sigcache.h at lines 42-90 under PIN-R4-net-node commit d8b78453361927175ce9c3c4465bd9294659f26a, but that file contains only 86 lines (4 lines shorter than the cited end line)."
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
task: "TASK-935986"
lease: "LSE-155229"
targets:
  - "COD-net-node-p2mr-policy"
  - "IMP-net-node"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line range extends past end-of-file in the pinned node repository snapshot without altering consensus or script execution."
claim: "Merged graveyard record GRV-053640 pins src/script/sigcache.h (blob b45be26e5ddefb1063838c561bd8d9a2b269cbbe) at lines 42-90 under PIN-R4-net-node (shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a), whereas src/script/sigcache.h at that exact commit has only 86 lines (ending at line 86: #endif // BITCOIN_SCRIPT_SIGCACHE_H), making lines 87-90 nonexistent."
assumptions:
  - "Static line-count and blob verification against shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a and upstream/main graveyard/GRV-053640.md."
evidence: "In upstream/main graveyard/GRV-053640.md, a PIN-R4-net-node pin cites path src/script/sigcache.h with lines: \"42-90\". Inspecting git show d8b78453361927175ce9c3c4465bd9294659f26a:src/script/sigcache.h yields exactly 86 lines (blob b45be26e5ddefb1063838c561bd8d9a2b269cbbe), ending at line 86; lines 87 through 90 do not exist."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-004666, FND-080813, FND-130565; no prior finding documents the past-EOF src/script/sigcache.h pin span in GRV-053640."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/sigcache.h"
    blob: "b45be26e5ddefb1063838c561bd8d9a2b269cbbe"
    lines: "1-86"
    symbol: "sigcache.h actual file bounds"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.h#L1-L86"
evidence_receipts:
  - claim: "src/script/sigcache.h at commit d8b78453361927175ce9c3c4465bd9294659f26a has 86 lines, so GRV-053640's pin span 42-90 extends 4 lines past EOF."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-count and blob verification only."
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "GRV-053640"
follow_ups: []
---

## What the text says

A previously merged graveyard record cites a file in the node implementation repository using a line range ending at line 90.

## The issue

At the pinned repository commit, the referenced file contains only 86 lines in total. Lines 87 through 90 do not exist in the file.

## Does it matter

Out-of-bounds line citations and permalinks break automated source-span extraction and weaken audit reproducibility when reviewers verify pinned excerpts against the exact repository revision, though they do not affect node consensus or runtime behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range falls within lines 1 through 86 of the file at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-053640.md`
- **Pinned commit**: `PIN-R4-net-node` (`d8b78453361927175ce9c3c4465bd9294659f26a`)
- **Pinned file**: `src/script/sigcache.h` (blob `b45be26e5ddefb1063838c561bd8d9a2b269cbbe`)
- **Cited span**: `42-90`
- **Actual file length**: `86` lines (`4` lines shorter than cited end `90`)
