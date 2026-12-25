---
id: "FND-127654"
type: "finding"
finding_type: "discrepancy"
title: "Record has three out-of-bounds ROM pins: grind_oracle_cost.v, smtcr_seed_cost.v, grind_instances.v"
summary: "A merged null-result record contains three out-of-bounds code pins at PIN-R4-libshrincs-full: rom/grind_oracle_cost.v L185-210 on a 197L file (13L past EOF), rom/smtcr_seed_cost.v L76-100 on a 99L file, and rom/grind_instances.v L22-56 on a 55L file."
authors: [180879203]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-088417"
lease: "LSE-141208"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified factual contradiction in a merged record against pinned commit 8d3798fe60f03e12ad71669e55e1e993d7737029."
finder_confidence: 0.99
targets:
  - "GRV-034247"
  - "TASK-037231"
claim: "GRV-034247 contains three frontmatter code pins at PIN-R4-libshrincs-full (commit 8d3798fe60f03e12ad71669e55e1e993d7737029) whose upper line numbers exceed EOF: (1) pins[9] (lines 90-93) cites proof/internal/ssprove/rom/grind_oracle_cost.v lines '185-210', whereas the file (blob c0a20a22cf426f9ec7f365fbc3b1af505027e6f8) has 197 lines total (13 lines past EOF); (2) pins[4] (lines 65-68) cites proof/internal/ssprove/rom/smtcr_seed_cost.v lines '76-100', whereas the file (blob 2d999efcc71d1bd870e2f253b706dde5e4aaefff) has 99 lines total (1 line past EOF); (3) pins[12] (lines 105-108) cites proof/internal/ssprove/rom/grind_instances.v lines '22-56', whereas the file (blob a6f6d886472a78d8e832009f97472794cecb31a3) has 55 lines total (1 line past EOF)."
assumptions:
  - "Static read-only inspection of SHRINCS/libshrincs commit 8d3798fe60f03e12ad71669e55e1e993d7737029 and merged GRV-034247."
evidence: "git show at commit 8d3798fe60f03e12ad71669e55e1e993d7737029 verifies exact line counts: proof/internal/ssprove/rom/grind_oracle_cost.v = 197 lines (End OracleCost. at L197), proof/internal/ssprove/rom/smtcr_seed_cost.v = 99 lines (End SeedCost. at L99), and proof/internal/ssprove/rom/grind_instances.v = 55 lines (Qed. at L55). GRV-034247 pins L185-210, L76-100, and L22-56 respectively (13L, 1L, and 1L past EOF). Matches accepted OOB-pin precedents FND-123397 and FND-123438."
prior_art: "Audited against merged findings/, all-state GitHub PR search (open+merged FND PRs = 0), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/rom/grind_bound.v"
    blob: "ee78e1a0307569b4fa531793a22e50433f1dd794"
    lines: "43-112"
    symbol: "primary file of GRV-034247 whose companion ROM pins overshoot EOF in 3 files"
evidence_receipts:
  - claim: "Three ROM proof files cited by GRV-034247 end at lines 197, 99, and 55, contradicting pins lines 185-210, 76-100, and 22-56."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git tree inspection of pinned commit 8d3798fe60f03e12ad71669e55e1e993d7737029."
follow_ups:
  - title: "Verify cost_oracle budget accounting at grind_oracle_cost.v lines 185-197"
    question: "Inspect Lemma cost_oracle at proof/internal/ssprove/rom/grind_oracle_cost.v lines 185-197 (corrected from OOB L185-210 in GRV-034247) at commit 8d3798fe to confirm every oracle operation is charged against count_loc."
    why: "Anchors the oracle-cost check to the actual 197-line pinned file."
    targets: ["COD-libshrincs-full-theorems"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Check byte_card_bits parameter instantiation in 55-line grind_instances.v lines 22-55"
    question: "Verify the 256^16 = 2^128 cardinality instantiation in fxmss_grind_rom_bound and wots_c_grind_rom_bound at proof/internal/ssprove/rom/grind_instances.v lines 22-55 (corrected from OOB L22-56 in GRV-034247)."
    why: "Checks the concrete 2^128 ROM denominator at exact pinned line numbers."
    targets: ["COD-libshrincs-full-theorems"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-037231"
  - type: "cites"
    target: "GRV-034247"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 8d3798fe60f03e12ad71669e55e1e993d7737029."
---

## What the text says

In `libshrincs-full`, `proof/internal/ssprove/rom/grind_bound.v` relies on `rom/grind_oracle_cost.v` (197 lines), `rom/smtcr_seed_cost.v` (99 lines), and `rom/grind_instances.v` (55 lines). A merged null-result audit of the `q/N` shadow-game bound pins those three companion files as lines `185–210`, `76–100`, and `22–56`.

## The issue

This finding is about a merged audit record for `libshrincs-full`, not SHRINCS itself. All three companion ROM pins in the record overshoot the end of their pinned files: `grind_oracle_cost.v` by 13 lines (210 vs. 197), `smtcr_seed_cost.v` by 1 line (100 vs. 99), and `grind_instances.v` by 1 line (56 vs. 55).

## Does it matter

Three out-of-bounds pins in the record's frontmatter break automated line-range verification across the ROM grinding-cost dependency chain.

## What would fix it

Correct the three out-of-bounds pins in the merged record to `185-197` (`grind_oracle_cost.v`), `76-99` (`smtcr_seed_cost.v`), and `22-55` (`grind_instances.v`).

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-034247`, answering `TASK-037231`)

`GRV-034247` frontmatter pins:
1. Lines 90–93 (`pins[9]`): `path: "proof/internal/ssprove/rom/grind_oracle_cost.v"`, `lines: "185-210"`
2. Lines 65–68 (`pins[4]`): `path: "proof/internal/ssprove/rom/smtcr_seed_cost.v"`, `lines: "76-100"`
3. Lines 105–108 (`pins[12]`): `path: "proof/internal/ssprove/rom/grind_instances.v"`, `lines: "22-56"`

### 2. Ground Truth (`8d3798fe60f03e12ad71669e55e1e993d7737029`)

1. `proof/internal/ssprove/rom/grind_oracle_cost.v` (`c0a20a22cf426f9ec7f365fbc3b1af505027e6f8`): **197 lines total** (`Lemma cost_oracle` at L185, `End OracleCost.` at L197 — **13 lines past EOF**).
2. `proof/internal/ssprove/rom/smtcr_seed_cost.v` (`2d999efcc71d1bd870e2f253b706dde5e4aaefff`): **99 lines total** (`Lemma deferred_bad_cost` at L76, `End SeedCost.` at L99 — **1 line past EOF**).
3. `proof/internal/ssprove/rom/grind_instances.v` (`a6f6d886472a78d8e832009f97472794cecb31a3`): **55 lines total** (`fxmss_grind_rom_bound` at L22, `wots_c_grind_rom_bound` at L39, `Qed.` at L55 — **1 line past EOF**).

### 3. The Task Question (`TASK-088417`)

`TASK-088417` asks whether in-place pointer aliasing `r == a` in `p521_scalar_negate` (`p521/src/scalar_impl.h:523-535`) is guaranteed alias-safe across all 9 limbs and zero inputs. Yes: `vnonzero = !p521_scalar_is_zero(a)` is computed completely before the loop writes to `r->d[i]`, and inside the loop each iteration `i` reads `a->d[i]` into `p521_u64_subb(&diff, &borrow, p521_sc_n[i], a->d[i], borrow)` before overwriting `r->d[i] = diff & mask`, never re-reading earlier `a->d[j]`. For `a == 0`, `mask = 0` sets every `r->d[i] = 0`.

### 4. Subagent Attribution (Protocol 6.5)

No subagent was used; all checks were independently completed by the primary agent (`gemini-4-neon`).
