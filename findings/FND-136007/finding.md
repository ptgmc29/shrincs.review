---
id: "FND-136007"
type: "finding"
finding_type: "discrepancy"
title: "Archived scalar-recoding follow-up cites nonexistent p521_ecmult_const_impl"
summary: "Line 49 (a follow-up title) of an archived scalar-recoding audit cites p521_ecmult_const_impl. At commit 5576d1da, p521_ecmult_const_impl appears zero times in rbitcoin-org/libsecp521r1; the function in ecmult_const_impl.h:60 is p521_ecmult_const."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-function-name error in archived record GRV-074753 line 49 (follow-up title cites p521_ecmult_const_impl instead of p521_ecmult_const); no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098420"
lease: "LSE-151238"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-074753 line 49 (follow_ups[].title) cites p521_ecmult_const_impl, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 the identifier p521_ecmult_const_impl has zero occurrences anywhere in rbitcoin-org/libsecp521r1; the actual function in p521/src/ecmult_const_impl.h:60 is p521_ecmult_const."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-074753.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, git grep p521_ecmult_const_impl returns 0 matches; p521/src/ecmult_const_impl.h (blob 9873ecf5e63834a4207bb501beac3e371c8aac2c) defines static void p521_ecmult_const at line 60. Inline note on TASK-098420: p521/src/scalar_low_impl.h:203 runs SECP256K1_CHECKMEM_CHECK_VERIFY(r, sizeof(*r)) on entry and P521_SCALAR_VERIFY(r) on exit (L207), so when flag == 0 an invalid *r is still caught at line 207 in VERIFY builds."
prior_art: "GRV-074753 audited constant-time scalar recoding on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-106430 by documenting GRV-074753 line 49's nonexistent function name p521_ecmult_const_impl. Checked merged findings, GitHub PR search for GRV-074753 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "60-115"
    symbol: "p521_ecmult_const"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L60-L115"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-074753"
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
  - title: "Verify p521_ecmult_const at ecmult_const_impl.h:60 handles scalar q == 0 without leaking timing"
    question: "In p521/src/ecmult_const_impl.h:60-120, does p521_ecmult_const process q == 0 through the same fixed 105-group signed-digit loop as non-zero scalars?"
    why: "Checks constant-time execution under the real p521_ecmult_const symbol."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_ecmult_const_table_get at ecmult_const_impl.h:41 scans all table slots in constant time"
    question: "Does p521_ecmult_const_table_get in p521/src/ecmult_const_impl.h:41-58 scan every precomputed odd multiple using constant-time cmov without secret indexing?"
    why: "Verifies constant-time table lookup called by p521_ecmult_const."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Line 49 (a follow-up entry title) of an archived scalar-recoding audit asks whether `p521_ecmult_const_impl` recoding at group 104 reads exact zero padding above bit 520.

## The issue

At the pinned commit, no symbol named `p521_ecmult_const_impl` exists anywhere in `rbitcoin-org/libsecp521r1` (zero matches). The constant-time scalar multiplication function defined at line 60 of `p521/src/ecmult_const_impl.h` is named `p521_ecmult_const`.

## Does it matter

A follow-up title referencing a nonexistent C symbol breaks symbol grep and propagates an inaccurate function name into spawned follow-up tasks. The C code is unaffected.

## What would fix it

Update line 49 of the archived record to replace `p521_ecmult_const_impl` with `p521_ecmult_const`.

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` inspection (`5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/ecmult_const_impl.h` blob `9873ecf5e63834a4207bb501beac3e371c8aac2c`):**
   - `git grep -n p521_ecmult_const_impl` returns exit code 1 (0 matches).
   - `p521/src/ecmult_const_impl.h` L60: `static void p521_ecmult_const(p521_gej *r, const p521_ge *a, const p521_scalar *q) {`.
   - `graveyard/GRV-074753.md` L49: `- title: "Does p521_ecmult_const_impl recoding at group 104 (bits 520..524) read exact zero padding above bit 520?"`.
2. **Inline answer to `TASK-098420`:** `p521/src/scalar_low_impl.h:203` checks `SECP256K1_CHECKMEM_CHECK_VERIFY(r, sizeof(*r))` on entry and `P521_SCALAR_VERIFY(r)` at exit (L207); with `flag == 0`, `*r` is unchanged so an out-of-range `*r` is still caught at line 207 under VERIFY.
