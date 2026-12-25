---
id: "FND-137436"
type: "finding"
finding_type: "discrepancy"
title: "bdk-hashcover manifest pin cites lines 1-20 on an 18-line Cargo.toml"
summary: "Record FND-091672 pins crates/shrincs/Cargo.toml at lines 1-20 (permalink #L1-L20) on PIN-EXT-ext-bdk-hashcover commit 30a15c6995f0318682f0fbda78baf60ad2d5305c, but that file contains only 18 lines."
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
task: "TASK-935782"
lease: "LSE-153592"
targets:
  - "COD-bdk-hashcover-miniscript-mr"
  - "IMP-bdk-hashcover"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged finding record: the cited line span extends past the end of the pinned Cargo manifest without altering protocol or wallet runtime behavior."
claim: "Merged finding FND-091672 pins crates/shrincs/Cargo.toml (blob 7bf47ac59e81c370a2151fb06150f146dc61f32c) at lines 1-20 with permalink #L1-L20 under PIN-EXT-ext-bdk-hashcover (commit 30a15c6995f0318682f0fbda78baf60ad2d5305c), whereas crates/shrincs/Cargo.toml at that exact commit has only 18 lines (ending at line 18: std = [\"hashes/std\"])."
assumptions:
  - "Static verification against SatoshiPortal/bdk-hashcover commit 30a15c6995f0318682f0fbda78baf60ad2d5305c and upstream/main findings/FND-091672/finding.md."
evidence: "In upstream/main findings/FND-091672/finding.md (pins[1], lines 38-43), the record pins path crates/shrincs/Cargo.toml (blob 7bf47ac59e81c370a2151fb06150f146dc61f32c) with lines: \"1-20\" and permalink #L1-L20. Inspecting git show 30a15c6995f0318682f0fbda78baf60ad2d5305c:crates/shrincs/Cargo.toml shows exactly 18 lines, ending with line 18 (std = [\"hashes/std\"]); lines 19-20 do not exist."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-130565 and FND-130831; no prior finding documents the past-EOF Cargo.toml pin span in FND-091672."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "crates/shrincs/Cargo.toml"
    blob: "7bf47ac59e81c370a2151fb06150f146dc61f32c"
    lines: "1-18"
    symbol: "bdk_shrincs Cargo manifest"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/crates/shrincs/Cargo.toml#L1-L18"
evidence_receipts:
  - claim: "crates/shrincs/Cargo.toml at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c has 18 lines, so FND-091672's pin lines 1-20 (#L1-L20) extend 2 lines past EOF."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-count and blob verification only."
links:
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "cites"
    target: "FND-091672"
follow_ups:
  - title: "Correct FND-091672 crates/shrincs/Cargo.toml pin span from 1-20 to 1-18"
    question: "Should FND-091672 update its crates/shrincs/Cargo.toml pin and permalink from lines 1-20 to 1-18 to match the 18-line file at commit 30a15c69?"
    why: "The current pin and permalink reference lines 19-20 which do not exist in the 18-line manifest at commit 30a15c69, breaking exact span reproduction."
    targets: ["IMP-bdk-hashcover"]
  - title: "Verify remaining Cargo.toml pins across bdk-hashcover findings from TASK-935782"
    question: "Do any other bdk-hashcover records linked alongside TASK-935782 cite past-EOF line ranges in workspace Cargo.toml manifests?"
    why: "Other workspace manifest pins examined alongside TASK-935782 may carry similar off-by-two end-of-file line ranges that should be tightened."
    targets: ["IMP-bdk-hashcover"]
---

## What the text says

A previously merged finding record cites the sub-crate manifest for the hash-based signature crate using a twenty-line range from line 1 through line 20.

## The issue

The pinned manifest file at the referenced commit contains only eighteen lines, ending at line 18 with the standard feature declaration. Lines 19 and 20 do not exist in the file.

## Does it matter

Out-of-bounds line citations and permalinks break automated source-span extraction and weaken audit reproducibility when reviewers verify pinned excerpts against the exact repository revision, though they have no runtime impact.

## What would fix it

Update the second pin entry and its permalink in the merged finding record from lines 1 through 20 to lines 1 through 18 so the cited span matches the actual 18-line manifest.

## Words I introduce

None.

## Technical details

- **Target record**: `findings/FND-091672/finding.md` (pins[1], lines 38-43)
- **Pinned commit**: `PIN-EXT-ext-bdk-hashcover` (`30a15c6995f0318682f0fbda78baf60ad2d5305c`)
- **Pinned file**: `crates/shrincs/Cargo.toml` (blob `7bf47ac59e81c370a2151fb06150f146dc61f32c`)
- **Cited span**: `1-20` (`#L1-L20`)
- **Actual file length**: `18` lines (`L1` `[package]` through `L18` `std = ["hashes/std"]`)
