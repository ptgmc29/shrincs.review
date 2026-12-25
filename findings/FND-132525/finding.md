---
id: "FND-132525"
type: "finding"
finding_type: "discrepancy"
title: "Archived ecmult note falsely attributes Strauss L600-605 to Pippenger"
summary: "An archived odd-multiples note asserts that the Pippenger path builds pj with p521_gej_set_ge at ecmult_impl.h:605 (lines 42-44) and spawns a Pippenger callback follow-up (lines 79-80). At commit 5576d1da Pippenger does not exist in p521/; L600-605 are inside p521_ecmult_strauss_batch."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective architectural falsehood in archived review record GRV-074052 lines 42-44 and 79-80 claiming a Pippenger path and Pippenger callback exist at p521/src/ecmult_impl.h:600-605 when p521/ contains 0 Pippenger occurrences and L600-605 belong to p521_ecmult_strauss_batch; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097697"
lease: "LSE-147328"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-074052 lines 42-44 state that the Pippenger path builds pj with p521_gej_set_ge at line 605 from a callback point checked non-infinity at line 600, and lines 79-80 spawn a follow-up on the Pippenger callback boundary, whereas at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 Pippenger does not exist anywhere in p521/ (0 matches) and lines 600-605 belong to batched Strauss p521_ecmult_strauss_batch."
assumptions:
  - "Case-insensitive symbol search and read-only line inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-074052.md; no upstream C code was compiled or executed."
evidence: "Git grep -i pippenger under p521/ at 5576d1da returns 0 matches; p521/src/ecmult_impl.h:556-656 (blob 013586ad1456fa80b01f699955f872480ee61c04) is p521_ecmult_strauss_batch (lines 600-605 are inside its callback loop). Answering TASK-097697: no Pippenger implementation exists in p521_ecmult_multi_var (p521/src/ecmult_impl.h:661-694); instead, p521_ecmult_multi_var dispatches strictly between p521_ecmult_multi_simple_var (L494-521) and batched Strauss p521_ecmult_strauss_batch (L556-656), which handles 521-bit scalars via P521_WNAF_LEN = 522 wNAF slots at width WINDOW_A."
prior_art: "GRV-074052 audited odd-multiples z=1 caller invariants on IMP-ext-libsecp521r1; differs from prior accepted finding FND-106430 (COD-ext-libsecp521r1-scalar-group-ecmult) by refuting GRV-074052's false Pippenger path claim at lines 42-44 and 79-80 and answering TASK-097697. Checked merged findings, GitHub PR search for GRV-074052 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-074052"
    note: "Refutes false Pippenger path attribution for p521/src/ecmult_impl.h:600-605 at GRV-074052 lines 42-44 and 79-80."
  - type: "cites"
    target: "FND-106430"
    note: "Prior accepted finding on COD-ext-libsecp521r1-scalar-group-ecmult; this finding addresses an unrelated Pippenger misattribution in GRV-074052."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "595-610"
    symbol: "p521_ecmult_strauss_batch callback loop (not Pippenger)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "661-694"
    symbol: "p521_ecmult_multi_var (simple_var + Strauss only)"
follow_ups:
  - title: "Verify callback point validation contract before p521_gej_set_ge in p521_ecmult_strauss_batch at ecmult_impl.h:600-605"
    question: "In p521_ecmult_strauss_batch (p521/src/ecmult_impl.h:600-605), do all internal callers supplying cb guarantee that returned points are on-curve before p521_gej_set_ge?"
    why: "Corrects GRV-074052's follow-up from nonexistent Pippenger to actual p521_ecmult_strauss_batch."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Verify p521_strauss_max_points chunk sizing arithmetic in ecmult_impl.h:529-554 for 521-bit structs"
    question: "Does p521_strauss_max_points in p521/src/ecmult_impl.h:529-554 compute exact per-point scratch bytes for P-521 p521_ge, p521_fe, and 522-byte wNAF tables without overflow?"
    why: "Audits the actual multi-scalar batch sizing path used by p521_ecmult_multi_var in TASK-097697."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

In an archived null-result note on odd-multiples table inputs in `rbitcoin-org/libsecp521r1`, lines 42-44 state: `"The Pippenger path likewise builds pj with p521_gej_set_ge at line 605 from a callback point checked non-infinity at line 600"`, and lines 79-80 create a follow-up titled `"pippenger callback point validation boundary"`.

## The issue

This discrepancy is an objective architectural falsehood in the archived note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. At pinned commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/` contains **no Pippenger implementation** (`git grep -i pippenger -- p521/` returns **0 matches**). Lines `600-605` of `p521/src/ecmult_impl.h` are inside **`p521_ecmult_strauss_batch`** (`L556-656`), which implements batched **Strauss** wNAF multiplication; `p521_ecmult_multi_var` (`L661-694`) only dispatches between `p521_ecmult_multi_simple_var` and `p521_ecmult_strauss_batch`.

## Does it matter

Claiming a Pippenger path and callback exist in `p521/src/ecmult_impl.h` propagates false architecture assumptions into follow-up tasks (including bucket-window and Pippenger-callback audits against code that does not exist). The C code itself is unaffected.

## What would fix it

Replace `Pippenger` with `batched Strauss (p521_ecmult_strauss_batch)` at lines 42-44 and lines 79-80 of the archived note.

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-074052.md` lines 42-44 and 79-80** attribute `p521/src/ecmult_impl.h:600-605` to a Pippenger path and Pippenger callback.
- `git grep -i pippenger -- p521/` returns **0 matches**; `p521/src/ecmult_impl.h:556-656` is `p521_ecmult_strauss_batch`.

## Task Answer (`TASK-097697`)

`p521_ecmult_multi_var` (`p521/src/ecmult_impl.h:661-694`) does **not** implement Pippenger at all (`0` occurrences of Pippenger in `p521/`). It uses only `p521_ecmult_multi_simple_var` (`L494-521`, fallback when `scratch == NULL`, `n <= 1`, or `max_chunk < 2`) and batched Strauss `p521_ecmult_strauss_batch` (`L556-656`), which handles 521-bit scalars using `P521_WNAF_LEN = 522` wNAF digits of window width `WINDOW_A`.
