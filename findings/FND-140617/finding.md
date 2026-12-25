---
id: "FND-140617"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 audit record cites nonexistent symbol p521_deg_p3"
summary: "Record GRV-088146 cites symbol p521_deg_p3 under PIN-EXT-ext-libsecp521r1 (5576d1da), but p521_deg_p3 does not exist anywhere in the repository or preprocessed C identifiers."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-100328"
lease: "LSE-159622"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged audit record: the record cites a nonexistent identifier without affecting library code or runtime behavior."
claim: "Record GRV-088146 (graveyard/GRV-088146.md) cites identifier p521_deg_p3 as part of rbitcoin-org/libsecp521r1 under PIN-EXT-ext-libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas git grep -w p521_deg_p3 and full preprocessed identifier inspection across commit 5576d1da62415864b2046e0e208ad63f89d95258 return zero matches."
assumptions:
  - "Static whole-word grep and preprocessed identifier verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-088146.md."
evidence: "In upstream/main graveyard/GRV-088146.md, the record explicitly cites `p521_deg_p3` in reference to PIN-EXT-ext-libsecp521r1. Running git grep -nw p521_deg_p3 on commit 5576d1da62415864b2046e0e208ad63f89d95258 (including p521/src/tests.c, blob d6e5dcc2728174aebed50d5a26c335980b8f4d4a) returns zero matches, and token-paste macro checks return zero matches."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-136363, FND-136409; no prior finding documents the nonexistent p521_deg_p3 citation in GRV-088146."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "1-50"
    symbol: "tests.c (no p521_deg_p3 definition)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L1-L50"
evidence_receipts:
  - claim: "Identifier p521_deg_p3 cited by GRV-088146 has zero occurrences across rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static source and preprocessor token verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-088146"
follow_ups:
  - title: "Replace nonexistent p521_deg_p3 citation in GRV-088146 (tests.c)"
    question: "Should GRV-088146 correct its reference to p521_deg_p3 to the actual API or symbol name in p521/src/tests.c at commit 5576d1da?"
    why: "Identifier p521_deg_p3 does not exist anywhere in the pinned repository snapshot, breaking symbol traceability."
    targets: ["IMP-ext-libsecp521r1"]
  - title: "Audit TASK-100328 sibling records for unverified tests.c symbol names"
    question: "Do sibling records linked to TASK-100328 cite nonexistent symbol names alongside p521/src/tests.c?"
    why: "Checking TASK-100328 sibling records prevents fabricated API identifiers from propagating."
    targets: ["IMP-ext-libsecp521r1"]
---

## What the text says

A previously merged audit record refers to a specific function or symbol name in the elliptic-curve C library as if it were defined in the pinned repository snapshot.

## The issue

At the pinned repository commit, that identifier does not exist anywhere in the source tree, headers, tests, or preprocessor-expanded tokens.

## Does it matter

Citing a nonexistent symbol breaks automated symbol verification and misleads reviewers trying to locate the referenced routine, though it does not affect library execution.

## What would fix it

Update the record to name the actual function or symbol defined in the pinned repository commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-088146.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Nonexistent symbol**: `p521_deg_p3` (0 matches in `git grep -nw` and preprocessed C tokens)
- **Reference file**: `p521/src/tests.c` (blob `d6e5dcc2728174aebed50d5a26c335980b8f4d4a`)
