---
id: "FND-131380"
type: "finding"
title: "p521_modinv64_jacobi_var and p521_modinv32_jacobi_var do not exist"
summary: "TASK-089322: p521_ge_impl_set_gej_var (group_impl.h:131-145) omits secp521r1_declassify by design as a public-only _var internal helper. Merged GRV-076406 L48-54 cites nonexistent p521_modinv64_jacobi_var (3x) and p521_modinv32_jacobi_var (real: p521_jacobi64_maybe_var and p521_jacobi32_maybe_var)."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-089322"
lease: "LSE-146216"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects two nonexistent Jacobi symbol names cited four times in merged GRV-076406 without alleging a defect in libsecp521r1."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_ge_impl_set_gej_var (p521/src/group_impl.h:131-145) intentionally omits secp521r1_declassify before branching on p521_gej_is_infinity(a) at line 133 because it is a static variable-time helper taking no ctx and accepting only public or already-declassified points. Merged GRV-076406 follow_ups lines 48, 49, and 54 cite nonexistent p521_modinv64_jacobi_var (3x) and p521_modinv32_jacobi_var (1x); repo-wide grep returns 0 matches for both, and the real functions are p521_jacobi64_maybe_var (modinv64_impl.h:622) and p521_jacobi32_maybe_var (modinv32_impl.h:506)."
targets:
  - "GRV-076406"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Static read-only inspection of graveyard/GRV-076406.md on upstream/main and manifest-pinned blobs of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository C code was compiled or executed."
evidence: "Static read of group_impl.h:131-145 confirms _var public-only contract without ctx/declassify. Repo-wide git grep finds 0 matches for p521_modinv64_jacobi_var and p521_modinv32_jacobi_var; modinv64_impl.h:622 and modinv32_impl.h:506 define p521_jacobi64_maybe_var and p521_jacobi32_maybe_var."
finder_confidence: 0.99
prior_art: "Answers TASK-089322 and corrects merged GRV-076406 (2026-12-19). Extends prior COD-ext-libsecp521r1-scalar-group-ecmult work (FND-106430). Verified via git grep on upstream/main findings/, GitHub PR search for GRV-076406, and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "131-145"
    symbol: "p521_ge_impl_set_gej_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L131-L145"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "622-630"
    symbol: "p521_jacobi64_maybe_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L622-L630"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "506-515"
    symbol: "p521_jacobi32_maybe_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L506-L515"
evidence_receipts:
  - claim: "p521_ge_impl_set_gej_var (group_impl.h:131-145) branches directly on p521_gej_is_infinity(a) without secp521r1_declassify as a public-only _var helper."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read of manifest-pinned blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7; no code built or run."
  - claim: "p521_modinv64_jacobi_var and p521_modinv32_jacobi_var have 0 matches; real functions are p521_jacobi64_maybe_var (L622) and p521_jacobi32_maybe_var (L506)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read and repo-wide grep at commit 5576d1da62415864b2046e0e208ad63f89d95258; no code built or run."
links:
  - type: "cites"
    target: "GRV-076406"
    note: "Target merged graveyard record corrected by this discrepancy"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-106430"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult"
follow_ups:
  - title: "Does p521_jacobi64_maybe_var return zero on x == 0 or non-convergence past P521_JACOBI64_ITERATIONS?"
    question: "In p521/src/modinv64_impl.h lines 622-683, verify that p521_jacobi64_maybe_var returns 0 both when input x == 0 and when the posdivsteps loop exceeds P521_JACOBI64_ITERATIONS."
    why: "Clarifies the exact semantics of a 0 return from 64-bit SafeGCD Jacobi evaluation."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_fe_is_square_var fall back to exponentiation when p521_jacobi64_maybe_var returns zero?"
    question: "In p521/src/field_9x58_impl.h, check how p521_fe_is_square_var handles a 0 return from p521_jacobi64_maybe_var and whether x == 0 vs non-convergence are distinguished properly."
    why: "Ensures quadratic-residue decisions remain exact when p521_jacobi64_maybe_var returns 0."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `p521/src/group_impl.h` lines 131-145, `p521_ge_impl_set_gej_var` branches directly on `if (p521_gej_is_infinity(a))` at line 133 and calls `p521_fe_inv_var` at line 138 without a `secp521r1_declassify` call. Separately, an earlier review note on Jacobi sign updates cites `p521_modinv64_jacobi_var` three times and `p521_modinv32_jacobi_var` once across lines 48-54.

## The issue

This report is about that earlier review note on `libsecp521r1`, not a bug in the C library. First, `p521_ge_impl_set_gej_var` omits `secp521r1_declassify` intentionally because it is an internal `_var` function accepting no `ctx` and restricted to public or already-declassified points. Second, neither `p521_modinv64_jacobi_var` nor `p521_modinv32_jacobi_var` exists anywhere in `libsecp521r1`; the actual Jacobi functions are `p521_jacobi64_maybe_var` (`p521/src/modinv64_impl.h` line 622) and `p521_jacobi32_maybe_var` (`p521/src/modinv32_impl.h` line 506).

## Does it matter

Yes, for review accuracy. Naming nonexistent `p521_modinv64_jacobi_var` and `p521_modinv32_jacobi_var` four times in the follow-up items breaks code lookup against `modinv64_impl.h` and `modinv32_impl.h`.

## What would fix it

Replace `p521_modinv64_jacobi_var` with `p521_jacobi64_maybe_var` and `p521_modinv32_jacobi_var` with `p521_jacobi32_maybe_var` across lines 48-54 of the review note.

## Words I introduce

None.

## Detailed Analysis

### 1. Answer to TASK-089322 (`p521_ge_impl_set_gej_var`)
- `p521_ge_impl_set_gej_var` (`p521/src/group_impl.h:131-145`, blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`) takes `(p521_ge *r, p521_gej *a)` with no `secp521r1_context *ctx` and immediately branches on `p521_gej_is_infinity(a)` (line 133) before calling `p521_fe_inv_var` (line 138). Callers must declassify or supply only public points to `_var` helpers; secret points use `p521_ge_set_gej`.

### 2. Discrepancy in Merged `GRV-076406`
- `GRV-076406` lines 48, 49, and 54 cite `p521_modinv64_jacobi_var` three times and `p521_modinv32_jacobi_var` once.
- Whole-word `git grep` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns 0 matches for both names.
- Manifest-pinned `p521/src/modinv64_impl.h:622` (blob `b86d096474e36aac0f0ac0b19f8201af70af7ffb`) defines `static int p521_jacobi64_maybe_var(...)` and `p521/src/modinv32_impl.h:506` (blob `c12dd1872493b669593e0f4769da8660484751cf`) defines `static int p521_jacobi32_maybe_var(...)`.
