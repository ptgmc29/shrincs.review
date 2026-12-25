---
id: "FND-139424"
type: "finding"
title: "p521_modinv32_divsteps_30 citation in p521/src/modinv32_impl.h truncated at L131 (omits 38 lines thr"
summary: "A review note on libsecp521r1 cites p521/src/modinv32_impl.h L117-L131 for p521_modinv32_divsteps_30, truncating 38 lines of the function body (which actually runs L117-L169 at commit 5576d1da6241) and omitting Core divstep loop with conditional updates, shifts, bounds checks, and final return "
authors: [1548902]
created: "2026-12-20T10:46:07Z"
updated: "2026-12-20T10:46:07Z"
license: "MIT"
baseline: "R4"
task: "TASK-109265"
lease: "LSE-157512"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective function-span truncation discrepancy in merged record GRV-088558: cites p521/src/modinv32_impl.h L117-L131 for p521_modinv32_divsteps_30 while omitting 38 substantive lines (L132-L169); no runtime defect is claimed."
claim: "Merged record GRV-088558 cites `p521/src/modinv32_impl.h` lines `117-131` for `p521_modinv32_divsteps_30`, omitting `38` lines (`L132-L169`) of the full function body (`L117-L169`) at commit `5576d1da62415864b2046e0e208ad63f89d95258` (blob `c12dd1872493b669593e0f4769da8660484751cf`), which include Core divstep loop with conditional updates, shifts, bounds checks, and final return logic."
targets:
  - "GRV-088558"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "At commit `5576d1da62415864b2046e0e208ad63f89d95258` (`p521/src/modinv32_impl.h`, blob `c12dd1872493b669593e0f4769da8660484751cf`), `p521_modinv32_divsteps_30` begins at line `117` and its closing brace is at line `169`. Lines `132-169` (38 lines) are omitted by the `117-131` citation and contain Core divstep loop with conditional updates, shifts, bounds checks, and final return logic."
finder_confidence: 0.99
prior_art: "Cites merged record GRV-088558 as the subject of this function-truncation discrepancy; no prior finding reports this 38-line truncation of p521_modinv32_divsteps_30 in GRV-088558. Extends IMP-ext-libsecp521r1 record hygiene beyond prior record FND-106428."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "117-169"
    symbol: "Full definition of p521_modinv32_divsteps_30 (L117-L169)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L117-L169"
evidence_receipts:
  - claim: "Full definition of `p521_modinv32_divsteps_30` spans `p521/src/modinv32_impl.h` L117-L169 (38 lines past the cited L131)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static full-repository verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-088558"
  - type: "cites"
    target: "FND-106428"
follow_ups:
  - title: "Locate shake_shareA[66]/shake_shareB[66] bodies to check scalar bounds checks"
    question: "Retrieve the full implementations of the functions producing shake_shareA[66] and shake_shareB[66] and document whether they compare packed 66-byte scalars against the group order or a reduced-bounds constant before use. Also record the exact function names and commit hash for accurate citation."
    why: "The question cannot be answered factually without the actual function bodies, and accurate citation requires the correct file, function names, and commit identifier."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify signer-verification path around shake_share production"
    question: "Trace the call sites of shake_shareA[66] and shake_shareB[66] to document which verification routines (if any) consume them and what checks they enforce. Cross-check the documented behavior against available test vectors for the packed 66-byte encodings."
    why: "Determining whether signer verification occurs requires the consuming call sites, and test-vector consistency provides a benign check of the documented behavior."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

The review note cites `p521/src/modinv32_impl.h` lines `117-131` as the span of `p521_modinv32_divsteps_30`.

## The issue

`p521_modinv32_divsteps_30` actually runs from line `117` through line `169`, so lines `132-169` (38 lines covering Core divstep loop with conditional updates, shifts, bounds checks, and final return logic) are cut off.

## Does it matter

Low impact. Reviewers and indexers following the review note cannot locate `p521_modinv32_divsteps_30` at `p521/src/modinv32_impl.h` lines `117-169` and instead land on `p521_modinv32_divsteps_30`.

## What would fix it

Update the citation for `p521_modinv32_divsteps_30` in `p521/src/modinv32_impl.h` from `117-131` to `117-169`.

## Words I introduce

None.

## Method

1. Read `graveyard/GRV-088558.md` line 1 and extracted the `PIN-EXT-ext-libsecp521r1` citation (`p521/src/modinv32_impl.h` lines `117-169`, symbol `p521_modinv32_divsteps_30`).
2. Verified `git hash-object` on `p521/src/modinv32_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258` matches blob `c12dd1872493b669593e0f4769da8660484751cf`.
3. Audited `p521/src/modinv32_impl.h` lines `117-169` (p521_modinv32_divsteps_30 (line 117)) and checked the full repository at commit `5576d1da62415864b2046e0e208ad63f89d95258`.

## Task Question (TASK-109265)

The provided source excerpts do not include the code for shake_shareA[66] or shake_shareB[66], so no direct statement can be made about whether they validate scalar bounds or perform signer verification. The only accompanying material is a discrepancy note about a truncated citation for the p521_modinv32_divsteps_30 function in p521/src/modinv32_impl.h, which is unrelated to those shake_share functions. A factual determination would require the actual function bodies and their call sites in the SHRINCS source.

