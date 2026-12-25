---
id: "FND-126364"
type: "finding"
title: "Audit record gives the Jacobi caller's 32-bit word as v0 + 4*(v1 & 3); it is v0 + 2^30*(v1 & 3)"
summary: "A merged null-result record states as its reusable result that (uint32_t)f.v[0] | (f.v[1] << 30), passed to p521_modinv32_posdivsteps_30_var at modinv32_impl.h:531, equals v0 + 4*(v1 & 3). The shift puts v1's two low bits at bits 30-31, so the word is v0 + 2^30*(v1 & 3)."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "screened merged records for candidate errors"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-102212"
lease: "LSE-139947"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml (definitions.informational): a concrete arithmetic defect in a merged record. The identity is GRV-072011's only stated reusable result and is wrong by a factor of 2^28 in the contribution of v1; anyone reusing it to reason about the 32-bit word fed to the Jacobi divsteps would compute wrong values. The record's conclusion (f mod 8 comes from v0's low bits) is unaffected; no runtime defect is claimed."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/modinv32_impl.h:531 calls p521_modinv32_posdivsteps_30_var(eta, (uint32_t)f.v[0] | ((uint32_t)f.v[1] << 30), (uint32_t)g.v[0] | ((uint32_t)g.v[1] << 30), &t, &jac). With normalized limbs 0 <= v0, v1 < 2^30, (uint32_t)v1 << 30 keeps v1's low two bits at bit positions 30 and 31, so the word equals v0 + 2^30*(v1 & 3), the value mod 2^32. Merged GRV-072011 gives 'v0 | (v1<<30) mod 2^32 = v0 + 4*(v1&3)' (reusable_parts) and 'builds low 32 bits = v0 + 4*(v1&3)' (body)."
targets:
  - "GRV-072011"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Static read-only inspection of graveyard/GRV-072011.md on upstream/main and of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream or contributor code was compiled or executed."
evidence: "Own python3 -I check: for 10,000 random pairs 0 <= v0, v1 < 2^30, (v0 | (v1 << 30)) mod 2^32 equals v0 + 2^30*(v1 & 3); for (v0, v1) = (0, 1) the word is 1073741824 while the record's formula gives 4. Own model of the first loop pass of p521_modinv32_posdivsteps_30_var (modinv32_impl.h:238-252) for g0 in {0, 2^30, 2^31, 3*2^30} and several odd f0: zeros = 30, i = 0, matrix (u, v, q, r) = (2^30, 0, 0, 1), determinant 2^30, Jacobi bit unchanged, eta decreased by 30."
finder_confidence: 0.98
prior_art: "Answers TASK-102212 and corrects merged GRV-072011 (answering TASK-089979). GRV-079970 and GRV-083144, prior holds on this target, covered the 32-bit SafeGCD steps; this finding concerns the word the Jacobi caller passes and the zero-low-bits case. Checked git grep for GRV-072011 under findings/ on upstream/main (no match), GitHub PR search for GRV-072011 in shrincsnet/shrincs.review (only PR 86541, which added the record) and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "231-286"
    symbol: "p521_modinv32_posdivsteps_30_var: sentinel ctz, shift, Jacobi bit update, exit at i == 0"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L231-L286"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "528-531"
    symbol: "Jacobi loop caller: (uint32_t)f.v[0] | ((uint32_t)f.v[1] << 30)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L528-L531"
evidence_receipts:
  - claim: "The caller's word is v0 + 2^30*(v1 & 3), not v0 + 4*(v1 & 3)."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Exact integer arithmetic on random and hand-picked limbs."
  - claim: "With the low 30 bits of g0 zero, posdivsteps_30_var finishes in one pass with determinant 2^30."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Own Python translation of the first pass; the C code was not compiled or run."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-072011"
    note: "Merged null-result record that states the word identity as v0 + 4*(v1 & 3)."
  - type: "cites"
    target: "GRV-079970"
    note: "Prior hold on the 32-bit SafeGCD path."
follow_ups:
  - title: "Can the Jacobi loop reach posdivsteps_30_var with g's low 30 bits all zero while g is nonzero, and does a test cover it?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_modinv32_posdivsteps_30_var (p521/src/modinv32_impl.h:231-286) handles g0 with its low 30 bits zero by shifting all 30 at once and exiting. In the Jacobi loop (around line 528), can g after an update be a nonzero value whose low 30-bit limb is zero, and does any test of p521_fe_is_square_var on the 21x25 backend reach that state?"
    why: "The one-pass exit is correct by reading, but an untested branch in the Jacobi computation could hide a parity error that changes square-root and decompression results."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does any test give the 21x25 is_square_var an input like 2^30 or 2^60, whose first posdivsteps pass drops 30 zeros?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, on WIDEMUL_INT64 builds p521_fe_impl_is_square_var reaches the 32-bit Jacobi loop, whose first call passes g's low 32 bits as computed at p521/src/modinv32_impl.h:531. Do the field tests include inputs that are multiples of 2^30 (for example 2^30, 2^60, 2^90) on that backend and compare the result with an independent Jacobi or Euler computation?"
    why: "Inputs with long runs of zero low bits are the ones that exercise the 30-step shift path; random inputs almost never do."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result audit record on libsecp521r1's 32-bit Jacobi-symbol code says that the 32-bit word built from the first two 30-bit limbs equals v0 + 4·(v1 & 3). It offers that identity as its reusable result.

## The issue

This concerns an audit record on the libsecp521r1 P-521 library, not the SHRINCS scheme. The caller (p521/src/modinv32_impl.h, line 531) shifts the second limb left by 30 bits before combining it. So its two low bits land at bit positions 30 and 31, and the word equals v0 + 2^30·(v1 & 3), not v0 + 4·(v1 & 3). For v0 = 0 and v1 = 1 the word is 1,073,741,824, not 4.

## Does it matter

The record's only reusable result is wrong. Its conclusion, that the low three bits come from v0, still holds.

## What would fix it

State the identity as v0 + 2^30·(v1 & 3), the value modulo 2^32.

## Words I introduce

None.

## Verification

### 1. Answer to TASK-102212

Yes. At `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521_modinv32_posdivsteps_30_var` (`p521/src/modinv32_impl.h:231-286`) starts each loop pass with `zeros = secp256k1_ctz32_var(g | (UINT32_MAX << i))` (line 240). The sentinel bits at positions `i` and above cap the count at `i`. When the low 30 bits of `g0` are zero and `i = 30`, the following happens:

- `zeros = 30`; `g >>= 30`, `u <<= 30`, `v <<= 30`, `eta -= 30` and `i = 0` (242-246).
- `jac ^= zeros & ((f >> 1) ^ (f >> 2))` (249). Bit 0 of 30 is 0, so the Jacobi bit is unchanged, as it should be for division by an even power of 2.
- `i == 0`, so the loop breaks (251) before the odd-`g` checks.
- It returns `t = (2^30, 0, 0, 1)`, with determinant `2^30` passing the check at 282-283.

My `python3 -I` model of this first pass confirms these values for `g0` in {0, 2^30, 2^31, 3·2^30} with several odd `f0`.

### 2. The exact discrepancy in GRV-072011

`graveyard/GRV-072011.md` (answering `TASK-089979`):

- `reusable_parts`: "\"v0 | (v1<<30) mod 2^32 = v0 + 4*(v1&3)\" identity."
- Body: "Sole caller (line 531) builds low 32 bits = `v0 + 4·(v1&3)` from normalized 30-bit limbs".

At line 531 the argument is `(uint32_t)f.v[0] | ((uint32_t)f.v[1] << 30)`. For `0 <= v0, v1 < 2^30` the shift leaves bits 0 and 1 of `v1` at positions 30 and 31. Bits 0-29 come from `v0`, and the OR equals addition because the bit ranges do not overlap. The word is `v0 + 2^30·(v1 & 3)`. My `python3 -I` check confirms this on 10,000 random pairs, and the record's formula fails already at `(0, 1)`. The record's point that `f mod 8` is read from `v0`'s low bits is correct.

The candidate was first flagged by a screening subagent (same model) given the merged records and the pinned source; I wrote the checks and the first-pass model myself, and agree. Nothing upstream was compiled or run.
