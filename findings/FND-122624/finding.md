---
id: "FND-122624"
type: "finding"
finding_type: "discrepancy"
title: "Archived Strauss-batch note cites wrong symbol test_ecmult_multi in p521/src/tests_exhaustive.c"
summary: "An archived note on libsecp521r1 labels p521/src/tests_exhaustive.c lines 140-160 as test_ecmult_multi, which does not exist in p521/ (it is a secp256k1 function in root src/tests.c:4962); lines 140-160 of p521/src/tests_exhaustive.c belong to test_ecmult_multi_scratch (line 56)."
claimed_severity: "informational"
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-085799"
lease: "LSE-135132"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-081009 labels p521/src/tests_exhaustive.c lines 140-160 as symbol test_ecmult_multi in pins[2]; test_ecmult_multi does not exist anywhere in p521/ (it is an upstream secp256k1 function in root src/tests.c:4962), and lines 140-160 of p521/src/tests_exhaustive.c belong to static void test_ecmult_multi_scratch(const secp521r1_context *ctx) (line 56)."
assumptions: "Static symbol search and line-level inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 (p521/src/tests_exhaustive.c blob a4103913247912650e4b8c754f15e8a5b29041a9, p521/src/field_9x58_impl.h blob 9add48b40288726187fb58d64249f0a3587b246b) and graveyard/GRV-081009.md; no upstream code was compiled or executed."
evidence: "git grep -w test_ecmult_multi matches only root src/tests.c (secp256k1, line 4962), with 0 matches in p521/src/tests_exhaustive.c or anywhere under p521/. In p521/src/tests_exhaustive.c (322 lines), line 56 defines static void test_ecmult_multi_scratch(const secp521r1_context *ctx), enclosing lines 140-160. For TASK-085799, p521_fe_impl_normalize (p521/src/field_9x58_impl.h:43-82) takes a single pointer r, loads r->n[0..8] into local scalars t0..t8 (L44-45), and writes back at L80-81, so in-place update is sound, though t0..t8 are not explicitly zeroed before return."
prior_art: "GRV-081009 audited p521_ecmult_strauss_batch on COD-ext-libsecp521r1-scalar-group-ecmult citing FND-108185 and FND-107698; this discrepancy finding corrects GRV-081009's misattributed symbol test_ecmult_multi in p521/src/tests_exhaustive.c and also answers TASK-085799 on p521_fe_impl_normalize."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-081009"
    note: "Refutes GRV-081009's misattributed symbol test_ecmult_multi on p521/src/tests_exhaustive.c lines 140-160."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive.c"
    blob: "a4103913247912650e4b8c754f15e8a5b29041a9"
    lines: "56-162"
    symbol: "test_ecmult_multi_scratch"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive.c#L56-L162"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "43-82"
    symbol: "p521_fe_impl_normalize"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L43-L82"
follow_ups:
  - title: "Verify p521_fe_impl_normalize on the 21x25 backend mirrors 9x58 in-place register-local behavior"
    question: "In p521/src/field_21x25_impl.h, does p521_fe_impl_normalize read all 21 limbs into local temporaries before writing back to r->n, preserving in-place soundness?"
    why: "Confirms both field backends follow the same in-place normalization contract."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Check whether test_ecmult_multi_scratch verifies scratch checkpoint restoration on every failure index"
    question: "In p521/src/tests_exhaustive.c lines 151-164 inside test_ecmult_multi_scratch, does callback failure at fail_idx = 4 cover both first-chunk and multi-chunk rollback paths in p521_ecmult_strauss_batch?"
    why: "Confirms scratch memory leaks cannot occur on mid-batch callback failures."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

In an archived review note on `p521_ecmult_strauss_batch` in `rbitcoin-org/libsecp521r1`, the third source citation points to `p521/src/tests_exhaustive.c`, lines 140-160, and labels that range as `test_ecmult_multi`.

## The issue

This discrepancy is about an archived review note on `rbitcoin-org/libsecp521r1`, not about the SHRINCS scheme itself. The function `test_ecmult_multi` does not exist in `p521/src/tests_exhaustive.c` or anywhere under `p521/` at commit `5576d1da62415864b2046e0e208ad63f89d95258`; it is an upstream secp256k1 test function defined in root `src/tests.c` at line 4962. In `p521/src/tests_exhaustive.c`, lines 140-160 belong to `test_ecmult_multi_scratch`, which is defined at line 56.

## Does it matter

Automated symbol searches for `test_ecmult_multi` resolve to the wrong curve's test suite (`secp256k1` in `src/tests.c`) rather than the P-521 exhaustive multi-multiplication test. The P-521 test code itself is unaffected; this is purely a symbol-naming error in the archived note.

## What would fix it

Replace `test_ecmult_multi` with `test_ecmult_multi_scratch` in the archived note's citation for `p521/src/tests_exhaustive.c`, lines 140-160.

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

### 1. Exact Quote from `GRV-081009`

In `graveyard/GRV-081009.md` (`TASK-094089`), `pins[2]` records:

```yaml
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive.c"
    blob: "a4103913247912650e4b8c754f15e8a5b29041a9"
    lines: "140-160"
    symbol: "test_ecmult_multi"
```

### 2. Actual Pinned Source in `p521/src/tests_exhaustive.c`

At `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`:

- `git grep -w test_ecmult_multi` matches only root `src/tests.c:4962` (secp256k1), with **0 matches** in `p521/src/tests_exhaustive.c` or anywhere under `p521/`.
- Lines 140-160 of `p521/src/tests_exhaustive.c` (322 lines) lie inside `test_ecmult_multi_scratch` (defined at line 56):

```c
 56: static void test_ecmult_multi_scratch(const secp521r1_context *ctx) {
...
140:             CHECK(p521_ecmult_multi_var(&ctx->error_callback, NULL, &got_null, gp, ex_multi_cb, &cbdata, n) == 1);
```

### 3. Direct Verification of `TASK-085799` Question

For `TASK-085799` ("Does `p521_fe_impl_normalize` (lines 43-82) preserve in-place aliasing soundness while avoiding unnecessary stack leakage of `t0..t8`?"): In `p521/src/field_9x58_impl.h:43-82`, `p521_fe_impl_normalize(p521_fe *r)` takes a single pointer `r`, loads all nine limbs into local `uint64_t` scalars `t0..t8` at lines 44-45, performs both carry passes purely on locals, and writes back to `r->n[0..8]` at lines 80-81, so in-place update is completely aliasing-sound. On stack leakage, `t0..t8` are un-wiped local scalars (typically register-allocated at `-O2`, though if spilled to stack under register pressure or `-O0`, `p521_fe_impl_normalize` does not explicitly clear them).

### 4. Clean-Room Verification Script

```sh
python3 -I -c '
import re
te = open("p521/src/tests_exhaustive.c").read()
assert not re.search(r"\btest_ecmult_multi\b", te)
assert "static void test_ecmult_multi_scratch(" in te.splitlines()[55]
f = open("p521/src/field_9x58_impl.h").read().splitlines()
assert "uint64_t t0 = r->n[0]" in f[43]
assert "r->n[8] = t8;" in f[80]
print("VERIFIED: test_ecmult_multi absent from p521/src/tests_exhaustive.c; L140-160 in test_ecmult_multi_scratch")
'
```
