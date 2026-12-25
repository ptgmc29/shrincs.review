---
id: "COD-net-miniscript-descriptor-mr-variant"
type: "code-location"
title: "Mr module exports, Descriptor::Mr and DescriptorType::Mr"
summary: "descriptor/mod.rs re-exports the mr module and key/leaf/tree types, adds Descriptor::Mr with a From impl, and declares DescriptorType::Mr returning WitnessVersion::V2 from segwit_version."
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
    lines: "35-45"
    symbol: "pub mod mr; pub use self::mr"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L35-L45"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "72-87"
    symbol: "Descriptor::Mr"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L72-L87"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "119-168"
    symbol: "From<Mr<Pk>>; DescriptorType::Mr; DescriptorType::segwit_version"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L119-L168"
links:
  - type: "part-of"
    target: "IMP-net-miniscript"
  - type: "depends-on"
    target: "COD-net-miniscript-mr-tree"
  - type: "depends-on"
    target: "COD-net-miniscript-mr-keys"
  - type: "depends-on"
    target: "COD-net-miniscript-mr-leaf"
---

# Mr module exports, Descriptor::Mr and DescriptorType::Mr

`src/descriptor/mod.rs` exposes the `mr` module publicly (lines 35–45) and re-exports `Mr`, `MrKey`, `MrLeaf`, `MrLeafInfo`, `MrLeafVersion`, `MrTree`, and `P521Pk` alongside `mux` and its `MuxKey`, `MuxLeaf`, and `ShrincsPk` types.

The top-level `Descriptor<Pk>` enum adds `Mr(Mr<Pk>)` (lines 72–87) with an inline `From<Mr<Pk>>` conversion (lines 119–122). `DescriptorType` adds the corresponding `Mr` variant (lines 126–151), and `DescriptorType::segwit_version` maps `DescriptorType::Mr` to `Some(WitnessVersion::V2)` (line 161), matching the version-2 witness program built in `mr.rs`.
