---
id: "FND-137332"
type: "finding"
finding_type: "discrepancy"
title: "Archived 16-bit wNAF audit pins precomputed_ecmult.h L17-24 omitting WINDOW_G"
summary: "An archived 16-bit wNAF audit cites p521/src/precomputed_ecmult.h lines 17-24 in pins[0] and prose for WINDOW_G 2..24 and ECMULT_TABLE_SIZE. At commit 5576d1da, lines 17-24 define ECMULT_WINDOW_SIZE and ECMULT_TABLE_SIZE; WINDOW_G is defined later at lines 28-32 and 40."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective source-pin and prose line-range omission in archived record GRV-086272 (lines 42-43 and 101-106) omitting WINDOW_G (L28, 30, 32, 40) from precomputed_ecmult.h:17-24; no new library defect is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098920"
lease: "LSE-153450"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-086272 lines 101-106 (pins[0], permalink #L17-L24) and prose at lines 42-43 cite p521/src/precomputed_ecmult.h lines 17-24 for WINDOW_G 2..24 and ECMULT_TABLE_SIZE, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 lines 17-24 define only ECMULT_WINDOW_SIZE (L17-22) and ECMULT_TABLE_SIZE (L24); WINDOW_G does not appear in lines 17-24 and is defined at lines 28, 30, 32 (under EXHAUSTIVE_TEST_ORDER) and line 40 (#define WINDOW_G ECMULT_WINDOW_SIZE, 16 lines past pin end 24)."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-086272.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/precomputed_ecmult.h (blob f794041dc536b4eb3ca79ae065e309f26ed501a2) L17-24 define ECMULT_WINDOW_SIZE and ECMULT_TABLE_SIZE(w), while WINDOW_G is defined at L28, L30, L32, and L40. GRV-086272 L42-43 and L101-106 cite L17-24 for WINDOW_G. Inline answer to TASK-098920: verified; in p521/src/modinv32_impl.h:186-225 (p521_modinv32_divsteps_30_var), u, v, q, r are uint32_t and the Bernstein-Yang invariant bounds |u|,|v|,|q|,|r| <= 2^30 < INT32_MAX, so casting to int32_t at L220-223 never overflows int32_t."
prior_art: "GRV-086272 cross-checked 16-bit-int wNAF lookup narrowing on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-106430 by documenting GRV-086272 pins[0] and prose omitting WINDOW_G (L28-40) from precomputed_ecmult.h:17-24. Checked merged findings, GitHub PR search for GRV-086272 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult.h"
    blob: "f794041dc536b4eb3ca79ae065e309f26ed501a2"
    lines: "26-41"
    symbol: "WINDOW_G"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult.h#L26-L41"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-086272"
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
  - title: "Verify precomputed_ecmult.h:28-40 enforces WINDOW_G range 2..24"
    question: "Does p521/src/precomputed_ecmult.h:28-40 constrain WINDOW_G across both exhaustive and production builds?"
    why: "Audits the actual WINDOW_G macro definitions omitted from the archived pin."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify ECMULT_TABLE_SIZE macro at precomputed_ecmult.h:17-24 avoids 32-bit shift overflow"
    question: "Does ECMULT_TABLE_SIZE at p521/src/precomputed_ecmult.h:17-24 avoid signed int shift overflow for WINDOW_G up to 24?"
    why: "Checks the table-size macro actually present in lines 17-24."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived 16-bit wNAF lookup audit cites `p521/src/precomputed_ecmult.h` lines 17–24 in its first source pin and prose as defining `WINDOW_G` 2..24 alongside `ECMULT_TABLE_SIZE`.

## The issue

This is a line-range omission in the archived audit note, not a new bug in the C library. At the pinned commit, lines 17–24 of `p521/src/precomputed_ecmult.h` define only `ECMULT_WINDOW_SIZE` (lines 17–22) and `ECMULT_TABLE_SIZE(w)` (line 24). `WINDOW_G` does not appear anywhere in lines 17–24; it is defined at lines 28, 30, and 32 under `EXHAUSTIVE_TEST_ORDER`, and mapped to `ECMULT_WINDOW_SIZE` at line 40 (16 lines past the cited upper bound).

## Does it matter

Impact is informational only. The underlying wNAF analysis is unchanged, but a reader following the pinned range `17-24` or its permalink for `WINDOW_G` will not find `WINDOW_G` inside lines 17–24.

## What would fix it

Extend the first source pin's line range and permalink anchor (and the matching prose citation) from `17-24` to `17-41` so both `ECMULT_WINDOW_SIZE`/`ECMULT_TABLE_SIZE` and the `WINDOW_G` definitions at lines 28–40 are covered.

## Words I introduce

None.

## Verification

1. **Archived record (`GRV-086272`):** Lines 42–43 state `precomputed_ecmult.h lines 17-24 permit WINDOW_G 2..24`, and `pins[0]` (lines 101–106) records `path: "p521/src/precomputed_ecmult.h"`, `blob: "f794041dc536b4eb3ca79ae065e309f26ed501a2"`, `lines: "17-24"`, `symbol: "WINDOW_G 2..24 and long ECMULT_TABLE_SIZE"`.
2. **Pinned source (`p521/src/precomputed_ecmult.h` at `5576d1da62415864b2046e0e208ad63f89d95258`):** Lines 17–22 bound `ECMULT_WINDOW_SIZE` in `2..24` and line 24 defines `ECMULT_TABLE_SIZE(w)`; `WINDOW_G` is defined at lines 28, 30, 32 (`EXHAUSTIVE_TEST_ORDER`) and line 40 (`#define WINDOW_G ECMULT_WINDOW_SIZE`).
3. **Inline answer to `TASK-098920`:** Verified. In `p521/src/modinv32_impl.h:186-225` (`p521_modinv32_divsteps_30_var`), `u`, `v`, `q`, and `r` are unsigned `uint32_t` (wrapping modulo `2^32` with no signed overflow UB), and the 30-step Bernstein-Yang invariant guarantees `|u|, |v|, |q|, |r| <= 2^30 < INT32_MAX` (verified by `det == 2^30` at L224), so casting to `int32_t` at L220–223 stays strictly within `int32_t` range.
