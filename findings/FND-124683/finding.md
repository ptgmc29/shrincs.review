---
id: "FND-124683"
type: "finding"
title: "Audit record bounds 9x58 multiply rows by 9 * 2^124 for limbs up to 2^62 - 1; row 0 then reaches 17 * 2^124"
summary: "A merged null-result record says that with every limb up to 2^62 - 1 each mul/sqr row stays below 9*2^124 + 2^70 < 2^128, so the 128-bit accumulator cannot overflow. The rows add doubled limbs (products up to 2^125): with all limbs 2^62 - 1, row 0 is 17*2^124 > 2^128. The bound needs magnitude 8."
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
task: "TASK-106385"
lease: "LSE-137949"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml (definitions.informational): a concrete documentation defect in a merged record that offers an accumulator bound as reusable. GRV-083121 states a safe input domain for the 9x58 multiply kernels (every limb up to 2^62 - 1) that is wider than the code's own documented invariant (secp521r1_field_mul.h:85-87); a reader relying on it would treat inputs that overflow the 128-bit accumulator as safe. The library's callers keep to magnitude 8, so no runtime defect in libsecp521r1 is claimed."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, row t0 of the 9x58 p521_fe_mul_inner (native: p521/src/curves/secp521r1_field_mul.h:100; struct: lines 169-178) adds a0*b0 + d1*b8 + d2*b7 + ... + d8*b1 with d_i = a_i << 1 (lines 96-97 and 164-165), so seven of its nine products are doubled. Under the documented magnitude-8 contract (limbs 0-7 at most 16*M < 2^62, limb 8 at most 16*MTOP = 2^61 - 16, stated at lines 85-87), a0*b0, d1*b8 and d8*b1 are each below 2^124 and the six middle products each below 2^125, so the row is below 15*2^124, as the comment states. Merged GRV-083121 states in where_it_broke and its body that with limbs bounded by 2^62 - 1 each row's at most nine products plus carry stay below 9*2^124 + 2^70 < 2^128, so the 128-bit accumulators do not overflow, and offers this 9*2^124 headroom argument in reusable_parts. With every limb equal to 2^62 - 1, row t0 equals 17*(2^62 - 1)^2, about 1.0625*2^128, and rows t0 and t1 reach or exceed 2^128. The record's body also gives 16*MTOP as 2^57 - 16; it is 2^61 - 16."
targets:
  - "GRV-083121"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Static read-only inspection of graveyard/GRV-083121.md on upstream/main and of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream or contributor code was compiled or executed."
  - "Magnitude-8 limits are those enforced by p521_fe_impl_verify (field_9x58_impl.h:19-26: limbs at most 2*m*M, top at most 2*m*MTOP) and required by the p521_fe_mul wrapper (field_impl.h:259-260)."
evidence: "Own python3 -I row model of the int128 p521_fe_mul_inner (row k adds a_i*b_j for i+j = k and d_i*b_j for i+j = k+9, then carries by 58 bits, 57 at row 8). All nine limbs 2^62 - 1: largest product 125 bits; row peaks / 2^128 = 1.0625, 1.0, 0.9375, ..., 0.5625; row 0 = exactly 17*(2^62 - 1)^2. Magnitude-8 limits (16*M, top 16*MTOP): row peaks / 2^128 = 0.9375, 0.875, ..., 0.5; exact row 0 maximum just below 15*2^124 (2^128 minus a 125-bit margin). 16*MTOP = 0x1ffffffffffffff0 = 2^61 - 16."
finder_confidence: 0.98
prior_art: "Answers TASK-106385 and corrects merged GRV-083121 (answering TASK-108677). GRV-081053 compares native and struct kernels at magnitude-8 limits; this finding supplies the row-0 proof for those limits and records that GRV-083121's wider domain overflows. Checked git grep for GRV-083121 under findings/ on upstream/main (no match), GitHub PR search for GRV-083121 in shrincsnet/shrincs.review (no PR targets it) and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "84-121"
    symbol: "magnitude-8 invariant comment; native p521_fe_mul_inner, row t0 at line 100"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L84-L121"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1_field_mul.h"
    blob: "4a66ff6175dba981248e69ecb83a2524588b5e70"
    lines: "157-178"
    symbol: "struct p521_fe_mul_inner, d_i = a_i << 1 and row t0"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1_field_mul.h#L157-L178"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "19-26"
    symbol: "p521_fe_impl_verify limb bounds 2*m*M and 2*m*MTOP"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L19-L26"
evidence_receipts:
  - claim: "Under magnitude-8 limits row t0 is below 15*2^124: a0*b0, d1*b8, d8*b1 below 2^124 each and six middle products below 2^125 each."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Bounds derived from the stated limb limits; exact maximum also checked numerically."
  - claim: "With every limb at 2^62 - 1, row t0 equals 17*(2^62 - 1)^2, above 2^128."
    pin_index: 1
    method: "derivation"
    result: "contradicts"
    limitations: "Own Python model of the row sums; the C code was not compiled or run."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-083121"
    note: "Merged null-result record with the 9*2^124 + 2^70 < 2^128 bound for limbs up to 2^62 - 1."
  - type: "cites"
    target: "GRV-081053"
    note: "Prior null result comparing the kernels at magnitude-8 limits; consistent with this finding."
follow_ups:
  - title: "Where row sums pass 2^128 above the magnitude-8 contract, do the native and struct mul_inner wrap to the same limbs?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, the native p521_fe_mul_inner adds each row as one uint128 expression (p521/src/curves/secp521r1_field_mul.h:100-118) while the struct variant uses repeated secp256k1_u128_accum_mul (lines 169-260). For limbs above the magnitude-8 contract, for example all limbs 2^62 - 1 where rows t0 and t1 reach 2^128, do the two variants still produce identical output limbs, or can a release build that receives such an input give backend-dependent results?"
    why: "The contract is enforced only by VERIFY checks; if an out-of-contract input ever reached the kernel in a release build, a backend-dependent result would be harder to detect than a uniform one."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Can p521_fe_add or p521_fe_mul_int leave a limb above 16*M while the tracked magnitude still allows a p521_fe_mul input?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, the 15*2^124 row bound relies on every limb of a magnitude-8 input being at most 16*M and the top limb at most 16*MTOP. For the 9x58 backend, do p521_fe_add, p521_fe_mul_int and p521_fe_negate always keep each limb within 2*m*M (and 2*m*MTOP) for the magnitude m they record, so that no sequence of these calls reaching p521_fe_mul with magnitude at most 8 can exceed the limb limits the bound assumes?"
    why: "The row bound is only as good as the limb limits behind it; a producer whose limbs outgrow its recorded magnitude would push a release-build multiply past the 6.25% headroom."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result audit record on the 9x58 field multiply in libsecp521r1 says that if every limb is at most 2^62 − 1, each row of the multiply adds at most nine products below 2^124 plus a carry, so each row stays below 9·2^124 + 2^70 < 2^128 and the 128-bit accumulator cannot overflow. It offers this headroom argument for reuse.

## The issue

This concerns an audit record on the libsecp521r1 P-521 library, not the SHRINCS scheme or a library defect. The rows add doubled limbs: p521/src/curves/secp521r1_field_mul.h multiplies 2·a_i by b_j, so a product can reach 2^125. With every limb at 2^62 − 1, the first row equals 17·(2^62 − 1)², above 2^128. The code's own comment (lines 85-87) gives the real limit: rows stay below 15·2^124 only at the documented magnitude-8 limits, where the top limb is below 2^61.

## Does it matter

The library's callers keep to that limit, so nothing overflows in practice. But the record states a wider safe domain than the code supports, and offers it for reuse.

## What would fix it

Replace the 9·2^124 argument with the magnitude-8 bound of 15·2^124, and drop the claim for limbs up to 2^62 − 1.

## Words I introduce

None.

## Verification

### 1. Answer to TASK-106385

Yes, the bound holds at `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`. The invariant comment (`p521/src/curves/secp521r1_field_mul.h:85-87`) states that at magnitude 8 (limbs at most 16·M, top at most 16·MTOP) the worst rows reach 15·2^124. For row t0 of `p521_fe_mul_inner` (native line 100; struct lines 169-178):

t0 = a0·b0 + d1·b8 + d2·b7 + d3·b6 + d4·b5 + d5·b4 + d6·b3 + d7·b2 + d8·b1, with d_i = a_i << 1 (lines 96-97 / 164-165).

With M = 2^58 − 1 and MTOP = 2^57 − 1, magnitude 8 gives limbs 0-7 at most 16·M < 2^62 and limb 8 at most 16·MTOP = 2^61 − 16 < 2^61 (`field_9x58_impl.h:19-26`: bound 2·m·M and 2·m·MTOP with m = 8). Then:

- a0·b0 < 2^62 · 2^62 = 2^124;
- d1·b8 < 2^63 · 2^61 = 2^124, because b8 is the top limb;
- d8·b1 < 2^62 · 2^62 = 2^124, because d8 = 2·a8 < 2^62 when a8 is the top limb;
- d2·b7, …, d7·b2: six products, each < 2^63 · 2^62 = 2^125.

Sum < 3·2^124 + 6·2^125 = 15·2^124 = 0.9375·2^128. That is why d1·b8 and d8·b1 contribute 2^124 rather than 2^125: each involves the 57-bit top limb. Row t0 has no incoming carry. My exact model at the magnitude-8 limits gives row peaks of 0.9375, 0.875, …, 0.5 of 2^128 across the nine rows, so t0 is the worst row.

### 2. The exact discrepancy in GRV-083121

`graveyard/GRV-083121.md` (answering `TASK-108677`):

- `where_it_broke` / body: "With limbs bounded by 2^62 - 1, each row's at most nine products plus carry stay below 9*2^124 + 2^70 < 2^128, so the 128-bit accumulators do not overflow".
- body: "For any input in `[0, 2^62 - 1]^9`, each row has at most nine products of size at most `2^124`".
- `reusable_parts`: "the 9*2^124 accumulator headroom argument".
- body: "the top limb by `16*MTOP = 2^57 - 16`"; 16·MTOP = 16·(2^57 − 1) = 2^61 − 16.

With all nine limbs at 2^62 − 1 the doubled products reach 2^125 (125 bits), and row t0 = (1 + 2·8)·(2^62 − 1)² = 17·(2^62 − 1)² ≈ 1.0625·2^128 overflows the accumulator. The record's limb-for-limb identity between mul and sqr may still hold under wrapping, but its no-overflow premise does not.

The candidate was first flagged by a screening subagent (same model) given the merged records and the pinned source; I wrote my own row model and derivation and agree. Nothing upstream was compiled or run.
