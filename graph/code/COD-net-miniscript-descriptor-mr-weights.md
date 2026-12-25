---
id: "COD-net-miniscript-descriptor-mr-weights"
type: "code-location"
title: "Descriptor::Mr type, sanity check and weight estimates"
summary: "Descriptor routes desc_type, sanity_check and max_weight_to_satisfy to Mr. max_weight_to_satisfy_with_shrincs_sig_size subtracts one byte for Mr because PQC-leaf signatures always include a sighash byte."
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
    lines: "261-303"
    symbol: "Descriptor::desc_type; Descriptor::sanity_check"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L261-L303"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "343-404"
    symbol: "Descriptor::max_weight_to_satisfy; max_weight_to_satisfy_with_shrincs_sig_size; max_satisfaction_weight"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L343-L404"
links:
  - type: "part-of"
    target: "IMP-net-miniscript"
  - type: "depends-on"
    target: "COD-net-miniscript-mr-leaf"
---

# Descriptor::Mr type, sanity check and weight estimates

`Descriptor::desc_type` maps `Descriptor::Mr` to `DescriptorType::Mr` (line 280), and `Descriptor::sanity_check` delegates directly to `Mr::sanity_check` (line 301), which always returns `Ok(())` because `Mr` constructors enforce structural checks.

`Descriptor::max_weight_to_satisfy` delegates `Descriptor::Mr` to `mr.max_weight_to_satisfy()?` (line 351). The deprecated `max_satisfaction_weight` converts that bound via `mr.max_weight_to_satisfy()?.to_wu() as usize + 4` (line 401).

In `Descriptor::max_weight_to_satisfy_with_shrincs_sig_size` (lines 362–377), the `Descriptor::Mr` arm passes `shrincs_sig_size.saturating_sub(1)` to `Mr::max_weight_to_satisfy_with_shrincs_sig_size` (line 373). A comment notes that PQC-leaf signatures always carry a sighash type byte included in the caller's parameter, whereas the `Mr` method expects the size without that byte. The method's doc comment (lines 356–358) still states that only taproot descriptors are affected.
