---
id: "COD-net-miniscript-descriptor-mr-scripts"
type: "code-location"
title: "Descriptor::Mr address, scriptPubKey and script errors"
summary: "Descriptor forwards address and script_pubkey to Mr, returns an empty unsigned_script_sig, and rejects explicit_script and script_code for Mr with Error::TrNoScriptCode alongside Tr."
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
    lines: "414-491"
    symbol: "Descriptor::address; script_pubkey; unsigned_script_sig; explicit_script; script_code"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L414-L491"
links:
  - type: "part-of"
    target: "IMP-net-miniscript"
  - type: "depends-on"
    target: "COD-net-miniscript-mr-tree"
---

# Descriptor::Mr address, scriptPubKey and script errors

For `Descriptor::Mr`, `Descriptor::address` returns `Ok(mr.address(network))` (line 422) and `Descriptor::script_pubkey` returns `mr.script_pubkey()` (line 435). Both delegate to `Mr::witness_program`, which encodes the Merkle root as a version-2 witness program.

`Descriptor::unsigned_script_sig` returns an empty `ScriptBuf::new()` for `Descriptor::Mr` (line 454), matching the other native witness descriptors.

Both `Descriptor::explicit_script` (line 471) and `Descriptor::script_code` (line 489) group `Descriptor::Tr(_) | Descriptor::Mr(_)` and return `Err(Error::TrNoScriptCode)`. Neither method's doc comment mentions `Mr` yet.
