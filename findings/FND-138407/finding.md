---
id: "FND-138407"
type: "finding"
finding_type: "discrepancy"
title: "Archived Jacobi audit attributes P-521 tests.c targets to Makefile.am"
summary: "An archived P-521 Jacobi budget audit claims Makefile.am:124-135 creates noverify_tests and -DVERIFY tests targets running p521/src/tests.c:164-204. At commit 5576d1da, root Makefile.am has 0 p521 refs (upstream secp256k1 only); P-521 tests.c is built by p521/Makefile:105-108."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective build-system misattribution in archived record GRV-082202 line 93 (citing upstream secp256k1 Makefile.am:124-135 instead of p521/Makefile:105-108); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099296"
lease: "LSE-155113"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-082202 line 93 states 'The build definition at Makefile.am:124-135 creates both a release-oriented noverify_tests target and a tests target compiled with -DVERIFY. The field tests at p521/src/tests.c:164-204 run randomized square-root and is_square_var consistency checks', whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 root Makefile.am has 0 p521 references and builds only upstream secp256k1 src/tests.c; p521/src/tests.c is built by p521/Makefile:105-108 as test_core and test_core_verify."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-082202.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, git grep p521 Makefile.am (blob 02588edc1a5486fddfd8b3f7f48db7b367e313c0) returns 0 matches; Makefile.am:124-135 compiles upstream secp256k1 src/tests.c into noverify_tests and tests. P-521's p521/src/tests.c:164-204 (blob d6e5dcc2728174aebed50d5a26c335980b8f4d4a) is compiled by p521/Makefile (blob a0e3f492f5a80a22a5de44123c8a248932a84c53) lines 105-108 as $(B)/test_core and $(B)/test_core_verify (-DVERIFY), contradicting GRV-082202 L93. Inline answer to TASK-099296: yes, in p521/tools/gen_curve.py L260-261 (blob 6e467acfad26909f08b2526063b4dc77e17cf932), at max p521_fe_sqr input magnitude m <= 8, a_i <= 16*(2^58 - 1) < 2^62, so q_i = a_i << 2 < 2^64 fits strictly in uint64_t with zero bit loss."
prior_art: "GRV-082202 audited the 52-chunk VERIFY vs 110-chunk release Jacobi budget on COD-ext-libsecp521r1-field-safegcd; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 (and from FND-138294 on GRV-078922) by documenting GRV-082202 line 93 attributing p521/src/tests.c builds to upstream secp256k1 Makefile.am:124-135. Checked merged findings, GitHub PR search for GRV-082202 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "164-204"
    symbol: "run_field_tests"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L164-L204"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/tools/gen_curve.py"
    blob: "6e467acfad26909f08b2526063b4dc77e17cf932"
    lines: "253-263"
    symbol: "p521_fe_sqr_inner"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/tools/gen_curve.py#L253-L263"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-082202"
  - type: "cites"
    target: "FND-107468"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Does gen_curve.py L258-261 keep d{i} = a{i} << 1 and q{i} = a{i} << 2 below 2^64 at magnitude 8?"
    question: "In p521/tools/gen_curve.py lines 258-261, for maximum p521_fe_sqr input magnitude 8 (a{i} <= 16*(2^58-1)), do all shifted temporaries d{i} and q{i} fit strictly inside uint64_t without bit loss?"
    why: "Confirms the shift-headroom bound for all pre-scaled limb temporaries in 9x58 squaring."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521/src/modinv32_impl.h L496-505 set VERIFY Jacobi chunk budget to 52 vs release 110?"
    question: "In p521/src/modinv32_impl.h lines 496-510, does the #ifdef VERIFY branch cap p521_jacobi32_maybe_var at (3*521)/30 = 52 chunks while non-VERIFY builds use 2*P521_MODINV32_MAX_ITERS = 110?"
    why: "Verifies the exact VERIFY versus release Jacobi iteration budget definitions."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived P-521 Jacobi-budget audit states that "The build definition at `Makefile.am:124-135` creates both a release-oriented `noverify_tests` target and a `tests` target compiled with `-DVERIFY`. The field tests at `p521/src/tests.c:164-204` run randomized square-root and `is_square_var` consistency checks."

## The issue

The archived audit links `p521/src/tests.c` to the root upstream `secp256k1` Automake file. At the pinned commit, `Makefile.am` contains zero references to `p521`, and its lines 124–135 compile only upstream `secp256k1` `src/tests.c` into `noverify_tests` and `tests` (guarded by `if !ENABLE_COVERAGE`). The P-521 field test file `p521/src/tests.c` is instead built by `p521/Makefile` lines 105–108 as `$(B)/test_core` (without `-DVERIFY`) and `$(B)/test_core_verify` (with `-DVERIFY`), neither of which is named `noverify_tests` or `tests`.

## Does it matter

Impact is informational only. Both non-`VERIFY` and `-DVERIFY` builds of `p521/src/tests.c` exist in `p521/Makefile`, so the Jacobi fallback coverage argument still holds, but citing upstream `Makefile.am:124-135` points reviewers to the wrong build system and wrong test binary names.

## What would fix it

Replace `Makefile.am:124-135` (`noverify_tests` and `tests`) with `p521/Makefile` lines 105–108 (`$(B)/test_core` and `$(B)/test_core_verify`).

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-082202.md` line 93 (`The build definition at Makefile.am:124-135 creates both a release-oriented noverify_tests target and a tests target compiled with -DVERIFY. The field tests at p521/src/tests.c:164-204...`).
2. Verified `Makefile.am` (blob `02588edc1a5486fddfd8b3f7f48db7b367e313c0`) at commit `5576d1da62415864b2046e0e208ad63f89d95258`: `git grep p521 Makefile.am` returns 0 matches; lines 124–135 compile only upstream `secp256k1` `src/tests.c`.
3. Verified `p521/Makefile` (blob `a0e3f492f5a80a22a5de44123c8a248932a84c53`) lines 105–108: builds `p521/src/tests.c` (blob `d6e5dcc2728174aebed50d5a26c335980b8f4d4a`) as `$(B)/test_core` and `$(B)/test_core_verify` (`-DVERIFY`).
4. Checked `git grep GRV-082202 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-082202` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
5. Inline answer to `TASK-099296`: Yes. In `p521/tools/gen_curve.py` lines 260–261 (blob `6e467acfad26909f08b2526063b4dc77e17cf932`), for maximum `p521_fe_sqr` input magnitude `m <= 8`, each limb satisfies `a_i <= 2 * 8 * (2^58 - 1) < 2^62`, so `q_i = a_i << 2 < 2^64` fits strictly in `uint64_t` with zero bit loss.
