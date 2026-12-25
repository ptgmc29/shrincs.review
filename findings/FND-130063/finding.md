---
id: "FND-130063"
type: "finding"
title: "Batch-inversion review cites nonexistent p521_ecmult_odd_multiples_table_globalz_windowa at ecmult_impl.h:212"
summary: "An archived libsecp521r1 batch-inversion review attributes ecmult_impl.h:212 to nonexistent p521_ecmult_odd_multiples_table_globalz_windowa; line 212 is p521_fe_inv_var inside p521_ecmult after p521_ecmult_odd_multiples_table."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-101207"
lease: "LSE-144694"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-079811 line 81 attributes p521/src/ecmult_impl.h:212 to nonexistent function p521_ecmult_odd_multiples_table_globalz_windowa; that identifier does not exist anywhere in rbitcoin-org/libsecp521r1, and line 212 is p521_fe_inv_var inside p521_ecmult."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-079811"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "207-214"
    symbol: "p521_ecmult, p521_ecmult_odd_multiples_table, p521_fe_inv_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L207-L214"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "506-525"
    symbol: "p521_gej_impl_double_var, p521_gej_double_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L506-L525"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "586-688"
    symbol: "p521_gej_impl_add_ge_var, p521_gej_add_ge_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L586-L688"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-079811"
    note: "Archived null-result record attributing ecmult_impl.h:212 to nonexistent p521_ecmult_odd_multiples_table_globalz_windowa (line 81)."
  - type: "cites"
    target: "GRV-072889"
    note: "Prior libsecp521r1 ecmult/group review record."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search of rbitcoin-org/libsecp521r1 finds zero occurrences of p521_ecmult_odd_multiples_table_globalz_windowa (cited in GRV-079811 line 81). In p521/src/ecmult_impl.h lines 210-213, p521_ecmult calls p521_ecmult_odd_multiples_table, p521_ge_table_set_globalz, p521_fe_inv_var (line 212), and p521_ecmult_table_apply_zinv. Separately, p521_gej_double_var and p521_gej_add_ge_var guarantee output Z magnitude <= 1 (P521_GEJ_Z_MAGNITUDE_MAX), not strict normalized == 1."
prior_art: "Checked upstream/main findings, all open PRs, and MCP duplicate_check; no existing finding reports the nonexistent p521_ecmult_odd_multiples_table_globalz_windowa citation in GRV-079811."
severity_argument: "Informational record discrepancy: both p521_ecmult table construction and Z-magnitude invariants in p521_gej_double_var / p521_gej_add_ge_var hold cleanly, so impact is limited to the nonexistent secp256k1-derived symbol name in the archived record."
evidence_receipts:
  - claim: "p521_ecmult_odd_multiples_table_globalz_windowa has zero occurrences in rbitcoin-org/libsecp521r1; ecmult_impl.h:212 is p521_fe_inv_var inside p521_ecmult."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "p521_gej_double_var (group_impl.h:506-525) and p521_gej_add_ge_var (lines 586-688) enforce P521_GEJ_Z_MAGNITUDE_MAX (<= 1) via P521_GEJ_VERIFY(r), without requiring strict normalized == 1 on r->z."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static source audit at commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Does p521_gej_impl_add_ge_var leave rzr unnormalized when a->infinity == 0 and rzr != NULL?"
    question: "In p521/src/group_impl.h lines 586-688, check the exact output magnitude and normalized flag of *rzr returned by p521_gej_add_ge_var across all branches (a->infinity, b->infinity, doubling, inverse, and generic addition) and verify callers in p521_ecmult_odd_multiples_table."
    why: "Confirms Z-ratio chain magnitude bounds feeding p521_ge_table_set_globalz."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Can p521_ecmult_table_apply_zinv receive globalz == 0 when a is non-infinity?"
    question: "In p521/src/ecmult_impl.h lines 207-214, p521_ecmult calls p521_fe_inv_var(&zinv, &globalz) at line 212 after p521_ecmult_odd_multiples_table. Verify that no non-infinity input point a on NIST P-521 (prime order n) can ever produce globalz == 0 during odd-multiples table construction."
    why: "Confirms variable-time field inversion at ecmult_impl.h:212 never operates on zero for valid curve points."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` batch-inversion review titled "Null result: consensus batch inversion and decompression never pass secrets to p521_fe_inv_var", line 81 attributes `p521/src/ecmult_impl.h` line 212 to the function `p521_ecmult_odd_multiples_table_globalz_windowa`.

## The issue

This finding is about the archived `libsecp521r1` batch-inversion review record, not a bug in the C library itself. The identifier `p521_ecmult_odd_multiples_table_globalz_windowa` does not exist anywhere in the repository (this appears to be a carry-over name from upstream `libsecp256k1`). Line 212 of `p521/src/ecmult_impl.h` is `p521_fe_inv_var(&zinv, &globalz)` inside `p521_ecmult`, right after `p521_ecmult_odd_multiples_table` (line 210) and `p521_ge_table_set_globalz` (line 211).

## Does it matter

Impact is informational only. Both `p521_ecmult` odd-multiples inversion and output `Z` magnitude bounds in `p521_gej_double_var` and `p521_gej_add_ge_var` hold cleanly. However, citing a nonexistent `libsecp256k1`-style helper name breaks symbol searches on the archived review.

## What would fix it

Replace `p521_ecmult_odd_multiples_table_globalz_windowa` at line 81 of the archived review record with `p521_ecmult` (calling `p521_ecmult_odd_multiples_table` and `p521_ge_table_set_globalz`).

## Words I introduce

None. All terms come directly from `p521/src/ecmult_impl.h`, `p521/src/group_impl.h`, and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-101207` (`p521_gej_double_var` and `p521_gej_add_ge_var` Output Z Normalization Assumptions)

Inspecting `p521/src/group_impl.h` lines 506-525 and 586-688 (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`):
- Neither `p521_gej_double_var` nor `p521_gej_add_ge_var` requires or guarantees strict full normalization (`r->z.normalized == 1`) on output.
- Instead, both enforce the Jacobian type invariant `P521_GEJ_Z_MAGNITUDE_MAX` (`r->z.magnitude <= 1`, checked by `P521_GEJ_VERIFY(r)` at lines 525 and 687) via `p521_fe_normalize_weak(&r->z)` or `p521_fe_mul` (which always produces magnitude 1, `normalized = 0`), plus `p521_fe_normalize_weak(rzr)` at line 518 when `rzr != NULL`.

### 2. Objective Discrepancy in `GRV-079811`

`graveyard/GRV-079811.md` line 81 states:
- ``p521/src/ecmult_impl.h:212` (`p521_ecmult_odd_multiples_table_globalz_windowa`): builds wNAF odd-multiples tables for public verification points.`

Word-boundary search across the entire pinned `rbitcoin-org/libsecp521r1` repository finds **0** occurrences of `p521_ecmult_odd_multiples_table_globalz_windowa`. Lines 210-213 of `p521/src/ecmult_impl.h` sit inside `p521_ecmult`:
- Line 210: `p521_ecmult_odd_multiples_table(ECMULT_TABLE_SIZE_A, pre_a, zr, &globalz, a);`
- Line 211: `p521_ge_table_set_globalz(ECMULT_TABLE_SIZE_A, pre_a, zr);`
- Line 212: `p521_fe_inv_var(&zinv, &globalz);`
- Line 213: `p521_ecmult_table_apply_zinv(ECMULT_TABLE_SIZE_A, pre_a, &zinv);`
