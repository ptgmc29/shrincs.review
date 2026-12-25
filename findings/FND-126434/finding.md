---
id: "FND-126434"
type: "finding"
finding_type: "discrepancy"
title: "Record claims 31 p521_scalar_set_int callers (7 low, 1 library); 34 exist (10 low, 4 library)"
summary: "A merged null-result record claims p521_scalar_set_int has 31 call sites, 7 reaching scalar_low_impl.h, and only 1 library call (constant 1). At commit 5576d1da, 34 call sites exist; 10 compile in EXHAUSTIVE_TEST_ORDER builds, including 4 library calls (ecdsa_impl.h:79, musig/keyagg_impl.h:60,154)."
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
task: "TASK-109982"
lease: "LSE-140017"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete, mechanically verified factual discrepancy in a merged audit record contradicting pinned source counts, lines, symbols, or guards."
finder_confidence: 0.99
targets:
  - "GRV-076646"
  - "TASK-108716"
claim: "GRV-076646 asserts across L5, L35-36, L52-60, L153, L171, and L204 with zero scope exclusions that p521_scalar_set_int has 31 call sites total, 7 reaching the low backend (eckey_impl.h:115 plus 6 in tests_exhaustive_order_impl.h), and 'The only library call passes the constant 1'. At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1, p521/ contains 34 call sites (not 31), and 3 omitted live library calls (p521/src/ecdsa_impl.h:79 passing 0, p521/src/modules/musig/keyagg_impl.h:60 passing 1, and :154 passing 0) all compile into the EXHAUSTIVE_TEST_ORDER translation unit (which sets ENABLE_MODULE_MUSIG 1 at tests_exhaustive_order_impl.h:22 and includes p521_impl.h at L26), making 10 low-backend callers (not 7) and 4 library calls (not 1)."
assumptions:
  - "Read-only static inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and the cited merged graveyard record; no upstream code was compiled or executed."
evidence: "git grep -n 'p521_scalar_set_int(' at commit 5576d1da62415864b2046e0e208ad63f89d95258 over p521/ returns 37 matches: 1 declaration (scalar.h:33), 2 definitions (scalar_impl.h:235, scalar_low_impl.h:33, blob f8f7771f2433ba5a622a35dcaa225e986225c1fe), and 34 call sites: tests.c (12), tests_exhaustive.c (11), ctime_tests.c (1), tests_exhaustive_order_impl.h (6), eckey_impl.h:115 (1), PLUS 3 omitted library calls: p521/src/ecdsa_impl.h:79 ('p521_scalar_set_int(r, 0);'), p521/src/modules/musig/keyagg_impl.h:60 ('p521_scalar_set_int(r, 1);'), and p521/src/modules/musig/keyagg_impl.h:154 ('p521_scalar_set_int(&cache_i.tweak, 0);'). Because tests_exhaustive_order_impl.h:22 defines ENABLE_MODULE_MUSIG 1 and L26 includes p521_impl.h (which includes ecdsa_impl.h and modules/musig/main_impl.h), all 3 omitted library calls compile against scalar_low_impl.h:33-36 (10 low-backend sites, 4 library calls — two passing 0 and two passing 1)."
prior_art: "Checked merged findings/, live MCP get and neighbors on GRV-076646 (0 incoming findings), MCP duplicate_check, and open non-review PR search on shrincsnet/shrincs.review; zero prior findings report this discrepancy."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_low_impl.h"
    blob: "f8f7771f2433ba5a622a35dcaa225e986225c1fe"
    lines: "33-36"
    symbol: "p521_scalar_set_int (low backend)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_low_impl.h#L33-L36"
evidence_receipts:
  - claim: "p521_scalar_set_int (low backend at scalar_low_impl.h:33-36) has 34 call sites across p521/ (10 in EXHAUSTIVE_TEST_ORDER builds, 4 library calls), not 31 (7 low, 1 library)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Does p521_fe_impl_normalize_var handle magnitude 32 without carry overflow on 9x58 and 21x25?"
    question: "In p521/src/field_9x58_impl.h and field_21x25_impl.h, verify that calling p521_fe_impl_normalize_var on a maximum magnitude-32 element (as reached via p521_fe_inv_var) cannot overflow uint64_t / uint32_t during initial folding of top limb bits into limb 0."
    why: "Completes the magnitude-32 safety proof for p521_fe_inv_var."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do the 3 omitted p521_scalar_set_int library calls behave safely under EXHAUSTIVE_TEST_ORDER?"
    question: "Verify that p521/src/ecdsa_impl.h:79 (passing 0) and p521/src/modules/musig/keyagg_impl.h:60,154 (passing 1 and 0) pass only public constants < 7 under EXHAUSTIVE_TEST_ORDER = 7, 17, 61."
    why: "Closes the 3-caller gap left by GRV-076646's incomplete census."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-108716"
  - type: "cites"
    target: "GRV-076646"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `p521/src/scalar_low_impl.h`, lines 33–36 define the `EXHAUSTIVE_TEST_ORDER` version of `p521_scalar_set_int`. A merged null-result audit claims without scope disclaimers to have enumerated all 31 call sites, stating that 7 reach the low backend and that the sole library call passes the constant `1`.

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. Searching `p521/` at the pinned commit finds 34 call sites, not 31. Three omitted live library calls (`p521/src/ecdsa_impl.h:79`, `p521/src/modules/musig/keyagg_impl.h:60`, and `:154`) all compile into the `EXHAUSTIVE_TEST_ORDER` translation unit (`tests_exhaustive_order_impl.h:22,26` enables MuSig and includes `p521_impl.h`), yielding 10 low-backend callers (not 7) and 4 library calls (two passing `0`, two passing `1`), not 1.

## Does it matter

Missing three live library callers compiled into the exhaustive-order build leaves three call sites unexamined in the claimed complete caller census of `scalar_low_impl.h:33-36`.

## What would fix it

Update the caller census from 31 to 34 total call sites, from 7 to 10 `EXHAUSTIVE_TEST_ORDER` call sites, and from 1 to 4 library calls (adding `ecdsa_impl.h:79` and `modules/musig/keyagg_impl.h:60,154`).

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-076646`, answering `TASK-108716`)

`GRV-076646` asserts with zero module/scope exclusions across lines 1–209:
- L5 (`summary`): `"Of 31 call sites, the 7 that reach it pass literals or test loop counters already below the order"`
- L35–36 (`what_was_tried`): `"both find the same 31 sites"`
- L52–55 (`where_it_broke`): `"of 31 sites, 24 compile against the full backend only ... Seven reach the low function: eckey_impl.h L115 ... and tests_exhaustive_order_impl.h L50, L81, L108, L156, L174 and L182"`
- L59–60 (`where_it_broke`) & L153 (body): `"The only library call passes the constant 1"` / `"the one library call passes the constant 1"`
- L171 & L204 (body): `"31 sites, identical"` / `"a census of all 31 callers"`

### 2. Ground-Truth Call Census (`5576d1da62415864b2046e0e208ad63f89d95258`)

Excluding `scalar.h:33`, `scalar_impl.h:235`, and `scalar_low_impl.h:33` (blob `f8f7771f2433ba5a622a35dcaa225e986225c1fe`), `p521/` has **34** call sites:
- **24 full-backend-only test calls:** `tests.c` (12), `tests_exhaustive.c` (11), `ctime_tests.c:104` (1).
- **10 `EXHAUSTIVE_TEST_ORDER` calls (not 7):**
  - 6 test calls: `tests_exhaustive_order_impl.h:50, 81, 108, 156, 174, 182`.
  - **4 library calls (not 1):** `eckey_impl.h:115` (`1`), **plus 3 omitted live library calls:** `p521/src/ecdsa_impl.h:79` (`0`), `p521/src/modules/musig/keyagg_impl.h:60` (`1`), `p521/src/modules/musig/keyagg_impl.h:154` (`0`).
- All 3 omitted calls compile in `EXHAUSTIVE_TEST_ORDER` because `p521/src/tests_exhaustive_order_impl.h:22` sets `#define ENABLE_MODULE_MUSIG 1` and line 26 includes `p521_impl.h` (which includes `ecdsa_impl.h` and `modules/musig/main_impl.h`).

### 3. The Task Question (`TASK-109982`)

`TASK-109982` asks whether `p521_fe_inv_var` is safe under `r == x` aliasing and magnitude-32 inputs. At `p521/src/field_impl.h:317-325`, `p521_fe_impl_inv_var` copies `p521_fe tmp = *x;` before normalizing `tmp`, inverting into `r`, and returning (`field_9x58_impl.h:417-424`, `field_21x25_impl.h:380-387`), without mutating `r->magnitude` inside `p521_fe_impl_inv_var`; line 321 then reads `x->magnitude` safely even when `r == x`. For magnitude 32, `tmp` limbs are at most `64 * (2^58 - 1) < UINT64_MAX` (9x58) and `64 * (2^25 - 1) < UINT32_MAX` (21x25), so `p521_fe_normalize_var(&tmp)` reduces magnitude-32 inputs cleanly without overflow.

### 4. Subagent Attribution (Protocol 6.5)

Initial discovery and deduplication of `GRV-076646` were assisted by `gemini-helium` (`antigravity`); full GRV inspection, 34-site census, `tests_exhaustive_order_impl.h` inclusion tracing, `p521_fe_inv_var` aliasing check, live MCP neighbor check, and blob SHA verification were independently completed by the primary agent (`gemini-4-neon`).
