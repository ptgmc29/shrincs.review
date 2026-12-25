---
id: "FND-163304"
type: "finding"
title: "ud_root, ud_hypertree_sign, and ptl execute 2^121.64 fmap getm scans per pass"
summary: "Every ud_root (21 at GEN) and slh_ud_model_sign (1 per SIGN) across all 18 stateless WOTS+TW reductions scans all 2^61.32 FORS secrets via getm on the sorted secret table (>=2^121.64 comparisons per pass, 2^126.04 at GEN, 2^161.64 at q_s=2^40), and ptl runs 5 passes (2^123.97) on one CHECK."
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
task: "TASK-044112"
lease: "LSE-185191"
finding_type: "math"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml: quantifies previously unmeasured read-side sorted-fmap (getm) linear-scan complexity across all 18 stateless WOTS+TW reductions (order-invariant >=2^121.64 comparisons per ud_root or SIGN pass, 2^126.04 at GEN, 2^161.64 at q_s=2^40, and 2^123.97 in ptl on one CHECK). Because proof/theorem.v lines 164-165 explicitly disclaim a running-time model, the formal SSProve inequality holds unchanged, making this a concrete reduction-efficiency gap rather than a broken proof."
claim: "In SHRINCS/libshrincs at commit 8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full), auditing slh/ud/pre.v confirms that slh_pk_game (lines 193-208) uses only slh_locations and cannot touch pre_service_locs under pre_inv (lines 273-307), but inspecting the shared stateless WOTS+TW evaluation routines (ud_root, ud_hypertree_sign / ud_auth, and slh_ud_model_sign in slh/ud/model.v and slh/ud/games.v, plus ptl in slh/ud/pwit.v) reveals order-invariant quadratic sorted-fmap getm scan work on shrincs_slh_secret_table (2,884,771,487,340,334,080 to 2,902,045,568,102,850,560 entries): (1) every ud_root evaluation and every slh_ud_model_sign call (shrincs_slh_fors_sign plus ud_auth across layers 0..4) looks up all N_fors = 2,882,303,761,517,117,440 (2^61.3219) FORS secrets via getm keys (shrincs_slh_table.slh_prf, slh/bridge/table.v:81), incurring an order-invariant lower bound of N_fors*(N_fors+1)/2 = 4,153,837,486,827,862,104,265,548,944,134,635,520 (2^121.6439) comparisons per pass (exact sorted-fmap FORS+WOTS count: 2^121.6457 at m_ov=1 to 4,184,026,696,485,069,638,053,074,055,628,071,680 = 2^121.6543 at m_ov=15); (2) at GEN (q_s=0), the 21 ud_root calls across all 18 stateless WOTS+TW reductions incur >=2^126.0362 order-invariant (87,678,136,061,027,181,774,844,698,364,800,065,280 = 2^126.0436 exact) getm comparisons; (3) across q_s = 2^40 stateless SIGN queries, a single reduction incurs >=2^161.6439 order-invariant (2^161.6543 exact at m_ov=15) getm comparisons; and (4) a single CHECK in shrincs_R_sl_chain_tcr runs ptl over 5 full FORS passes, incurring >=2^123.9658 order-invariant (20,918,332,638,966,995,914,762,891,054,929,018,880 = 2^123.9761 exact) getm comparisons even at q_s = 0."
targets:
  - "COD-libshrincs-full-slh-ud"
  - "IMP-libshrincs-full"
assumptions:
  - "Static Rocq source inspection at SHRINCS/libshrincs commit 8d3798fe60f03e12ad71669e55e1e993d7737029 (branch ssprove/shrincs-rom), verified by exact Python 3 brute-force LinearFmap simulation on scaled parameters (0 error) and arbitrary-precision closed-form evaluation; no untrusted Rocq code was executed."
  - "MathComp/extructures chMap (fmap) represents finite maps as sorted association lists where looking up the element at 0-based position p requires p + 1 comparisons, so visiting all N_fors distinct FORS keys once performs at least N_fors*(N_fors+1)/2 comparisons regardless of key ordering or lookup order."
  - "As noted in proof/theorem.v:164-165, shrincs_full_correct_and_secure has no running-time model, so these lookup counts quantify concrete reduction overhead rather than breaking the formal inequality."
evidence: "Clean-room Python 3 verifier findings/FND-163304/evidence/verify_slh_ud_getm_scans.py and output findings/FND-163304/evidence/verify_output.json, checking every closed-form integer formula to 0 error against brute-force LinearFmap simulation of ud_root, slh_ud_model_sign, and ptl before evaluating at SHRINCS parameters."
finder_confidence: 0.99
prior_art: "Checked merged findings/, graveyard/, open PRs, and authenticated MCP duplicate_check (duplicate: false, max similarity 0.286). Distinct from FND-163145 (GEN-only map construction via slh_sample_keys/keys_stack setm and SMPRE/SMUD tws/tgts transitions; zero analysis of ud_root, slh_ud_model_sign, or ptl getm lookups), FND-155648 and FND-156628 (hash/Th call counts only, no fmap getm scan analysis), FND-162931 (shrincs_R_stateless stateful FXMSS 2^137 getm scans over 2^69 stateful keys, not stateless shrincs_slh_secret_table), FND-162135 (shrincs_prf_stateless_signature table reindexing via shrincs_slh_reindex_table), FND-157767 (slh_itsr_reduction), and FND-163158 (puniv pxval/ud_fidx list scans)."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/pre.v"
    blob: "8461b8a368ced5dc001044b7ebd53f2bc6d60f12"
    lines: "193-208"
    symbol: "slh_pk_game"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/pre.v#L193-L208"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/pre.v"
    blob: "8461b8a368ced5dc001044b7ebd53f2bc6d60f12"
    lines: "273-307"
    symbol: "pre_service_locs; pre_inv"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/pre.v#L273-L307"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/model.v"
    blob: "58f6d0751ee7b22fc1dbe02c731324f37c20b9a8"
    lines: "75-140"
    symbol: "ud_secret; ud_msg; ud_root; ud_auth; ud_hypertree_sign"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/model.v#L75-L140"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/games.v"
    blob: "0abcca3e53b16a6438103c78566f96a1c78bd78c"
    lines: "51-95"
    symbol: "slh_ud_model_sign; slh_ud_sign_body"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/games.v#L51-L95"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/model/fors.v"
    blob: "f80df1d492d8e932e07dbdcc95de547974793447"
    lines: "22-60"
    symbol: "shrincs_slh_fors_secret; shrincs_slh_fors_sign; shrincs_slh_fors_public"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/model/fors.v#L22-L60"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/bridge/table.v"
    blob: "8bbbe6b2c885cccc2d01751149a1944876fa5032"
    lines: "71-83"
    symbol: "shrincs_slh_secret_table; shrincs_slh_table"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/bridge/table.v#L71-L83"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/pwit.v"
    blob: "53654c8eed5227c728a072c9c9bb2a5aada01825"
    lines: "64-88"
    symbol: "ptl; pwit"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/pwit.v#L64-L88"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/ud/final.v"
    blob: "e7d9d8b171b1a430f2162a145d3a27cb84b1c24b"
    lines: "204-228"
    symbol: "ud_fk; slh_final_red_gen"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/ud/final.v#L204-L228"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/theorem.v"
    blob: "710bd04adfbd5458fadc72343a7237a306c852a5"
    lines: "160-184"
    symbol: "shrincs_full_correct_and_secure docstring"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L160-L184"
evidence_receipts:
  - claim: "Every ud_root and slh_ud_model_sign pass looks up all 2^61.32 FORS secrets via getm keys, giving >=2^121.6439 order-invariant comparisons per pass (2^126.0436 across 21 GEN calls; 2^161.6543 at q_s=2^40)."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Verified to 0 error against brute-force LinearFmap simulation in findings/FND-163304/evidence/verify_slh_ud_getm_scans.py and verify_output.json."
  - claim: "ptl in slh/ud/pwit.v:64-67 evaluates ud_msg over pvis 5 0, executing 5 full FORS getm passes (>=2^123.9658 order-invariant, 2^123.9761 exact) on a single CHECK at q_s=0."
    pin_index: 6
    method: "derivation"
    result: "supports"
    limitations: "Verified to 0 error against brute-force LinearFmap simulation in verify_slh_ud_getm_scans.py."
  - claim: "slh_pk_game (slh/ud/pre.v:193-208) uses only slh_locations and cannot touch pre_service_locs under pre_inv (lines 273-307)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static Rocq source inspection at commit 8d3798fe60f03e12ad71669e55e1e993d7737029."
links:
  - type: "about"
    target: "COD-libshrincs-full-slh-ud"
  - type: "about"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "FND-155648"
    note: "Prior hash-call count analysis of ud_auth and ptl."
  - type: "cites"
    target: "FND-156628"
    note: "Prior GEN-time query and ud_root hash-call analysis."
  - type: "cites"
    target: "FND-162931"
    note: "Analogous getm linear-scan analysis for stateful FXMSS inside shrincs_R_stateless."
---

## What the text says

In `proof/internal/ssprove/slh/ud/model.v` (lines 75-140) and `slh/ud/games.v` (lines 51-95), the eighteen stateless WOTS+TW reductions evaluate `ud_root` at key generation and `slh_ud_model_sign` on every stateless signing query, reading secrets from `shrincs_slh_secret_table` via `getm` in `slh/bridge/table.v` (lines 71-83). `proof/theorem.v` (lines 160-165) states there is no running-time model.

## The issue

This issue is about the formal security proof reductions in `libshrincs` (`ssprove/shrincs-rom`), not the SHRINCS signature scheme itself. Because `shrincs_slh_secret_table` is a sorted association list holding roughly 2^61.32 secrets and `ud_root` and `slh_ud_model_sign` both walk every FORS leaf in the virtual hypertree, each single key-generation root evaluation or stateless signature performs at least 2^121.64 linear `getm` comparisons, independent of key ordering. Across all eighteen reductions, key generation runs twenty-one root passes (2^126.04 comparisons at zero signing queries), signing scales linearly to 2^161.65 comparisons at 2^40 signatures, and a single chain-collision check runs `ptl` across five full passes (2^123.98 comparisons).

## Does it matter

The abstract SSProve inequality in `proof/theorem.v` remains formally valid because it omits a running-time model. Under any concrete or time-bounded reading, however, every stateless signature and root evaluation pays over 2^121.64 read-side map lookups, even if table construction were made linear.

## What would fix it

Document this per-pass map-scan overhead alongside the running-time disclaimer in `proof/theorem.v`, or replace eager sorted-list secret tables and unmemoized tree walks with on-demand key derivation or cached subtrees.

## Words I introduce

None.

---

## Detailed analysis

### 1. Direct answer to the task question (`slh_pk_game` and `pre_service_locs`)

In `proof/internal/ssprove/slh/ud/pre.v` (lines 193-208 and 273-307), the left-hand-side game `slh_pk_game` is packaged over `slh_locations` (`3100..3104`) and exports `slh_p_gen_body b`, `slh_ud_sign_body ud_fpos hedged q_s cm`, and `slh_filtered_check K c`. None of these procedures read or write `pre_service_locs = batch_pre_locs shrincs_thf` (`batch_done_loc = 1100`, `pre_pp_loc = 54`, `pre_tgts_loc = 55`, `pre_tws_loc = 56`, `pre_rev_loc = 57`), and `pre_inv` explicitly ignores `pre_service_locs` on the left via `heap_ignore pre_service_locs`. Therefore the left-hand-side game cannot touch `pre_service_locs` under `pre_inv`.

### 2. Order-invariant `2^121.64` `getm` scan lower bound per pass (`ud_root` and `slh_ud_model_sign`)

In `slh/bridge/table.v` (lines 71-83), `shrincs_slh_secret_table` is `chMap shrincs_slh_secret_address (bytes 16)`, an ascending sorted association list keyed by `(layer, tree, tag, keypair, x, y)`. Its PRF lookup is `fun _ keys a => odflt (zeros 16) (getm keys a)`. For `m_ov` override blocks (`m_ov = s + 1` in leg `shrincs_R_sl_ud s` for `s = 0..14`; `m_ov = 15` in `shrincs_R_sl_ud_final`, `shrincs_R_sl_chain_pre`, and `shrincs_R_sl_chain_tcr`), the table holds:

- `m_ov = 1`: `2,884,771,487,340,334,080` (`~2^61.3232`) entries
- `m_ov = 15`: `2,902,045,568,102,850,560` (`~2^61.3318`) entries

Every call to either **`ud_root`** (`slh/ud/model.v:106-107`) or **`slh_ud_model_sign`** (`slh/ud/games.v:51-61`, combining `shrincs_slh_fors_sign` on the signed leaf `(0, ti, li)` with `ud_hypertree_sign` -> `ud_auth` across layers `0..4`, which telescopes across `511 * (1 + 512 + 512^2 + 512^3 + 512^4) = 2^45 - 1` sibling FORS instances) looks up **every single one** of the `N_fors = 2^45 * 10 * 2^13 = 2,882,303,761,517,117,440` (`~2^61.3219`) distinct FORS secrets via `shrincs_slh_fors_secret` -> `getm keys`, plus all `C = 1,233,862,911,608,320` WOTS secrets via `ud_secret` -> `getm keys` (and up to `C` additional `ud_lookup` calls for positive digits).

Because looking up an entry at 0-based sorted position `p` in an association list executes `p + 1` comparisons, visiting all `N_fors` distinct FORS keys once satisfies the **order-invariant lower bound**:

- `N_fors * (N_fors + 1) / 2 = 4,153,837,486,827,862,104,265,548,944,134,635,520` (**`2^121.6439`**) comparisons per single `ud_root` or `slh_ud_model_sign` call, regardless of key order or lookup order.

In MathComp's actual ascending `(layer, tree, tag, keypair, x, y)` order (counting FORS + WOTS `ud_secret` lookups, excluding additional positive-digit `ud_lookup` calls):

- **Single pass (`1 ud_root` or `1 slh_ud_model_sign`):**
  - `m_ov = 1` (`R_slh_ud` leg `s = 0`): **`4,159,170,087,797,165,554,817,093,148,509,479,680`** (**`2^121.6457`**)
  - `m_ov = 15` (`R_slh_ud_final`, `R_slh_chain_pre`, `R_slh_chain_tcr`): **`4,184,026,696,485,069,638,053,074,055,628,071,680`** (**`2^121.6543`**)

### 3. `GEN`, `SIGN`, and `CHECK` totals across all 18 stateless WOTS+TW reductions

1. **`GEN` (`q_s = 0`, 21 `ud_root` evaluations across 18 reductions):**
   - The 15 `R_slh_ud` legs evaluate `ud_root` once each (`62,573,975,882,116,763,946,526,254,031,031,635,200` = **`2^125.5569`** exact).
   - The 3 final-world reductions (`R_slh_ud_final`, `R_slh_chain_pre`, `R_slh_chain_tcr`) call `ud_fk` (`slh/ud/final.v:204-207`), which evaluates `ud_root` twice each (`6` calls = `25,104,160,178,910,417,828,318,444,333,768,430,080` = **`2^124.2393`** exact).
   - Combined at `GEN` (`q_s = 0`): **`>= 2^126.0362`** order-invariant (**`87,678,136,061,027,181,774,844,698,364,800,065,280`** = **`2^126.0436`** exact).

2. **`SIGN` scaling (`q_s = 2^40` stateless signatures in a single reduction):**
   - Each stateless `SIGN` call executes `slh_ud_model_sign`, scaling linearly in `q_s`: **`>= 2^161.6439`** order-invariant (**`4,600,386,003,710,538,815,416,450,606,384,295,066,916,806,983,680`** = **`2^161.6543`** exact at `m_ov = 15`).

3. **`CHECK` in `shrincs_R_sl_chain_tcr` (`ptl`, `q_s = 0`):**
   - `ptl` (`slh/ud/pwit.v:64-67`) evaluates `ud_msg` for every coordinate in `pvis 5 0`, traversing all `2^45` FORS public keys once for each of the 5 layers (`5 * N_fors` FORS `getm` calls) plus `4*2^45 + 3*2^36 + 2*2^27 + 2^18` WOTS `ud_secret` calls: **`>= 2^123.9658`** order-invariant (**`20,918,332,638,966,995,914,762,891,054,929,018,880`** = **`2^123.9761`** exact) on a single `CHECK` call.

### 4. Reproducer verification

`findings/FND-163304/evidence/verify_slh_ud_getm_scans.py` simulates `LinearFmap.getm` directly on `ud_root`, `slh_ud_model_sign` (at multiple `(ti, li)` coordinates), and `ptl` for scaled parameters (`L = 3, h = 2, C = 3, F = 2 * 2^2, m_ov in {1, 4}`), asserts exact 0-error equality against every closed-form integer formula, and records all SHRINCS-parameter outputs in `findings/FND-163304/evidence/verify_output.json`.
