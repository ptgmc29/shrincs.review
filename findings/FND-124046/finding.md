---
id: "FND-124046"
type: "finding"
title: "Tutorial claim-to-theorem map omits checked S-TCR-P signer-search lemma grind_search_find_ctr"
summary: "A merged null-result record claims only the SHA-256 corollaries, parameter instantiation, and three th_evalE lemmas back tutorial claims beyond the headline reduction. In proof/ssprove/wots/games.v (lines 275-282), compiled lemma grind_search_find_ctr also equates SQUERY search with find_counter."
authors: [12143774]
created: "2026-12-19T17:42:00Z"
updated: "2026-12-19T17:42:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-926561"
lease: "LSE-137168"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an accuracy discrepancy in merged null-result record GRV-058237, which presents an exhaustive map of checked Rocq theorems and lemmas backing docs/SSPROVE_SECURITY_REVIEW.tex claims while omitting the compiled, Qed-closed, headline-used lemma grind_search_find_ctr (proof/ssprove/wots/games.v:275-282) that formally equates the S-TCR-P SQUERY bounded counter search with the signer's find_counter. Neither the WOTS+C scheme nor the machine-checked SSProve reduction is broken."
claim: "GRV-058237 states that at SHRINCS/libshrincs commit 0c572e747430af5a4fa7ddd7d3089fdffeb59d7d, apart from the headline reduction theorem shrincs_wots_secure_kots, the only tutorial statements backed by named compiled Rocq theorems or lemmas are shrincs_wots_secure_sha256, shrincs_wots_secure_kots_sha256, shrincs_wots_secure_shrincs with shrincs_Hrange, and th_evalE_Tf/Tpk/Tgr, and asserts in table row 5 that all Section 7 (tex 624-1005) correspondence claims are prose apart from those three wrapper equalities. In fact, proof/ssprove/wots/games.v (blob a99ab09d, compiled via proof/_RocqProject:102) proves the Qed-closed lemma grind_search_find_ctr at lines 275-282, equating STCRP_game's SQUERY bounded counter search (proof/ssprove/lib/games/stcrp.v:95) at encode_tweak P (grind_adrs P) with the signer's find_counter P pp m (proof/ssprove/wots/scheme.v:105-106), directly backing the tutorial's S-TCR-P signer-search claims (docs/SSPROVE_SECURITY_REVIEW.tex:726-728, 957-960, 967, 1068-1070) and consumed by R_grind_real/R_grind_ideal (proof/ssprove/wots/hop/grind.v:496, 662) inside the audited headline reduction cone."
targets:
  - "GRV-058237"
  - "SPC-libshrincs-ssprove-tutorial"
assumptions:
  - "Read-only static inspection and independent Python verification of SHRINCS/libshrincs at commit 0c572e747430af5a4fa7ddd7d3089fdffeb59d7d (MIT, Copyright (c) 2026 remix7531); no repository code or Rocq proof scripts were executed."
  - "The proof files under proof/ sit at commit 0c572e747430af5a4fa7ddd7d3089fdffeb59d7d outside the four-file docs/SSPROVE_SECURITY_REVIEW.* manifest of PIN-R4-libshrincs-tutorial, so their git blob hashes and exact line ranges are recorded in evidence and the detailed write-up."
evidence: "Two independent clean-room python3 -I scripts on SHRINCS/libshrincs@0c572e747430af5a4fa7ddd7d3089fdffeb59d7d and merged GRV-058237: (1) Direct blob/declaration parser confirmed exact blobs (docs/SSPROVE_SECURITY_REVIEW.tex e376b52e, proof/ssprove/wots/games.v a99ab09d, proof/ssprove/wots/scheme.v 3e15a573, proof/ssprove/lib/games/stcrp.v 96c56630, proof/ssprove/wots/hop/grind.v 7e455467, proof/ssprove/wots/bound/grind.v 88f7b327, proof/ssprove/wots/theorem.v c8400283, proof/_RocqProject 5125a1b6, proof/assumptions/ssprove.v 54f081fd), 0 mentions of grind_search_find_ctr in GRV-058237, and Qed-closed Lemma grind_search_find_ctr at games.v:275-282 compiled via _RocqProject:102; (2) Static dependency tracer and symbolic substitution confirmed stcrp.v:95 instantiated with thf_grind P, encode_tweak P (grind_adrs P) (hop/grind.v:131), grind_enc P, grind_prp P, wcp_c_max P matches games.v:276-277 token-for-token, traced grind_search_find_ctr -> R_grind_real/R_grind_ideal (hop/grind.v:496,662) -> grind_hop_eq (bound/grind.v:45-46) -> shrincs_wots_secure_ideal_sk (theorem.v:122) -> shrincs_wots_secure -> shrincs_wots_secure_kots (probed in assumptions/ssprove.v:54-62) with 0 proof gaps across proof/ssprove/**/*.v, and verified 256/256 search-success (156) and search-abort (100) matches on a finite operational model."
finder_confidence: 0.99
prior_art: "Confirms misalignment MIS-002637 against merged GRV-058237 (TASK-921131 / ASK-011499). Checked upstream/main findings/ via fresh git fetch + git grep and MCP duplicate_check (max similarity 0.222, duplicate: false): zero prior findings target GRV-058237. Related prior records: FND-044786 (critiques the separate bounded-vs-unbounded abort monotonicity argument at docs/SSPROVE_SECURITY_REVIEW.tex:968-971) and FND-032982 (cited by GRV-058237 on Table 7 QROM bounds)."
pins:
  - pin: "PIN-R4-libshrincs-tutorial"
    path: "docs/SSPROVE_SECURITY_REVIEW.tex"
    blob: "e376b52e7f95da4ca0ece51b1f9a1734f76f6dad"
    lines: "956-967"
    symbol: "S-TCR-P correspondence with the SSProve game"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.tex#L956-L967"
  - pin: "PIN-R4-libshrincs-tutorial"
    path: "docs/SSPROVE_SECURITY_REVIEW.tex"
    blob: "e376b52e7f95da4ca0ece51b1f9a1734f76f6dad"
    lines: "720-728"
    symbol: "grind_enc_core and grind_prp_core match signer's counter search"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.tex#L720-L728"
  - pin: "PIN-R4-libshrincs-tutorial"
    path: "docs/SSPROVE_SECURITY_REVIEW.tex"
    blob: "e376b52e7f95da4ca0ece51b1f9a1734f76f6dad"
    lines: "1068-1070"
    symbol: "bounded S-TCR-P target-oracle search matches function analyzed by formal proof"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.tex#L1068-L1070"
evidence_receipts:
  - claim: "docs/SSPROVE_SECURITY_REVIEW.tex (e376b52e L720-728, L956-967, L1068-1070) states that S-TCR-P SQUERY instantiates enc, prp, and cap with the signer's encoding, predicate, and counter bound so its bounded search matches the formal proof."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only inspection of docs/SSPROVE_SECURITY_REVIEW.tex at commit 0c572e747430af5a4fa7ddd7d3089fdffeb59d7d."
  - claim: "At commit 0c572e74, proof/ssprove/wots/games.v (a99ab09d L275-282, in proof/_RocqProject:102) proves Qed-closed Lemma grind_search_find_ctr equating SQUERY's search with find_counter P pp m, consumed by R_grind_real/R_grind_ideal and omitted by GRV-058237."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room static parsing, dependency tracing, and 256-case finite simulation in python3 -I; no Rocq execution."
links:
  - type: "about"
    target: "SPC-libshrincs-ssprove-tutorial"
  - type: "cites"
    target: "GRV-058237"
    note: "Merged null-result record whose claim-to-theorem inventory omits grind_search_find_ctr."
  - type: "cites"
    target: "FND-044786"
    note: "Prior accepted finding examining the separate bounded-vs-unbounded abort monotonicity argument in the same S-TCR-P correspondence subsection."
  - type: "cites"
    target: "FND-032982"
    note: "Prior accepted finding on Table 7 QROM bounds cited by GRV-058237."
follow_ups: []
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents: []
---

## What the text says

In `docs/SSPROVE_SECURITY_REVIEW.tex` (lines 720-728, 956-967, and 1068-1070), the tutorial states that the S-TCR-P target oracle `SQUERY` instantiates `enc`, `prp`, and `cap` with the signer's encoding, acceptance predicate, and counter bound, and that its bounded counter search matches the function analyzed by the formal proof. A merged null-result record maps the tutorial's claims to compiled Rocq declarations and asserts that, apart from the headline reduction, only the two SHA-256 corollaries, the parameter instantiation with `shrincs_Hrange`, and three `th_evalE` wrapper equalities are checked theorems or lemmas, calling all remaining assumption-game correspondence claims prose.

## The issue

This discrepancy is in a prior review record rather than in the WOTS+C signature scheme or its machine-checked proof. Thirty-four lines after the three `th_evalE` lemmas in `proof/ssprove/wots/games.v` (lines 275-282), the branch compiles the `Qed`-closed lemma `grind_search_find_ctr`, which proves that the `SQUERY` counter-search expression equals the signer's `find_counter` function. Both branches of the grinding reduction rewrite with this lemma, so it sits inside the audited headline theorem's dependency cone.

## Does it matter

The WOTS+C scheme and reduction are unaffected. However, calling the S-TCR-P signer-search match prose understates what Rocq actually checks in the tutorial branch.

## What would fix it

Add `grind_search_find_ctr` (`proof/ssprove/wots/games.v`, lines 275-282) to the record's claim-to-theorem inventory as the checked lemma backing the S-TCR-P bounded-search correspondence, while keeping the pen-and-paper unbounded-search comparison marked as prose.

## Words I introduce

- **`grind_search_find_ctr`**: the Rocq lemma in `proof/ssprove/wots/games.v` (lines 275-282) proving that the `SQUERY` bounded counter search over `0..wcp_c_max P - 1` at the encoded grinding address equals `find_counter P pp m`.
- **`find_counter`**: the signer's bounded counter-search function defined in `proof/ssprove/wots/scheme.v` (lines 105-106).
- **`th_evalE`**: shorthand for the three tweak-evaluation lemmas `th_evalE_Tf`, `th_evalE_Tpk`, and `th_evalE_Tgr` in `proof/ssprove/wots/games.v` (lines 231-241).

## Detailed write-up

Confirms misalignment `MIS-002637` against merged null-result record `GRV-058237` (`TASK-921131` / `ASK-011499`, subject `SPC-libshrincs-ssprove-tutorial`).

Attribution: `SHRINCS/libshrincs` at `0c572e747430af5a4fa7ddd7d3089fdffeb59d7d`, MIT, Copyright (c) 2026 remix7531.

### 1. Exact claim in `GRV-058237`

`GRV-058237` states in three places that no other checked Rocq lemma backs the tutorial's Section 7 assumption-game correspondence claims:

- **Front-matter `summary` (`GRV-058237.md:6`):** *"Beyond the headline reduction, four named items back tutorial claims: two SHA-256 corollary theorems, the parameter instantiation with shrincs_Hrange, and three th_evalE lemmas."*
- **Short answer (`GRV-058237.md:123-127`):** *"apart from the headline reduction theorem `shrincs_wots_secure_kots`, the only tutorial statements that are statements of a named Rocq theorem or lemma compiled by the branch's build are: (1) `shrincs_wots_secure_sha256`, `shrincs_wots_secure_kots_sha256` ... (2) `shrincs_wots_secure_shrincs` and `shrincs_Hrange` ... (3) `th_evalE_Tf`, `th_evalE_Tpk`, `th_evalE_Tgr` in `proof/ssprove/wots/games.v`."*
- **Claim-to-theorem map row 5 (`GRV-058237.md:146`):** *"The six assumption-game sections: definitions of PRF, SM-UD, SM-TCR, S-TCR-P, SM-PRE and their correspondence with pen-and-paper experiments (tex 624-1005) | ... | Compiled definitions, not theorems. The correspondence claims are prose; only the wrapper equalities of row 4 are named lemmas."*

`GRV-058237.md` contains `0` occurrences of `grind_search_find_ctr`.

### 2. Tutorial statements backed by `grind_search_find_ctr`

At `PIN-R4-libshrincs-tutorial` (`docs/SSPROVE_SECURITY_REVIEW.tex`, blob `e376b52e7f95da4ca0ece51b1f9a1734f76f6dad`, 1,102 lines):

- **Lines 720-728** (`lst:grind-instance`, listing `proof/ssprove/wots/games.v:186-192`): states that `grind_enc_core` and `grind_prp_core` are *"the same encoding and acceptance condition used by the signer's counter search."*
- **Lines 956-967** (Section 7.6, *"Correspondence with the SSProve game"*): describes `SQUERY`'s search over `0..cap-1` for the first counter satisfying `prp` (aborting if none exists) and states that *"The WOTS+C reduction uses one target and instantiates `enc`, `prp`, and `cap` with the signer's encoding, acceptance predicate, and counter bound."*
- **Lines 1068-1070** (Section 7.8): states that *"The formal target oracle selects the least acceptable counter below a finite cap and aborts if no such counter exists. ... The bounded search matches the function analyzed by the formal proof."*

### 3. Pinned proof-tree evidence at `0c572e747430af5a4fa7ddd7d3089fdffeb59d7d`

The proof files below were read at the same commit `0c572e747430af5a4fa7ddd7d3089fdffeb59d7d` (outside the four-file `docs/SSPROVE_SECURITY_REVIEW.*` manifest of `PIN-R4-libshrincs-tutorial`, matching `GRV-058237`'s own scope):

- **`proof/ssprove/wots/games.v`** (blob `a99ab09deca10daa2cbae52399d50cb061fca2d5`, compiled at `proof/_RocqProject:102`, blob `5125a1b6727c409fcf436938b0e6ffb06326b8b1`):
  - Lines `231-241`: `Lemma th_evalE_Tf`, `th_evalE_Tpk`, `th_evalE_Tgr` (the three lemmas listed in `GRV-058237` row 4).
  - Lines `275-282`: `Lemma grind_search_find_ctr pp (m : wcp_M P)` proves
    `ohead [seq i <- iota 0 (wcp_c_max P) | grind_prp (th_eval thf_grind pp (encode_tweak P (grind_adrs P)) (grind_enc m i))] = find_counter P pp m`,
    closed with `Qed.` by rewriting `/find_counter`, `/good_counter`, `/grind_prp`, `/digest_of`, and `th_evalE_Tgr`.
  - Other auxiliary lemmas in the same file (`core_decodeE` L225-227, `chainf_Fw` L298-300, `G_forge_sampledkey_sign_verifies` L347-355, `find_counter_isSome_good` L388-393) are internal plumbing, whereas `grind_search_find_ctr` directly states the `SQUERY`-to-signer bounded-search equivalence described in the tutorial.
- **`proof/ssprove/lib/games/stcrp.v`** (blob `96c566304c9393dbb33728eb0cbd54061e92abbf`, `_RocqProject:86`):
  - Lines `95-111`: `SQUERY` computes `let found := [seq i <- iota 0 cap | prp (th_eval T pp t (enc m i))] in`, returning `(th_eval T pp t (enc m i), i)` on `i :: _` and executing `#assert false` on `[::]`.
- **`proof/ssprove/wots/scheme.v`** (blob `3e15a573697b656722f144793303ddb915016cc8`, `_RocqProject:101`):
  - Lines `105-106`: defines `find_counter (pp : wcp_PP P) (m : wcp_M P) : option nat := ohead [seq c <- iota 0 (wcp_c_max P) | good_counter pp m c]`, consumed by `shrincs_wots_sign` at lines `185-187`.
- **Headline reduction dependency chain (compiled and audited):**
  - `proof/ssprove/wots/hop/grind.v` (blob `7e45546724a7f89f92e10b28364d3eab60cb4e7b`, `_RocqProject:109`): `R_grind` issues `SQUERY` at `encode_tweak P (grind_adrs P)` (L131); both `R_grind_real` (L496) and `R_grind_ideal` (L662) invoke `have hfc := grind_search_find_ctr P pp m` to equate the oracle's search/abort with `G_forge_uniformchains`'s `find_counter` guard.
  - `proof/ssprove/wots/bound/grind.v` (blob `88f7b3278ce78cec78efdd46c57168e0ee3acbbc`, `_RocqProject:118`): `grind_hop_eq` (L40-48) rewrites via `R_grind_real` (L45) and `R_grind_ideal` (L46).
  - `proof/ssprove/wots/theorem.v` (blob `c84002837158b2feee7b0fe0c690f3a62a9b228b`, `_RocqProject:123`): `shrincs_wots_secure_ideal_sk` applies `grind_hop_eq` at L122 and feeds `shrincs_wots_secure` (L191, L222, L252) and `shrincs_wots_secure_kots` (L286, L305).
  - `proof/assumptions/ssprove.v` (blob `54f081fd103dede15257a10737737eceed48db80`): probes `shrincs_wots_secure`, `shrincs_wots_secure_ideal_sk`, `shrincs_wots_secure_kots`, `shrincs_wots_secure_kots_ideal_sk`, `shrincs_wots_secure_shrincs`, `shrincs_wots_secure_sha256`, and `shrincs_wots_secure_kots_sha256` (L54-77).

### 4. Scope caveat preserved

`grind_search_find_ctr` proves equivalence between the formal `STCRP_game` bounded `SQUERY` search and the formal signer's bounded `find_counter`. It does **not** prove equivalence between the formal bounded `STCRP_game` and the pen-and-paper unbounded S-TCR-P experiment (which remains prose; the separate monotonicity claim at `tex:968-971` is already addressed by `FND-044786`).

## Method

Two independent clean-room `python3 -I` checks were executed against the read-only checkout of `SHRINCS/libshrincs` at `0c572e747430af5a4fa7ddd7d3089fdffeb59d7d` and `GRV-058237.md`:

1. **Direct blob, line, and declaration parser (`check1_direct_parse.py`):** independently hashed all 9 files via git-blob SHA-1, verified 0 mentions of `grind_search_find_ctr` and the exact exclusivity wording in `GRV-058237.md`, extracted exact tutorial lines (`tex:664-665, 720-728, 956-967, 1068-1070`), enumerated every `Lemma`/`Theorem`/`Corollary` in `proof/ssprove/wots/games.v` confirming `grind_search_find_ctr` (`L275-282`, `Qed`), and verified `_RocqProject` inclusion (`L86, 101, 102, 109, 118, 123`).
2. **Dependency-cone tracer, symbolic substitution, and finite operational model (`check2_dep_and_equiv.py`):** independently matched `stcrp.v:95` substituted with `thf_grind P`, `encode_tweak P (grind_adrs P)`, `grind_enc P`, `grind_prp P`, `wcp_c_max P` against `games.v:276-277`, traced the full call chain to `proof/assumptions/ssprove.v:54-77` with `0` `Admitted`/`admit`/`give_up` hits across `proof/ssprove/**/*.v`, and checked `SQUERY` vs `find_counter` equivalence across 256 finite toy instances (`c_max = 4`: `156` successes and `100` aborts, `256/256` exact match).
