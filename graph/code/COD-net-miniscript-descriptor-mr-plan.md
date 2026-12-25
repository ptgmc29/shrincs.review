---
id: "COD-net-miniscript-descriptor-mr-plan"
type: "code-location"
title: "Descriptor::Mr planning refusal and Plan handling"
summary: "Descriptor::plan and plan_mall return Witness::Impossible (so Err(self)) for every Mr descriptor. Plan::satisfy still lists DescriptorType::Mr with an empty scriptSig, while Plan::update_psbt_input treats Mr as unreachable."
authors: [1548902]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
created: "2026-12-21T12:44:07Z"
updated: "2026-12-21T12:44:07Z"
license: "MIT"
baseline: "R4"
task: "TASK-045421"
lease: "LSE-182564"
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "547-613"
    symbol: "Descriptor::plan; Descriptor::plan_mall"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L547-L613"
  - pin: "PIN-R4-net-miniscript"
    path: "src/plan.rs"
    blob: "ce731cc6722bca63dd177c05cc49c5b3b0b9564f"
    lines: "296-301"
    symbol: "Plan::satisfy"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L296-L301"
  - pin: "PIN-R4-net-miniscript"
    path: "src/plan.rs"
    blob: "ce731cc6722bca63dd177c05cc49c5b3b0b9564f"
    lines: "428-432"
    symbol: "Plan::update_psbt_input"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs#L428-L432"
links:
  - type: "part-of"
    target: "IMP-net-miniscript"
---

# Descriptor::Mr planning refusal and Plan handling

Both `Descriptor::plan` (lines 547–577) and `Descriptor::plan_mall` (lines 582–613) refuse to build a `Plan` for `Descriptor::Mr(_)`. Each arm constructs a `satisfy::Satisfaction` with `stack: satisfy::Witness::Impossible`, `has_sig: false`, and `None` timelocks (commenting that plans do not know the signature schemes of P2MR), so the final `if let satisfy::Witness::Stack(stack)` check fails and returns `Err(self)`.

In `src/plan.rs`, `Plan::satisfy` includes `DescriptorType::Mr` alongside `Wpkh` and `Tr` to return `(stack, ScriptBuf::new())` (lines 299–301). `Plan::update_psbt_input` routes `Descriptor::Mr(_)` to `unreachable!("there are no plans for Mr descriptors")` (line 431), relying on the refusal in `Descriptor::plan` and `plan_mall`.
