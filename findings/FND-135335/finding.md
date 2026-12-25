---
id: "FND-135335"
type: "finding"
finding_type: "discrepancy"
title: "Archived blinding audit cites L114-176 on 175-line ecmult_gen_impl.h"
summary: "An archived blinding-scrub audit pins p521/src/ecmult_gen_impl.h:114-176 on a 175-line file (1 line past EOF) and states SHAKE256 state is cleared at L145 (lines 83-85). At commit 5576d1da, L145 is finalize and p521_shake256_clear is at L147."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective past-EOF line-range error (114-176 on a 175-line file) and wrong line citation (claiming SHAKE256 clear at L145 instead of L147) in archived record GRV-085593 lines 83-85; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098175"
lease: "LSE-150553"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-085593 lines 83-85 pin p521/src/ecmult_gen_impl.h lines 114-176 and state that SHAKE256 state is cleared at L145, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 p521/src/ecmult_gen_impl.h has only 175 lines (L176 is past EOF), line 145 is p521_shake256_finalize(&st), and p521_shake256_clear(&st) is on line 147."
assumptions:
  - "Read-only line count and source inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-085593.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/ecmult_gen_impl.h (blob 4aff7f1cfacda0895129a00726ce293943824a68) ends at line 175 (#endif /* P521_ECMULT_GEN_IMPL_H */); line 145 is p521_shake256_finalize(&st); line 146 is p521_shake256_squeeze; and line 147 is p521_shake256_clear(&st). Inline note on TASK-098175: in p521/tools/verify_safegcd_bound.py:90-100, mat_apply(M, pts) multiplies 2x2 matrix M = [[a,b],[c,d]] on the left of column vector (x, y) as (a*x + b*y, c*x + d*y), consistent with standard left-action matrix multiplication mat_mul."
prior_art: "GRV-085593 audited buffer clearing in p521_ecmult_gen_blind on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-106430 by documenting GRV-085593 lines 83-85's past-EOF range 114-176 and misplaced L145 clear citation. Checked merged findings, GitHub PR search for GRV-085593 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "145-175"
    symbol: "p521_ecmult_gen_blind"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L145-L175"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-085593"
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
  - title: "Verify p521_ecmult_gen_blind clears keydata, nonce, and blind_out buffers at lines 170-172"
    question: "In p521/src/ecmult_gen_impl.h:170-175, are all stack secret buffers cleared via secp256k1_memclear_explicit before p521_ecmult_gen_blind returns?"
    why: "Confirms complete stack buffer zeroization within the actual 175-line bounds of ecmult_gen_impl.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_shake256_clear at ecmult_gen_impl.h:147 wipes full Keccak state after squeeze"
    question: "Does p521_shake256_clear called at p521/src/ecmult_gen_impl.h:147 wipe the entire p521_shake256 struct via secp256k1_memclear_explicit?"
    why: "Verifies sponge-state scrubbing at the actual line 147 call site."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Lines 83-85 of an archived context-blinding audit pin `p521/src/ecmult_gen_impl.h` lines 114-176 and state that the SHAKE256 state is cleared at line 145.

## The issue

At the pinned commit, `p521/src/ecmult_gen_impl.h` has only 175 lines (ending at `#endif` on line 175), so line 176 lies past the end of the file. In addition, line 145 calls `p521_shake256_finalize(&st)` rather than clearing the state; `p521_shake256_clear(&st)` is called two lines later on line 147 after `p521_shake256_squeeze` on line 146.

## Does it matter

A past-EOF pin span and an off-by-two clearing line reference break automated line-range verification and point reviewers to `finalize` instead of `clear`. The C code itself is unaffected.

## What would fix it

Update lines 83-85 of the archived record to cite lines `114-175` (or `116-173`) and change `cleared at L145` to `cleared at L147`.

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` inspection (`5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/ecmult_gen_impl.h` blob `4aff7f1cfacda0895129a00726ce293943824a68`):**
   - `wc -l p521/src/ecmult_gen_impl.h` = **175 lines** (L175: `#endif /* P521_ECMULT_GEN_IMPL_H */`).
   - L145: `p521_shake256_finalize(&st);`; L146: `p521_shake256_squeeze(&st, blind_out, sizeof(blind_out));`; L147: `p521_shake256_clear(&st);`.
   - `graveyard/GRV-085593.md` lines 83-85 pin `lines: "114-176"` and state `SHAKE256 state cleared at L145`.
2. **Inline answer to `TASK-098175`:** In `p521/tools/verify_safegcd_bound.py:98-100`, `mat_apply(M, pts)` applies 2x2 matrix `M` to column vector `(f, g)` consistently with left-action `mat_mul`.
