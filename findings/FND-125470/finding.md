---
id: "FND-125470"
type: "finding"
title: "Audit record says no CI step regenerates the exhaustive-group header; check_repro.sh regenerates and diffs it"
summary: "A merged null-result record says no build or test regenerates p521_exhaustive_groups.h and compares it byte-for-byte, so a swapped valid generator would pass. p521/ci/check_repro.sh step 4 reruns gen_exhaustive_groups.py and fails on any git change under p521/src/curves; two CI workflows run it."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "screened merged records for candidate errors"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-107823"
lease: "LSE-138956"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml (definitions.informational): a concrete test-coverage documentation defect. The only gap GRV-078121 reports (its where_it_broke and its first follow-up) is a byte-for-byte regeneration check that already exists and runs in CI, so readers would plan work that is done and misjudge how a replaced generator would be caught. No runtime defect in libsecp521r1 is claimed."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/ci/check_repro.sh (set -euo pipefail, line 5) step 4 (lines 27-38) runs python3 p521/tools/gen_exhaustive_groups.py (line 32), which writes p521/src/curves/p521_exhaustive_groups.h (generator line 23), and then exits 1 if git status --porcelain reports any change under p521/src/curves or p521/src/testdata. .github/workflows/p521-bench.yml runs it with STRICT_CI=1 on push and pull_request touching p521/** (lines 3-13, 40-42), and .github/workflows/ci.yml runs it in job p521_checks_debian (line 977). Merged GRV-078121 says in where_it_broke that 'only a direct CI byte-comparison target is absent', and in its body that 'no checked build or test reference regenerates the header and compares it byte-for-byte', so a coordinated replacement by another valid subgroup generator could pass. Its byte-for-byte reproduction and test tracing are otherwise correct."
targets:
  - "GRV-078121"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Static read-only inspection of graveyard/GRV-078121.md on upstream/main and of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream or contributor code, including gen_exhaustive_groups.py, was compiled or executed."
evidence: "Source reading of p521/ci/check_repro.sh:1-45, p521/tools/gen_exhaustive_groups.py:15-23 and 89-205, .github/workflows/p521-bench.yml:1-45 and .github/workflows/ci.yml:965-977. Own python3 -I check of the header (sha256 aa5fe17c...a3, as in the record): for orders 7, 17 and 61 the 9x58 and 21x25 limb macros decode to the same integers below p, each (GX, GY) satisfies y^2 = x^3 - 3x + B mod 2^521 - 1, and r*G is infinity with no earlier multiple at infinity. Own recomputation of the generator's Cornacchia step for D = -187: -187 is a square mod p, 187 divides 4p - t^2 with a square quotient, and 17 and 61 both divide p + 1 - t."
finder_confidence: 0.97
prior_art: "Answers TASK-107823 and corrects merged GRV-078121 (answering TASK-094432). GRV-077590, a prior hold on this target, already found a different p521 generator enforced by CI; merged FND-120397 corrected a record that said check_repro.sh and the workflows were absent. This finding differs: GRV-078121 knows the generator but says no step compares its output, and step 4 of the same script does. Checked git grep for GRV-078121 under findings/ on upstream/main (no match), GitHub PR search for GRV-078121 in shrincsnet/shrincs.review (only PR 93327, which added the record) and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/p521_exhaustive_groups.h"
    blob: "82c891fe0b1266e7ca4f6e94e6197c7c9c3818aa"
    lines: "1-66"
    symbol: "generated P521_EXHAUSTIVE_B/GX/GY limb macros for orders 7, 17, 61"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/p521_exhaustive_groups.h#L1-L66"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive.c"
    blob: "a4103913247912650e4b8c754f15e8a5b29041a9"
    lines: "181-205"
    symbol: "full-order loop: ecmult checked for i*G only; -i*G checks ecmult_gen and ecmult_const"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive.c#L181-L205"
evidence_receipts:
  - claim: "The header's constants are consistent: both encodings agree, each G is on its curve and has the stated prime order."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Own Python check of the checked-in values; the generator was not run."
  - claim: "check_repro.sh step 4 regenerates the header and fails on any difference, and CI runs it."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "check_repro.sh and the workflow files are not registered pin paths; cited by path and line at the same commit in the body. CI runs were not observed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-078121"
    note: "Merged null-result record that says no step regenerates and byte-compares the exhaustive-group header."
  - type: "cites"
    target: "GRV-077590"
    note: "Prior hold that found a different p521 generator enforced by CI."
  - type: "cites"
    target: "FND-120397"
    note: "Earlier correction about check_repro.sh and the workflows being present."
follow_ups:
  - title: "Does find_d187_curve accept the D = -187 curve after checking one point against p + 1 - t instead of proving the order?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, find_d187_curve (p521/tools/gen_exhaustive_groups.py:89-131) takes the first small x whose point is killed by p + 1 - t as proof that the candidate curve has that order. Is a single such point enough, by the Hasse bound and that point's order, to rule out the curve of order p + 1 + t or a wrong j-invariant root, and would the script fail loudly if it were not?"
    why: "The script chooses the curve that orders 17 and 61 are taken from; if the one-point test can accept a wrong curve, a future edit could emit a header whose subgroups are not the ones the tests assume."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "tests_exhaustive.c checks p521_ecmult on i*G but not (n - i)*G; does any test run ecmult's G path on scalars near n?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, the full-order loop in p521/src/tests_exhaustive.c:181-205 compares p521_ecmult(&r_var, NULL, NULL, &s) with i*G for i = 1..64, but for the negated scalars n - i it checks only p521_ecmult_gen and p521_ecmult_const. Does any other test in tests.c or test_verify.c call p521_ecmult with a generator scalar near n (including its generator-only split into 261-bit halves) and compare with an independent result?"
    why: "Scalars near n set the top bits that the split and window code handle; an error there would leave the small-scalar checks passing."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result audit record on libsecp521r1's small test-group header says the header matches its Python generator byte for byte, but no build or test step regenerates it and compares the bytes. So a hand edit that swaps in another valid generator could pass.

## The issue

This concerns an audit record on the libsecp521r1 P-521 library, not the SHRINCS scheme. The library's reproducibility script, p521/ci/check_repro.sh, reruns that generator in step 4 (line 32) and stops with an error if any file under p521/src/curves changed (lines 34-38). Two continuous-integration workflows run the script (.github/workflows/p521-bench.yml, lines 40-42; .github/workflows/ci.yml, line 977).

## Does it matter

The only gap the record reports is already closed, so a reader would ask for work that exists and would wrongly think a swapped generator could go unnoticed.

## What would fix it

State that check_repro.sh step 4 regenerates and compares the header in continuous integration, and drop the follow-up asking for it.

## Words I introduce

None.

## Verification

### 1. Answer to TASK-107823

Yes, by construction and by check. `p521/tools/gen_exhaustive_groups.py` imports only `math`, `os`, `sys` and `reference` (lines 15-21); it uses no randomness, clock or environment input. Its searches run over fixed ranges (`x` in 1..199 and 1..499), `seen` is used only for membership tests, and the output is assembled from a fixed list and written once (lines 176-199). The same Python therefore always writes the same 66 lines. I did not run it. Instead:

- `sha256sum p521/src/curves/p521_exhaustive_groups.h` = `aa5fe17c7b40159e2ceceae38b69cf21b65cd43d7b775b70935ecb231ee542a3`, the value GRV-078121 reports for its independent reconstruction.
- My `python3 -I` check of the checked-in values: for orders 7, 17 and 61, the `SECP256K1_WIDEMUL_INT128` (9 x 58-bit) and 21 x 25-bit macros for B, GX and GY decode to the same integer below 2^521 - 1. Each G is on y^2 = x^3 - 3x + B. Adding G to itself reaches infinity exactly at r·G.
- Recomputing the generator's Cornacchia step for D = -187 (lines 89-103): -187 is a square mod p, 187 divides 4p - t^2 with a square quotient, and 17 and 61 divide p + 1 - t.

CI enforces the byte-for-byte match: `p521/ci/check_repro.sh` runs under `set -euo pipefail` (line 5). Step 4 (lines 27-38) runs the five Python generators, including `gen_exhaustive_groups.py` at line 32, then `git status --porcelain -- p521/src/curves p521/src/testdata`, and exits 1 with a diff if anything changed. `.github/workflows/p521-bench.yml` triggers on `push` to `master` and `pull_request` with paths `p521/**` (lines 3-13) and runs `STRICT_CI=1 bash p521/ci/check_repro.sh` for gcc (lines 40-42). `.github/workflows/ci.yml:977` runs the same script in job `p521_checks_debian`.

### 2. The exact discrepancy in GRV-078121

`graveyard/GRV-078121.md` (answering `TASK-094432`):

- `where_it_broke`: "No byte mismatch or failed order invariant was established; only a direct CI byte-comparison target is absent."
- body, What was found: "no checked build or test reference regenerates the header and compares it byte-for-byte ... Consequently, a coordinated replacement by another valid subgroup g[enerator] ..." could pass.
- first follow-up: "Should CI regenerate p521_exhaustive_groups.h and require byte-identical output?"

Step 4 of `check_repro.sh` does exactly that, and both workflows above run it. A swapped generator committed to the header without a matching generator change would fail the `git status` check. The record's reproduction (same SHA-256 as mine), its line tracing into `group_impl.h` and the exhaustive tests are correct.

The candidate was first flagged by a screening subagent (same model) given the merged records and the pinned source; I re-read check_repro.sh, the generator and both workflows and wrote the header check myself, and agree. Nothing upstream was compiled or run.
