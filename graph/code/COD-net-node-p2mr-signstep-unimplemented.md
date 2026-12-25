---
id: "COD-net-node-p2mr-signstep-unimplemented"
type: "code-location"
title: "SignStep refusal to sign P2MR outputs (sign.cpp)"
summary: "SignStep classifies scriptPubKey via Solver and immediately returns false for TxoutType::WITNESS_V2_P2MR with ret cleared, leaving P2MR script signing unimplemented in this dispatcher."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - tool: "claude"
      model: "claude-opus-5-5"
      role: "hostile object-review gate"
    - tool: "codex"
      model: "gpt-6.3-astra"
      role: "hostile object-review gate"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/sign.cpp"
    blob: "defaf4c9c3bc2d2e78ba837cfd02c62e4cea8685"
    lines: "644-660"
    symbol: "SignStep"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sign.cpp#L644-L660"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-p2mr-output-policy"
    note: "SignStep invokes Solver to classify scriptPubKey as TxoutType::WITNESS_V2_P2MR."
  - type: "implements"
    target: "SPC-net-node-p2mr-limits"
    note: "Realizes the documented verification-only limit that nothing in the node signs P2MR spends."
---

# SignStep refusal to sign P2MR outputs (sign.cpp)

`SignStep` (`src/script/sign.cpp` L644-660) is the `static` script-signing dispatcher called by `ProduceSignature` inside `src/script/sign.cpp`.

## Unimplemented P2MR case

1. `SignStep` clears `ret` (L648) and calls `Solver(scriptPubKey, vSolutions)` to assign `whichTypeRet` (L652).
2. At the start of `switch (whichTypeRet)` (beginning at L654), `case TxoutType::WITNESS_V2_P2MR:` (L658) is grouped with `NONSTANDARD`, `NULL_DATA`, and `WITNESS_UNKNOWN`.
3. That branch carries the comment `// Signing for P2MR outputs is not implemented.` (L659) and returns `false` (L660) without populating `ret`, `sigdata`, or any witness elements.

Because `SignStep` exits immediately on `TxoutType::WITNESS_V2_P2MR` before attempting key lookup or signature creation, this signing dispatcher produces no signature or satisfaction for P2MR inputs.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `src/script/sign.cpp`. It verified the P2MR case, `Solver` dependency, and `implements SPC-net-node-p2mr-limits` link, and flagged three precision nits: `SignStep` is `static` (called via `ProduceSignature`, with raw-tx/PSBT callers indirect and unpinned), the `switch` continues past L660, and the comment sits on L659 alone while `return false;` is on L660. All three were verified against `sign.cpp` and accepted.
- **`gpt-6.3-astra`** received the same draft and source. It also recommended narrowing the closing conclusion to this dispatcher (accepted) and confirmed `implements SPC-net-node-p2mr-limits` is substantively accurate under `TASK-045415`, though it recommended removing `implements` under a stricter link whitelist; that removal was overruled because `TASK-045415` explicitly permits `implements` links to `SPC-net-node-*`.
