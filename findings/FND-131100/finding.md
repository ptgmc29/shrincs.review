---
id: "FND-131100"
type: "finding"
title: "Archived record cites nonexistent p521_ecmult_pippenger_batch and Pippenger path in ecmult_impl.h"
summary: "A merged null-result record attributes p521/src/ecmult_impl.h lines 585-615 to p521_ecmult_pippenger_batch and calls lines 591-604 the Pippenger path. Neither exists in libsecp521r1; lines 585-615 belong to p521_ecmult_strauss_batch."
authors: [81634424]
created: "2026-12-20T02:44:57Z"
updated: "2026-12-20T02:44:57Z"
license: "MIT"
baseline: "R4"
task: "TASK-097556"
lease: "LSE-145922"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified nonexistent function symbol p521_ecmult_pippenger_batch and misidentified algorithm ('Pippenger path') in merged record GRV-085529 against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258), GRV-085529 pins[2] (lines 47-51) names 'p521_ecmult_pippenger_batch' for p521/src/ecmult_impl.h lines 585-615 and body line 89 calls lines 591-604 'the Pippenger path'. Whole-word git grep returns 0 matches for p521_ecmult_pippenger_batch; lines 585-615 belong to p521_ecmult_strauss_batch (line 556). Separately, TASK-097556 is answered: ref.A = -3 mod p on NIST P-521, so gen_curve.py:122-123 computes b_div_3 = B * 3^-1 mod p = -B/A and asserts (3 * b_div_3) % p == ref.B."
targets:
  - "GRV-085529"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-085529."
evidence: "git grep -nw p521_ecmult_pippenger_batch at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns 0 matches. p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04) defines p521_ecmult_strauss_batch at line 556, enclosing lines 585-615. For TASK-097556, p521/tools/gen_curve.py:122-123 computes b_div_3 = (ref.B * pow(3, p - 2, p)) % p and asserts (3 * b_div_3) % p == ref.B."
finder_confidence: 0.99
prior_art: "Checked merged findings, live GitHub PRs for GRV-085529, and MCP duplicate_check (duplicate: false). Extends prior COD-ext-libsecp521r1-field-safegcd coverage (FND-107468) by verifying P521_B_DIV_3_LIMBS in gen_curve.py for TASK-097556 and reporting the nonexistent p521_ecmult_pippenger_batch symbol in GRV-085529."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "556-615"
    symbol: "p521_ecmult_strauss_batch"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L556-L615"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/tools/gen_curve.py"
    blob: "6e467acfad26909f08b2526063b4dc77e17cf932"
    lines: "118-124"
    symbol: "b_div_3"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/tools/gen_curve.py#L118-L124"
evidence_receipts:
  - claim: "p521_ecmult_pippenger_batch has 0 matches across libsecp521r1; lines 585-615 of p521/src/ecmult_impl.h belong to p521_ecmult_strauss_batch (line 556)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository-wide whole-word search at commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "gen_curve.py lines 121-123 compute b_div_3 = (ref.B * pow(3, p - 2, p)) % p = -B/A for A = -3 mod p and assert (3 * b_div_3) % p == ref.B."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of gen_curve.py at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "TASK-097556"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-085529"
  - type: "cites"
    target: "FND-107468"
follow_ups:
  - title: "Does p521_ecmult_strauss_batch handle chunk boundaries when n exceeds p521_strauss_max_points?"
    question: "In p521/src/ecmult_impl.h around lines 556-695, when caller count n exceeds p521_strauss_max_points, does p521_ecmult_strauss_batch split and accumulate chunks without losing points or misindexing callbacks?"
    why: "Verifies multi-chunk Strauss batch multi-multiplication correctness on large batches."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521/tools/gen_curve.py validate P521_B_DIV_3_LIMBS against modular inverse of 3 mod p?"
    question: "In p521/tools/gen_curve.py lines 118-184, do the emitted 21x25 and 9x58 P521_B_DIV_3_LIMBS arrays in p521/src/curves/secp521r1.h reconstruct identically to (ref.B * pow(3, p - 2, p)) % p?"
    why: "Confirms generated simplified-SWU constants match the Python reference formula across both limb layouts."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

An archived null-result review of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` labels `p521/src/ecmult_impl.h` lines 585-615 with the symbol `p521_ecmult_pippenger_batch` and writes in its verification section that in the Pippenger path, each output is a distinct slice of the scratch-backed `wnafs` array at lines 591-604.

## The issue

This is a record-accuracy discrepancy in an archived review note about `rbitcoin-org/libsecp521r1`, not a bug in SHRINCS or in `libsecp521r1` itself. Neither the symbol `p521_ecmult_pippenger_batch` nor any Pippenger multi-multiplication function exists anywhere in `libsecp521r1` at that commit. Lines 585-615 of `p521/src/ecmult_impl.h` belong to `p521_ecmult_strauss_batch`, defined at line 556.

## Does it matter

Informational only. No defect in `libsecp521r1` is exposed because the underlying Strauss batch routine still allocates distinct slices of `wnafs`. However, misnaming both the function and the multi-multiplication algorithm misleads readers auditing Strauss or Pippenger paths.

## What would fix it

Replace `p521_ecmult_pippenger_batch` with `p521_ecmult_strauss_batch` in the archived citation for `p521/src/ecmult_impl.h` lines 585-615 and change "the Pippenger path" to the Strauss batch path.

## Words I introduce

None.

## Detailed Verification

### 1. Archived Record Quote (`GRV-085529`)

In `graveyard/GRV-085529.md`:
- Frontmatter `pins[2]` (lines 47-51) cites `path: p521/src/ecmult_impl.h`, `lines: "585-615"`, `symbol: p521_ecmult_pippenger_batch`.
- Body line 89 states: "In the Pippenger path, each output is a distinct slice of the scratch-backed `wnafs` array, while the scalar is callback-local (`p521/src/ecmult_impl.h:591-604`)."

### 2. Pinned Source Evidence (`5576d1da62415864b2046e0e208ad63f89d95258`)

- `git grep -nw p521_ecmult_pippenger_batch` across `rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0 matches** (`rc=1`).
- `p521/src/ecmult_impl.h` (blob `013586ad1456fa80b01f699955f872480ee61c04`, 695 lines) defines `static int p521_ecmult_strauss_batch(...)` at line 556, which encloses lines 585-615.

### 3. Answer to Assigned Question (`TASK-097556`)

Yes: on NIST P-521, `A = p - 3 = -3 mod p`, so `-B / A = B / 3 mod p`. `p521/tools/gen_curve.py` (blob `6e467acfad26909f08b2526063b4dc77e17cf932`) computes `b_div_3 = (ref.B * pow(3, p - 2, p)) % p` at line 122, asserts `(3 * b_div_3) % p == ref.B` at line 123, and emits `P521_B_DIV_3_LIMBS` at lines 160 (`21x25`) and 184 (`9x58`).
