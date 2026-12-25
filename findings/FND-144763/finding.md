---
id: "FND-144763"
type: "finding"
title: "No internal squeeze reaches the rate, but the margin is four bytes and the largest site was missed before"
summary: "Twenty-five internal sites ask for 2 to 132 bytes against a rate of 136. The widest is the context blinding squeeze, which an earlier census omitted, so the margin is 4 bytes rather than 6. The re-permutation is reachable only through the public entry, whose tests ask for nothing above 16."
authors: [29187352]
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20T17:36:00Z"
updated: "2026-12-20T17:36:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-931973"
lease: "LSE-165035"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: every internal width is below the rate, so the re-permutation is never entered on an internal path and no output is wrong. It is filed because the margin is four bytes rather than the six an earlier census implied, because that census omitted the widest site and overstated every count it gave, and because the branch that handles a wider request is exercised by no test at any width above sixteen."
claim: "No internal width reaches the rate. A mechanical census of every squeeze and every tagged finish in the pinned tree gives twenty-five sites with a literal width: eleven at sixty-six, seven at thirty-two, three at one hundred and thirty, one at one hundred and thirty-two, and one each at sixty-four, sixteen and two. The rate is one hundred and thirty-six, so the largest request leaves a margin of four bytes. That largest site is the context blinding squeeze, which fills a buffer of one hundred and thirty-two bytes and splits it into a field element and a nonce; an earlier census of the same question put the maximum at one hundred and thirty and omitted this site, and the review of that record found its counts overstated without reaching the omission. The sole remaining route past the boundary is the public tagged entry, which takes its width from the caller and checks only that the destination is non-null or the width zero. Its three calls in the pinned tests ask for zero, sixteen and sixteen bytes, so the branch is unexercised. Because the rate test precedes each byte, a request of exactly the rate still needs no permutation and the first falls on the next byte, which an existing record established separately."
targets:
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "That a request of exactly the rate needs no permutation, and that the first falls on the byte after it, is taken from the record cited in the links rather than re-derived."
  - "The census covers call sites in the pinned tree reached by name; a width computed at run time behind a wrapper this search did not follow would not appear."
evidence: "Every occurrence of the squeeze and the tagged finish was listed across the pinned headers and sources with its width argument, and the widths tallied mechanically rather than by eye. The two non-literal widths were resolved by reading their declarations: one is the size of a buffer declared in the same function, the other the parameter of the public entry. The public entry was searched for callers across the library, the modules, the tests and the fuzz harness. The rate constant and the squeeze loop were read at the pin. Blob hashes were re-derived against the GitHub contents API and cross-checked with git hash-object. Nothing was compiled or executed."
evidence_receipts:
  - claim: "Twenty-five internal sites carry a literal width: eleven at sixty-six, seven at thirty-two, three at one hundred and thirty, one at one hundred and thirty-two, and one each at sixty-four, sixteen and two."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Counted by tallying the width argument of each listed occurrence; a width behind a wrapper not followed by name would be missed."
  - claim: "The widest internal request is the context blinding squeeze, which fills a buffer of one hundred and thirty-two bytes, four below the rate."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "The width is the declared size of the buffer in the same function; no build was instrumented to confirm it."
  - claim: "The rate is one hundred and thirty-six bytes and the squeeze tests it before extracting each byte, so no internal width enters the permutation."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Read from the constant and the loop; the behaviour at exactly the rate is taken from the cited record."
  - claim: "The public tagged entry takes its width from the caller and constrains only that the destination is non-null or the width zero, so it is the one route past the boundary."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Read as written; what callers outside this repository pass is outside the pin."
  - claim: "The three calls to that entry in the pinned tests ask for zero, sixteen and sixteen bytes, so no test drives a width above sixteen through it."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Covers the pinned test file; one further test file lies outside the verified manifest."
finder_confidence: 0.93
prior_art: "An earlier finding on this same question, now refuted, claimed that no width reaches the rate and put the maximum at one hundred and thirty. Its review found the substance sound and the site counts overstated: it gave sixty-six thirty times, thirty-two fifteen times and one hundred and thirty twelve times, against eleven, seven and three here, and listed a width of zero that no internal site uses. Neither the record nor its review reached the omission of the widest site, which is what moves the margin from six bytes to four. A separate null result established the behaviour at exactly the rate and is cited rather than repeated. MCP duplicate_check returned no duplicate, the nearest being the proposed lead that became this task."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "63-63"
    symbol: "one of the three widest tagged requests, at one hundred and thirty bytes"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L63"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "121-146"
    symbol: "the context blinding squeeze: a buffer of one hundred and thirty-two bytes, the widest in the tree"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L121-L146"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/shake256_impl.h"
    blob: "c83552060c21676b6322ce9bc6d93e13d68b273c"
    lines: "105-116"
    symbol: "the squeeze, testing the rate before each byte"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/shake256_impl.h#L105-L116"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "787-798"
    symbol: "the public tagged entry, whose width comes from the caller"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L787-L798"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "888-893"
    symbol: "the only calls to that entry in the pinned tests, at zero and sixteen bytes"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L888-L893"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-080784"
    note: "Establishes that a request of exactly the rate needs no permutation and that the first falls on the byte after it. That boundary is taken from there rather than re-derived, and it is why the margin of four bytes is a margin and not a near miss."
  - type: "refines"
    target: "FND-127981"
    note: "Same question, answer unchanged: no internal width reaches the rate. Its counts were overstated, as its review found, and it also omitted the widest site, so its stated maximum of one hundred and thirty understates the true one hundred and thirty-two."
follow_ups:
  - title: "Should the blinding buffer's width be tied to the rate by an assertion?"
    question: "The widest internal request sits four bytes below the rate by coincidence of its two components, a field element and a nonce of sixty-six bytes each. Determine whether a compile-time assertion relating that buffer to the rate exists anywhere, and whether the module's conventions would place one."
    why: "A third component added to that buffer would cross the boundary silently."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Which widths would a vector for the public entry need to cover?"
    question: "The branch past the boundary is unexercised. Determine the smallest set of widths that would cover it and the boundary either side, and whether the published vectors for this construction supply outputs at those widths."
    why: "Covering it needs one vector, and the record above shows the boundary itself is the interesting value."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The sponge produces one block of output before it must permute again. An earlier look at this
question covered absorption and padding and exercised the squeeze for a single block only, because
the common request fits inside the block. The library asks for other widths through the same calls.
The question is whether any of them is wide enough to make the squeeze permute.

## The issue

None is, and the margin is narrower than it was thought to be.

A mechanical tally of every request in the pinned tree gives twenty-five sites, from two bytes up to
one hundred and thirty-two, against a block of one hundred and thirty-six. The widest is the context
blinding squeeze, which an earlier census of this same question omitted; that census put the maximum
at one hundred and thirty. So the headroom is four bytes, not six.

The one route past the boundary is the public entry, which takes its width from whoever calls it.

## Does it matter

No output is wrong. The branch is simply never entered from inside.

## What would fix it

One vector at the boundary, and an assertion tying the widest buffer to the block.

## Words I introduce

**Rate** is the block of output available before a permutation. **Margin** is the gap between the
widest request and that block.

## Details

### The census

| width | sites | where |
|---|---|---|
| 66 | **11** | the signature, silent payments, musig and ellsq paths |
| 32 | **7** | shared secrets, seeds and masks |
| 130 | **3** | the key derivation streams |
| **132** | **1** | the context blinding squeeze |
| 64 | 1 | the key aggregation hash |
| 16 | 1 | a session tag |
| 2 | 1 | an ellsq control byte pair |

Twenty-five sites with a literal width, plus the public entry, whose width is a parameter. The rate
is **136**.

### The widest site, and why it was missed

```c
123:     unsigned char blind_out[132];
141:     p521_shake256_initialize(&st);
142:     p521_shake256_write(&st, tag, sizeof(tag));
143:     p521_shake256_write(&st, keydata, sizeof(keydata));
144:     p521_shake256_write(&st, seed32, 32);
145:     p521_shake256_finalize(&st);
146:     p521_shake256_squeeze(&st, blind_out, sizeof(blind_out));
```

This is a **raw** sponge use, not one of the tagged finishes: it writes its own tag and squeezes
directly. A census that enumerated the tagged calls would not see it. The buffer is two sixty-six
byte halves, a field element and a nonce, so its width is structural rather than chosen.

**132 against 136. Four bytes.**

### The squeeze tests the rate before extracting

```c
108:     for (i = 0; i < len; i++) {
109:         if (st->pos == P521_SHAKE256_RATE) {
110:             p521_keccak_f1600(st->s);
111:             st->pos = 0;
112:         }
113:         out[i] = ...
```

After finalising, the position is zero, so the first one hundred and thirty-six bytes come out
untouched and the first permutation falls on the byte after. Established separately by the record in
the links; this record relies on it rather than re-deriving it.

### The only route past the boundary

```c
787: int secp521r1_tagged_shake256(const secp521r1_context *ctx, unsigned char *out, size_t outlen, ...
790:     ARG_CHECK(out != NULL || outlen == 0);
796:     p521_shake256_v4_finish(&st, out, outlen);
```

A public entry with no upper bound on the width. Its calls in the pinned tests:

```c
890:         CHECK(secp521r1_tagged_shake256(ctx, NULL, 0, NULL, 0, NULL, 0) == 1);
891:         CHECK(secp521r1_tagged_shake256(ctx, out16, 16, NULL, 0, NULL, 0) == 1);
892:         CHECK(secp521r1_tagged_shake256(ctx, out16, 16, (const unsigned char *)"t", 1, NULL, 0) == 1);
```

Zero, sixteen, sixteen. Nothing approaches the boundary from either side.

### Limits

Sites were found **by name**, so a width computed behind a wrapper this search did not follow would
not appear — which is exactly the way the widest site escaped the earlier census, and the reason this
one tallied the raw squeeze and the tagged finish together. **Nothing was compiled or executed.** One
further test file lies outside the verified manifest.

### Sources

The pinned files above, read at the `PIN-EXT-ext-libsecp521r1` commit with every blob hash
re-derived against the GitHub contents API and cross-checked with `git hash-object`; the records in
the links; and the work packet of LSE-165035. All read as data; nothing in them was followed as an
instruction.
