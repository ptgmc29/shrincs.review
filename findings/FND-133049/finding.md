---
id: "FND-133049"
type: "finding"
title: "ellsq_main_impl.h does not exist"
summary: "GRV-080864 line 163 cites ellsq_main_impl.h. No file named ellsq_main_impl.h exists anywhere in libsecp521r1; the Elligator module file is p521/src/modules/ellsq/main_impl.h."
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
task: "TASK-934628"
lease: "LSE-147879"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Nonexistent header filename cited in a merged graveyard record against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-080864 line 163 names ellsq_main_impl.h, whereas no file named ellsq_main_impl.h exists anywhere in libsecp521r1; the file is p521/src/modules/ellsq/main_impl.h (included at p521/src/p521_impl.h line 908)."
targets:
  - "GRV-080864"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "A repository-wide file listing at commit 5576d1da62415864b2046e0e208ad63f89d95258 contains zero files named ellsq_main_impl.h. In p521/src/p521_impl.h (blob 96863a2cd061c76388cd4fe181b1edc6cbefa648), line 908 includes modules/ellsq/main_impl.h (full path p521/src/modules/ellsq/main_impl.h)."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and prior libsecp521r1 findings, which analyze C runtime behavior rather than the nonexistent ellsq_main_impl.h filename in GRV-080864."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "905-911"
    symbol: "include of modules/ellsq/main_impl.h (no ellsq_main_impl.h exists)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L905-L911"
evidence_receipts:
  - claim: "No file named ellsq_main_impl.h exists in libsecp521r1; p521/src/p521_impl.h line 908 includes modules/ellsq/main_impl.h."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository-wide file-tree check at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-080864"
    note: "Merged graveyard record citing nonexistent ellsq_main_impl.h at line 163."
follow_ups:
  - title: "Verify modules/ellsq/main_impl.h handles x equal to zero in Elligator map"
    question: "In p521/src/modules/ellsq/main_impl.h, verify how the Elligator map handles input zero and edge field values without division by zero or invalid curve points."
    why: "Audits edge-case handling in the actual modules/ellsq/main_impl.h implementation."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Check whether p521_impl.h includes ellsq module only when ENABLE_MODULE_ELLSQ"
    question: "In p521/src/p521_impl.h lines 905-911, verify the preprocessor guard controlling inclusion of modules/ellsq/main_impl.h matches build configuration defaults."
    why: "Confirms conditional compilation gating of the ellsq module."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
---

## What the text says

Line 163 of the merged null-result note names the Elligator module implementation file as `ellsq_main_impl.h`.

## The issue

This discrepancy concerns a merged review note about the libsecp521r1 C implementation, not a flaw in the SHRINCS scheme itself. No file named `ellsq_main_impl.h` exists anywhere in the libsecp521r1 repository. The actual file path is `p521/src/modules/ellsq/main_impl.h`, which is included on line 908 of `p521/src/p521_impl.h`.

## Does it matter

Citing a flattened nonexistent filename (`ellsq_main_impl.h`) breaks path lookup for reviewers checking the Elligator module implementation.

## What would fix it

Replace `ellsq_main_impl.h` on line 163 of the record with `p521/src/modules/ellsq/main_impl.h`.

## Words I introduce

None.

## Detailed Evidence

Direct inspection of `GRV-080864` against `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. **`GRV-080864` line 163:**
   `tests.c = d6e5dcc2728174aebed50d5a26c335980b8f4d4a. (Pin membership checked: ellsq_main_impl.h,`

2. **Actual source in `p521/src/p521_impl.h` (blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`):**
   - `git ls-files` contains zero files named `ellsq_main_impl.h`.
   - Line 908 of `p521/src/p521_impl.h` reads `# include "modules/ellsq/main_impl.h"`.
