---
id: "FND-132341"
type: "finding"
finding_type: "discrepancy"
title: "Archived field-zero note cites nonexistent test_field in p521/src/tests.c"
summary: "An archived p521_fe_is_zero caller table cites function test_field in p521/src/tests.c at lines 60, 104, 105, and 106. At commit 5576d1da test_field has 0 matches anywhere in p521/; lines 161, 194, and 198 of p521/src/tests.c belong to run_field_tests (line 44)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-function citation repeated in both pin metadata (line 60) and caller table prose (lines 104-106) of archived review record GRV-081723 (test_field has 0 matches; actual function is run_field_tests at p521/src/tests.c:44); no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097636"
lease: "LSE-147161"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-081723 lines 60 and 104-106 attribute p521/src/tests.c lines 161, 194, and 198 to a function named test_field, whereas at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 test_field has 0 matches anywhere in p521/; those lines reside inside static void run_field_tests(void) defined at p521/src/tests.c:44."
assumptions:
  - "Static symbol search and read-only line inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-081723.md; no upstream C code was compiled or executed."
evidence: "Git grep for test_field under p521/ at 5576d1da returns 0 matches; lines 161, 194, and 198 of p521/src/tests.c (blob d6e5dcc2728174aebed50d5a26c335980b8f4d4a) sit inside static void run_field_tests(void) starting at line 44. Answering TASK-097636: for the variable-time functions in p521/src/ecmult.h (p521_ecmult at L15, p521_ecmult_verify_antipa at L19, p521_ecmult_multi_var at L27, blob 122c2f78a136d48dc41e77c589f217bdfdd2a9a0), all verification and batch callers operate on public scalars except the known secp521r1_keypair_tweak_add(secp521r1_context_static, ...) fallback into p521_eckey_pubkey_tweak_add -> p521_ecmult, which is already tracked in accepted finding FND-106428."
prior_art: "GRV-081723 audited p521_fe_is_zero callers on IMP-ext-libsecp521r1; differs from prior accepted findings FND-106430 (COD-ext-libsecp521r1-scalar-group-ecmult) and FND-106428 by refuting GRV-081723's nonexistent test_field citation and answering TASK-097636. Checked merged findings, GitHub PR search for GRV-081723 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-081723"
    note: "Refutes nonexistent function name test_field at GRV-081723 lines 60 and 104-106 (actual function is run_field_tests at p521/src/tests.c:44)."
  - type: "cites"
    target: "FND-106430"
    note: "Prior accepted finding on COD-ext-libsecp521r1-scalar-group-ecmult; this finding addresses an unrelated test-function citation discrepancy in GRV-081723."
  - type: "cites"
    target: "FND-106428"
    note: "Prior accepted finding documenting the static-context keypair_tweak_add fallback into variable-time p521_ecmult referenced in TASK-097636."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "44-50"
    symbol: "run_field_tests (actual function name)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "154-162"
    symbol: "run_field_tests p521_fe_is_zero check at L161"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult.h"
    blob: "122c2f78a136d48dc41e77c589f217bdfdd2a9a0"
    lines: "14-27"
    symbol: "p521_ecmult, p521_ecmult_verify_antipa, p521_ecmult_multi_var"
follow_ups:
  - title: "Audit run_field_tests in p521/src/tests.c:44-210 for unnormalized inputs to p521_fe_is_zero"
    question: "Does run_field_tests in p521/src/tests.c:44-210 ensure every operand passed to p521_fe_is_zero (L161, L194, L198) is strictly normalized beforehand?"
    why: "Directs test-caller verification to the actual function run_field_tests in p521/src/tests.c."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Verify p521_ecmult_multi_var callers in p521/src/ are restricted exclusively to public verification points"
    question: "Do all callers of p521_ecmult_multi_var (p521/src/ecmult.h:27) operate exclusively on public verification scalars and points without touching secret keys?"
    why: "Completes the caller-isolation audit for p521/src/ecmult.h variable-time entrypoints raised in TASK-097636."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

In an archived null-result note auditing every `p521_fe_is_zero` caller in `rbitcoin-org/libsecp521r1`, both the pin metadata (line 60) and three rows of the caller table (lines 104-106) attribute `p521/src/tests.c` lines `161`, `194`, and `198` to a function named `test_field`.

## The issue

This discrepancy is an objective nonexistent-function citation in the archived note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. At pinned commit `5576d1da62415864b2046e0e208ad63f89d95258`, `test_field` has **0 matches** anywhere under `p521/`. Lines `161`, `194`, and `198` of `p521/src/tests.c` sit inside `static void run_field_tests(void)` defined at line `44`.

## Does it matter

Citing `test_field` across the caller census table breaks exact symbol lookup in `p521/src/tests.c` alongside valid function names (`secp521r1_pubkey_load`, `random_fe_non_zero`) in adjacent rows of the same table. The C code itself is unaffected.

## What would fix it

Replace `test_field` with `run_field_tests` at lines 60, 104, 105, and 106 of the archived note.

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-081723.md` lines 60 and 104-106** name `test_field` as the enclosing function for `p521/src/tests.c:161, 194, 198`.
- `git grep test_field -- p521/` returns **0 matches**; `p521/src/tests.c:44` (blob `d6e5dcc2`) defines `static void run_field_tests(void)`.

## Task Answer (`TASK-097636`)

Not completely: while `p521_ecmult_verify_antipa` (`ecmult.h:19`, called at `p521_impl.h:872`) and `p521_ecmult_multi_var` (`ecmult.h:27`) operate solely on public verification inputs, `p521_ecmult` (`ecmult.h:15`) is reachable from `p521_eckey_pubkey_tweak_add` (`eckey_impl.h:116`), which in turn is called on a secret-tweak fallback when `secp521r1_keypair_tweak_add` is invoked with `secp521r1_context_static` — an already-documented finding tracked in `FND-106428`.
