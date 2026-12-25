---
id: "FND-130663"
type: "finding"
finding_type: "discrepancy"
title: "Archived Co-Z ecmult note cites misspelled path schnorrssig/main_impl.h"
summary: "An archived null-result note on Co-Z ecmult cites nonexistent file path p521/src/modules/schnorrssig/main_impl.h (double s) at line 25. No such directory or file exists at commit 5576d1da; the actual path is p521/src/modules/schnorrsig/main_impl.h."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-path typo at line 25 of archived review record GRV-076173 that breaks file traceability in rbitcoin-org/libsecp521r1; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097324"
lease: "LSE-145364"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-076173 line 25 cites p521/src/modules/schnorrssig/main_impl.h:109-111, but no directory schnorrssig or file p521/src/modules/schnorrssig/main_impl.h exists in pinned rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258; the actual pinned path is p521/src/modules/schnorrsig/main_impl.h (blob 1388b9f9aba2f0ae14d5b561a090cee6b1fba50e)."
assumptions:
  - "Static filesystem and line-level inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-076173.md; no upstream C code was compiled or executed."
evidence: "p521/src/modules/schnorrssig/main_impl.h does not exist in rbitcoin-org/libsecp521r1 at commit 5576d1da (single-s directory p521/src/modules/schnorrsig/main_impl.h exists with blob 1388b9f9aba2f0ae14d5b561a090cee6b1fba50e). Answering TASK-097324: in p521/src/ecmult_impl.h:134-169 (blob 013586ad1456fa80b01f699955f872480ee61c04), line 146 intentionally gates high-scalar negation on len >= P521_WNAF_LEN because half-width Antipa scalars (len == P521_WNAF_HALF_LEN <= 265) satisfy a < 2^261 < n/2 so is_high is never true for valid half-width inputs and carry == 0 is verified at line 167."
prior_art: "GRV-076173 audited Co-Z odd multiples on IMP-ext-libsecp521r1; differs from prior accepted finding FND-108164 on COD-ext-libsecp521r1-scalar-group-ecmult by refuting GRV-076173 line 25's nonexistent path schnorrssig/main_impl.h and answering TASK-097324. Checked merged findings, GitHub PR search for GRV-076173 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-076173"
    note: "Refutes misspelled nonexistent file path p521/src/modules/schnorrssig/main_impl.h at GRV-076173 line 25."
  - type: "cites"
    target: "FND-108164"
    note: "Prior accepted finding on COD-ext-libsecp521r1-scalar-group-ecmult; this finding addresses an unrelated path discrepancy in GRV-076173."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "105-122"
    symbol: "actual schnorrsig/main_impl.h (single s)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "131-169"
    symbol: "P521_DEFINE_ECMULT_WNAF"
follow_ups:
  - title: "Audit p521/src/modules/schnorrsig/main_impl.h R and P point validation before Antipa"
    question: "At p521/src/modules/schnorrsig/main_impl.h:109-118, do signature R parsing and pubkey P loading reject infinity and off-curve points before reaching ecmult?"
    why: "Verifies pre-Antipa point validation against the actual file path p521/src/modules/schnorrsig/main_impl.h."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Audit p521_ecmult_wnaf sign-negation condition at P521_WNAF_HALF_LEN in ecmult_impl.h"
    question: "In p521/src/ecmult_impl.h:135-165, can a scalar whose half-width representation matches P521_WNAF_HALF_LEN produce an out-of-range top wNAF digit?"
    why: "Confirms half-width Antipa scalar decomposition never leaves a nonzero trailing carry at line 167."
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

In an archived review note on Co-Z odd multiples in `rbitcoin-org/libsecp521r1`, line 25 states: "for example sig `R` is parsed at `p521/src/modules/schnorrssig/main_impl.h:109-111` and `P` is loaded at `:116-118`."

## The issue

This discrepancy concerns a misspelled nonexistent file path in the archived review note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. No directory named `schnorrssig` (with double `s`) exists in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`; the actual pinned path is `p521/src/modules/schnorrsig/main_impl.h`.

## Does it matter

Automated path cross-references or reviewers attempting to open `p521/src/modules/schnorrssig/main_impl.h` hit a missing file path instead of the actual Schnorr module implementation. The C code itself is unaffected.

## What would fix it

Replace `p521/src/modules/schnorrssig/main_impl.h` at line 25 of the archived review note with `p521/src/modules/schnorrsig/main_impl.h`.

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-076173.md` line 25** states: `for example sig R is parsed at p521/src/modules/schnorrssig/main_impl.h:109-111`.
- Inspecting `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` confirms `p521/src/modules/schnorrssig/main_impl.h` does **not** exist (`0` matches in `git ls-files`).
- The actual file path is `p521/src/modules/schnorrsig/main_impl.h` (blob `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e`), listed in `PIN-EXT-ext-libsecp521r1`.

## Task Answer (`TASK-097324`)

In `p521/src/ecmult_impl.h:131-169` (blob `013586ad1456fa80b01f699955f872480ee61c04`), line 146 checks `if (len >= P521_WNAF_LEN && p521_scalar_is_high(&s))` before negating `s` and flipping `sign = -1`. When `len == P521_WNAF_HALF_LEN` (`< P521_WNAF_LEN`), bypassing negation is intentional and safe: half-width callers pass Antipa-decomposed scalars with `a < 2^261 < n/2` (so `is_high` is already false, and negating would produce a full 521-bit value `n - a` that could never fit in `P521_WNAF_HALF_LEN`), and line 167 verifies `VERIFY_CHECK(carry == 0)` to catch any out-of-width input in verification builds. No defect exists at line 146.
