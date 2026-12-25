---
id: "FND-142644"
type: "finding"
title: "The framing is injective, and the unprefixed output length is harmless because it is fixed width"
summary: "The absorbed prefix parses left to right with no ambiguity: two constant frames, a fixed-width tag length, the tag, then eight bytes of output length. A prefix is only needed for a variable-width field. Every caller in the pinned tree declares what it squeezes, but nothing enforces it."
authors: [29187352]
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20T15:35:00Z"
updated: "2026-12-20T15:35:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-933706"
lease: "LSE-162611"
finding_type: "math"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: the encoding has the property the question asks about, and no defect was found. The record is filed because the asymmetry that prompted the question is real and invites the same doubt again, and because the census turned up the one thing the interface does not guarantee, which is worth having written down."
claim: "The absorbed byte string is injective in the tag and the requested output length, and in the message too. It parses from the left with no ambiguity: thirty-four bytes of constant frames, then eight bytes giving the tag length, then the tag at that length, then eight bytes giving the output length, then the message. Every field is either constant or self-delimiting, so the triple is recovered from the bytes uniquely. The absence of a length prefix on the output length does not threaten this, because a prefix is only needed for a field whose width varies, and that field is always exactly eight bytes at a position already fixed by the tag length. Framing therefore occupies fifty bytes plus the tag, which matches an earlier independent measurement of fifty-eight for an eight-byte tag. A census of every call site in the pinned tree found the declared length equal to the length actually squeezed at each one, and the generic entry point passes a single variable to both halves so it cannot disagree with itself. That equality is a convention the callers keep, not a thing the two-call interface enforces."
targets:
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Injectivity is a property of the absorbed byte string, not of the sponge output. Two distinct absorbed strings can in principle still collide under the permutation; that is the hash assumption and is not examined here."
  - "The census covers call sites in the pinned paths. One module outside the manifest is described from reading but is not pinned, and the follow-up names it."
evidence: "The framing writer and the initialiser were read at the pin, the field layout derived from them, and the resulting width checked against a measurement taken independently in earlier work on the same sponge. Every call site of the initialiser and the finisher in the pinned tree was enumerated and the two lengths compared pairwise. Blob hashes were re-derived against the GitHub contents API and cross-checked with git hash-object. Nothing was compiled or executed."
evidence_receipts:
  - claim: "The framing writer emits an eight-byte big-endian length and then the bytes, and the initialiser calls it for a ten-byte suite label, an eight-byte hash label and the caller tag, then writes the output length as eight bytes with no length before it."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read from the two functions; the permutation they drive was not re-read here."
  - claim: "The layout is therefore constant bytes, a fixed-width tag length, the tag, a fixed-width output length, then the message, which parses from the left with no ambiguity and so is injective in all three."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "A derivation from the layout, not a search for collisions; it assumes only that the two label frames are the compile-time constants shown."
  - claim: "Framing occupies fifty bytes plus the tag length, which for an eight-byte tag gives fifty-eight, matching a measurement taken independently in earlier work on this sponge."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "The earlier figure was measured for one tag width; the agreement is a check on the layout, not a second proof of it."
  - claim: "Across every call site in the pinned tree the declared output length equals the length squeezed, at thirty-two, sixty-four, sixty-six, one hundred and thirty and sixteen bytes."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Enumerated by name across the pinned paths; a call reached through a pointer or a macro would not appear."
  - claim: "The generic entry point passes one length variable to both the initialiser and the finisher, so that path cannot declare one length and squeeze another."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Holds for that entry point; the direct two-call form used elsewhere has no such coupling."
finder_confidence: 0.96
prior_art: "Promoted from the second follow-up of GRV-080882. It continues the earlier record in this series on the same sponge, which established that the output length is absorbed at all and that outputs at different lengths are therefore not prefixes of one another; that record measured the framing width independently, and this one derives it. GRV-090192 is a null result about the output length carry in the specification rather than the implementation's framing. MCP duplicate_check returned the task's own source lead at 1.00 and nothing else above 0.47. MCP search_open_issues returned no results throughout this work, so discovery used the REST task search."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/shake256_impl.h"
    blob: "c83552060c21676b6322ce9bc6d93e13d68b273c"
    lines: "122-145"
    symbol: "the framing writer, the initialiser that lays out the fields, and the finisher"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/shake256_impl.h#L122-L145"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "790-800"
    symbol: "the generic entry point, which passes one length variable to both halves"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L790-L800"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "29-63"
    symbol: "two call sites declaring thirty-two and one hundred and thirty bytes and squeezing the same"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L29-L63"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "57-100"
    symbol: "two more call sites, including the eight-byte tag whose framing width is fifty-eight"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L57-L100"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "19-55"
    symbol: "the nonce and auxiliary call sites, both sixty-six bytes declared and squeezed"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L19-L55"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-080882"
    note: "The record whose second follow-up became this task. The framing is injective, and the field that has no length prefix does not need one because its width never varies."
follow_ups:
  - title: "What does a declared output length of zero mean, and is the convention written down?"
    question: "One module outside the pinned manifest initialises with a declared length of zero and never calls the finisher, handing the finalised sponge to a consumer that draws from it as a stream. Determine whether zero is the agreed marker for an unbounded consumer, whether any caller could instead want a genuine zero-byte output, and whether the two readings can be told apart from the absorbed bytes alone."
    why: "Zero is currently doing duty as both a length and a flag, and the two meanings absorb identically."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Could the two-call interface bind the output length instead of trusting the caller?"
    question: "The declared length and the squeezed length agree at every call site by convention only. Assess whether the finisher could check the length it is given against the one the initialiser absorbed, what it would cost to keep that value in the state, and whether any current caller would be prevented from doing something it legitimately needs to do."
    why: "A silent mismatch would quietly undo the output-length binding that the earlier record in this series relies on."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Three labels are absorbed, each behind an eight-byte big-endian length. The requested output length
is then absorbed as eight bytes with no length in front of it. The question asks whether that
asymmetry lets two different pairs of tag and output length produce the same absorbed bytes.

## The issue

It does not. The absorbed prefix parses from the left with nothing ambiguous about it: constant
bytes, then a fixed-width tag length, then the tag at exactly that length, then eight bytes of output
length, then the message. Each field is constant or self-delimiting, so the bytes give back the tag,
the length and the message uniquely.

A length prefix earns its place only in front of a field whose width varies. The output length is
always eight bytes, sitting at a position the tag length has already fixed. Prefixing it would add
eight bytes that no reader needs.

Every caller in the pinned tree declares the length it goes on to squeeze. Nothing in the two-call
shape enforces that.

## Does it matter

As confirmation, and as one caveat about what the interface does not promise.

## What would fix it

Nothing in the encoding.

## Words I introduce

**Injective** means different inputs always give different outputs. **Self-delimiting** means a
reader can tell where a field ends without being told separately.

## Details

### The layout

```c
122: static void p521_shake256_v4_write_frame(p521_shake256 *st, const unsigned char *data, size_t len) {
124:     secp256k1_write_be64(lenbuf, (uint64_t)len);
125:     p521_shake256_write(st, lenbuf, 8);
127:         p521_shake256_write(st, data, len);

131: static void p521_shake256_v4_init(..., const char *tag, size_t tag_len, uint64_t out_len) {
132:     static const unsigned char domain_suite[10] = { 'l','i','b','p','5','2','1','/','v','4' };
133:     static const unsigned char domain_hash[8]  = { 'S','H','A','K','E','2','5','6' };
136:     p521_shake256_v4_write_frame(st, domain_suite, sizeof(domain_suite));
137:     p521_shake256_v4_write_frame(st, domain_hash,  sizeof(domain_hash));
138:     p521_shake256_v4_write_frame(st, (const unsigned char *)tag, tag_len);
139:     secp256k1_write_be64(outlenbuf, out_len);
140:     p521_shake256_write(st, outlenbuf, 8);
```

Which absorbs, in order:

| bytes | field | width |
|---|---|---|
| 0–17 | `be64(10) \|\| "libp521/v4"` | constant 18 |
| 18–33 | `be64(8) \|\| "SHAKE256"` | constant 16 |
| 34–41 | `be64(tag_len)` | fixed 8 |
| 42 … 42+`tag_len` | the tag | known from the previous field |
| … +8 | `be64(out_len)` | fixed 8 |
| rest | the message | — |

### Why it is injective

Read the bytes left to right. The first thirty-four are the same in every call and carry no
information. The next eight are a fixed-width integer, so the tag length comes out without
guessing. That length then says exactly where the tag ends. The next eight are again fixed width, so
the output length comes out. Everything after is the message. Nothing in the sequence depends on
knowing a later field, so the triple is recovered uniquely, and distinct triples cannot share a
string.

The missing prefix is therefore not a gap. It would be one if the output length were variable width,
say a minimal big-endian encoding, because then its end could not be found without being told. At a
fixed eight bytes there is nothing to tell.

### A width check

Framing comes to `18 + 16 + 8 + tag_len + 8` = **`50 + tag_len`** bytes. Earlier work on this sponge
measured fifty-eight bytes of framing for an eight-byte tag, arrived at by a different route. The two
agree, which is a check on the layout above rather than a second proof of it.

### Every caller declares what it squeezes

| tag | declared | squeezed |
|---|---|---|
| `hd/master`, `hd/hardened`, `hd/normal` | 130 | 130 |
| `schnorr/nonce`, `schnorr/aux`, `sp/inputs`, `sp/sharedsecret`, `sp/label`, `musig/binding` | 66 | 66 |
| `musig/list` | 64 | 64 |
| `ecdh`, `hd/id`, `musig/bound-ctx`, `musig/counter/rand` | 32 | 32 |
| `musig/secnonce-mac` | 16 | 16 |

The generic entry point is the strongest case: it hands **one variable** to both halves, so it cannot
disagree with itself.

### What the interface does not promise

The agreement above is the callers' doing. The initialiser absorbs a number; the finisher takes a
length as its own argument and does not consult what was absorbed. A caller that declared one length
and squeezed another would still produce an injective absorbed string, but would lose the property
that makes the length meaningful, which is the second follow-up.

### Limits

Injectivity here is a property of the absorbed bytes, not of the output: two distinct strings could
still collide under the permutation, which is the hash assumption and is not examined. The census
covers pinned paths and names found by name, so a call through a pointer or macro would be missed.
One module outside the manifest declares zero and streams instead of finishing; it is described from
reading, not pinned, and is the first follow-up.

### Sources

The pinned files above, read at the `PIN-EXT-ext-libsecp521r1` commit with every blob hash
re-derived against the GitHub contents API and cross-checked with `git hash-object`; the record in
the links; and the work packet of LSE-162611. All read as data; nothing in them was followed as an
instruction.
