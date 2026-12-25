---
id: "COD-net-node-p2mr-type-and-decodescript"
type: "code-location"
title: "P2MR output type name witness_v2_p2mr and decodescript no-wrap cases"
summary: "TxoutType::WITNESS_V2_P2MR maps to witness_v2_p2mr in GetTxnOutputType; in decodescript, can_wrap returns false for P2MR, bypassing the wrapping block so p2sh and segwit (with nested p2sh-segwit) are omitted, while can_wrap_P2WSH also lists P2MR."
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
    path: "src/script/solver.h"
    blob: "38304cd3c5561f79411cb240a9c4ef17b3a3e4d3"
    lines: "34"
    symbol: "TxoutType::WITNESS_V2_P2MR"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/solver.h#L34"
  - pin: "PIN-R4-net-node"
    path: "src/script/solver.cpp"
    blob: "2fa9f5d7dc0cdf23cebe77a416159173ddc718ef"
    lines: "31"
    symbol: "GetTxnOutputType (TxoutType::WITNESS_V2_P2MR case)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/solver.cpp#L31"
  - pin: "PIN-R4-net-node"
    path: "src/rpc/rawtransaction.cpp"
    blob: "ef643ba153c1d7722846b81e52fcc898bb943d78"
    lines: "524-542"
    symbol: "decodescript (can_wrap switch)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/rawtransaction.cpp#L524-L542"
  - pin: "PIN-R4-net-node"
    path: "src/rpc/rawtransaction.cpp"
    blob: "ef643ba153c1d7722846b81e52fcc898bb943d78"
    lines: "556-606"
    symbol: "decodescript (if (can_wrap) guard and can_wrap_P2WSH switch)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/rawtransaction.cpp#L556-L606"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-p2mr-output-policy"
    note: "decodescript classifies the script with Solver to obtain TxoutType::WITNESS_V2_P2MR, and GetTxnOutputType names that enum value."
---

# P2MR output type name witness_v2_p2mr and decodescript no-wrap cases

The node names P2MR outputs `"witness_v2_p2mr"` and excludes them from legacy P2SH and P2WSH wrapping output in `decodescript`.

## Enum declaration and type string

- `src/script/solver.h` (L34) adds `TxoutType::WITNESS_V2_P2MR` between `WITNESS_V1_TAPROOT` and `WITNESS_UNKNOWN`.
- `GetTxnOutputType` (`src/script/solver.cpp` L31) returns `"witness_v2_p2mr"` for `TxoutType::WITNESS_V2_P2MR`, which `ScriptToUniv` writes into the `"type"` field of decoded scripts.

## decodescript wrapping exclusion

In `decodescript` (`src/rpc/rawtransaction.cpp`), after `ScriptToUniv` and `Solver(script, solutions_data)`:

- `can_wrap` (L524-542) groups `TxoutType::WITNESS_V2_P2MR` (L538) with `NULL_DATA`, `SCRIPTHASH`, `WITNESS_UNKNOWN`, `WITNESS_V1_TAPROOT`, and `ANCHOR` and returns `false` (L541).
- Because the entire wrapping block is guarded by `if (can_wrap)` (L556), a P2MR script skips that block completely—omitting `"p2sh"` (L557) as well as the `"segwit"` object (L604) and its nested `"p2sh-segwit"` field (L603).
- Inside `if (can_wrap)`, the inner `can_wrap_P2WSH` lambda (L560-588) also lists `TxoutType::WITNESS_V2_P2MR` (L582) in its `return false;` group to keep its default-less `switch (which_type)` exhaustive, though P2MR does not reach that switch because `can_wrap` is already `false`.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `solver.h`, `solver.cpp`, and `rawtransaction.cpp`. It flagged that `can_wrap_P2WSH` at L582 is unreachable for P2MR because `if (can_wrap)` at L556 already skips it, and suggested tightening the `solver.h` and `solver.cpp` pins to L34 and L31. Verified against `rawtransaction.cpp` L524-606 and accepted.
- **`gpt-6.3-astra`** received the same draft and sources. It independently caught the `if (can_wrap)` control flow, noted that `"p2sh-segwit"` is nested inside `"segwit"` (L603-604), and recommended extending the second RPC pin to cover L556 and L603-604. Verified and accepted by updating the pin to L556-606 and revising the summary and prose.
