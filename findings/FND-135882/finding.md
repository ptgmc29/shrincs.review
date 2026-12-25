---
id: "FND-135882"
type: "finding"
title: "libsecp521r1 has no p521_ecmult_gen_compute_table_impl.h header (uses ecmult_gen_compute_table_impl.h)"
summary: "A merged review note on libsecp521r1 cites p521_ecmult_gen_compute_table_impl.h:71 at lines 48 and 54. No file with that name exists; the actual file is p521/src/ecmult_gen_compute_table_impl.h."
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
task: "TASK-101767"
lease: "LSE-151113"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective symbol, macro, or path discrepancy in a merged graveyard record against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-084849 lines 48 and 54 cite nonexistent filename p521_ecmult_gen_compute_table_impl.h:71, whereas no file with that name exists in libsecp521r1; the actual file is p521/src/ecmult_gen_compute_table_impl.h."
targets:
  - "GRV-084849"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "At rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, git ls-files has no p521_ecmult_gen_compute_table_impl.h; line 71 resides in p521/src/ecmult_gen_compute_table_impl.h (blob d0cd4cdc63906a31c565700a9154a93cc870b898)."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and GRV-084849, which audit batch affine conversion of generator tables rather than the nonexistent p521_ecmult_gen_compute_table_impl.h filename in GRV-084849."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_compute_table_impl.h"
    blob: "d0cd4cdc63906a31c565700a9154a93cc870b898"
    lines: "65-77"
    symbol: "p521/src/ecmult_gen_compute_table_impl.h (not p521_ecmult_gen_compute_table_impl.h)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_compute_table_impl.h#L65-L77"
evidence_receipts:
  - claim: "No file named p521_ecmult_gen_compute_table_impl.h exists in libsecp521r1; the actual path is p521/src/ecmult_gen_compute_table_impl.h."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository-wide verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-084849"
    note: "Merged graveyard record citing nonexistent filename p521_ecmult_gen_compute_table_impl.h at lines 48 and 54."
follow_ups:
  - title: "Verify p521/src/ecmult_gen_compute_table_impl.h line 71 passes total = 352 to p521_ge_set_all_gej_var safely"
    question: "In p521/src/ecmult_gen_compute_table_impl.h lines 15-77, verify va and vs array sizes match total = blocks * points = 352 without out-of-bounds access."
    why: "Checks table buffer sizing in the actual p521/src/ecmult_gen_compute_table_impl.h file."
    targets:
      - "IMP-ext-libsecp521r1"
  - title: "Check whether p521_ge_set_all_gej_var handles non-power-of-two batch length 352 without OOB access"
    question: "In p521/src/group_impl.h lines 190-227, confirm p521_ge_impl_set_all_gej_var handles arbitrary positive len including 352 cleanly."
    why: "Confirms batch-inversion safety for non-power-of-two lengths."
    targets:
      - "IMP-ext-libsecp521r1"
---

## What the text says

Lines 48 and 54 of the merged review note on libsecp521r1 cite `p521_ecmult_gen_compute_table_impl.h:71`.

## The issue

This is about a merged review note on the libsecp521r1 library, not the SHRINCS scheme itself. At commit `5576d1da62415864b2046e0e208ad63f89d95258`, no file named `p521_ecmult_gen_compute_table_impl.h` exists anywhere in the repository. The actual file is `p521/src/ecmult_gen_compute_table_impl.h` (without a `p521_` prefix on the basename).

## Does it matter

Low impact. Searching the repository for `p521_ecmult_gen_compute_table_impl.h` yields zero files.

## What would fix it

Replace `p521_ecmult_gen_compute_table_impl.h` with `p521/src/ecmult_gen_compute_table_impl.h` at lines 48 and 54.

## Words I introduce

None.

## Detailed Evidence

Direct inspection of `GRV-084849` against `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`:

- **Record claim:** Merged graveyard record GRV-084849 lines 48 and 54 cite nonexistent filename p521_ecmult_gen_compute_table_impl.h:71, whereas no file with that name exists in libsecp521r1; the actual file is p521/src/ecmult_gen_compute_table_impl.h.
- **Pinned source verification:** At rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, git ls-files has no p521_ecmult_gen_compute_table_impl.h; line 71 resides in p521/src/ecmult_gen_compute_table_impl.h (blob d0cd4cdc63906a31c565700a9154a93cc870b898).
