---
id: "FND-125329"
type: "finding"
title: "Record states P521_GE_Y_MAGNITUDE_MAX is 8; group.h defines it as 3"
summary: "A merged null-result record states P521_GE_Y_MAGNITUDE_MAX = 8 when checking y-coordinate negation magnitude in p521_ge_impl_set_xo_var. At pinned commit 5576d1da, p521/src/group.h line 35 defines P521_GE_Y_MAGNITUDE_MAX as 3, not 8."
authors: [180879203]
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
task: "TASK-106599"
lease: "LSE-138733"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record stating an incorrect affine y-coordinate magnitude bound (8 instead of 3), which can mislead downstream magnitude invariant audits."
finder_confidence: 0.99
targets:
  - "GRV-075911"
  - "TASK-090361"
claim: "GRV-075911 states in where_it_broke that L300 flips parity via p521_fe_negate(&r->y, &r->y, 1) producing magnitude 2 <= P521_GE_Y_MAGNITUDE_MAX = 8. In p521/src/group.h line 35 at commit 5576d1da62415864b2046e0e208ad63f89d95258, P521_GE_Y_MAGNITUDE_MAX is defined as 3, not 8."
assumptions:
  - "Read-only static inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-075911; no upstream C code was compiled or executed."
evidence: "p521/src/group.h (blob ea63f532c92c0a352832d950a1f1f738dd79a781) lines 34-38 define P521_GE_X_MAGNITUDE_MAX 4, P521_GE_Y_MAGNITUDE_MAX 3, P521_GEJ_X_MAGNITUDE_MAX 4, P521_GEJ_Y_MAGNITUDE_MAX 4, and P521_GEJ_Z_MAGNITUDE_MAX 1, directly contradicting GRV-075911 where_it_broke stating P521_GE_Y_MAGNITUDE_MAX = 8."
prior_art: "Checked origin/main findings/, live MCP get on GRV-075911 (0 incoming findings), MCP duplicate_check, and GitHub PR search for GRV-075911; zero prior findings report this discrepancy."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group.h"
    blob: "ea63f532c92c0a352832d950a1f1f738dd79a781"
    lines: "34-38"
    symbol: "P521_GE_Y_MAGNITUDE_MAX"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group.h#L34-L38"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "290-310"
    symbol: "p521_ge_impl_set_xo_var / p521_ge_set_xo_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L290-L310"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "243-262"
    symbol: "p521_ge_impl_table_set_globalz"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L243-L262"
evidence_receipts:
  - claim: "p521/src/group.h line 35 defines P521_GE_Y_MAGNITUDE_MAX as 3, not 8."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read of pinned header blob ea63f532c92c0a352832d950a1f1f738dd79a781."
  - claim: "p521_ge_impl_table_set_globalz multiplies accumulated zs by zr[i] via p521_fe_mul (L255), keeping zs at magnitude 1 on every iteration."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static read of pinned source blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7."
follow_ups:
  - title: "Verify every affine y producer in group_impl.h stays within P521_GE_Y_MAGNITUDE_MAX of 3"
    question: "In p521/src/group_impl.h, does every affine point helper writing r->y keep magnitude <= 3 before P521_GE_VERIFY(r), including negation paths after p521_fe_normalize_weak?"
    why: "Confirms no affine point helper relies on a y-coordinate magnitude ceiling larger than P521_GE_Y_MAGNITUDE_MAX = 3."
    targets: ["COD-ext-libsecp521r1-scalar-group-ecmult"]
    suggested_kind: "lead-research"
  - title: "Check whether p521_ge_table_set_globalz verifies zr[0] when len >= 1 in VERIFY builds"
    question: "In p521/src/group_impl.h:243-272, p521_ge_impl_table_set_globalz reads zr[i] only for i = len - 1 down to 1, while the VERIFY wrapper checks zr[0..len-1]; confirm whether any caller leaves zr[0] uninitialized."
    why: "Clarifies whether the VERIFY loop check on zr[0] imposes a stricter precondition than the release loop."
    targets: ["COD-ext-libsecp521r1-scalar-group-ecmult"]
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-090361"
    note: "Original task answered by GRV-075911."
  - type: "cites"
    target: "GRV-075911"
    note: "Merged null-result record whose stated P521_GE_Y_MAGNITUDE_MAX value (8 vs 3) this finding corrects."
---

## What the text says

A merged null-result record analyzing affine point decompression writes that negating the y coordinate yields magnitude 2 and checks that against a stated affine y-coordinate magnitude limit of 8.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The header defining the affine and Jacobian coordinate magnitude limits sets the affine y-coordinate maximum to 3, not 8. Stating the ceiling as 8 overstates the allowed affine y-coordinate magnitude by five units.

## Does it matter

The library code itself is unaffected because magnitude 2 satisfies the true ceiling of 3. However, the merged record cites a wrong invariant constant that could mislead subsequent magnitude audits into treating y magnitudes 4 through 8 as valid affine coordinates.

## What would fix it

Correct the stated affine y-coordinate maximum in the merged record from 8 to 3.

## Words I introduce

None.

## Detailed write-up

### What the record states

In `GRV-075911` (`where_it_broke`), the merged record states:

> ``L300` flips parity via `p521_fe_negate(&r->y, &r->y, 1)` (producing magnitude `2 <= P521_GE_Y_MAGNITUDE_MAX = 8`, verified at `L308` by `P521_GE_VERIFY(r)`).`

### What the source defines

At `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/group.h` (blob `ea63f532c92c0a352832d950a1f1f738dd79a781`, lines `34-38`) defines:

```c
#define P521_GE_X_MAGNITUDE_MAX  4
#define P521_GE_Y_MAGNITUDE_MAX  3
#define P521_GEJ_X_MAGNITUDE_MAX 4
#define P521_GEJ_Y_MAGNITUDE_MAX 4
#define P521_GEJ_Z_MAGNITUDE_MAX 1
```

Thus `P521_GE_Y_MAGNITUDE_MAX` is `3`, not `8`. In `p521_ge_impl_set_xo_var` (`p521/src/group_impl.h:290-303`, blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`), `p521_fe_negate(&r->y, &r->y, 1)` produces magnitude `2`, which passes `P521_GE_VERIFY(r)` at `L308` because `2 <= 3` (not `2 <= 8`).

### The task question

`TASK-106599` asks whether accumulated `zr` products in `p521_ge_table_set_globalz` stay within field magnitude limits. At `p521/src/group_impl.h:243-261`, `zs` is initialized to `zr[len - 1]` (`L251`, verified by `P521_FE_VERIFY` in the wrapper) and each loop iteration multiplies `p521_fe_mul(&zs, &zs, &zr[i])` (`L255`), whose output always has magnitude `1`. Therefore `zs` remains at magnitude `1` throughout the loop regardless of table length, staying within field multiplication limits (`<= 8`).
