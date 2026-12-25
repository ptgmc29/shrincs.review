---
id: "COD-net-miniscript-descriptor-mr-parse"
type: "code-location"
title: "Descriptor::Mr key translation, parsing and Display"
summary: "Descriptor delegates translate_pk, for_each_key, Debug and Display to Mr. FromTree matches 'mr', and FromStr intercepts 'mr(' before verify_checksum so Mr::from_str handles its tree syntax and checksum."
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
    lines: "616-653"
    symbol: "TranslatePk::translate_pk; ForEachKey::for_each_key"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L616-L653"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "985-1046"
    symbol: "FromTree::from_tree; FromStr::from_str; Debug; Display"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L985-L1046"
links:
  - type: "part-of"
    target: "IMP-net-miniscript"
  - type: "depends-on"
    target: "COD-net-miniscript-mr-tree"
  - type: "depends-on"
    target: "COD-net-miniscript-mr-text"
---

# Descriptor::Mr key translation, parsing and Display

`TranslatePk::translate_pk` (line 635) and `ForEachKey::for_each_key` (line 650) forward `Descriptor::Mr` to `mr.translate_pk(t)?` and `mr.for_each_key(pred)`. Because `Mr` stores concrete `MrKey` values rather than generic `Pk` keys, `Mr::translate_pk` clones the tree unchanged and `Mr::for_each_key` always returns `true`.

`expression::FromTree::from_tree` routes `("mr", _)` to `Mr::from_tree(top)?` (line 994). `FromStr::from_str` checks `s.starts_with("mr(")` (lines 1008–1009) before calling `verify_checksum` and delegates directly to `Mr::from_str(s)?`, paralleling the `tr(` branch so `mr()` can parse its own brace-delimited tree and checksum.

`fmt::Debug` (line 1029) and `fmt::Display` (line 1043) delegate directly to `Mr`'s implementations.
