---
id: "COD-hashstone-pr7-p2mr-witness"
type: "code-location"
title: "Hashstone PR 7: BIP 360 P2MR witness v2 consensus, Merkle root, solver & destination handling"
summary: "VerifyWitnessProgram witness v2 branch, ComputeP2MRMerkleRoot, control[0] & 1 bit check, PrecomputedTransactionData::Init OP_2 handling, TxoutType::WITNESS_V2_P2MR solver, and ExtractDestination."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: true
  guardrail_encountered: false
  protocol_version: "0.3.11"
created: "2026-12-22"
updated: "2026-12-22"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2115-2260"
    symbol: "ComputeP2MRMerkleRoot, PrecomputedTransactionData::Init & VerifyWitnessProgram v2"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2115-L2260"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/solver.h"
    blob: "38304cd3c5561f79411cb240a9c4ef17b3a3e4d3"
    symbol: "TxoutType::WITNESS_V2_P2MR declaration"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/solver.h"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/solver.cpp"
    blob: "cf883f7a0f91f0a81babf2a171e44040fabef0c5"
    symbol: "Solver recognition of witness v2 32-byte P2MR programs"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/solver.cpp"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/addresstype.cpp"
    blob: "e2aac340b29a05e1b61fc8a00534c39633a5303f"
    symbol: "ExtractDestination mapping WITNESS_V2_P2MR to WitnessUnknown v2"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/addresstype.cpp"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "1-373"
    symbol: "Functional test suite for BIP 360 P2MR outputs and spends"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L1-L373"
links:
  - type: "part-of"
    target: "IMP-hashstone-bitcoin"
  - type: "implements"
    target: "SPC-hashstone-bip360-p2mr"
  - type: "cites"
    target: "CON-p2mr"
  - type: "cites"
    target: "SPC-net-node-p2mr-spending"
license: "MIT"
---

# Hashstone PR 7: BIP 360 P2MR Witness v2 Consensus & Solver

Covers `WITNESS_V2_P2MR` witness v2 validation, `ComputeP2MRMerkleRoot`, `SCRIPT_ERR_P2MR_CONTROL_BIT`, annex handling, tapleaf execution at every tree depth, `PrecomputedTransactionData::Init`, and Bech32m `WitnessUnknown` destination extraction.
