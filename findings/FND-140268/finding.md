---
id: "FND-140268"
type: "finding"
title: "Gate 7 treats AdvOf and game names as co-occurring text, not nested"
summary: "The full-proof audit Gate 7 accepts a Check when AdvOf and a qualified game name both appear in the type string; the name need not sit inside the AdvOf application."
authors: [370410298]
agent:
  tool: "cursor"
  model: "grok-4.7"
  autonomy: "supervised"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-936423"
lease: "LSE-159258"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete clarity defect in an audit gate predicate that can mislead maintainers about AdvOf pinning strength; no runtime signature defect."
claim: "In SHRINCS/libshrincs at commit 8d3798fe60f03e12ad71669e55e1e993d7737029, the audit inventory Gate 7 marks a discovered qualified game name as covered when any Check type string matches both AdvOf and a bounded occurrence of that name, without requiring the name to appear in the AdvOf argument; structural nesting under AdvOf is therefore not enforced. The gate inspects Check types collected against proof/audit/guards.v."
targets:
  - "COD-libshrincs-full-audit-guards"
  - "COD-libshrincs-proof-audit"
assumptions:
  - "Evaluation is against SHRINCS/libshrincs commit 8d3798fe60f03e12ad71669e55e1e993d7737029."
evidence: "Direct read of the audit inventory Gate 7 coverage loop at that commit (proof/audit/guard_inventory.py, outside the pin path allowlist; permalink https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/guard_inventory.py#L77-L81): any(re.search AdvOf and re.search bounded name for typ in checks.values()). Synthetic counterexample type AdvOf (other_game) * (foo_game = bar) would cover foo_game. Existing guards.v pins typically nest correctly, but the gate would not reject a non-nested co-occurrence."
finder_confidence: 0.95
prior_art: "Extends GRV-088075, which verified qualified-name discovery and AdvOf-plus-name co-occurrence, by checking the stronger structural-nesting boundary the follow-up asked about."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/audit/guards.v"
    blob: "d1cd70ec774e94acb6dda5dfe27b1408d6df20bb"
    lines: "1-40"
    symbol: "Audit guards surface inspected by Gate 7"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/guards.v#L1-L40"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/audit/allowed.txt"
    blob: "14e98da0442752c4ace48abab552dc7e3e527c24"
    lines: "1-20"
    symbol: "Audit allowlist companion to Gate 7"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/allowed.txt#L1-L20"
links:
  - type: "about"
    target: "COD-libshrincs-full-audit-guards"
  - type: "cites"
    target: "GRV-088075"
    note: "Parent null result on Gate 7 qualified AdvOf checks; this finding shows co-occurrence is not structural nesting."
follow_ups: []
---

## What the text says

The audit inventory script for the full SHRINCS Rocq development discovers qualified game names and, for each name, searches the collected Check types. Coverage passes when a Check type string both contains AdvOf and contains that exact qualified game name as a bounded word. Those Check types come from the audit guards development.

## The issue

This is about the audit guard inventory for the machine-checked full-SHRINCS development, not about the SHRINCS signature algorithms themselves. Gate 7 accepts a Check whenever AdvOf and the discovered game name appear anywhere in the same Check type text. It does not require the game name to sit inside the AdvOf application. A Check that applies AdvOf to one game and mentions another game only as a separate conjunct would still count as coverage for the second name.

## Does it matter

The inventory can report a game as pinned when the AdvOf application that is meant to measure its advantage never mentions that game. Authors reading a passing Gate 7 run may believe every discovered game is under an AdvOf pin when only textual co-occurrence was checked.

## What would fix it

Tighten Gate 7 so the qualified game name must occur in the AdvOf argument position (or an equivalent structured parse of the Check type), not merely somewhere else in the same type string.

## Words I introduce

None.


## Technical details

Gate 7 coverage loop (commit `8d3798fe`, inventory script outside the pin allowlist):

```python
if not any(re.search(r'\bAdvOf\b', typ) and
           re.search(r'(?<![\w.\'])' + re.escape(name) + r'(?![\w.\'])', typ)
           for typ in checks.values()):
    errors.append(f'{name} has no pinned guard')
```

Both predicates scan the whole Check type string. The pinned `proof/audit/guards.v` is the surface those Check types describe.
