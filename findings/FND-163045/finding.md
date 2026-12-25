---
id: "FND-163045"
type: "finding"
title: "Stateful leaf reductions run 2^128 digest fmap scans at GEN and 2^129 list steps across SIGN"
summary: "Across all 18 stateful FXMSS leaf reductions, leaf_digest_total and batch leaf_committed_digest perform 2^128 + 2^64 linear fmap scans at GEN (even at q_s = 0), and prepared_leaf_sign / leaf_ctx_ud_sign rebuild the 2^64 schedule and scan slog/entries linearly for 2^129 - 2^64 SIGN steps."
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
task: "TASK-042196"
lease: "LSE-184860"
finding_type: "math"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml (measurable loss of concrete security margin while the algebraic SSProve proof remains intact). Across all 18 stateful FXMSS leaf reductions in standalone fxmss_secure and full-SHRINCS shrincs_full_secure (R_grind, R_compress, R_chain_tcr, R_chain_pre, and all 14 R_ud legs via C_leaf_roots/C_leaf_prepared_ud), GEN executes two full passes of linear fmap getm lookups over a 2^64-entry digest table (leaf_digest_total then batch leaf_committed_digest), totaling 2^128 + 2^64 comparisons at q_s = 0 alone (18 * (2^128 + 2^64) ~= 2^132.17 across the 18 legs). Independently, prepared_leaf_sign and leaf_ctx_ud_sign rematerialize the 2^64-element schedule and linearly scan slog/entries on every SIGN (2^129 - 2^64 steps at q_s = 2^64), plus up to 3 * 2^64 - 1 steps per CHECK. Because each reduction exceeds 2^128 runtime already at q_s = 0 (and 2^129.58 at q_s = 2^64), any time-bounded classical or QROM instantiation of these 18 stateful leaf terms becomes vacuous (0 bits), directly contradicting proof/theorem.v lines 99-104 ('up to about 2^72 evaluations')."
claim: "In SHRINCS/libshrincs at commit 8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full), all 18 inner stateful FXMSS leaf reductions in fxmss_secure and shrincs_full_secure (R_grind, R_compress, R_chain_tcr, R_chain_pre, and the 14 R_ud legs via C_leaf_roots and C_leaf_prepared_ud) execute two full linear fmap lookup passes over the 2^64-entry digest table sd during GEN (leaf_digest_total and batch leaf_committed_digest: 2^128 + 2^64 getm visits per reduction even at q_s = 0) and rematerialize shrincs_fxmss_schedule plus linearly scan slog/entries on every SIGN inside prepared_leaf_sign and leaf_ctx_ud_sign (q_s * 2^64 + q_s * (q_s - 1) = 2^129 - 2^64 steps at q_s = 2^64), plus up to 3 * 2^64 - 1 steps per CHECK, driving concrete reduction runtime past 2^128 even for zero-signature adversaries."
targets:
  - "COD-libshrincs-full-fxmss-core"
  - "COD-libshrincs-full-fxmss-leaf"
assumptions:
  - "Balanced FXMSS depth d = 64 (sp = (true, 64), legal under shrincs_fxmss_structure_legal, leaf count N = 2^64), where shrincs_fxmss_digest_table is a MathComp/extructures chMap (sorted association list) of N entries and seq operations (size, in_mem, nth) traverse linked lists linearly."
  - "The algebraic SSProve equations in fxmss_secure and shrincs_full_secure remain valid; concrete runtime loss arises when instantiating primitive assumptions with time-bounded classical or QROM bounds."
evidence: "Verbatim inspection of commitments.v, prepared.v, compress/{reduction,hop}.v, grind/reduction.v, chain_tcr/reduction.v, chain_pre/reduction.v, context.v, uniform.v, and prepare.v, plus clean-room Python verifier findings/FND-163045/evidence/verify_prepared_leaf_gen_sign_cost.py (output in verify_output.txt) confirming exact closed-form counts for d = 1..5 (including permutation invariance of fmap order) and exact big-integer counts at d = 64."
evidence_receipts:
  - claim: "leaf_digest_total (commitments.v:20-22) and leaf_committed_digest (commitments.v:24-26) scan chMap sd with getm for every scheduled leaf, giving N*(N+1) = 2^128 + 2^64 visits at GEN even when q_s = 0."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Verified by clean-room Python simulation of sorted-list fmap getm for d=1..5 (both ordered and shuffled keys) and exact arithmetic at d=64; no Rocq extraction executed."
    evidence_path: "findings/FND-163045/evidence/verify_prepared_leaf_gen_sign_cost.py"
  - claim: "r_compress_eval_sim (compress/hop.v:317-357) leaves prepared_leaf_st_loc None when sampling pp on pre-GEN EVAL via r_compress_inv_no_seed and r_compress_inv_pin, so pre-GEN EVAL does not break GEN preconditions or bias sd."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of compress/hop.v:317-357 and compress/sampling.v:319-351."
  - claim: "prepared_leaf_sign (prepared.v:82-92) and leaf_ctx_ud_sign (context.v:471-477) across all 18 stateful leaf legs rebuild shrincs_fxmss_schedule and linearly scan slog/entries on every SIGN for q_s * 2^64 + q_s * (q_s - 1) = 2^129 - 2^64 steps at q_s = 2^64."
    pin_index: 2
    method: "runner"
    result: "supports"
    limitations: "Verified by clean-room Python execution across d=1..5 and exact arithmetic at d=64."
    evidence_path: "findings/FND-163045/evidence/verify_output.txt"
  - claim: "r_compress_gen, r_grind_gen, r_chain_tcr_gen, r_chain_pre_gen, and leaf_ctx_ud_gen + leaf_grind_batch all execute both #assert leaf_digest_total and batch leaf_committed_digest, and their *_check handlers rebuild shrincs_fxmss_schedule plus run nth and leaf_committed_digest."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static inspection of pinned Rocq sources at commit 8d3798fe60f03e12ad71669e55e1e993d7737029."
finder_confidence: 0.99
prior_art: "Checked all merged findings/, graveyard/, open PRs, and ran MCP duplicate_check (duplicate: false, max similarity 0.273). Distinct from FND-156937 (which audited outer R_known_message's Merkle val_bt tree rebuild without examining inner leaf_digest_total, batch leaf_committed_digest, prepared_leaf_sign, leaf_ctx_ud_sign, or r_*_check), distinct from FND-042902 (which audited FORGE-time exact-challenge H_grind/Th queries), distinct from open PR #130778 / FND-162133 (which audited C_leaf_batch_ud's leaf_batch_sign nth in UD GEN), distinct from GRV-097552 (which verified totality and uniformity of leaf_committed_digest without analyzing fmap scan cost), and distinct from GRV-030101 (which verified failed-grind None return in prepared_leaf_sign without analyzing its runtime)."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/commitments.v"
    blob: "d180f2f3dac8085dee17b6a08fae49cbd1ca3c1f"
    lines: "20-26"
    symbol: "leaf_digest_total, leaf_committed_digest"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/commitments.v#L20-L26"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/compress/hop.v"
    blob: "1d77cb2900876eb4e697cd96201f71e111e51a09"
    lines: "317-357"
    symbol: "r_compress_eval_sim"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/compress/hop.v#L317-L357"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/prepared.v"
    blob: "5d2d243036853c06390b3b86d6428f1f7a796f4e"
    lines: "70-92"
    symbol: "prepared_leaf_gen, prepared_leaf_sign"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/prepared.v#L70-L92"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/compress/reduction.v"
    blob: "04d2dc0bd5473aab443934aa5c65462201e82568"
    lines: "38-71"
    symbol: "r_compress_batch, r_compress_gen, r_compress_check"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/compress/reduction.v#L38-L71"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/grind/reduction.v"
    blob: "b1030452ab77e959d784c4f494170e5e7244d81c"
    lines: "145-173"
    symbol: "r_grind_batch, r_grind_gen, r_grind_check"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/grind/reduction.v#L145-L173"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/chain_tcr/reduction.v"
    blob: "fdd479cb010b3d1d01d506afa3bf9683e34cb7df"
    lines: "56-88"
    symbol: "r_chain_tcr_batch, r_chain_tcr_gen, r_chain_tcr_check"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/chain_tcr/reduction.v#L56-L88"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/chain_pre/reduction.v"
    blob: "d68159d4d29f167be49c69c03c14ff32367b1670"
    lines: "61-95"
    symbol: "r_chain_pre_batch, r_chain_pre_gen, r_chain_pre_check"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/chain_pre/reduction.v#L61-L95"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/context.v"
    blob: "fe21ea5a9d97db07a46b95e3b354705791225a8b"
    lines: "454-488"
    symbol: "leaf_ctx_ud_gen, leaf_ctx_ud_sign, leaf_ctx_ud_check"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/context.v#L454-L488"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/prepare.v"
    blob: "f3a1ed3efd35fcb04914729d3b94a39a1386a81c"
    lines: "38-40"
    symbol: "leaf_grind_batch"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/prepare.v#L38-L40"
links:
  - type: "about"
    target: "COD-libshrincs-full-fxmss-core"
  - type: "about"
    target: "COD-libshrincs-full-fxmss-leaf"
  - type: "cites"
    target: "FND-156937"
  - type: "cites"
    target: "FND-042902"
  - type: "cites"
    target: "GRV-097552"
  - type: "cites"
    target: "GRV-030101"
follow_ups: []
---

## What the text says

In `proof/theorem.v` (lines 99–104), the commentary states that stateful reductions perform up to about `2^72` evaluations. All 18 stateful leaf reductions—grinding, compression, chain collision, chain preimage, and the 14 undetectability legs—receive a committed digest table `sd` at `GEN` and answer leaf signing queries through `prepared_leaf_sign` or `leaf_ctx_ud_sign`.

## The issue

This defect is in the Rocq security reductions, not the SHRINCS signature scheme itself. During `GEN` on a legal balanced depth-64 tree (`2^64` leaves), every stateful leaf reduction scans the `2^64`-entry finite map `sd` linearly twice—once in `leaf_digest_total` and again in its batch `leaf_committed_digest` loop—for `2^128 + 2^64` key comparisons even when zero signatures are requested. Independently, every `SIGN` query in `prepared_leaf_sign` and `leaf_ctx_ud_sign` rebuilds the `2^64`-element `shrincs_fxmss_schedule` list, linearly scans `slog`, and indexes `entries` or `cache` with `nth`, totaling `2^129 - 2^64` steps at full capacity.

## Does it matter

Yes, at medium severity. Even at `q_s = 0` and even if the outer Merkle tree rebuild is fixed, every single stateful leaf reduction already exceeds `2^128` work during `GEN`, making time-bounded classical and quantum instantiations of all 18 stateful leaf terms vacuous (`0` bits of security).

## What would fix it

Replace linear finite-map and linked-list scans in `leaf_digest_total`, batch digest iteration, `prepared_leaf_sign`, `leaf_ctx_ud_sign`, and the `CHECK` handlers with constant-time indexed lookups, and check `j < shrincs_fxmss_leaf_count` instead of rebuilding `shrincs_fxmss_schedule`.

## Words I introduce

- **Finite-map linear scan**: Sequential traversal of the sorted association list underlying a MathComp/extructures `chMap` (`fmap`) during each `getm` lookup, visiting `i` entries for the `i`-th key.
- **Schedule rematerialization**: Reconstructing the full `2^d`-element `shrincs_fxmss_schedule` list only to take its `size` on every `SIGN` and `CHECK` call.
- **Vacuous bound**: A concrete security upper bound greater than or equal to `1`, which guarantees zero bits of security.

## Detailed Analysis

### 1. Direct answer to `TASK-042196` (`r_compress_eval_sim` pre-`GEN` `EVAL`)

`r_compress_eval_sim` (`proof/internal/ssprove/fxmss/leaf/compress/hop.v:317-357`) **does** safely leave `prepared_leaf_st_loc = None` when sampling `pp` on a pre-`GEN` `EVAL` call, and does not violate any `GEN` precondition or bias `leaf_commitments`:

1. When `prepared_leaf_pp_loc = None` (`hop.v:347-357`), `r_compress_inv_no_seed` (`compress/sampling.v:319-325`) proves `get_heap h0 prepared_leaf_st_loc = None`.
2. Both sides draw `pp ← dBytes 16` and write `Some pp` only to `prepared_leaf_pp_loc` and `tcr_pp_loc`. By `get_set_heap_neq` (`hop.v:356`), `r_compress_inv_pin` (`sampling.v:327-342`), and `r_compress_block_initial_inv` (`sampling.v:344-351`), `prepared_leaf_st_loc` remains `None`, `tcr_rev_loc` remains `false`, `tcr_tws_loc` remains `[::]`, and `tcr_tgts_loc` remains `emptym`.
3. A subsequent `r_compress_gen` (`compress/reduction.v:45-58`) therefore passes `#assert ~~ isSome sto`, enters the `Some pp` branch of `r_compress_gen_sim` (`hop.v:123-135`), reuses the pinned `pp` without re-sampling, and commits `sd` independently.

Auditing `r_compress_gen`, `prepared_leaf_sign`, and their sibling stateful leaf reductions in the same slice (`fxmss/leaf/*`) uncovered the medium-severity reduction-runtime defect documented below.

### 2. Affected reductions across `fxmss_secure` and `shrincs_full_secure`

All 18 stateful FXMSS leaf reductions in `fxmss/theorem.v:36-59` (and their 18 full-SHRINCS counterparts in `shrincs/theorem.v:41-66`) execute these inner handlers:

- **4 prepared-leaf reductions** (`fxmss_R_grind`, `fxmss_R_compress`, `fxmss_R_chain_tcr`, `fxmss_R_chain_pre` and `shrincs_R_sf_*`): run `r_*_gen`, `prepared_leaf_sign`, and `r_*_check`.
- **14 undetectability legs** (`fxmss_R_ud s` and `shrincs_R_sf_ud s` for `s = 0..13`): composed via `R_leaf_roots` (`fxmss/leaf/context.v:564-580`) and `C_leaf_prepared_ud` (`fxmss/leaf/uniform.v:37-61`), which run `leaf_ctx_ud_gen` + `leaf_grind_batch`, `leaf_ctx_ud_sign`, and `leaf_ctx_ud_check`.

### 3. Defect A: `2^128 + 2^64` linear `getm sd` scans during `GEN` (even at `q_s = 0`)

In `fxmss/games.v:45-46`, `shrincs_fxmss_digest_table` is `chMap shrincs_fxmss_coord (bytes 32)`, a MathComp/extructures finite map (`fmap`) represented as a sorted association list of length `N = size (shrincs_fxmss_schedule sp)` (`N = 2^d` for legal balanced depth `d`, `1 <= d <= 64`, `N = 2^64` at `d = 64`). Because `shrincs_fxmss_schedule sp` contains all `N` distinct keys (`leaf_schedule_uniq`, `fxmss/leaf/paths.v:114`), querying every key of `shrincs_fxmss_schedule sp` with `getm sd a` visits positions `1, 2, ..., N` in `sd` regardless of key ordering, costing exactly `sum_{i=1}^{N} i = N * (N + 1) / 2` entry visits.

Every inner stateful leaf reduction performs **two** such full passes during `GEN`:

1. **Pass 1 (`#assert leaf_digest_total (shrincs_fxmss_schedule sp) sd`)**: `leaf_digest_total` (`fxmss/leaf/commitments.v:20-22`) runs `all (fun a => isSome (getm sd a)) as_`. Invoked in `r_compress_gen` (`compress/reduction.v:48`), `r_grind_gen` (`grind/reduction.v:151`), `r_chain_tcr_gen` (`chain_tcr/reduction.v:65`), `r_chain_pre_gen` (`chain_pre/reduction.v:70`), and `leaf_ctx_ud_gen` (`context.v:461`). Cost: `N * (N + 1) / 2 = 2^127 + 2^63` visits at `d = 64`.
2. **Pass 2 (batch `leaf_committed_digest sd a`)**: `leaf_committed_digest` (`commitments.v:24-26`) evaluates `odflt (zeros 32) (getm sd a)` for every `a` in `shrincs_fxmss_schedule sp` inside `r_compress_batch` (`compress/reduction.v:38-40`), `r_grind_batch` (`grind/reduction.v:145-147`), `r_chain_tcr_batch` (`chain_tcr/reduction.v:56-58`), `r_chain_pre_batch` (`chain_pre/reduction.v:61-63`), and `leaf_grind_batch` (`prepare.v:38-40`, invoked from `C_leaf_prepared_ud` at `uniform.v:47` across all 14 `R_ud` legs). Cost: `N * (N + 1) / 2 = 2^127 + 2^63` visits at `d = 64`.

Combined `GEN`-time `getm sd` visits per reduction (even when `q_s = 0`):

`T_gen(d) = N * (N + 1) = 2^(2d) + 2^d` -> at `d = 64`, **`2^128 + 2^64 = 340,282,366,920,938,463,481,821,351,505,477,763,072`** (`> 2^128`), and across all 18 stateful leaf legs, **`18 * (2^128 + 2^64) ~= 2^132.17`**.

### 4. Defect B: `2^129 - 2^64` steps across `SIGN` (plus `3 * 2^64 - 1` per `CHECK`)

In `prepared_leaf_sign (j : nat)` (`fxmss/leaf/prepared.v:82-92`, shared by `R_grind`, `R_compress`, `R_chain_tcr`, `R_chain_pre`) and identically in `leaf_ctx_ud_sign (j : nat)` (`fxmss/leaf/context.v:471-477`, shared by all 14 `R_ud` legs), every signing query executes three linear-in-`N` / linear-in-`j` operations:

1. `#assert j < size (shrincs_fxmss_schedule st.2)` (`prepared.v:84`, `context.v:473`): materializes the entire `N = 2^d`-element schedule (`games.v:71-74`) on every `SIGN` call -> `q_s * 2^d` elements (`2^128` at `q_s = 2^64`).
2. `#assert j \notin slog` / `#assert j \notin log` (`prepared.v:86`, `context.v:475`): linearly scans the accumulated log -> `q_s * (q_s - 1) / 2` comparisons (`2^127 - 2^63` at `q_s = 2^64`).
3. `nth prepared_leaf_default entries j` (`prepared.v:89`) / `nth None cache j` (`context.v:477`): traverses `j` cons cells -> `q_s * (q_s - 1) / 2` hops (`2^127 - 2^63` at `q_s = 2^64`).

Combined `SIGN`-time work per reduction over `q_s` sequential queries:

`T_sign(d, q_s) = q_s * 2^d + q_s * (q_s - 1)` -> at `d = 64, q_s = 2^64`, **`2^129 - 2^64 = 680,564,733,841,876,926,908,302,470,789,826,871,296`** (`2.0x` above `2^128`).

On `CHECK`/`FORGE`, `r_compress_check` (`compress/reduction.v:60-71`), `r_grind_check` (`grind/reduction.v:160-173`), `r_chain_tcr_check` (`chain_tcr/reduction.v:74-88`), `r_chain_pre_check` (`chain_pre/reduction.v:81-95`), and `leaf_ctx_ud_check` (`context.v:479-488`) similarly rebuild `shrincs_fxmss_schedule` (`2^d`), traverse `entries`/`roots` via `nth` (up to `2^d - 1`), and scan `sd` via `leaf_committed_digest` (up to `2^d`), up to `3 * 2^64 - 1 ~= 2^65.58` operations per forgery check.

### 5. Exact verified operation counts (`d = 64`, clean-room Python verifier)

Verified by `python3 -I findings/FND-163045/evidence/verify_prepared_leaf_gen_sign_cost.py` (full output in `verify_output.txt`), matching exact simulations for `d = 1..5` (including shuffled `fmap` key orders):

| Signing queries `q_s` | Single-leg `GEN` `getm` visits | Single-leg `SIGN` steps | Combined single-leg `GEN + SIGN` | `log2(G+S)` | Classical `(G+S)/2^128` | 18-leg `log2` |
|---:|---:|---:|---:|---:|---:|---:|
| `0` | `2^128 + 2^64` | `0` | `3.4028 × 10^38` | `128.0000` | **`1.0000x` (vacuous)** | `132.1699` |
| `1` | `2^128 + 2^64` | `2^64` | `3.4028 × 10^38` | `128.0000` | **`1.0000x` (vacuous)** | `132.1699` |
| `256` | `2^128 + 2^64` | `4.7224 × 10^21` | `3.4028 × 10^38` | `128.0000` | **`1.0000x` (vacuous)** | `132.1699` |
| `2^40` | `2^128 + 2^64` | `2.0282 × 10^31` | `3.4028 × 10^38` | `128.0000` | **`1.0000x` (vacuous)** | `132.1699` |
| `2^64` | `2^128 + 2^64` | `2^129 - 2^64` | `1.0208 × 10^39` | `129.5850` | **`3.0000x` (vacuous)** | `133.7549` |

### 6. Separation from prior work

- `FND-156937` audited the outer `R_known_message` adapter's Merkle tree `val_bt`/`cons_ap`/`extract` rebuilds (`fxmss/leaf/context.v:190-296`). Even if `R_known_message` caches all internal Merkle nodes, the inner reductions still incur `2^128 + 2^64` `GEN` `getm sd` visits at `q_s = 0` and `2^129 - 2^64` `SIGN` steps at `q_s = 2^64`.
- `FND-042902` audited `FORGE`-time exact-challenge `H_grind`/`Th` calls; `FND-162133` (open PR `#130778`) audited `C_leaf_batch_ud`'s `leaf_batch_sign` `nth` scan during UD `GEN`. Neither analyzed `leaf_digest_total`, batch `leaf_committed_digest`, `prepared_leaf_sign`, `leaf_ctx_ud_sign`, or `r_*_check`.
- `GRV-097552` checked totality and uniformity of `leaf_committed_digest`, and `GRV-030101` checked `None` return in `prepared_leaf_sign`, without evaluating their quadratic/schedule-rebuild runtime.
