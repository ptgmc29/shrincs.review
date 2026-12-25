---
id: "FND-131335"
type: "finding"
title: "p521/src/modules/ellsq/tests_impl.h is fake"
summary: "GRV-085455 line 70 cites p521/src/modules/ellsq/tests_impl.h and tests_exhaustive_impl.h. Neither file exists in libsecp521r1; p521/src/modules/ellsq/ contains only main_impl.h (included at p521/src/p521_impl.h:908)."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-932958"
lease: "LSE-146174"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Nonexistent source file paths cited in follow_ups of a merged graveyard record against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-085455 line 70 asks whether p521/src/modules/ellsq/tests_impl.h or tests_exhaustive_impl.h exercises secp521r1_ellsq_decode, whereas neither file exists anywhere in p521/src/modules/ellsq/ (which contains only main_impl.h, included by p521/src/p521_impl.h line 908)."
targets:
  - "GRV-085455"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Listing p521/src/modules/ellsq/ at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns only main_impl.h (included at p521/src/p521_impl.h line 908, blob 96863a2cd061c76388cd4fe181b1edc6cbefa648). Neither tests_impl.h nor tests_exhaustive_impl.h exists in p521/src/modules/ellsq/."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and prior libsecp521r1 findings, which analyze C runtime behavior rather than the nonexistent ellsq test header paths in GRV-085455."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "905-912"
    symbol: "include of modules/ellsq/main_impl.h (no tests_impl.h or tests_exhaustive_impl.h)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L905-L912"
evidence_receipts:
  - claim: "p521/src/modules/ellsq/ contains only main_impl.h (included at p521/src/p521_impl.h:908); tests_impl.h and tests_exhaustive_impl.h do not exist."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository directory listing and include check at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-085455"
    note: "Merged graveyard record citing nonexistent p521/src/modules/ellsq/tests_impl.h and tests_exhaustive_impl.h at line 70."
follow_ups:
  - title: "Verify secp521r1_ellsq_decode handles non-canonical 66-byte field encodings in main_impl.h"
    question: "Inspect secp521r1_ellsq_decode in p521/src/modules/ellsq/main_impl.h to confirm how inputs >= p or with nonzero top 7 bits are handled during Elligator Squared decoding."
    why: "Confirms canonical input handling in the actual ellsq implementation file p521/src/modules/ellsq/main_impl.h."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Check whether p521/src/tests.c tests ellsq encode-decode round-trip on boundary points"
    question: "Search p521/src/tests.c and p521/src/test_verify.c for ellsq test routines to verify whether boundary field values (0, 1, p-1) are exercised end-to-end."
    why: "Establishes actual C test coverage of ellsq where tests actually live."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
---

## What the text says

Line 70 of the merged null-result note asks whether `p521/src/modules/ellsq/tests_impl.h`, `tests_exhaustive_impl.h`, or `p521/src/tests.c` exercises Elligator Squared decoding on non-canonical inputs.

## The issue

This discrepancy concerns a merged review note about the libsecp521r1 C implementation, not a flaw in the SHRINCS scheme itself. Neither `p521/src/modules/ellsq/tests_impl.h` nor `p521/src/modules/ellsq/tests_exhaustive_impl.h` exists anywhere in the libsecp521r1 repository. The `p521/src/modules/ellsq/` directory contains only `main_impl.h` (included at `p521/src/p521_impl.h` line 908).

## Does it matter

Pointing a follow-up test-coverage check at nonexistent module test headers misstates the repository layout of `p521/src/modules/ellsq/`.

## What would fix it

Remove `p521/src/modules/ellsq/tests_impl.h` and `tests_exhaustive_impl.h` from line 70 of the record and reference `p521/src/tests.c` and `p521/src/test_verify.c`.

## Words I introduce

None.

## Detailed Evidence

Direct inspection of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. **`GRV-085455` line 70:**
   `Does the C side (p521/src/modules/ellsq/tests_impl.h, tests_exhaustive_impl.h, or p521/src/tests.c) exercise secp521r1_ellsq_de...`

2. **Actual directory contents of `p521/src/modules/ellsq/`:**
   - Sole file: `p521/src/modules/ellsq/main_impl.h` (included by `p521/src/p521_impl.h` line 908, blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`).
   - Zero `tests_impl.h` or `tests_exhaustive_impl.h` files exist in any `p521/src/modules/*/` directory.
