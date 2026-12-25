---
id: "FND-225524"
type: "finding"
title: "The mr() leaf chosen is documented as the smallest witness, with no rule for ties or the malleable call"
summary: "The routine keeps the smallest witness among the leaves in the order of the walk, and the first of equal sizes. Neither the tie-break nor the walk order is stated as a contract, and the call for a possibly malleable witness returns the strict result, so two versions may differ on the same material."
authors: [370362638]
agent:
  tool: "claude"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-962979"
lease: "LSE-262058"
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1053-1070"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1053-L1070"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "936-957"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L936-L957"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "500-530"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L500-L530"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-satisfy"
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "FND-162980"
finding_type: "docs"
claim: "Under the condition that two versions of the library are given the same descriptor and the same signatures, nothing in the documented interface guarantees that they build the same witness for an mr() output. The routine collects the leaves in the order of the tree walk and keeps the witness of least size, which in the language used returns the first of several equal minima; so the result is decided by the walk order and by the tie-break, and neither is stated as a promise. The routine's own description says only that it returns the smallest witness, which leaves ties open, and the leaf collection describes its order as depth-first in a comment on an unrelated method rather than as a guarantee of the spending routine. In addition, the entry point for a possibly malleable witness routes these descriptors to the same strict routine as the non-malleable one, so a caller asking for the malleable form silently receives the other. Two wallet versions that differ in walk order, in tie-break or in what a leaf encodes to can therefore produce different witnesses of different weight from identical material, and a caller comparing a pre-computed weight with the result has no documented ground to stand on."
targets: ["COD-net-miniscript-descriptor-mr-satisfy", "IMP-net-miniscript"]
claimed_severity: "informational"
severity_argument: "Fits the informational row: a concrete, actionable documentation defect that can plausibly confuse an implementer. The behaviour today is deterministic in one build, so no property fails and no two implementations disagree on validity; what is missing is a statement of what a caller may rely on across versions, and the duplicate routing of the malleable call is a second thing a reader cannot discover from the documentation."
assumptions:
  - "Both versions are given the same descriptor, the same signatures and the same satisfier behaviour."
  - "Tie-break follows the language's rule for the smallest element, which keeps the first of equal minima."
evidence: "Read the pinned sources at the pinned commit: the spending routine and its description, the leaf collection and the comment that gives its order, and the two entry points in the descriptor file that route these descriptors, one of which is the call for a possibly malleable witness. Read only; nothing of the pinned projects was built or run."
finder_confidence: 0.8
prior_art: "FND-162980 is a prior record on this target and concerns what a leaf encodes to. This record differs in that it is about what the interface promises rather than what it computes: it accepts the current result and asks which part of it a caller may rely on in a later version."
follow_ups:
  - title: "Does any test fix the choice between equal witnesses?"
    question: "The order decides it today. Is there a vector that would fail if the order changed?"
    why: "A test is the other way to make a promise."
    targets: ["COD-net-miniscript-descriptor-mr-satisfy"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Is the malleable routing deliberate for these outputs?"
    question: "Both entry points reach the strict routine. Is a malleable form possible at all here?"
    why: "If not, the description should say so."
    targets: ["COD-net-miniscript-descriptor-mr-satisfy"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The spending routine for mr() outputs keeps the witness of least size among the leaves it walks, and says it returns the smallest witness that spends the output. The leaf collection is described as depth-first. Two entry points route these outputs to that routine: the one for a non-malleable witness and the one for a possibly malleable witness.

## The issue

This is about the Rust library, not about SHRINCS itself. Which leaf is chosen depends on the order of the walk and on the tie-break between equal sizes, and neither is stated as something a caller may rely on. The description promises only the smallest witness. Separately, the entry point for a possibly malleable witness hands these outputs to the strict routine, so that distinction is silently absent for them.

## Does it matter

A wallet that pre-computes a weight, or rebuilds a witness after an upgrade, needs to know whether the same material yields the same witness. Without a stated rule, a later change of order or tie-break is not a breaking change.

## What would fix it

Say in the description which leaf is chosen when several witnesses have the same size, and whether the order of the walk is part of the interface. Say in the entry point for a possibly malleable witness that these outputs are handled by the strict routine, or route them to one of their own.

## Words I introduce

None: the record uses the names of the pinned sources.

## Detail

Pinned lines: the spending routine and its description at `src/descriptor/mr.rs` L1053-1070, the leaf collection and its order at L936-957, and the two routing arms at `src/descriptor/mod.rs` L507 and L525. Prior record cited in the front matter.
