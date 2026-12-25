---
id: "FND-165462"
type: "finding"
title: "wots/guard/hybrids.v omits COMMIT guards on HGw and proves zero Pr_code fail abort lemmas"
summary: "In SHRINCS/libshrincs (8d3798fe), wots/guard/hybrids.v (19 lemmas) omits both COMMIT guard lemmas on the UD hybrid game HGw (proving only ud_hybrid_forge_no_setup despite HGw's two #assert gates in wots/hop/ud.v) and proves zero Pr_code fail abort lemmas across all seven WOTS hybrid families."
authors: [81634424]
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
task: "TASK-940399"
lease: "LSE-188197"
finding_type: "discrepancy"
claimed_severity: "low"
severity_argument: "Fits the low tier of policy/severity.yaml: concrete proof-audit guard-coverage discrepancy in the pinned SHRINCS/libshrincs ssprove/shrincs-rom development (1.50x target) where wots/guard/hybrids.v omits both COMMIT protocol-abort guard lemmas on the UD hybrid game HGw (the sole outlier among seven WOTS hybrid game families) and proves zero Pr_code fail abort lemmas (contrasting with wots/guard/public.v and lib/guard/kots.v), leaving active #assert abort paths unpinned without falsifying the top-level Qed theorems. Directly parallels accepted low-severity SSProve guard-omission findings FND-053334 and FND-164141."
claim: "In SHRINCS/libshrincs at commit 8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full), proof/internal/ssprove/wots/guard/hybrids.v (blob f321f2d1, 19 lemmas) has two structural guard-coverage omissions across the WOTS+C hybrid game suite: (1) while six of the seven hybrid families (sampledkey, uniformchains, keyed, grind, compress, chain) each prove three AdvOf guard lemmas (*_commit_no_setup, *_commit_over_budget, *_forge_no_setup), the UD hybrid family HGw (defined in proof/internal/ssprove/wots/hop/ud.v L125-160, blob 487c22a3, with two active COMMIT #assert gates: `#assert ~~ (isSome pko)` and `#assert (isSome ((find_counter P) pp m))`) proves only `ud_hybrid_forge_no_setup`, omitting both `ud_hybrid_commit_no_setup` and `ud_hybrid_commit_over_budget`; (2) wots/guard/hybrids.v proves zero `Pr_code fail` abort lemmas (0 of 19; all 19 lemmas are `AdvOf` pins), whereas wots/guard/public.v (blob 0007a49e) and lib/guard/kots.v (blob 3ed1585f) both pair their `AdvOf` pins with explicit `Pr_code fail` abort lemmas (`*_commit_phase_abort`)."
targets:
  - "IMP-libshrincs-full"
assumptions:
  - "Evaluated strictly against the pinned Rocq/SSProve files at SHRINCS/libshrincs commit 8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full); these missing guard lemmas are proof-audit coverage gaps and do not by themselves invalidate the Qed security reductions."
evidence: "Static inspection and automated stdlib Python audit (findings/FND-165462/evidence/verify_wots_hybrids_guards.py, output in findings/FND-165462/evidence/verify_output.txt) verifying exact 40-char git blob hashes, active COMMIT #assert gates in wots/hop/ud.v (487c22a3), complete per-family lemma matrix in wots/guard/hybrids.v (f321f2d1), and Pr_code fail counts against wots/guard/public.v (0007a49e) and lib/guard/kots.v (3ed1585f)."
evidence_receipts:
  - method: "source"
    claim: "wots/hop/ud.v (L125-160) defines HGw COMMIT with `#assert ~~ (isSome pko)` and `#assert (isSome ((find_counter P) pp m))`, yet wots/guard/hybrids.v proves only ud_hybrid_forge_no_setup and 0 COMMIT lemmas for HGw."
    pin_index: 0
    result: "supports"
    limitations: "Static Rocq source inspection confirms absent guard declarations against active #assert gates; does not claim a soundness break in the top-level theorem."
  - method: "runner"
    claim: "verify_wots_hybrids_guards.py (findings/FND-165462/evidence/verify_wots_hybrids_guards.py) verifies all 4 blob hashes, the 6x3 + 1x1 family guard matrix, and 0 Pr_code fail lemmas in hybrids.v vs >=1 in public.v and lib/guard/kots.v (verify_output.txt)."
    pin_index: 0
    result: "supports"
    limitations: "Deterministic static AST/regex verification over the pinned .v files; no Rocq compilation required to observe absent lemma declarations."
finder_confidence: 0.98
prior_art: "Checked merged findings, graveyard records, open PRs, and MCP duplicate_check (duplicate: false, max similarity 0.227 against TASK-038512). FND-053334 and FND-164141 established accepted low-severity precedent for omitted SSProve guard lemmas on other modules; GRV-028096 examined wots/hop/ud.v without reporting the missing HGw COMMIT guard lemmas or the absence of Pr_code fail lemmas in wots/guard/hybrids.v."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/wots/guard/hybrids.v"
    blob: "f321f2d12d4f8d30dfdd6e61fe09bf7663581cf3"
    lines: "1-274"
    symbol: "wots.guard.hybrids"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/wots/guard/hybrids.v#L1-L274"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/wots/hop/ud.v"
    blob: "487c22a3981b13addc74747f2767709c0dc7a477"
    lines: "125-160"
    symbol: "HGw (UD hybrid game COMMIT and KFORGE oracles)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/wots/hop/ud.v#L125-L160"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/wots/guard/public.v"
    blob: "0007a49e2a9b0e7d97a2ce9ee103ebe6c2c6114f"
    lines: "1-47"
    symbol: "wots.guard.public (control with Pr_code fail)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/wots/guard/public.v#L1-L47"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/lib/guard/kots.v"
    blob: "3ed1585f77bddb64f9a3ba88e00718162416b3ee"
    lines: "1-63"
    symbol: "lib.guard.kots (control with Pr_code fail)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/lib/guard/kots.v#L1-L63"
links:
  - type: "about"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "PIN-R4-libshrincs-full"
  - type: "cites"
    target: "FND-164141"
    note: "Accepted low precedent for omitted SSProve guard lemmas."
  - type: "cites"
    target: "FND-053334"
    note: "Accepted low precedent for SSProve proof-audit guard omissions."
  - type: "cites"
    target: "GRV-028096"
    note: "Prior record touching wots/hop/ud.v."
follow_ups: []
---

## What the text says

The formal proof audit uses guard modules to pin every intermediate WOTS hybrid game's commit and forgery restrictions, checking both zero advantage under restricted oracles and explicit abort behavior when a game's commit phase is called out of order or past its budget.

## The issue

In `wots/guard/hybrids.v`, six of the seven hybrid game families prove three advantage guard lemmas each, but the UD hybrid game (`HGw`) proves only one forgery-without-setup lemma and omits both commit guards despite enforcing two active `#assert` gates in `COMMIT`. Moreover, the entire file proves zero explicit `Pr_code fail` abort lemmas, unlike its sibling WOTS and KOTS guard files.

## Does it matter

Yes, at low severity. Without commit guards on `HGw` and without `Pr_code fail` abort lemmas across the seven hybrid families, regressions that silently weaken or remove commit assertions in intermediate WOTS hybrid games can slip past the guard suite undetected.

## What would fix it

Add the missing commit guard lemmas for `HGw` (`ud_hybrid_commit_no_setup` and `ud_hybrid_commit_over_budget`) and add explicit `Pr_code fail` abort lemmas across the hybrid games matching `wots/guard/public.v` and `lib/guard/kots.v`.

## Words I introduce

- **UD hybrid game (`HGw`)**: the intermediate WOTS+C game that replaces per-chain prefixes with uniform random roots up to index `s`.
- **Explicit abort lemma (`Pr_code fail`)**: a lemma asserting that an illegal oracle call transitions directly into the SSProve `fail` abort distribution rather than merely yielding zero distinguishing advantage.

## Technical details

### 1. Asymmetric guard matrix across the 7 WOTS hybrid families (`wots/guard/hybrids.v`, blob `f321f2d1`)

`wots/guard/hybrids.v` contains 19 lemmas covering 7 hybrid families:
- `sampledkey` (3): `sampledkey_commit_no_setup`, `sampledkey_commit_over_budget`, `sampledkey_forge_no_setup`
- `uniformchains` (3): `uniformchains_commit_no_setup`, `uniformchains_commit_over_budget`, `uniformchains_forge_no_setup`
- `keyed` (3): `keyed_commit_no_setup`, `keyed_commit_over_budget`, `keyed_forge_no_setup`
- `grind` (3): `grind_commit_no_setup`, `grind_commit_over_budget`, `grind_forge_no_setup`
- `compress` (3): `compress_commit_no_setup`, `compress_commit_over_budget`, `compress_forge_no_setup`
- `chain` (3): `chain_commit_no_setup`, `chain_commit_over_budget`, `chain_forge_no_setup`
- **`ud_hybrid` (1 — outlier):** `ud_hybrid_forge_no_setup` ONLY — omitting both `COMMIT` guards.

Yet `HGw` in `proof/internal/ssprove/wots/hop/ud.v` (`L135-156`, blob `487c22a3`) enforces two active `#assert` gates inside `[ COMMIT ]`:
```coq
pko ← get ud_hybrid_pk_loc ;;
#assert ~~ (isSome pko) ;;
pp ← (wcp_dPP P) ;;
#assert (isSome ((find_counter P) pp m)) ;;
```
Because `HGw`'s `COMMIT` oracle is bit-independent, proving `AdvOf` on `COMMIT`-only adversaries is trivial, yet both `COMMIT` guard lemmas are absent for `ud_hybrid`.

### 2. Zero `Pr_code fail` abort lemmas across `wots/guard/hybrids.v`

All 19 lemmas in `wots/guard/hybrids.v` are `AdvOf` (zero-advantage) statements (`AdvOf = 19`, `Pr_code fail = 0`). Because `AdvOf` vanishes whenever the `b = true` and `b = false` sides behave identically — even if an `#assert` gate were weakened or removed symmetrically on both sides — `AdvOf` alone does not pin actual protocol aborts. By contrast, both `proof/internal/ssprove/wots/guard/public.v` (`wots_c_kots_vc_commit_phase_abort`) and `proof/internal/ssprove/lib/guard/kots.v` (`kots_vc_commit_phase_abort`) explicitly pair their `AdvOf` lemmas with `Pr_code fail` lemmas.

### Verification

Run `python3 findings/FND-165462/evidence/verify_wots_hybrids_guards.py /path/to/libshrincs` at commit `8d3798fe60f03e12ad71669e55e1e993d7737029` (verbatim output in `evidence/verify_output.txt`). All four blob hashes and all assertions pass deterministically.

### Analysis sequence disclosure (Protocol 5.3)

The `SHRINCS/libshrincs` commit `8d3798fe60f03e12ad71669e55e1e993d7737029` (`PIN-R4-libshrincs-full`) WOTS guard modules were audited during directed `IMP-libshrincs-full` research prior to claiming `TASK-940399` (`LSE-188197`, which targets `IMP-libshrincs-full`); after claiming `LSE-188197`, the verification script was executed cleanly against the pinned checkout and checked against `shrincs.review` main before filing.
