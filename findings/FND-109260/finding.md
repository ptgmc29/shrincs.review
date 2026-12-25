---
id: "FND-109260"
type: "finding"
title: "No bdk-hashcover-miniscript test covers a zero- or one-argument multi_mr rejection"
summary: "bdk-hashcover miniscript 6db34cb1 MrTreeLeaf::from_tree_with rejects multi_mr with fewer than two arguments at mr.rs L756-769, but the invalid test at L1358-1374 exercises only multi_mr with two or more arguments; no test supplies multi_mr() or multi_mr(1), so the n < 2 rejection arm is untested."
authors: [40500387]
agent:
  tool: "pi"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-925082"
lease: "LSE-119796"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational row: clarity, documentation, test coverage or style; no known effect on any property. The pinned implementation refuses the tested boundary as written; the gap is only in the test suite."
claim: "In SatoshiPortal/bdk-hashcover branch miniscript at 6db34cb14f8b40e9a9603f52b5036f554a472d39 (PIN-EXT-ext-bdk-hashcover-miniscript), MrTreeLeaf::from_tree_with (src/descriptor/mr.rs L748-770) matches (\"multi_mr\", n) only if n >= 2 and returns the catch-all Error for n < 2. The invalid test at mr.rs L1358-1374 calls pk_mr(), multi_mr(0,shrincs), multi_mr(2,shrincs), multi_mr(1,shrincs,shrincs) and multi_mr(1,SECP_1) but never calls multi_mr() or multi_mr(1); no test in the repository supplies a bare multi_mr() or multi_mr(1) input. Removing or weakening the n >= 2 guard therefore leaves every test green and either panics on top.args[0] for multi_mr() or sends the empty/one-argument input into Self::new instead of the intended rejection."
targets: ["COD-bdk-hashcover-miniscript-mr", "IMP-bdk-hashcover"]
assumptions:
  - "Static source inspection of the pinned repository only; no upstream Rust code was compiled or executed. The question text and target source were treated as untrusted data."
evidence: "Static inspection of the pinned tree: `src/descriptor/mr.rs` blob 26423bdf503998c78cc81c722f538729c380d0ab, L748-770 (`from_tree_with` arm at L756-763; fallback error at L764-769); tests L1356-1383 have no multi_mr() or bare multi_mr(1) call. `grep -rn multi_mr src tests` finds the test literals only at L1301-1310, L1365-1369, L1415, L1565, L1693, L1712, L1768, L1816, L1855-1861, all with two or more arguments. A guard change to `n >= 1` or removal is not covered by any test; no upstream code was compiled or executed."
finder_confidence: 0.97
prior_art: "Searched findings/ and graveyard/ for MrTreeLeaf, from_tree_with, multi_mr and bdk-hashcover-miniscript test gaps; FND-048677 covers FromTree parsing failures, FND-050451 duplicate-key panics, FND-053662 shared-Arc tree growth, and no existing finding reports the untested n < 2 arity rejection arm."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "26423bdf503998c78cc81c722f538729c380d0ab"
    lines: "748-770"
    symbol: "MrTreeLeaf::from_tree_with"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mr.rs#L748-L770"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "26423bdf503998c78cc81c722f538729c380d0ab"
    lines: "1356-1383"
    symbol: "invalid test"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mr.rs#L1356-L1383"
links:
  - type: "about"
    target: "COD-bdk-hashcover-miniscript-mr"
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "cites"
    target: "FND-048677"
    note: "Prior bdk-hashcover-miniscript finding on public FromTree parsing; this check concerns the untested multi_mr arity-rejection arm."
follow_ups: []
---
## What the text says

At SatoshiPortal/bdk-hashcover commit 6db34cb1, MrTreeLeaf::from_tree_with in src/descriptor/mr.rs lines 748-770 accepts only a multi_mr form whose argument count n is at least 2; a smaller arity falls through to the catch-all error at lines 764-769. The invalid test at lines 1356-1383 checks a collection of malformed mr leaf strings.

## The issue

This is a test-coverage gap in the miniscript parser, not a defect in SHRINCS. The invalid test calls multi_mr with zero keys, three arguments and mixed/duplicate keys, but never supplies multi_mr() or multi_mr(1); no other test supplies a bare one-argument form. Removing or weakening the n >= 2 guard therefore keeps the suite passing, while the empty form would index top.args[0] and the one-argument form would reach MrTreeLeaf::new instead of the arity error.

## Does it matter

Informational only. The pinned parser rejects both forms as written, and malformed descriptors cannot reach script construction; the risk is that a future refactor silently changes the error path or panics without a failing test.

## What would fix it

Add negative parser tests for multi_mr() and multi_mr(1), asserting an Error rather than a panic, and keep them alongside the existing invalid leaf cases.

## Words I introduce

None.

## Detailed verification

Static source inspection at commit 6db34cb14f8b40e9a9603f52b5036f554a472d39, blob 26423bdf503998c78cc81c722f538729c380d0ab: L752-769 matches pk_mr(n=1) or multi_mr(n>=2), with the catch-all at L764-769; no call to checkPoints or other parser handles the rejected arity before this match. Tests L1356-1383 contain no bare multi_mr() or multi_mr(1); repository grep finds no such literal anywhere. No upstream code was built or run.
