---
id: "FND-137843"
type: "finding"
finding_type: "discrepancy"
title: "Archived silentpayments audit cites RECIPIENT_GROUP_LIMIT at blank line 35"
summary: "Follow-up 0 in an archived silentpayments audit cites SECP521R1_SILENTPAYMENTS_RECIPIENT_GROUP_LIMIT = 2323 at p521/include/secp521r1_silentpayments.h:35. At commit 5576d1da, line 35 is a blank line, lines 36-37 hold the doc comment, and the #define appears at line 38."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective 3-line citation error pointing to a blank line in archived record GRV-072512 line 106 (secp521r1_silentpayments.h:35 vs actual line 38); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099139"
lease: "LSE-154043"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
claim: "GRV-072512 line 106 (follow_ups[0].question) cites 'SECP521R1_SILENTPAYMENTS_RECIPIENT_GROUP_LIMIT = 2323 at p521/include/secp521r1_silentpayments.h:35', whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 line 35 is blank, lines 36-37 are a comment, and '#define SECP521R1_SILENTPAYMENTS_RECIPIENT_GROUP_LIMIT 2323' is at line 38."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-072512.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/include/secp521r1_silentpayments.h (blob 0770169b74e1b7a70339859f5cfdf465e2b82ed0) has line 35 blank, lines 36-37 doc comment, and '#define SECP521R1_SILENTPAYMENTS_RECIPIENT_GROUP_LIMIT 2323' at line 38, contradicting GRV-072512 line 106 citing line 35. Inline answer to TASK-099139: yes, in p521/tools/verify_safegcd_bound.py:192-196 (blob 314f1ed124e9ed2fd16ec68c6d66b9140badcbf4), every transition matrix M_* is homogeneous linear (M(c*v)=c*M(v)), so dividing both P_pos and P_neg by the same positive scalar max_g > 0 preserves every Theorem 1 inclusion M(P_i) subseteq P_j while normalizing max_{(f,g) in P_pos} |g| to 1."
prior_art: "GRV-072512 audited Silent Payments input-hash masking on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-shake256-hash-sizing finding FND-126472 by documenting GRV-072512 line 106 citing blank line 35 instead of line 38 for SECP521R1_SILENTPAYMENTS_RECIPIENT_GROUP_LIMIT. Checked merged findings, GitHub PR search for GRV-072512 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    blob: "0770169b74e1b7a70339859f5cfdf465e2b82ed0"
    lines: "35-41"
    symbol: "SECP521R1_SILENTPAYMENTS_RECIPIENT_GROUP_LIMIT"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L35-L41"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "cites"
    target: "GRV-072512"
  - type: "cites"
    target: "FND-126472"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Does verify_safegcd_bound.py mat_inv guard singular determinants cleanly?"
    question: "In p521/tools/verify_safegcd_bound.py lines 92-95, does mat_inv assert nonzero exact Fraction determinant and return the exact 2x2 inverse used in the delta=-5/2,-7/2,-9/2 algebraic spot-checks at lines 152-158?"
    why: "Confirms exact 2x2 matrix inversion safety in the SafeGCD proof checker."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do all silentpayments header constants in secp521r1_silentpayments.h match main_impl.h usage?"
    question: "In p521/include/secp521r1_silentpayments.h lines 38-42 and p521/src/modules/silentpayments/main_impl.h, do SECP521R1_SILENTPAYMENTS_RECIPIENT_GROUP_LIMIT (2323) and SECP521R1_SILENTPAYMENTS_LABEL_SERIALIZED_BYTES (66) match every buffer and loop bound?"
    why: "Checks consistency between the corrected header macro lines and module implementation."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A follow-up question in an archived Silent Payments audit cites `SECP521R1_SILENTPAYMENTS_RECIPIENT_GROUP_LIMIT = 2323` at `p521/include/secp521r1_silentpayments.h` line 35.

## The issue

At the pinned commit, line 35 of `p521/include/secp521r1_silentpayments.h` is a blank line separating the file header from the macro block. Lines 36–37 contain the documentation comment, and `#define SECP521R1_SILENTPAYMENTS_RECIPIENT_GROUP_LIMIT 2323` is actually on line 38.

## Does it matter

Impact is informational only. The constant value (2323) is accurate and library behavior is unaffected, but the line reference in the archived follow-up lands on a blank line three lines before the macro definition.

## What would fix it

Update the line citation in the archived follow-up question from `p521/include/secp521r1_silentpayments.h:35` to `p521/include/secp521r1_silentpayments.h:38`.

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-072512.md` line 106 (`with SECP521R1_SILENTPAYMENTS_RECIPIENT_GROUP_LIMIT = 2323 at p521/include/secp521r1_silentpayments.h:35`).
2. Verified `p521/include/secp521r1_silentpayments.h` lines 35–38 at commit `5576d1da62415864b2046e0e208ad63f89d95258` (blob `0770169b74e1b7a70339859f5cfdf465e2b82ed0`): line 35 is blank, lines 36–37 are the doc comment, and line 38 is `#define SECP521R1_SILENTPAYMENTS_RECIPIENT_GROUP_LIMIT 2323`.
3. Checked `git grep GRV-072512 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-072512` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
4. Inline answer to `TASK-099139`: Yes. In `p521/tools/verify_safegcd_bound.py` lines 192–196 (blob `314f1ed124e9ed2fd16ec68c6d66b9140badcbf4`), every transition matrix `M_*` is homogeneous linear (`M(c*v) = c*M(v)`), so scaling both `P_pos` and `P_neg` by the same positive scalar `1 / max_g` preserves every Theorem 1 inclusion `M(P_i) subseteq P_j` while setting `max_{(f,g) in P_pos} |g| == 1` (asserted at line 196).
