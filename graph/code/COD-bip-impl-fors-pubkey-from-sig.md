---
id: "COD-bip-impl-fors-pubkey-from-sig"
type: "code-location"
title: "Reference FORS public-key recovery (fors_pubkey_from_sig)"
summary: "Rebuilds each of ten FORS tree roots from a signature path and the digest indices using F and H, then compresses the ten roots with T_k into the 16-byte FORS public key."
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
    lines: "1502-1553"
    symbol: "fors_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1502-L1553"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-fors"
license: "MIT"
---

# Reference FORS public-key recovery (fors_pubkey_from_sig)

- **Recovery (L1502-1553).** Reads the same ten 13-bit indices from the message digest, then slices each fixed-size path into a 16-byte preimage and 13 sibling nodes. It hashes the preimage with `F` as a leaf, walks upward with `H`, and orders sibling and node according to the tree index bit at each height. The ten recovered roots are concatenated and compressed with `T_k` under a `ForsRoots` address to give the 16-byte FORS public key.
- **Use.** Stateless path, used by both signer and verifier.

Described in our own words from `impl/shrincs.py` at R4 (`PIN-R4-bip-impl`, commit `aba7b30`); no code is copied.
