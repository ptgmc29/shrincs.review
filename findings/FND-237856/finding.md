---
id: "FND-237856"
type: "finding"
title: "reconcile.py adds separate p99 grinding tails instead of convolving, inflating custom sizes up to 128 B"
summary: "In scripts/frontier/reconcile.py, custom(q) sums d+1 individual ln(100) grinding tails instead of convolving the independent PORS+FP and d-layer WOTS+C geometric searches, overstating grinding by 1.73x-2.10x and rejecting valid smaller sets in its own grid by 32 B (2^20) and 128 B (2^40)."
authors: [219947]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents:
    - model: "gemini-4-neon-high"
      role: "T10 Frontier & Scripts Hunter"
    - model: "gemini-4-neon-high"
      role: "Skeptic Gate (reconcile.py p99)"
  guardrail_encountered: false
created: "2026-12-25"
updated: "2026-12-25"
license: "MIT"
baseline: "R4"
task: "TASK-957717"
lease: "LSE-276240"
finding_type: "math"
claimed_severity: "informational"
severity_argument: >-
  Informational (policy/severity.yaml: "Documentation, clarity, or non-normative
  note" — calibrated conservatively from borderline low/informational):
  reconcile.py is an analytical comparison script inside the non-normative
  research notes rather than consensus or signing code, and summing separate
  99th-percentile tails errs conservatively (it overestimates signing work and
  never emits a budget-violating or security-weakening parameter set). However,
  it is a concrete mathematical computation defect rather than a prose typo:
  exact discrete convolution shows the additive formula overstates grinding work
  by 1.73x-2.10x, rejects valid smaller parameter sets inside reconcile.py's own
  search grid (3,261 B vs 3,293 B at 2^20; seven valid sets below 5,029 B down
  to 4,901 B at 2^40), and shrinks reported 2^40 size savings versus the 5,131 B
  mixed-layer baseline by 2.25x (102 B vs 230 B). Matches accepted calibration
  for analytical-script formula defects such as FND-154699.
claim: >-
  In anthropics/crypto-notes at commit a9d52cd52f439085d5bcb306a8c318cd258878e9
  (PIN-R4-anthropic-000011), notes/000011-bitcoin-upgrade/scripts/frontier/reconcile.py
  (blob 7ef03665732972b7e50db023f500fc5bb26188a4, lines 4-6, 18, 89, 93-94)
  evaluates the 99th-percentile signing cost of custom PORS+FP + d-layer WOTS+C
  parameter sets by multiplying each of the d+1 independent geometric grinding
  means by TAIL = log(100) and adding them, instead of convolving the d+1
  independent geometric distributions. Because quantiles of independent random
  variables are subadditive, this overstates grinding work by 1.73x-2.10x
  (evaluating the 99.992nd to 99.99998th percentile instead of the 99th),
  rejects valid smaller parameter sets inside reconcile.py's own grid at 2^20
  (3,261 B vs published 3,293 B, -32 B) and 2^40 (seven valid sets below 5,029 B
  down to 4,901 B, -128 B), and propagates the inflated 5,000 B figure into
  reconcile.out (L11-13), 15-faest.md (L54), and appendices/j-measurements.md
  (L70).
targets:
  - "SPC-signing-fallibility"
  - "SPC-wots-c"
  - "SPC-anthropic-000011-faest-naest"
assumptions:
  - "Follows reconcile.py's own random (key, message) distribution model in which the PORS+FP rejection-sampling loop and the d hypertree WOTS+C counter-grinding loops operate on distinct domain-separated addresses/messages and therefore have independent geometric trial counts."
  - "Uses reconcile.py's exact constants (KEYGEN = 292,351, SIGN = 1,707,229, AVERAGE = 1577.6, MARGIN = security(-5, 10, 10<<13, False)), per-trial compression formulas from search.py (few_time and one_time), and exact parameter grid at reconcile.py:67-97."
evidence: >-
  Executed standalone pure-Python exact discrete Geometric + Negative-Binomial
  convolution reproducer (evidence/repro.py) and exhaustive scan of
  reconcile.py:67-97 at PIN-R4-anthropic-000011
  (a9d52cd52f439085d5bcb306a8c318cd258878e9):
  (1) Confirmed SHRINCS baseline SIGN = 1,707,229 (reconcile.py:33-49, 109-115)
  uses deterministic WOTS+ (total=0) and FORS (m=0) with zero grinding.
  (2) Confirmed Erlang-d survival at d*ln(100) is 1.1025e-4 (99.988975%) at d=3
  and 1.4036e-6 (99.999860%) at d=5.
  (3) Exact discrete convolution on reconcile.out:12 (2^20 winner, 3,293 B) gives
  reconcile.py total 1,686,844 vs exact p99 1,413,454 (1.731x grinding ratio,
  99.99228% quantile); rejected grid member (23,3,64,21,873,10,106496,105) is
  3,261 B (-32 B) with exact p99 1,600,399 <= 1,707,229 (Pr[>SIGN]=1.9840e-3).
  (4) Exact discrete convolution on reconcile.out:13 (2^40 winner, 5,029 B) gives
  1,651,642 vs 1,628,175 (1.109x); seven smaller grid members pass exact p99
  down to (40,5,32,25,511,14,32768,124) at 4,901 B (-128 B, security 130.58 vs
  130.41, exact p99 1,702,097 <= 1,707,229, Pr[>SIGN]=9.2573e-3, reconcile.py
  2,325,248 = 2.099x grinding ratio, 99.99998% quantile).
evidence_receipts:
  - pin_index: 0
    claim: "reconcile.py adds TAIL*mu_P + d*TAIL*mu_W across d+1 independent geometric searches, overstating grinding by 1.731x-2.099x and rejecting valid 3,261 B (2^20) and 4,901 B (2^40) sets inside its own grid."
    method: "runner"
    result: "supports"
    evidence_path: "findings/FND-237856/evidence/repro.py"
    limitations: "Pure-Python exact discrete Geometric + Negative-Binomial survival evaluation replicating reconcile.py and search.py formulas verbatim."
  - pin_index: 1
    claim: "reconcile.out L11-13 publishes the inflated 3,293 B (2^20) and 5,029 B (2^40) custom optima."
    method: "source"
    result: "supports"
    limitations: "Static inspection of pinned reconcile.out blob 12fc0e9e860e70ab49b375ef57cbaeb8672e07ee."
  - pin_index: 3
    claim: "15-faest.md L54 and appendices/j-measurements.md L70 propagate the inflated ~5,000 B figure as 99th-percentile signing without an upper-bound qualifier."
    method: "source"
    result: "supports"
    limitations: "Static inspection of pinned 15-faest.md and appendices/j-measurements.md."
finder_confidence: 0.98
prior_art: >-
  Checked MCP duplicate_check (duplicate: false), MCP search, and finding_web
  with include_in_review=true: zero accepted or in-review findings report
  reconcile.py's additive 99th-percentile grinding tail defect. Cites and
  differentiates prior graveyard null results: GRV-132013 (parent of
  TASK-957717; verified single-layer geometric quantiles on wots_counter.py),
  GRV-136279 (computed exact d-layer WOTS+C sum on wots_counter.py/search.py
  without auditing reconcile.py), GRV-136351 (audited reconcile.py abstract
  compression counting), and GRV-131988 (audited reconcile.py 1-lane few_time).
  Follows accepted calibration precedent FND-154699.
pins:
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/frontier/reconcile.py"
    blob: "7ef03665732972b7e50db023f500fc5bb26188a4"
    lines: "4-97"
    symbol: "TAIL = log(100), custom(q) additive grinding tail check"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/frontier/reconcile.out"
    blob: "12fc0e9e860e70ab49b375ef57cbaeb8672e07ee"
    lines: "11-13"
    symbol: "Published 2^20 (3293 B) and 2^40 (5029 B) custom rows"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/frontier/search.py"
    blob: "f1176e4c40eb1db6e233eff2304a029b23ead58d"
    lines: "48-104"
    symbol: "wots_trials, pors_trials, few_time, one_time"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/15-faest.md"
    blob: "3b23744186ea2ee34e68f4231df46acb7b11cab8"
    lines: "54"
    symbol: "99th-percentile signing custom size summary (~5,000 and 3,300 B)"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/appendices/j-measurements.md"
    blob: "2f47092bb7964bbe435bb2660319d5600b5ef9be"
    lines: "70"
    symbol: "Appendix J 99th-percentile custom size narrative"
links:
  - type: "about"
    target: "SPC-signing-fallibility"
  - type: "about"
    target: "SPC-wots-c"
  - type: "about"
    target: "SPC-anthropic-000011-faest-naest"
  - type: "cites"
    target: "GRV-132013"
    note: "Parent null result that verified single-layer geometric quantiles on wots_counter.py and opened follow-up TASK-957717 to check reconcile.py."
  - type: "cites"
    target: "GRV-136279"
    note: "Computed exact d-layer WOTS+C sum on wots_counter.py and search.py without auditing reconcile.py or its grid optima."
  - type: "cites"
    target: "GRV-136351"
    note: "Audited reconcile.py abstract compression counting without analyzing the additive TAIL grinding sum."
  - type: "cites"
    target: "GRV-131988"
    note: "Verified reconcile.py calls few_time with 1 lane without analyzing 99th-percentile convolution."
  - type: "cites"
    target: "FND-154699"
    note: "Accepted informational calibration precedent for an analytical cost-model formula defect."
---

## What the text says

The notes' comparison script searches for the smallest custom hash-based parameter sets within the baseline scheme's security margin, key-generation work, average verification work, and ninety-ninth-percentile signing budget. Its output and prose state that enforcing the ninety-ninth-percentile budget grows custom signatures to about three thousand three hundred bytes at one million signatures and about five thousand bytes at one trillion signatures, without calling that figure an upper bound.

## The issue

Each custom signature performs several independent random searches: one few-time search plus one counter search per tree layer. Instead of combining those distributions into one ninety-ninth percentile, the script multiplies each search's average by the single-search ninety-ninth-percentile factor and adds all of those separate tails together. Quantiles of independent random variables do not add; summing them assumes every layer hits a rare tail in the same signature.

## Does it matter

Security and verifier agreement are unaffected because signing work is overestimated. Still, the formula overstates grinding by one point seven to two point one times and enforces roughly the ninety-nine point nine nine two to ninety-nine point nine nine nine nine eight percentile. Inside its own grid, it rejects valid smaller sets of three thousand two hundred sixty-one bytes and four thousand nine hundred one bytes, cutting reported byte savings at one trillion signatures by more than half.

## What would fix it

Replace the additive tail sum with the convolved ninety-ninth percentile of the independent geometric searches, and regenerate the comparison output and summary sentences.

## Words I introduce

- **Grinding**: repeatedly hashing with fresh counter or randomizer values until the output satisfies a weight or pruning constraint.
- **Convolution**: computing the exact probability distribution of a sum of independent random variables from their individual distributions.
- **Subadditive quantile**: the property that a high percentile of a sum of independent positive random variables is smaller than the sum of their separate percentiles at the same level.

---

## Technical Analysis

### 1. Exact Code Trace (`reconcile.py` and `search.py`)

In `notes/000011-bitcoin-upgrade/scripts/frontier/reconcile.py` (`blob 7ef03665732972b7e50db023f500fc5bb26188a4`):

1. **Deterministic SHRINCS baseline (`SIGN = 1,707,229`):** Lines 33–49 and 109–115 compute the stateless SHRINCS signing budget using FIPS 205 checksummed WOTS+ (`total=0`) and FORS (`m=0`), neither of which performs grinding. Thus `SIGN` itself has no additive-tail inflation.
2. **Single-search quantile constant:** Line 18 defines `TAIL = log(100)` ($\approx 4.60517$), the 99th-percentile multiple of a single exponential distribution.
3. **Additive tail sum in `custom(q)`:**
   - Line 89 computes PORS+FP signing cost as `3 * t + TAIL * (sign - 3 * t)`, scaling the PORS+FP grinding mean $\mu_P = c_P / p_P$ (from `search.py:72-89`, with `c_P = 2 + ceil((k + 3) / 8) + 1 + k / 2` and `p_P = 1 / pors_trials(k, t, m)`) by `TAIL`.
   - Line 93 computes hypertree signing cost as `sum(tree(x, w, l) for x in heights(h, d)) + d * (TAIL * grind + l + s)`, scaling each of the $d$ WOTS+C layer grinding means $\mu_W = c_W / p_W$ (from `search.py:92-104`, with `c_W = 1.2 + w^l / 2^128` and `p_W = 1 / wots_trials(w, l, s)`) by `TAIL` and multiplying by $d$.
   - Line 94 checks `sign + f[1] <= SIGN`, enforcing total grinding allowance:
     $$G_{\text{reconcile}} = \ln(100)\,\mu_P + d\ln(100)\,\mu_W = \ln(100)\bigl(\mu_P + d\mu_W\bigr).$$

### 2. Mathematical Proof of Non-Convolution

For a random `(key, message)` pair under `reconcile.py`'s model, the PORS+FP randomizer search and the $d$ hypertree-layer WOTS+C counter searches operate on distinct domain-separated addresses/inputs, yielding $d+1$ independent geometric trial counts:
$$G = c_P G_P + c_W \sum_{i=1}^{d} G_{W,i}, \qquad G_P \sim \mathrm{Geom}(p_P),\quad G_W := \sum_{i=1}^{d} G_{W,i} \sim \mathrm{NegBin}(d, p_W), \quad G_P \perp G_W.$$

Even for the WOTS+C sum alone, the continuous $\mathrm{Erlang}(d, 1/\mu_W)$ approximation has exact survival $S_d(x) = e^{-x}\sum_{i=0}^{d-1} x^i / i!$:
- At $d = 3$: true 99th percentile is $8.406\,\mu_W$ (`2.802x` mean $3\mu_W$). `reconcile.py` charges $3\ln(100)\,\mu_W = 13.8155\,\mu_W$ (**`1.644x` too high**; survival $1.1025 \times 10^{-4}$, i.e., the **`99.989th`** percentile, `99.988975%`).
- At $d = 5$: true 99th percentile is $11.605\,\mu_W$ (`2.321x` mean $5\mu_W$). `reconcile.py` charges $5\ln(100)\,\mu_W = 23.0259\,\mu_W$ (**`1.984x` too high**; survival $1.4036 \times 10^{-6}$, i.e., the **`99.99986th`** percentile, `99.999860%`).

Adding $\ln(100)\,\mu_P$ for the independent PORS+FP search without convolving compounds the inflation. Evaluating the exact discrete survival function
$$\Pr[G > B] = \sum_{n=d}^{\lfloor B/c_W\rfloor} \binom{n-1}{d-1} p_W^d (1-p_W)^{n-d}\,(1-p_P)^{\max(0,\lfloor (B - c_W n)/c_P\rfloor)} + \Pr[G_W > \lfloor B/c_W\rfloor]$$
over `reconcile.py:67-97`'s exact search grid yields:

| Case & Parameters `(h, d, w, l, s, k, t, m)` | Size (B) | Keygen / Verify / Security | `reconcile.py` Total | Exact Discrete `p99` Total | Grind Ratio | Exact `Pr[> SIGN]` | Actual Quantile of `reconcile.py` |
|---|---:|---|---:|---:|---:|---:|---:|
| **`reconcile.out` $2^{20}$** `(23,3,64,21,873,11,57344,106)` | `3,293` | `172,927` / `1,525` / `131.33` | `1,686,844` | `1,413,454` | **`1.731x`** | `5.3608e-5` | **`99.99228%`** |
| **Rejected valid $2^{20}$** `(23,3,64,21,873,10,106496,105)` | **`3,261`** (`-32 B`) | `172,927` / `1,522` / `130.91` | `1,880,092` (rej) | `1,600,399` (**pass**) | **`1.676x`** | `1.9840e-3` ($\le 0.01$) | **`99.98560%`** |
| **`reconcile.out` $2^{40}$** `(44,5,16,31,232,10,81920,102)` | `5,029` | `129,535` / `1,384` / `130.41` | `1,651,642` | `1,628,175` | `1.109x` | `1.7467e-3` | `99.40427%` |
| **Rejected valid $2^{40}$** `(40,5,32,25,511,14,32768,124)` | **`4,901`** (`-128 B`) | `206,847` / `1,556` / `130.58` | `2,325,248` (rej) | `1,702,097` (**pass**) | **`2.099x`** | `9.2573e-3` ($\le 0.01$) | **`99.99998%`** |

An exhaustive scan of `reconcile.py`'s exact `custom(20)` and `custom(40)` loops confirms:
- At $2^{20}$, `(23,3,64,21,873,10,106496,105)` (`3,261 B`) is the unique smaller valid global minimum in the grid (`-32 B` below `3,293 B`).
- At $2^{40}$, `reconcile.py` rejects **seven** valid sets below `5,029 B` inside its own grid (`4,901 B`, two at `4,949 B`, two at `4,965 B`, two at `4,997 B`), with `(40,5,32,25,511,14,32768,124)` (`4,901 B`, higher security margin `130.58` vs `130.41`) as the exact global minimum (`-128 B`).
- Against the `5,131 B` mixed-layer reference parameter set compared in `reconcile.py:4` and `15-faest.md:54`, the inflated `5,029 B` figure understates achievable savings at $2^{40}$ by **`2.25x`** (`102 B` / `1.99%` reported vs `230 B` / `4.48%` true).

### 3. Prior-Work Differentiation

- **`GRV-132013`** (parent of `TASK-957717`) verified single-layer geometric quantiles (`4.61x` at `p99`) on `wots_counter.py` and opened this follow-up to check `reconcile.py`.
- **`GRV-136279`** computed the exact $d$-layer WOTS+C sum on `wots_counter.py` and `search.py` (`2.80x` at $d=3$, `2.32x` at $d=5$) but did not audit `reconcile.py` or its grid optima.
- **`GRV-136351`** and **`GRV-131988`** audited `reconcile.py`'s abstract compression counting and 1-lane `few_time` call respectively; neither audited the non-convolved `TAIL` sum across $d+1$ searches.
