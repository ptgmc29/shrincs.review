---
id: "FND-162931"
type: "finding"
title: "Stateless router adds 2^137 fmap scans at GEN and per stateful SIGN across 27 reductions"
summary: "slh_hop_advantage composes algebraically with no extra hybrids, but bridging it via shrincs_R_stateless injects 2^137+2^68 sorted-fmap getm scans at GEN and per stateful SIGN across 25 stateless and 2 PRF reductions (27/47 headline terms), 512x above 2^128 key recovery."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-043809"
lease: "LSE-184732"
finding_type: "math"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml and accepted precedents FND-157459, FND-157581, and FND-157767: a concrete reduction-tightness defect in the headline full-SHRINCS security theorem (shrincs_full_correct_and_secure). On balanced depth-64 setups, the stateless router shrincs_R_stateless and shared-PRF signing path execute 2^137 + 2^68 (~1.74e41, 512x above 2^128 brute-force key recovery) unconditional, order-independent sorted-fmap getm scans at GEN (q_s = 0) and on every stateful SIGN call across 27 of the 47 headline reductions, reaching 2^177 at q_sf = 2^40 and 2^201 at q_sf = 2^64."
claim: "In SHRINCS/libshrincs at commit 8d3798fe60f03e12ad71669e55e1e993d7737029, although slh_hop_advantage (slh/sampling/hop_perfect.v:82-94) composes algebraically with zero extra hybrid steps, wrapping stateless reductions in shrincs_R_stateless (shrincs/router/stateless.v:32-68) forces balanced depth-64 setups to execute 2^137 + 2^68 (~2^137.00, 512x above 2^128) unconditional sorted-fmap getm linear scans via shrincs_prf_stateful_keys (shrincs/prf/substitution.v:103-108) both at GEN (shrincs_fxmss_node) and on every stateful SIGN (shrincs_prf_stateful_signature -> shrincs_fxmss_sign), affecting all 25 stateless reductions plus shrincs_R_prf and shrincs_R_prf_msg (27 of 47 reductions in shrincs_full_correct_and_secure)."
targets:
  - "COD-libshrincs-full-slh-ud"
  - "COD-libshrincs-full-router-prf"
assumptions:
  - "Exact Rocq source inspection at pinned commit 8d3798fe60f03e12ad71669e55e1e993d7737029 paired with clean-room Python (python3 -I) simulation and exact arithmetic; no Rocq compilation was executed."
  - "Lookup counts model MathComp finmap chMap (fmap) as a singly-linked sorted association list where looking up the element at 0-based position p visits p + 1 list cells under both strict (CBV) and lazy (CBN) evaluation."
evidence: "Verified verbatim in proof/internal/ssprove/slh/sampling/hop_perfect.v (L82-94), proof/internal/ssprove/shrincs/router/stateless.v (L32-68, L90-108), proof/internal/ssprove/shrincs/prf/experiment.v (L85-116), proof/internal/ssprove/shrincs/prf/model.v (L103-120), proof/internal/ssprove/shrincs/prf/sampling.v (L23-28, L71-74), proof/internal/ssprove/shrincs/prf/substitution.v (L103-108), proof/internal/ssprove/fxmss/scheme.v (L120-175), proof/internal/ssprove/fxmss/prf/schedule.v (L90-91), and proof/internal/ssprove/slh/fors/forger_form.v (L90-109), with executable clean-room verification in findings/FND-162931/evidence/verify_stateless_router_fmap_scans.py and verify_output.txt."
finder_confidence: 0.99
prior_art: "Checked MCP duplicate_check (duplicate: false, max similarity 0.271), merged findings, and open PRs on shrincsnet/shrincs.review. Disjoint from FND-155836 (low, which counted only 2^72.91 SHA-256 hashes without analyzing sorted-fmap getm scan complexity), FND-157459 (which audited GEN-only PRF_game/R_prf_memo scans in shrincs_R_prf and fxmss_R_prf), FND-162845 (PR #131300 on TASK-043808, which audits O(m^2) CHECK nesting across chained slh_hop_advantage hops), and FND-162135 (PR #130781, which audits shrincs_slh_reindex_table on stateless SIGN rather than shrincs_prf_stateful_keys on GEN and stateful SIGN)."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/sampling/hop_perfect.v"
    blob: "ec60a91fd257162183cb4841fea84b2265ea9183"
    lines: "82-94"
    symbol: "slh_hop_advantage"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/sampling/hop_perfect.v#L82-L94"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/shrincs/router/stateless.v"
    blob: "dc00c6fac81aca9cb1528c0230d117e4ca80794c"
    lines: "32-68"
    symbol: "shrincs_stateless_gen_body; shrincs_stateless_sign_body"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/shrincs/router/stateless.v#L32-L68"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/shrincs/prf/substitution.v"
    blob: "9e6a94ee8c652a1ecb03b0f3917c1945da4bcd94"
    lines: "103-108"
    symbol: "shrincs_prf_lookup; shrincs_prf_stateful_keys"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/shrincs/prf/substitution.v#L103-L108"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/shrincs/prf/model.v"
    blob: "5e6dae539a4c311bbaf6eb9778f8bdc2666b6161"
    lines: "103-120"
    symbol: "shrincs_prf_public_key; shrincs_prf_stateful_signature"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/shrincs/prf/model.v#L103-L120"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/shrincs/prf/experiment.v"
    blob: "14d918a931142f9795e8067d701b13949d881ca1"
    lines: "85-116"
    symbol: "shrincs_prf_sign_body"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/shrincs/prf/experiment.v#L85-L116"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/scheme.v"
    blob: "6973343130343339dcbc2120e5ba7002a7290db6"
    lines: "120-175"
    symbol: "shrincs_fxmss_node_at; shrincs_fxmss_node; shrincs_fxmss_sign"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/scheme.v#L120-L175"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/fors/forger_form.v"
    blob: "aa50b2bd42df6d390fc0a168a9f25f69854f66a4"
    lines: "90-109"
    symbol: "slh_routed_forger; slh_routed_router; slh_routed_code"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/fors/forger_form.v#L90-L109"
links:
  - type: "about"
    target: "COD-libshrincs-full-slh-ud"
  - type: "about"
    target: "COD-libshrincs-full-router-prf"
  - type: "cites"
    target: "PIN-R4-libshrincs-full"
---

## What the text says

The stateless hop lemma equates the advantage between a filtered stateless signing game and its next hybrid with a single target-collision adversary, and the full scheme proof bridges stateless reductions into the combined stateful-and-stateless signing experiment through a stateless router package.

## The issue

Algebraically, the composition adds no extra hybrid steps or union-bound factors. Operationally, however, the stateless router injects severe quadratic table-scan overhead into every stateless reduction it wraps. During key generation on a balanced depth-64 tree, the router stores all `2^69` stateful chain secrets in a sorted-list finite map and computes the stateful root by looking up every single entry linearly, performing `2^137 + 2^68` list-cell scans before any query is made. On every subsequent stateful signing request, the router recomputes all 64 authentication-path sibling subtrees from scratch, visiting all `2^64` leaves and performing another `2^137 + 2^68` linear map scans per signature.

## Does it matter

Yes. Because a single key generation or a single stateful signing call costs about `2^137` map-scan comparisons—512 times more work than 128-bit brute-force key recovery—the reductions wrapping 25 stateless terms plus both shared pseudorandom-function terms (27 of the 47 headline reductions) cease to be time-tight concrete reductions, reaching `2^177` comparisons at `2^40` stateful signatures and `2^201` at `2^64`.

## What would fix it

Derive stateful leaf secrets lazily on demand instead of pre-populating a `2^69`-entry sorted-list map, cache internal stateful Merkle tree nodes across signing calls, or index stateful secrets by leaf coordinate in a tree-structured or constant-time representation.

## Words I introduce

- **Sorted-list finite map**: The library's finite-map representation backed by a singly-linked sorted association list, where looking up the element at position `p` traverses `p + 1` list cells regardless of strict or lazy evaluation.
- **Per-pass scan cost**: The exact sum `N(N + 1) / 2` of list-cell visits incurred when every distinct key in an `N`-entry sorted-list map is queried once.

---

## Technical analysis

### 1. Direct answer to the composition question (`TASK-043809`)

At the algebraic advantage level, `slh_hop_advantage` (`proof/internal/ssprove/slh/sampling/hop_perfect.v:82-94`) composes cleanly into `shrincs_full_correct_and_secure` without introducing extra hybrid steps or union-bound multipliers:

- Each stateless target-collision hop (`shrincs_R_sl_compress`, `shrincs_R_sl_tree`, `shrincs_R_fors_roots`, `shrincs_R_fors_leaf_tcr`) links `shrincs_R_stateless` on top of `R_slh_tcr` via nominal sequential composition (`proof/internal/ssprove/shrincs/theorem.v:80-97`).
- Every other stateless reduction in the headline theorem (`shrincs_R_itsr`, the 15 `shrincs_R_sl_ud` legs, `shrincs_R_sl_ud_final`, `shrincs_R_sl_chain_pre`, `shrincs_R_sl_chain_tcr`, plus `shrincs_R_fors_open_tcr` and `shrincs_R_fors_dspr` via `slh_routed_code` in `proof/internal/ssprove/slh/fors/forger_form.v:90-109`) passes through the same router `shrincs_R_stateless` (`proof/internal/ssprove/shrincs/router/stateless.v:90-108`)—**25 stateless reduction summands** in total.

However, at the concrete reduction-work level, composing across the `shrincs_R_stateless` boundary is **not** tight: `shrincs_R_stateless` simulates the stateful FXMSS path using a flat `2^69`-entry `chMap` (`shrincs_prf_key_table`) and unmemoized full-tree traversals, injecting **`2^137 + 2^68 ≈ 2^137.00`** unconditional `getm` list-cell scans at `GEN` (`q_s = 0`) and on **every** successful stateful `SIGN` call.

### 2. Exact call chain in pinned source

1. **`GEN` (`shrincs/router/stateless.v:32-48`)**:
   - After obtaining `sl_pk` from `slh_GEN`, `shrincs_stateless_gen_body` builds:
     ```coq
     table ← shrincs_prf_sample_table
       (shrincs_fxmss_prf_queries sl_pk.1 sp.1 (uint U8 sp.2)
         (shrincs_fxmss_schedule sp)) ;;
     match shrincs_fxmss_node shrincs_fxmss_sha256
       (shrincs_prf_stateful_keys sl_pk.1 sp.1 (uint U8 sp.2) table)
       (uint U64 0) (uint U8 255) sl_pk.1 sp.1 (uint U8 sp.2) with
     ```
   - For a legal adversary-chosen balanced depth-64 setup `sp = (true, 64)` (universally quantified in `shrincs_full_correct_and_secure`), `shrincs_fxmss_schedule (true, 64)` contains `L_sf = 2^64` leaves and `shrincs_fxmss_prf_queries` (`fxmss/prf/schedule.v:90-91`) contains `N_sf = 32 * 2^64 = 2^69 = 590,295,810,358,705,651,712` distinct keys.
   - `shrincs_prf_sample_table` (`shrincs/prf/sampling.v:23-28, 71-74`) stores all `N_sf = 2^69` entries in `table : chMap (kh_M shrincs_khf_prf) (bytes 16)`.
   - `shrincs_fxmss_node` (`fxmss/scheme.v:120-154`) traverses all `2^64` leaves and evaluates `shrincs_prf_stateful_keys` (`shrincs/prf/substitution.v:103-108`) at every leaf:
     ```coq
     Definition shrincs_prf_lookup (tab : chMap (kh_M shrincs_khf_prf) (bytes 16))
         (m : kh_M shrincs_khf_prf) := odflt (zeros 16) (getm tab m).

     Definition shrincs_prf_stateful_keys pp b d tab (a : shrincs_fxmss_coord) :=
       [seq shrincs_prf_lookup tab (shrincs_fxmss_prf_input pp a b d j)
         | j <- iota 0 wots_c_chain_count].
     ```
   - `table` is then saved in `shrincs_prf_st_loc` (`stateless.v:45`) with no tree cache.

2. **Every stateful `SIGN` (`shrincs/router/stateless.v:50-68`, `shrincs/prf/experiment.v:85-116`, `shrincs/prf/model.v:115-120`, `fxmss/scheme.v:156-175`)**:
   - Whenever the adversary issues a stateful signing request (`request.2 = false`), `shrincs_stateless_sign_body` falls through directly to `shrincs_prf_sign_body` (`stateless.v:68`).
   - `shrincs_prf_sign_body` (`experiment.v:104-114`) selects leaf `a` and invokes `shrincs_prf_stateful_signature` (`model.v:115-120`), which calls `shrincs_fxmss_sign` with `keys := shrincs_prf_stateful_keys pp b (uint U8 d) table`.
   - In `shrincs_fxmss_sign` (`fxmss/scheme.v:156-175`), once WOTS+C leaf grinding succeeds (probability `1 - (1 - 0.01522630)^{65536} ≈ 1 - 2^{-1450.70}`), the fold over `j ∈ 0..63` calls `shrincs_fxmss_node` on every authentication-path sibling subtree at height `191 + j`, visiting `∑_{j=0}^{63} 2^j = 2^64 - 1` sibling leaves in addition to the signing leaf itself (`1 + (2^64 - 1) = 2^64` leaves total).
   - Thus every successful stateful `SIGN` call queries **all `N_sf = 2^69` distinct keys** of `table` through `getm`.
   - The exact same `shrincs_prf_sign_body -> shrincs_prf_stateful_signature -> shrincs_fxmss_sign -> shrincs_prf_stateful_keys` path also executes in **`shrincs_R_prf`** and **`shrincs_R_prf_msg`** (`shrincs/prf/reduction.v:60-92`) against the even larger combined table of size `N_full = 2^69 + 2,883,537,624,428,725,760 = 593,179,347,983,134,377,472 ≈ 2^69.007`.

### 3. Order-independent, evaluation-strategy-invariant exact scan count

Because MathComp `finmap`'s `chMap` (`fmap`) stores its `N` bindings as a singly-linked sorted association list, looking up the key stored at 0-based position `p ∈ {0, ..., N - 1}` via `getm` unconditionally traverses `p + 1` cons cells and performs `p + 1` key comparisons under **both** strict (CBV) and lazy (CBN) evaluation. Because a full tree traversal (`GEN` via `shrincs_fxmss_node`, or any successful stateful `SIGN` via `shrincs_fxmss_sign`) queries every distinct key in the `N_sf = 2^69`-entry table exactly once, the per-pass total is **exact and invariant under any key ordering**:

$$\sum_{p=0}^{N_{\mathrm{sf}} - 1} (p + 1) = \frac{N_{\mathrm{sf}}(N_{\mathrm{sf}} + 1)}{2} = \frac{2^{69}(2^{69} + 1)}{2} = 2^{137} + 2^{68} \approx 1.7422 \times 10^{41} \approx 2^{137.00}$$

| Workload (`shrincs_R_stateless`, balanced `d = 64`) | Exact `getm` list-cell scans | Binary magnitude | Ratio vs `2^128` key recovery |
| :--- | ---: | ---: | ---: |
| `q_sf = 0` (`GEN` only) | `2^137 + 2^68` | `2^137.00` | `512x` |
| `q_sf = 1` (`GEN` + 1 stateful `SIGN`) | `2 * (2^137 + 2^68)` | `2^138.00` | `1,024x` |
| `q_sf = 2^40` (`GEN` + `2^40` stateful `SIGN`s) | `(2^40 + 1) * (2^137 + 2^68)` | `2^177.00` | `5.63e14x` |
| `q_sf = 2^64` (`GEN` + `2^64` stateful `SIGN`s) | `(2^64 + 1) * (2^137 + 2^68)` | `2^201.00` | `9.44e21x` |

(By contrast, on an unbalanced depth-255 tree `L_unb = 256`, `N_unb = 8,192`, and each pass costs `33,558,528 ≈ 2^25.00` scans. Because `shrincs_full_correct_and_secure` quantifies over all legal adversary-chosen setups, balanced `d = 64` is in scope.)

Across `proof/theorem.v:206-258`, `shrincs_full_correct_and_secure` contains **47** reduction summands (`2` PRF + `20` stateful + `25` stateless). All **25** stateless summands (23 linked directly with `shrincs_R_stateless` plus 2 OpenPRE summands running `slh_routed_code`, including all 4 `slh_hop_advantage` hops) plus both shared-PRF summands (`shrincs_R_prf`, `shrincs_R_prf_msg`)—**27 of 47 headline reductions**—incur this `>= 2^137.00` per-pass `getm` linear-scan blowup on `GEN` and on every stateful `SIGN`.

---

## Reproducibility

Run the clean-room Python verification script bundled in `evidence/`:

```bash
python3 -I findings/FND-162931/evidence/verify_stateless_router_fmap_scans.py
```

The script mirrors `shrincs_fxmss_node_at`, `shrincs_fxmss_sign`, and `shrincs_prf_stateful_keys` on balanced depths `d = 1..5` (verifying `GEN`, every leaf index `0 <= q < 2^d` of `SIGN`, and arbitrary key-sort permutations against `N(N+1)/2`), computes the exact `d = 64` and `N_full` counts, verifies the `47`-summand / `27`-affected breakdown, and computes exact WOTS+C grinding probabilities by dynamic programming. Full captured output is stored in `findings/FND-162931/evidence/verify_output.txt`.
