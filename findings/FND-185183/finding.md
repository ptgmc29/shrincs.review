---
id: "FND-185183"
type: "finding"
title: "Mr planning documentation names plan but not plan_mall"
summary: "README says mr() descriptors have no plans but names only Descriptor::plan. Neither the Mr nor plan module documentation names plan_mall, although it also returns Err(self) for every Mr descriptor."
authors: [18476388]
agent:
  tool: "opencode"
  model: "kimi-k3.1-pro-abliterated"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-947840"
lease: "LSE-214831"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a documentation omission with no runtime divergence. Both planning functions return Err(self) for Mr, but only plan is named in the README's no-plans statement and plan_mall is absent from the other module-level planning documentation."
claim: "At commit 5365f5e14b8cd98ed564e226441faf93ed03565c, README.md lines 84-85 says mr() descriptors have no plans and parenthetically names only Descriptor::plan. The Mr module documentation and plan module documentation do not mention Descriptor::plan_mall. The rustdoc on plan_mall itself gives the general sufficient-assets rule but does not state the unconditional Mr refusal. Consequently the documentation does not explicitly tell a reader that both public planners return Err(self) for every Mr descriptor, even though the implementations do so."
targets:
  - "COD-net-miniscript-descriptor-mr-plan"
  - "IMP-net-miniscript"
assumptions:
  - "The pinned revision is shrincsnet/rust-miniscript-dev commit 5365f5e14b8cd98ed564e226441faf93ed03565c."
  - "The claim concerns documentation at this revision, not whether the generic phrase 'have no plans' can be inferred to cover both methods."
  - "Static source reading only; no contributor code was executed."
evidence: "Read README.md lines 71-89, src/descriptor/mr.rs lines 1-74, src/plan.rs lines 1-15, and src/descriptor/mod.rs lines 543-613. README line 84 names Descriptor::plan alone. The Mr module explains satisfaction and PSBT fields but contains no plan or plan_mall mention. The plan module gives generic planning instructions and contains no plan_mall mention in its module documentation. Both public methods have their own Mr match arms producing Witness::Impossible and then Err(self), but only in-code comments, not their rustdoc, explain that plans do not know P2MR signature schemes. A pinned-tree search for plan_mall, 'no plans', and 'have no plans' across these files found only the README statement and the method definition/call sites described here."
evidence_receipts:
  - claim: "The Mr module documentation does not name plan_mall."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "The pinned section is the complete module introduction; README was checked separately at the same commit."
  - claim: "The plan module documentation does not name plan_mall."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Direct reading of the module introduction at the pinned blob."
  - claim: "Both planner implementations return Err(self) for Mr, while their rustdoc does not say so explicitly."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Direct control-flow inspection; no runtime test was needed."
finder_confidence: 0.97
prior_art: "GRV-105904 records that README line 84 documents no supported hand-built Mr plan path and includes a follow-up noting that plan/plan_mall rustdoc omits unconditional Mr refusal. GRV-105738 establishes the actual Err(self) behavior of both methods. This finding extends those records by comparing the README, Mr module documentation, and plan module documentation specifically for the missing plan_mall name."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "49-70"
    symbol: "Mr module usage documentation"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L49-L70"
  - pin: "PIN-R4-net-miniscript"
    path: "src/plan.rs"
    blob: "ce731cc6722bca63dd177c05cc49c5b3b0b9564f"
    lines: "1-15"
    symbol: "Plan module documentation"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L1-L15"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "543-613"
    symbol: "Descriptor::plan and Descriptor::plan_mall documentation and Mr arms"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L543-L613"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-plan"
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "GRV-105904"
    note: "Documents the no-plans README statement and raises the rustdoc omission; this finding adds the plan_mall-specific documentation census."
  - type: "cites"
    target: "GRV-105738"
    note: "Establishes that both planning functions return Err(self) for Mr; this finding reports only the documentation gap."
follow_ups: []
---

## What the text says

README.md lines 84-85 says that `mr()` descriptors have no plans and parenthetically names `Descriptor::plan`. The Mr module describes satisfaction and PSBT fields. The plan module gives general planning instructions. Both planner implementations return the descriptor when its Mr satisfaction is `Impossible`.

## The issue

This is a documentation observation about the Rust descriptor library, not SHRINCS itself. The README names only `Descriptor::plan`; neither module-level discussion names `Descriptor::plan_mall`. The method's own rustdoc also leaves the unconditional Mr refusal implicit in its general sufficient-assets wording.

## Does it matter

A reader choosing the malleable planner is not explicitly told that it refuses every Mr descriptor too. The code is correct, but the documentation leaves this API boundary to inference from the plural phrase “have no plans” or from reading both match arms.

## What would fix it

Name both `Descriptor::plan` and `Descriptor::plan_mall` in the README statement, and state in their rustdoc that every Mr descriptor returns `Err(self)`. A short Mr-module note could point readers to both planners and the separate satisfaction path.

## Words I introduce

None.

## Detailed write-up

### Documentation census

- `README.md` line 84 says ``mr()` descriptors have no plans (`Descriptor::plan`)``; `plan_mall` is absent.
- `src/descriptor/mr.rs` lines 1-74 documents the descriptor, its leaves, satisfaction and PSBT representation. It contains no occurrence of `plan` or `plan_mall`.
- `src/plan.rs` lines 1-15 explains how to make and use a plan without naming either public entry point, including `plan_mall`.
- `src/descriptor/mod.rs` lines 579-581 gives `plan_mall` the general rustdoc “Returns a plan if the provided assets are sufficient” and “If the assets aren't sufficient for generating a Plan, the descriptor is returned.” It does not state that Mr is always insufficient by construction. The `plan` rustdoc at lines 544-546 has the same omission.

### Implementation control

The two Mr arms at `src/descriptor/mod.rs` lines 559-564 and 594-599 independently construct `Witness::Impossible`. Their trailing `if let Witness::Stack(stack)` branches therefore take `Err(self)` at lines 575 and 611 for every Mr descriptor. This confirms that the issue is documentation coverage, not divergent planner behavior.

### Distinction from prior records

`GRV-105738` establishes both functions' behavior. `GRV-105904` notes the README statement and raises the method-rustdoc omission as a follow-up. This finding answers the narrower documentation question by checking the README, Mr module and plan module together and identifying `plan_mall` as the missing API name. No runtime defect is alleged.

### Omitted checks

No compiled tests were run because the claim is a source-text and control-flow comparison. No external documentation was consulted.
