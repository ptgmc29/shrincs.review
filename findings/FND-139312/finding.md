---
id: "FND-139312"
type: "finding"
title: "Null-result record falsely claims exhaustive orders 7, 17, 61 trigger h == 0 and overruns zaddu pin"
summary: "GRV-086570 claims EXHAUSTIVE_TEST_ORDER 7, 17, and 61 trigger p521_coz_zaddu h == 0 via coefficients <= 31; 61 > 31 is impossible, and ecmult_impl.h:18-25 shrinks WINDOW_A to 3, 4, 5 so max |k| is 3 < 7, 7 < 17, 15 < 61. Also pins p521_coz_zaddu as L298-356 vs L302-331."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-104896"
lease: "LSE-156729"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Purely archival audit-record discrepancy: GRV-086570 makes an arithmetic and macro-configuration error about EXHAUSTIVE_TEST_ORDER 7, 17, and 61 triggering p521_coz_zaddu h == 0 and overruns its p521_coz_zaddu pin by 25 lines, with no runtime code defect."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
prior_art: "Checked prior merged findings on COD-ext-libsecp521r1-scalar-group-ecmult (FND-108185) and open pull requests; none report this exhaustive-order arithmetic contradiction and pin overrun in GRV-086570."
claim: "graveyard/GRV-086570.md falsely asserts that EXHAUSTIVE_TEST_ORDER curves of orders 7, 17, and 61 can trigger h == 0 in p521_coz_odd_multiples_build because a coefficient <= 31 can be a multiple of the group order; 61 > 31 cannot divide any nonzero |k| <= 31, and p521/src/ecmult_impl.h lines 18-25 shrink WINDOW_A to 3, 4, and 5 for orders 7, 17, and 61 so max |2j+1| is 3 < 7, 7 < 17, and 15 < 61. GRV-086570 also pins p521_coz_zaddu to ecmult_impl.h:298-356 instead of lines 302-331."
assumptions:
  - "All source citations in GRV-086570 refer to rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - "ECMULT_TABLE_SIZE(w) is defined as (1L << ((w) - 2)) at p521/src/precomputed_ecmult.h line 24."
evidence: "Direct inspection of graveyard/GRV-086570.md lines 27-35 against p521/src/ecmult_impl.h lines 18-36 and 298-356 and p521/src/precomputed_ecmult.h line 24."
finder_confidence: 0.99
evidence_receipts:
  - claim: "p521/src/ecmult_impl.h lines 18-25 set WINDOW_A to 5 for order 61, 4 for order 17, and 3 for order 7, giving n = ECMULT_TABLE_SIZE(WINDOW_A) = 8, 4, and 2, so max |k| = 2(n-1)+1 is 15 < 61, 7 < 17, and 3 < 7; none of orders 7, 17, or 61 divides any nonzero coefficient."
    method: "source"
    pin_index: 0
    result: "supports"
    limitations: "Static source read and exact integer arithmetic; no upstream code executed."
  - claim: "p521_coz_zaddu spans p521/src/ecmult_impl.h lines 302-331 (comment 298-301), whereas lines 336-355 define p521_coz_odd_multiples_build and line 356 is blank."
    method: "source"
    pin_index: 2
    result: "supports"
    limitations: "Static line-by-line inspection of commit-pinned source."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "18-36"
    symbol: "WINDOW_A under EXHAUSTIVE_TEST_ORDER (5 for 61, 4 for 17, 3 for 7) and ECMULT_TABLE_SIZE_A"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L18-L36"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult.h"
    blob: "f794041dc536b4eb3ca79ae065e309f26ed501a2"
    lines: "24-35"
    symbol: "ECMULT_TABLE_SIZE(w) macro and supported EXHAUSTIVE_TEST_ORDER values"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult.h#L24-L35"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "298-355"
    symbol: "p521_coz_zaddu (L302-331) and p521_coz_odd_multiples_build (L336-355)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L298-L355"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-086570"
    note: "Target null-result record falsely claiming orders 7, 17, and 61 can trigger p521_coz_zaddu h == 0 and overrunning the p521_coz_zaddu pin span."
  - type: "cites"
    target: "FND-108185"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult."
follow_ups:
  - title: "Verify p521_coz_odd_multiples_build fallback reachability across all EXHAUSTIVE_TEST_ORDER builds"
    question: "Since WINDOW_A shrinks to 3, 4, and 5 for EXHAUSTIVE_TEST_ORDER 7, 17, and 61 (ecmult_impl.h:18-25), yielding max odd multiple 3, 7, and 15 strictly below the group order, verify whether any exhaustive test actually reaches the p521_coz_zaddu h == 0 fallback in p521_ecmult_verify_antipa."
    why: "Determines whether the h == 0 fallback in p521_ecmult_verify_antipa is exercised at all by the exhaustive test suite."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit p521_coz_dblu_ge z_acc == 0 fallback at ecmult_impl.h:343-346 for y == 0 points"
    question: "In p521/src/ecmult_impl.h lines 343-346, verify whether any valid or exhaustive-order curve point has y == 0 and triggers z_acc == 0 in p521_coz_dblu_ge."
    why: "Checks the other early-return path in p521_coz_odd_multiples_build across both production and exhaustive test curves."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The null-result record on `p521_coz_zaddu` derives that `h == 0` needs a nonzero coefficient at most 31 divisible by the group order, then states that tiny `EXHAUSTIVE_TEST_ORDER` curves of orders 7, 17, and 61 satisfy that condition. It also cites `p521/src/ecmult_impl.h` lines 298 to 356 for `p521_coz_zaddu`.

## The issue

This discrepancy concerns an arithmetic and configuration error plus a line overrun in that review record rather than a defect in SHRINCS or `libsecp521r1`. First, 61 exceeds 31 and cannot divide any nonzero coefficient at most 31. Second, `p521/src/ecmult_impl.h` lines 18 to 25 shrink `WINDOW_A` to 3, 4, and 5 for orders 7, 17, and 61, yielding maximum coefficients 3, 7, and 15 — strictly below each prime order, so none triggers `h == 0`. Third, `p521_coz_zaddu` ends at line 331, not 356.

## Does it matter

Informational only. The NIST P-521 conclusion holds, but claiming exhaustive test orders 7, 17, and 61 reach the `h == 0` branch misstates test coverage.

## What would fix it

State that orders 7, 17, and 61 keep `2n - 1` below the group order (3, 7, and 15), and change the `p521_coz_zaddu` span to lines 298 to 331.

## Words I introduce

None.

## Detailed technical verification

At `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. **Exhaustive-order divisibility error (`graveyard/GRV-086570.md` line 28):**
   - `p521/src/precomputed_ecmult.h` line 24 defines `#define ECMULT_TABLE_SIZE(w) (1L << ((w) - 2))`.
   - `p521/src/ecmult_impl.h` lines 18–25 and 36 configure `WINDOW_A` and `n = ECMULT_TABLE_SIZE_A` per `EXHAUSTIVE_TEST_ORDER`:
     | `EXHAUSTIVE_TEST_ORDER` | `WINDOW_A` (`ecmult_impl.h`) | `n = 1 << (WINDOW_A - 2)` | Loop `j` (`1..n-1`) | Nonzero `k` in `{2j-3, 2j+1}` | Max `|k|` vs order | Divisible? |
     |---:|---:|---:|---|---|---:|---|
     | `7` | `3` (L24) | `2` | `1` | `{-1, 3}` | `3 < 7` | **No** |
     | `17` | `4` (L22) | `4` | `1..3` | `{-1, 1, 3, 5, 7}` | `7 < 17` | **No** |
     | `61` | `5` (L20) | `8` | `1..7` | `{-1, 1, 3, ..., 15}` | `15 < 61` | **No** (even `31 < 61`) |
   - Because every supported exhaustive order is prime and strictly larger than the maximum coefficient `2(n - 1) + 1`, none of orders 7, 17, or 61 can divide any `(2j - 3)` or `(2j + 1)` in `p521_coz_odd_multiples_build`.
2. **Line-span overruns (`graveyard/GRV-086570.md` lines 27, 34–35):**
   - `pins[0]` cites `p521/src/ecmult_impl.h` lines `298-356` with `symbol: "p521_coz_zaddu"`. In fact, `p521_coz_zaddu` spans lines `302-331` (doc comment `298-301`); lines `336-355` are `p521_coz_odd_multiples_build` (doc comment `333-335`) and line `356` is blank.
   - `what_was_tried` (line 27) also cites `p521_coz_odd_multiples_build` as `lines 336-356`, overrunning its closing brace at line `355` onto blank line `356`.

No upstream code was compiled or executed.
