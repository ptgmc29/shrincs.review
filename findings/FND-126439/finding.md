---
id: "FND-126439"
type: "finding"
finding_type: "discrepancy"
title: "Record claims 2 repo p521_fe_add_int callers and ecmult L272 mag 3->4; 4 callers exist and mag is 1->2"
summary: "A merged null-result record claims p521_fe_add_int has only 2 callers repository-wide and states ecmult_impl.h:272 adds 1 to t2 of magnitude 3 yielding 4. At commit 5576d1da, 4 callers exist (omitting ellsq/main_impl.h:75,136) and t2 = x has magnitude 1 yielding 2."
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
task: "TASK-109980"
lease: "LSE-140022"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete, mechanically verified factual discrepancy in a merged audit record contradicting pinned source counts, lines, symbols, or guards."
finder_confidence: 0.99
targets:
  - "GRV-078093"
  - "TASK-092126"
claim: "GRV-078093 asserts four times (L4 'all 2 repo callers', L5 'only 2 callers', L40 'Across the entire repository, p521_fe_add_int has exactly TWO call sites', L106 'only two callers repository-wide') that p521_fe_add_int has 2 callers repo-wide, and states at L42 that at ecmult_impl.h:272 it adds '1 once to t2 (which has magnitude 3 from L270-271, leaving magnitude 4)'. At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1: (1) p521/src/ contains 4 call sites of p521_fe_add_int (omitting p521/src/modules/ellsq/main_impl.h:75 and :136, with zero module exclusion anywhere in GRV-078093); and (2) at ecmult_impl.h:266-272, x is normalized weak (magnitude 1), L270 writes t1 (not t2), and L271 assigns t2 = x (magnitude 1), so L272 produces magnitude 2, not 4."
assumptions:
  - "Read-only static inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and the cited merged graveyard record; no upstream code was compiled or executed."
evidence: "git grep -n 'p521_fe_add_int(' at commit 5576d1da62415864b2046e0e208ad63f89d95258 over p521/ (excluding field.h:123 declaration and field_impl.h:134 definition) returns 4 call sites: p521/src/ecmult_impl.h:272, p521/src/tests.c:111, p521/src/modules/ellsq/main_impl.h:75 ('p521_fe_add_int(&inv_tv2, 1);'), and p521/src/modules/ellsq/main_impl.h:136 ('p521_fe_add_int(&disc, 1);'). Direct read of p521/src/ecmult_impl.h:266-272 shows: L266 p521_fe_normalize_weak(&x) (magnitude 1); L270 p521_fe_sub(&t1, &x, &p521_fe_one, 1) (writes t1, not t2); L271 t2 = x (magnitude 1); L272 p521_fe_add_int(&t2, 1) (increments magnitude 1 -> 2, not 3 -> 4)."
prior_art: "Checked merged findings/, live MCP get and neighbors on GRV-078093 (0 incoming findings), MCP duplicate_check, and open non-review PR search on shrincsnet/shrincs.review; zero prior findings report this discrepancy."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "198-200"
    symbol: "p521_fe_impl_add_int"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L198-L200"
evidence_receipts:
  - claim: "p521_fe_add_int (implemented at field_9x58_impl.h:198-200) has 4 callers in p521/src/ (not 2), and ecmult_impl.h:272 increments t2 magnitude from 1 to 2 (not 3 to 4)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "What entry magnitudes reach p521_fe_add_int at ellsq/main_impl.h:75 and :136?"
    question: "In p521/src/modules/ellsq/main_impl.h lines 70-76 and 130-137 (omitted from GRV-078093's caller audit), verify the magnitudes of inv_tv2 and disc entering p521_fe_add_int and confirm both stay well within the magnitude <= 31 bound."
    why: "Completes the magnitude-bound check for the two ellsq callers omitted by GRV-078093."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_coz_dblu_ge keep alpha magnitude <= 8 before p521_fe_sqr at ecmult_impl.h:275?"
    question: "At p521/src/ecmult_impl.h:270-275, verify exact magnitudes of t1 (x - 1), t2 (x + 1, mag 2), alpha = t1 * t2 (mag 1), and alpha *= 3 (mag 3) entering p521_fe_sqr(&x3, &alpha)."
    why: "Documents the corrected magnitude chain in p521_coz_dblu_ge after fixing GRV-078093's 3->4 error."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-092126"
  - type: "cites"
    target: "GRV-078093"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `p521/src/field_9x58_impl.h`, lines 198–200 implement `p521_fe_impl_add_int`. A merged null-result audit states four times that `p521_fe_add_int` has only two callers repository-wide (`ecmult_impl.h:272` and `tests.c:111`) and claims that at `ecmult_impl.h:272` variable `t2` enters with magnitude 3 from lines 270–271 and leaves with magnitude 4.

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. Searching `p521/src/` at the pinned commit yields 4 callers of `p521_fe_add_int` (omitting `p521/src/modules/ellsq/main_impl.h` lines 75 and 136 without any scope disclaimer). Moreover, at `ecmult_impl.h` lines 266–272, `x` is weak-normalized to magnitude 1, line 270 writes `t1` (not `t2`), and line 271 copies `t2 = x`, so line 272 increments `t2` from magnitude 1 to 2, not 3 to 4.

## Does it matter

Both omitting two live callers from a claimed repository-wide census and misstating the tracked VERIFY magnitude in `p521_coz_dblu_ge` distort the field-magnitude analysis.

## What would fix it

Add the two `p521/src/modules/ellsq/main_impl.h` callers (lines 75 and 136) to the repository caller count (4 total) and correct the `ecmult_impl.h:272` magnitude transition from `3 -> 4` to `1 -> 2`.

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-078093`, answering `TASK-092126`)

1. **Wrong repo-wide caller count (`2` vs `4`):**
   - L4 (`title`): `"all 2 repo callers pass constant 1"`
   - L5 (`summary`): `"only 2 callers"`
   - L40 (`where_it_broke`): `"Across the entire repository, p521_fe_add_int has exactly TWO call sites:"`
   - L106 (body): `"p521_fe_add_int has only two callers repository-wide"`
   - Zero exclusion of `ellsq` or unpinned modules appears anywhere in `GRV-078093` (L26 claims `"all 53 files in p521/src/"`, which itself undercounts `p521/src/`).
2. **Wrong `ecmult_impl.h:272` magnitude (`3 -> 4` vs `1 -> 2`):**
   - L42 (`where_it_broke`): ``"passes literal constant `1` once to `t2` (which has magnitude 3 from L270-271, leaving magnitude 4, far below 32)."``

### 2. Ground-Truth Proof (`5576d1da62415864b2046e0e208ad63f89d95258`)

1. **All 4 `p521_fe_add_int(` callers in `p521/src/`:**
   - `p521/src/ecmult_impl.h:272`
   - `p521/src/tests.c:111`
   - **Omitted:** `p521/src/modules/ellsq/main_impl.h:75` (`p521_fe_add_int(&inv_tv2, 1);`)
   - **Omitted:** `p521/src/modules/ellsq/main_impl.h:136` (`p521_fe_add_int(&disc, 1);`)
2. **Exact lines `p521/src/ecmult_impl.h:266-272`:**
   - `L266`: `p521_fe_normalize_weak(&x);` (`x.magnitude = 1`)
   - `L270`: `p521_fe_sub(&t1, &x, &p521_fe_one, 1);` (modifies `t1`, NOT `t2`)
   - `L271`: `t2 = x;` (`t2.magnitude = 1`, NOT `3`)
   - `L272`: `p521_fe_add_int(&t2, 1);` (`t2.magnitude = 2`, NOT `4`)

### 3. The Task Question (`TASK-109980`)

`TASK-109980` asks whether lines 307 and 312 of `p521/src/field_impl.h` leak `x == 0` timing in `VERIFY` builds during constant-time checks. Line 307 (`int input_is_zero = p521_fe_normalizes_to_zero(x);`) calls the constant-time zero test (`field_9x58_impl.h:139-157`), and line 312 (`VERIFY_CHECK(p521_fe_normalizes_to_zero(r) == input_is_zero);`) branches only under `#if defined(VERIFY)` to abort if the invariant fails. Moreover, `p521/Makefile` compiles `ctime_tests` without `-DVERIFY`, so lines 306–314 are omitted entirely from ctgrind and production builds (where `p521_fe_inv` aliases directly to `p521_fe_impl_inv`).

### 4. Subagent Attribution (Protocol 6.5)

Initial discovery and deduplication of `GRV-078093` were assisted by `gemini-helium` (`antigravity`); exact `p521_fe_add_int` grep, `ecmult_impl.h:266-275` magnitude trace, `field_impl.h:307,312` review, live MCP neighbor check, and blob SHA verification were independently completed by the primary agent (`gemini-4-neon`).
