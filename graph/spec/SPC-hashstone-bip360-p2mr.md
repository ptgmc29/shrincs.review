---
id: "SPC-hashstone-bip360-p2mr"
type: "spec-section"
title: "Hashstone BIP 360 (0.13.0): Pay-to-Merkle-Root witness v2 outputs and reference tests"
summary: "BIP 360 0.13.0 specification and Python reference implementation in bitcoin-hashstone/bips: 32-byte witness v2 Merkle root outputs, 1+32*k control blocks with bit-0 set, and tapscript execution at every depth."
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
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-0360.mediawiki"
    blob: "7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b"
    lines: "1-436"
    symbol: "BIP 360 Pay-to-Merkle-Root specification"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360.mediawiki#L1-L436"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-0360/ref-impl/python/p2mr.py"
    blob: "c07132c9a9608a9a26a795ec78769b5224089b9d"
    lines: "1-487"
    symbol: "BIP 360 Python reference implementation"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/python/p2mr.py#L1-L487"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-0360/ref-impl/common/tests/data/p2mr_spending.json"
    blob: "77330a1c33e163eb81d6321660c29fd069db3720"
    symbol: "BIP 360 P2MR spending test vectors"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_spending.json"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-0360/ref-impl/common/tests/data/p2mr_construction.json"
    blob: "f6da2c5480d89a756e1a36249998e7344ba110bd"
    symbol: "BIP 360 P2MR tree construction test vectors"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_construction.json"
links:
  - type: "part-of"
    target: "PIN-EXT-ext-hashstone-bips"
  - type: "cites"
    target: "CON-p2mr"
  - type: "cites"
    target: "SPC-net-node-p2mr-overview"
  - type: "cites"
    target: "SPC-net-node-p2mr-spending"
license: "MIT"
---

# Hashstone BIP 360: Pay-to-Merkle-Root (Witness v2)

Pinned read-only via `PIN-EXT-ext-hashstone-bips`. Captures the BIP 360 specification and reference vectors against which `bitcoin-hashstone/bitcoin PR 7` implements `WITNESS_V2_P2MR`, `ComputeP2MRMerkleRoot`, control-byte bit-0 checking (`SCRIPT_ERR_P2MR_CONTROL_BIT`), and tapleaf execution at every depth.
