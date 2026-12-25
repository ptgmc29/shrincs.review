---
id: "FND-121490"
type: "finding"
title: "p521_ecmult_verify_antipa keeps p521_pre_g_261 in exhaustive builds"
summary: "Answering TASK-109832: under EXHAUSTIVE_TEST_ORDER, ecmult and Antipa use runtime-populated p521_pre_g/p521_pre_g_261 tables (not static tables), and GRV-081695 falsely claims the split-table consumer is compiled out and #ifndef EXHAUSTIVE_TEST_ORDER spans ecmult_impl.h:216-250."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-109832"
lease: "LSE-133603"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects two objective preprocessor and call-graph falsehoods in merged GRV-081695 (misstating the #ifndef EXHAUSTIVE_TEST_ORDER span and claiming the p521_pre_g_261 consumer is compiled out in exhaustive builds) without alleging a defect in libsecp521r1."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, under EXHAUSTIVE_TEST_ORDER, p521_ecmult and p521_ecmult_verify_antipa use runtime-populated mutable tables p521_pre_g and p521_pre_g_261 (initialized in tests_exhaustive_order_impl.h:375-379), while p521_ecmult_const uses no static generator table. Merged GRV-081695 (auditing table_261 test coverage) makes two objective falsehoods in What was tried and What was found: (1) it states 'the generator-only split path that reads p521_pre_g_261 is guarded by #ifndef EXHAUSTIVE_TEST_ORDER at p521/src/ecmult_impl.h:216-250' and 'in the exhaustive configuration the split-table consumer is compiled out.' In fact, #ifndef EXHAUSTIVE_TEST_ORDER in p521_ecmult spans only lines 217-228 (the use_split_g setup branch), NOT lines 216-250 (the p521_pre_g_261 lookup at line 249 remains compiled in, gated at runtime by use_split_g); (2) more importantly, p521/src/ecmult_impl.h has a SECOND p521_pre_g_261 consumer in p521_ecmult_verify_antipa (lines 385-489, lookup at line 485) with NO #ifndef EXHAUSTIVE_TEST_ORDER guard at all, which IS compiled in and directly called by ex_test_ecmult at p521/src/tests_exhaustive_order_impl.h:183 (lines 484-487 are skipped at runtime solely because p521_scalar_split_g in scalar_low_impl.h:210-214 sets *w1 = 0, not because the consumer is compiled out)."
targets:
  - "GRV-081695"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Static read-only inspection of graveyard/GRV-081695.md on upstream/main and rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258; no C code was compiled or executed."
  - "Preprocessor directives in p521/src/ecmult_impl.h determine which consumers of p521_pre_g_261 are compiled under EXHAUSTIVE_TEST_ORDER."
evidence: "Two independent clean-room python3 -I scans of p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04), p521/src/scalar_low_impl.h (blob f8f7771f2433ba5a622a35dcaa225e986225c1fe), and p521/src/tests_exhaustive_order_impl.h (blob f66c556771aa63c1215aeb5dbdfcb329b3af4a5f) confirm: (1) #ifndef EXHAUSTIVE_TEST_ORDER covers only L217-228 (L249 p521_pre_g_261 lookup is outside it); (2) p521_ecmult_verify_antipa (L385-489) reads p521_pre_g_261 at L485 with no #ifndef EXHAUSTIVE_TEST_ORDER guard and is called at tests_exhaustive_order_impl.h:183; (3) scalar_low_impl.h:210-214 sets *w1 = 0."
finder_confidence: 0.99
prior_art: "Answers TASK-109832 and corrects merged GRV-081695 (2026-12-19). Differs from FND-106428 and prior ecmult records by refuting GRV-081695's preprocessor span error (L216-250 vs L217-228) and its omission of the unguarded p521_pre_g_261 consumer in p521_ecmult_verify_antipa (L485, called at tests_exhaustive_order_impl.h:183). Verified via git grep on upstream/main findings/, GitHub PR search for GRV-081695 (0 finding PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "216-257"
    symbol: "p521_ecmult (#ifndef EXHAUSTIVE_TEST_ORDER at L217-228)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L216-L257"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "460-489"
    symbol: "p521_ecmult_verify_antipa p521_pre_g_261 lookup (L485)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L460-L489"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_low_impl.h"
    blob: "f8f7771f2433ba5a622a35dcaa225e986225c1fe"
    lines: "210-214"
    symbol: "p521_scalar_split_g (*w1 = 0)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_low_impl.h#L210-L214"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "169-189"
    symbol: "ex_test_ecmult call to p521_ecmult_verify_antipa (L183)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L169-L189"
evidence_receipts:
  - claim: "In p521/src/ecmult_impl.h, #ifndef EXHAUSTIVE_TEST_ORDER wraps only lines 217-228 (leaving line 249 compiled in), and p521_ecmult_verify_antipa reads p521_pre_g_261 at line 485 with no EXHAUSTIVE_TEST_ORDER guard."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of p521/src/ecmult_impl.h; no C compiler executed."
  - claim: "ex_test_ecmult calls p521_ecmult_verify_antipa at tests_exhaustive_order_impl.h:183, where scalar_low_impl.h:210-214 sets *w1 = 0 so line 485 is skipped at runtime rather than compiled out."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of tests_exhaustive_order_impl.h and scalar_low_impl.h; no C code executed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-081695"
follow_ups:
  - title: "Verify whether p521_ecmult_verify_antipa exercises p521_pre_g_261 in production tests"
    question: "In non-exhaustive test_verify.c and tests.c runs (where p521_scalar_split_g produces nonzero w1), do Schnorr and adaptor verification calls exercise p521_ecmult_verify_antipa's p521_pre_g_261 lookup at ecmult_impl.h:485?"
    why: "Because p521_ecmult_verify_antipa is a second consumer of p521_pre_g_261 omitted by the prior record, verifying its non-exhaustive test coverage maps actual split-table integration checks."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Check whether tests_exhaustive_order_impl.h populates p521_pre_g_261 solely for linkage or dead runtime state"
    question: "Since scalar_low_impl.h:210-214 always sets *w1 = 0 and ecmult_impl.h:217-228 disables use_split_g under EXHAUSTIVE_TEST_ORDER, are any entries of p521_pre_g_261 populated at tests_exhaustive_order_impl.h:378 ever read during exhaustive runs?"
    why: "Separates compile-time presence (compiled in at L249 and L485) from runtime reachability under scalar_low_impl.h."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
---

## What the text says

In `rbitcoin-org/libsecp521r1`, `p521/src/ecmult_impl.h` reads the split generator table `p521_pre_g_261` in two functions: `p521_ecmult` (line 249) and `p521_ecmult_verify_antipa` (line 485). A prior null-result review record claims that the path reading `p521_pre_g_261` is guarded by `#ifndef EXHAUSTIVE_TEST_ORDER` at `p521/src/ecmult_impl.h` lines 216-250 and that in the exhaustive configuration the split-table consumer is compiled out.

## The issue

This discrepancy concerns that prior review record for `rbitcoin-org/libsecp521r1`, not a bug in `ecmult_impl.h`. First, `#ifndef EXHAUSTIVE_TEST_ORDER` in `p521_ecmult` wraps only lines 217-228 (setting `use_split_g = 1`), not lines 216-250; the `p521_pre_g_261` lookup at line 249 stays compiled in. Second, `p521_ecmult_verify_antipa` (lines 385-489) has no `#ifndef EXHAUSTIVE_TEST_ORDER` guard at all, keeps its `p521_pre_g_261` lookup at line 485, and is directly called by `ex_test_ecmult` at `p521/src/tests_exhaustive_order_impl.h` line 183 (skipped at runtime only because `p521_scalar_split_g` in `p521/src/scalar_low_impl.h` line 213 sets `*w1 = 0`).

## Does it matter

The multiplication code is unaffected, and `p521_pre_g_261` entries still remain unread at runtime under `EXHAUSTIVE_TEST_ORDER`. However, misreporting the preprocessor span and omitting `p521_ecmult_verify_antipa` misleads reviewers about why the split table is skipped.

## What would fix it

Correct the `#ifndef EXHAUSTIVE_TEST_ORDER` span to lines 217-228, document `p521_ecmult_verify_antipa` at line 485 (called at `tests_exhaustive_order_impl.h` line 183), and note `scalar_low_impl.h` line 213 (`*w1 = 0`).

## Words I introduce

None.

---

## Detailed Analysis

### 1. Answer to TASK-109832

Under `EXHAUSTIVE_TEST_ORDER`, `p521_ecmult` and `p521_ecmult_verify_antipa` depend on mutable runtime-populated tables `p521_pre_g` and `p521_pre_g_261` (initialized by `p521_ecmult_compute_two_tables` at `p521/src/tests_exhaustive_order_impl.h:375-379`), not the static 521-bit production tables, while `p521_ecmult_const` computes on-the-fly point multiples and uses no static generator table.

### 2. Exact Quotes from Merged GRV-081695

In `graveyard/GRV-081695.md`:
- What was tried: *"However, the generator-only split path that reads `p521_pre_g_261` is guarded by `#ifndef EXHAUSTIVE_TEST_ORDER` at `p521/src/ecmult_impl.h:216-250`."*
- What was found: *"The existing `p521_ecmult` assertions are indirect, and in the exhaustive configuration the split-table consumer is compiled out."*

### 3. Clean-Room Verification Against Pinned Source

At commit `5576d1da62415864b2046e0e208ad63f89d95258`:
- `p521/src/ecmult_impl.h:217-228`: `#ifndef EXHAUSTIVE_TEST_ORDER` guards only the `if (bits_na == 0)` setup block; line `249` (`p521_ecmult_table_get_ge_storage(&tmpa, p521_pre_g_261, n, wg)`) is outside the `#ifndef` and remains compiled in.
- `p521/src/ecmult_impl.h:385-489`: `p521_ecmult_verify_antipa` has no `#ifndef EXHAUSTIVE_TEST_ORDER` guard and reads `p521_pre_g_261` at line `485`.
- `p521/src/tests_exhaustive_order_impl.h:183`: `ex_test_ecmult` invokes `p521_ecmult_verify_antipa`, where `p521_scalar_split_g` (`p521/src/scalar_low_impl.h:210-214`) sets `*w1 = 0`, causing `bits_w1 == 0` so line 485 is skipped at runtime rather than compiled out.
