---
id: "COD-net-miniscript-satisfier-mr"
type: "code-location"
title: "Satisfier trait methods for SHRINCS and MrKey lookups"
summary: "Satisfier adds lookup_shrincs_sig and lookup_mr_sig returning Option<Vec<u8>> with default None impls, and forwards both through shared references, mutable references and tuple satisfiers."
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
    path: "src/miniscript/satisfy.rs"
    blob: "174d997ca366b47d6f5a84566074bb4e42537ba0"
    lines: "55-70"
    symbol: "Satisfier::lookup_shrincs_sig; Satisfier::lookup_mr_sig"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L55-L70"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/satisfy.rs"
    blob: "174d997ca366b47d6f5a84566074bb4e42537ba0"
    lines: "324-334"
    symbol: "impl Satisfier for &S (lookup_shrincs_sig, lookup_mr_sig)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L324-L334"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/satisfy.rs"
    blob: "174d997ca366b47d6f5a84566074bb4e42537ba0"
    lines: "396-406"
    symbol: "impl Satisfier for &mut S (lookup_shrincs_sig, lookup_mr_sig)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L396-L406"
  - pin: "PIN-R4-net-miniscript"
    path: "src/miniscript/satisfy.rs"
    blob: "174d997ca366b47d6f5a84566074bb4e42537ba0"
    lines: "512-538"
    symbol: "impl_tuple_satisfier (lookup_shrincs_sig, lookup_mr_sig)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs#L512-L538"
links:
  - type: "part-of"
    target: "IMP-net-miniscript"
  - type: "depends-on"
    target: "COD-net-miniscript-mr-keys"
---

# Satisfier trait methods for SHRINCS and MrKey lookups

The `Satisfier` trait in `src/miniscript/satisfy.rs` defines two raw-byte signature lookup hooks with default `None` implementations (lines 55–70):

- `lookup_shrincs_sig(&self, _: &crate::descriptor::ShrincsPk, _: &TapLeafHash) -> Option<Vec<u8>>` for version-`0xc2` taproot leaves, returning the witness bytes optionally followed by a sighash byte.
- `lookup_mr_sig(&self, _: &crate::descriptor::MrKey, _: &TapLeafHash) -> Option<Vec<u8>>` for Pay-to-Merkle-Root leaves, returning the signature bytes as placed in the witness.

Both methods are forwarded verbatim by the blanket implementations for `&'_ S` (lines 324–334) and `&'_ mut S` (lines 396–406), and by the `impl_tuple_satisfier!` macro (lines 512–538), which queries each tuple member in order and returns the first `Some` value. Concrete PSBT lookups are implemented separately on `PsbtInputSatisfier`.
