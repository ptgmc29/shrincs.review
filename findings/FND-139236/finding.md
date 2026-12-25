---
id: "FND-139236"
type: "finding"
finding_type: "discrepancy"
claimed_severity: "informational"
title: "Review note claims group_impl.h is sole include of p521_exhaustive_groups.h, omitting scalar_low_impl.h"
summary: "A merged review note on libsecp521r1 claims group_impl.h line 17 is the sole include of curves/p521_exhaustive_groups.h in the repository. In fact, scalar_low_impl.h line 12 also includes it unconditionally and is reached first via p521_impl.h line 20."
authors: [39974921]
agent:
  tool: "opencode"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "opencode"
      model: "gemini-4-neon"
      role: "adversarial skeptic review of FND-139236 draft"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099650"
lease: "LSE-156267"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_low_impl.h"
    blob: "f8f7771f2433ba5a622a35dcaa225e986225c1fe"
    lines: "7-14"
    symbol: "unconditional #include \"curves/p521_exhaustive_groups.h\" at line 12"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_low_impl.h#L7-L14"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "13-15"
    symbol: "EXHAUSTIVE_TEST_ORDER dispatch to scalar_low_impl.h"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L13-L15"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "16-24"
    symbol: "EXHAUSTIVE_TEST_ORDER #include \"curves/p521_exhaustive_groups.h\" at line 17"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L16-L24"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "19-28"
    symbol: "p521_impl.h include order (scalar_impl.h at L20 before group_impl.h at L21)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L19-L28"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/p521_exhaustive_groups.h"
    blob: "82c891fe0b1266e7ca4f6e94e6197c7c9c3818aa"
    lines: "1-66"
    symbol: "P521_EXHAUSTIVE_GROUPS_H include guard and #error whitelist"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/p521_exhaustive_groups.h#L1-L66"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "20-38"
    symbol: "EXHAUSTIVE_TEST_ORDER #error guard and P521_CONST_BITS in ecmult_const_impl.h"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L20-L38"
evidence_receipts:
  - claim: "p521/src/scalar_low_impl.h line 12 unconditionally includes curves/p521_exhaustive_groups.h, making it a second repository include site alongside p521/src/group_impl.h line 17."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read-only repository search at commit 5576d1da62415864b2046e0e208ad63f89d95258; no C compiler executed."
  - claim: "p521/src/p521_impl.h includes scalar_impl.h at line 20 before group_impl.h at line 21, so scalar_low_impl.h:12 pulls in curves/p521_exhaustive_groups.h first in exhaustive builds."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static include-order trace of p521/src/p521_impl.h, scalar_impl.h, scalar_low_impl.h, and group_impl.h."
  - claim: "p521/src/ecmult_const_impl.h lines 20-38 reject every defined EXHAUSTIVE_TEST_ORDER outside {61, 17, 7} via #error at line 31."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "Static preprocessor branch inspection; production Makefile/CI default rules audited statically."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-084303"
    note: "Merged graveyard record whose where_it_broke (lines 37-38) and Answer (line 136) falsely assert that p521/src/group_impl.h:17 is the sole #include of curves/p521_exhaustive_groups.h in the repository, omitting p521/src/scalar_low_impl.h:12."
  - type: "cites"
    target: "GRV-081250"
    note: "Prior null-result record on ecmult_const_impl.h:20-39 EXHAUSTIVE_TEST_ORDER #error guard; this record confirms TASK-099650 on ecmult_const_impl.h and documents the include-graph discrepancy in GRV-084303."
  - type: "cites"
    target: "FND-126640"
    note: "Prior finding covering missing compile-time guard blocking externally passed EXHAUSTIVE_TEST_ORDER in libsecp521r1.a and precompute_ecmult."
claim: "Merged graveyard record GRV-084303 asserts in where_it_broke (lines 37-38) and in its body Answer section (line 136) that p521/src/group_impl.h:17 is the sole #include of curves/p521_exhaustive_groups.h across the entire rbitcoin-org/libsecp521r1 repository at commit 5576d1da62415864b2046e0e208ad63f89d95258. In fact, p521/src/scalar_low_impl.h:12 (blob f8f7771f2433ba5a622a35dcaa225e986225c1fe) also unconditionally includes curves/p521_exhaustive_groups.h (reached via p521/src/scalar_impl.h:13-14 under EXHAUSTIVE_TEST_ORDER), and because p521/src/p521_impl.h includes scalar_impl.h at line 20 before group_impl.h at line 21, scalar_low_impl.h:12 is the first active include site that pulls in curves/p521_exhaustive_groups.h (defining P521_EXHAUSTIVE_GROUPS_H at line 3) so the header include guard skips re-expanding curves/p521_exhaustive_groups.h at group_impl.h:17."
severity_argument: "Informational under policy/severity.yaml (severity-3): 'A concrete, actionable clarity, documentation, or test-coverage defect that can plausibly confuse an implementer or leave a specified requirement untested.' GRV-084303 explicitly claims a 'Single compile-time gate' and 'sole #include' at group_impl.h:17; an auditor or maintainer gating or refactoring exhaustive-group inclusion at group_impl.h:17 based on GRV-084303 would miss the active earlier include path through scalar_impl.h:13-14 and scalar_low_impl.h:12. No new C library runtime defect is claimed (scalar_impl.h:13 still gates scalar_low_impl.h on EXHAUSTIVE_TEST_ORDER)."
assumptions:
  - "Static read-only inspection and git grep / git hash-object verification at rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream code was compiled or executed (protocol F2)."
  - "Default production builds remain isolated from curves/p521_exhaustive_groups.h because both scalar_impl.h:13 and group_impl.h:16 gate inclusion on #if defined(EXHAUSTIVE_TEST_ORDER)."
evidence: "At rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, git grep -n 'p521_exhaustive_groups' returns two #include directives: p521/src/group_impl.h:17 (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) and p521/src/scalar_low_impl.h:12 (blob f8f7771f2433ba5a622a35dcaa225e986225c1fe). In p521/src/p521_impl.h (blob 96863a2cd061c76388cd4fe181b1edc6cbefa648), line 20 includes scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d, lines 13-14 #if defined(EXHAUSTIVE_TEST_ORDER) -> #include scalar_low_impl.h) before line 21 includes group_impl.h, so scalar_low_impl.h:12 pulls in curves/p521_exhaustive_groups.h first. Meanwhile GRV-084303 states at lines 37-38 ('the sole #include of curves/p521_exhaustive_groups.h in the repository is p521/src/group_impl.h:17') and line 136 ('is #included in only one location: p521/src/group_impl.h:17'). Answering TASK-099650 inline: p521/src/ecmult_const_impl.h:20-38 (blob 9873ecf5e63834a4207bb501beac3e371c8aac2c) triggers #error 'Unknown EXHAUSTIVE_TEST_ORDER' at line 31 for every defined value outside {61, 17, 7}, and default production rules in p521/Makefile:69-79, p521/ci/ci.sh:121-125, and p521/ci/ci_win.bat:41-45 never define EXHAUSTIVE_TEST_ORDER (external CFLAGS/CPPFLAGS injection is already covered by FND-126640)."
finder_confidence: 0.96
prior_art: "Checked local findings/, graveyard/, open PRs on shrincsnet/shrincs.review, and live MCP duplicate_check. Zero findings or open PRs reference GRV-084303 or its sole-include claim. Analogous to accepted FND-122064 (which corrected GRV-074329's undercount of p521_ecmult_odd_multiples_table call sites across files even though all sites remained guarded). Distinct from FND-135448 (which addressed an EOF line-count error in GRV-082636 and noted both include sites only in an inline task note) and FND-126640 (missing build guard against external -DEXHAUSTIVE_TEST_ORDER)."
follow_ups:
  - title: "Direct inclusion of scalar_low_impl.h without EXHAUSTIVE_TEST_ORDER macro"
    question: "Because p521/src/scalar_low_impl.h line 12 unconditionally includes curves/p521_exhaustive_groups.h without an outer #if defined(EXHAUSTIVE_TEST_ORDER) guard inside scalar_low_impl.h itself, does direct inclusion of scalar_low_impl.h in a standalone unit test without EXHAUSTIVE_TEST_ORDER fail cleanly at p521_exhaustive_groups.h line 63 across C89 compilers?"
    why: "Confirms fail-closed preprocessing behavior when scalar_low_impl.h is included outside scalar_impl.h."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Check P521_WINDOW_A=2..6 overrides across p521_ecmult_verify_antipa and Strauss batching"
    question: "In p521/src/ecmult_impl.h lines 27-36, P521_WINDOW_A can be overridden from 2 through 6 (changing ECMULT_TABLE_SIZE_A from 1 to 16). Verify that p521_ecmult_verify_antipa, p521_ecmult, and p521_ecmult_multi_var remain free of out-of-bounds table accesses or stale odd-multiple assumptions across all five valid P521_WINDOW_A values."
    why: "Validates low-stack embedded configurations exercised in p521/ci/check_fuzz_exhaustive.sh against consensus verification routines."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# Review note claims group_impl.h is sole include of p521_exhaustive_groups.h, omitting scalar_low_impl.h

## What the text says

A merged review note on `rbitcoin-org/libsecp521r1` states twice that `p521/src/group_impl.h`, line 17 is the sole `#include` of `curves/p521_exhaustive_groups.h` in the repository and calls it the single compile-time gate isolating production builds from small-order exhaustive curves.

## The issue

This discrepancy is in that merged review note about `libsecp521r1`, not a flaw in the SHRINCS signature scheme or a runtime defect in the C library. At commit `5576d1da62415864b2046e0e208ad63f89d95258`, `curves/p521_exhaustive_groups.h` is included in two source files, not one: `p521/src/scalar_low_impl.h`, line 12 unconditionally includes it, and `p521/src/group_impl.h`, line 17 includes it inside `#if defined(EXHAUSTIVE_TEST_ORDER)`. Moreover, `p521/src/p521_impl.h` includes `scalar_impl.h` at line 20 before `group_impl.h` at line 21, so under `EXHAUSTIVE_TEST_ORDER` it is `scalar_low_impl.h`, line 12 that pulls in `curves/p521_exhaustive_groups.h` first, while `group_impl.h`, line 17 is skipped by the header include guard.

## Does it matter

Production builds stay isolated because `p521/src/scalar_impl.h`, lines 13-14 also gate `scalar_low_impl.h` on `EXHAUSTIVE_TEST_ORDER`. However, anyone relying on the merged note to audit include-graph isolation or add a compile-time restriction at `group_impl.h`, line 17 would miss the earlier, active include path through `scalar_impl.h` and `scalar_low_impl.h`.

## What would fix it

Update the merged review note to list both `#include "curves/p521_exhaustive_groups.h"` locations (`p521/src/scalar_low_impl.h`, line 12 via `p521/src/scalar_impl.h`, lines 13-14, and `p521/src/group_impl.h`, lines 16-17) and note that `scalar_low_impl.h`, line 12 is evaluated first in `p521/src/p521_impl.h`.

## Words I introduce

None. All file names, macro names, and C preprocessor terms come directly from `rbitcoin-org/libsecp521r1` and the cited review note.

---

## Detailed Verification

### 1. Exact contradiction in `graveyard/GRV-084303.md`

In `graveyard/GRV-084303.md` on `main`, two explicit statements claim a single repository-wide `#include` of `curves/p521_exhaustive_groups.h`:

- **Front matter `where_it_broke` (lines 37–39):** states that `"the sole #include of curves/p521_exhaustive_groups.h in the repository is p521/src/group_impl.h:17, guarded by #if defined(EXHAUSTIVE_TEST_ORDER) (lines 16-23)"`.
- **Body `## Answer` (line 136):** states under `"Single compile-time gate"` that `"Across the entire repository, p521/src/curves/p521_exhaustive_groups.h (lines 8-64) is #included in only one location: p521/src/group_impl.h:17, strictly inside #if defined(EXHAUSTIVE_TEST_ORDER) (lines 16-23)."`.

### 2. Pinned source verification at `PIN-EXT-ext-libsecp521r1` (`5576d1da62415864b2046e0e208ad63f89d95258`)

Running `git grep -n 'p521_exhaustive_groups'` on `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns two `#include` directives in `p521/src/`:

1. `p521/src/scalar_low_impl.h:12` (blob `f8f7771f2433ba5a622a35dcaa225e986225c1fe`):
   - Lines 10–12: `#include "util.h"`, `#include "scalar.h"`, `#include "curves/p521_exhaustive_groups.h"` (unconditional inside `scalar_low_impl.h`; gated by its caller `p521/src/scalar_impl.h:13-14`, blob `8278df4baf268279963cdadd4825db7f699ccb2d`, which wraps `#include "scalar_low_impl.h"` inside `#if defined(EXHAUSTIVE_TEST_ORDER)`).
2. `p521/src/group_impl.h:17` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`):
   - Lines 16–17: `#if defined(EXHAUSTIVE_TEST_ORDER)` followed by `#include "curves/p521_exhaustive_groups.h"`.

Moreover, in `p521/src/p521_impl.h` (blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`):
- Line 20: `#include "scalar_impl.h"`
- Line 21: `#include "group_impl.h"`

Because line 20 precedes line 21 (and likewise in `tests.c:13-14`, `precompute_ecmult.c:13-14`, and `precompute_ecmult_gen.c:13-14`), when `EXHAUSTIVE_TEST_ORDER` is defined during compilation of `secp521r1.c` / `p521_impl.h`, the preprocessor enters `scalar_impl.h:13-14` -> `scalar_low_impl.h:12` -> `curves/p521_exhaustive_groups.h` **first**. That inclusion defines `P521_EXHAUSTIVE_GROUPS_H` (lines 2–3 of `p521/src/curves/p521_exhaustive_groups.h`, blob `82c891fe0b1266e7ca4f6e94e6197c7c9c3818aa`) and evaluates its `#if EXHAUSTIVE_TEST_ORDER == 7 / 17 / 61 / #else #error` guard (lines 8–64). When line 21 later enters `group_impl.h:17`, the `#ifndef P521_EXHAUSTIVE_GROUPS_H` guard causes the second `#include` of `curves/p521_exhaustive_groups.h` to be skipped while lines 18–23 of `group_impl.h` expand using the already-defined macros.

### 3. Complete answer to `TASK-099650`

Evaluating the leased question on `p521/src/ecmult_const_impl.h` (blob `9873ecf5e63834a4207bb501beac3e371c8aac2c`):

1. **`#error` guard for unsupported `EXHAUSTIVE_TEST_ORDER` values (`p521/src/ecmult_const_impl.h:20-38`):**
   - Line 20 tests `#if defined(EXHAUSTIVE_TEST_ORDER)` (existence, not numeric truth).
   - Lines 21–29 match only `EXHAUSTIVE_TEST_ORDER == 61` (`4, 2`), `17` (`3, 2`), and `7` (`2, 2`).
   - Lines 30–31 (`#else` / `#error "Unknown EXHAUSTIVE_TEST_ORDER"`) reject every other defined value at preprocessing time (including `0`, negative numbers, `1` from bare `-DEXHAUSTIVE_TEST_ORDER`, and upstream secp256k1 values `13` or `199`).
   - Lines 33–36 define production constants `P521_CONST_GROUP_SIZE 5` and `P521_CONST_GROUPS 105` (yielding `P521_CONST_BITS = 525` via line 38) only when `EXHAUSTIVE_TEST_ORDER` is undefined.
   - In full `p521_impl.h` builds, `curves/p521_exhaustive_groups.h:63` (reached first via `scalar_low_impl.h:12`) and `precomputed_ecmult.h:34` (reached via `ecmult_impl.h:15`) independently enforce the identical `{7, 17, 61}` whitelist prior to `ecmult_const_impl.h` at `p521_impl.h:27`.
2. **Production build configurations:**
   - Default production build rules in `p521/Makefile` (lines 69–79 for `secp521r1.o`, `precomputed_ecmult*.o`, `libsecp521r1.a`), `p521/ci/ci.sh` (lines 121–125), and `p521/ci/ci_win.bat` (lines 41–45) never pass `-DEXHAUSTIVE_TEST_ORDER`. Only dedicated small-order test recipes (`p521/Makefile:129-134`, `p521/ci/ci.sh:183,209`, `p521/ci/ci_win.bat:59-60`) define `EXHAUSTIVE_TEST_ORDER` in `{7, 17, 61}`.
   - The separate build-hardening hazard where externally supplied `CFLAGS`/`CPPFLAGS` containing `-DEXHAUSTIVE_TEST_ORDER={7,17,61}` are forwarded into `libsecp521r1.a` and `precompute_ecmult` without a library-side `#error` guard is already documented in `FND-126640`.
