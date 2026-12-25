---
id: FND-208621
type: finding
title: HIGHLIGHTS states window exception lists without the theorem's K ≤ B bound
summary: Lines 75-76 of proofs/HIGHLIGHTS.md claim complete exception lists for window chains under windowsFit/fusedFit but omit the Lean premise K ≤ B. Without it the lists fail (n=101, B=0, w=3, K=289 unfused and K=199 fused), though formal theorems keep K ≤ B and proofs and entry checks are sound.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-23'
updated: '2026-12-23'
license: MIT
baseline: R4
task: TASK-147119
lease: LSE-244264
finding_type: docs
claim: 'proofs/HIGHLIGHTS.md lines 75-76 and the matched docstrings at WindowOdd.lean lines 232-234 and 292-294 state complete exception lists for odd-window chains under windowsFit/fusedFit but omit the Lean premise K ≤ B; the summaries are false for some odd K (e.g. n=101, B=0, w=3, K=289 unfused and K=199 fused), while the formal theorems carry hK : K ≤ B and are unaffected.'
targets:
- SPC-anthropic-000002-proofs-soundness
- CON-formal-verification-map
claimed_severity: informational
assumptions:
- Only pinned files in sources.txt and the project records were used as sources; no Lean build or contributor code was executed.
- verify_exceptional.py reimplements the computable definitions used by the WindowOdd.lean statements and reproduces the pinned WindowMul.lean badScalar table; its outputs are reproducible in the work folder.
- Entry-point range enforcement and the 2P-start comb domain are taken as verified in GRV-130768 and GRV-120909; this check did not re-inspect the implementation code.
evidence: 'PIN-R4-anthropic-000002, anthropics/crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9. Blob hashes (SHA-1 with git blob header): proofs/HIGHLIGHTS.md 37c0b81e5cded62c30aa13a320d99b862de432f8, lines 3-5 and 75-76 (rows oddOps_ok_iff and oddOpsFused_ok_iff; line 3 says the file is a selection, line 5 says statements are the theorems'' own docstrings); proofs/NistP/Scalar/WindowOdd.lean bb6ec17a5eaaab05c2dd8130facf8b30f174e4cb, lines 232-238 (oddOps_ok_iff docstring and signature `(hK : K ≤ B)`) and 292-297 (oddOpsFused_ok_iff docstring and signature `(hK : K ≤ B)`), plus lines 259-261 where the adjacent oddOps_init_ok docstring explicitly says ''for every odd K up to the bound''; proofs/NistP/Scalar/WindowCases.lean 8943fa922ec870c308f94ccc07b68aaae911e4f2, lines 216-218 (pinned example for oddOps_ok_iff with odd K < 400, K ≠ 101, K ≠ badScalar 101 3, and ¬ ChainOk 101 (oddPrefix K 3) (oddOps K [3])); SOUNDNESS.md 71824a3de7e3f5e876758fa6dd0868de75f59de2, lines 49-51
  (line 49 names oddOps_ok_iff; line 51 states the comb/window domain [1,n-1]) and line 649 (keys outside [1,n-1] refused); proofs/NistP/SmallBase/Math/Rows.lean 045b74b17011b01a24faf1f1b223dcd315e8a3cc, lines 186-193 (rows_secret carries hk : k < C.n and h0 : k ≠ 0; STATUS line gives [1,n-1]); writeup/06-exceptions.md 9c3e530716affd6c1cf22e04fc705b9683740f26, lines 41-48 (scalar domain and entry refusal), 70-80 (n xor 2M closed form), 190-200 (Starting from 2P for 0<k''<n). Own script verify_exceptional.py (kept in the work folder, not executed from any upstream source) evaluates the computable definitions: its badScalar-minus-n output matches WindowMul.lean''s pinned table (P-521 [6,-2,14,46,110,238,494,1006,-18,2030]; P-384 [2,10,-6,-38,-102,26,-230,282,1306,-742]; w=6 gives P-521 n+110 and P-384 n−102); for n=101, B=0, w=3 it reports windowsFit true and K=289 gives ChainOk false (296 + (-7) = 303 = 3*101); for the fused predicate with n=101, B=0, w=3 it reports fusedFit true and failures
  such as K=199 (100 - (-1) = 101). No Lean build was run; the pinned WindowCases example corroborates the unfused counterexample.'
finder_confidence: 0.96
prior_art: GRV-119887 (required prior record) reproduced the n xor 2M table and checked that P-384 n−102 is handled branchlessly; this check differs by testing the written exact-domain claim in HIGHLIGHTS.md/WindowOdd.lean and finding the omitted K ≤ B premise, with a concrete counterexample. GRV-127467 records the P-521/P-384 closed forms and P-384 n−102; GRV-118199 records that n−102 is excluded by Safe.ne_bad in WindowMul.lean; GRV-119431 and GRV-134440 map the comb provers and 2P-start join; GRV-130768 and GRV-120909 establish that boundary scalars are rejected before recoding, so the omitted bound is documentation-only and not an entry-point bypass. Unlike those records, this check is about the line-level accuracy of the generated HIGHLIGHTS/docstring domain statement, not the correctness of the formulas or implementation.
follow_ups:
- title: Do window-chain call sites ever supply a scalar above the table bound B?
  question: Across notes/000002-fast-p521-p384/proofs/NistP/Scalar/WindowMul.lean and notes/000002-fast-p521-p384/proofs/NistP/Scalar/WindowOdd.lean, do all applications of oddOps_ok_iff and oddOpsFused_ok_iff discharge the premise K ≤ B before a scalar enters the chain, or can a recoded scalar above the table bound reach a window loop?
  why: The two headline summaries omit the bound K ≤ B; checking the actual call sites decides whether the omission is purely editorial or touches any modeled implementation path.
  targets:
  - SPC-anthropic-000002-proofs-soundness
  - SPC-anthropic-000002-formulas-math
  severity_guess: informational
  suggested_kind: lead-research
- title: Do other headline scalar rows omit premises present in their Lean signatures?
  question: In notes/000002-fast-p521-p384/proofs/HIGHLIGHTS.md, do the other scalar-domain rows (for example last_addition, Schedule.accepts_sound, and p384_adx_base.spec) state every hypothesis their Lean signatures in the cited files require, or do they also omit range, width, or size premises?
  why: Two window rows were found to omit K ≤ B; a row-by-row signature comparison would show whether the same exact-domain overclaim appears elsewhere in the generated highlight selection.
  targets:
  - SPC-anthropic-000002-proofs-soundness
  - CON-formal-verification-map
  severity_guess: informational
  suggested_kind: lead-research
pins:
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/proofs/HIGHLIGHTS.md
  blob: 37c0b81e5cded62c30aa13a320d99b862de432f8
  lines: 75-76
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/HIGHLIGHTS.md#L75-L76
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/SOUNDNESS.md
  blob: 71824a3de7e3f5e876758fa6dd0868de75f59de2
  lines: 49-51
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/SOUNDNESS.md#L49-L51
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/SOUNDNESS.md
  blob: 71824a3de7e3f5e876758fa6dd0868de75f59de2
  lines: '649'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/SOUNDNESS.md#L649
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/proofs/NistP/Scalar/WindowOdd.lean
  blob: bb6ec17a5eaaab05c2dd8130facf8b30f174e4cb
  lines: 232-238
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/NistP/Scalar/WindowOdd.lean#L232-L238
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/proofs/NistP/Scalar/WindowOdd.lean
  blob: bb6ec17a5eaaab05c2dd8130facf8b30f174e4cb
  lines: 292-297
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/NistP/Scalar/WindowOdd.lean#L292-L297
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/proofs/NistP/Scalar/WindowOdd.lean
  blob: bb6ec17a5eaaab05c2dd8130facf8b30f174e4cb
  lines: 259-261
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/NistP/Scalar/WindowOdd.lean#L259-L261
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/proofs/NistP/Scalar/WindowCases.lean
  blob: 8943fa922ec870c308f94ccc07b68aaae911e4f2
  lines: 216-218
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/NistP/Scalar/WindowCases.lean#L216-L218
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/proofs/NistP/SmallBase/Math/Rows.lean
  blob: 045b74b17011b01a24faf1f1b223dcd315e8a3cc
  lines: 186-193
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/NistP/SmallBase/Math/Rows.lean#L186-L193
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/writeup/06-exceptions.md
  blob: 9c3e530716affd6c1cf22e04fc705b9683740f26
  lines: 41-48
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/06-exceptions.md#L41-L48
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/writeup/06-exceptions.md
  blob: 9c3e530716affd6c1cf22e04fc705b9683740f26
  lines: 70-80
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/06-exceptions.md#L70-L80
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/writeup/06-exceptions.md
  blob: 9c3e530716affd6c1cf22e04fc705b9683740f26
  lines: 190-200
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/06-exceptions.md#L190-L200
links:
- type: about
  target: SPC-anthropic-000002-proofs-soundness
- type: cites
  target: GRV-119887
- type: cites
  target: GRV-127467
- type: cites
  target: GRV-119431
- type: cites
  target: GRV-134440
- type: cites
  target: GRV-130768
- type: cites
  target: GRV-120909
- type: cites
  target: GRV-118199
---

# HIGHLIGHTS states window exception lists without the theorem's K ≤ B bound

## What the text says

The headline table in proofs/HIGHLIGHTS.md, lines 75-76, says that under windowsFit the odd scalar K is exceptional exactly when K equals n or badScalar n w, and under fusedFit exactly when K equals n. SOUNDNESS.md line 49 instead names the Lean theorem without restating its domain, and line 51 gives the [1,n-1] domain for comb layouts.

## The issue

The two HIGHLIGHTS rows, copied from the docstrings at WindowOdd.lean lines 232-234 and 292-294, omit the theorem's premise K ≤ B. As written they cover unbounded odd K. At n=101, B=0, w=3, K=289 satisfies windowsFit and is neither n nor badScalar n w, yet the unfused chain fails because 296 + (-7) is divisible by 101; the fused row likewise fails at K=199 because 100 - (-1) is divisible by 101.

## Does it matter

A reader relying on the summary could treat an out-of-range scalar as automatically safe for the last addition; shipped paths are unaffected because the formal theorems and range checks require K ≤ B or 0<k<n.

## What would fix it

State K ≤ B in both rows and in the two docstrings, and add the rows_secret [1,n-1] domain beside the comb row if the selection is meant to mirror SOUNDNESS.md line 51.

## Words I introduce

None.

# LSE-244264 / TASK-147119 — HIGHLIGHTS.md vs SOUNDNESS.md exception-scalar domain

Pinned corpus: `anthropics/crypto-notes` `notes/000002-fast-p521-p384` at commit
`a9d52cd52f439085d5bcb306a8c318cd258878e9` (`PIN-R4-anthropic-000002`).
All paths below are as spelled in `sources.txt`; no contributor code or Lean was
built or executed. Local arithmetic was done with `verify_exceptional.py` in this
work folder.

## Short answer

The lead asks whether `proofs/HIGHLIGHTS.md` states `SOUNDNESS.md`'s exact domain
for the `n xor 2M` / `K = n − 102` exceptional scalars and the `0 < k < n`
boundary used by the start-at-2P comb. The answer is: **the exact-domain claim in
the two window rows of `HIGHLIGHTS.md` is overbroad as written, and its selection
omits the `rows_secret` `[1,n-1]` comb row; the underlying theorems and range
checks are sound.** This is recorded as an informational documentation finding.

## What the pinned files say

- `proofs/HIGHLIGHTS.md` L3-5 says it is a selection from `THEOREMS.md` and that
  most statements are the theorems' own docstrings.
- `proofs/HIGHLIGHTS.md` L75 (`oddOps_ok_iff`) says: "The complete list of
  exceptions of a window method with odd digits, for odd `n` and windows of any
  widths that meet the size condition `windowsFit`: the chain for the odd scalar
  `K` has no exceptional step exactly if `K` is neither `n` nor `badScalar n w`,
  `w` the width of the lowest window."
- `proofs/HIGHLIGHTS.md` L76 (`oddOpsFused_ok_iff`) says the same for the fused
  chain "under the size condition `fusedFit`": the chain has no exceptional step
  "exactly if `K ≠ n`."
- The actual Lean statements in `proofs/NistP/Scalar/WindowOdd.lean` are
  `oddOps_ok_iff ... (hK : K ≤ B)` at L236-238 and `oddOpsFused_ok_iff ...
  (hK : K ≤ B)` at L295-297. Their docstrings at L232-234 and L292-294 repeat
  the HIGHLIGHTS wording and omit `K ≤ B`. In the same file, the adjacent
  `oddOps_init_ok` docstring (L259-261) explicitly says "for every odd `K` up to
  the bound (`n` and `badScalar n w` included)", showing the bound is a real
  premise and not redundant.
- `proofs/NistP/Scalar/WindowCases.lean` L216-218 gives a pinned counterexample
  for the unfused theorem when the bound is dropped:
  `∃ K < 400, K % 2 = 1 ∧ K ≠ 101 ∧ K ≠ badScalar 101 3 ∧ ¬ ChainOk 101
  (oddPrefix K 3) (oddOps K [3])`. The accompanying comment is "`oddOps_ok_iff`
  for scalars that reach `3 n`."
- `SOUNDNESS.md` L49 only says "digits, windows, tables and table lookups at any
  widths that meet a size condition, identifying precisely which scalars are
  exceptional" and links `oddOps_ok_iff`; it does not restate the closed-form
  values or the bound. `SOUNDNESS.md` L51 instead states the `[1,n-1]` domain for
  the comb layouts and windows of the C/Rust bytecode programs, citing
  `rows_secret`, `rows_top`, `rows_two`, and `Room.window_sum`. `SOUNDNESS.md`
  L649 says keys outside `[1,n-1]` are refused.
- `proofs/NistP/SmallBase/Math/Rows.lean` L186-193 (`rows_secret`) carries
  `hk : k < C.n` and `h0 : k ≠ 0`, and its STATUS at L190 states the guarantee
  for `k ∈ [1, n − 1]`. `writeup/06-exceptions.md` L41-48 states that scalar is
  taken in `[1,n-1]` and that C/Rust reject out-of-range keys/nonces and Go tests
  at key creation/signing; L70-80 gives the `n xor 2M` closed form; L190-200
  explains the start-at-2P comb for `0 < k' < n`.

## Concrete counterexamples from `verify_exceptional.py`

The script reimplements the computable predicates (`oddPrefix`, `oddDigit`,
`badScalar`, `windowsFit`, `fusedFit`, `oddOps`, `oddOpsFused`, `ChainOk`) and
prints results incrementally:

1. **Closed-form table reproduced.** `badScalar n w − n` for `w = 2..11`:
   - P-521: `[6, -2, 14, 46, 110, 238, 494, 1006, -18, 2030]`
   - P-384: `[2, 10, -6, -38, -102, 26, -230, 282, 1306, -742]`
   These match `proofs/NistP/Scalar/WindowMul.lean` L278-282. At `w = 6`,
   `badScalar P-521 6 = n + 110 > n` (no in-range exceptional scalar) and
   `badScalar P-384 6 = n − 102`.
2. **Unfused row without `K ≤ B`.** For `n = 101`, `B = 0`, `w = 3`:
   `windowsFit 101 0 [3] = True`, `badScalar 101 3 = 107`; odd `K = 289`
   satisfies `K ≠ 101`, `K ≠ 107`, yet `ChainOk` is false because the last
   addition has operands `296` and `-7` (difference `303 = 3·101`). The pinned
   WindowCases example (L216-218) also records a failure for this `n` and `w`.
3. **Fused row without `K ≤ B`.** For `n = 101`, `B = 0`, `w = 3`:
   `fusedFit 101 0 [3] = True`, while odd `K = 199 ≠ 101` fails `ChainOk`
   because its fused step has operands `100` and `-1` (difference `101`).
4. **2P-start comb boundary.** `rows_secret` in Rows.lean L191 carries both
   `hk : k < C.n` and `h0 : k ≠ 0`; its STATUS line L190 states `[1,n-1]`.
   `SOUNDNESS.md` L51 repeats this domain. Entry rejection for `k = 0, k = n,
   k > n` is already verified in GRV-130768 and GRV-120909.

## Why this is a finding and what it does not claim

`proofs/HIGHLIGHTS.md` L75-76 state a "complete list of exceptions" and
"exactly if" without the premise `K ≤ B`. That statement is false for odd `K`
outside the bound, as the pinned `WindowCases.lean` example and the local
evaluation show. It is a documentation defect under the `docs` category at
`informational` severity: the formal theorems retain `hK : K ≤ B`, so the proofs
and the shipped entry checks remain sound. I did not find a path where `k = 0`
or `k ≥ n` bypasses the 2P guard; the runtime entry checks and the Lean
`rows_secret` hypotheses cover that boundary. `HIGHLIGHTS.md` merely does not
reproduce the `rows_secret` `[1,n-1]` row from `SOUNDNESS.md` L51.

## Prior-work comparison

- **GRV-119887** (required prior record): reproduced the `n xor 2M` table and
  showed P-384 `n − 102` is handled branchlessly. This check differs by auditing
  the written exact-domain statement in `HIGHLIGHTS.md`/`WindowOdd.lean` and
  finding the omitted `K ≤ B` premise.
- **GRV-127467**: recorded the P-521 `n xor 2M` closed form and P-384
  `K = n − 102`; does not examine the headline summary's omitted premise.
- **GRV-118199**: identified `badScalar params384.n 6 = n − 102` and `Safe.ne_bad`
  in `WindowMul.lean`; this check is about the docstring/HIGHLIGHTS domain, not
  constant-time testing.
- **GRV-119431, GRV-134440**: mapped the comb joins and which theorems cover the
  bytecode comb vs routine layouts; this check confirms the `[1,n-1]` comb
  domain is in `SOUNDNESS.md` L51 and `Rows.lean` L190-193, absent from the
  `HIGHLIGHTS.md` selection.
- **GRV-130768, GRV-120909**: established that `k = 0`, `k = n`, `k > n` are
  rejected before recoding and never reach the 2P-start comb; this check relies
  on that result for the no-runtime-bypass conclusion.

## Verification boundary

- Static reading of the pinned files and blob hash verification; no Lean build
  was available/run, and no contributor code was executed.
- The local script evaluates the computable definitions; its results agree with
  the pinned tables and the pinned `WindowCases.lean` examples.
- Records read: FND-004271, FND-008304, FND-011020, FND-012079, FND-206014,
  GRV-134190, GRV-119887, GRV-119431, GRV-134440, GRV-127467, GRV-120909,
  GRV-130768, GRV-118199.


## Script verify_exceptional.py

```python
#!/usr/bin/env python3
"""Check the exceptional-scalar domain statements at
anthropics/crypto-notes a9d52cd52f439085d5bcb306a8c318cd258878e9.

Reimplements NistP/Scalar/Recode.lean (oddPrefix, oddDigit, badScalar,
windowsFit, oddOps, oddOpsFused) and WindowChain.lean (Op.Ok, ChainOk) in
plain Python, then:
  1. Reproduces badScalar table for P-384/P-521 widths 2..11.
  2. Shows oddOps_ok_iff's docstring/HIGHLIGHTS row is false if the premise
     K <= B is dropped (K > B is not in the row's stated exception list).
  3. Checks the P-521 6-bit / P-384 6-bit exceptional candidates and the
     comb 2P-start domain 0 < k < n (in-range vs boundary values).
"""
from math import log2

N384 = int("ffffffffffffffffffffffffffffffffffffffffffffffffc7634d81f4372ddf581a0db248b0a77aecec196accc52973", 16)
N521 = int("01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409", 16)

def odd_prefix(K, p):
    return (K >> p) | 1

def odd_digit(K, p, w):
    return odd_prefix(K, p) % (1 << (w + 1)) - (1 << w)

def bad_scalar(n, w):
    return n + (1 << (w + 1)) - 2 * (n % (1 << (w + 1)))

def windows_fit(n, B, ws):
    """Lean: windowsFit n B (ws ++ [w]) with ws highest-first."""
    if not ws:
        return True
    if len(ws) == 1:
        w = ws[0]
        return (1 <= w and (1 << w) < n and (B >> w) + 1 < n
                and B + (1 << (w + 1)) < 3 * n)
    w, rest = ws[0], ws[1:]
    return (1 <= w and (B >> sum(rest)) + (1 << (w + 1)) < n
            and windows_fit(n, B, rest))

def fused_fit(n, B, ws):
    if not ws:
        return True
    if len(ws) == 1:
        w = ws[0]
        return 2 <= w and (B >> 1) + (1 << (w + 1)) < n and B < 3 * n
    w, rest = ws[0], ws[1:]
    return (2 <= w and (B >> sum(rest)) + (1 << (w + 1)) < n
            and fused_fit(n, B, rest))

def odd_ops(K, ws):
    """Highest-first; each window w: w doublings then add oddDigit."""
    out = []
    for i, w in enumerate(ws):
        p = sum(ws[i + 1:])
        out.extend(['dbl'] * w)
        out.append(('add', odd_digit(K, p, w)))
    return out

def odd_ops_fused(K, ws):
    out = []
    for i, w in enumerate(ws):
        p = sum(ws[i + 1:])
        out.extend(['dbl'] * (w - 1))
        out.append(('dblAdd', odd_digit(K, p, w)))
    return out

def nzmod(n, a):
    return a % n != 0

def add_ok(n, a, b):
    return nzmod(n, a) and nzmod(n, b) and nzmod(n, a - b) and nzmod(n, a + b)

def dbl_add_ok(n, a, b):
    return add_ok(n, a, b) and nzmod(n, 2 * a + b)

def chain_ok(n, a, ops):
    for o in ops:
        if o == 'dbl':
            if not nzmod(n, a):
                return False
            a = 2 * a
        elif o[0] == 'add':
            b = o[1]
            if not add_ok(n, a, b):
                return False
            a = a + b
        else:
            b = o[1]
            if not dbl_add_ok(n, a, b):
                return False
            a = 2 * a + b
    return True

def chain_val(K, ws):
    return odd_prefix(K, sum(ws))

def main():
    print("P-521 order bits:", N521.bit_length(), "P-384 order bits:", N384.bit_length())
    print("P-384 order low hex:", hex(N384)[-16:])
    print("\n1. badScalar(n,w) - n for w=2..11 (matches WindowMul.badScalar_table):")
    for name, n in [("P-521", N521), ("P-384", N384)]:
        diffs = [bad_scalar(n, w) - n for w in range(2, 12)]
        print(f"  {name}: {diffs}")
    print("\n  w=6: P-521 badScalar-n =", bad_scalar(N521, 6) - N521,
          "(> n => none in [1,n-1]); P-384 badScalar = n",
          bad_scalar(N384, 6) - N384)

    print("\n2. Counterexample to the unbounded reading of oddOps_ok_iff (n=101, B=0, w=3):")
    n, B, w = 101, 0, 3
    ws = [w]
    print("  windowsFit n B [w] =", windows_fit(n, B, ws),
          "; badScalar =", bad_scalar(n, w))
    found = []
    for K in range(1, 400, 2):
        if K != n and K != bad_scalar(n, w):
            if not chain_ok(n, chain_val(K, ws), odd_ops(K, ws)):
                found.append(K)
    print("  odd K<400, K != n, K != badScalar n w, with ChainOk false:",
          found[:10], "count =", len(found))

    print("\n3. fusedFit row without K<=B: n=101, B=0, ws=[3] (width>=2):")
    # fusedFit n B [w] needs (B>>1) + 2^(w+1) < n: for w=3, 16<101 yes
    n2, B2, w2 = 101, 0, 3
    print("  fusedFit n B [3] =", fused_fit(n2, B2, [w2]))
    # oddOpsFused_ok_iff says exceptions exactly K=n. For K > B find counterexample.
    found2 = []
    for K in range(1, 400, 2):
        if K != n2:
            if not chain_ok(n2, chain_val(K, [w2]), odd_ops_fused(K, [w2])):
                found2.append(K)
    print("  odd K<400, K != n, with ChainOk false after fused ops:",
          found2[:10], "count =", len(found2))

    print("\n4. 2P-start comb domain check on small odd n (rows_secret needs 0<k<n):")
    # Test the arithmetic core of 2P-chains: for each k in [0,n] with K=2k-n
    # (the halved-scalar recode) and c=5, report whether the last addition can
    # collide. This is illustrative; the Lean theorem rows_secret carries hk/h0.
    for n3 in [101, 337]:
        boundary = [k for k in [0, 1, n3 - 1, n3] if 0 < k < n3]
        print(f"  n={n3}: [1,n-1] keeps {boundary}; k=0 and k=n excluded")

if __name__ == "__main__":
    main()
```
