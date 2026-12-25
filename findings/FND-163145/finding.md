---
id: "FND-163145"
type: "finding"
title: "Static-batch WOTS+TW reductions run 2^107..2^117 tws and fmap scans at GEN"
summary: "At q_s=0, the 17 static-batch WOTS+TW reductions (R_slh_pre, R_slh_final, 15 R_slh_ud legs) incur 2^107.08 quadratic SMPRE/SMUD tws/tgts scans, 2^110.46..2^117.84 key-order-exact sorted-fmap setm traversals in slh_sample_keys and keys_stack, and 2^50..2^61 linear CHECK scans."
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
task: "TASK-044114"
lease: "LSE-184966"
finding_type: "math"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml: quantifies previously unmeasured quadratic game-state (2^107.08..2^108.13) and key-order-exact MathComp sorted-fmap (2^110.46..2^117.84) GEN-time costs plus 2^50..2^61 CHECK-time scans across all 17 static-batch stateless WOTS+TW reductions. Because proof/theorem.v lines 164-165 explicitly state there is no running-time model, the abstract SSProve inequality holds unchanged, making this a concrete reduction-efficiency and non-tightness gap rather than a broken proof."
claim: "In SHRINCS/libshrincs at commit 8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full), auditing slh/ud/pre.v confirms that pre_sign_stable (lines 461-500, Qed) preserves pre_service_locs across all branches of slh_ud_sign_body, but across all 17 static-batch stateless WOTS+TW reductions (shrincs_R_sl_chain_pre, shrincs_R_sl_ud_final, and the 15 shrincs_R_sl_ud legs) GEN incurs super-cryptographic non-hash work even at q_s = 0: (1) SMPRE_game (PQUERY, proof/games.v:201-221) and SMUD_game (UQUERY, proof/games.v:299-322) run linear size tws, t notin tws, rcons tws t, and (in SMPRE_game) strictly-ascending setm tgts (size tws) over ud_fcap = 18,507,943,674,124,800 (2^54.0390) distinct tweaks for R_slh_pre and R_slh_final (171,271,989,522,288,091,254,551,150,457,600 = 2^107.0780 steps each per operation) and over C = 1,233,862,911,608,320 (2^50.1321) distinct tweaks per R_slh_ud leg (761,208,842,321,279,829,773,090,807,040 = 2^99.2642 per leg; 2^103.1711 across 15 legs; 2^108.1253 across all 17 reductions); (2) exact key-order-verified MathComp sorted-fmap setm traversals in slh_sample_keys and keys_stack (tag-7 ud_address entries stacked over tag-5 WOTS and tag-6 FORS keys) execute 28,597,854,997,529,913,113,219,957,943,829,757 (2^114.4615) comparisons in each of R_slh_pre and R_slh_final (2^110.4568 in slh_sample_keys plus 2^114.3687 in keys_stack) and 240,311,966,373,783,634,431,828,431,148,748,769 (2^117.5324) across the 15 R_slh_ud legs (2^117.8404 combined across all 17 reductions); and (3) at CHECK in R_slh_pre, pcand, slh_pre_wit, and SMPRE_game PCHECK linearly traverse ud_chains (2^50.1321), slh_ud_schedule ud_fpos and ud_ftweaks (2^54.0390), pre_tgts_loc (2^54.0390), and keys (2^61.3317)."
targets:
  - "IMP-libshrincs-full"
  - "COD-libshrincs-full-slh-ud"
assumptions:
  - "Static Rocq source inspection at SHRINCS/libshrincs commit 8d3798fe60f03e12ad71669e55e1e993d7737029 (branch ssprove/shrincs-rom), verified by exact Python 3 brute-force self-test on scaled parameters and arbitrary-precision closed-form evaluation; no untrusted Rocq code was executed."
  - "MathComp/extructures chMap (fmap) represents finite maps as ascending sorted association lists ordered lexicographically on the left-nested tuple shrincs_slh_secret_address = (layer, tree, tag, keypair, x, y), and MathComp seq size, in_mem, rcons, index, and nth perform linear list traversals."
  - "As noted in proof/theorem.v:164-165, shrincs_full_correct_and_secure carries no internal running-time model, so these costs measure concrete reduction overhead rather than breaking the formal inequality."
evidence: "Clean-room Python 3 verifier findings/FND-163145/evidence/verify_slh_ud_static_batch_cost.py and generated output findings/FND-163145/evidence/verify_output.json, which cross-check every closed-form integer formula against live brute-force sorted-fmap simulation (0 error) before evaluating at the pinned SHRINCS parameters."
finder_confidence: 0.98
prior_art: "Checked merged findings/, graveyard/, open PRs (including PR #131523 / FND-163158), and authenticated MCP duplicate_check (duplicate: false, max similarity 0.294). Distinct from FND-156628 (which counted linear 60*ud_chains pre-reveal queries, 105*ud_chains extra samples, and 21 ud_root FORS hash evaluations without quantifying quadratic SMPRE/SMUD state transitions, sorted-fmap setm costs, or slh_pre_wit CHECK scans), FND-163158 (which covers only R_slh_ptcr / puniv / pxval / SMTCR_game, explicitly excluded here), FND-157295 (which covered the four R_slh_tcr reductions in slh/sampling/hop.v and approximated slh_sample_keys as 2^121.65 rather than the key-order-exact 2^110.4568), and FND-033645 / FND-155648 (post-reveal Th hash calls at challenge tweaks)."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/pre.v"
    blob: "8461b8a368ced5dc001044b7ebd53f2bc6d60f12"
    lines: "212-268"
    symbol: "ud_fa; ud_ft; slh_pre_wit; R_slh_pre"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/pre.v#L212-L268"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/pre.v"
    blob: "8461b8a368ced5dc001044b7ebd53f2bc6d60f12"
    lines: "461-500"
    symbol: "pre_sign_stable"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/pre.v#L461-L500"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/final.v"
    blob: "e7d9d8b171b1a430f2162a145d3a27cb84b1c24b"
    lines: "61-70"
    symbol: "ud_fpos; ud_ftweaks; ud_fcap"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/final.v#L61-L70"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/final.v"
    blob: "e7d9d8b171b1a430f2162a145d3a27cb84b1c24b"
    lines: "200-260"
    symbol: "ud_fkeys; slh_final_red_gen; R_slh_final"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/final.v#L200-L260"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/reduction.v"
    blob: "592b49b01fb4636be1e05cef110a55687747b650"
    lines: "31-66"
    symbol: "ud_queries; ud_install; slh_ud_red_gen; R_slh_ud"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/reduction.v#L31-L66"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/tables.v"
    blob: "c16b907a314d1367202e8ac5d4fae6893b18cdaf"
    lines: "27-42"
    symbol: "keys_stack; slh_sample_keys_cons"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/tables.v#L27-L42"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/model.v"
    blob: "58f6d0751ee7b22fc1dbe02c731324f37c20b9a8"
    lines: "31-38"
    symbol: "ud_address; ud_lookup"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/model.v#L31-L38"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/games.v"
    blob: "3aa4c03c42b4e8d3e1c5d35bd856365b881bc18b"
    lines: "44-65"
    symbol: "slh_secret_schedule; slh_sample_keys"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/games.v#L44-L65"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/games.v"
    blob: "d2114609fc00094a2eab11cf29e8e3a1cfc6be03"
    lines: "199-254"
    symbol: "SMPRE_game"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/games.v#L199-L254"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/games.v"
    blob: "d2114609fc00094a2eab11cf29e8e3a1cfc6be03"
    lines: "297-322"
    symbol: "SMUD_game"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/games.v#L297-L322"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/theorem.v"
    blob: "710bd04adfbd5458fadc72343a7237a306c852a5"
    lines: "160-184"
    symbol: "shrincs_full_correct_and_secure docstring"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L160-L184"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/theorem.v"
    blob: "710bd04adfbd5458fadc72343a7237a306c852a5"
    lines: "233-245"
    symbol: "shrincs_full_correct_and_secure stateless WOTS terms"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L233-L245"
evidence_receipts:
  - claim: "SMPRE_game PQUERY and SMUD_game UQUERY run linear size, notin, rcons, and ascending setm over ud_fcap/C distinct tweaks, giving 2^107.0780 steps per op for R_slh_pre and R_slh_final and 2^99.2642 per R_slh_ud leg (2^108.1253 combined)."
    pin_index: 8
    method: "derivation"
    result: "supports"
    limitations: "Exact closed-form arithmetic verified in findings/FND-163145/evidence/verify_slh_ud_static_batch_cost.py and verify_output.json."
  - claim: "slh_sample_keys and keys_stack (slh/games.v:59-65, slh/ud/tables.v:27-33) incur 2^114.4615 exact key-order sorted-fmap setm comparisons in each of R_slh_pre and R_slh_final and 2^117.5324 across the 15 R_slh_ud legs (2^117.8404 combined)."
    pin_index: 5
    method: "derivation"
    result: "supports"
    limitations: "Closed-form formulas verified to 0 error against live brute-force sorted-fmap simulation on scaled parameters (L=3, h=2, C=3, F=2x2^2, fpos=4) before evaluating at SHRINCS parameters."
  - claim: "pre_sign_stable (slh/ud/pre.v:461-500) preserves pre_service_locs across all branches of slh_ud_sign_body, while slh_pre_wit (slh/ud/pre.v:212-231) and pcand (slh/ud/pwit.v:70-77) perform 2^50.13..2^61.33 linear scans at CHECK."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static Rocq source inspection at commit 8d3798fe60f03e12ad71669e55e1e993d7737029."
links:
  - type: "about"
    target: "IMP-libshrincs-full"
  - type: "about"
    target: "COD-libshrincs-full-slh-ud"
  - type: "cites"
    target: "FND-156628"
    note: "Prior GEN-time query and ud_root hash-count analysis on the stateless WOTS+TW reductions."
  - type: "cites"
    target: "FND-157295"
    note: "Prior GEN-time analysis on the four R_slh_tcr reductions in slh/sampling/hop.v."
---

## What the text says

In `proof/theorem.v` (lines 160-184 and 233-245), `shrincs_full_correct_and_secure` bounds the stateless WOTS+TW branch using fifteen SM-UD legs, a final SM-UD hop, and an SM-PRE reduction against `SMUD_game` and `SMPRE_game` in `proof/games.v` (lines 199-254 and 297-322). The docstring notes there is no running-time model.

## The issue

This issue is about the formal proof reductions in `libshrincs` (`ssprove/shrincs-rom`), not SHRINCS itself. During key generation, even at zero signing queries, these seventeen static-batch reductions incur quadratic list and sorted-map work. `SMPRE_game` and `SMUD_game` scan and copy the tweak list on every query (2^107 steps each in the final hops). Building the key table via `slh_sample_keys` and `keys_stack` performs 2^114 sorted-map comparisons in each final hop and 2^117.5 across the fifteen legs. An SM-PRE check also linearly scans lists of size 2^50 to 2^61.

## Does it matter

The abstract SSProve theorem stays valid because it omits a running-time model. Still, any concrete or time-bounded reading pays 2^107 to 2^117 non-hash steps at key generation, undocumented in `proof/theorem.v`.

## What would fix it

Document these concrete overheads alongside the running-time disclaimer in `proof/theorem.v`, or derive keys lazily and use sublinear tweak-set tracking.

## Words I introduce

None.

---

## Detailed analysis

### 1. Direct answer to the task question (`pre_sign_stable`)

In `proof/internal/ssprove/slh/ud/pre.v` (lines 461-500), `pre_sign_stable` is a machine-checked `Qed` lemma proving `code_stable pre_inv (slh_ud_sign_body ud_fpos hedged q_s cm)`. Every `get` and `put` inside `slh_ud_sign_body` and `slh_ud_sign_rest` touches only `slh_locations` (`3100..3104`), which are disjoint from `pre_service_locs = batch_pre_locs shrincs_thf` (`batch_done_loc = 1100`, `pre_pp_loc = 54`, `pre_tgts_loc = 55`, `pre_tws_loc = 56`, `pre_rev_loc = 57`). Every branch (missing state, `done = true`, `count >= q_s`, invalid message, hedged vs. deterministic, cache hit vs. cache miss) is discharged by `pre_inv_get` + `fmap_solve` or `pre_inv_put`. Thus `pre_sign_stable` soundly preserves all `pre_service_locs` across every branch.

### 2. Quadratic game-state transitions in `SMPRE_game` and `SMUD_game` at `GEN` (`q_s = 0`)

From `proof/schemes.v` (lines 664-668), `proof/internal/ssprove/slh/params.v` (lines 15-20), and `proof/internal/ssprove/slh/ud/final.v` (lines 61-70):

- `slh_wots_count = 2^45 + 2^36 + 2^27 + 2^18 + 2^9 = 35,253,226,045,952` (`~2^45.0028`)
- `slh_fors_secret_count = 2^45 * 10 * 2^13 = 2,882,303,761,517,117,440` (`~2^61.3219`)
- `C = size ud_chains = slh_wots_count * 35 = 1,233,862,911,608,320` (`~2^50.1321`)
- `ud_fcap = C * 15 = 18,507,943,674,124,800` (`~2^54.0390`)
- `N_sched = size slh_secret_schedule = C + slh_fors_secret_count = 2,883,537,624,428,725,760` (`~2^61.3225`)

During `GEN` (even at `q_s = 0`):

1. **`shrincs_R_sl_chain_pre`** (`R_slh_pre ∘ R_batch_pre shrincs_thf ud_pin ud_fqueries`, `slh/ud/pre.v:253-268`, `lib/games/static_pre_batch.v:78-98`) issues all `ud_fcap` distinct tweaks in `ud_ftweaks` (`ud_ftweaks_uniq`, `final.v:103`) to `SMPRE_game.PQUERY` (`proof/games.v:201-221`). On query `k` (`0 <= k < ud_fcap`), `PQUERY` executes:
   - `size tws` (`k` list steps),
   - `t \notin tws` (`k` tweak comparisons — guaranteed full scan because all tweaks are distinct),
   - `setm tgts (size tws) (t, x)` (`k` `nat` comparisons inserting strictly ascending keys `0, 1, ..., k-1` into MathComp's ascending sorted `fmap`),
   - `rcons tws t` (`k` list copies).
   Summing `k` from `0` to `ud_fcap - 1` gives exactly `ud_fcap * (ud_fcap - 1) / 2 = 171,271,989,522,288,091,254,551,150,457,600` (`2^107.0780`) steps **each** for `size`, `\notin`, `setm`, and `rcons`.

2. **`shrincs_R_sl_ud_final`** (`R_slh_final ∘ R_batch_ud shrincs_thf ud_pin ud_fqueries`, `slh/ud/final.v:221-260`, `lib/games/static_batch.v:82-99`) issues the same `ud_fcap` distinct tweaks to `SMUD_game.UQUERY` (`proof/games.v:299-322`), performing `171,271,989,522,288,091,254,551,150,457,600` (`2^107.0780`) steps **each** for `size tws`, `t \notin tws`, and `rcons tws t`.

3. **The 15 `shrincs_R_sl_ud s` legs** (`s = 0..14`, `slh/ud/reduction.v:31-66`) each issue `C` distinct tweaks (`ud_queries s`) to `SMUD_game.UQUERY`, incurring `C * (C - 1) / 2 = 761,208,842,321,279,829,773,090,807,040` (`2^99.2642`) steps per leg and `11,418,132,634,819,197,446,596,362,105,600` (`2^103.1711`) across all 15 legs.

Across all 17 static-batch reductions combined, each of `size tws`, `t \notin tws`, and `rcons tws t` executes `353,962,111,679,395,379,955,698,663,020,800` (`2^108.1253`) list operations at `GEN`.

### 3. Exact key-order-verified MathComp sorted-`fmap` `setm` cost at `GEN` (`q_s = 0`)

In `slh/bridge/table.v` (lines 71-74), `shrincs_slh_secret_table` is `chMap shrincs_slh_secret_address (bytes 16)`, where `shrincs_slh_secret_address` is the left-nested 6-tuple `(layer, tree, tag, keypair, x, y)`. MathComp `extructures` `fmap` stores entries in ascending lexicographic order of `(layer, tree, tag, keypair, x, y)`. The three address families have distinct `tag` values:

- WOTS PRF secrets (`slh/model/address.v:30-31`): `(layer, tree, 5, keypair, chain, 0)`
- FORS PRF secrets (`slh/model/address.v:32-33`): `(0, tree, 6, keypair, 0, index)`
- Chain overrides (`slh/ud/model.v:31-33`): `(layer, tree, 7, keypair, chain, pos)`

Both `slh_sample_keys` (`slh/games.v:59-65`) and `keys_stack` (`slh/ud/tables.v:27-33`) recurse on the tail first and apply `setm` on the return path, inserting elements in **reverse** list order. Accounting for the exact reverse insertion order (rather than naively assuming worst-case `N(N-1)/2` for every insertion):

- **`slh_final_red_gen` (`slh/ud/final.v:221-228`, shared by `R_slh_pre` and `R_slh_final`):**
  1. `slh_sample_keys slh_secret_schedule` inserts FORS (`tag = 6`, descending) in `O(1)` per key, then WOTS (`tag = 5`) at `layer = 4..1` past all `2^61.3219` FORS keys (`~2^102.45`) and at `layer = 0` (`tree = 2^36 - 1` down to `0`) past all `tree * 512 * 81920` earlier FORS keys, totaling **`1,781,656,870,979,779,604,792,407,290,037,758`** (**`2^110.4568`**) `setm` key comparisons.
  2. `keys_stack (slh_ud_schedule ud_fpos) out.2 keys0` stacks 15 `tag = 7` override blocks (`pos = 15` down to `1`) onto `keys0`. Every layer-0 override `(0, t, 7, k, i, pos)` walks past all `(t + 1) * 512 * (81920 + 35)` `keys0` entries in trees `0..t` (plus higher-`pos` overrides at trees `< t`), totaling **`26,816,198,126,550,133,508,427,550,653,791,999`** (**`2^114.3687`**) `setm` key comparisons.
  3. Combined per reduction (`R_slh_pre` and `R_slh_final` each): **`28,597,854,997,529,913,113,219,957,943,829,757`** (**`2^114.4615`**) `setm` comparisons.

- **`slh_ud_red_gen s` (`slh/ud/reduction.v:39-49`, `s = 0..14`):**
  1. `slh_sample_keys (slh_secret_schedule ++ slh_ud_schedule s)` inserts `slh_ud_schedule s` (`s * C` entries at `tag = 7`) **before** the `2^61.3219` FORS entries (`tag = 6`). Consequently, for every `s >= 1`, every FORS key `(0, t, 6, k, 0, idx)` walks past all `s * t * 512 * 35` earlier override entries, adding `s * 2^110.4568` comparisons in `slh_sample_keys` alone (reaching `2^114.4565` at `s = 14`, and **`213,495,768,247,233,500,793,845,274,776,083,184`** = **`2^117.3617`** summed across `s = 0..14`).
  2. `ud_install s keys out.2 = keys_stack (ud_block s.+1) out.2 keys` adds **`26,816,198,126,550,133,637,983,156,372,665,585`** (**`2^114.3687`**) summed across `s = 0..14`, bringing the 15 `R_slh_ud` legs to **`240,311,966,373,783,634,431,828,431,148,748,769`** (**`2^117.5324`**).

- **All 17 static-batch reductions combined:** **`297,507,676,368,843,460,658,268,347,036,408,283`** (**`2^117.8404`**) exact sorted-`fmap` `setm` comparisons at `GEN`.

### 4. Linear `CHECK`-time scans in `R_slh_pre`

On a single `CHECK` query in `R_slh_pre` (`slh/ud/pre.v:212-251`, `slh/ud/pwit.v:70-77`, `proof/games.v:234-254`):

- `pcand` evaluates `ud_fidx (a, i) d.-1 = d.-1 * size ud_chains + index (a, i) ud_chains` (`slh/ud/puniverse.v:56-57`), scanning `ud_chains` (`2^50.1321` for `size` plus up to `2^50.1321` for `index`),
- `slh_pre_wit` evaluates `ud_fa j = nth ... (slh_ud_schedule ud_fpos) j` and `ud_ft j = nth ... ud_ftweaks j` (traversing up to `ud_fcap = 2^54.0390` elements each), plus `getm keys (ud_fa j)` (scanning up to `N_sched + ud_fcap = 2,902,045,568,102,850,560 ≈ 2^61.3317` sorted-`fmap` entries),
- `SMPRE_game.PCHECK` calls `getm tgts j` (scanning up to `ud_fcap = 2^54.0390` entries in `pre_tgts_loc`).

### 5. Reproducer verification

`findings/FND-163145/evidence/verify_slh_ud_static_batch_cost.py` implements MathComp's exact ascending sorted-list `setm` insertion, asserts exact 0-error equality between every closed-form formula and brute-force execution on scaled parameters (`L = 3, h = 2, C = 3, F = 2 * 2^2, fpos = 4`) across both `slh_final_red_gen` and all legs `s = 0..3`, and writes all exact arbitrary-precision SHRINCS results to `findings/FND-163145/evidence/verify_output.json`.
