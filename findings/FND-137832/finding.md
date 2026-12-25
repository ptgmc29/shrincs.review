---
id: "FND-137832"
type: "finding"
finding_type: "discrepancy"
title: "Archived split-G audit states P521_WNAF_HALF_LEN=262 instead of 265"
summary: "An archived split-G audit states in its summary that both half-width wNAFs fit P521_WNAF_HALF_LEN=262. At commit 5576d1da, p521/src/curves/secp521r1.h line 69 defines P521_WNAF_HALF_LEN as 265, and p521/src/ecmult_impl.h line 179 comments two 265-entry split-G halves."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective constant-value misstatement in archived record GRV-073423 line 6 (P521_WNAF_HALF_LEN=262 vs actual 265); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099128"
lease: "LSE-154032"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-073423 line 6 states 'Both wNAFs fit P521_WNAF_HALF_LEN=262', whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 p521/src/curves/secp521r1.h line 69 defines '#define P521_WNAF_HALF_LEN 265' and p521/src/ecmult_impl.h line 179 documents two 265-entry split-G halves."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-073423.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/curves/secp521r1.h:69 (blob 76a696973965b6a16b1ebf3c4aab824aba6760aa) defines '#define P521_WNAF_HALF_LEN 265' (giving 2 * P521_WNAF_HALF_LEN = 530 >= P521_WNAF_LEN = 522 at ecmult_impl.h:193), and ecmult_impl.h:179 (blob 013586ad1456fa80b01f699955f872480ee61c04) comments 'two 265-entry split-G halves', contradicting GRV-073423 line 6 ('P521_WNAF_HALF_LEN=262'). Inline answer to TASK-099128: yes, in p521/tools/verify_safegcd_bound.py:160-188 (blob 314f1ed124e9ed2fd16ec68c6d66b9140badcbf4), P_pos starts from the centrally symmetric unit diamond [(+-1,0),(0,+-1)] and P_neg from [(0,0)], and every transition matrix M_* (L136-147) is linear (M(-v)=-M(v)), so convex-hull fixed-point iteration preserves (-f,-g) in P at every step and covers opposite-sign divstep updates."
prior_art: "GRV-073423 audited split-G equivalence on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-130272 by documenting GRV-073423 line 6 misstating P521_WNAF_HALF_LEN as 262 instead of 265. Checked merged findings, GitHub PR search for GRV-073423 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "66-70"
    symbol: "P521_WNAF_HALF_LEN"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L66-L70"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "178-195"
    symbol: "wnaf_ng_buf"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L178-L195"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-073423"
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
  - title: "Does verify_safegcd_bound.py check all 8 Theorem 1 boundary inclusions explicitly?"
    question: "In p521/tools/verify_safegcd_bound.py lines 199-211, does the vertex-by-vertex inclusion check verify every transition matrix M_pos_d, M_neg_a, M_neg_b, M_32_d, M_m32_a, M_m32_b, M_m52_a, and M_m52_b against its target hull?"
    why: "Confirms complete machine-checked coverage of all eight Theorem 1 finite transition inclusions."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_ecmult_wnaf_g handle len=P521_WNAF_HALF_LEN without overflow when w0=2^261-1?"
    question: "In p521/src/ecmult_impl.h lines 134-169 and 220-226, when p521_scalar_split_g produces the maximum w0 = 2^261 - 1, what is the exact peak index written inside wnaf_ng0[0..264] and does carry always reach 0?"
    why: "Verifies exact wNAF digit headroom against the real 265-entry buffer length."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived split-generator scalar multiplication audit states in its summary that both half-width signed wNAFs fit `P521_WNAF_HALF_LEN=262`.

## The issue

The archived summary conflates the 262-digit bound on `w0` with the macro value itself. At the pinned commit, `p521/src/curves/secp521r1.h` line 69 defines `#define P521_WNAF_HALF_LEN 265`, and `p521/src/ecmult_impl.h` line 179 explicitly comments that the shared wNAF buffer holds either two 265-entry split halves or one 522-entry full-width wNAF (`2 * 265 = 530 >= 522`).

## Does it matter

Impact is informational only. The actual buffer has three more entries per half than the archived summary reports, so split-generator multiplication safety is unaffected, but downstream readers relying on the summary would misread the macro definition and stack buffer size (`2 * 265 = 530` entries, not `524`).

## What would fix it

Update the summary phrase from `P521_WNAF_HALF_LEN=262` to `P521_WNAF_HALF_LEN=265` (noting that the 262-digit wNAF bound fits strictly within the 265-entry buffer).

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-073423.md` line 6 (`Both wNAFs fit P521_WNAF_HALF_LEN=262`).
2. Verified `p521/src/curves/secp521r1.h` line 69 at commit `5576d1da62415864b2046e0e208ad63f89d95258` (blob `76a696973965b6a16b1ebf3c4aab824aba6760aa`): `#define P521_WNAF_HALF_LEN 265`.
3. Verified `p521/src/ecmult_impl.h` lines 179-193 (blob `013586ad1456fa80b01f699955f872480ee61c04`): `/* Shared generator wNAF buffer: holds either two 265-entry split-G halves or one 522-entry full-G wNAF. */` and `p521_wnaf_g_t wnaf_ng_buf[2 * P521_WNAF_HALF_LEN];`.
4. Checked `git grep GRV-073423 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-073423` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
5. Inline answer to `TASK-099128`: Yes. In `p521/tools/verify_safegcd_bound.py` lines 160-188 (blob `314f1ed124e9ed2fd16ec68c6d66b9140badcbf4`), `P_pos` starts from the centrally symmetric unit diamond `[(1,0), (-1,0), (0,1), (0,-1)]` and `P_neg` from `[(0,0)]`. Because every transition matrix `M_*` (lines 136-147) is linear (`M(-v) = -M(v)`), each convex-hull iteration preserves central symmetry `(-f, -g) in P`, covering opposite-sign divstep updates automatically.
