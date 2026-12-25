---
id: "COD-bip-impl-fors-sign"
type: "code-location"
title: "Reference FORS signature generation (fors_sign)"
summary: "Splits the message digest into ten 13-bit indices, and for each tree emits the leaf preimage plus the 13 sibling nodes at each height, concatenating the ten paths."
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
    lines: "1462-1500"
    symbol: "fors_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1462-L1500"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-fors"
  - type: "depends-on"
    target: "COD-bip-impl-fors-sk-gen"
license: "MIT"
---

# Reference FORS signature generation (fors_sign)

- **Signing (L1462-1500).** Splits the message digest with `base_2b` into ten 13-bit tree indices. For each tree it forms the forest-wide leaf index, obtains the leaf preimage from `fors_sk_gen`, and fills a 13-entry authentication path with `fors_node` siblings at heights 0 through 12. The tree index bit at each height chooses the sibling index. The ten preimage-plus-path blocks are concatenated into the fixed-size FORS signature.
- **Use.** Signer-side stateless path only; returns the signature size fixed by the derived constants.

Described in our own words from `impl/shrincs.py` at R4 (`PIN-R4-bip-impl`, commit `aba7b30`); no code is copied.
