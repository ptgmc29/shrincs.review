---
id: "COD-bip-impl-meta-stateless-estimators"
type: "code-location"
title: "Stateless security estimators (compute_sigma and FORS forgery helpers)"
summary: "Estimates the SPHINCS+ security quantity sigma with a high-precision alternating sum, and keeps reference q-hit, forgery, limit and truncated sigma helpers alongside it."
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
    lines: "98-110"
    symbol: "compute_sigma"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/meta/stateless_params.py#L98-L110"
  - pin: "PIN-R4-bip-impl"
    path: "impl/meta/stateless_params.py"
    blob: "6e3d4d0cd8d97ebdbac76b4baa942e643c795673"
    lines: "268-291"
    symbol: "qhitprob; forgeryprob; sigmalimit; donelimit; compute_sigma_bhk19"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/meta/stateless_params.py#L268-L291"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-stateless-parameters"
license: "MIT"
---

# Stateless security estimators (compute_sigma and FORS forgery helpers)

- **`compute_sigma` (L98-110).** Uses a 768-bit decimal context to evaluate the sigma probability as a truncated alternating binomial sum over `j` from zero to `k`, combining per-leaf hit probabilities with the signature budget and tree count. A negative result from cancellation is clamped to zero, and the cached result depends only on leaf count, `a`, `k`, `sigs` and `tsec`.
- **Reference estimators (L268-291).** Kept for reference from the SPHINCS+ parameter exploration notes: `qhitprob` gives the binomial chance that exactly `r` of `qs` signatures hit a given leaf; `forgeryprob` multiplies the one-tree forgery chance over `k`; `sigmalimit` and `donelimit` provide the accuracy threshold; and `compute_sigma_bhk19` sums the terms until that threshold is reached. These helpers are not called by `StatelessParameterSet`.

Described in our own words from `impl/meta/stateless_params.py` at R4 (`PIN-R4-bip-impl`, commit `aba7b30`); no code is copied.
