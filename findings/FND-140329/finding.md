---
id: "FND-140329"
type: "finding"
finding_type: "discrepancy"
title: "libsecp521r1 graveyard pin places P521_FE_TOPM at field_9x58_impl.h:220-230 instead of L26"
summary: "Record GRV-082083 pins P521_FE_TOPM at p521/src/field_9x58_impl.h:220-230 under PIN-EXT-ext-libsecp521r1 (5576d1da), but P521_FE_TOPM is absent from lines 220-230 (closest occurrence is 33 lines away)."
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
task: "TASK-100926"
lease: "LSE-159325"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claimed_severity: "informational"
severity_argument: "Informational discrepancy in a merged graveyard record: the pinned line span misses the named symbol by 33 lines without affecting elliptic-curve arithmetic or runtime behavior."
claim: "Merged graveyard record GRV-082083 pins symbol P521_FE_TOPM at p521/src/field_9x58_impl.h:220-230 (blob 9add48b40288726187fb58d64249f0a3587b246b) under PIN-EXT-ext-libsecp521r1 (rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258), whereas P521_FE_TOPM does not occur anywhere in lines 220-230; the closest occurrence in p521/src/field_9x58_impl.h is 33 lines away (first occurrence at line 26: VERIFY_CHECK(d[8] <= P521_FE_TOPM * (uint64_t)m);)."
assumptions:
  - "Static source-line verification against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and upstream/main graveyard/GRV-082083.md."
evidence: "In upstream/main graveyard/GRV-082083.md, a PIN-EXT-ext-libsecp521r1 pin cites path p521/src/field_9x58_impl.h lines 220-230 for symbol P521_FE_TOPM. Inspecting git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/field_9x58_impl.h (blob 9add48b40288726187fb58d64249f0a3587b246b) confirms zero occurrences of P521_FE_TOPM in lines 220-230; the nearest occurrence is 33 lines away (first at line 26)."
finder_confidence: 0.99
prior_art: "Follows existing repository discrepancy audits such as FND-136363, FND-136409; no prior finding documents the mis-pointed P521_FE_TOPM line span in GRV-082083."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "26-31"
    symbol: "P521_FE_TOPM"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L26-L31"
evidence_receipts:
  - claim: "p521/src/field_9x58_impl.h at commit 5576d1da62415864b2046e0e208ad63f89d95258 has no occurrence of P521_FE_TOPM in lines 220-230; the nearest occurrence is 33 lines away (first at line 26)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-span and blob verification only."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-082083"
follow_ups:
  - title: "Retarget GRV-082083 P521_FE_TOPM pin in p521/src/field_9x58_impl.h from 220-230 to L26"
    question: "Should GRV-082083 update its p521/src/field_9x58_impl.h pin for P521_FE_TOPM from lines 220-230 to line 26 at commit 5576d1da?"
    why: "Symbol P521_FE_TOPM does not appear in lines 220-230 of p521/src/field_9x58_impl.h (nearest occurrence is 33 lines away)."
    targets: ["IMP-ext-libsecp521r1"]
  - title: "Audit TASK-100926 sibling field_9x58_impl.h pins for shifted P521_FE_TOPM line spans"
    question: "Do other records associated with TASK-100926 cite shifted line spans for P521_FE_TOPM in p521/src/field_9x58_impl.h?"
    why: "Verifying TASK-100926 sibling field_9x58_impl.h citations prevents recurring mis-pointed symbol spans."
    targets: ["IMP-ext-libsecp521r1"]
---

## What the text says

A previously merged graveyard record pins a named symbol in the elliptic-curve C library to lines 220 through 230.

## The issue

At the pinned repository commit, that symbol does not appear anywhere in lines 220 through 230. The closest occurrence of the symbol in the file is 33 lines away (with its first occurrence at line 26).

## Does it matter

Mis-pointed line spans and permalinks break automated excerpt verification and mislead reviewers inspecting the cited code region, though they do not alter elliptic-curve arithmetic or library behavior.

## What would fix it

Update the pin entry and permalink in the graveyard record so the cited line range covers line 26 where the symbol actually appears at the pinned commit.

## Words I introduce

None.

## Technical details

- **Target record**: `graveyard/GRV-082083.md`
- **Pinned commit**: `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)
- **Pinned file**: `p521/src/field_9x58_impl.h` (blob `9add48b40288726187fb58d64249f0a3587b246b`)
- **Pinned symbol**: `P521_FE_TOPM`
- **Cited span**: `220-230` (0 occurrences of `P521_FE_TOPM`)
- **Nearest occurrence distance**: `33` lines (first occurrence at line `26`)
