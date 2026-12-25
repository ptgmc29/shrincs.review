---
id: "FND-138037"
type: "finding"
finding_type: "discrepancy"
title: "Archived negation audit cites p521_fe_negate macro at blank field.h:79"
summary: "An archived field-negation audit cites the p521_fe_negate macro at p521/src/field.h line 79 in both its methodology and body. At commit 5576d1da, line 79 of p521/src/field.h is a blank line immediately after #endif, and #define p521_fe_negate is 19 lines later at line 98."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective 19-line citation error pointing to blank line 79 repeated twice in archived record GRV-075152 (lines 30 and 122); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098126"
lease: "LSE-154472"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-075152 lines 30 and 122 cite the p521_fe_negate macro at p521/src/field.h line 79, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 line 79 is a blank line after #endif (line 78) and '#define p521_fe_negate(r, a, m) ASSERT_INT_CONST_AND_DO(m, p521_fe_negate_unchecked(r, a, m))' is at line 98."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-075152.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/field.h (blob efe0d041af7df28dacd3845e060377612aa9033d) has #endif at line 78, a blank line at line 79, and '#define p521_fe_negate(r, a, m) ASSERT_INT_CONST_AND_DO(m, p521_fe_negate_unchecked(r, a, m))' at line 98, contradicting GRV-075152 lines 30 and 122. Inline answer to TASK-098126: under strict ISO C89 (-std=c89 -pedantic-errors without -Wno-long-long), the ULL suffixes on P521_FE_M and P521_FE_TOPM at p521/src/field_9x58.h:13-14 (blob f674335c7fd63473cfa05f61854f4f1e20b59d88) do not compile because unsigned long long literals are a C99 extension; p521/Makefile:19 (blob a0e3f492f5a80a22a5de44123c8a248932a84c53) explicitly adds -Wno-long-long alongside -std=c89 -pedantic to suppress that diagnostic."
prior_art: "GRV-075152 audited magnitude-2 y negation on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 by documenting GRV-075152 lines 30 and 122 citing blank field.h:79 instead of line 98 for p521_fe_negate. Checked merged findings, GitHub PR search for GRV-075152 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "78-99"
    symbol: "p521_fe_negate"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field.h#L78-L99"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-075152"
  - type: "cites"
    target: "FND-107468"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Does p521/Makefile WARN flag -Wno-long-long allow C89 ULL literals across all p521 headers?"
    question: "In p521/Makefile line 19 and p521/src/field_9x58.h lines 13-14, do any other 64-bit p521 headers rely on -Wno-long-long for ULL literals under -std=c89 -pedantic?"
    why: "Checks complete C89 -Wno-long-long reliance across the 64-bit P-521 headers."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do all ASSERT_INT_CONST_AND_DO wrapper macros in field.h L86-108 match field_impl.h signatures?"
    question: "In p521/src/field.h lines 86-108 (p521_fe_set_int, p521_fe_negate, p521_fe_sub, p521_fe_sub2, p521_fe_mul_int), do all five wrapper macros pass the exact compile-time constant argument to their _unchecked declarations?"
    why: "Verifies all five compile-time constant field macros at their corrected line numbers."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived field-negation audit twice cites the `p521_fe_negate` macro (`ASSERT_INT_CONST_AND_DO(m, p521_fe_negate_unchecked(r, a, m))`) at `p521/src/field.h` line 79.

## The issue

At the pinned commit, line 79 of `p521/src/field.h` is a blank line immediately following `#endif` on line 78. The `p521_fe_negate` macro is actually defined nineteen lines later, at line 98.

## Does it matter

Impact is informational only. Field negation and magnitude tracking behave exactly as analyzed, but both line citations in the archived note land on a blank line nineteen lines away from the macro definition.

## What would fix it

Update both references to the `p521_fe_negate` macro from `field.h L79` to `field.h L98`.

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-075152.md` line 30 (`the p521_fe_negate macro (field.h L79)`) and line 122 (`p521_fe_negate is the macro ASSERT_INT_CONST_AND_DO(m, p521_fe_negate_unchecked(r, a, m)) (field.h L79)`).
2. Verified `p521/src/field.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (blob `efe0d041af7df28dacd3845e060377612aa9033d`): line 78 is `#endif`, line 79 is blank, and line 98 is `#define p521_fe_negate(r, a, m) ASSERT_INT_CONST_AND_DO(m, p521_fe_negate_unchecked(r, a, m))`.
3. Checked `git grep GRV-075152 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-075152` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
4. Inline answer to `TASK-098126`: No under strict ISO C89 (`-std=c89 -pedantic-errors` without `-Wno-long-long`). `p521/src/field_9x58.h` lines 13–14 (blob `f674335c7fd63473cfa05f61854f4f1e20b59d88`) define `P521_FE_M` and `P521_FE_TOPM` with C99 `ULL` (`unsigned long long`) suffixes; `p521/Makefile` line 19 (blob `a0e3f492f5a80a22a5de44123c8a248932a84c53`) explicitly passes `-Wno-long-long` alongside `-std=c89 -pedantic` so compilers accept them.
