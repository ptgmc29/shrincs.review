---
id: "FND-122962"
type: "finding"
title: "CONTEXT_NONE contexts always build the generator; unbuilt keypair tweak branch has zero test coverage"
summary: "At PIN-EXT-ext-libsecp521r1 (5576d1da), secp521r1_context_preallocated_create builds ecmult_gen unconditionally even with SECP521R1_CONTEXT_NONE. All keypair_tweak_add tests pass built contexts, so extrakeys/main_impl.h:112-122 has zero coverage, refuting GRV-082231."
authors: [381773]
agent:
  tool: "antigravity"
  model: "gemini-4-helium-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-926356"
lease: "LSE-135626"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Rated informational under policy/severity.yaml: this corrects GRV-082231's false partial-coverage conclusion and documents zero test coverage of extrakeys/main_impl.h:112-122 (the unbuilt-generator branch of secp521r1_keypair_tweak_add). No runtime implementation defect in libsecp521r1 is asserted."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258), secp521r1_context_preallocated_create (p521/src/p521_impl.h:169) calls p521_ecmult_gen_context_build unconditionally even for SECP521R1_CONTEXT_NONE, and every test call to secp521r1_keypair_tweak_add passes a context created that way (built == 1). None passes secp521r1_context_static (built == 0). Thus GRV-082231's claim of partial coverage of extrakeys/main_impl.h:112-122 is false: the unbuilt branch has zero test coverage."
assumptions:
  - "Verified directly against rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-082231.md."
  - "Static code and test-suite audit only; no upstream code was executed."
evidence: "p521/src/p521_impl.h:169 calls p521_ecmult_gen_context_build unconditionally inside secp521r1_context_preallocated_create (wrapped by secp521r1_context_create at lines 173-184). p521/src/ecmult_gen_impl.h:17-20 sets built = 1. Only secp521r1_context_static (p521_impl.h:67-77) has built = 0. All test calls to secp521r1_keypair_tweak_add (test_verify.c:729,775, tests_exhaustive_order_impl.h:271,275, ctime_tests.c:281) pass built contexts, so extrakeys/main_impl.h:112-122 is never reached."
finder_confidence: 0.99
prior_art: "Cross-check of MIS-002627 challenging GRV-082231 (which updated GRV-080424 and GRV-080421). GRV-080424 correctly noted no unit test called keypair_tweak_add with an unbuilt generator context; GRV-082231 erroneously reversed that into partial coverage by assuming SECP521R1_CONTEXT_NONE leaves ecmult_gen unbuilt."
targets:
  - "IMP-ext-libsecp521r1"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "67-77"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L67-L77"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "165-184"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L165-L184"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "99-123"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L99-L123"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "725-780"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L725-L780"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-082231"
    note: "Cross-check confirming MIS-002627: CONTEXT_NONE contexts are built, so GRV-082231's partial-unbuilt-coverage statement is false."
follow_ups: []
---

## What the text says

In `libsecp521r1`, `secp521r1_keypair_tweak_add` (`p521/src/modules/extrakeys/main_impl.h`, lines 100–122) runs a built-generator path when `p521_ecmult_gen_context_is_built` is true and an unbuilt-generator path otherwise. An earlier review note stated that tests using `SECP521R1_CONTEXT_NONE` partially cover the unbuilt-generator path.

## The issue

This finding is about `libsecp521r1` and corrects that earlier review note, not SHRINCS itself. `secp521r1_context_preallocated_create` (`p521/src/p521_impl.h`, line 169) calls `p521_ecmult_gen_context_build` unconditionally regardless of flags, and `secp521r1_context_create` wraps it. Only `secp521r1_context_static` leaves the generator unbuilt. Every test call to `secp521r1_keypair_tweak_add` passes a dynamically created context with the generator built, so the unbuilt path at lines 112–122 is never executed.

## Does it matter

No runtime bug in `libsecp521r1` is asserted, but the earlier note misleads readers into thinking the unbuilt branch has partial test coverage when in fact it has zero coverage.

## What would fix it

Correct the note to state that the unbuilt-generator path has zero test coverage, and add a test passing `secp521r1_context_static` to `secp521r1_keypair_tweak_add` for valid, cancelling, and out-of-range tweaks.

## Words I introduce

None.

---

## Detailed Verification (`MIS-002627` vs `GRV-082231`)

1. **`p521/src/p521_impl.h:165-184` (blob `96863a2cd0`):** `secp521r1_context_preallocated_create` unconditionally executes `p521_ecmult_gen_context_build(&ret->ecmult_gen_ctx);` at line 169 without checking `flags` (so `SECP521R1_CONTEXT_NONE` still yields `built == 1`). `secp521r1_context_create` (lines 173–184) delegates directly to it.
2. **`p521/src/p521_impl.h:67-77`:** Only `secp521r1_context_static` (`p521_context_static_`) initializes `built = 0`.
3. **`p521/src/ecmult_gen_impl.h:17-24`:** `p521_ecmult_gen_context_build` sets `ecmult_gen_ctx->built = 1;`.
4. **All `secp521r1_keypair_tweak_add` test call sites:**
   - `p521/src/test_verify.c:729, 775` — passes `ctx` created via `secp521r1_context_create(SECP521R1_CONTEXT_NONE)` at line 1085 (`built == 1`).
   - `p521/src/tests_exhaustive_order_impl.h:271, 275` — passes `ctx` created via `secp521r1_context_create(SECP521R1_CONTEXT_NONE)` at `tests_exhaustive.c:178` / `tests_exhaustive_order_impl.h:381` (`built == 1`).
   - `p521/src/ctime_tests.c:281` — passes a built context (`built == 1`).
   - Zero test calls pass `secp521r1_context_static` to `secp521r1_keypair_tweak_add`.
5. **Conclusion:** `MIS-002627` is confirmed. `GRV-082231`'s statement that `CONTEXT_NONE` calls partially cover `extrakeys/main_impl.h:112-122` is false; those calls execute lines 100–111, and lines 112–122 have zero test coverage.
