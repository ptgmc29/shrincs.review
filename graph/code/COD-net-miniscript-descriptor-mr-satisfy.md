---
id: "COD-net-miniscript-descriptor-mr-satisfy"
type: "code-location"
title: "Descriptor::Mr satisfaction routing and TxIn helper"
summary: "Both Descriptor::get_satisfaction and get_satisfaction_mall forward Mr descriptors to Mr::get_satisfaction by reference, and Descriptor::satisfy writes the resulting witness and empty scriptSig onto a TxIn."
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
    lines: "496-540"
    symbol: "Descriptor::get_satisfaction; Descriptor::get_satisfaction_mall; Descriptor::satisfy"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L496-L540"
links:
  - type: "part-of"
    target: "IMP-net-miniscript"
  - type: "depends-on"
    target: "COD-net-miniscript-mr-leaf"
---

# Descriptor::Mr satisfaction routing and TxIn helper

`Descriptor::get_satisfaction` (lines 496–509) and `Descriptor::get_satisfaction_mall` (lines 514–527) both pass `&satisfier` to `mr.get_satisfaction(&satisfier)` for `Descriptor::Mr` (lines 507 and 525). Unlike `Tr`, `Mr` has no distinct malleable satisfaction entry point.

`Descriptor::satisfy` (lines 532–540) calls `self.get_satisfaction(satisfier)?` and populates `txin.witness` using `Witness::from_slice(&witness)` and `txin.script_sig` with the returned script.
