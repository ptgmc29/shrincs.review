---
id: "FND-225556"
type: "finding"
title: "A caller-planned input skips the planning step, so the refusal to plan mr() outputs is not reached"
summary: "Inputs the caller adds as already planned are cloned unchanged, while inputs named as wallet outputs go through planning. So the refusal to plan mr() outputs, which makes ordinary spends fail, is not reached for a planned input, and the caller's own weight is used for the fee."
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
task: "TASK-962988"
lease: "LSE-262090"
pins:
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "3389-3418"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L3389-L3418"
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "3466-3474"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L3466-L3474"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "547-577"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L547-L577"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-plan"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "FND-177355"
finding_type: "impl-bug"
claim: "Under the condition that a caller adds an input through the planned-input entry point rather than as a wallet output, the wallet builds the must-spend list by cloning that input unchanged, and the planning step that refuses mr() outputs never runs for it. The pinned wallet file maps each must-spend item in two ways: an item naming an outpoint is planned, and failure to plan is reported as a planning error, while an item that already carries an input is cloned as it stands. Because planning for mr() descriptors is defined to return no witness template, every spend of such an output taken as a wallet outpoint fails, as its own comment says plans do not know the signature schemes of these outputs. A caller who builds the input itself bypasses that refusal, and the transaction is then assembled from the caller's own spending weight and the fields it supplied. Nothing in the pinned file checks that a cloned input's descriptor is one the library can plan, or that its weight matches what the output would really cost to spend."
targets: ["COD-net-miniscript-descriptor-mr-plan", "IMP-net-wallet"]
claimed_severity: "low"
severity_argument: "Fits the low row: a deviation with no plausible path to a broken property, and a defence-in-depth gap. No consensus rule or signature is affected, and a caller that supplies a wrong spending weight pays a wrong fee on its own transaction. It is not medium, because the caller is the party supplying the input and no two implementations disagree on validity. It is above informational, because a documented refusal is reachable around, which is a matter of code rather than of wording."
assumptions:
  - "The caller uses the planned-input entry point, which is public, with an input it built itself."
  - "The output being spent is an mr() output of the wallet or of a descriptor the library cannot plan."
  - "The spending weight is whatever the caller passed; the wallet does not recompute it."
evidence: "Read the pinned wallet file at the pinned commit: the must-spend builder and its two arms, the planning helper it calls for outpoints, and the two callers that build the list. Read the planning entry point of the pinned descriptor file, whose arm for these descriptors returns an impossible witness, so the call reports failure. The entry point that records an already-built input lives in an unpinned file of the same repository and was read as context only. Read only; nothing of the pinned projects was built or run."
finder_confidence: 0.85
prior_art: "FND-177355 is a prior record on this target and concerns the planning of these descriptors. This record differs in that it does not dispute the refusal: it follows what happens to an input that never reaches it, and shows the path by which a caller skips it. The other prior records on the target (FND-168612, FND-177688, FND-177696, FND-177699) concern the witness and the descriptor parsing, not the must-spend list."
follow_ups:
  - title: "Does the finishing step check the descriptor of a cloned input?"
    question: "The builder does not. Does the finaliser refuse an input it cannot satisfy?"
    why: "A later refusal would reduce this to a wasted build."
    targets: ["COD-net-miniscript-descriptor-mr-plan"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Is the spending weight of a cloned input ever recomputed?"
    question: "The fee follows the caller's number. Does any later step compare it with the real cost?"
    why: "A wrong weight means a wrong fee rate."
    targets: ["COD-net-miniscript-descriptor-mr-plan"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The wallet builds its must-spend inputs from items of two kinds. An item naming an output of the wallet is planned against the available keys, and a failure to plan is reported as a planning error. An item that already carries a built input is cloned as it stands. Planning an mr() output returns no witness template: plans do not know the signature schemes of these outputs.

## The issue

This is about the Rust wallet library, not about SHRINCS itself. Only the first kind of item is checked. An input the caller built itself and added as already planned is copied into the transaction without planning, so the refusal that stops every ordinary spend of an mr() output does not apply to it. The weight used for the fee is the caller's own.

## Does it matter

A caller can therefore assemble a transaction spending an output the library declines to plan, and believe it can be finished. The fee follows a weight nobody checked.

## What would fix it

Check a cloned input against the descriptor it spends and refuse, with the same planning error, when the library cannot plan it; or say at the entry point that such an input is unchecked, its weight trusted, and finishing it the caller's duty.

## Words I introduce

None: the record uses the names of the pinned sources.

## Detail

Pinned lines: the must-spend builder at `src/wallet/mod.rs` L3389-3418, with the cloning arm at L3415 and the planning arm at L3402-3406; the two callers at L2958 and L3269; the planning helper at L3466-3474. The planning entry point and its arm for these descriptors are at `src/descriptor/mod.rs` L547-577, the arm at L558-565. The entry point that stores a built input is `add_planned_input` in `src/psbt/params.rs`, which is not among the pinned paths of this pin and is cited here as context only. Prior record cited in the front matter.
