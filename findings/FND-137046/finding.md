---
id: "FND-137046"
type: "finding"
finding_type: "discrepancy"
title: "Archived wNAF audit pins ecmult_impl.h L389-411 as p521_ecmult instead of verify_antipa"
summary: "The fourth source pin in an archived wNAF-bounds audit cites p521/src/ecmult_impl.h lines 389-411 with symbol p521_ecmult. At commit 5576d1da, p521_ecmult ends at line 257; lines 389-411 reside 132 lines later inside a different function, p521_ecmult_verify_antipa (L385-492)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective 132-line function misattribution in archived record GRV-080973 lines 59-64 (labels p521_ecmult_verify_antipa at ecmult_impl.h:389-411 as p521_ecmult); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098702"
lease: "LSE-153143"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-080973 lines 59-64 (pins[3]) pin p521/src/ecmult_impl.h lines 389-411 (and permalink #L389-L411) with symbol p521_ecmult, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 p521_ecmult spans lines 176-257 (followed by four p521_coz_* helpers) and lines 389-411 actually lie 132 lines later inside p521_ecmult_verify_antipa (lines 385-492)."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-080973.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04) defines p521_ecmult at L176-257 and p521_ecmult_verify_antipa at L385-492; GRV-080973 L59-64 labels L389-411 as p521_ecmult. Inline answer to TASK-098702: yes, in p521/src/group_impl.h:479-496 (p521_gej_impl_double), all p521_fe_mul/p521_fe_sqr operands have magnitude <= 6 (t1 mag 6, t2 mag 5 at L479; t1 mag 5 at L485; t1 mag 6, l mag 2 at L496), strictly below the contractual max input magnitude 8 (secp521r1_field_mul.h:85-86), leaving ample accumulator headroom."
prior_art: "GRV-080973 audited wNAF array bounds on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-106430 by documenting GRV-080973 pins[3] misattributing ecmult_impl.h:389-411 (inside p521_ecmult_verify_antipa) to p521_ecmult. Checked merged findings, GitHub PR search for GRV-080973 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "385-415"
    symbol: "p521_ecmult_verify_antipa"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L385-L415"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-080973"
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
  - title: "Verify p521_ecmult_verify_antipa at ecmult_impl.h:385-415 bounds wNAF window lengths"
    question: "Does p521_ecmult_verify_antipa at p521/src/ecmult_impl.h:385-415 bound wnaf_v and wnaf_u within P521_WNAF_HALF_LEN?"
    why: "Audits the actual function occupying lines 389-411 of the misattributed pin."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_ecmult at ecmult_impl.h:176-300 handles na == 0 and ng == 0"
    question: "Does p521_ecmult at p521/src/ecmult_impl.h:176-300 return infinity cleanly when both scalars are zero?"
    why: "Checks edge-case handling in the actual p521_ecmult function at lines 176-257."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The fourth source pin in an archived wNAF-bounds audit cites `p521/src/ecmult_impl.h` lines 389–411 and labels them with the symbol `p521_ecmult`.

## The issue

This is a function misattribution in the archived audit record, not a bug in the C library. At the pinned commit, `p521_ecmult` spans lines 176–257 (followed by four `p521_coz_*` helpers). Lines 389–411 lie 132 lines past the end of `p521_ecmult`, inside a completely separate function: `p521_ecmult_verify_antipa` (lines 385–492).

## Does it matter

Impact is informational only. Both `p521_ecmult` and `p521_ecmult_verify_antipa` operate as written, but labeling lines 389–411 as `p521_ecmult` conflates the general two-scalar multiplication routine with the 2D Antipa verification routine in the archived record.

## What would fix it

Update the fourth source pin's symbol from `p521_ecmult` to `p521_ecmult_verify_antipa`.

## Words I introduce

None.

## Verification

1. **Archived record (`GRV-080973`, lines 59–64):** `pins[3]` records `path: "p521/src/ecmult_impl.h"`, `blob: "013586ad1456fa80b01f699955f872480ee61c04"`, `lines: "389-411"`, `symbol: "p521_ecmult"`, permalink `#L389-L411`.
2. **Pinned source (`p521/src/ecmult_impl.h` at `5576d1da62415864b2046e0e208ad63f89d95258`, blob `013586ad1456fa80b01f699955f872480ee61c04`):**
   - `p521_ecmult` spans lines 176–257.
   - `p521_ecmult_verify_antipa` spans lines 385–492; lines 389–411 declare its `wnaf_w0`/`wnaf_w1` arrays and call `p521_ecmult_wnaf_i8` on `v` and `u`.
3. **Inline answer to `TASK-098702`:** Yes. In `p521/src/group_impl.h:479-496` (`p521_gej_impl_double`), every `p521_fe_mul` and `p521_fe_sqr` input has magnitude `<= 6` (`t1` mag 6 and `t2` mag 5 at L479; `t1` mag 5 at L485; `t1` mag 6 and `l` mag 2 at L496), strictly below the contractual maximum input magnitude 8 (`p521/src/curves/secp521r1_field_mul.h:85-86`, where worst-case 9x58 accumulators reach `15 * 2^124 = 93.75%` of `2^128` at mag 8), so no overflow can occur.
