---
id: "COD-bip-impl-meta-stateless-wots-tw"
type: "code-location"
title: "Stateless WOTS-TW cost helpers (wots_tw_chain_counts and companions)"
summary: "Computes WOTS-TW chain counts, converts a 16-byte message to message and checksum indexes, sums verification chain iterations, and averages the checksum index over random 128-bit digests."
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
    path: "impl/meta/stateless_params.py"
    blob: "6e3d4d0cd8d97ebdbac76b4baa942e643c795673"
    lines: "12-96"
    symbol: "wots_tw_chain_counts; wots_tw_message_to_indexes; wots_tw_chain_costs; encode_checksum; wots_tw_checksum_index_avg"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/meta/stateless_params.py#L12-L96"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-stateless-parameters"
  - type: "depends-on"
    target: "COD-bip-impl-meta-common"
license: "MIT"
---

# Stateless WOTS-TW cost helpers (wots_tw_chain_counts and companions)

- **Chain counts and index map (L12-43).** `wots_tw_chain_counts` derives the message digit count from 128 bits and `log_w`, the maximum checksum, and the checksum digit count. `wots_tw_message_to_indexes` maps a 16-byte message to message digits with `base_2b` and appends a big-endian checksum digit array. `encode_checksum` splits a checksum into `count2` digits.
- **Verification chain cost (L32-35).** `wots_tw_chain_costs` sums the remaining chain steps implied by the message and checksum digits, with a cache for the two extreme messages.
- **Average checksum index (L45-78).** Counts message sums with `num_messages_sum` and the trailing-digit padding, weights checksum encodings over all 128-bit messages, asserts the weights total 2^128, and returns the average checksum digit. Marked expensive for large `log_w`.

Described in our own words from `impl/meta/stateless_params.py` at R4 (`PIN-R4-bip-impl`, commit `aba7b30`); no code is copied.
