---
id: "COD-bip-impl-meta-stateless-params"
type: "code-location"
title: "Stateless parameter model (StatelessParameterSet)"
summary: "Models a stateless parameter set: FORS sigma, average WOTS and XMSS costs, signature sizes, and SHA-256 compression estimates for keygen, signing and worst-case verification."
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
    lines: "114-260"
    symbol: "StatelessParameterSet"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/meta/stateless_params.py#L114-L260"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-stateless-parameters"
  - type: "depends-on"
    target: "COD-bip-impl-meta-common"
  - type: "depends-on"
    target: "COD-bip-impl-meta-stateless-wots-tw"
  - type: "depends-on"
    target: "COD-bip-impl-meta-stateless-estimators"
license: "MIT"
---

# Stateless parameter model (StatelessParameterSet)

- **Fields and validation (L114-142).** A frozen dataclass for total height `h`, layer count `d`, FORS height `a`, FORS count `k`, `log_w`, signature budget `qs` and security level `tsec`. Construction requires positive `h` and `d` and `d` dividing `h`; `sigma` calls `compute_sigma` with the derived leaf count, while `trailing_index_max` handles widths that do not divide 128.
- **Cached metrics (L144-228).** `_metrics` computes and caches average WOTS-TW chain indexes, the combine cost, WOTS keygen and signing averages, XMSS signing and verification averages and range endpoints, FORS verification and tree generation costs, XMSS, hypertree, FORS and full signature sizes, and total compression counts for signing, keygen and verification.
- **Accessors (L230-260).** Public methods expose the cached signing average, verification minimum, maximum, average and per-byte worst case, keygen count and signature size.

Described in our own words from `impl/meta/stateless_params.py` at R4 (`PIN-R4-bip-impl`, commit `aba7b30`); no code is copied.
