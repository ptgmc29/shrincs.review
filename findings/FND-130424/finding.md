---
id: "FND-130424"
type: "finding"
finding_type: "discrepancy"
title: "Archived field squaring note cites nonexistent p521_fe_cmp"
summary: "An archived null-result note on 32-bit field squaring asserts at line 41 that callers branch on p521_fe_cmp. Zero occurrences exist in libsecp521r1 at commit 5576d1da; actual comparison functions are p521_fe_cmp_var (field.h:92) and p521_fe_equal (field.h:91)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-symbol citation at line 41 of archived review record GRV-083463 that breaks symbol traceability in rbitcoin-org/libsecp521r1; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097236"
lease: "LSE-145063"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-083463 line 41 refers to callers that branch on p521_fe_cmp, but exact-word search across all 314 tracked files of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches for p521_fe_cmp; the actual comparison functions in p521/src/field.h are p521_fe_cmp_var (line 92, aliased to p521_fe_impl_cmp_var at line 58) and p521_fe_equal (line 91)."
assumptions:
  - "Static symbol search and line-level inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-083463.md; no upstream C code was compiled or executed."
evidence: "git grep -w p521_fe_cmp returns 0 matches across all 314 tracked files at commit 5576d1da. Actual functions are p521_fe_equal at p521/src/field.h:91 and p521_fe_cmp_var at p521/src/field.h:92 (macro alias p521_fe_impl_cmp_var at line 58, blob efe0d041af7df28dacd3845e060377612aa9033d). Answering TASK-097236: in p521/src/modinv64_impl.h:502-516 (blob b86d096474e36aac0f0ac0b19f8201af70af7ffb), pre-update VERIFY_CHECKs at lines 505-508 assert -M < f <= M and -M < g < M; at iteration 0 f=M and 0<=g<M satisfy all four bounds, and post-update checks at lines 512-515 re-assert the same invariant for the next iteration."
prior_art: "GRV-083463 audited 32-bit p521_fe_sqr_inner on COD-ext-libsecp521r1-field-safegcd; differs from prior accepted finding FND-107468 on COD-ext-libsecp521r1-field-safegcd by refuting GRV-083463 line 41's nonexistent p521_fe_cmp and answering TASK-097236. Checked merged findings, GitHub PR search for GRV-083463 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-083463"
    note: "Refutes nonexistent function name p521_fe_cmp at GRV-083463 line 41."
  - type: "cites"
    target: "FND-107468"
    note: "Prior accepted finding on COD-ext-libsecp521r1-field-safegcd; this finding addresses an unrelated symbol discrepancy in GRV-083463."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "58-92"
    symbol: "p521_fe_equal and p521_fe_cmp_var"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "502-516"
    symbol: "p521_modinv64"
follow_ups:
  - title: "Audit field_9x58_impl.h p521_fe_impl_cmp_var ordering on unnormalized inputs"
    question: "Does p521_fe_impl_cmp_var in p521/src/field_9x58_impl.h require normalized inputs and do all callers normalize both operands before comparison?"
    why: "Ensures every call site of the actual variable-time comparison function satisfies its normalization precondition in release builds."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
  - title: "Audit p521_fe_equal constant-time mask reduction in field_impl.h"
    question: "Does p521_fe_equal in p521/src/field_impl.h handle aliased pointers and maximum-magnitude field elements without secret-dependent branches?"
    why: "Confirms constant-time equality checking has no hidden normalization or aliasing edge case on high-magnitude inputs."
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

In an archived review note on 32-bit field squaring in `rbitcoin-org/libsecp521r1`, line 41 states that callers "branch on `p521_fe_cmp` with zero or compare against `p`" and therefore rely on normalized squaring outputs being canonical.

## The issue

This discrepancy concerns a nonexistent function name in the archived review note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. No function or macro named `p521_fe_cmp` exists anywhere in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`. The actual field comparison APIs declared in `p521/src/field.h` are `p521_fe_equal` (line 91) and `p521_fe_cmp_var` (line 92, aliased to `p521_fe_impl_cmp_var` at line 58).

## Does it matter

Automated symbol indexing or reviewers searching for `p521_fe_cmp` find zero matches in the pinned tree, breaking traceability to the real comparison helpers. The C code itself is unaffected.

## What would fix it

Replace `p521_fe_cmp` at line 41 of the archived review note with `p521_fe_cmp_var` (or `p521_fe_equal` for constant-time equality checks).

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-083463.md` line 41** states: `why: "Callers that branch on p521_fe_cmp with zero or compare against p rely on normalized outputs being canonical; a non-canonical squaring output would propagate into field inversions and point arithmetic."`
- Running `git grep -w p521_fe_cmp` across all 314 tracked files of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns **0 matches**.
- Actual comparison declarations in `p521/src/field.h` (blob `efe0d041af7df28dacd3845e060377612aa9033d`):
  - Line 58: `#  define p521_fe_cmp_var p521_fe_impl_cmp_var`
  - Line 91: `static int p521_fe_equal(const p521_fe *a, const p521_fe *b);`
  - Line 92: `static int p521_fe_cmp_var(const p521_fe *a, const p521_fe *b);`

## Task Answer (`TASK-097236`)

In `p521/src/modinv64_impl.h:495-516` (blob `b86d096474e36aac0f0ac0b19f8201af70af7ffb`), lines 505-508 assert `-M < f <= M` and `-M < g < M` before `p521_modinv64_update_fg_62(&f, &g, &t)` at line 510. At iteration 0, `f = modinfo->modulus` (`f == M`) and `g = *x` (`0 <= g < M`), satisfying all four bounds; lines 512-515 re-verify the identical four bounds after the update, preserving the invariant inductively across all 22 iterations. No defect exists in lines 505-508.
