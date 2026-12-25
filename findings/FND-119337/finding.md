---
id: "FND-119337"
type: "finding"
title: "p521_ge_table_set_globalz skips P521_FE_VERIFY on zr[0] while L251 reads zr[0] at len == 1"
summary: "In p521/src/group_impl.h (5576d1da), p521_ge_table_set_globalz skips P521_FE_VERIFY(&zr[0]) at L267 (diverging from upstream src/group_impl.h:325), yet p521_ge_impl_table_set_globalz unconditionally reads zs = zr[0] at L251 when len == 1 (P521_WINDOW_A=2). All 5 in-tree callers initialize zr[0]."
authors: [291074033]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-093856"
lease: "LSE-130931"
finding_type: "impl-bug"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a concrete verification-wrapper and implementation precondition mismatch with zero current exploitability. When len == 1 (reachable in the supported P521_WINDOW_A=2 build profile tested in p521/ci/check_fuzz_exhaustive.sh:27-28), p521_ge_impl_table_set_globalz L251 executes zs = zr[0] while the -DVERIFY guard at L267 explicitly exempts zr[0] from P521_FE_VERIFY (diverging from upstream src/group_impl.h:325). No current in-tree caller triggers UB because all 5 callers invoke p521_ecmult_odd_multiples_table first, which writes zr[0] = d.z (ecmult_impl.h:73) or zr[0] = 1 (L60), and zs is dead after L251 for len == 1."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_ge_table_set_globalz (p521/src/group_impl.h:267) skips P521_FE_VERIFY on zr[0] (diverging from upstream src/group_impl.h:325), yet p521_ge_impl_table_set_globalz (L251) unconditionally reads zr[0] when len == 1 (reachable under P521_WINDOW_A=2), so callers relying on L267 to leave zr[0] uninitialized trigger an unchecked uninitialized struct read."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Static read-only inspection of pinned rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 across p521/src/group_impl.h, p521/src/group.h, p521/src/ecmult_impl.h, p521/src/ecmult_const_impl.h, and upstream src/group_impl.h."
  - "P521_WINDOW_A=2 sets ECMULT_TABLE_SIZE_A = ECMULT_TABLE_SIZE(2) = 1, making len == 1 a supported reachable argument to p521_ge_table_set_globalz."
evidence: "Direct source inspection of p521/src/group_impl.h:243-276 vs upstream src/group_impl.h:305-334, plus exhaustive caller audit of all 5 call sites in p521/src/ecmult_impl.h:211,440,453,607 and p521/src/ecmult_const_impl.h:82 and their producer p521_ecmult_odd_multiples_table (ecmult_impl.h:43-80) at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence_receipts:
  - claim: "p521_ge_table_set_globalz (group_impl.h:265-268) runs if (i > 0) P521_FE_VERIFY(&zr[i]), skipping zr[0], whereas upstream src/group_impl.h:325 verifies SECP256K1_FE_VERIFY(&zr[i]) for all i >= 0."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Compared pinned p521/src/group_impl.h against upstream src/group_impl.h in the same commit 5576d1da."
  - claim: "For len == 1, p521_ge_impl_table_set_globalz (group_impl.h:247-251) sets i = len - 1 = 0 and unconditionally executes zs = zr[0], reading zr[0] before skipping the while (i > 0) loop."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "For len >= 2, i starts at len - 1 >= 1 and the while loop decrements before touching zr[0], so zr[0] is never read when len >= 2."
  - claim: "All 5 in-tree callers (ecmult_impl.h:211,440,453,607; ecmult_const_impl.h:82) first invoke p521_ecmult_odd_multiples_table, which initializes zr[0] = d.z (ecmult_impl.h:73) or zr[0] = 1 (L60), preventing current in-tree UB."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Verified across all 69 pinned p521/ files; future callers trusting L267 are unprotected."
finder_confidence: 0.99
prior_art: "Checked MCP duplicate_check (0 prior findings; nearest open task is this task TASK-093856 at 0.50). Merged GRV-071383 concluded zr[0] is skipped and called ecmult_impl.h:73 zr[0] = d.z a dead store without flagging that L251 reads zr[0] at len == 1; merged GRV-077040 noted L251 reads zr[0] (unused) at len == 1 as safe for current callers without flagging the L267 P521_FE_VERIFY omission vs upstream src/group_impl.h:325."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "243-276"
    symbol: "p521_ge_impl_table_set_globalz / p521_ge_table_set_globalz"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L243-L276"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group.h"
    blob: "ea63f532c92c0a352832d950a1f1f738dd79a781"
    lines: "53"
    symbol: "p521_ge_table_set_globalz"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group.h#L53"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "43-80"
    symbol: "p521_ecmult_odd_multiples_table"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L43-L80"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "80-84"
    symbol: "p521_ecmult_const (caller of p521_ge_table_set_globalz)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L80-L84"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-108185"
    note: "Prior finding on COD-ext-libsecp521r1-scalar-group-ecmult; this finding documents the L267 vs L251 zr[0] verification/read mismatch in p521_ge_table_set_globalz."
  - type: "cites"
    target: "GRV-071383"
    note: "Analyzed backward suffix products for len >= 2 and called zr[0] = d.z a dead store; this finding refines that result for len == 1 where L251 reads zr[0] while L267 skips P521_FE_VERIFY(&zr[0])."
  - type: "cites"
    target: "GRV-077040"
    note: "Verified len == 1 reachability under P521_WINDOW_A=2 and in-tree safety; this finding flags the divergent L267 VERIFY omission vs upstream src/group_impl.h:325."
follow_ups:
  - title: "Does p521_ge_set_all_gej_var mutate or mis-scale outputs when every batch input point is infinity?"
    question: "In p521/src/group_impl.h lines 190-241, p521_ge_set_all_gej_var performs Montgomery batch inversion while skipping infinity entries. When every input Jacobian point in a[0..len-1] has infinity set, does the loop avoid reading uninitialized stack state or writing invalid coordinates to r[0..len-1]?"
    why: "Batch Jacobian-to-affine conversion is shared across multi-scalar and table construction paths; edge-case all-infinity batches must terminate cleanly without undefined reads or invalid outputs."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does p521_ge_set_all_gej leak secrets or fail when batch inputs contain infinity without VERIFY enabled?"
    question: "In p521/src/group_impl.h lines 152-188, p521_ge_set_all_gej asserts !p521_gej_is_infinity(&a[i]) only under VERIFY (line 179). Without VERIFY enabled, if any caller passes a point at infinity with z == 0, does the running product collapse to zero and corrupt every affine output in the batch?"
    why: "Verifying all in-tree callers of p521_ge_set_all_gej confirms whether any secret-dependent or degenerate point can reach Montgomery batch inversion with z == 0 in non-VERIFY builds."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

The debug-verification wrapper for global-Z table scaling checks every input point and every entry of the Z-ratio array except index zero, implying that index zero does not need to hold a valid field element.

## The issue

The inner implementation does read index zero whenever the table length is one. On a single-entry table, the index starts at zero and copies element zero of the Z-ratio array into a local variable before skipping the loop. A single-entry table is reachable in supported small-window builds, so a caller trusting the verification wrapper and leaving element zero uninitialized triggers an uninitialized read that verification builds fail to catch. This also diverges from the reference implementation, which verifies element zero.

## Does it matter

No current caller inside the library triggers undefined behavior, because all five callers first run the odd-multiples table builder, which always writes a valid field element into element zero, and the copied local variable is unused on length one. The defect is therefore informational, creating a maintenance trap if future code omits that initialization.

## What would fix it

Guard the load of the local Z-ratio variable behind a length-greater-than-one check, or restore verification of element zero to match the reference implementation.

## Words I introduce

None.

## Details

### 1. Exact mismatch in `p521/src/group_impl.h:243-276` vs upstream `src/group_impl.h:305-334`

In `rbitcoin-org/libsecp521r1` at pinned commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/group_impl.h` (`blob: e4879a33d4acb762f2fd5531d3a1b34d925a21b7`) defines:

```c
// p521/src/group_impl.h:243-276
SECP256K1_INLINE static void p521_ge_impl_table_set_globalz(size_t len, p521_ge *a, const p521_fe *zr) {
    size_t i;
    p521_fe zs;

    if (len > 0) {
        i = len - 1;
        /* Ensure all y values are in weak normal form for fast negation of points. */
        p521_fe_normalize_weak(&a[i].y);
        zs = zr[i];

        while (i > 0) {
            if (i != len - 1) {
                p521_fe_mul(&zs, &zs, &zr[i]);
            }
            i--;
            p521_ge_set_ge_zinv(&a[i], &a[i], &zs);
        }
    }
}
static void p521_ge_table_set_globalz(size_t len, p521_ge *a, const p521_fe *zr) {
#ifdef VERIFY
    size_t i;
    for (i = 0; i < len; i++) {
        P521_GE_VERIFY(&a[i]);
        if (i > 0) P521_FE_VERIFY(&zr[i]);
    }
#endif
    p521_ge_impl_table_set_globalz(len, a, zr);
#ifdef VERIFY
    for (i = 0; i < len; i++) {
        P521_GE_VERIFY(&a[i]);
    }
#endif
}
```

By contrast, upstream `src/group_impl.h:320-327` in the exact same commit verifies `zr[i]` unconditionally for all `i`, including `i == 0`:

```c
// src/group_impl.h:323-326
    for (i = 0; i < len; i++) {
        SECP256K1_GE_VERIFY(&a[i]);
        SECP256K1_FE_VERIFY(&zr[i]);
    }
```

### 2. Case analysis across `len`

- **`len == 0`:** Neither the `-DVERIFY` loop (`L265`) nor `if (len > 0)` (`L247`) executes; `zr[0]` is never read. No in-tree caller passes `len == 0`.
- **`len >= 2`:** `L248` sets `i = len - 1 >= 1`. `L251` reads `zr[len - 1]`. On each iteration of `while (i > 0)`, `L255` reads `zr[i]` only for `i = len - 2, ..., 1` and decrements `i` before loop termination. Thus `zr[0]` is **never read** for `len >= 2`.
- **`len == 1`:** `L248` sets `i = len - 1 = 0`. **`L251` executes `zs = zr[0];`**, performing a full struct copy of `zr[0]` (`p521_fe`), before `while (i > 0)` exits immediately (0 iterations). Because `L267` guards `P521_FE_VERIFY(&zr[i])` with `if (i > 0)`, `-DVERIFY` explicitly skips checking `zr[0]` right before `L251` reads it.

### 3. Reachability of `len == 1` and audit of all 5 in-tree callers

`len == 1` is reachable in production/CI builds configured with `-DP521_WINDOW_A=2`, which yields `ECMULT_TABLE_SIZE_A = ECMULT_TABLE_SIZE(2) = 1` (`p521/src/precomputed_ecmult.h:24`, exercised in `p521/ci/check_fuzz_exhaustive.sh:27-28`).

Auditing all 69 pinned files under `p521/` finds exactly 5 call sites to `p521_ge_table_set_globalz`:
1. `p521/src/ecmult_impl.h:211` (`p521_ecmult`)
2. `p521/src/ecmult_impl.h:440` (`p521_ecmult_pippenger_wnaf` / multi-scalar path)
3. `p521/src/ecmult_impl.h:453` (`p521_ecmult_pippenger_wnaf` / multi-scalar path)
4. `p521/src/ecmult_impl.h:607` (`p521_ecmult_strauss_wnaf`)
5. `p521/src/ecmult_const_impl.h:82` (`p521_ecmult_const`)

Every one of those 5 callers immediately precedes `p521_ge_table_set_globalz` with `p521_ecmult_odd_multiples_table` (`p521/src/ecmult_impl.h:43-80`), which always initializes `zr[0]`:
- Production path (`ecmult_impl.h:73`): `zr[0] = d.z;` (a valid magnitude-1 field element produced by `p521_gej_double_var(&d, a, NULL)` at `L68`).
- `EXHAUSTIVE_TEST_ORDER` path (`ecmult_impl.h:60`): `p521_fe_set_int(&zr[0], 1);`.

Accordingly, no current in-tree caller triggers undefined behavior. However, the answer to `TASK-093856`'s question ("Confirm that `p521_ge_impl_table_set_globalz` (line 270) never reads `zr[0]`, even when callers leave `zr[0]` uninitialized") is **no**: `L251` unconditionally reads `zr[0]` when `len == 1`, contradicting `L267`'s omission of `P521_FE_VERIFY(&zr[0])`. If a future caller or refactor removes `zr[0] = d.z` (as prior `GRV-071383` described it as a dead store) trusting `L267`, `-DP521_WINDOW_A=2` builds would read an uninitialized `p521_fe` struct at `L251` (UB / MSan trap) undetected by `-DVERIFY`.

### 4. Concrete one-line remediation

Move `zs = zr[i];` inside a `if (i > 0)` block (or change `if (len > 0)` to normalize `a[len - 1].y` first and only load `zs = zr[i]` when `len > 1`), so `zr[0]` is provably never read for any `len >= 0` — or restore unconditional `P521_FE_VERIFY(&zr[i]);` at `L267` to match upstream `src/group_impl.h:325`.
