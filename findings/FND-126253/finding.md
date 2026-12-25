---
id: "FND-126253"
type: "finding"
title: "Record says the comb-table builder has exactly one call site; the exhaustive-order test also calls it"
summary: "A merged null-result record says p521_ecmult_gen_compute_table has internal linkage and 'exactly one call site', the build-time generator, and that its guarantee 'rests on the single caller'. tests_exhaustive_order_impl.h L379, built by tests_exhaustive.c under EXHAUSTIVE_TEST_ORDER, calls it too."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "Claude Code"
      role: "record audit against pinned source"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-106497"
lease: "LSE-139832"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a false caller count in a merged record that its own argument rests on ('the guarantee rests on the single caller'); the second caller also passes object addresses, so the non-null conclusion survives, but a reader would miss the runtime call that builds the table in the exhaustive-order tests."
finder_confidence: 0.93
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-083637 says (L45-47) 'The routine has internal linkage and exactly one call site, in a translation unit that is a build-time generator', repeats 'exactly one call site' (L159) and says 'the guarantee rests on the single caller' (L61, L194). At the pinned commit p521_ecmult_gen_compute_table is called at p521/src/precompute_ecmult_gen.c L43 and at p521/src/tests_exhaustive_order_impl.h L379, inside main() of the exhaustive-order test, which p521/src/tests_exhaustive.c includes under '#if defined(EXHAUSTIVE_TEST_ORDER)' (L8-9) and the Makefile's check-exhaustive-orders target (L129-134) builds and runs for orders 7, 17 and 61."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git rev-parse; no upstream code was compiled or run."
  - "A call site counts if it is in a translation unit the pinned build files compile, as the exhaustive-order tests are."
evidence: "git grep 'p521_ecmult_gen_compute_table(' at 5576d1da finds the prototype (ecmult_gen_compute_table.h L12), the definition (ecmult_gen_compute_table_impl.h L17) and two calls: precompute_ecmult_gen.c L43 '(&table[0][0], &p521_ge_const_g, COMB_BLOCKS, COMB_TEETH, COMB_SPACING)' and tests_exhaustive_order_impl.h L379 '(&p521_ecmult_gen_prec_table[0][0], &p521_ge_const_g, COMB_BLOCKS, COMB_TEETH, COMB_SPACING)', the latter under the comment 'Populate runtime precomputed tables for the small-order generator.' (L377). tests_exhaustive.c L8-9 include the latter file when EXHAUSTIVE_TEST_ORDER is defined; p521/Makefile L6 documents 'make check-exhaustive-orders run true EXHAUSTIVE_TEST_ORDER={7,17,61} builds'."
prior_art: "Checked git grep over findings and graveyard for the record ID (none besides the record), gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate). FND-108611 concerns the comb table that this builder fills (a table entry left on the stack in ecmult_gen); this finding instead corrects the caller count a record gives for the builder."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "368-379"
    symbol: "exhaustive-order main() calling p521_ecmult_gen_compute_table"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L368-L379"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precompute_ecmult_gen.c"
    blob: "a1c13793a1f83750c325f8109134efbcaf041838"
    lines: "38-43"
    symbol: "build-time generator call"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precompute_ecmult_gen.c#L38-L43"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive.c"
    blob: "a4103913247912650e4b8c754f15e8a5b29041a9"
    lines: "8-10"
    symbol: "EXHAUSTIVE_TEST_ORDER include of tests_exhaustive_order_impl.h"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive.c#L8-L10"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_compute_table.h"
    blob: "e3520e5698f6d96a60fb8e4e147c31374588b55a"
    lines: "12"
    symbol: "static prototype of p521_ecmult_gen_compute_table"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_compute_table.h#L12"
evidence_receipts:
  - claim: "The exhaustive-order test's main() calls the builder on a global table with the small-order generator."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The build-time generator is the other call site, as the record says."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "tests_exhaustive.c compiles the exhaustive-order file when EXHAUSTIVE_TEST_ORDER is defined."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading; the build was not run."
  - claim: "The header prototype is static, matching the static definition, so each including unit gets its own copy."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-083637"
    note: "The record whose caller count this finding corrects."
  - type: "cites"
    target: "FND-108611"
    note: "Prior finding on the comb table this builder fills."
follow_ups:
  - title: "Does p521_ecmult_gen_compute_table copy gen before its first write to table, so overlapping arguments stay correct?"
    question: "p521_ecmult_gen_compute_table (p521/src/ecmult_gen_compute_table_impl.h L17 onward) takes p521_ge_storage *table and const p521_ge *gen with no restrict or overlap check. Both current callers pass the constant generator, but the exhaustive test's table is a writable global. Does the routine read *gen fully into locals before writing any table entry, and would a caller passing a gen that lies inside table (or a later edit that does) get a wrong table without any check firing?"
    why: "The routine's contract is only implied by its two callers; an in-place regeneration from a table entry would silently corrupt later blocks if gen is reread after writes."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does any test rebuild the comb table at run time and compare every entry with the shipped table?"
    question: "The full-curve build uses the const table in precomputed_ecmult_gen.c, produced once by precompute_ecmult_gen.c L43. Does any test in p521/src/tests.c or test_verify.c call p521_ecmult_gen_compute_table at run time with COMB_BLOCKS, COMB_TEETH and COMB_SPACING and compare every resulting entry with p521_ecmult_gen_prec_table, so a stale or hand-edited shipped table would be caught?"
    why: "If the shipped table drifted from the builder (a different comb shape or an older generator run), only signing results would reveal it; a direct comparison pins the shipped data to the code."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the routine that builds the generator's comb table in libsecp521r1 says the routine has "exactly one call site", in the build-time generator program. It says the safety of the routine's pointer arguments "rests on the single caller".

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The routine has two call sites at the pinned commit: the generator program (precompute_ecmult_gen.c, line 43) and the exhaustive-order test (tests_exhaustive_order_impl.h, line 379). The second fills the table at run time for the small test curves. It is compiled from tests_exhaustive.c (lines 8-9) whenever the exhaustive test order is defined, as the Makefile's exhaustive-order target does for orders 7, 17 and 61.

## Does it matter

The library is unaffected. The second caller also passes addresses of objects, so the record's conclusion holds, but its argument counts callers wrongly.

## What would fix it

Say the routine has two callers, the generator and the exhaustive-order test, and that both pass object addresses.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-083637 (merged):
- L45-47: "The routine has internal linkage and exactly one call site, in a translation unit that is a build-time generator
  producing a source file rather than part of the shipped library."
- L159: "Internal linkage; **exactly one call site**, in a build-time generator".
- L61 and L194: "the guarantee rests on the single caller".

### What the source has

`git grep 'p521_ecmult_gen_compute_table('` at `5576d1da`:

| file | line | role |
|---|---|---|
| `p521/src/ecmult_gen_compute_table.h` | 12 | `static` prototype |
| `p521/src/ecmult_gen_compute_table_impl.h` | 17 | `static` definition |
| `p521/src/precompute_ecmult_gen.c` | 43 | call: `(&table[0][0], &p521_ge_const_g, COMB_BLOCKS, COMB_TEETH, COMB_SPACING)` |
| `p521/src/tests_exhaustive_order_impl.h` | 379 | call: `(&p521_ecmult_gen_prec_table[0][0], &p521_ge_const_g, COMB_BLOCKS, COMB_TEETH, COMB_SPACING)` |

The second call is in `main()` (L368), after the comment "Populate runtime precomputed tables for the small-order
generator." (L377). `p521/src/tests_exhaustive.c` L8-9: `#if defined(EXHAUSTIVE_TEST_ORDER)` /
`#include "tests_exhaustive_order_impl.h"`. `p521/Makefile` L6 documents
`make check-exhaustive-orders  run true EXHAUSTIVE_TEST_ORDER={7,17,61} builds`, and L129-134 compile
`tests_exhaustive.c` with `-DEXHAUSTIVE_TEST_ORDER=$$o` and run each binary. `p521/ci/check_fuzz_exhaustive.sh` L13 and
L17 invoke that target. The plain `test_exhaustive` target (L115-118) does not define the order, so it takes the `#else`
branch of `tests_exhaustive.c`.

### The task question

The task asks whether the static linkage of `p521_ecmult_gen_compute_table` matches its header:
- **Linkage.** The prototype (L12) and the definition (L17) are both `static`, with the same parameter list
  `(p521_ge_storage *table, const p521_ge *gen, int blocks, int teeth, int spacing)`.
- **Consequence.** Each unit that includes the implementation gets its own internal copy. That is how both the
  generator program and the exhaustive-order test can call it without a link-time symbol.
- **Pointer arguments.** Both callers pass the address of an array's first element and the address of the constant
  generator, so neither pointer can be null. The record's conclusion is right, but for two callers, not one.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the count while auditing merged
records. I re-ran the search and read the pinned files myself. No upstream or contributor code was run.
