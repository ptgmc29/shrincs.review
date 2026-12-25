---
id: "FND-137660"
type: "finding"
finding_type: "discrepancy"
title: "Archived storage-macro audit pins precomputed_ecmult.h L17-24 omitting p521_pre_g declarations"
summary: "The fifth source pin in an archived P521_FE_STORAGE_CONST audit cites p521/src/precomputed_ecmult.h lines 17-24 claiming it declares p521_pre_g and p521_pre_g_261. At commit 5576d1da, lines 17-24 define only window/table macros; p521_pre_g and p521_pre_g_261 are declared at L37-38 and L42-43."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective source-pin line-range omission in archived record GRV-077873 lines 125-130 (pins precomputed_ecmult.h:17-24 while claiming p521_pre_g/p521_pre_g_261, declared at L37-38 and L42-43); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099046"
lease: "LSE-153854"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-077873 lines 125-130 (pins[4]) pin p521/src/precomputed_ecmult.h lines 17-24 (permalink #L17-L24) stating it declares the p521_pre_g / p521_pre_g_261 tables, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 lines 17-24 define only ECMULT_WINDOW_SIZE and ECMULT_TABLE_SIZE(w); p521_pre_g and p521_pre_g_261 are declared 13-19 lines later at lines 37-38 (under EXHAUSTIVE_TEST_ORDER) and lines 42-43 (production)."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-077873.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/precomputed_ecmult.h (blob f794041dc536b4eb3ca79ae065e309f26ed501a2) declares p521_pre_g and p521_pre_g_261 at L37-38 and L42-43, outside pinned range L17-24 in GRV-077873 L125-130. Inline answer to TASK-099046: yes, git grep P521_FE_STORAGE_CONST confirms it is used exclusively for public precomputed generator tables in precomputed_ecmult.c and precomputed_ecmult_gen.c, never on secret runtime data."
prior_art: "GRV-077873 audited P521_FE_STORAGE_CONST casts on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 by documenting GRV-077873 pins[4] range 17-24 omitting the p521_pre_g and p521_pre_g_261 declarations at L37-38 and L42-43. Checked merged findings, GitHub PR search for GRV-077873 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult.h"
    blob: "f794041dc536b4eb3ca79ae065e309f26ed501a2"
    lines: "37-43"
    symbol: "p521_pre_g and p521_pre_g_261"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult.h#L37-L43"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-077873"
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
  - title: "Verify p521_pre_g and p521_pre_g_261 at precomputed_ecmult.h:37-43 match ECMULT_TABLE_SIZE_G"
    question: "Do the declarations of p521_pre_g and p521_pre_g_261 at p521/src/precomputed_ecmult.h:37-43 match their definitions in precomputed_ecmult.c?"
    why: "Audits the actual p521_pre_g and p521_pre_g_261 table declarations omitted from the archived pin."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify precompute_ecmult.c outputs 17 uint32_t hex words per P521_FE_STORAGE_CONST"
    question: "Does p521/src/precompute_ecmult.c print exactly 17 32-bit unsigned hex words for every P521_FE_STORAGE_CONST invocation?"
    why: "Checks the table generator that populates p521_pre_g and p521_pre_g_261."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The fifth source pin in an archived `P521_FE_STORAGE_CONST` audit cites `p521/src/precomputed_ecmult.h` lines 17–24 and describes that span as declaring the `p521_pre_g` and `p521_pre_g_261` tables.

## The issue

This is a line-range omission in the archived audit note, not a bug in the C library. At the pinned commit, lines 17–24 of `p521/src/precomputed_ecmult.h` define only `ECMULT_WINDOW_SIZE` (lines 17–22) and `ECMULT_TABLE_SIZE(w)` (line 24). The `p521_pre_g` and `p521_pre_g_261` table declarations do not appear in lines 17–24; they sit 13–19 lines later at lines 37–38 (under `EXHAUSTIVE_TEST_ORDER`) and lines 42–43 (production builds).

## Does it matter

Impact is informational only. The precomputed tables compile and behave as intended, but following the pinned range `17-24` or its permalink will not show either table declaration named in the pin.

## What would fix it

Extend the fifth source pin's line range and permalink anchor from `17-24` to `17-43` so both the window macros and the `p521_pre_g` / `p521_pre_g_261` declarations are included.

## Words I introduce

None.

## Verification

1. **Archived record (`GRV-077873`, lines 125–130):** `pins[4]` records `path: "p521/src/precomputed_ecmult.h"`, `blob: "f794041dc536b4eb3ca79ae065e309f26ed501a2"`, `lines: "17-24"`, `symbol: "ECMULT_WINDOW_SIZE default 13 (2..24) and ECMULT_TABLE_SIZE(w) = 1 << (w - 2); declares the p521_pre_g / p521_pre_g_261 tables..."`, permalink `#L17-L24`.
2. **Pinned source (`p521/src/precomputed_ecmult.h` at `5576d1da62415864b2046e0e208ad63f89d95258`):** Lines 17–24 contain only `ECMULT_WINDOW_SIZE` and `ECMULT_TABLE_SIZE(w)`. `p521_pre_g` and `p521_pre_g_261` are declared at lines 37–38 (`EXHAUSTIVE_TEST_ORDER`) and lines 42–43 (production).
3. **Inline answer to `TASK-099046`:** Yes. `git grep P521_FE_STORAGE_CONST` across `p521/src/` confirms the macro is defined in `field_9x58.h:26` and `field_21x25.h:26`, emitted by `precompute_ecmult.c:30` and `precompute_ecmult_gen.c:30`, and invoked exclusively inside the public precomputed generator tables `precomputed_ecmult.c` and `precomputed_ecmult_gen.c`, never on secret inputs.
