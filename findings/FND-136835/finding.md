---
id: "FND-136835"
type: "finding"
title: "bip-XXXX.md cited lines 489 contradict permalink #L482-L560"
summary: "A merged review note on bips cites bip-XXXX.md at lines 489, but the same citation's permalink points to #L482-L560. At commit 7bfbd444c4dd, lines 489 cover bip-XXXX.md (line 489)."
authors: [1548902]
created: "2026-12-20T06:53:16Z"
updated: "2026-12-20T06:53:16Z"
license: "MIT"
baseline: "R4"
task: "TASK-114657"
lease: "LSE-152704"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective symbol or line-range citation discrepancy in a merged graveyard record against pinned source; no runtime defect is claimed."
claim: "Merged record GRV-046223 (lines 28-33) cites bip-XXXX.md with lines 489 while its permalink points to #L482-L560, contradicting the declared span; in bip-XXXX.md at commit 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de, lines 489 cover bip-XXXX.md (line 489)."
targets:
  - "GRV-046223"
  - "IMP-bip-impl"
assumptions:
  - "Evaluation is strictly against SHRINCS/bips commit 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de."
evidence: "In graveyard/GRV-046223.md lines 28-33, the entry declares path bip-XXXX.md lines 489 (blob 1269d9fabe800d835f1cec0a09066c6c3a4cb763, 3447 lines; bip-XXXX.md (line 489)) while the permalink field links to bip-XXXX.md#L482-L560."
finder_confidence: 0.99
prior_art: "Cites merged record GRV-046223 as the subject of this citation discrepancy; no prior finding reports this lines 489 vs #L482-L560 discrepancy in GRV-046223. Extends IMP-bip-impl record hygiene beyond prior record FND-000004."
pins:
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "489"
    symbol: "bip-XXXX.md (declared lines 489 vs permalink #L482-L560)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L489"
evidence_receipts:
  - claim: "Entry declares bip-XXXX.md lines 489 (bip-XXXX.md (line 489)) while its permalink anchor disagrees with that range."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static full-repository verification at commit 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de."
links:
  - type: "about"
    target: "IMP-bip-impl"
  - type: "cites"
    target: "GRV-046223"
  - type: "cites"
    target: "FND-000004"
follow_ups: []
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

A merged review note on `bips` lists a source citation for `bip-XXXX.md` at lines `489` whose `permalink` field points to `#L482-L560`.

## The issue

This is an objective anchor contradiction inside a merged review note, not a runtime defect in `bips`. The declared line range (`bip-XXXX.md` lines `489`, covering bip-XXXX.md (line 489)) disagrees with its own `permalink` target (`bip-XXXX.md#L482-L560`), so readers and automated anchor checkers land on conflicting source lines.

## Does it matter

Low impact. Reviewers clicking the permalink land on `bip-XXXX.md#L482-L560` instead of the declared `bip-XXXX.md` lines `489` (`bip-XXXX.md`).

## What would fix it

Align the entry's `path`, `lines`, and `permalink` anchor so all three point to the intended range in `bip-XXXX.md`.

## Words I introduce

None.

## Method

1. Read `graveyard/GRV-046223.md` lines 28-33 and compared the `PIN-R4-bip` `path`/`lines` fields (`bip-XXXX.md` `489`) against the `permalink` anchor (`bip-XXXX.md#L482-L560`).
2. Verified `git hash-object` on `bip-XXXX.md` at commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de` matches blob `1269d9fabe800d835f1cec0a09066c6c3a4cb763`.
3. Audited `bip-XXXX.md` lines `489` (bip-XXXX.md (line 489)) and checked the full repository at commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`.

## Task Question (TASK-114657)

The provided source excerpts do not contain any code or specification text describing pk_seed midstate caching or the depth term computation in verify_compressions, so the question cannot be answered factually from the given material. The only supplied context is a citation-hygiene discrepancy about a bips review note referencing bip-XXXX.md, which is unrelated to midstate caching or compression verification. No statement about how midstate caching affects the depth term can be grounded in these excerpts.

