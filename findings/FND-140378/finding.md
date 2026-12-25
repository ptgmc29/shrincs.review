---
id: "FND-140378"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin places P521_FE_STORAGE_CONST at precompute_ecmult_gen.c:57-69 instead of L30"
summary: "Record GRV-078389 pins P521_FE_STORAGE_CONST at p521/src/precompute_ecmult_gen.c:57-69 under PIN-EXT-ext-libsecp521r1 (5576d1da), but P521_FE_STORAGE_CONST is absent from lines 57-69 (closest occurrence is 27 lines away)."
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
task: "TASK-100480"
lease: "LSE-159382"
targets:
  - "IMP-ext-libsecp521r1"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line span misses the named symbol by 27 lines without affecting elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-078389 pins symbol P521_FE_STORAGE_CONST at p521/src/precompute_ecmult_gen.c:57-69 (blob a1c13793a1f83750c325f8109134efbcaf041838) under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas P521_FE_STORAGE_CONST does not occur anywhere in lines 57-69; the closest occurrence in p521/src/precompute_ecmult_gen.c is 27 lines away (first occurrence at line 30: fprintf(fp, 'P521_FE_STORAGE_CONST(');)."
assumptions:
  - "Static source-line verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-078389.md."
evidence: "In upstream/main graveyard/GRV-078389.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/precompute_ecmult_gen.c lines 57-69 for symbol P521_FE_STORAGE_CONST. Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/precompute_ecmult_gen.c (blob a1c13793a1f83750c325f8109134efbcaf041838) confirms zero occurrences of P521_FE_STORAGE_CONST in lines 57-69; the nearest occurrence is 27 lines away (first at line 30)."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-136363, FND-136409; no prior finding documents the mis-pointed P521_FE_STORAGE_CONST line span in GRV-078389."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precompute_ecmult_gen.c"
    blob: "a1c13793a1f83750c325f8109134efbcaf041838"
    lines: "30-35"
    symbol: "P521_FE_STORAGE_CONST"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precompute_ecmult_gen.c#L30-L35"
evidence_receipts:
  - claim: "p521/src/precompute_ecmult_gen.c at commit 5576d1da62415864b2046e0e208ad63f89d95258 has no occurrence of P521_FE_STORAGE_CONST in lines 57-69; the nearest occurrence is 27 lines away (first at line 30)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-span and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-078389"
follow_ups:
  - title: "Retarget GRV-078389 P521_FE_STORAGE_CONST pin in p521/src/precompute_ecmult_gen.c from 57-69 to L30"
    question: "Should GRV-078389 update its p521/src/precompute_ecmult_gen.c pin for P521_FE_STORAGE_CONST from lines 57-69 to line 30 at commit 5576d1da?"
    why: "Symbol P521_FE_STORAGE_CONST does not appear in lines 57-69 of p521/src/precompute_ecmult_gen.c (nearest occurrence is 27 lines away)."
    targets: ["IMP-ext-libsecp521r1"]
  - title: "Audit TASK-100480 sibling precompute_ecmult_gen.c pins for shifted P521_FE_STORAGE_CONST line spans"
    question: "Do other records associated with TASK-100480 cite shifted line spans for P521_FE_STORAGE_CONST in p521/src/precompute_ecmult_gen.c?"
    why: "Verifying TASK-100480 sibling precompute_ecmult_gen.c citations prevents recurring mis-pointed symbol spans."
    targets: ["IMP-ext-libsecp521r1"]
---

## What the text says

A previously merged graveyard record pins a named symbol in the elliptic-curve C library to lines 57 through 69.

## The issue

At the pinned repository commit, that symbol does not appear anywhere in lines 57 through 69. The closest occurrence of the symbol in the file is 27 lines away (with its first occurrence at line 30).

## Does it matter

Mis-pointed line spans and permalinks break automated excerpt verification and mislead reviewers inspecting the cited code region, though they do not alter elliptic-curve arithmetic or library behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range covers line 30 where the symbol actually appears at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-078389.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/precompute_ecmult_gen.c` (blob `a1c13793a1f83750c325f8109134efbcaf041838`)
- **Pinned symbol**: `P521_FE_STORAGE_CONST`
- **Cited span**: `57-69` (0 occurrences of `P521_FE_STORAGE_CONST`)
- **Nearest occurrence distance**: `27` lines (first occurrence at line `30`)
