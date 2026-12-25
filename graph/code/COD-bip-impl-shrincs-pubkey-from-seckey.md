---
id: "COD-bip-impl-shrincs-pubkey-from-seckey"
type: "code-location"
title: "Reference public key extraction from the secret key (shrincs_pubkey_from_seckey)"
summary: "Extracts the 48-byte public key from an 82-byte serialized secret key by concatenating the stored pk_seed, sl_root and sf_root slices."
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
    lines: "1732-1742"
    symbol: "shrincs_pubkey_from_seckey"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1732-L1742"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-pubkey-from-seckey"
license: "MIT"
---

# Reference public key extraction from the secret key (shrincs_pubkey_from_seckey)

- **Extraction (L1732-1742).** Returns the stored `pk_seed`, `sl_root` and `sf_root` from the serialized secret key in that order, skipping the two-byte FXMSS structure between `sl_root` and `sf_root`. The result is the 48-byte public key.
- **Shape.** The helper reads fixed slices of the expected 82-byte key layout and performs no separate length or structure check.

Described in our own words from `impl/shrincs.py` at R4 (`PIN-R4-bip-impl`, commit `aba7b30`); no code is copied.
