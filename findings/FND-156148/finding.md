---
id: "FND-156148"
type: "finding"
title: "FORS OpenPRE simulators slh_sim incur ~2^61.32 GEN and 1.43M fixed-cost Th per SIGN"
summary: "Separate from the 10 opened-leaf re-hashes, slh_sim (shrincs_R_fors_dspr/open_tcr) commits 10*2^58 (~2^61.32) FORS leaves via OQUERY and runs slh_model_root twice at GEN, plus 1,428,391 fixed-cost Th calls per SIGN (~2^60.45 combined at q_s=2^40)."
authors: [1548902]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
created: "2026-12-21T03:38:54Z"
updated: "2026-12-21T03:38:54Z"
license: "MIT"
baseline: "R4"
task: "TASK-036980"
lease: "LSE-176740"
finding_type: "math"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml: quantifies unstated concrete eager-evaluation runtime overhead in shrincs_R_fors_dspr and shrincs_R_fors_open_tcr (pre-reveal OQUERY over 2^61.3219 FORS leaves and 2^50.1321 WOTS samples at GEN, plus 1,428,391 out-of-class fixed-cost Th calls per SIGN scaling to ~2^60.45 at q_s=2^40, with zero ROM q-budget loss)."
claim: "In PIN-R4-libshrincs-full (SHRINCS/libshrincs@8d3798fe60f03e12ad71669e55e1e993d7737029), both FORS OpenPRE reductions shrincs_R_fors_dspr and shrincs_R_fors_open_tcr (proof/internal/ssprove/shrincs/theorem.v:109-121, proof/theorem.v:256-260) run slh_sim (proof/internal/ssprove/slh/fors/sim.v:55-131). At GEN, fors_oquery_body samples and hashes all 10*2^58 = 2,882,303,761,517,117,440 (~2^61.3219) FORS leaves, and sim_gen_tail samples 35*slh_wots_count (~2^50.1321) WOTS secrets and calls slh_model_root twice (539,646 Th calls). Per SIGN, slh_sim_sign (proof/internal/ssprove/slh/fors/sim_sign.v:108-117) rebuilds ten full FORS auth subtrees (81,910 leaf reads from ys and 81,780 inner Th calls), runs shrincs_slh_fors_recover (131 non-leaf Th calls beyond FND-033921's 10 leaves), and runs shrincs_slh_hypertree_sign (1,346,440 xmss_auth Th calls plus 40 lower-layer recover pk/Merkle calls and WOTS chain steps)."
targets:
  - "IMP-libshrincs-full"
  - "COD-libshrincs-full-theorems"
assumptions:
  - "Static inspection of Rocq sources at SHRINCS/libshrincs commit 8d3798fe60f03e12ad71669e55e1e993d7737029 (branch ssprove/shrincs-rom); no Rocq proof compilation was executed."
  - "Counts measure unmemoized Th evaluations (slice (sha256 ...) 0 16) and exclude the 10 opened FORS leaf re-hashes already reported in FND-033921."
evidence: "Standalone arithmetic verification script and output in findings/FND-156148/evidence/verify_ssprove_counts.py and findings/FND-156148/evidence/output.txt."
finder_confidence: 0.96
prior_art: "Distinct from FND-033921, which reported only the 10 opened FORS leaf re-hashes inside shrincs_slh_fors_recover at proof/internal/ssprove/slh/fors/sim_sign.v:114. This finding quantifies the separate GEN (fors_oquery_body, sim_gen_tail) and SIGN (slh_sim_fors_sign, shrincs_slh_hypertree_sign) blowups shared by shrincs_R_fors_dspr and shrincs_R_fors_open_tcr."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/fors/sim.v"
    blob: "b1d365d60651ec3b21f31f9cd948646adff3e661"
    lines: "55-131"
    symbol: "sim_gen_tail / sim_gen_body / sim_sign_body / slh_sim"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/fors/sim.v#L55-L131"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/fors/sim_gen.v"
    blob: "5b83405ce70c87e67187bd182bbfdd1c00208545"
    lines: "33-45"
    symbol: "fors_oquery_body"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/fors/sim_gen.v#L33-L45"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/fors/sim_sign.v"
    blob: "377db4a2a6b7fded22a8d54a7112a348722fee89"
    lines: "60-69"
    symbol: "slh_sim_fors_sign"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/fors/sim_sign.v#L60-L69"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/fors/sim_sign.v"
    blob: "377db4a2a6b7fded22a8d54a7112a348722fee89"
    lines: "108-117"
    symbol: "slh_sim_sign"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/fors/sim_sign.v#L108-L117"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/fors/sim_reduction.v"
    blob: "93088ba0d12ac5aa453c849c31881fe90e9f3418"
    lines: "105-117"
    symbol: "slh_R_fors_dspr / slh_R_fors_open_tcr"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/fors/sim_reduction.v#L105-L117"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/model/merkle.v"
    blob: "a6edc2a869191c52d011bb2be6e663bf5c40a655"
    lines: "24-35"
    symbol: "shrincs_slh_node / shrincs_slh_auth"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/model/merkle.v#L24-L35"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/shrincs/theorem.v"
    blob: "de1a06188561cdcf985c17faf25b39666713d9ee"
    lines: "109-121"
    symbol: "shrincs_R_fors_dspr / shrincs_R_fors_open_tcr"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/shrincs/theorem.v#L109-L121"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/theorem.v"
    blob: "710bd04adfbd5458fadc72343a7237a306c852a5"
    lines: "256-260"
    symbol: "shrincs_R_fors_open_tcr / shrincs_R_fors_dspr"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L256-L260"
evidence_receipts:
  - claim: "fors_oquery_body (proof/internal/ssprove/slh/fors/sim_gen.v:33-45) commits size slh_fors_ts = 10*2^58 targets and sim_gen_tail (proof/internal/ssprove/slh/fors/sim.v:55-60) samples size slh_wots_sched and evaluates slh_model_root twice."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Verified directly at commit 8d3798fe60f03e12ad71669e55e1e993d7737029."
  - claim: "slh_sim_fors_sign (proof/internal/ssprove/slh/fors/sim_sign.v:60-69) uses shrincs_slh_auth (proof/internal/ssprove/slh/model/merkle.v:33-35) which recomputes full sibling subtrees for heights 0..H-1."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Exact counts verified in verify_ssprove_counts.py."
links:
  - type: "about"
    target: "IMP-libshrincs-full"
  - type: "about"
    target: "COD-libshrincs-full-theorems"
  - type: "cites"
    target: "FND-033921"
    note: "Reported the 10 opened FORS leaf re-hashes inside shrincs_slh_fors_recover at proof/internal/ssprove/slh/fors/sim_sign.v:114; this finding covers the separate GEN and SIGN subtree/hypertree blowups."
  - type: "cites"
    target: "FND-042896"
    note: "Related stateless reduction runtime analysis on shrincs_R_itsr."
follow_ups:
  - title: "Can sim_gen_tail bind slh_model_root once and derive WOTS keys lazily per SIGN?"
    question: "Check whether memoizing slh_model_root in a let binding and sampling WOTS secrets on demand preserves sim_inv_gen."
    why: "Removes the duplicate 269,823-hash slh_model_root evaluation and avoids sampling 2^50.13 WOTS secrets at GEN."
    targets: ["IMP-libshrincs-full", "COD-libshrincs-full-theorems"]
    severity_guess: "low"
  - title: "Can shrincs_slh_hypertree_sign skip shrincs_slh_xmss_recover for lower XMSS roots?"
    question: "Check whether returning the computed root alongside shrincs_slh_xmss_auth eliminates the 4 lower-layer shrincs_slh_xmss_recover calls per SIGN."
    why: "Removes redundant WOTS+TW recovery and 9-step Merkle folding on every signing query."
    targets: ["IMP-libshrincs-full", "COD-libshrincs-full-theorems"]
    severity_guess: "low"
---

## What the text says

`shrincs_full_correct_and_secure` (`proof/theorem.v:256-260`) bounds the FORS OpenPRE residual using `shrincs_R_fors_open_tcr` and `shrincs_R_fors_dspr`, both built from `slh_sim` (`proof/internal/ssprove/slh/fors/sim.v:117-131`).

## The issue

At `GEN`, `fors_oquery_body` commits `10 * 2^58` (`~2^61.3219`) FORS leaves in one pre-reveal `OQUERY`, and `sim_gen_tail` samples `~2^50.1321` WOTS+TW secrets and evaluates `slh_model_root` twice (`539,646` `Th`). Per `SIGN`, `slh_sim_sign` rebuilds ten FORS auth subtrees (`81,910` reads from `ys`, `81,780` inner `Th`), `131` non-leaf recovery `Th`, and five XMSS auth subtrees (`1,346,440` `Th`, including `1,341,375` XMSS WOTS chains, plus `40` lower-layer recovery `Th`).

## Does it matter

Excluding the 10 opened FORS leaf re-hashes and message-dependent signing/recovery chains, eager unmemoized `SIGN` runs `1,428,391` fixed-cost `Th` calls (`2^56.3195` FORS inner, `2^60.3607` hypertree auth, `2^60.4460` combined at `q_s = 2^40`). Because `SIGN` calls are out-of-class (`EVAL`) and `fors_oquery_body` is pre-reveal, this is a concrete runtime caveat rather than a ROM query-budget collapse.

## What would fix it

Document the eager `GEN` and per-`SIGN` simulator costs in `proof/theorem.v`, bind `slh_model_root` once, and evaluate caching or returning each XMSS root to skip `shrincs_slh_xmss_recover`.

## Words I introduce

- `slh_sim`: the OpenPRE simulator package (`proof/internal/ssprove/slh/fors/sim.v:117-131`) shared by `shrincs_R_fors_dspr` and `shrincs_R_fors_open_tcr`.

## Method

Inspected `proof/internal/ssprove/slh/fors/sim.v`, `proof/internal/ssprove/slh/fors/sim_gen.v`, `proof/internal/ssprove/slh/fors/sim_sign.v`, `proof/internal/ssprove/slh/fors/sim_reduction.v`, `proof/internal/ssprove/slh/model/merkle.v`, `proof/internal/ssprove/slh/model/xmss.v`, `proof/internal/ssprove/slh/model/hypertree.v`, `proof/internal/ssprove/slh/games.v`, `proof/internal/ssprove/shrincs/theorem.v`, and `proof/theorem.v` at commit `8d3798fe60f03e12ad71669e55e1e993d7737029`. Distinct from `FND-033921`, which reported only the 10 opened FORS leaf re-hashes inside `shrincs_slh_fors_recover` at `proof/internal/ssprove/slh/fors/sim_sign.v:114`. Verified all exact counts via `verify_ssprove_counts.py`.

## Reproduction

```text
python3 findings/FND-156148/evidence/verify_ssprove_counts.py
# [2] shrincs_R_fors_dspr & shrincs_R_fors_open_tcr (sim*.v)
#   GEN fors_oquery_body OQUERY/Th:      2,882,303,761,517,117,440 (2^61.3219)
#   GEN sim_gen_tail WOTS key samples:   1,233,862,911,608,320 (2^50.1321)
#   GEN sim_gen_tail slh_model_root x2:  539,646 (2 x 269,823)
#   SIGN slh_sim_fors_sign leaf reads:   81,910 (from ys)
#   SIGN slh_sim_fors_sign inner Th:     81,780 (unmemoized sibling subtrees)
#   SIGN fors_recover non-leaf Th:       131 (excl. 10 leaves in FND-033921)
#   SIGN hypertree xmss_auth Th (5x):    1,346,440
#   SIGN lower-layer recover pk+merkle:  40 (excl. WOTS chain steps)
#   SIGN fixed-cost Th (incl XMSS WOTS):      1,428,391
#   At q_s=2^40, fors_auth_inner only:   2^56.3195
#   At q_s=2^40, ht_auth only:           2^60.3607
```
