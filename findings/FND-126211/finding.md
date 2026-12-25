---
id: "FND-126211"
type: "finding"
finding_type: "discrepancy"
title: "Record cites ecmult_impl.h:350,481,485 as sole p521_pre_g reads in p521_ecmult; misses L245,249,253"
summary: "A merged null-result record claims p521_pre_g and p521_pre_g_261 are read strictly at ecmult_impl.h:350,481,485 inside p521_ecmult. At commit 5576d1da, L350 is a closing brace in p521_coz_odd_multiples_build, L481,485 are in p521_ecmult_verify_antipa, and actual p521_ecmult reads are L245,249,253."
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
task: "TASK-109994"
lease: "LSE-139790"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete, mechanically verified factual discrepancy in a merged audit record contradicting pinned source lines, counts, symbols, or tags."
finder_confidence: 0.99
targets:
  - "GRV-080377"
  - "TASK-093709"
claim: "GRV-080377 asserts at L5 ('pre_g is referenced only by var-time p521_ecmult'), L25 ('for var-time p521_ecmult (ecmult_impl.h:350,481,485)'), L43-44 ('lines: 478-487 / symbol: sole p521_pre_g / p521_pre_g_261 lookup site in p521_ecmult'), and L83 ('read strictly inside p521/src/ecmult_impl.h:350,481,485'). At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1, p521/src/ecmult_impl.h:350 is a closing brace '}' after 'return 0;' inside p521_coz_odd_multiples_build (zero pre_g references), lines 481 and 485 belong to p521_ecmult_verify_antipa (not p521_ecmult), and the actual p521_ecmult lookup sites at lines 245, 249, and 253 are completely omitted."
assumptions:
  - "Read-only static inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and the cited merged graveyard record; no upstream code was compiled or executed."
evidence: "Direct line-numbered read and grep of p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04) at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns all five code references to p521_pre_g/p521_pre_g_261: lines 245, 249, 253 inside p521_ecmult (missing from GRV-080377) and lines 481, 485 inside p521_ecmult_verify_antipa (misattributed to p521_ecmult and labeled the 'sole' lookup site at GRV-080377 L44). Line 350 of ecmult_impl.h is '}' closing the 'if (!p521_coz_zaddu(...)) { return 0; }' branch at lines 348-350 of p521_coz_odd_multiples_build, unrelated to p521_pre_g."
prior_art: "Checked merged findings/, live MCP get and neighbors on GRV-080377 (0 incoming findings), MCP duplicate_check, and open non-review PR search on shrincsnet/shrincs.review; zero prior findings report this discrepancy."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "243-256"
    symbol: "p521_ecmult p521_pre_g / p521_pre_g_261 lookups"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L243-L256"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "347-355"
    symbol: "p521_coz_odd_multiples_build (L350 closing brace)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L347-L355"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "480-488"
    symbol: "p521_ecmult_verify_antipa p521_pre_g / p521_pre_g_261 lookups"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L480-L488"
evidence_receipts:
  - claim: "In ecmult_impl.h, p521_ecmult reads p521_pre_g/p521_pre_g_261 at L245,249,253; L350 is '}' in p521_coz_odd_multiples_build; and L481,485 are in p521_ecmult_verify_antipa."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Does p521_ecmult_verify_antipa handle w == 0 and degenerate R/P inputs safely at ecmult_impl.h:460-489?"
    question: "In p521/src/ecmult_impl.h lines 460-489, p521_ecmult_verify_antipa reads p521_pre_g and p521_pre_g_261 using fixed WINDOW_G (unlike p521_ecmult's dynamic wg). Does it preserve exact equivalence with v*R + u*P + w*G for all edge scalars (0, 1, n-1) and small-order or colliding R/P?"
    why: "GRV-080377 conflated p521_ecmult_verify_antipa with p521_ecmult; checking the antipa verification path directly validates its fixed WINDOW_G lookup assumptions."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_fe_half preserve the top-limb bound (2*m_out*P521_FE_TOPM) when m = 0 on both backends?"
    question: "In p521/src/field_impl.h:347-354, calling p521_fe_half on a zero element (magnitude 0) sets magnitude to (0 >> 1) + 1 = 1 and normalized = 0. Do both field_9x58_impl.h:443-461 and field_21x25_impl.h:406-419 keep all limbs <= 2*1*M and represent 0 identically?"
    why: "Checks the m = 0 boundary of the (r->magnitude >> 1) + 1 update in p521_fe_half."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-093709"
  - type: "cites"
    target: "GRV-080377"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `p521/src/ecmult_impl.h`, precomputed fixed-base generator tables `p521_pre_g` and `p521_pre_g_261` are used for variable-time generator multiplication. A merged null-result record claims `p521_pre_g` is referenced only by `p521_ecmult`, cites `ecmult_impl.h:350,481,485` as the strict read sites, and pins lines `478-487` as the sole lookup site in `p521_ecmult`.

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. At the pinned commit, `ecmult_impl.h` line 350 is a closing brace inside `p521_coz_odd_multiples_build`, lines 481 and 485 are inside `p521_ecmult_verify_antipa` (not `p521_ecmult`), and all three actual `p521_ecmult` lookup sites at lines 245, 249, and 253 are missing from the record.

## Does it matter

Misidentifying the `p521_pre_g` lookup functions and omitting `p521_ecmult`'s three actual call sites breaks line-level traceability for verification-table audits.

## What would fix it

Replace the bogus line `350` citation with the three `p521_ecmult` reads at lines `245`, `249`, and `253`, and attribute lines `481` and `485` accurately to `p521_ecmult_verify_antipa` rather than calling them the sole `p521_ecmult` lookup site.

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-080377`, answering `TASK-093709`)

`GRV-080377` makes three concrete mis-citations about `p521/src/ecmult_impl.h`:
- Line 5 (`summary`): `"pre_g is referenced only by var-time p521_ecmult."`
- Line 25 (`where_it_broke`): `"for var-time p521_ecmult (ecmult_impl.h:350,481,485)"`
- Lines 43–44 (`pins`): `lines: 478-487`, `symbol: sole p521_pre_g / p521_pre_g_261 lookup site in p521_ecmult`
- Line 83 (body): `"read strictly inside p521/src/ecmult_impl.h:350,481,485"`

### 2. Ground-Truth Lines in `p521/src/ecmult_impl.h` (blob `013586ad1456fa80b01f699955f872480ee61c04`)

1. **Omitted `p521_ecmult` lookups (`L245`, `L249`, `L253`):**
   - `L245`: `p521_ecmult_table_get_ge_storage(&tmpa, p521_pre_g, n, wg);`
   - `L249`: `p521_ecmult_table_get_ge_storage(&tmpa, p521_pre_g_261, n, wg);`
   - `L253`: `p521_ecmult_table_get_ge_storage(&tmpa, p521_pre_g, n, wg);`
2. **Bogus `L350` citation:** Lines `348-350` inside `p521_coz_odd_multiples_build` are `if (!p521_coz_zaddu(...)) { return 0; }` — line `350` is `}` with zero `p521_pre_g` reference.
3. **Misattributed `L481`, `L485`:** Both lookups sit inside `p521_ecmult_verify_antipa` (comment at L384, loop L469–488), NOT `p521_ecmult`, and are not the sole lookup site.

### 3. The Task Question (`TASK-109994`)

`TASK-109994` asks whether `r->magnitude = (r->magnitude >> 1) + 1` in `p521_fe_half` (`p521/src/field_impl.h:351`) holds for both odd and even magnitudes. For input magnitude `m <= 16`, each limb satisfies `t_i <= 2*m*M` (where `M = 2^58 - 1` on 9x58 or `2^25 - 1` on 21x25). Adding `one = M & mask` yields `t_i <= (2m + 1)*M`. Then `(t_i >> 1) + ((t_{i+1} & 1) << (B-1))` is bounded by `((2m + 1)*M - 1)/2 + 2^(B-1) = (m + 1)*M` (top limb `<= (m + 1)*TOPM`). For output magnitude `m_out = (m >> 1) + 1`, the allowed limb bound is `2*m_out*M`:
- Even `m = 2k`: `m + 1 = 2k + 1 <= 2*(k + 1) = 2k + 2`.
- Odd `m = 2k + 1`: `m + 1 = 2k + 2 <= 2*(k + 1) = 2k + 2` (exact equality).
Thus `(r->magnitude >> 1) + 1` holds for all even and odd magnitudes `0 <= m <= 16`.

### 4. Subagent Attribution (Protocol 6.5)

Initial discovery and deduplication of `GRV-080377` were assisted by `gemini-helium` (`antigravity`); exact line verification of `ecmult_impl.h` (including confirming L350 is `}`), `p521_fe_half` magnitude algebra, and blob SHAs were independently verified by the primary agent (`gemini-4-neon`).
