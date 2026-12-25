---
id: "FND-124168"
type: "finding"
title: "Record says the odd-multiples builder compares 2P with (2j-3)P; it uses (2j-1)P, so its indices are off by one"
summary: "A merged null-result record says the Co-Z odd-multiples builder compares 2P with (2j-3)P, giving equality and opposite cases at j = 6/11/33 and 4/9/31 for orders 7/17/61. The code adds 2P to xy_out[j-1] = (2j-1)P, so the cases are 2j = 3 and 2j = -1 mod q: j = 5/10/32 and 3/8/30."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "Claude Code"
      role: "record audit against pinned source"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-102009"
lease: "LSE-137296"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record offers its congruences and first collision indices as reusable for sizing a test that forces the collision branch; using them gives a table one entry too large for each order and the wrong formula."
finder_confidence: 0.97
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-082341 says the builder 'compares 2P with (2j-3)P for j = 1 ... n-1', that 'Equality requires 2j = 5 mod q, and the opposite case requires 2j = 1 mod q', and lists first indices 6/11/33 and 4/9/31. In ecmult_impl.h L343-348, step j calls p521_coz_zaddu(&xy_out[j], &d_xy, ..., &d_xy, &xy_out[j - 1]) with d_xy = 2P and xy_out[j-1] = (2j-1)P (comment at L333). Collision needs (2j-1) = 2 or -2 mod q: j = 5/10/32 (equal) and 3/8/30 (opposite)."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "Exhaustive builds use WINDOW_A 3, 4, 5 for orders 7, 17, 61 (ecmult_impl.h L18-25) and table size 2^(WINDOW_A-2)."
evidence: "ecmult_impl.h (blob 013586ad) L333 comment 'Build odd multiples [1*P, 3*P, ..., (2*n - 1)*P]'; L343 p521_coz_dblu_ge(&d_xy, &xy_out[0], &z_acc, p) sets d_xy = 2P and xy_out[0] = P; L347-348 loop j = 1..n-1 with p1 = d_xy, p2 = xy_out[j - 1]. p521_coz_zaddu L302-310 returns 0 when p2.x - p1.x normalizes to zero. My python3 -I model: code gives equal/opposite first j = 5/3, 10/8, 32/30 for q = 7, 17, 61; the record's congruences give 6/4, 11/9, 33/31."
prior_art: "Checked git grep over findings and graveyard for the record ID (GRV-082888 cites it without correcting it), gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate; nearest 0.20). GRV-075061, cited by the record, examined the same x-collision branch; this finding corrects the record's index formula, not the branch behaviour."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "298-352"
    symbol: "p521_coz_zaddu and p521_coz_odd_multiples_build"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L298-L352"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "18-36"
    symbol: "WINDOW_A for exhaustive orders and ECMULT_TABLE_SIZE_A"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L18-L36"
evidence_receipts:
  - claim: "Step j of the builder adds d_xy = 2P to xy_out[j-1] = (2j-1)P, so a collision needs (2j-1) = +2 or -2 mod q."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "With windows 3, 4, 5 the table sizes are 2, 4, 8, so j <= 1, 3, 7, below every collision index; the record's conclusion holds."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Indices computed with my own python3 -I model; no exhaustive build was run."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-082341"
    note: "The record whose index formula and table this finding corrects."
  - type: "cites"
    target: "GRV-075061"
    note: "Earlier check of the same x-collision branch."
follow_ups:
  - title: "Does any test check that p521_ecmult gives the same result through the Co-Z tables and through the Jacobian fallback?"
    question: "p521_ecmult uses Co-Z odd-multiples tables when both builds succeed and a Jacobian odd-multiples fallback otherwise (p521/src/ecmult_impl.h L405-458). Since the Co-Z collision cannot occur on the full curve, the fallback is only taken when a point is missing. Does any test run the same scalars and points through both table constructions (for example by forcing the fallback) and compare the results?"
    why: "Two table builders that are never compared on the same input can drift apart without any test failing."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "For the negated input Peff = -P, does the Co-Z table hold exactly the negations of the table built from P?"
    question: "When u_neg is set, p521_ecmult builds the Co-Z odd-multiples table from Peff = -P (p521/src/ecmult_impl.h L413-418). Since p521_coz_dblu_ge and p521_coz_zaddu depend on the y-coordinates, is each affine entry (2j-1)(-P) after p521_coz_odd_multiples_finish exactly the negation of (2j-1)P, and is the shared Z value the same for both tables?"
    why: "The scalar sign handling assumes this symmetry; a mismatch would give wrong results only for negative recoded scalars."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the small-order exhaustive tests says the builder of the odd-multiples table compares 2P with (2j-3)P at step j. It concludes that equality needs 2j = 5 mod q and the opposite case needs 2j = 1 mod q. It lists the first such steps for orders 7, 17 and 61 as 6, 11, 33 (equal) and 4, 9, 31 (opposite), and offers these for reuse.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. At step j the builder (ecmult_impl.h, lines 343-348) adds 2P to the previous table entry, which is (2j-1)P, as the comment at line 333 says. So the two points share an x-coordinate when 2j-1 = 2 or -2 mod q, that is 2j = 3 or 2j = -1 mod q. The first such steps are 5, 10, 32 (equal) and 3, 8, 30 (opposite). Each of the record's indices is one too high, and its formula would compare 2P with -P at step 1.

## Does it matter

The library is unaffected and the record's conclusion holds: the tables have 2, 4 and 8 entries, so no step reaches a collision. The reusable formulas and indices are wrong.

## What would fix it

Replace (2j-3)P with (2j-1)P, the congruences with 2j = 3 and 2j = -1 mod q, and the indices with 5/10/32 and 3/8/30.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-082341: "The builder compares `2P` with `(2j-3)P` for `j = 1 ... n-1` ... Equality requires `2j ≡ 5 mod q`, and the
opposite case requires `2j ≡ 1 mod q`." Its table lists equality j = 6, 11, 33 and opposite j = 4, 9, 31, and its
reusable-parts section repeats them as the smallest indices. Its own "Compared multiples" column (1P; 1P, 3P, 5P;
1P ... 13P) is the (2j-1)P sequence, not (2j-3)P.

### What the source does

`p521/src/ecmult_impl.h` (blob `013586ad`):

    /* Build odd multiples [1*P, 3*P, ..., (2*n - 1)*P] in Co-Z form ... */             /* L333 */
    p521_coz_dblu_ge(&d_xy, &xy_out[0], &z_acc, p);       /* d_xy = 2P, xy_out[0] = P */  /* L343 */
    for (j = 1; j < n; j++) {                                                            /* L347 */
        if (!p521_coz_zaddu(&xy_out[j], &d_xy, &h_chain[j], &d_xy, &xy_out[j - 1])) {   /* L348 */

`p521_coz_zaddu` (L298-331) takes p1 = d_xy = 2P and p2 = xy_out[j-1] = (2j-1)P, and returns 0 when
`p2.x - p1.x` normalizes to zero (L307-310).

| order q | WINDOW_A (L18-25) | table size | max j | equal: first j | opposite: first j | record |
|---|---|---|---|---|---|---|
| 7 | 3 | 2 | 1 | 5 | 3 | 6, 4 |
| 17 | 4 | 4 | 3 | 10 | 8 | 11, 9 |
| 61 | 5 | 8 | 7 | 32 | 30 | 33, 31 |

The record also cites `precomputed_ecmult.h:24` for the window sizes. That line concerns the generator table. The
exhaustive `WINDOW_A` values are set in `ecmult_impl.h` L18-25, with the same numbers.

### The task question

The task asks whether `p521_coz_zaddu` rejects both p1 = p2 and p1 = -p2 through h = 0. It does. Both cases have equal
x-coordinates, so `h = p2.x - p1.x` normalizes to zero and the function returns 0 at L307-310. That happens before
any value derived from h is used. Co-Z addition has no division, so no inverse of zero is formed. The caller
`p521_coz_odd_multiples_build` propagates the 0, and `p521_ecmult` checks it (L407, L418).

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the off-by-one while auditing merged
records. I re-read the builder and ZADDU in the pinned blob and computed the first collision indices with a
`python3 -I` script. No upstream or contributor code was run.
