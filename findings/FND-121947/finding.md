---
id: "FND-121947"
type: "finding"
title: "Prior scalar_is_zero note cites nonexistent symbol secp521r1_schnorrsig_complete_adaptor"
summary: "A prior review note pins schnorrsig/main_impl.h:305-309 as secp521r1_schnorrsig_complete_adaptor, which does not exist anywhere in libsecp521r1 (lines 276-339 define secp521r1_adaptor_extract). Also confirms p521_scalar_is_zero's 32-bit acc32 fold avoids 64-bit split branches."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-088099"
lease: "LSE-134239"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
severity_argument: "Rated informational under policy/severity.yaml because this corrects a nonexistent symbol citation in graveyard record GRV-074088 while confirming p521_scalar_is_zero's acc32 fold behavior; no library bug is asserted."
prior_art: "GRV-074088 audited p521_scalar_is_zero on COD-ext-libsecp521r1-scalar-group-ecmult while citing schnorrsig/main_impl.h:305-309 as nonexistent symbol secp521r1_schnorrsig_complete_adaptor. This finding answers TASK-088099 and corrects GRV-074088."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258), GRV-074088 pins p521/src/modules/schnorrsig/main_impl.h lines 305-309 (blob 1388b9f9aba2f0ae14d5b561a090cee6b1fba50e) under symbol secp521r1_schnorrsig_complete_adaptor. Full-tree search confirms zero occurrences of secp521r1_schnorrsig_complete_adaptor anywhere in commit 5576d1da; lines 276-339 of p521/src/modules/schnorrsig/main_impl.h actually define secp521r1_adaptor_extract. Answering TASK-088099 directly: p521_scalar_is_zero (p521/src/scalar_impl.h:486-494) ORs all nine 64-bit limbs into acc and folds acc into a single 32-bit word acc32 = (uint32_t)acc | (uint32_t)(acc >> 32) before returning acc32 == 0, preventing 32-bit compilers from splitting a 64-bit zero test into a short-circuit branch across high/low halves while producing a single native-word zero comparison on both 32-bit and 64-bit targets."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "rbitcoin-org/libsecp521r1 is inspected statically at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - "Tree-wide search verified zero occurrences of secp521r1_schnorrsig_complete_adaptor in commit 5576d1da."
evidence: >-
  At commit 5576d1da, grep for secp521r1_schnorrsig_complete_adaptor across the entire repository
  returns 0 matches. In p521/src/modules/schnorrsig/main_impl.h (blob
  1388b9f9aba2f0ae14d5b561a090cee6b1fba50e), lines 276-339 define secp521r1_adaptor_extract, with
  lines 305-309 decoding s and z and checking !p521_scalar_is_zero(&t). In
  p521/src/scalar_impl.h:486-494 (blob 8278df4baf268279963cdadd4825db7f699ccb2d),
  p521_scalar_is_zero unconditionally ORs a->d[0..8], folds acc into 32-bit acc32, and returns
  acc32 == 0.
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "276-310"
    symbol: "secp521r1_adaptor_extract (actual function at L305-309)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L276-L310"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "486-494"
    symbol: "p521_scalar_is_zero"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L486-L494"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
    note: "Corrects nonexistent symbol secp521r1_schnorrsig_complete_adaptor in GRV-074088."
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
    note: "Confirms p521_scalar_is_zero 32-bit acc32 fold behavior across 32-bit and 64-bit targets."
  - type: "cites"
    target: "GRV-074088"
    note: "Corrects nonexistent symbol secp521r1_schnorrsig_complete_adaptor at schnorrsig/main_impl.h:305-309 (actual: secp521r1_adaptor_extract)."
follow_ups:
  - title: "Verify p521_scalar_is_one avoids 32-bit split-word branches on 32-bit targets"
    question: "Because p521_scalar_is_one (scalar_impl.h:496-503) returns acc == 0 on uint64_t without folding to uint32_t, do 32-bit compilers emit a secret-dependent branch if any caller passes secret scalars?"
    why: "Checks whether the asymmetry between p521_scalar_is_zero's acc32 fold and p521_scalar_is_one affects any secret path."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Verify p521_scalar_is_zero rejects non-canonical limbs >= n only under VERIFY"
    question: "Can any caller in a non-VERIFY build pass an unreduced scalar equal to n (nonzero limbs representing 0 mod n) into p521_scalar_is_zero?"
    why: "Confirms every producer feeding p521_scalar_is_zero outputs canonical scalars strictly below n."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
---

## What the text says

In `p521/src/modules/schnorrsig/main_impl.h`, lines 276-339 define `secp521r1_adaptor_extract`, and lines 305-309 check `!p521_scalar_is_zero(&t)` on the extracted adaptor scalar. An earlier review note auditing `p521_scalar_is_zero` cited lines 305-309 of `schnorrsig/main_impl.h` under the symbol `secp521r1_schnorrsig_complete_adaptor`.

## The issue

This finding corrects a nonexistent symbol citation in that earlier review note on `libsecp521r1`, not a defect in the C library. No function named `secp521r1_schnorrsig_complete_adaptor` exists anywhere in the repository; lines 305-309 belong to `secp521r1_adaptor_extract` (defined at line 276). Separately, in `p521/src/scalar_impl.h` lines 486-494, `p521_scalar_is_zero` ORs all nine 64-bit limbs into `acc` and folds to 32-bit `acc32 = (uint32_t)acc | (uint32_t)(acc >> 32)` before returning `acc32 == 0`, preventing 32-bit compilers from emitting a split-word short-circuit branch while staying a single native zero test on 64-bit targets.

## Does it matter

No runtime bug exists in `p521_scalar_is_zero` or `secp521r1_adaptor_extract`. Correcting the invented symbol name keeps cross-references searchable against the actual codebase.

## What would fix it

Replace `secp521r1_schnorrsig_complete_adaptor` in the prior note's citation for `p521/src/modules/schnorrsig/main_impl.h` lines 305-309 with `secp521r1_adaptor_extract`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Nonexistent Symbol in `GRV-074088`

`GRV-074088` pins `p521/src/modules/schnorrsig/main_impl.h` lines `305-309` (`blob 1388b9f9aba2f0ae14d5b561a090cee6b1fba50e`) with `symbol: "secp521r1_schnorrsig_complete_adaptor"`.

Full-repository search at commit `5576d1da62415864b2046e0e208ad63f89d95258` finds **zero occurrences** of `secp521r1_schnorrsig_complete_adaptor`. Lines 276-339 of `p521/src/modules/schnorrsig/main_impl.h` define `int secp521r1_adaptor_extract(...)`, where lines 305-309 compute `t = s - z` and check `ok = (int)(!ov1) & (int)(!ov2) & (int)(!p521_scalar_is_zero(&t))`.

### 2. Direct Answer to `TASK-088099`

In `p521/src/scalar_impl.h:486-494`:
- Line 491 accumulates `acc |= a->d[i]` unconditionally over all 9 limbs (`i = 0..8`).
- Line 492 folds the 64-bit accumulator into a 32-bit value: `acc32 = (uint32_t)acc | (uint32_t)(acc >> 32);`.
- Line 493 returns `acc32 == 0`.

On 32-bit architectures, comparing a `uint64_t` directly against `0` can be lowered by a compiler as `(lo == 0) && (hi == 0)` with a conditional jump on `lo`; folding into `uint32_t` first forces a single bitwise OR and a single native-word zero comparison on both 32-bit and 64-bit targets (with constant-time behavior further exercised by `p521/src/ctime_tests.c` under Valgrind).
