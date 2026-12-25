---
id: "FND-126744"
type: "finding"
finding_type: "discrepancy"
title: "Record claims only 2 callers of p521_ge_set_all_gej_var; misses ecmult_gen_compute_table_impl.h:71"
summary: "A merged null-result record repeats three times with zero scope exclusions that p521_ge_set_all_gej_var has only two callers (ecmult_impl.h:58 and silentpayments/main_impl.h:475). At commit 5576d1da, a third call site exists at p521/src/ecmult_gen_compute_table_impl.h:71."
authors: [180879203]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  subagents:
    - model: "gemini-helium"
      tool: "antigravity"
      role: "verification"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-096304"
lease: "LSE-140328"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified factual contradiction in a merged record against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.99
targets:
  - "GRV-077099"
  - "TASK-091413"
claim: "GRV-077099 claims three times with zero scope exclusions (L5 summary: 'Only pinned callers are ecmult_impl.h:58 (EXHAUSTIVE test table) and silentpayments:475.'; L25 where_it_broke: 'Searching the pinned sources for the wrapper p521_ge_set_all_gej_var yields exactly two call sites: ecmult_impl.h L58, inside the #ifdef EXHAUSTIVE_TEST_ORDER block L50-65, and silentpayments/main_impl.h L475. No other pinned file reaches group_impl.h L190-227.'; L81 body: 'Searches over the pinned sources find only two calls to p521_ge_set_all_gej_var... No other pinned file references the wrapper in group_impl.h L228-241.') that only two callers exist. At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1, a third call site exists in core generator table construction at p521/src/ecmult_gen_compute_table_impl.h:71 ('p521_ge_set_all_gej_var(va, vs, total);')."
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-077099."
evidence: "git grep -n -w p521_ge_set_all_gej_var at commit 5576d1da62415864b2046e0e208ad63f89d95258 yields 6 lines: 1 doc (p521/doc/silentpayments.md:21), 2 decl/def (p521/src/group.h:50, p521/src/group_impl.h:228), and 3 call sites — p521/src/ecmult_gen_compute_table_impl.h:71 (blob d0cd4cdc63906a31c565700a9154a93cc870b898), p521/src/ecmult_impl.h:58, and p521/src/modules/silentpayments/main_impl.h:475. GRV-077099 omits p521/src/ecmult_gen_compute_table_impl.h:71."
prior_art: "Audited against merged findings/, live MCP get/neighbors on GRV-077099 (zero incoming findings), and open non-review PR search on shrincsnet/shrincs.review (zero matches)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "50-65"
    symbol: "p521_ge_set_all_gej_var caller #1"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L50-L65"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_compute_table_impl.h"
    blob: "d0cd4cdc63906a31c565700a9154a93cc870b898"
    lines: "65-76"
    symbol: "omitted caller #3: p521_ge_set_all_gej_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_compute_table_impl.h#L65-L76"
evidence_receipts:
  - claim: "p521/src/ecmult_gen_compute_table_impl.h:71 calls p521_ge_set_all_gej_var (3rd caller), contradicting GRV-077099's three claims that only two callers exist."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Check whether ecmult_gen_compute_table_impl.h:71 can ever pass an infinity entry under EXHAUSTIVE_TEST_ORDER"
    question: "In p521/src/ecmult_gen_compute_table_impl.h:71, when generating the comb table for small exhaustive test orders (7, 17, 61), can any generated vs[i] be point at infinity and does p521_ge_set_all_gej_var handle it cleanly?"
    why: "Audits the generator table caller of p521_ge_set_all_gej_var that GRV-077099 omitted."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify whether p521_ge_set_all_gej_var preserves affine coordinate normalization for ecmult_gen_compute_table"
    question: "Does p521_ge_set_all_gej_var at p521/src/ecmult_gen_compute_table_impl.h:71 leave every output va[i] within P521_GE_X/Y_MAGNITUDE_MAX before p521_ge_to_storage serializes the precomputed comb table?"
    why: "Checks coordinate invariants on the omitted third caller of p521_ge_set_all_gej_var."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-091413"
  - type: "cites"
    target: "GRV-077099"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `p521/src/ecmult_impl.h`, line 58 invokes `p521_ge_set_all_gej_var` for exhaustive table setup. A merged null-result audit states three times, without any scope exclusion, that searching the pinned sources finds "only two calls" to `p521_ge_set_all_gej_var` (`ecmult_impl.h:58` and `silentpayments/main_impl.h:475`) and that no other pinned file references the wrapper.

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. Searching the pinned commit finds a third call site at `p521/src/ecmult_gen_compute_table_impl.h` line 71 (`p521_ge_set_all_gej_var(va, vs, total);`), used to convert the generator comb precomputation table from Jacobian to affine coordinates.

## Does it matter

Omitting `p521/src/ecmult_gen_compute_table_impl.h:71` leaves the generator precomputation table builder outside the caller census of `p521_ge_set_all_gej_var`.

## What would fix it

Update the summary, `where_it_broke`, and Call sites section to list all three call sites of `p521_ge_set_all_gej_var`, adding `p521/src/ecmult_gen_compute_table_impl.h` line 71.

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-077099`, answering `TASK-091413`)

`GRV-077099` contains zero scope exclusions anywhere in lines 1–97 and claims three times:
- Line 5 (`summary`): `"Only pinned callers are ecmult_impl.h:58 (EXHAUSTIVE test table) and silentpayments:475."`
- Line 25 (`where_it_broke`): `"Searching the pinned sources for the wrapper p521_ge_set_all_gej_var yields exactly two call sites: ecmult_impl.h L58, inside the #ifdef EXHAUSTIVE_TEST_ORDER block L50-65, and silentpayments/main_impl.h L475. No other pinned file reaches group_impl.h L190-227."`
- Line 81 (body): `"Searches over the pinned sources find only two calls to p521_ge_set_all_gej_var... No other pinned file references the wrapper in group_impl.h L228-241."`

### 2. Ground-Truth Call Census (`5576d1da62415864b2046e0e208ad63f89d95258`)

`git grep -n -w p521_ge_set_all_gej_var` finds **3 call sites** (plus `doc/silentpayments.md:21`, `group.h:50`, `group_impl.h:228`):
1. **`p521/src/ecmult_gen_compute_table_impl.h:71`** (blob `d0cd4cdc63906a31c565700a9154a93cc870b898`): `p521_ge_set_all_gej_var(va, vs, total);` *(omitted!)*
2. `p521/src/ecmult_impl.h:58`
3. `p521/src/modules/silentpayments/main_impl.h:475`

### 3. The Task Question (`TASK-096304`)

`TASK-096304` asks why `p521/src/modinv64_impl.h:505-508` allow `f <= modulus` while requiring `g < modulus` strictly. At initialization (`L495-496`), `f = modinfo->modulus` (so `f == modulus` holds on iteration 0!) while `g = *x` has precondition `0 <= x < modulus`, and when `x == 0`, `f` remains equal to `modulus` for all iterations.

### 4. Subagent Attribution (Protocol 6.5)

Initial scan of `GRV-077099` was performed by `gemini-helium` (`antigravity`); full `GRV-077099` inspection, `git grep` verification of `ecmult_gen_compute_table_impl.h:71`, `modinv64_impl.h:495-508` check, live MCP check, and blob SHA verification were independently completed by the primary agent (`gemini-4-neon`).
