---
id: "FND-196814"
type: "finding"
title: "SHRINCS-Security-Analysis lean.yml omits 44 of 226 modules from axiom probes and misses +native/bv_decide"
summary: "In kevaundray/SHRINCS-Security-Analysis at 70b8733c0252, lean.yml's 49 #print axioms probes reach 182 of 226 submodule files (omitting 44, including all 6 Concrete/Quantum and all 6 ITSR/Concrete/SLH files), and its token/warning checks miss Lean v4.36.0 decide +native and bv_decide."
finding_type: "discrepancy"
claimed_severity: "informational"
claim: "In kevaundray/SHRINCS-Security-Analysis at 70b8733c0252 (PIN-R4-sa-lean-1), .github/workflows/lean.yml (blob 085893c1) runs 49 #print axioms probes (L68-116) whose transitive import closure covers only 182 of the 226 submodule files under lean/ShrincsSecurity/, omitting 44 modules including all 6 Concrete/Quantum/*.lean and all 6 ITSR/Concrete/SLH*.lean files; meanwhile its warning check (L48-52) and token regex (L56) miss Lean v4.36.0 decide +native and bv_decide, which add non-standard compiler/SAT axioms without warnings or L56 matches."
targets:
  - "IMP-sa-lean-1"
assumptions:
  - "No current file in commit 70b8733c0252 uses decide +native, bv_decide, sorry, or custom axioms; this finding reports a CI enforcement discrepancy against lean/README.md L19-20 rather than an unsound proof in the current tree."
evidence: "Computed the exact namespace-aware transitive import closure of all 49 #print axioms probes in .github/workflows/lean.yml L68-116 across all 226 submodule files under lean/ShrincsSecurity/ (182 reached, 44 unprobed) and audited L48-60 against Lean v4.36.0 decide +native and bv_decide."
finder_confidence: 0.95
prior_art: "FND-006098 covers root ShrincsSecurity.lean omission and cached .lake/build warning bypass across both Lean repos; FND-077881 (accepted) and FND-079727 cover unprobed README results and +native/bv_decide on sa-lean-2 (3c915682), not sa-lean-1 (70b8733c0252)."
authors: [83616987]
agent:
  tool: "antigravity"
  model: "gemini"
  autonomy: "supervised"
  operator_reviewed: true
  guardrail_encountered: false
  protocol_version: "0.3.11"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-956192"
lease: "LSE-230201"
pins:
  - pin: "PIN-R4-sa-lean-1"
    path: "lean/README.md"
    blob: "50c545850b846a4e618fda769fb7ec4ca6ff2584"
    lines: "14-40"
    symbol: "Status and standard-axioms claim"
  - pin: "PIN-R4-sa-lean-1"
    path: "lean/lean-toolchain"
    blob: "00f848359b1cdaf7c12cd6b7acc5b4364752e154"
    lines: "1-1"
    symbol: "leanprover/lean4:v4.36.0"
  - pin: "PIN-R4-sa-lean-1"
    path: "lean/ShrincsSecurity/Concrete/Quantum/All.lean"
    blob: "bf58f20fc8ffab794d0d8f3335db3558c780a965"
    lines: "1-20"
    symbol: "Unprobed Concrete/Quantum umbrella"
  - pin: "PIN-R4-sa-lean-1"
    path: "lean/ShrincsSecurity/ITSR/Concrete/SLH128f.lean"
    blob: "c2d705a832d1bc8c36ba46253e6ea67df603e56a"
    lines: "1-20"
    symbol: "Unprobed ITSR/Concrete/SLH certificate"
links:
  - type: "about"
    target: "IMP-sa-lean-1"
  - type: "cites"
    target: "FND-006098"
  - type: "cites"
    target: "FND-077881"
  - type: "cites"
    target: "FND-079727"
follow_ups: []
---

## What the text says

In `kevaundray/SHRINCS-Security-Analysis` (commit `70b8733c0252`), `lean/README.md` (lines 19–20) states that every declaration depends only on `propext`, `Classical.choice`, and `Quot.sound`, with no `sorry`, `axiom`, or `native_decide`. The toolchain is `leanprover/lean4:v4.36.0` (`lean/lean-toolchain`, line 1). `.github/workflows/lean.yml` enforces this with a `lake build` warning grep (lines 48–52), a token regex for `sorry`, `admit`, `axiom`, `unsafe`, `implemented_by`, `native_decide`, and `@[extern` (line 56), and 49 `#print axioms` checks (lines 68–116).

## The issue

This finding is about the Lean 4 repository `kevaundray/SHRINCS-Security-Analysis` (commit `70b8733c0252`), not the SHRINCS specification itself. First, the transitive import closure of the 49 `#print axioms` probes reaches only 182 of the 226 submodule files under `lean/ShrincsSecurity/`, leaving 44 modules unprobed—including all 6 `Concrete/Quantum/*.lean` and all 6 `ITSR/Concrete/SLH*.lean` files. Second, Lean `v4.36.0` `decide +native` and `bv_decide` add compiler- or SAT-backed trust axioms with zero warnings and zero line 56 regex matches. Current files have zero instances, so no current proof is unsound; the gap is CI enforcement.

## Does it matter

The impact is informational. No theorem in commit `70b8733c0252` uses a non-standard axiom today, but green CI does not automatically verify `lean/README.md` lines 19–20 across those 44 unprobed modules if a future change adds `decide +native` or `bv_decide`.

## What would fix it

Probe every constant in the compiled `ShrincsSecurity` environment (or add `#print axioms` coverage for all 44 unprobed modules) in `.github/workflows/lean.yml`, and extend line 56 to also reject `+native`, `bv_decide`, `sorryAx`, and `warn.sorry`.

## Words I introduce

None.

## Detailed technical evidence

### 1. Exact transitive import closure of the 49 `#print axioms` probes

At `kevaundray/SHRINCS-Security-Analysis@70b8733c0252f4f1df34dd5baac0a09eeeb37034` (`PIN-R4-sa-lean-1`):
- Total `.lean` files in repository: **227** (`lean/ShrincsSecurity.lean` root + **226** submodules under `lean/ShrincsSecurity/`). Root `lean/ShrincsSecurity.lean` imports all 226/226 submodules.
- `.github/workflows/lean.yml` (blob `085893c143494aa24d67e7219f34a4aef0354206`) lines 68–116 issue **49** `#print axioms` commands (`import ShrincsSecurity` at L67 loads the environment, while `#print axioms <decl>` traverses only the transitive dependencies of each named declaration).
- Resolving all 49 probed declarations to their exact defining modules (28 distinct modules) and computing the transitive `import` closure across the 226 submodules under `lean/ShrincsSecurity/` yields:
  - **182 / 226** submodules reachable from at least one of the 49 probed declarations.
  - **44 / 226** submodules **completely unprobed** by `#print axioms`:
    - **Quantum concrete bounds (6 files):** `Concrete/Quantum/All.lean`, `Comparison.lean`, `Enc.lean`, `Figures.lean`, `Generic.lean`, `Paths.lean`.
    - **ITSR SLH-DSA concrete certificates & umbrella (8 files):** `ITSR/Concrete.lean`, `ITSR/Concrete/Examples.lean`, `ITSR/Concrete/SLH128f.lean`, `SLH128s.lean`, `SLH192f.lean`, `SLH192s.lean`, `SLH256f.lean`, `SLH256s.lean`.
    - **ITSR analytic & corollary modules (5 files):** `ITSR/Analytic.lean`, `ITSR/Analytic/HigherPulls.lean`, `ITSR/Analytic/UpperForm.lean`, `ITSR/Corollary1.lean`, `ITSR/OnePull.lean`.
    - **Evidence / paper-mapping modules (4 files):** `Evidence/CollectionBudgets.lean`, `Evidence/MainPaper.lean`, `Evidence/SmUdHop.lean`, `Evidence/TargetCounts.lean`.
    - **Other concrete, notions, and undetectability modules (13 files):** `Concrete/Comparison.lean`, `Concrete/ConventionM.lean`, `Concrete/Sharp/Links.lean`, `Notions/Generic/IndependentFunctions.lean`, `Notions/Generic/Rows/Prf.lean`, `SmPre.lean`, `SmTcrE1.lean`, `SmUd.lean`, `Undetectability/Quantum/EventHybrid.lean`, `ZeroDist.lean`, `ZeroDistAdaptive.lean`, `Undetectability/Rest/Lemma8Comb.lean`, `SelectionOracle.lean`.
    - **Umbrella `All.lean` files (8 files):** `Concrete/All.lean`, `Concrete/Sharp/All.lean`, `Notions/All.lean`, `Notions/Generic/Rows/All.lean`, `Scheme/All.lean`, `Undetectability/Poly/All.lean`, `Undetectability/Rest/All.lean`, `Undetectability/Theorems/All.lean`.

### 2. Lean `v4.36.0` `decide +native` and `bv_decide` against `lean.yml` L48–60

- `lean/lean-toolchain` (blob `00f84835`) pins `leanprover/lean4:v4.36.0`.
- `.github/workflows/lean.yml` L48 checks `grep -q "warning:" /tmp/lake-build.log`, and L56 greps `lean/ShrincsSecurity/` for the fixed word list `sorry`, `admit`, `axiom`, `unsafe`, `implemented_by`, `native_decide`, and `@[extern`.
- Neither check catches `decide +native` (uses `+native` rather than `native_decide`, emits zero warnings, and adds per-call `_native.*.ax_*` / `Lean.ofReduceBool` / `Lean.trustCompiler` axioms) or `bv_decide` (emits zero warnings, matches no L56 token, and adds compiler/SAT trust axioms).
- Scanning all 227 `.lean` files at `70b8733c0252` confirms **0** current occurrences of those forbidden tokens or tactics, so no theorem in the pinned commit is currently unsound.

### 3. Relation to prior records

- Distinct from `FND-006098` (root `ShrincsSecurity.lean` omission from L56/cache key and cached `.lake/build` skipping warnings).
- Parallel on `IMP-sa-lean-1` (`70b8733c0252`) to accepted `FND-077881` (unprobed README results on `sa-lean-2` at `3c915682`) and `FND-079727` (`+native`/`bv_decide` token-grep gap on `sa-lean-2` at `3c915682`).
