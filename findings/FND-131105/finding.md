---
id: "FND-131105"
type: "finding"
finding_type: "discrepancy"
title: "Archived ecmult pin maps precompute_ecmult.c:37-49 to wrong function"
summary: "An archived null-result note pins p521/src/precompute_ecmult.c lines 37-49 as p521_ecmult_compute_two_tables. At commit 5576d1da, lines 37-49 define print_table (C table dumper), while p521_ecmult_compute_two_tables is not invoked until line 64."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective wrong-function line-range pin at lines 34-39 of archived review record GRV-084283 pointing to print_table instead of p521_ecmult_compute_two_tables; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097564"
lease: "LSE-145927"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-084283 lines 34-39 pin p521/src/precompute_ecmult.c lines 37-49 with symbol p521_ecmult_compute_two_tables, but in pinned rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (blob fe7c86a5d47240c88d9cd3b3a5b08fa818bf9795), lines 37-49 define print_table, whereas p521_ecmult_compute_two_tables is called at line 64 (and defined in p521/src/ecmult_compute_table_impl.h)."
assumptions:
  - "Static line-level inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-084283.md; no upstream C code was compiled or executed."
evidence: "In p521/src/precompute_ecmult.c (blob fe7c86a5d47240c88d9cd3b3a5b08fa818bf9795), line 37 begins static void print_table(FILE *fp, const char *name, const p521_ge_storage *table, int size), while p521_ecmult_compute_two_tables appears only at line 64 (defined in p521/src/ecmult_compute_table_impl.h). Answering TASK-097564: yes, at contractual maximum magnitude 8 (limbs <= 16 * (2^58 - 1) < 2^62), d1..d8 = a_i << 1 in p521/src/curves/secp521r1_field_mul.h:96-97 (blob 4a66ff6175dba981248e69ecb83a2524588b5e70) satisfy d_i <= 32 * (2^58 - 1) < 2^63 (strictly below 2^63 and 2^64, zero shift overflow)."
prior_art: "GRV-084283 audited precomputed ecmult tables on IMP-ext-libsecp521r1; differs from prior accepted finding FND-107468 on COD-ext-libsecp521r1-field-safegcd by refuting GRV-084283 lines 34-39's wrong-function pin and answering TASK-097564. Checked merged findings, GitHub PR search for GRV-084283 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-084283"
    note: "Refutes wrong-function pin p521/src/precompute_ecmult.c:37-49 -> p521_ecmult_compute_two_tables at GRV-084283 lines 34-39."
  - type: "cites"
    target: "FND-107468"
    note: "Prior accepted finding on COD-ext-libsecp521r1-field-safegcd; this finding addresses an unrelated pin discrepancy in GRV-084283."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precompute_ecmult.c"
    blob: "fe7c86a5d47240c88d9cd3b3a5b08fa818bf9795"
    lines: "37-65"
    symbol: "print_table (L37-49) vs p521_ecmult_compute_two_tables call (L64)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "85-100"
    symbol: "p521_fe_mul_inner d1..d8 shifts"
follow_ups:
  - title: "Audit p521/src/precompute_ecmult.c print_table limb formatting against field_9x58 and field_21x25"
    question: "Does print_table at p521/src/precompute_ecmult.c:37-49 emit storage constants compatible with both 9x58 and 21x25 field storage layouts?"
    why: "Verifies the actual function at precompute_ecmult.c:37-49."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
  - title: "Audit p521_fe_mul_inner 64-bit d1..d8 shift headroom at magnitude 8"
    question: "In p521/src/curves/secp521r1_field_mul.h:89-155, does a_i << 1 remain strictly below 2^63 when input magnitude is 8 (limb <= 16*(2^58 - 1))?"
    why: "Confirms the 64-bit pre-doubled limb bounds across both native and struct int128 paths."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

In an archived review note on precomputed `ecmult` tables in `rbitcoin-org/libsecp521r1`, lines 34-39 pin `p521/src/precompute_ecmult.c` lines 37-49 under the symbol `p521_ecmult_compute_two_tables`.

## The issue

This discrepancy concerns a wrong-function line-range pin in the archived review note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. At commit `5576d1da62415864b2046e0e208ad63f89d95258`, lines 37-49 of `p521/src/precompute_ecmult.c` define `print_table` (a `fprintf` C-source emitter), NOT `p521_ecmult_compute_two_tables`. The call to `p521_ecmult_compute_two_tables` occurs 15 lines later at line 64 inside `main`, and the function itself is defined in `p521/src/ecmult_compute_table_impl.h`.

## Does it matter

Reviewers or automated pin resolvers following `p521/src/precompute_ecmult.c#L37-L49` to inspect `p521_ecmult_compute_two_tables` land inside an unrelated formatting helper (`print_table`), breaking evidence traceability. The C code itself is unaffected.

## What would fix it

Update the pin at lines 34-39 of the archived review note either to label lines 37-49 as `print_table` or to point at line 64 (and `p521/src/ecmult_compute_table_impl.h`) for `p521_ecmult_compute_two_tables`.

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-084283.md` lines 34-39** pin `p521/src/precompute_ecmult.c` `lines: 37-49` with `symbol: p521_ecmult_compute_two_tables`.
- In `p521/src/precompute_ecmult.c` (blob `fe7c86a5d47240c88d9cd3b3a5b08fa818bf9795`):
  - Line 37: `static void print_table(FILE *fp, const char *name, const p521_ge_storage *table, int size) {`
  - Line 64: `p521_ecmult_compute_two_tables(pre_g, pre_g_261, WINDOW_G, &p521_ge_const_g);`

## Task Answer (`TASK-097564`)

Yes. In `p521/src/curves/secp521r1_field_mul.h:85-97` (blob `4a66ff6175dba981248e69ecb83a2524588b5e70`), at contractual maximum input magnitude 8, every limb `a_i` satisfies `a_i <= 16 * M = 16 * (2^58 - 1) = 2^62 - 16 < 2^62` (and `a_8 <= 16 * (2^57 - 1) < 2^61`). Therefore `d_i = a_i << 1` satisfies `d_i <= 32 * (2^58 - 1) = 2^63 - 32 < 2^63`, strictly below `2^63` (and `UINT64_MAX`), with zero overflow. No defect exists.
