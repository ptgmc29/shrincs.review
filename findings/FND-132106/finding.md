---
id: "FND-132106"
type: "finding"
title: "Precompute-ecmult audit cites nonexistent unprefixed compute_two_tables"
summary: "An archived libsecp521r1 audit labels p521/src/precompute_ecmult.c lines 50-64 with 'main mallocs pre_g and pre_g_261, then compute_two_tables'; compute_two_tables does not exist in the repository (actual: p521_ecmult_compute_two_tables)."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-089918"
lease: "LSE-146950"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-082954 labels p521/src/precompute_ecmult.c lines 50-64 with nonexistent unprefixed function name compute_two_tables (0 occurrences in the repository); line 64 calls p521_ecmult_compute_two_tables."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "GRV-082954"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precompute_ecmult.c"
    blob: "fe7c86a5d47240c88d9cd3b3a5b08fa818bf9795"
    lines: "50-64"
    symbol: "p521_ecmult_compute_two_tables"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precompute_ecmult.c#L50-L64"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-082954"
    note: "Archived null-result record attributing precompute_ecmult.c line 64 to nonexistent unprefixed name compute_two_tables."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of compute_two_tables. In p521/src/precompute_ecmult.c (blob fe7c86a5d47240c88d9cd3b3a5b08fa818bf9795), line 64 calls p521_ecmult_compute_two_tables(pre_g, pre_g_261, WINDOW_G, &p521_ge_const_g)."
prior_art: "Checked upstream/main findings (including FND-106430, FND-106428, and FND-106146), graveyard records, and GitHub pull requests; those records address different issues and no existing finding or PR reports the nonexistent unprefixed symbol compute_two_tables in GRV-082954."
severity_argument: "Informational record discrepancy: p521_ecmult_compute_two_tables compiles and executes normally inside precompute_ecmult.c, so there is no library defect, only an omitted p521_ecmult_ prefix in the archived review record."
evidence_receipts:
  - claim: "p521/src/precompute_ecmult.c line 64 calls p521_ecmult_compute_two_tables; compute_two_tables has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-082954 pin fix from compute_two_tables to p521_ecmult_compute_two_tables"
    question: "Confirm that updating GRV-082954 pins[10] from compute_two_tables to p521_ecmult_compute_two_tables resolves the unprefixed symbol in GRV-082954."
    why: "Ensures GRV-082954 pins resolve cleanly against p521/src/precompute_ecmult.c."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify stack buffer sizing in p521_ecmult_gen_blind (lines 121-123)"
    question: "Confirm that the 66-byte nonce/keydata and 132-byte blind_out buffers in ecmult_gen_impl.h lines 121-123 match all read/write lengths."
    why: "Confirms zero buffer-overrun risk in generator blinding stack allocations."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of precomputed generator table construction, the eleventh source reference (lines 120-124) labels `p521/src/precompute_ecmult.c` lines 50-64 with `main mallocs pre_g and pre_g_261, then compute_two_tables(..., WINDOW_G, &p521_ge_const_g)`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The unprefixed identifier `compute_two_tables` does not exist anywhere in the repository. At line 64 of `p521/src/precompute_ecmult.c`, `main` calls `p521_ecmult_compute_two_tables(pre_g, pre_g_261, WINDOW_G, &p521_ge_const_g)`.

## Does it matter

Impact is informational only. `p521_ecmult_compute_two_tables` compiles and executes normally, so library behavior is unaffected, but the nonexistent unprefixed name `compute_two_tables` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `compute_two_tables` with `p521_ecmult_compute_two_tables` in the eleventh (and twelfth) source references of the archived review record.

## Words I introduce

None. All terms come directly from `p521/src/precompute_ecmult.c` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-089918` (66-byte `nonce`/`keydata` and 132-byte `blind_out` buffers)

In `p521/src/ecmult_gen_impl.h` lines 121-123, `keydata[66]` holds the 66-byte `p521_scalar_get_b66` output and `blind_out[132]` holds the exact 132-byte SHAKE256 squeeze (split into two 66-byte slices `[0..65]` and `[66..131]`), avoiding any over-read or over-write.

### 2. Objective Discrepancy in `GRV-082954`

In `graveyard/GRV-082954.md`:
- `pins[10]` (lines 120-124): `path: "p521/src/precompute_ecmult.c"`, `lines: "50-64"`, `symbol: "main mallocs pre_g and pre_g_261, then compute_two_tables(..., WINDOW_G, &p521_ge_const_g)"`

Word-boundary search (`git grep -w compute_two_tables`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences.
