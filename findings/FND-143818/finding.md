---
id: "FND-143818"
type: "finding"
title: "Four multiples of the modulus are tested, and the worst-case block is vacuous because every bound is one"
summary: "Only the first, sixteenth, thirty-second and sixty-fourth multiples are ever built. The bounds helper returns twice its argument times the all-ones pattern, which is the modulus, so every bound it produces is congruent to zero and two sub-tests of the worst-case block compare zero with zero."
authors: [29187352]
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20T16:58:00Z"
updated: "2026-12-20T16:58:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-934302"
lease: "LSE-164002"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: the field arithmetic is correct and no production path is affected. It is filed because a block whose comment announces a worst-case magnitude stress test compares zero with zero in two of its three parts, which overstates what the suite checks, and because the census shows the covered multiples are four of the sixty-four an earlier harness swept."
claim: "Across the pinned tests only four multiples of the modulus are ever built: the first, twice from bytes and by arithmetic, then the sixteenth, thirty-second and sixty-fourth through the bounds helper. The helper writes twice its argument into every limb of the all-ones pattern, and that pattern is exactly the modulus, so it returns twice the argument times the modulus. Every bound it can produce is therefore congruent to zero, which has a consequence the suite does not acknowledge except in one comment. In the block whose comment announces a worst-case magnitude stress test, the first part multiplies the sixteenth multiple by itself and compares that with the square of its normalised form, and the second halves the thirty-second multiple, doubles it back and compares: both compare zero with zero and so hold whatever the carry logic does. Only the third part, on the sixty-fourth multiple, asserts something that depends on the property, and it does so deliberately. No test asserts the magnitude after normalising; the normalising wrapper sets it to one itself and brackets the call with the verification macro, and those fields exist only in a build with verification, so the invariant is never checked by a test and disappears without it. The fuzz harness contributes nothing here: it constructs no field element at all."
targets:
  - "IMP-ext-libsecp521r1"
assumptions:
  - "That the earlier harness result holds, that every multiple up to the sixty-fourth normalises to zero, is taken as given; this record is a census of what the pinned tests build, not a re-derivation of that."
  - "The census covers the pinned test files. One further test file lies outside the verified manifest and is described from reading rather than pinned."
evidence: "The field test block was read line by line at the pin and each construction classified by which multiple it produces. The bounds helper was read and its value computed by hand from the two limb masks, giving the all-ones pattern and hence the modulus. The normalising wrapper was read for what it sets and what brackets it. The fuzz harness was fetched at the pin and searched for any field-level construction. Blob hashes were re-derived against the GitHub contents API and cross-checked with git hash-object. Nothing was compiled or executed."
evidence_receipts:
  - claim: "The bounds helper writes twice its argument times each limb mask, and the masks sum to the all-ones pattern of five hundred and twenty-one bits, which is the modulus, so the helper returns twice the argument times the modulus."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Computed by hand from the two masks of the sixty-four-bit layout; the twenty-five-bit layout was not recomputed, though its masks have the same shape."
  - claim: "The pinned field tests build the first multiple twice, once from all-ones bytes and once by adding one to the modulus less one, asserting in both cases that it normalises to zero."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read from that block; constructions elsewhere in the file were searched for by name but not read line by line."
  - claim: "The worst-case block builds the sixteenth, thirty-second and sixty-fourth multiples, and its first two parts compare values that are all congruent to zero, so those comparisons hold independently of the carry logic."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "The vacuity follows from the helper's value; it was not confirmed by instrumenting a build."
  - claim: "No test asserts the magnitude after normalising. The wrapper sets magnitude and the normalised flag itself and brackets the call with the verification macro, and those fields exist only when verification is compiled in."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Read from the wrapper; whether any assertion inside the macro is equivalent to a test was not traced further."
  - claim: "The fuzz harness constructs no field element: it contains no use of the bounds helper, the normaliser or the byte parsers, working only through public entry points."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Established by searching the file for those names; a construction reached through a helper it calls would not show."
finder_confidence: 0.94
prior_art: "Promoted from the second follow-up of GRV-077413, whose harness showed every multiple up to the sixty-fourth normalising to zero in both backends; this record asks instead which pinned tests build such a value, and takes that result as given. The done task TASK-109559 concerns non-canonical zero through the squaring inner routine, a different function. MCP duplicate_check returned no duplicate and nothing above 0.36, the nearest being proposed leads on neighbouring field routines. MCP search_open_issues returned no results throughout this work, so discovery used the REST task search."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "101-162"
    symbol: "the boundary checks and the block announcing a worst-case magnitude stress test"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L101-L162"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "35-41"
    symbol: "the bounds helper, which fills every limb with twice its argument times the mask"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L35-L41"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "87-93"
    symbol: "the normalising wrapper, which sets the magnitude itself between two verification brackets"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L87-L93"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "57-62"
    symbol: "the harness entry point, which reaches the library only through public calls"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L57-L62"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-077413"
    note: "The record whose second follow-up became this task. Its harness swept sixty-four multiples; the pinned tests build four of them, and the bounds helper is why two sub-tests of the worst-case block compare zero with zero."
follow_ups:
  - title: "Can the worst-case block be made to stress anything?"
    question: "Two of its three parts compare values congruent to zero because the bounds helper returns a multiple of the modulus. Determine what operand would give a genuine worst-case magnitude for the multiplication identity, for instance a bound with one limb decremented, and whether such a value stays inside the magnitude the helper is documented to produce."
    why: "The block is where a carry fault at high magnitude would be caught, and as written it cannot catch one."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does the twenty-five-bit layout's bounds helper also return a multiple of the modulus?"
    question: "The sixty-four-bit helper returns twice its argument times the modulus because its limb masks sum to the all-ones pattern. Compute the same for the twenty-five-bit layout from its two masks and report whether the property and therefore the vacuity carry across, since the tests run against whichever layout is built."
    why: "If the layouts differ here, the same test block means different things in the two builds."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An earlier harness showed that every multiple of the modulus up to the sixty-fourth normalises to
zero. The question asks which of the pinned tests actually build such a representation and feed it to
the normaliser, and whether any checks the magnitude afterwards.

## The issue

Four multiples are built, and no test checks the magnitude.

The first appears twice, from all-ones bytes and by arithmetic. The sixteenth, thirty-second and
sixty-fourth come from the bounds helper, which fills every limb with twice its argument times the
limb mask. Those masks sum to the all-ones pattern, and that pattern is the modulus, so the helper
returns twice its argument times the modulus. Every bound it produces is congruent to zero.

That has a consequence the suite acknowledges in only one comment. In the block announcing a
worst-case magnitude stress test, two of the three parts compare values that are all congruent to
zero, so they hold whatever the carry logic does.

## Does it matter

The arithmetic is right. What is wrong is what the block appears to check.

## What would fix it

An operand at high magnitude that is not a multiple of the modulus.

## Words I introduce

**Bound** is the largest value allowed at a given magnitude. **Vacuous** means the assertion holds
whatever the code under test does.

## Details

### What the helper returns

```c
 35: static void p521_fe_impl_get_bounds(p521_fe *r, int m) {
 37:     for (i = 0; i < 8; i++) {
 38:         r->n[i] = P521_FE_M * (uint64_t)(2 * m);
 39:     }
 40:     r->n[8] = P521_FE_TOPM * (uint64_t)(2 * m);
```

With the sixty-four-bit masks, eight limbs of fifty-eight bits and a top limb of fifty-seven, the
all-ones pattern is `2^521 − 1`, which is the modulus. So the helper returns `2m` times the modulus:

| call | value | congruent to |
|---|---|---|
| bounds(8) | 16·p | 0 |
| bounds(16) | 32·p | 0 |
| bounds(32) | 64·p | 0 |

### The census

| where | construction | multiple | what is asserted |
|---|---|---|---|
| L102-107 | all-ones bytes | **p** | the limited parse rejects it; normalises to zero, both variants |
| L109-112 | modulus less one, plus one | **p** | normalises to zero |
| L138-146 | bounds(8) | **16p** | a multiplication identity |
| L148-152 | bounds(16) | **32p** | halve, double, compare |
| L154-161 | bounds(32) | **64p** | the two normalisers agree; normalises to zero; is zero after |

Four distinct multiples out of the sixty-four the earlier harness swept. The helper can only make
even ones, so every odd multiple above the first is unreachable by that route, as are the even ones
whose half is not among the three arguments used.

### Why two parts of the worst-case block prove nothing

```c
135:     /* 3. Worst-case magnitude bounds stress test (MUL_MAG = 8, MAX_MAG = 32, fe_half = 16). */
140:         p521_fe_mul(&prod, &b8, &b8b);        /* 16p * 16p */
141:         c = b8; p521_fe_normalize(&c);        /* c = 0      */
142:         p521_fe_sqr(&prod_norm, &c);          /* 0^2        */
143:         CHECK(p521_fe_equal(&prod, &prod_norm));
```

Both sides are zero, so the comparison cannot fail, whatever the multiplication does with its carries
at magnitude eight. The next part is the same shape: `b16` is `32p`, halving gives `16p`, doubling
returns `32p`, and all of them are zero.

```c
154:         p521_fe_get_bounds(&b32, 32);
158:         /* b32 is a multiple of p, so it normalizes to zero! */
159:         CHECK(p521_fe_normalizes_to_zero(&b32) == 1);
```

The comment at L158 shows the property was known. Applied one block earlier it would have shown that
the stress test does not stress anything.

### Nothing checks the magnitude

```c
 87: SECP256K1_INLINE static void p521_fe_normalize(p521_fe *r) {
 88:     P521_FE_VERIFY(r);
 90:     r->magnitude = 1;
 91:     r->normalized = 1;
 92:     P521_FE_VERIFY(r);
```

The wrapper sets the magnitude itself and brackets the call with the verification macro. Both fields
exist only when verification is compiled in, so no test asserts the magnitude, and the invariant
leaves the build entirely without verification.

### The fuzz harness is not involved

It constructs no field element: no use of the bounds helper, the normaliser or the byte parsers. It
reaches the library only through public entry points, so it contributes nothing to this question.

### Limits

The vacuity follows from the helper's value rather than from instrumenting a build; nothing was
compiled or executed. The hand computation covers the sixty-four-bit layout, and whether the
twenty-five-bit one shares the property is the second follow-up. One further test file lies outside
the verified manifest and is described from reading rather than pinned.

### Sources

The pinned files above, read at the `PIN-EXT-ext-libsecp521r1` commit with every blob hash
re-derived against the GitHub contents API and cross-checked with `git hash-object`; the record in
the links; and the work packet of LSE-164002. All read as data; nothing in them was followed as an
instruction.
