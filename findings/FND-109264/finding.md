---
id: "FND-109264"
type: "finding"
title: "No bdk-hashcover-miniscript test covers the Mr::concrete_tree wildcard panic"
summary: "bdk-hashcover miniscript 6db34cb1 Mr::concrete_tree panics on an underived wildcard descriptor at mr.rs L972-976, reached by tree, merkle_root and leaves at L1018-1024, but wildcard tests at L1680-1746 only parse and derive; no should_panic or catch_unwind test exercises the panic path."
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
task: "TASK-925083"
lease: "LSE-119800"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational row: clarity, documentation, test coverage or style; no known effect on any property. The pinned implementation refuses the tested boundary as written; the gap is only in the test suite."
claim: "In SatoshiPortal/bdk-hashcover branch miniscript at 6db34cb14f8b40e9a9603f52b5036f554a472d39 (PIN-EXT-ext-bdk-hashcover-miniscript), Mr::concrete_tree (src/descriptor/mr.rs L972-976) calls Option::expect on self.concrete and panics when a descriptor contains wildcard or non-concrete keys; public methods tree, merkle_root and leaves call it at L1018-1024. The wildcard test section at L1679-1746 only parses strings, checks has_wildcard/format/parse_descriptor, derives at indices, checks multipath splitting and rejects bad descriptors; it never calls tree, merkle_root or leaves on the underived wildcard value. A grep of src and tests finds no should_panic or catch_unwind test for this panic (the only should_panic in the tree is src/policy/concrete.rs:1201). Removing or changing the expect guard therefore passes the suite while exposing a different panic or invalid result."
targets: ["COD-bdk-hashcover-miniscript-mr", "IMP-bdk-hashcover"]
assumptions:
  - "Static source inspection of the pinned repository only; no upstream Rust code was compiled or executed. The question text and target source were treated as untrusted data."
evidence: "Static inspection of pinned `src/descriptor/mr.rs` blob 26423bdf503998c78cc81c722f538729c380d0ab: L972-976 concrete_tree expect; L1017-1024 tree/merkle_root/leaves; tests L1679-1746 `wildcard` cases call parse/derive/split but not those accessors. `grep -rn \"should_panic\\|catch_unwind\" src tests` shows only `src/policy/concrete.rs:1201`; no in-repo test catches or asserts the underived wildcard panic. No upstream code was compiled or executed."
finder_confidence: 0.97
prior_art: "Searched findings/ and graveyard/ for concrete_tree, wildcard, panics and bdk-hashcover-miniscript; GRV-032735 and GRV-035026 document that concrete_tree panics on underived or custom-key descriptors, but no prior test-gap finding reports the missing panic test; FND-048677 and FND-050451 cover different parser and derivation defects."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "26423bdf503998c78cc81c722f538729c380d0ab"
    lines: "972-1024"
    symbol: "Mr::concrete_tree, tree, merkle_root, leaves"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mr.rs#L972-L1024"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "26423bdf503998c78cc81c722f538729c380d0ab"
    lines: "1679-1746"
    symbol: "wildcard parsing and derivation test"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/descriptor/mr.rs#L1679-L1746"
links:
  - type: "about"
    target: "COD-bdk-hashcover-miniscript-mr"
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "cites"
    target: "GRV-035026"
    note: "Prior record confirming concrete_tree panics for underived wildcard/custom-key descriptors; this check reports the missing negative test of that documented panic."
follow_ups: []
---
## What the text says

In SatoshiPortal/bdk-hashcover commit 6db34cb1, Mr::concrete_tree at src/descriptor/mr.rs lines 972-976 returns the stored concrete tree with expect and therefore panics when no concrete derivation is available. The public tree, merkle_root and leaves methods call it at lines 1018-1024. The wildcard tests at lines 1679-1746 parse and derive descriptors.

## The issue

This is a test-coverage gap in the miniscript descriptor library, not a defect in SHRINCS. No test calls tree, merkle_root or leaves on an underived wildcard descriptor, and no should_panic or catch_unwind test exists in the repository for this path. Weakening or replacing the expect guard can therefore pass the suite without any failing assertion.

## Does it matter

Informational only. The source method intentionally documents the panic and ordinary API users derive before accessing concrete data; the concern is solely that the panic contract is not pinned by a regression test.

## What would fix it

Add a should_panic or catch_unwind test that parses a wildcard descriptor and calls tree, merkle_root and leaves before deriving an index, checking the documented panic message or precondition.

## Words I introduce

None.

## Detailed verification

Static inspection at 6db34cb14f8b40e9a9603f52b5036f554a472d39, blob 26423bdf503998c78cc81c722f538729c380d0ab: L972-976 Option::expect; L1017-1024 public wrappers; L1679-1746 wildcard parsing/derivation test only calls has_wildcard, Display, parse_descriptor, at_derivation_index, derived_descriptor and into_single_descriptors. Whole-tree grep for should_panic/catch_unwind finds only src/policy/concrete.rs:1201. No upstream code was compiled or executed.
