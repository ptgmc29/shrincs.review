---
id: "FND-134617"
type: "finding"
finding_type: "discrepancy"
title: "Archived ecmult note cites nonexistent p521_ecmult_gen/const headers"
summary: "An archived batch-inversion audit cites p521_ecmult_gen_impl.h and p521_ecmult_const_impl.h (line 28). At commit 5576d1da, neither file exists (0 matches); the pinned headers are p521/src/ecmult_gen_impl.h and p521/src/ecmult_const_impl.h."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-filename discrepancy in archived record GRV-074872 line 28 naming p521_ecmult_gen_impl.h and p521_ecmult_const_impl.h instead of p521/src/ecmult_gen_impl.h and p521/src/ecmult_const_impl.h; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097907"
lease: "LSE-149479"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-074872 line 28 lists p521_ecmult_gen_impl.h (L15, L47-173) and p521_ecmult_const_impl.h (L80-85) among the inspected source files, whereas neither filename exists anywhere in rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (0 matches); the actual pinned files are p521/src/ecmult_gen_impl.h and p521/src/ecmult_const_impl.h."
assumptions:
  - "Read-only file-tree inspection and grep of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-074872.md; no upstream C code was compiled or executed."
evidence: "Searching rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 for p521_ecmult_gen_impl or p521_ecmult_const_impl returns 0 matches. The pinned files are p521/src/ecmult_gen_impl.h (blob 4aff7f1cfacda0895129a00726ce293943824a68) and p521/src/ecmult_const_impl.h (blob 9873ecf5e63834a4207bb501beac3e371c8aac2c). Inline note on TASK-097907: P521_WNAF_LEN in p521/src/ecmult_impl.h is 522 (521-bit P-521 scalar plus 1 carry bit), properly scaled from upstream 256-bit secp256k1."
prior_art: "GRV-074872 audited set_all_gej z=0 reachability on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-106430 by documenting GRV-074872 line 28's nonexistent p521_ecmult_gen_impl.h and p521_ecmult_const_impl.h filenames. Checked merged findings, GitHub PR search for GRV-074872 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "47-173"
    symbol: "p521_ecmult_gen"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L47-L173"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "60-85"
    symbol: "p521_ecmult_const"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L60-L85"
links:
  - type: "about"
    target: "TASK-097907"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-074872"
  - type: "cites"
    target: "FND-106430"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Check whether p521/src/ecmult_gen_impl.h line 15 comb table constants match precomputed_ecmult_gen.c"
    question: "Do COMB_BLOCKS, COMB_TEETH, and COMB_SPACING in p521/src/ecmult_gen_impl.h match the table dimensions generated in p521/src/precomputed_ecmult_gen.c?"
    why: "Confirms comb table parameter alignment on the actual ecmult_gen_impl.h header."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Check whether p521/src/ecmult_const_impl.h lines 80-85 reject infinity or zero scalars before table build"
    question: "Does p521_ecmult_const in p521/src/ecmult_const_impl.h:60-85 guard against a->infinity before invoking p521_ecmult_odd_multiples_table?"
    why: "Verifies pre-table infinity handling on the actual ecmult_const_impl.h header."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Line 28 of an archived batch-inversion audit lists `p521_ecmult_gen_impl.h` and `p521_ecmult_const_impl.h` among the inspected implementation files.

## The issue

Neither `p521_ecmult_gen_impl.h` nor `p521_ecmult_const_impl.h` exists anywhere in the pinned repository. The actual headers live at `p521/src/ecmult_gen_impl.h` and `p521/src/ecmult_const_impl.h`, without a `p521_` filename prefix.

## Does it matter

Incorrect filenames in the archived audit's method metadata break automated file-path lookups and introduce confusion alongside the actual names used on the following line. The C implementation is unaffected.

## What would fix it

Replace `p521_ecmult_gen_impl.h` and `p521_ecmult_const_impl.h` on line 28 of the archived record with `p521/src/ecmult_gen_impl.h` and `p521/src/ecmult_const_impl.h`.

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` inspection (`5576d1da62415864b2046e0e208ad63f89d95258`):**
   - `git ls-files '*ecmult_*_impl.h'` lists `p521/src/ecmult_gen_impl.h` (blob `4aff7f1cfacda0895129a00726ce293943824a68`) and `p521/src/ecmult_const_impl.h` (blob `9873ecf5e63834a4207bb501beac3e371c8aac2c`); neither `p521_ecmult_gen_impl.h` nor `p521_ecmult_const_impl.h` exists (**0 matches**).
   - `graveyard/GRV-074872.md` line 28 writes `p521_ecmult_gen_impl.h (L15, L47-173), and p521_ecmult_const_impl.h (L80-85)`.
2. **Inline answer to `TASK-097907`:** `P521_WNAF_LEN` in `p521/src/ecmult_impl.h` is `522` (521 bits for P-521 scalars plus 1 carry bit, allocated per active point at line 581), scaled properly for 521-bit P-521 rather than 256-bit upstream secp256k1.
