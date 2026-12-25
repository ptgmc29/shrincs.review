---
id: "COD-net-node-p2mr-extract-destination"
type: "code-location"
title: "ExtractDestination mapping for P2MR witness v2 outputs"
summary: "ExtractDestination handles TxoutType::WITNESS_V2_P2MR by assigning WitnessUnknown{2, vSolutions[0]} to addressRet and returning true, reusing generic witness-program destination handling without adding a dedicated P2MR CTxDestination variant."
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
    path: "src/addresstype.cpp"
    blob: "e5bec305fcb0850a8423d3eccf5629d5b63882e7"
    lines: "94-99"
    symbol: "ExtractDestination (TxoutType::WITNESS_V2_P2MR case)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/addresstype.cpp#L94-L99"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-p2mr-output-policy"
    note: "ExtractDestination calls Solver, which classifies a witness-v2 scriptPubKey with a 32-byte program as TxoutType::WITNESS_V2_P2MR with the 32-byte program in vSolutions[0]."
---

# ExtractDestination mapping for P2MR witness v2 outputs

In `src/addresstype.cpp`, `ExtractDestination` (L49-111) classifies `scriptPubKey` via `Solver(scriptPubKey, vSolutions)` and converts recognized script types into a `CTxDestination` variant.

## WitnessUnknown reuse for P2MR

At lines 94-99, `case TxoutType::WITNESS_V2_P2MR:` constructs `WitnessUnknown{2, vSolutions[0]}`, assigns it to `addressRet`, and returns `true`:

- Unlike `WITNESS_V0_KEYHASH`, `WITNESS_V0_SCRIPTHASH`, and `WITNESS_V1_TAPROOT`, P2MR has no dedicated `CTxDestination` variant of its own; as the inline comment (L95-96) states, its address uses the generic Bech32m witness-program encoding.
- `vSolutions[0]` holds the 32-byte witness program extracted by `Solver` for `OP_2 <32-byte program>`, whereas `case TxoutType::WITNESS_UNKNOWN:` (L100-103) reads the version byte from `vSolutions[0][0]` and the program from `vSolutions[1]`.
- Downstream address encoding of `WitnessUnknown` with witness version `2` (for example in `ScriptToUniv` when `include_address` is `true`) therefore renders witness-v2 Bech32m addresses (`bc1z...`, `tb1z...`, `bcrt1z...`) from the generic `WitnessUnknown` representation.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `src/addresstype.cpp`. It verified the `WitnessUnknown{2, vSolutions[0]}` construction, return value, and `Solver` dependency, and noted that `ScriptToUniv` (which calls `ExtractDestination` and then `EncodeDestination` in `core_io.cpp` L426-427) and `EncodeDestination` sit in unpinned upstream files. Verified and accepted by framing the downstream Bech32m rendering as downstream caller/encoder behavior.
- **`gpt-6.3-astra`** received the same draft and source. It caught that the `depends-on` note wrote "a 32-byte witness v2 script" instead of a witness-v2 scriptPubKey with a 32-byte program (the scriptPubKey itself is 34 bytes) and that `ScriptToUniv` emits `"address"` only when `include_address` is `true`. Both were verified against `solver.cpp` L170-172 and `core_io.cpp` L426-427 and accepted.
