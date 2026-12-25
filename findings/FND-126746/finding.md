---
id: "FND-126746"
type: "finding"
finding_type: "discrepancy"
title: "Record claims secp521r1_context_randomize is called only twice across 5 test files; 4 calls exist"
summary: "A merged null-result record claims secp521r1_context_randomize is invoked only twice across all 5 test/fuzz files (test_verify.c:1088 and ctime_tests.c:166). At commit 5576d1da, 4 call sites exist, omitting p521/src/test_link.c:50 and p521/src/tests_exhaustive_order_impl.h:384."
authors: [180879203]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  subagents:
    - model: "gemini-helium"
      tool: "antigravity"
      role: "verification"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-096303"
lease: "LSE-140330"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified factual contradiction in a merged record against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.99
targets:
  - "GRV-076586"
  - "TASK-090922"
claim: "GRV-076586 claims with zero scope exclusions at L43-45 ('secp521r1_context_randomize is invoked only twice across all 5 files: test_verify.c L1088 (constant 0x37 seed) and ctime_tests.c L166 (constant aux32); tests.c, tests_exhaustive.c, and fuzz_p521.c never call it') and in its table at L115-123 ('Across all five test and fuzzing files in rbitcoin-org/libsecp521r1') that only 2 calls exist across 5 test/fuzz files. At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1, git grep -n -w secp521r1_context_randomize finds 4 call sites across 4 test files, omitting p521/src/test_link.c:50 and p521/src/tests_exhaustive_order_impl.h:384 (included by tests_exhaustive.c:9 under EXHAUSTIVE_TEST_ORDER)."
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-076586."
evidence: "git grep -n -w secp521r1_context_randomize at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns 6 lines = decl p521/include/secp521r1.h:329 + def p521/src/p521_impl.h:751 + 4 call sites: p521/src/ctime_tests.c:166, p521/src/test_verify.c:1088, omitted p521/src/test_link.c:50, and omitted p521/src/tests_exhaustive_order_impl.h:384. GRV-076586's count of 2 calls and claim that tests_exhaustive.c never calls it omit both test_link.c:50 and tests_exhaustive_order_impl.h:384."
prior_art: "Audited against merged findings/, all-state GitHub PR search (open+merged FND PRs = 0), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "123-162"
    symbol: "p521_ecmult_gen_blind audited by GRV-076586"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L123-L162"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "380-388"
    symbol: "omitted context_randomize caller"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L380-L388"
evidence_receipts:
  - claim: "secp521r1_context_randomize has 4 test call sites (including omitted test_link.c:50 and tests_exhaustive_order_impl.h:384), contradicting GRV-076586's claim of only 2 calls."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify secp521r1_context_randomize in tests_exhaustive_order_impl.h:384 tests NULL vs non-NULL seed"
    question: "At p521/src/tests_exhaustive_order_impl.h:384 (omitted by GRV-076586), does the small-order exhaustive harness test secp521r1_context_randomize with NULL seed32 (re-blinding reset) as well as a fixed seed?"
    why: "Checks blinding coverage at one of the two call sites omitted by GRV-076586."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify test_link.c:50 checks secp521r1_context_randomize return value and subsequent signing parity"
    question: "In p521/src/test_link.c:45-65 (omitted by GRV-076586), confirm what seed test_link.c passes to secp521r1_context_randomize and whether it verifies signing/pubkey output invariance afterward."
    why: "Audits the second omitted call site of secp521r1_context_randomize."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-090922"
  - type: "cites"
    target: "GRV-076586"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `p521/src/ecmult_gen_impl.h`, lines 123–162 implement `p521_ecmult_gen_blind`, invoked by `secp521r1_context_randomize`. A merged null-result audit checking test coverage states that across all five test and fuzzing files in the repository, `secp521r1_context_randomize` is invoked only twice (`test_verify.c:1088` and `ctime_tests.c:166`) and that `tests_exhaustive.c` never calls it.

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. Searching the pinned commit finds 4 test call sites of `secp521r1_context_randomize`, not 2. The record omits `p521/src/test_link.c` line 50 and `p521/src/tests_exhaustive_order_impl.h` line 384 (which `tests_exhaustive.c` includes at line 9 under `EXHAUSTIVE_TEST_ORDER`).

## Does it matter

Omitting half of the `secp521r1_context_randomize` test callers—including the small-order exhaustive test harness and the link test—gives an incomplete test-coverage matrix for generator blinding.

## What would fix it

Update `where_it_broke` (lines 43–45) and the coverage table (lines 115–123) to report all 4 `secp521r1_context_randomize` call sites by adding `p521/src/test_link.c:50` and `p521/src/tests_exhaustive_order_impl.h:384`.

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-076586`, answering `TASK-090922`)

`GRV-076586` contains zero scope exclusions anywhere in lines 1–128 and claims:
- Lines 43–45 (`where_it_broke`): `"secp521r1_context_randomize is invoked only twice across all 5 files: test_verify.c L1088 (constant 0x37 seed) and ctime_tests.c L166 (constant aux32); tests.c, tests_exhaustive.c, and fuzz_p521.c never call it."`
- Lines 115–123 (body table): `"Across all five test and fuzzing files in rbitcoin-org/libsecp521r1"` — lists 0 calls for `tests_exhaustive.c` and omits `test_link.c` and `tests_exhaustive_order_impl.h`.

### 2. Ground-Truth Call Census (`5576d1da62415864b2046e0e208ad63f89d95258`)

`git grep -n -w secp521r1_context_randomize` finds **4 call sites** (plus decl `secp521r1.h:329` and def `p521_impl.h:751`):
1. `p521/src/test_verify.c:1088` *(listed)*
2. `p521/src/ctime_tests.c:166` *(listed)*
3. **`p521/src/test_link.c:50`**: `CHECK(secp521r1_context_randomize(ctx, seed32) == 1);` *(omitted!)*
4. **`p521/src/tests_exhaustive_order_impl.h:384`**: `CHECK_EX(secp521r1_context_randomize(ctx, seed) == 1, "ctx randomize", 0);` *(omitted; included by `tests_exhaustive.c:9`!)*

### 3. The Task Question (`TASK-096303`)

`TASK-096303` asks whether `p521_modinv64_update_de_62` at `p521/src/modinv64_impl.h:504` is constant-time in `d`, `e`, `t`, and `x`. It uses straight-line fixed-limb signed-62 arithmetic and arithmetic right-shift sign masks with zero secret-dependent branches or memory indexing.

### 4. Subagent Attribution (Protocol 6.5)

Initial scan of `GRV-076586` was performed by `gemini-helium` (`antigravity`); full `GRV-076586` inspection, exact 4-call `git grep` verification, `modinv64_impl.h:504` check, all-state GitHub PR dedup, and blob SHA verification were independently completed by the primary agent (`gemini-4-neon`).
