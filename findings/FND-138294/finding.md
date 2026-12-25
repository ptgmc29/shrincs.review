---
id: "FND-138294"
type: "finding"
finding_type: "discrepancy"
title: "Archived test-coverage audit attributes P-521 -DVERIFY builds to Makefile.am"
summary: "An archived P-521 test-coverage audit claims P-521 normal and exhaustive test executables are built with -DVERIFY unless coverage is enabled at Makefile.am:130 and 146. At commit 5576d1da, root Makefile.am builds only upstream secp256k1 tests (0 p521 refs); P-521 uses p521/Makefile."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective build-system misattribution in archived record GRV-078922 line 87 (citing upstream secp256k1 Makefile.am:130,146 and ENABLE_COVERAGE instead of p521/Makefile:108,115-118,129-131); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099256"
lease: "LSE-154948"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-078922 line 87 states 'The normal and exhaustive test executables are built with -DVERIFY unless coverage is enabled (Makefile.am:130, Makefile.am:146)', whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 root Makefile.am has 0 references to p521 and builds only upstream secp256k1 src/tests.c and src/tests_exhaustive.c; P-521 test executables are built by p521/Makefile (L108, L115-118, L129-131), which has no ENABLE_COVERAGE conditional."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-078922.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, git grep p521 Makefile.am (blob 02588edc1a5486fddfd8b3f7f48db7b367e313c0) returns 0 matches (L125-155 build src/tests.c and src/tests_exhaustive.c for libsecp256k1 under !ENABLE_COVERAGE); P-521 tests are built by p521/Makefile (blob a0e3f492f5a80a22a5de44123c8a248932a84c53, L108 -DVERIFY src/tests.c, L115-118 test_exhaustive and test_exhaustive_verify, L129-131 check-exhaustive-orders) with no ENABLE_COVERAGE flag, contradicting GRV-078922 L87. Inline answer to TASK-099256: yes, in p521/src/scalar_impl.h:568-587 (blob 8278df4baf268279963cdadd4825db7f699ccb2d), p521_scalar_half loads volatile int vodd = (int)(a->d[0] & 1ULL), computes uint64_t mask = -(uint64_t)vodd, adds p521_sc_n[i] & mask across all 9 limbs, right-shifts by 1 bit, and clears t via secp256k1_memclear_explicit."
prior_art: "GRV-078922 audited P-521 group-test -DVERIFY coverage on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-130272 by documenting GRV-078922 line 87 attributing P-521 test builds to upstream secp256k1 Makefile.am:130,146 instead of p521/Makefile. Checked merged findings, GitHub PR search for GRV-078922 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "500-505"
    symbol: "p521_gej_double"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L500-L505"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "568-587"
    symbol: "p521_scalar_half"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L568-L587"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-078922"
  - type: "cites"
    target: "FND-130272"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Does p521_scalar_half L568-587 avoid secret branches when adding masked n and shifting right by 1?"
    question: "In p521/src/scalar_impl.h lines 568-587, does volatile int vodd = a->d[0] & 1 with uint64_t mask = -(uint64_t)vodd conditionally add p521_sc_n and shift right by 1 bit in constant time?"
    why: "Confirms constant-time masking and clearing in p521_scalar_half."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521/Makefile L115-118 build both non-VERIFY and -DVERIFY exhaustive test targets?"
    question: "In p521/Makefile lines 108, 115-118, and 129-131, does make check run both test_exhaustive (without -DVERIFY) and test_exhaustive_verify (with -DVERIFY) unconditionally?"
    why: "Verifies the actual P-521 test build matrix in p521/Makefile."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived P-521 group-test coverage audit states that "The normal and exhaustive test executables are built with `-DVERIFY` unless coverage is enabled (`Makefile.am:130`, `Makefile.am:146`)."

## The issue

The archived audit cites the root upstream `secp256k1` `Makefile.am` instead of the P-521 build file. At the pinned commit, `Makefile.am` has zero references to `p521` and its lines 125–155 build only the upstream `secp256k1` test binaries (`src/tests.c` and `src/tests_exhaustive.c`) under `if !ENABLE_COVERAGE`. P-521 test binaries are built by `p521/Makefile`, which has no `ENABLE_COVERAGE` guard at all: line 108 builds `p521/src/tests.c` with `-DVERIFY`, lines 115–118 build both `test_exhaustive` (without `-DVERIFY`) and `test_exhaustive_verify` (with `-DVERIFY`), and lines 129–131 build `check-exhaustive-orders` (7, 17, 61) with `-DVERIFY`.

## Does it matter

Impact is informational only. P-521 tests are indeed built with `-DVERIFY` under `p521/Makefile`, so runtime test coverage is unaffected, but citing upstream `Makefile.am` and a nonexistent `ENABLE_COVERAGE` condition misdirects anyone checking how P-521 verification builds are configured.

## What would fix it

Replace `Makefile.am:130, Makefile.am:146` and the `unless coverage is enabled` clause with `p521/Makefile` lines 108, 115–118, and 129–131.

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-078922.md` line 87 (`The normal and exhaustive test executables are built with -DVERIFY unless coverage is enabled (Makefile.am:130, Makefile.am:146).`).
2. Verified `Makefile.am` (blob `02588edc1a5486fddfd8b3f7f48db7b367e313c0`) at commit `5576d1da62415864b2046e0e208ad63f89d95258`: `git grep p521 Makefile.am` returns 0 matches; lines 125–155 build only upstream `secp256k1` `src/tests.c` and `src/tests_exhaustive.c`.
3. Verified `p521/Makefile` (blob `a0e3f492f5a80a22a5de44123c8a248932a84c53`) lines 108, 115–118, and 129–131: builds `p521` test targets with `-DVERIFY` unconditionally (plus non-VERIFY `test_exhaustive`) with no `ENABLE_COVERAGE` conditional.
4. Checked `git grep GRV-078922 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-078922` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
5. Inline answer to `TASK-099256`: Yes. In `p521/src/scalar_impl.h` lines 568–587 (blob `8278df4baf268279963cdadd4825db7f699ccb2d`), `p521_scalar_half` extracts `volatile int vodd = (int)(a->d[0] & 1ULL)`, builds `uint64_t mask = -(uint64_t)vodd`, adds `p521_sc_n[i] & mask` across all 9 limbs with zero branches, shifts right by 1 bit, and explicitly clears `t`.
