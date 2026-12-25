---
id: "COD-bip-impl-fors-sk-gen"
type: "code-location"
title: "Reference FORS secret preimage and node computation (fors_sk_gen, fors_node)"
summary: "Derives the 16-byte FORS leaf preimage for a forest-wide index with PRF, hashes it with F, and recursively hashes child pairs with H up to any requested node height."
authors: [181161977]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
baseline: "R4"
pins:
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1374-1460"
    symbol: "fors_sk_gen; fors_node"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1374-L1460"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-fors"
license: "MIT"
---

# Reference FORS secret preimage and node computation (fors_sk_gen, fors_node)

- **`fors_sk_gen` (L1374-1404).** Takes the two 16-byte seeds, layer, tree address, keypair index and a forest-wide node index, and returns the 16-byte preimage from `PRF` under a `ForsPrf` address. The index spans all ten trees rather than one tree. Signer-side stateless path only.
- **`fors_node` (L1406-1460).** Asserts that the requested height is at most 13 and that the forest-wide index fits ten trees at that height. At height zero it builds a leaf from `fors_sk_gen` and `F` under a `ForsTree` leaf address; otherwise it recurses on the left and right children and hashes the pair with `H` under the parent `ForsTree` address. Signer-side stateless path only.

Described in our own words from `impl/shrincs.py` at R4 (`PIN-R4-bip-impl`, commit `aba7b30`); no code is copied.
