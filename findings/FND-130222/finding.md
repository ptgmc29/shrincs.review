---
id: "FND-130222"
type: "finding"
title: "p521_ge_cmov and p521_gej_cmov do not exist"
summary: "GRV-080455 line 59 asks to audit call sites of p521_ge_cmov and p521_gej_cmov across p521/src/. Neither function exists anywhere in libsecp521r1; p521/src/group.h line 72 declares only p521_ge_storage_cmov."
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
task: "TASK-932530"
lease: "LSE-144856"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Nonexistent C function names cited in a merged graveyard record against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-080455 line 59 asks to audit call sites of p521_ge_cmov and p521_gej_cmov across p521/src/, whereas neither symbol exists anywhere in libsecp521r1; p521/src/group.h line 72 and group_impl.h lines 858-861 define only p521_ge_storage_cmov."
targets:
  - "GRV-080455"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Repository-wide searches for p521_ge_cmov and p521_gej_cmov at commit 5576d1da62415864b2046e0e208ad63f89d95258 return zero matches each. In p521/src/group.h (blob ea63f532c92c0a352832d950a1f1f738dd79a781) line 72 and p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) lines 858-861, the only group-level conditional move helper is p521_ge_storage_cmov."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and prior libsecp521r1 findings, which analyze C runtime behavior rather than the nonexistent p521_ge_cmov and p521_gej_cmov symbols in GRV-080455."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group.h"
    blob: "ea63f532c92c0a352832d950a1f1f738dd79a781"
    lines: "65-78"
    symbol: "p521_ge_storage_cmov (no p521_ge_cmov or p521_gej_cmov)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group.h#L65-L78"
evidence_receipts:
  - claim: "p521_ge_cmov and p521_gej_cmov do not exist; p521/src/group.h:72 declares only p521_ge_storage_cmov."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository-wide symbol search and source inspection at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-080455"
    note: "Merged graveyard record citing nonexistent p521_ge_cmov/p521_gej_cmov at line 59."
follow_ups:
  - title: "Verify all p521_fe_cmov call sites pass strictly 0 or 1 flags"
    question: "Inspect every caller of p521_fe_cmov across p521/src/ (including p521/src/group_impl.h lines 781-802) to verify the flag argument is always strictly 0 or 1 in non-VERIFY builds."
    why: "Passing a truthy flag other than 1 to p521_fe_impl_cmov would corrupt the bitmask outside VERIFY builds."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
  - title: "Verify p521_ge_storage_cmov flag inputs across ecmult_gen table lookups"
    question: "Trace every caller of p521_ge_storage_cmov in p521/src/ to confirm the selection flag is always a strict boolean 0 or 1."
    why: "p521_ge_storage_cmov forwards its flag directly to p521_fe_storage_cmov without masking."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
---

## What the text says

Line 59 of the merged null-result note asks reviewers to audit every call site of `p521_fe_cmov` and `p521_ge_cmov/p521_gej_cmov` across `p521/src/` for zero-or-one flag normalization.

## The issue

This discrepancy concerns a merged review note about the libsecp521r1 C implementation, not a flaw in the SHRINCS scheme itself. Neither `p521_ge_cmov` nor `p521_gej_cmov` exists anywhere in the libsecp521r1 repository. In `p521/src/group.h` lines 65-78 and `p521/src/group_impl.h` lines 858-861, the only group-level conditional move helper is `p521_ge_storage_cmov`; group addition performs conditional moves field-by-field via `p521_fe_cmov`.

## Does it matter

Directing a follow-up audit at nonexistent `p521_ge_cmov` and `p521_gej_cmov` functions misstates the group-layer constant-time primitives in `p521/src/group.h`.

## What would fix it

Remove `p521_ge_cmov/p521_gej_cmov` from line 59 of the record and refer to `p521_fe_cmov` and `p521_ge_storage_cmov`.

## Words I introduce

None.

## Detailed Evidence

Direct inspection of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. **`GRV-080455` line 59:**
   `Audit every call site of p521_fe_cmov and p521_ge_cmov/p521_gej_cmov across p521/src/ for 0/1 flag normalization.`

2. **Actual source in `p521/src/group.h` (blob `ea63f532c92c0a352832d950a1f1f738dd79a781`, lines 65-78):**
   - `git grep p521_ge_cmov` and `git grep p521_gej_cmov` each return zero matches across the entire repository.
   - Line 72 declares `static void p521_ge_storage_cmov(p521_ge_storage *r, const p521_ge_storage *a, int flag);`, implemented in `p521/src/group_impl.h` lines 858-861.
   - Field-level conditional moves in `p521_gej_add_ge` call `p521_fe_cmov` directly (`p521/src/group_impl.h` lines 781-802).
