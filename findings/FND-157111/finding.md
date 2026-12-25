---
id: "FND-157111"
type: "finding"
title: "Single-leaf R_ud & R_compress hit committed tweaks in KFORGE and charge 10,080..26,880 COMMIT hashes"
summary: "Answering TASK-037726: SMTCR_game checks target_class and ~~revealed before seed reveal; however, R_compress and R_ud evaluate exact committed tweaks in unbounded KFORGE (up to 26/leg, 224 across 14 legs) and R_ud.COMMIT bills 10,080..26,880 in-class SMUD_rom hashes at q_F=q_A=0."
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
task: "TASK-037726"
lease: "LSE-177746"
finding_type: "discrepancy"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml ('A measurable loss of security margin that keeps the property intact') and parallels FND-087158 and FND-033645 (both medium) on Tier-1 PIN-R4-libshrincs-full. When composing shrincs_correct_and_secure with shrincs_smtcr_rom_bound and shrincs_smud_rom_bound, R_compress and R_ud directly evaluate Th post-reveal at exact committed TQUERY/UQUERY challenge tweaks on every unbounded KFORGE call (forcing 1..2*q_F charged SMTCR_rom queries in R_compress and up to 26*q_F per leg / 224*q_F across all 14 real R_ud legs, losing 7.81+log2(q_F) bits even under per-target EVAL relaxation), while R_ud.COMMIT executes rud_sig and complete_ends post-UGETPP inside wots_c_hash_class, forcing up to 10,080 (CSE) / 26,880 (CBV) charged SMUD_rom.HASH queries across all 28 legs at q_F=q_A=0 (13.30..14.71 bits lost at zero adversarial hash queries)."
claim: "In SHRINCS/libshrincs at commit 8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full), auditing SMTCR_game target-class enforcement for TASK-037726 confirms that smtcr.SMTCR_game (proof/games.v L98-165) and smtcr_rom.SMTCR_rom (L1581-1625) enforce #assert (target_class t) and #assert ~~ revealed at the top of TQUERY before recording targets or revealing pp, close target selection via #put tcr_rev_loc := true in GETPP, and exclude target_class from EVAL via #assert ~~ (target_class t). However, inspecting the two single-leaf WOTS+C hash reductions omitted from FND-087158 and FND-155284 — R_compress (proof/internal/ssprove/wots/hop/compress.v L206-248) and R_ud (proof/internal/ssprove/wots/hop/ud.v L309-339) — reveals direct ROM-composability defects against shrincs_smtcr_rom_bound and shrincs_smud_rom_bound (proof/theorem.v L66-84, L280-296): (1) R_compress.KFORGE (L224-247, lacking a one-shot done guard in KOTS_vc_game, proof/games.v L543-550) calls shrincs_wots_verify (L232), directly evaluating T_sf post-reveal on the exact committed TQUERY tweak pk_adrs P before cp_cko (CHECK), forcing a mandatory charged SMTCR_rom.HASH query on every KFORGE call (including rejecting calls where CHECK is never invoked, and doubling charged SMTCR_rom queries from q_F to 2*q_F on compression collisions), while discarding COMMIT's ends (L216-222) and re-evaluating complete_ends 4x (960 F calls) and digest_of 6x (6 H_grind calls) under call-by-value per collision KFORGE; (2) R_ud P true s KFORGE (ud.v L328-335) calls shrincs_wots_verify, evaluating F post-reveal directly on exact committed UQUERY challenge tweaks chain_tweak P i s whenever d_i >= s + 2 and d*_i <= s — hitting up to 26 exact committed tweaks per KFORGE in legs s = 6 and s = 7 and up to 224 across all 14 real legs (for d = [15]*16 ++ [0]*16, d* = [0]*16 ++ [15]*16), billing up to 26*q_F / 224*q_F mandatory SMUD_rom.HASH calls even under per-target EVAL relaxation (7.81 + log2(q_F) bits lost at q_A = 0); and (3) R_ud.COMMIT (ud.v L321-326) evaluates rud_sig (4x CBV) and complete_ends (2x CBV) after UGETPP inside wots_c_hash_class, where SMUD_rom.EVAL aborts (proof/games.v L1818-1822), charging up to 464 (CSE) / 1,376 (CBV) SMUD_rom.HASH queries at s = 0 and 10,080 (CSE) / 26,880 (CBV) across all 28 R_ud legs at q_F = q_A = 0 (13.30..14.71 bits of cumulative concrete ROM margin lost before any forgery attempt)."
targets:
  - "COD-libshrincs-full-theorems"
assumptions:
  - "Static Rocq source inspection of SHRINCS/libshrincs at commit 8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full), corroborated by a standalone clean-room Python 3 verification script (evidence/verify_wots_rud_rcompress.py); no upstream Rocq or C code was executed."
  - "shrincs_correct_and_secure states its abstract inequality against standard-model SMTCR_game and SMUD_game where Th is concrete (proof/theorem.v L57-84), while shrincs_smtcr_rom_bound and shrincs_smud_rom_bound are separate random-oracle theorems (L274-296); the defect manifests when composing these concrete reductions with the companion ROM bounds."
evidence: "Verbatim inspection of proof/games.v (L98-165, L543-550, L1581-1625, L1795-1827), proof/theorem.v (L57-84, L274-296), proof/internal/ssprove/wots/hop/compress.v (L206-248), proof/internal/ssprove/wots/hop/ud.v (L270-339), and proof/internal/ssprove/lib/chain/ud.v (L76-85) at commit 8d3798fe60f03e12ad71669e55e1e993d7737029, verified by evidence/verify_wots_rud_rcompress.py (all assertions passed)."
evidence_receipts:
  - claim: "SMTCR_game and SMTCR_rom enforce target_class and ~~revealed at the start of TQUERY, close selection in GETPP via tcr_rev_loc := true, and forbid target_class in EVAL"
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static inspection of pinned proof/games.v; no Rocq compilation executed."
  - claim: "R_compress.KFORGE calls shrincs_wots_verify on every unbounded KFORGE, evaluating T_sf at the exact committed TQUERY tweak pk_adrs P before CHECK and re-running complete_ends 4x (960 F) and digest_of 6x under CBV"
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static inspection of pinned proof/internal/ssprove/wots/hop/compress.v; call-by-value counts reflect unmemoized syntactic applications."
  - claim: "R_ud P true s KFORGE evaluates F at up to 26 (s=6,7) / 224 (14 legs) exact committed UQUERY tweaks per KFORGE, and R_ud.COMMIT runs 4x rud_sig + 2x complete_ends inside wots_c_hash_class after UGETPP (up to 10,080 CSE / 26,880 CBV across 28 legs)"
    pin_index: 3
    method: "runner"
    result: "supports"
    limitations: "Clean-room Python 3 witness verification in findings/FND-157111/evidence/verify_wots_rud_rcompress.py over WOTS+C constant-sum-240 digit vectors; no upstream Rocq or C executed."
finder_confidence: 0.97
prior_art: "Checked upstream/main findings/ and open PRs and ran MCP duplicate_check (duplicate: false, max similarity 0.228 to FND-087158). Cleanly disjoint from FND-087158 (which audited R_chain_tcr and R_chain_pre outside verification and explicitly left verification-time committed-tweak calls in R_ud and R_compress unanalyzed), FND-155284 (single-leaf R_grind), FND-031442 (pre-reveal COMMIT EVAL counts), FND-078613 (0c572e74 tutorial meta-correction on GRV-048463's R_ud COMMIT syntax count without ROM composition or KFORGE committed-tweak analysis), and FND-033646 / FND-156438 (FXMSS multi-leaf reductions)."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/games.v"
    blob: "d2114609fc00094a2eab11cf29e8e3a1cfc6be03"
    lines: "98-165"
    symbol: "smtcr.SMTCR_game (TQUERY, GETPP, CHECK, EVAL)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/games.v#L98-L165"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/theorem.v"
    blob: "710bd04adfbd5458fadc72343a7237a306c852a5"
    lines: "64-84"
    symbol: "shrincs_correct_and_secure (R_ud and R_compress terms)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L64-L84"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/wots/hop/compress.v"
    blob: "8d7dd44a9152dcdcc002def65a2d8224cbe232a3"
    lines: "206-248"
    symbol: "R_compress (COMMIT and KFORGE)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/wots/hop/compress.v#L206-L248"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/wots/hop/ud.v"
    blob: "487c22a3981b13addc74747f2767709c0dc7a477"
    lines: "270-339"
    symbol: "r_ud_loop and R_ud (COMMIT and KFORGE)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/wots/hop/ud.v#L270-L339"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/lib/chain/ud.v"
    blob: "50c209d982fff086b64fbf1d7d751c3d9e4acca2"
    lines: "76-85"
    symbol: "rud_sig"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/lib/chain/ud.v#L76-L85"
links:
  - type: "about"
    target: "COD-libshrincs-full-theorems"
  - type: "cites"
    target: "PIN-R4-libshrincs-full"
---

# Single-leaf R_ud & R_compress hit committed tweaks in KFORGE and charge 10,080..26,880 COMMIT hashes

## What the text says

The single-leaf one-time signature theorem bounds forgery advantage through six reduction families against concrete hash games, accompanied by separate random-oracle bounds where free evaluation is restricted to tweaks outside the reserved target class and all other hash or check calls share a query budget.

## The issue

Both the compression and undetectability reductions break clean random-oracle composition. On every unbounded forgery check, the compression reduction hashes the candidate endpoints at the exact committed target tweak before calling the game check, billing a charged hash even on rejecting checks, doubling charges on collisions, and recomputing chain ends four times. Across its fourteen real hybrid legs, the undetectability reduction hashes directly at up to twenty-six exact committed tweaks per forgery check in one leg and two hundred twenty-four across all fourteen legs, while its commit step runs post-reveal in-class chain completions without sharing subexpressions, billing thousands of hashes before any forgery attempt.

## Does it matter

Yes. Because the forgery-check calls hit exact committed tweaks, relaxing the evaluation ban from whole-class to per-target cannot avoid these charges, causing measurable security-margin loss even at zero direct adversary hash queries.

## What would fix it

Cache completed chain ends in the compression reduction and dispatch directly to the check oracle, let-bind chain outputs inside the undetectability commit body, and enforce a one-shot forgery check.

## Words I introduce

None; all terms and identifiers come directly from the pinned Rocq proof sources.

## Direct Answer to `TASK-037726`

In `proof/games.v`, `smtcr.SMTCR_game` (lines `98-165`, blob `d2114609fc00094a2eab11cf29e8e3a1cfc6be03`) and its random-oracle counterpart `smtcr_rom.SMTCR_rom` (lines `1581-1625`) enforce target-class constraints strictly before seed revelation through four ordered guards:

1. **`TQUERY` pre-reveal & class gate (`L100-109`, ROM `L1584-1595`):** Executes `#assert (target_class t)` (`#assert (C t)` in ROM), reads `tcr_rev_loc` and asserts `#assert ~~ revealed`, then asserts `#assert (size tws < p)%N` and `#assert (t \notin tws)` **before** writing `tcr_tgts_loc`/`tcr_tws_loc` or calling `get_pp`.
2. **Revelation closure (`GETPP`, `L120-131`, ROM `L1597-1601`):** Lazily samples (or reuses) `pp`, writes `#put tcr_rev_loc := true`, and returns `pp`, permanently disabling `TQUERY`. Note that lazy `pp` sampling inside `TQUERY`/`EVAL` does not set `tcr_rev_loc`; only `GETPP` closes target selection.
3. **Post-reveal `CHECK` gate (`L132-152`, ROM `L1602-1615`):** Asserts `#assert revealed` before inspecting `tcr_tgts_loc` (and charging `rom_charge count_id q` in `SMTCR_rom`).
4. **Complementary outside-class `EVAL` gate (`L153-164`, ROM `L1616-1620`):** Asserts `#assert ~~ (target_class t)` (`#assert ~~ (C t)` in ROM) before evaluating `Th` / `read_hash`.

## Technical Analysis of the ROM-Composability Defects

### 1. `R_compress` (`proof/internal/ssprove/wots/hop/compress.v:206-248`)

In `shrincs_correct_and_secure` (`proof/theorem.v:73-74`), `R_compress` reduces against `SMTCR_game shrincs_thf wots_c_pk_class 1`, whose companion ROM bound is `shrincs_smtcr_rom_bound` (`q / 2^128`, `proof/theorem.v:280-284`).

- **Exact committed-`TQUERY` tweak evaluation on every `KFORGE`:** In `COMMIT` (`compress.v:217`), `R_compress` commits its single target via `opr cp_tqo (encode_tweak P (pk_adrs P), wcp_encode_ends P ends)` at `pk_adrs P` (in `wots_c_pk_class`) and then **discards `ends`**, persisting only `Some (sgs, c)` in `r_compress_sig_loc` (`L221`). After `GETPP` (`L218`), `KFORGE` (`L224-247`) — which has no one-shot `done` guard in `KOTS_vc_game` (`proof/games.v:543-550`) — invokes `shrincs_wots_verify P pk.1 pk.2 mst sgst` (`L232`). That verification directly evaluates `wcp_T_sf` (`Th`) at the **exact committed `TQUERY` tweak `pk_adrs P`** before reaching `cp_cko` (`CHECK`, `L239`). Under `SMTCR_rom` (`proof/games.v:1616-1624`), `EVAL` aborts on `wots_c_pk_class` (and even per-target `EVAL` relaxation rejects the exact committed target tweak `pk_adrs P`), so every `KFORGE` call consumes a charged `SMTCR_rom.HASH` query — even on rejecting/non-colliding `KFORGE` calls where `CHECK` is never invoked — and compression-collision `KFORGE` calls consume **2 charged `SMTCR_rom` queries per call** (`1` `HASH` in `shrincs_wots_verify` + `1` `CHECK` at `L239`), scaling as `q_F` to `2 * q_F` at `q_A = 0`.
- **4× `complete_ends` and 6× `digest_of` re-evaluation per collision `KFORGE`:** Because `ends` is discarded in `COMMIT` and neither `digest_of` nor `complete_ends` is `let`-bound in `KFORGE` (`L232-241`), a single compression-collision `KFORGE` executes under call-by-value: `shrincs_wots_verify` (`1` `H_grind` + `240` `F` + `1` committed `T_sf`), the digest equality guard (`L234`: `2` `H_grind`), the endpoint inequality guard (`L237-238`: `2` `H_grind` + `480` `F`), and the `cp_cko` argument (`L240`: `1` `H_grind` + `240` `F`) — totaling **`960` `F` evaluations and `6` `H_grind` evaluations** per collision `KFORGE`.

### 2. `R_ud` (`proof/internal/ssprove/wots/hop/ud.v:270-339`, `lib/chain/ud.v:76-85`)

In `shrincs_correct_and_secure` (`proof/theorem.v:67-69, 80-82`), `R_ud` appears **28 times** (`14` real-side legs `R_ud P true s` and `14` false-side legs `R_ud P false s` for `s in 0..13`) against `SMUD_game shrincs_thf wots_c_hash_class 32`, whose companion ROM bound is `shrincs_smud_rom_bound` (`q / 2^128`, `proof/theorem.v:292-296`).

- **Exact committed-`UQUERY` tweak hits in `R_ud P true s` `KFORGE`:** In `COMMIT` (`ud.v:270-279, 319`), `r_ud_loop` issues `UQUERY` at `chain_tweak P i s` (`wots_c_hash_class`) for every chain `i` with signed digit `d_i >= s + 2`. In `KFORGE` (`ud.v:328-335`, unbounded in `q_F`), `R_ud P true s` calls `shrincs_wots_verify`, which runs `complete_ends` from `d*_i` to `15`. Whenever `d_i >= s + 2` and `d*_i <= s`, `shrincs_wots_verify` evaluates `F` (`Th`) post-reveal directly on the **exact committed `UQUERY` tweak `chain_tweak P i s`**:
  - **Single-leg peak (`s = 6` and `s = 7`):** `26` exact committed `UQUERY` tweaks hit on a **single** `KFORGE` call (e.g., at `s = 6`: `d = [8]*26 + [15, 15, 2, 0, 0, 0]`, `d* = [6]*26 + [15, 15, 15, 15, 15, 9]`, both constant-sum `240`; at `s = 7`: `d = [9]*26 + [6, 0, 0, 0, 0, 0]`, `d* = [7]*26 + [15, 15, 15, 13, 0, 0]`).
  - **14-leg cumulative peak:** Summed across `s = 0..13`, a single `KFORGE` hits `sum_{i : d*_i + 2 <= d_i} (d_i - d*_i - 1)` committed tweaks, maximized at **`16 * 14 = 224` exact committed `UQUERY` tweaks per `KFORGE`** (`d = [15]*16 + [0]*16`, `d* = [0]*16 + [15]*16`, `16` hits in every leg `s = 0..13`).
  - Because `KFORGE` has no `done` guard, `q_F` `KFORGE` calls force up to `26 * q_F` (`s = 6, 7`) and `224 * q_F` (total across 14 real legs) mandatory `SMUD_rom.HASH` charges even under per-target `EVAL` relaxation, losing **`7.81 + log2(q_F)` bits** of concrete ROM margin at `q_A = 0`.
- **Post-`UGETPP` in-class `COMMIT` `HASH` charges even at `q_F = q_A = 0`:** After `UGETPP` (`ud.v:320`), `R_ud.COMMIT` (`L321-326`) writes `rud_sig` four times and `complete_ends` twice without `let`-bindings, all inside `wots_c_hash_class`, where `SMUD_rom.EVAL` aborts (`proof/games.v:1818-1822`). For `d = [15]*16 + [0]*16`, `rud_sig` (`lib/chain/ud.v:76-85`) performs `224` in-class `F` calls at `s = 0` and `complete_ends` always performs `240`, forcing:
  - Leg `s = 0`: `464` (CSE) / `1,376` (CBV) charged `SMUD_rom.HASH` calls at `q_F = q_A = 0`.
  - All 14 legs (one side): `5,040` (CSE) / `13,440` (CBV) charged `SMUD_rom.HASH` calls.
  - All 28 legs (both `true` and `false` sums in `shrincs_correct_and_secure`): **`10,080` (CSE, `13.30` bits) / `26,880` (CBV, `14.71` bits)** charged `SMUD_rom.HASH` calls before any `KFORGE` call. (For balanced digits `[8]*16 + [7]*16`, the 28-leg totals are `8,768` CSE / `21,632` CBV, losing `13.10`–`14.40` bits.)

## Reproducible Verification

Running `python3 findings/FND-157111/evidence/verify_wots_rud_rcompress.py` reproduces every single-leg, 14-leg, 28-leg, and `R_compress` count above and asserts all exact witnesses (`ALL ASSERTIONS PASSED`).
