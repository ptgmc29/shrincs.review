---
id: "FND-157581"
type: "finding"
title: "Stateful FXMSS reductions incur 2^128.58 to 2^144.76 quadratic game-bookkeeping steps at GEN"
summary: "Answering TASK-036723: r_compress_encode flattens 16-byte nodes via flatten [seq tval x | x <- xs] for r_compress_gen. Across all 7 stateful FXMSS reductions at d=64 (q_s=q_h=0), linear notin/rcons/setm in proof/games.v runs 2^128.58-2^144.76 steps at GEN (up to 110,976x of 2^128)."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
lease: "LSE-178218"
task: "TASK-036723"
finding_type: "math"
targets:
  - "COD-libshrincs-full-theorems"
  - "COD-libshrincs-full-games"
  - "COD-libshrincs-full-fxmss-leaf"
claimed_severity: "medium"
severity_argument: "Medium under policy/severity.yaml (severity-4): a measurable loss of concrete security margin across every stateful tweakable-hash reduction in shrincs_fxmss_correct_and_secure and shrincs_full_correct_and_secure. At legal balanced depth d=64 and q_s=q_h=0, linear tweak-freshness scans (t \\notin tws), list appends (rcons tws t), and sorted-fmap insertions (setm tgts) in proof/games.v force 2^128.58 (fxmss_R_compress/fxmss_R_grind/fxmss_R_tree) up to 2^144.76 (fxmss_R_chain_tcr, 110,976x of 2^128) operations on a single GEN call—exceeding the 2^128 concrete security level and rendering standard-model time-bounded instantiations vacuous—while STCRP_option_game.SQUERY runs a non-short-circuiting 65,536-counter filter (2^80 H_grind evaluations at GEN)."
finder_confidence: 0.97
claim: "At PIN-R4-libshrincs-full (SHRINCS/libshrincs commit 8d3798fe60f03e12ad71669e55e1e993d7737029), r_compress_encode (proof/internal/ssprove/fxmss/leaf/compress/pure.v:27-45) serializes a sequence of 16-byte nodes by concatenating raw byte lists via flatten [seq tval x | x <- xs] (injective, length 16 * size xs), feeding TQUERY in r_compress_gen (fxmss/leaf/compress/reduction.v:30-70). Tracing r_compress_gen and all six sibling stateful FXMSS reductions (fxmss_R_chain_tcr, fxmss_R_chain_pre, fxmss_R_ud, fxmss_R_grind, fxmss_R_tree, fxmss_R_paired and their shrincs_R_sf_* wrappers) at legal balanced depth d=64 (2^64 leaves, q_s=q_h=0) shows that every reduction issues N in [2^64 - 1, 272 * 2^64] pre-reveal oracle calls at GEN into SMTCR_game, SMPRE_game, SMUD_game, STCRP_option_game, and TCRX_game (proof/games.v:98-120, 199-225, 297-320, 601-630, 712-742). Because each oracle checks linear t \\notin tws (both t and partner t in TCRX_game), appends via rcons tws t, and inserts into a sorted-list fmap via setm tgts (size tws), a single GEN call incurs 2^128.58 operations (1.5x of 2^128) in fxmss_R_compress/fxmss_R_grind/fxmss_R_tree, 2^131.00 (8x) in fxmss_R_paired, 2^136.58-2^138.58 (384x-1,536x) in fxmss_R_chain_pre, 2^138.00 per leg (2^141.81 across 14 legs, 14,336x) in fxmss_R_ud, and 2^144.58-2^144.76 (98,304x-110,976x) in fxmss_R_chain_tcr. Additionally, STCRP_option_game.SQUERY (proof/games.v:619-621) filters all 65,536 counters without short-circuiting, evaluating 2^80 H_grind hashes at GEN."
assumptions:
  - "Static source audit of SHRINCS/libshrincs at pinned commit 8d3798fe60f03e12ad71669e55e1e993d7737029 and clean-room Python (python3 -I) exact-integer verification; no Coq proof was recompiled."
  - "Operation counts evaluate the explicit MathComp seq (\\notin, rcons, filter) and finmap (setm) definitions in proof/games.v under call-by-value execution."
evidence: "Inspected fxmss/leaf/compress/pure.v (L27-55), fxmss/leaf/compress/reduction.v (L25-70), fxmss/leaf/chain_tcr/reduction.v (L25-70), fxmss/leaf/chain_pre/reduction.v (L25-65), fxmss/leaf/grind/reduction.v (L125-175), fxmss/leaf/uniform.v (L370-395), fxmss/tree/reduction.v (L89-113), fxmss/paired/reduction.v (L110-134), lib/chain/target_loops.v (L25-45), lib/chain/pre_loops.v (L24-35), and proof/games.v (L98-120, L199-225, L297-320, L601-630, L712-742). Clean-room script findings/FND-157581/evidence/verify_fxmss_quadratic_gen.py confirms r_compress_encode sizing/injectivity, derives exact per-leaf chain bounds (256-272 TQUERY calls in target_chains; 16-32 PQUERY calls in pre_chains), verifies closed-form quadratic counts against small-n simulations, and proves all seven reductions exceed 2^128 steps at GEN (2^128.58 to 2^144.76) plus 2^80 non-short-circuiting H_grind evaluations in STCRP_option_game.SQUERY."
evidence_receipts:
  - claim: "r_compress_encode is defined as flatten [seq tval x | x <- xs] (injective, size 16 * size xs) and feeds 2^64 pre-reveal TQUERY calls in r_compress_gen at d=64."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Read-only inspection of pure.v and compress/reduction.v."
  - claim: "SMTCR_game, SMPRE_game, SMUD_game, STCRP_option_game, and TCRX_game execute linear t \\notin tws, rcons tws t, and sorted-fmap setm on every pre-reveal query, and STCRP_option_game.SQUERY filters all 65,536 counters without short-circuiting."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static operational trace of proof/games.v."
  - claim: "Clean-room script verify_fxmss_quadratic_gen.py verifies exact per-leaf bounds (256-272 TQUERY, 16-32 PQUERY) and confirms 2^128.58 to 2^144.76 GEN bookkeeping steps across all 7 stateful FXMSS reductions plus 2^80 SQUERY filter hashes."
    pin_index: 5
    method: "derivation"
    result: "supports"
    limitations: "Exact Python arithmetic model; no Coq extraction executed."
prior_art: "Directly answers TASK-036723 on r_compress_encode and extends FND-042902 (which audited post-reveal FORGE queries and 2^80 H_grind calls in r_chain_tcr_offset/r_chain_pre_offset, without quantifying pre-reveal GEN quadratic bookkeeping in proof/games.v or STCRP_option_game's 2^80 SQUERY filter). Extends FND-031442 (EVAL oracle hiding 65,537-query blowup), GRV-038369 (R_grind delegation to SQUERY), and GRV-036279 (SMTCR_game seq/fmap synchronization) by proving that sequential notin/rcons/setm in proof/games.v makes all seven stateful FXMSS reductions exceed 2^128 steps on a single GEN call."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/games.v"
    blob: "d2114609fc00094a2eab11cf29e8e3a1cfc6be03"
    lines: "98-742"
    symbol: "SMTCR_game, SMPRE_game, SMUD_game, STCRP_option_game, TCRX_game pre-reveal oracles"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/games.v#L98-L120"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/compress/pure.v"
    blob: "f72db1dd0c17fab7198b4f584e13b9974625a26c"
    lines: "27-55"
    symbol: "r_compress_encode and r_compress_targets"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/compress/pure.v#L27-L55"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/compress/reduction.v"
    blob: "04d2dc0bd5473aab443934aa5c65462201e82568"
    lines: "25-70"
    symbol: "r_compress_one, r_compress_batch, r_compress_gen"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/compress/reduction.v#L25-L70"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/chain_tcr/reduction.v"
    blob: "fdd479cb010b3d1d01d506afa3bf9683e34cb7df"
    lines: "25-70"
    symbol: "r_chain_tcr_one, r_chain_tcr_batch, r_chain_tcr_gen"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/chain_tcr/reduction.v#L25-L70"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/chain_pre/reduction.v"
    blob: "d68159d4d29f167be49c69c03c14ff32367b1670"
    lines: "25-65"
    symbol: "r_chain_pre_one and r_chain_pre_chains"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/chain_pre/reduction.v#L25-L65"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/lib/chain/target_loops.v"
    blob: "ad0fb70b00c66f044ba44246609d0034d1bdc1de"
    lines: "25-45"
    symbol: "target_walk and target_chains"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/lib/chain/target_loops.v#L25-L45"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/lib/chain/pre_loops.v"
    blob: "73205b2462299454a578c37f9c1060cfb2b2e669"
    lines: "24-35"
    symbol: "pre_chains"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/lib/chain/pre_loops.v#L24-L35"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/leaf/grind/reduction.v"
    blob: "b1030452ab77e959d784c4f494170e5e7244d81c"
    lines: "125-175"
    symbol: "r_grind_one, r_grind_batch, r_grind_gen"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/leaf/grind/reduction.v#L125-L175"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/tree/reduction.v"
    blob: "c3394fb1b1b78ea0bacaf1e28ca1461156d31f88"
    lines: "89-113"
    symbol: "R_tree GEN"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/tree/reduction.v#L89-L113"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/fxmss/paired/reduction.v"
    blob: "55083483368e569177453929b0db50bc8aa7626c"
    lines: "110-134"
    symbol: "R_paired GEN"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/paired/reduction.v#L110-L134"
links:
  - type: "about"
    target: "COD-libshrincs-full-theorems"
  - type: "about"
    target: "COD-libshrincs-full-games"
  - type: "about"
    target: "COD-libshrincs-full-fxmss-leaf"
  - type: "cites"
    target: "FND-042902"
  - type: "cites"
    target: "FND-031442"
  - type: "cites"
    target: "GRV-038369"
  - type: "cites"
    target: "GRV-036279"
follow_ups:
  - title: "Can adaptive or lazy target commitment keep stateful FXMSS reductions below 2^128 steps?"
    question: "If stateful FXMSS reductions commit targets lazily per signed leaf or replace linear list-membership checks and sorted-fmap inserts in proof/games.v with constant-time structures and short-circuiting search in STCRP_option_game.SQUERY, what is the resulting GEN step count at depth 64?"
    why: "Determines the minimal changes needed to restore concrete sub-2^128 runtime bounds for all seven stateful FXMSS reductions."
    targets: ["COD-libshrincs-full-games", "COD-libshrincs-full-fxmss-leaf"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

In the stateful leaf-compression module, the node encoder flattens a sequence of sixteen-byte chain endpoints directly into a raw byte list for public-key compression queries. The stateful security theorems then bound forgery advantage through seven multi-target hash-game reductions whose pre-reveal oracles enforce tweak freshness and record committed targets before revealing the public seed.

## The issue

At maximum legal balanced tree depth sixty-four—even with zero signing or hash queries—all seven stateful reductions eagerly commit targets across the entire two-to-the-sixty-four leaf tree during key generation. Inside every pre-reveal oracle, checking tweak freshness scans a linear list, appending rebuilds the list from the head, and storing the target inserts into a sorted finite map. That quadratic bookkeeping reaches between two to the one hundred twenty-eight point five eight and two to the one hundred forty-four point seven six operations on one key-generation call—up to one hundred ten thousand times above the one-hundred-twenty-eight-bit security level. In addition, the option grinding oracle evaluates all sixty-five thousand five hundred thirty-six counters via a non-short-circuiting filter on every leaf, executing two to the eighty grinding hashes during key generation.

## Does it matter

Yes. Any concrete time-bounded standard-model hash assumption becomes vacuous when the reduction itself exceeds two to the one hundred twenty-eight steps before the adversary issues a single query.

## What would fix it

Short-circuit the grinding search on the first matching counter, commit stateful targets only for signed leaves or use non-quadratic target tracking, and avoid materializing full depth-sixty-four schedules during key generation.

## Words I introduce

- **Quadratic game-bookkeeping blowup**: the `O(N^2)` step count incurred when an eager `N`-query reduction interacts with `proof/games.v` oracles that execute linear `t \notin tws`, `rcons tws t`, and sorted-fmap `setm tgts (size tws)` on every pre-reveal call.

## Detailed trace

### 1. Answer to `TASK-036723`: how `r_compress_encode` serializes 16-byte nodes

In `proof/internal/ssprove/fxmss/leaf/compress/pure.v` (L27-45):

- `r_compress_encode (xs : seq (bytes 16)) : seq UInt8 := flatten [seq tval x | x <- xs]` extracts the 16-byte list `tval x` from each tuple and concatenates them in order with no delimiters or length prefix.
- `r_compress_encode_inj` proves injectivity via `flatten_rows_inj 16`, and `r_compress_encode_size` proves `size (r_compress_encode xs) = size xs * 16` (`512` bytes for the 32 WOTS+C chain endpoints).
- `r_compress_one` (`fxmss/leaf/compress/reduction.v:30-36`) passes `r_compress_encode ends` directly to `SMTCR_game.TQUERY` at `shrincs_fxmss_pk_tweak a` for every leaf `a` in `shrincs_fxmss_schedule sp`.

### 2. Exact `GEN` quadratic bookkeeping across all seven stateful FXMSS reductions (`d = 64`, `q_s = q_h = 0`)

In `proof/games.v`, every pre-reveal target oracle (`SMTCR_game.TQUERY` L103-112, `SMPRE_game.PQUERY` L204-213, `SMUD_game.UQUERY` L302-310, `STCRP_option_game.SQUERY` L606-626, `TCRX_game.XQUERY` L717-727) maintains `tws : seq` and (except `SMUD_game`) `tgts : {fmap nat -> ...}` and on call `i in {0, ..., N - 1}` runs:
1. `#assert (t \notin tws)` (`i` equality scans; `2*i` in `TCRX_game` which checks both `t \notin tws` and `partner t \notin tws`),
2. `#put tws_loc := rcons tws t` (`i + 1` cons-cell traversals), and
3. `#put tgts_loc := setm tgts (size tws) ...` (`i` sorted-fmap steps when inserting key `i`).

For `fxmss_R_chain_tcr`, `target_chains` (`lib/chain/target_loops.v:35-42`) issues `(1 if d > 0 else 0) + (15 - d)` `TQUERY` calls per chain; for any constant-sum `240` ground leaf with `z in [0, 16]` zero digits, each leaf executes `272 - z in [256, 272]` `TQUERY` calls. For `fxmss_R_chain_pre`, `pre_chains` (`lib/chain/pre_loops.v:24-31`) issues `1` `PQUERY` per positive digit (`16..32` calls per leaf).

| Reduction (`d = 64`, `q_s = q_h = 0`) | Game (`proof/games.v`) | Pre-reveal queries `N` | `notin` scans | `rcons` steps | Combined (`notin+rcons+setm`) | Multiple of `2^128` |
|---|---|---:|---:|---:|---:|---:|
| `fxmss_R_compress` | `SMTCR_game` | `2^64.00` | `2^127.00` | `2^127.00` | **`2^128.58`** | `1.50x` |
| `fxmss_R_chain_tcr` (min/max ground) | `SMTCR_game` | `2^72.00`–`2^72.09` | `2^143.00`–`2^143.17` | `2^143.00`–`2^143.17` | **`2^144.58`–`2^144.76`** | **`98,304x`–`110,976x`** |
| `fxmss_R_chain_pre` (min/max ground) | `SMPRE_game` | `2^68.00`–`2^69.00` | `2^135.00`–`2^137.00` | `2^135.00`–`2^137.00` | **`2^136.58`–`2^138.58`** | **`384x`–`1,536x`** |
| `fxmss_R_ud` (1 leg / 14 legs) | `SMUD_game` | `2^69.00` / leg | `2^137.00` / `2^140.81` | `2^137.00` / `2^140.81` | **`2^138.00` / `2^141.81`** | **`1,024x` / `14,336x`** |
| `fxmss_R_grind` | `STCRP_option_game` | `2^64.00` | `2^127.00` | `2^127.00` | **`2^128.58`** | `1.50x` |
| `fxmss_R_tree` | `SMTCR_game` | `2^64 - 1` | `2^127.00` | `2^127.00` | **`2^128.58`** | `1.50x` |
| `fxmss_R_paired` | `TCRX_game` | `2^65 - 1` | `2^130.00` | `2^129.00` | **`2^131.00`** | **`8.00x`** |

In addition, `STCRP_option_game.SQUERY` (`proof/games.v:619-621`) computes `found := [seq i <- iota 0 cap | ...]` by filtering all `cap = 65,536` counters before matching `i :: _`, performing `2^64 * 2^16 = 2^80.00` `H_grind` evaluations during `GEN` even when counter `0` succeeds.

## Reproduction

Run the clean-room verification script from the repository root:

```bash
python3 -I findings/FND-157581/evidence/verify_fxmss_quadratic_gen.py
```

Expected output confirms `r_compress_encode` behavior, exact `target_chains` / `pre_chains` bounds, exact small-`n` simulations, `2^128.58` to `2^144.76` `GEN` bookkeeping counts across all seven reductions, and `2^80.00` `SQUERY` filter evaluations (`ALL ASSERTIONS PASSED`).
