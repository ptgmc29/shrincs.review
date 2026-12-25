---
id: "FND-130178"
type: "finding"
title: "Normalize-var audit cites nonexistent unprefixed hd_xpub_from_xpriv in hd/main_impl.h"
summary: "An archived libsecp521r1 audit labels p521/src/modules/hd/main_impl.h lines 126-132 as 'Declassifies p before serialize_packed in hd_xpub_from_xpriv'; hd_xpub_from_xpriv does not exist in the repository (actual: secp521r1_hd_xpub_from_xpriv)."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-087479"
lease: "LSE-144803"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-072319 labels p521/src/modules/hd/main_impl.h lines 126-132 with nonexistent unprefixed function name hd_xpub_from_xpriv (0 occurrences in the repository); those lines reside inside secp521r1_hd_xpub_from_xpriv."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-072319"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "108-137"
    symbol: "secp521r1_hd_xpub_from_xpriv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L108-L137"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-072319"
    note: "Archived null-result record attributing hd/main_impl.h lines 126-132 to nonexistent unprefixed name hd_xpub_from_xpriv."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of hd_xpub_from_xpriv. In p521/src/modules/hd/main_impl.h (blob 31370d670de098ffc26d7814324f28f8257b9b87), lines 126-132 reside inside secp521r1_hd_xpub_from_xpriv."
prior_art: "Checked upstream/main findings (including FND-106146 on COD-ext-libsecp521r1-packed66-encodings), graveyard records, and GitHub pull requests; FND-106146 addresses a different issue and no existing finding or PR reports the nonexistent unprefixed symbol hd_xpub_from_xpriv in GRV-072319."
severity_argument: "Informational record discrepancy: secp521r1_hd_xpub_from_xpriv compiles and declassifies the derived public point normally, so there is no library defect, only an omitted secp521r1_ prefix in the archived review record."
evidence_receipts:
  - claim: "p521/src/modules/hd/main_impl.h lines 126-132 sit inside secp521r1_hd_xpub_from_xpriv; hd_xpub_from_xpriv has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-072319 pin symbol fix from hd_xpub_from_xpriv to secp521r1_hd_xpub_from_xpriv"
    question: "Confirm that updating GRV-072319 pins[3] to use the full name secp521r1_hd_xpub_from_xpriv resolves the unprefixed symbol in GRV-072319."
    why: "Ensures GRV-072319 pins resolve cleanly against p521/src/modules/hd/main_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_selftest_passes scope vs tests.c coverage for SafeGCD and fe_sqrt"
    question: "In p521/src/p521_impl.h lines 89-118, confirm that p521_selftest_passes intentionally checks only memcmp, SHA-512, SHAKE256, and generator validity while full SafeGCD and fe_sqrt verification lives in tests.c."
    why: "Clarifies startup selftest scope relative to build-time test suites."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of `p521_fe_impl_normalize_var` declassification discipline, the fourth source reference (lines 46-51) labels `p521/src/modules/hd/main_impl.h` lines 126-132 with `Declassifies p before serialize_packed in hd_xpub_from_xpriv`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The unprefixed identifier `hd_xpub_from_xpriv` does not exist anywhere in the repository. Lines 126-132 of `p521/src/modules/hd/main_impl.h` reside inside `int secp521r1_hd_xpub_from_xpriv`.

## Does it matter

Impact is informational only. The function `secp521r1_hd_xpub_from_xpriv` compiles and executes normally, so library behavior is unaffected, but the nonexistent unprefixed name `hd_xpub_from_xpriv` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `hd_xpub_from_xpriv` with `secp521r1_hd_xpub_from_xpriv` in the archived review record's fourth source reference.

## Words I introduce

None. All terms come directly from `p521/src/modules/hd/main_impl.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-087479` (`p521_selftest_passes` coverage at `p521/src/p521_impl.h:89-118`)

Inspecting `p521/src/p521_impl.h` lines 89-118 confirms that `p521_selftest_passes` checks only `p521_selftest_memcmp`, `SHA-512("abc")`, `SHAKE256("", 32)`, and `p521_ge_is_valid_var(&p521_ge_const_g)`. It does not run `p521_fe_sqrt`, SafeGCD modular inversion, or scalar `2^521 - NC` reduction at startup — matching upstream `libsecp256k1`'s fast startup selftest design, which delegates arithmetic verification to the build-time test suite (`tests.c`, `test_verify.c`, and `tests_exhaustive.c`).

### 2. Objective Discrepancy in `GRV-072319`

In `graveyard/GRV-072319.md`:
- `pins[3]` (lines 46-51): `path: "p521/src/modules/hd/main_impl.h"`, `lines: "126-132"`, `symbol: "Declassifies p before serialize_packed in hd_xpub_from_xpriv"`

Word-boundary search (`git grep -w hd_xpub_from_xpriv`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences.
