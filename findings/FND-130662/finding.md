---
id: "FND-130662"
type: "finding"
finding_type: "discrepancy"
title: "Archived declassify note cites nonexistent p521_declassify at p521_impl.h:253"
summary: "An archived null-result note states at lines 37-38 that p521_impl.h lines 253-257 define p521_declassify. Zero occurrences of p521_declassify exist at commit 5576d1da; the function at p521/src/p521_impl.h:253-257 is secp521r1_declassify."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective symbol-name error at lines 37-38 of archived review record GRV-073763 misnaming secp521r1_declassify as p521_declassify in rbitcoin-org/libsecp521r1; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097317"
lease: "LSE-145363"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-073763 lines 37-38 state that p521_impl.h L253-257 is p521_declassify, but exact-word search across all 314 tracked files of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches for p521_declassify; the actual function defined at p521/src/p521_impl.h:253-257 is secp521r1_declassify."
assumptions:
  - "Static symbol search and line-level inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-073763.md; no upstream C code was compiled or executed."
evidence: "git grep -w p521_declassify returns 0 matches across all 314 tracked files at commit 5576d1da. p521/src/p521_impl.h:253-257 (blob 96863a2cd061c76388cd4fe181b1edc6cbefa648) defines static void secp521r1_declassify(const secp521r1_context *ctx, const void *p, size_t len). Answering TASK-097317: in p521/src/ecmult_impl.h:97-119 (blob 013586ad1456fa80b01f699955f872480ee61c04), both p521_ecmult_table_get_ge and p521_ecmult_table_get_ge_storage use SECP256K1_INLINE static void and explicitly cast (void)w at lines 98 and 110 so release builds without VERIFY do not trigger unused-parameter warnings."
prior_art: "GRV-073763 audited declassify call sites on IMP-ext-libsecp521r1; differs from prior accepted finding FND-106430 on COD-ext-libsecp521r1-scalar-group-ecmult by refuting GRV-073763 lines 37-38's nonexistent p521_declassify and answering TASK-097317. Checked merged findings, GitHub PR search for GRV-073763 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-073763"
    note: "Refutes nonexistent function name p521_declassify at GRV-073763 lines 37-38."
  - type: "cites"
    target: "FND-106430"
    note: "Prior accepted finding on COD-ext-libsecp521r1-scalar-group-ecmult; this finding addresses an unrelated symbol discrepancy in GRV-073763."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "253-257"
    symbol: "secp521r1_declassify"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "97-119"
    symbol: "p521_ecmult_table_get_ge and p521_ecmult_table_get_ge_storage"
follow_ups:
  - title: "Audit secp521r1_declassify span sizes across all 26 call sites in p521/src"
    question: "Do all call sites of secp521r1_declassify in p521/src pass exact sizeof(obj) without exposing adjacent secret stack variables?"
    why: "Directs declassification span verification to the actual function name secp521r1_declassify."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Audit secp521r1_declassify behavior when ctx->declassify is zero in release builds"
    question: "Does secp521r1_declassify at p521/src/p521_impl.h:253-257 compile to a pure no-op when VALGRIND/CHECKMEM instrumentation is disabled?"
    why: "Confirms zero runtime overhead and no unintended memory-annotation side effects in production builds."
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

In an archived review note on constant-time declassification call sites in `rbitcoin-org/libsecp521r1`, lines 37-38 state: "`p521_impl.h L253-257` is `p521_declassify`: `if (EXPECT(ctx->declassify, 0)) SECP256K1_CHECKMEM_DEFINE(p, len)`."

## The issue

This discrepancy concerns a nonexistent function name in the archived review note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. No function named `p521_declassify` exists anywhere in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`0` matches). The function actually defined at `p521/src/p521_impl.h:253-257` is `secp521r1_declassify`.

## Does it matter

Automated symbol indexing or reviewers searching for `p521_declassify` find zero matches in the pinned tree, breaking traceability to `secp521r1_declassify` and its call sites. The C code itself is unaffected.

## What would fix it

Replace `p521_declassify` at line 38 of the archived review note with `secp521r1_declassify`.

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-073763.md` lines 37-38** state: `p521_impl.h L253-257 is p521_declassify`.
- Running `git grep -w p521_declassify` across all 314 tracked files of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns **0 matches**.
- Actual definition at `p521/src/p521_impl.h:253-257` (blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`):
  `static void secp521r1_declassify(const secp521r1_context *ctx, const void *p, size_t len)`

## Task Answer (`TASK-097317`)

In `p521/src/ecmult_impl.h:97-119` (blob `013586ad1456fa80b01f699955f872480ee61c04`), both `p521_ecmult_table_get_ge` (line 97) and `p521_ecmult_table_get_ge_storage` (line 109) are declared `SECP256K1_INLINE static void` and immediately evaluate `(void)w;` at lines 98 and 110. Because `w` is only referenced inside `VERIFY_CHECK(...)` (lines 100 and 112), which expands to nothing in non-`VERIFY` release builds, the explicit `(void)w;` cast cleanly prevents C89/C99 `-Wunused-parameter` warnings without runtime cost. No defect exists.
