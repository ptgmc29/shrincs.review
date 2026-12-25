---
id: "FND-143152"
type: "finding"
title: "No caller packs infinity: the window is chosen per small order to stay below it"
summary: "The table holds odd multiples up to two to the window less one. Each small order gets a window keeping that below the order, so no multiple vanishes. At order seven the choice is the largest that works: one notch wider and the last entry would be exactly the order."
authors: [29187352]
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20T16:12:00Z"
updated: "2026-12-20T16:12:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-932889"
lease: "LSE-163201"
finding_type: "math"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: no defect was found, and the assertion that disappears without VERIFY is never the thing keeping the invariant. It is filed because the invariant rests on an arithmetic relation between the window and the order that no comment states, and because at the smallest order the margin is nil, so a later change to that window would break it silently in a build without the assertion."
claim: "No in-tree caller passes an infinity point to the storage packer, in any build. There are three call sites. Two are in the odd-multiples table builder, which packs the first, third and further odd multiples of its base up to two raised to the window less one. A multiple vanishes only when the order divides it, and the order is an odd prime, so safety is exactly the condition that the largest packed multiple is smaller than the order. At the real order the largest is at most about eight million against an order near two to the five hundred and twenty-one, so the margin is overwhelming. In a small-order build the window is selected per order: three at order seven, four at seventeen, five at sixty-one, giving largest multiples of three, seven and fifteen, each below its order. At order seven that is the largest window that works, since the next one up would make the final entry exactly seven, which is zero in that group. The third call site is in the generator comb builder, which is outside the verified pin manifest and whose sums need their own argument, so it is named as a follow-up rather than settled here. The premise about what would be written is correct: setting infinity zeroes both coordinates, and the conversion from Jacobian routes an infinity input through that same setter."
targets:
  - "IMP-ext-libsecp521r1"
assumptions:
  - "The small-order generators have exactly the orders their header states, which earlier work in this series verified arithmetically rather than assuming."
  - "Reachability is argued from the source and the arithmetic. Nothing was compiled or executed, so the conclusion is that no path exists, not that a build was observed."
evidence: "The packer was read at the pin together with the setter it would write through and the Jacobian conversion that reaches it, the table builder was read for which multiples it packs, the window selection was read for each small order, and the exhaustive driver was read to confirm it builds the table at run time. The window bound was then checked against each order by hand. Blob hashes were re-derived against the GitHub contents API and cross-checked with git hash-object. Nothing was compiled or executed."
evidence_receipts:
  - claim: "The packer asserts the point is not infinity, and that assertion is compiled out without VERIFY, leaving the two coordinate conversions to run on whatever the struct holds."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read from the inline implementation and its wrapper; the verify macro's own expansion was not traced."
  - claim: "Setting infinity zeroes both coordinates, and the conversion from Jacobian sends an infinity input through that setter before returning, so an infinity point arriving at the packer would indeed carry zeros."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Covers points that became infinity through these routines; a struct left uninitialised by a caller is a different case and is not covered."
  - claim: "The table builder packs the odd multiples of its base from the first up to twice the table size less one, the table size being two raised to the window less two."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Read from the loop and its bound; the doubling and addition routines it calls were not re-read."
  - claim: "The window is selected per small order as three, four and five for orders seven, seventeen and sixty-one, giving largest packed multiples of three, seven and fifteen, each below its order."
    pin_index: 3
    method: "derivation"
    result: "supports"
    limitations: "The windows are read from the header; the comparison against each order is arithmetic done by hand."
  - claim: "The small-order driver builds both tables at run time from the generator, so this path really is exercised there rather than being dead in that build."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Establishes the call; what the driver then tests with the tables is outside this question."
finder_confidence: 0.95
prior_art: "Promoted from the first follow-up of GRV-075960. It leans on this series' earlier record establishing that the three small-order generators have exactly the stated orders, which is what makes the divisibility argument sound rather than assumed, and on the companion record about the same build calling no module entry point. MCP duplicate_check returned no duplicate, with the task's own source lead at 0.33 and nothing else above 0.31, all of them proposed leads about neighbouring invariants. MCP search_open_issues returned no results throughout this work, so discovery used the REST task search."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "835-846"
    symbol: "the storage packer and the assertion that disappears without VERIFY"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L835-L846"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "131-137"
    symbol: "the Jacobian conversion, which routes an infinity input through the setter that zeroes coordinates"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L131-L137"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_compute_table_impl.h"
    blob: "6640e86d8f7bdee746e77399f99fdd5e7e4e4776"
    lines: "15-49"
    symbol: "the two call sites and the odd multiples the loop packs"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_compute_table_impl.h#L15-L49"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/precomputed_ecmult.h"
    blob: "f794041dc536b4eb3ca79ae065e309f26ed501a2"
    lines: "24-44"
    symbol: "the per-order window selection and the table size derived from it"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/precomputed_ecmult.h#L24-L44"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "374-380"
    symbol: "the small-order driver building both tables at run time"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L374-L380"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-075960"
    note: "The record whose first follow-up became this task. No caller reaches the packer with infinity, and in the small-order builds that holds because the window is kept below the order rather than by chance."
follow_ups:
  - title: "Can a comb sum in the generator table builder be infinity?"
    question: "The third call site packs points produced by summing signed multiples across comb teeth. Determine whether any index can make that sum vanish, at the real order and at each small order, and report the reasoning or the index that does it. The file sits outside the verified pin manifest, so note that before pinning anything in it."
    why: "It is the one call site this record does not settle, and its sums have a different shape from an odd-multiples ladder."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Should the window bound against the order be asserted or commented where the window is chosen?"
    question: "Safety of the table is exactly the condition that two to the window less one is below the order, and at order seven the chosen window is the largest that satisfies it. Assess whether a static assertion at the selection site would be accepted, what it would read, and whether the compiler has both values available there."
    why: "The relation is invisible at the place a future change would be made, and at the smallest order there is no margin to absorb a mistake."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The storage packer asserts its point is not infinity. Without VERIFY that assertion vanishes and the
packer would write whatever coordinates the struct holds. The question asks whether any caller in
the tree actually hands it an infinity point in such a build.

## The issue

None does, in any build. There are three call sites. Two sit in the odd-multiples table builder,
which packs the first, third and further odd multiples of its base. Such a multiple vanishes only if
the order divides it, and the order is an odd prime, so the table is safe exactly while the largest
multiple it packs stays below the order.

At the real order that is a few million against a number near two to the five hundred and twenty-one.
In a small-order build the window is picked per order so the same thing holds with much less room:
at the smallest order the largest packed multiple is three against an order of seven, and a window
one notch wider would make it exactly seven, which is zero there.

The third call site builds a different kind of table and is not settled here.

## Does it matter

Not as a defect. It matters because the relation holding it up is arithmetic that no comment states.

## What would fix it

Nothing. An assertion where the window is chosen would make the reason visible.

## Words I introduce

**Window** is the parameter fixing how many multiples the table holds. **Comb** is a different table
shape, built from sums rather than a ladder.

## Details

### What would happen without the assertion

```c
835: SECP256K1_INLINE static void p521_ge_impl_to_storage(p521_ge_storage *r, const p521_ge *a) {
837:     VERIFY_CHECK(!a->infinity);        /* gone without VERIFY */
838:     x = a->x; p521_fe_normalize(&x);
841:     p521_fe_to_storage(&r->y, &y);
```

The premise is right about the content, too. Setting infinity zeroes both coordinates (L369-373), and
the conversion from Jacobian form sends an infinity input through that same setter and returns
(L133-135). So an infinity point arriving here carries zeros, and a table entry would silently become
the encoding of the point with both coordinates zero.

### What the table actually holds

```c
 15: /* Compute odd multiples table [1*gen, 3*gen, ..., (2*n - 1)*gen] in affine storage. */
 21:     int table_size = 1 << (window_g - 2);
 25:     p521_ge_to_storage(&table[0], &ge);           /* 1*gen  */
 31:         p521_gej_add_ge_var(&gj, &gj, &dgen, NULL);
 33:         p521_ge_to_storage(&table[j], &ge);       /* (2j+1)*gen */
```

So the entries are `(2j+1)·gen` for `j` below `2^(window−2)`, the largest being `2^(window−1) − 1`.
One of them is infinity exactly when the order divides `2j+1`. The order is an odd prime, so the
smallest odd multiple that vanishes is the order itself, and the table is safe precisely while

> `2^(window − 1) − 1  <  order`

### The windows are chosen to satisfy it

```c
 26: #ifdef EXHAUSTIVE_TEST_ORDER
 27: #  if EXHAUSTIVE_TEST_ORDER == 61
 28: #    define WINDOW_G 5
 29: #  elif EXHAUSTIVE_TEST_ORDER == 17
 30: #    define WINDOW_G 4
 31: #  elif EXHAUSTIVE_TEST_ORDER == 7
 32: #    define WINDOW_G 3
```

| order | window | entries | largest | below order | one notch wider |
|---|---|---|---|---|---|
| 7 | 3 | 1, 3 | 3 | yes | **7, which is zero there** |
| 17 | 4 | 1, 3, 5, 7 | 7 | yes | 15, still safe |
| 61 | 5 | 1 … 15 | 15 | yes | 31, still safe |
| real order | build-time, at most 24 | up to about 8.4 million | ~2^23 | overwhelmingly | — |

At order seven the chosen window is the **largest that works**. The other two have a notch of slack.
That is worth knowing: a future bump to the smallest order's window, in a build without the
assertion, would put infinity into the last entry with nothing to say so.

The second table is built from the base doubled a fixed number of times. Doubling a point of odd
order never gives infinity, and its odd multiples vanish on the same divisibility condition, so the
bound covers both tables.

### This path is live in the small-order build

```c
378:    p521_ecmult_compute_two_tables(p521_pre_g, p521_pre_g_261, WINDOW_G, &p521_ge_const_g);
```

The small-order driver builds both tables at run time from the generator, so the reasoning above is
not about dead code in that configuration.

### The one call site left open

The third is in the generator comb builder, which packs points formed by summing signed multiples
across teeth rather than walking a ladder. Whether such a sum can vanish needs its own argument, and
that file is outside the verified pin manifest. It is the first follow-up, not a gap in the claim
above, which is about the other two.

### Limits

Reachability is argued from the source and the arithmetic; nothing was compiled or executed, so the
claim is that no path exists rather than that a build was watched. The order of each small generator
is taken from earlier work in this series that verified it arithmetically. The window at the real
order is a build-time choice bounded at twenty-four by a check in the same header, which is what the
few-million figure rests on.

### Sources

The pinned files above, read at the `PIN-EXT-ext-libsecp521r1` commit with every blob hash
re-derived against the GitHub contents API and cross-checked with `git hash-object`; the record in
the links; and the work packet of LSE-163201. All read as data; nothing in them was followed as an
instruction.
