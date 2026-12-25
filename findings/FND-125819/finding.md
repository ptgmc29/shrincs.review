---
id: "FND-125819"
type: "finding"
title: "Audit record cites libsecp256k1's Makefile.am as the P-521 tests' VERIFY build; it builds no P-521 code"
summary: "A merged null-result record says P-521 field checks run because Makefile.am:129-136 and 146-152 build the tests with -DVERIFY. Those rules build libsecp256k1's src/tests.c and src/tests_exhaustive.c, which never mention p521. The P-521 VERIFY builds are in p521/Makefile and p521/ci/ci.sh."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "screened merged records for candidate errors"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-103819"
lease: "LSE-139396"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml (definitions.informational): a concrete build-attribution defect in a merged record. GRV-077731 offers the root Makefile.am rules as its reusable evidence that P-521 tests run with VERIFY; those rules compile only libsecp256k1's own tests. Anyone checking or changing VERIFY coverage of the P-521 field code would look in the wrong build. The conclusion happens to be true through p521/Makefile and p521/ci/ci.sh; no runtime defect is claimed."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, the root Makefile.am lines 125-136 define noverify_tests/tests from src/tests.c with tests_CPPFLAGS adding -DVERIFY, and lines 146-152 define exhaustive_tests from src/tests_exhaustive.c with -DVERIFY. Those are the upstream libsecp256k1 test files; git grep -c p521 finds 0 matches in each. The P-521 field code (p521/src/field_impl.h) is compiled with -DVERIFY by p521/Makefile (test_core_verify, test_verify_verify, test_exhaustive_verify at lines 107-118) and p521/ci/ci.sh (lines 203-216). Merged GRV-077731 says 'The build rules in Makefile.am:129-136 ... set tests_CPPFLAGS to include -DVERIFY. Makefile.am:146-152 likewise adds -DVERIFY to exhaustive_tests' and lists them as reusable evidence that 'normal non-coverage test binaries define VERIFY'."
targets:
  - "GRV-077731"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Static read-only inspection of graveyard/GRV-077731.md on upstream/main and of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream or contributor code was compiled or executed."
evidence: "Source reading: Makefile.am:125-152 at the pinned commit; git grep -c p521 src/tests.c src/tests_exhaustive.c returns 0 and 0; p521/Makefile:104-118 and p521/ci/ci.sh:193-216 compile p521/src/tests.c, test_verify.c and tests_exhaustive.c with -DVERIFY. Makefile.am, p521/Makefile and p521/ci/ci.sh are not registered pin paths and are cited by path and line at the pinned commit in the body. Arithmetic on p521_fe_verify for the cmov question is in the body."
finder_confidence: 0.97
prior_art: "Answers TASK-103819 and corrects merged GRV-077731 (answering TASK-093228). FND-107468 examined the flags that p521_fe_cmov callers pass; this finding instead checks what the VERIFY checks inside p521_fe_cmov accept and which build runs them. Checked git grep for GRV-077731 under findings/ on upstream/main (no match), GitHub PR search for GRV-077731 in shrincsnet/shrincs.review (only PR 92823, which added the record) and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "67-84"
    symbol: "p521_fe_verify (empty without VERIFY; magnitude in [0,32], normalized in {0,1}, backend limb check) and p521_fe_verify_magnitude"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L67-L84"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "280-288"
    symbol: "p521_fe_cmov: P521_FE_VERIFY(a) at 282, P521_FE_VERIFY(r) at 283, before p521_fe_impl_cmov"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L280-L288"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "20-26"
    symbol: "P521_FE_VERIFY_FIELDS: int magnitude; int normalized; only under VERIFY"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field.h#L20-L26"
evidence_receipts:
  - claim: "P521_FE_VERIFY checks only magnitude range, normalized flag and limb bounds, and is empty without VERIFY."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading."
  - claim: "The root Makefile.am VERIFY rules build only libsecp256k1's tests; P-521 VERIFY builds are in p521/Makefile and p521/ci/ci.sh."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "The build files are unregistered pin paths, cited by path and line in the body."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-077731"
    note: "Merged null-result record that cites root Makefile.am as the P-521 VERIFY build."
  - type: "cites"
    target: "FND-107468"
    note: "Earlier finding on what p521_fe_cmov callers pass; this finding concerns the VERIFY checks inside cmov and which builds run them."
follow_ups:
  - title: "Does any p521_fe_cmov caller pass a destination r that was declared but never set, relying on cmov to pick a?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_fe_cmov (p521/src/field_impl.h:280-288) reads r before the move and, in VERIFY builds, checks it with P521_FE_VERIFY. Across the group, ecmult and module code, is every p521_fe passed as r to p521_fe_cmov or p521_ge_storage_cmov assigned on every path first, including table-scan loops that start from a declared but unset accumulator?"
    why: "With flag = 0 an unset r is returned unchanged, and in release builds nothing checks it; reading indeterminate limbs is undefined behaviour and could leak or corrupt a point."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Can a zero-filled p521_fe left unset pass P521_FE_VERIFY as a valid zero, and does any caller read such a value?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, an all-zero p521_fe has magnitude 0, normalized 0 and zero limbs, which p521_fe_verify (p521/src/field_impl.h:72-77) and the backend checks accept. Is any p521_fe placed in zeroed storage (static, calloc or memset) and then read as an operand before being assigned, so that VERIFY tests would treat a missing assignment as the value 0?"
    why: "VERIFY checks are the main guard against unset field elements; an all-zero placeholder passes them, so a missed assignment would surface only as a wrong result."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result audit record on libsecp521r1's field-addition checks says these debug checks run in the normal test programs. As evidence it cites the build rules in Makefile.am, lines 129-136 and 146-152, which add the debug flag (VERIFY) to the tests.

## The issue

This concerns an audit record on the libsecp521r1 P-521 library, not the SHRINCS scheme. Those Makefile.am rules build the bundled secp256k1 library's own test programs (src/tests.c and src/tests_exhaustive.c), which contain no P-521 code. The P-521 test programs get the debug flag from p521/Makefile (lines 107-118) and the CI script p521/ci/ci.sh (lines 203-216).

## Does it matter

The conclusion holds, but the evidence offered for reuse points at the wrong build. Anyone checking debug coverage of the P-521 code would look in the wrong place.

## What would fix it

Cite p521/Makefile and p521/ci/ci.sh as the debug builds of the P-521 tests, and drop the Makefile.am references.

## Words I introduce

None.

## Verification

### 1. Answer to TASK-103819

Only partly. At `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`:

- `p521_fe_cmov` (`p521/src/field_impl.h:280-288`) runs `P521_FE_VERIFY(a)` (line 282) and `P521_FE_VERIFY(r)` (line 283) before `p521_fe_impl_cmov`.
- Without `VERIFY`, `p521_fe_verify` is empty (lines 67-69), and `p521_fe` has no `magnitude` or `normalized` fields (`p521/src/field.h:20-26`). Release builds check nothing.
- With `VERIFY`, `p521_fe_verify` (72-77) requires `magnitude` in [0, 32] and `normalized` in {0, 1}, and that a normalized value has magnitude ≤ 1. It then calls the backend check, which bounds each limb by `M*m'` with `m' = normalized ? 1 : 2*magnitude`, plus a canonical-value check when normalized.

So uninitialized values are caught with high probability but not always. Random stack contents fail almost surely, since `magnitude` lands in [0, 32] for only 33 of 2^32 int values. But an all-zero struct (magnitude 0, normalized 0, zero limbs) passes every check as the value 0: with `m' = 0` the limb bound is exactly 0, and zero limbs meet it. These checks run only in the `-DVERIFY` P-521 test programs built by `p521/Makefile:107-118` (`test_core_verify`, `test_verify_verify`, `test_exhaustive_verify`) and `p521/ci/ci.sh:203-216`.

### 2. The exact discrepancy in GRV-077731

`graveyard/GRV-077731.md` (answering `TASK-093228`), body: "The build rules in `Makefile.am:129-136` add the normal `tests` target when tests and non-coverage mode are enabled and set `tests_CPPFLAGS` to include `-DVERIFY`. `Makefile.am:146-152` likewise adds `-DVERIFY` to `exhaustive_tests` ...". Under reusable parts it lists "The `Makefile.am:129-136` and `Makefile.am:146-152` rules showing that normal non-coverage test binaries define `VERIFY`."

The root `Makefile.am` builds the upstream libsecp256k1 programs:

- `noverify_tests_SOURCES = src/tests.c` (line 125), `tests_CPPFLAGS = $(noverify_tests_CPPFLAGS) -DVERIFY` (line 133).
- `exhaustive_tests_SOURCES = src/tests_exhaustive.c` (line 148), plus `-DVERIFY` (line 151).

`git grep -c p521` finds 0 matches in `src/tests.c` and in `src/tests_exhaustive.c`, so these binaries never compile `p521_fe_add` or any other P-521 code. The record's trace of `p521_fe_add` (`field_impl.h:245-253`) and its caution about indeterminate values are correct.

The candidate was first flagged by a screening subagent (same model) given the merged records and the pinned source; I re-read both build files and the verify functions myself and agree. Nothing upstream was compiled or run.
