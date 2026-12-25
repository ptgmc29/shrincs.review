---
id: "FND-132182"
type: "finding"
title: "Null-result record cites nonexistent path p521/src/util.h"
summary: "TASK-089928: in p521_modinv64_divsteps_62_var L248-251, |eta| <= P521_MODINV64_MAX_ITERS*62+1 = 28*62+1 = 1737, so (int)eta+1 <= 1738 cannot overflow int. Merged GRV-080506 L26 cites nonexistent path p521/src/util.h (VERIFY_CHECK is in top-level src/util.h:169-171)."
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
task: "TASK-089928"
lease: "LSE-147022"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects a nonexistent file path p521/src/util.h cited in merged GRV-080506 without alleging a defect in libsecp521r1."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/curves/secp521r1.h:56 defines P521_MODINV64_MAX_ITERS = 28, so in p521_modinv64_divsteps_62_var (p521/src/modinv64_impl.h:237,248-251) |eta| <= 28*62 + 1 = 1737 and (int)eta + 1 <= 1738, which cannot overflow even 16-bit int (INT_MAX >= 32767). Merged GRV-080506 what_was_tried line 26 cites p521/src/util.h for the VERIFY_CHECK definition; no file exists at p521/src/util.h at commit 5576d1da, and VERIFY_CHECK is defined at top-level src/util.h lines 169-171."
targets:
  - "GRV-080506"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Static read-only inspection of graveyard/GRV-080506.md on upstream/main and manifest-pinned blobs of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository C code was compiled or executed."
evidence: "Static read of modinv64_impl.h:237,248-251 and curves/secp521r1.h:56 confirms (int)eta+1 <= 1738. Path check at commit 5576d1da confirms p521/src/util.h does not exist; VERIFY_CHECK is at src/util.h:169-171."
finder_confidence: 0.99
prior_art: "Answers TASK-089928 and corrects merged GRV-080506 (2026-12-19). Extends prior COD-ext-libsecp521r1-field-safegcd work (FND-107468). Verified via git grep on upstream/main findings/, GitHub PR search for GRV-080506, and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "236-255"
    symbol: "p521_modinv64_divsteps_62_var eta bound and (int)eta + 1"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L236-L255"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "167-173"
    symbol: "VERIFY_CHECK definition in top-level src/util.h"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L167-L173"
evidence_receipts:
  - claim: "P521_MODINV64_MAX_ITERS is 28 so |eta| <= 1737 and (int)eta + 1 <= 1738 cannot overflow int."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read of manifest-pinned blob b86d096474e36aac0f0ac0b19f8201af70af7ffb; no code executed."
  - claim: "p521/src/util.h does not exist at commit 5576d1da; VERIFY_CHECK is defined at src/util.h:169-171."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static path check and read of manifest-pinned blob 3a8797debe09271ebc3a9519e16d6a8fba2d48c3; no code built or run."
links:
  - type: "cites"
    target: "GRV-080506"
    note: "Target merged graveyard record corrected by this discrepancy"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "FND-107468"
    note: "Prior merged finding on COD-ext-libsecp521r1-field-safegcd"
follow_ups:
  - title: "Does (int)eta + 1 stay strictly below INT_MAX across all p521_modinv64_divsteps_62_var iterations in modinv64_impl.h?"
    question: "In p521/src/modinv64_impl.h lines 236-265 and jacobi64_maybe_var callers, verify that eta remains bounded by P521_JACOBI64_ITERATIONS * 62 + 1 <= 3535 on all variable-time callers."
    why: "Confirms signed-int safety holds for both modinv64_var and jacobi64_maybe_var iteration budgets."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_fe_impl_half preserve magnitude <= 1 after branchless conditional modulus addition in field_9x58_impl.h?"
    question: "In p521/src/field_9x58_impl.h lines 443-461, verify output limb bounds and magnitude tracking after conditionally adding p = 2^521 - 1 and shifting right by 1."
    why: "Confirms p521_fe_half maintains field normalization invariants across both limb backends."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `p521/src/modinv64_impl.h` lines 237 and 248-251, `p521_modinv64_divsteps_62_var` bounds `eta` by `P521_MODINV64_MAX_ITERS * 62 + 1` and evaluates `((int)eta + 1)` when computing `limit`. Separately, an earlier review note on `p521_fe_impl_half` states at line 26 that it read `p521/src/util.h VERIFY_CHECK definition`.

## The issue

This report is about that earlier review note on `libsecp521r1`, not a bug in the C library. First, `(int)eta + 1` cannot overflow `int`: `P521_MODINV64_MAX_ITERS` is 28, so `eta` is at most 1737 and `(int)eta + 1` is at most 1738, well below `INT_MAX`. Second, `p521/src/util.h` does not exist anywhere in `libsecp521r1`; `VERIFY_CHECK` is defined in top-level `src/util.h` lines 169-171.

## Does it matter

Yes, for path accuracy. Citing a nonexistent file path `p521/src/util.h` misleads reviewers inspecting the `VERIFY_CHECK` macro definition.

## What would fix it

Replace `p521/src/util.h` on line 26 of the review note with `src/util.h`.

## Words I introduce

None.

## Detailed Analysis

### 1. Answer to TASK-089928 (`(int)eta + 1` overflow check)
- `p521/src/curves/secp521r1.h:56` defines `#define P521_MODINV64_MAX_ITERS 28`.
- `p521/src/modinv64_impl.h:237` checks `|eta| <= P521_MODINV64_MAX_ITERS * 62 + 1 = 28 * 62 + 1 = 1737`.
- At `L241` (`eta = -eta`) and `L248` (`limit = ((int)eta + 1) > i ? i : ((int)eta + 1)`), `eta` is strictly positive and at most `1737`, so `(int)eta + 1 <= 1738`. Because C guarantees `INT_MAX >= 32767` (and `2^31 - 1` on 32-bit `int`), signed overflow is impossible.

### 2. Discrepancy in Merged `GRV-080506`
- `GRV-080506` `what_was_tried` (line 26) states: `p521/src/field.h:75 release macro mapping, and p521/src/util.h VERIFY_CHECK definition.`
- At `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/util.h` does not exist.
- `VERIFY_CHECK` is defined in top-level `src/util.h:169-171` (blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`), reached via the top-level `src` include path in `p521/Makefile`.
