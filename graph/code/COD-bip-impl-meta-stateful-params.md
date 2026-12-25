---
id: "COD-bip-impl-meta-stateful-params"
type: "code-location"
title: "Stateful parameter model (StatefulParameterSet)"
summary: "Models one WOTS+C parameter set: chain counts and checksum target, grinding failure probability, signature sizes, and SHA-256 compression estimates for keygen, signing and verification."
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
    path: "impl/meta/stateful_params.py"
    blob: "e068dca0460b7ecc8f4a23d71c2a31e3a3c92747"
    lines: "8-177"
    symbol: "StatefulParameterSet"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/meta/stateful_params.py#L8-L177"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-stateful-parameters"
  - type: "depends-on"
    target: "COD-bip-impl-meta-common"
license: "MIT"
---

# Stateful parameter model (StatefulParameterSet)

- **Parameters and WOTS+C algebra (L8-74).** A frozen dataclass holding `log_w`. It derives the chain count from 128 security bits, the trailing index width, the maximum trailing digit, and the checksum target from the chain count, trailing digit maximum and the symmetry of the index sums.
- **Grinding and signature metrics (L27-74, L76-120).** Counts valid index sets at the target sum with `num_messages_sum`, turns the invalid fraction into a log2 failure probability for a given number of tries, and derives expected grinding attempts. Also reports chain bytes, combine cost, WOTS+C keygen cost, signature size at a depth, and verification compression counts at the minimum, maximum and arbitrary depths, including a per-byte ratio.
- **Tree-shape cost estimates (L122-177).** Adds average signing and keygen compression estimates for UXMSS and BXMSS, and the number of checksum chains a WOTS-TW-style checksum would need for comparison.

Described in our own words from `impl/meta/stateful_params.py` at R4 (`PIN-R4-bip-impl`, commit `aba7b30`); no code is copied.
