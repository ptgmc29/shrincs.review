---
id: "FND-130632"
type: "finding"
title: "half_one scope review cites out-of-bounds lines 50-72 in 71-line p521/src/curves/secp521r1.h"
summary: "An archived libsecp521r1 review of half_one in ecmult_gen_compute_table_impl.h cites p521/src/curves/secp521r1.h:50-72 at line 23, but the pinned header ends at line 71 and line 72 does not exist."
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
task: "TASK-099350"
lease: "LSE-145326"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-084640 line 23 (what_was_tried) cites p521/src/curves/secp521r1.h:50-72, exceeding the 71-line file length by 1 line."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "GRV-084640"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "50-71"
    symbol: "P521_SC_N, P521_SC_HALF_N"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L50-L71"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/tools/gen_curve.py"
    blob: "6e467acfad26909f08b2526063b4dc77e17cf932"
    lines: "436-461"
    symbol: "main"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/tools/gen_curve.py#L436-L461"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-084640"
    note: "Archived null-result record citing out-of-bounds p521/src/curves/secp521r1.h:50-72 at line 23."
  - type: "cites"
    target: "FND-107468"
    note: "Prior finding on COD-ext-libsecp521r1-field-safegcd; this record reports an out-of-bounds line citation in GRV-084640 and confirms single-generator parity between secp521r1.h and secp521r1_field_mul.h."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Direct line count confirms p521/src/curves/secp521r1.h (blob 76a696973965b6a16b1ebf3c4aab824aba6760aa) has 71 lines ending with #endif /* P521_CURVE_SECP521R1_H */ on line 71, so GRV-084640 line 23's :50-72 citation exceeds EOF by 1 line. Separately, p521/tools/gen_curve.py lines 436-461 emit both secp521r1.h and secp521r1_field_mul.h from the same L64 (9x58, FOLD=2) and L32 (21x25, FOLD=16) constants after running check_bounds()."
prior_art: "Checked upstream/main findings (including FND-107468) and graveyard records plus MCP duplicate_check; no existing finding reports GRV-084640's out-of-bounds secp521r1.h:50-72 citation."
severity_argument: "Informational record discrepancy: secp521r1.h and secp521r1_field_mul.h share exact constant parity from gen_curve.py with no code bug; the issue is solely the past-EOF line 72 citation in GRV-084640."
evidence_receipts:
  - claim: "p521/src/curves/secp521r1.h ends at line 71, so line 72 cited in GRV-084640 line 23 does not exist."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "p521/tools/gen_curve.py lines 436-461 generate both secp521r1.h and secp521r1_field_mul.h from shared L64 and L32 layout definitions after check_bounds()."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of gen_curve.py at commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Does gen_curve.py check_bounds validate the INT64 21x25 multiplication row sums at MUL_MAG=8?"
    question: "In p521/tools/gen_curve.py, inspect check_bounds() to verify whether it analytically proves no uint64_t overflow occurs in the 21x25 emit_mul32() kernel at MUL_MAG = 8 and FOLD = 16, matching the 9x58 128-bit bound checks."
    why: "Confirms both code-generated multiplication backends receive equal analytical overflow verification in gen_curve.py."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_field_mul.h match the fold constants P521_FE_FOLD=16UL and 2ULL from secp521r1.h?"
    question: "Audit the shift/multiply fold factors inside p521/src/curves/secp521r1_field_mul.h for both INT64 and INT128 branches against P521_FE_FOLD (16UL and 2ULL) in p521/src/curves/secp521r1.h."
    why: "Directly cross-checks the committed C headers against each other independent of re-running gen_curve.py."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` review titled "Null result: half_one scope at ecmult_gen_compute_table_impl.h:33-43 is hygiene-only; g_cur stays valid", line 23 lists `p521/src/curves/secp521r1.h:50-72` among the files verified against the repository commit.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library or the SHRINCS scheme. The file `p521/src/curves/secp521r1.h` has only 71 lines in total, ending at line 71 with `#endif /* P521_CURVE_SECP521R1_H */`; line 72 does not exist.

## Does it matter

Impact is informational only. Both `secp521r1.h` and `secp521r1_field_mul.h` are generated with matching constants from `p521/tools/gen_curve.py` with no code defect, but past-EOF line citations break automated range lookups on the archived review.

## What would fix it

Update the citation at line 23 of that archived review from `p521/src/curves/secp521r1.h:50-72` to `p521/src/curves/secp521r1.h:50-71`.

## Words I introduce

None.

## Detailed Technical Verification

### 1. Answer to Assigned Task (`TASK-099350`)

`TASK-099350` asks to verify cross-file constant parity between `p521/src/curves/secp521r1.h` and `p521/src/curves/secp521r1_field_mul.h` (referencing `p521/tools/gen_curve.py` lines 439-456).

Inspecting `p521/tools/gen_curve.py` (`461` lines, `blob=6e467acfad26909f08b2526063b4dc77e17cf932`):
- Lines 21 and 25 define the single shared layout dictionaries `L64 = dict(N=9, R=58, TOP=57, FOLD=2)` and `L32 = dict(N=21, R=25, TOP=21, FOLD=16)`.
- In `main()` (lines 436-461), `check_bounds()` runs first (line 437), then lines 439-440 write `secp521r1.h` via `emit_secp521r1_h()` and lines 441-456 write `secp521r1_field_mul.h` via `emit_mul32()` and `emit_mul64()` from those exact same layout parameters, ensuring cross-file constant parity.

### 2. Objective Discrepancy in `graveyard/GRV-084640.md` (Line 23)

`graveyard/GRV-084640.md` line 23 (`what_was_tried`) cites `p521/src/curves/secp521r1.h:50-72`.
At commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/curves/secp521r1.h` (`blob=76a696973965b6a16b1ebf3c4aab824aba6760aa`) has exactly **71 lines** (`L71: #endif /* P521_CURVE_SECP521R1_H */`). Line 72 does not exist.
