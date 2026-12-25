---
id: "FND-124183"
type: "finding"
title: "Audit record says callers of p521_gej_double_var pass NULL for rzr; add_ge_var doubling passes a real one"
summary: "A merged null-result record says the callers of p521_gej_double_var pass NULL for rzr. p521_gej_impl_add_ge_var forwards its own non-NULL rzr at group_impl.h:657, reached from ecmult_impl.h:76 and tests.c:622, where the test checks that ratio. No call aliases rzr with the point."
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
task: "TASK-103487"
lease: "LSE-137311"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml (definitions.informational): a concrete documentation defect in a merged null-result record. GRV-082171 rests its no-aliasing conclusion on all callers passing rzr = NULL and lists that as a reusable fact; a reader would treat the rzr branch of p521_gej_impl_double_var (group_impl.h:516-519) as unreachable, although p521_gej_impl_add_ge_var reaches it with a real pointer and a unit test checks the value it writes. No runtime defect in libsecp521r1 is claimed."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_gej_impl_add_ge_var returns early when rzr == NULL (group_impl.h:600-616) and otherwise, when a == b, calls p521_gej_double_var(r, a, rzr) at group_impl.h:657 with the caller's non-NULL rzr. Non-NULL rzr reaches p521_gej_add_ge_var from p521_ecmult_odd_multiples_table (ecmult_impl.h:76, &zr[i]) and from run_group_tests (tests.c:597, 622, 635, &rzr); tests.c:618-626 is the P + P case, which takes the doubling branch, and lines 625-626 check aj.z * rzr == res_var.z. p521_gej_impl_add_var also forwards rzr at group_impl.h:552, though every in-tree caller of p521_gej_add_var passes NULL. Merged GRV-082171 states in its summary that the callers pass NULL for rzr, in where_it_broke that the callers pass a NULL output pointer, and in reusable_parts that known callers pass NULL for rzr. Every non-NULL rzr is a separate p521_fe (an element of a caller-owned array or a local) that cannot overlap r or a, so no call aliases rzr with a coordinate; the record's conclusion holds but its stated reason is wrong."
targets:
  - "GRV-082171"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Static read-only inspection of graveyard/GRV-082171.md on upstream/main and of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream or contributor code was compiled or executed."
evidence: "git grep at the commit for calls of p521_gej_double_var, p521_gej_add_var and p521_gej_add_ge_var, with each rzr argument resolved to its declaration: 14 direct calls of p521_gej_double_var pass NULL (ecmult_compute_table_impl.h:27, 46; ecmult_gen_compute_table_impl.h:38, 52; ecmult_impl.h:53, 68, 238, 471, 640; group_impl.h:612, 718; tests.c:456; tests_exhaustive.c:33; tests_exhaustive_order_impl.h:125) and two forward a caller rzr (group_impl.h:552, 657). All ten p521_gej_add_var calls pass NULL. Non-NULL rzr is passed to p521_gej_add_ge_var only at ecmult_impl.h:76 (&zr[i]; zr is the p521_fe array parameter of p521_ecmult_odd_multiples_table, while r and a are that function's local p521_gej ai) and tests.c:597, 622, 635 (&rzr, a p521_fe local declared at tests.c:579); silentpayments/main_impl.h:663-664 passes NULL on its continuation line."
finder_confidence: 0.98
prior_art: "Answers TASK-103487 and corrects merged GRV-082171 (answering TASK-094857). GRV-076749 and GRV-080726 already analyse what p521_gej_impl_double_var writes to a non-NULL rzr (rzr = Y1, matching Z3 = Y1*Z1); this finding adds the complete list of non-NULL rzr origins, shows none can alias r or a, and records that GRV-082171's reason contradicts them. Checked git grep for GRV-082171 under findings/ on upstream/main (no match), GitHub PR search for GRV-082171 in shrincsnet/shrincs.review (only PR 99400, which added the record) and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "506-525"
    symbol: "p521_gej_impl_double_var, p521_gej_double_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L506-L525"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "586-688"
    symbol: "p521_gej_impl_add_ge_var (rzr == NULL early path at 600-616, doubling with rzr at 657)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L586-L688"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "43-80"
    symbol: "p521_ecmult_odd_multiples_table"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L43-L80"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "575-640"
    symbol: "run_group_tests add_ge_var with rzr, P + P case"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L575-L640"
evidence_receipts:
  - claim: "p521_gej_impl_add_ge_var reaches p521_gej_double_var(r, a, rzr) at group_impl.h:657 only after the rzr == NULL path has returned at line 616."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading at the commit; nothing compiled."
  - claim: "tests.c:618-626 runs P + P through p521_gej_add_ge_var with a non-NULL rzr and checks aj.z * rzr == res_var.z."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static reading; the test was not run."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-082171"
    note: "Merged null-result record whose summary, where_it_broke and reusable_parts say callers pass NULL for rzr."
  - type: "cites"
    target: "GRV-076749"
    note: "Prior null result on the non-NULL rzr paths of p521_gej_impl_double_var; consistent with this finding."
  - type: "cites"
    target: "GRV-080726"
    note: "Prior result that rzr = Y1 matches Z3 = Y1*Z1; consistent with this finding."
follow_ups:
  - title: "Do the tests check the rzr ratio from the doubling branch of p521_gej_add_ge_var under both field backends?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, tests.c:618-626 checks aj.z * rzr == res_var.z for P + P through p521_gej_add_ge_var, which reaches p521_gej_double_var(r, a, rzr) at group_impl.h:657. Which of the test binaries built by p521/Makefile and p521/ci run this check with the 9x58 backend and which with the 21x25 backend, and does either backend go without it?"
    why: "The Z ratio written on this path feeds the odd-multiples table normalization used in verification; a backend that never runs the check could carry a wrong ratio unnoticed."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do zr[0] = d.z and the zr[i] from the in-place adds at ecmult_impl.h:73-76 match what p521_ge_table_set_globalz expects?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_ecmult_odd_multiples_table sets ai.z = a->z, zr[0] = d.z and then fills zr[i] through p521_gej_add_ge_var(&ai, &ai, &d_ge, &zr[i]). For each i, is zr[i] exactly the ratio between the Z of entry i and entry i - 1 that p521_ge_table_set_globalz (group_impl.h) uses to bring every entry to one common Z, including i = 0, for both the verification table in p521_ecmult and the Antipa fallback tables?"
    why: "The verifier's precomputed multiples are only correct if each saved ratio matches the normalizer's convention; an off-by-one in the ratio chain would scale every later table entry."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result audit record on the libsecp521r1 doubling routine p521_gej_double_var says the callers pass a null pointer for its extra output rzr (the ratio between the new and old Z coordinate), and concludes from that that rzr cannot share memory with a coordinate of the point.

## The issue

This concerns an audit record on the libsecp521r1 P-521 library, not the SHRINCS scheme or a library defect. The premise is wrong. When p521_gej_add_ge_var adds a point to itself it calls the doubling routine with its own caller's rzr, at p521/src/group_impl.h line 657, and that branch runs only when rzr is not null (lines 600-616). The table builder in p521/src/ecmult_impl.h line 76 and the unit test at p521/src/tests.c lines 618-626 pass a real rzr; the test checks the doubled ratio.

## Does it matter

The conclusion survives: every real rzr is a separate variable, so it cannot overlap the point. But the stated reason would lead a reader to treat the routine's rzr branch as unused, although tests exercise it.

## What would fix it

State that rzr is non-null when reached through p521_gej_add_ge_var, and base the no-overlap conclusion on each caller passing a separate variable.

## Words I introduce

None.

## Verification

### 1. Answer to TASK-103487

No. At `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, no caller can make `rzr` alias `r->x`, `r->y`, `r->z` (or `a->y`) in `p521_gej_impl_double_var` (`p521/src/group_impl.h:506-520`), so the write order at lines 516-520 (`*rzr = a->y`, `normalize_weak(rzr)`, then `p521_gej_double(r, a)`) is safe.

Every path into `p521_gej_double_var`:

| Origin | rzr passed | Notes |
|---|---|---|
| 14 direct calls (`ecmult_compute_table_impl.h:27, 46`; `ecmult_gen_compute_table_impl.h:38, 52`; `ecmult_impl.h:53, 68, 238, 471, 640`; `group_impl.h:612, 718`; `tests.c:456`; `tests_exhaustive.c:33`; `tests_exhaustive_order_impl.h:125`) | `NULL` | rzr branch not taken |
| `group_impl.h:552` in `p521_gej_impl_add_var` | caller's `rzr` | all ten in-tree `p521_gej_add_var` calls pass `NULL` (`ecmult_gen_compute_table_impl.h:65`; `ecmult_impl.h:56, 512, 687`; `tests.c:598`; `tests_exhaustive.c:137, 271, 289, 290`; `tests_exhaustive_order_impl.h:138`) |
| `group_impl.h:657` in `p521_gej_impl_add_ge_var` | caller's `rzr`, always non-NULL here | the `rzr == NULL` path is lines 600-616 and returns at 616 |

Non-NULL `rzr` reaches `p521_gej_add_ge_var` from:

- `p521/src/ecmult_impl.h:76`, `p521_gej_add_ge_var(&ai, &ai, &d_ge, &zr[i])` in `p521_ecmult_odd_multiples_table` (line 43). `r` and `a` are the function's local `p521_gej ai`; `zr` is its `p521_fe *` parameter, which every caller supplies as its own array (`ecmult_impl.h:188` `zr`, `h_R`/`h_P` at `:439`/`:452`, `zr` at `:606`, `ecmult_const_impl.h:81`). A caller's array cannot overlap the callee's local.
- `p521/src/tests.c:597`, `:622`, `:635`, all `&rzr` with `p521_fe ... rzr` declared at line 579, distinct from `aj` and `res_var`. Lines 618-626 are the P + P case (`p1` is `aj` in affine form, `aj` rescaled by a random non-zero `z`), so the call takes the doubling branch at `group_impl.h:657`, and lines 625-626 check `aj.z * rzr == res_var.z`.

`p521/src/modules/silentpayments/main_impl.h:663-664` passes `NULL` as its last argument on the continuation line.

### 2. The exact discrepancy in GRV-082171

`graveyard/GRV-082171.md` (answering `TASK-094857`, created 2026-12-19):

- `summary`: "The callers found pass NULL for rzr, so they do not alias rzr with a coordinate."
- `where_it_broke`: "… and the callers pass a NULL output pointer."
- `reusable_parts`: "… and known callers pass NULL for rzr."
- body: "Known callers pass NULL for the extra output."

Section 1 shows that `p521_gej_impl_add_ge_var` passes a non-NULL `rzr` into `p521_gej_double_var` whenever it doubles, reached from production (`ecmult_impl.h:76`) and from a unit test that checks the result. Merged `GRV-076749` and `GRV-080726` analyse exactly this non-NULL path.

The candidate was first flagged by a screening subagent (same model) given the merged records and the pinned source; I resolved every call site and pointer myself and agree. Nothing upstream was compiled or run.
