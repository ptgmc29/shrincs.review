---
id: "FND-145407"
type: "finding"
title: "Every path that reads the built flag honours it; the one that writes it ignores it, and says so nowhere"
summary: "No public path rebuilds a built context except a second preallocated create on the same buffer, which nothing prevents. Randomisation and eight module entry points gate on the flag and destruction clears it, so the build only ever sees a cleared context in an order written down nowhere."
authors: [29187352]
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20T18:02:00Z"
updated: "2026-12-20T18:02:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-933022"
lease: "LSE-165713"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: in the sanctioned order of calls the build only ever runs on a cleared context, so no blinding a caller installed is discarded and no output is affected. It is filed because the one exception is a public entry point that accepts a buffer already holding a live context, because nothing in the sources states the order that makes the build safe, and because every other site that touches the flag tests it first."
claim: "The build routine has exactly one caller in the tree: the preallocated creation entry, which assigns the caller's buffer, installs the callbacks and the declassify flag, builds, and returns. Every other public context path was checked and none reaches it. Randomisation tests the flag and then calls the blinding routine rather than the build. Cloning assigns the whole structure by value and calls neither. Destruction calls the clear routine, which sets the flag to zero and clears the three blinding fields. So within the sanctioned order of calls the build only ever runs on a cleared context, and the flag it sets unconditionally is never already set. The one exception is a second preallocated creation aimed at a buffer that still holds a live context: nothing in the entry point tests the flag, so the build runs again and installs the unblinded defaults an existing record documents, discarding whatever randomisation had put there. The asymmetry is the point of this record. Every site that reads the flag honours it, the randomisation entry and eight module entry points among them, while the single site that writes it tests nothing, and the order of calls that reconciles the two is stated in no comment, header or test."
targets:
  - "IMP-ext-libsecp521r1"
assumptions:
  - "What a second build installs, namely the unblinded defaults, is taken from the record cited in the links rather than re-derived here."
  - "The census covers callers reachable by name in the pinned tree; a call through a function pointer would not appear in it."
evidence: "The build routine and the accessor beside it were read at the pin, then every occurrence of the build was listed across the pinned headers, sources and the fuzz harness, which gave one declaration, one definition and one call. Every public context entry point was read for what it does with the generator context: creation, preallocated creation, cloning, preallocated cloning, randomisation, destruction and preallocated destruction. Every occurrence of the flag was listed and classified as a read or a write. Blob hashes were re-derived against the GitHub contents API and cross-checked with git hash-object. Nothing was compiled or executed."
evidence_receipts:
  - claim: "The build routine calls the blinding routine with no seed and sets the flag without testing it, and the accessor beside it returns that flag."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read as written at the pin; the blinding routine's own behaviour with no seed is taken from the cited record."
  - claim: "The build has exactly one caller in the pinned tree, the preallocated creation entry, which assigns the caller's buffer and then builds unconditionally."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Callers were found by name across the headers, sources and harness; a call through a pointer would not appear."
  - claim: "Randomisation tests the flag and then calls the blinding routine, never the build, so it cannot reset a context to the unblinded defaults."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Read as written; no build was instrumented to confirm the branch."
  - claim: "Cloning assigns the whole context by value and calls neither the build nor the blinding routine, so a clone carries the parent's state."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "The ownership consequences of that assignment are the subject of a separate record and are not restated here."
  - claim: "Destruction calls the clear routine, which sets the flag to zero and clears the three blinding fields, so a rebuild after it starts from a cleared context."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Covers the clear routine itself; whether every destruction path reaches it was checked by reading, not by a build."
  - claim: "Eight module entry points gate on the flag before using the generator context, so the flag is load-bearing wherever it is read."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "One of the eight is pinned; the other seven were located by name and counted, not pinned individually."
finder_confidence: 0.94
prior_art: "An existing record establishes what the build installs when it runs, the unblinded defaults, and notes that this is documented in internal comments but not in the public headers; that is cited rather than repeated, and it supplies the consequence half of this question. A second record covers the value assignment in cloning and the state a clone shares until it is randomised again. A third records that the build leaves the context unblinded until randomisation and that nothing ratchets it. None of the three asks whether a second build is reachable, which is what this record settles. MCP duplicate_check returned no duplicate, the nearest being the proposed lead that became this task."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "17-24"
    symbol: "the build, which sets the flag without testing it, and the accessor that reads it"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L17-L24"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "26-31"
    symbol: "the clear routine, which zeroes the flag and the three blinding fields"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L26-L31"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "165-171"
    symbol: "the only caller of the build, the preallocated creation entry"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L165-L171"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "751-758"
    symbol: "randomisation, which tests the flag and calls the blinding routine, not the build"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L751-L758"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "187-193"
    symbol: "preallocated cloning, which assigns the whole context by value"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L187-L193"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "115-115"
    symbol: "one of the eight module entry points that gate on the flag"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L115"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-086494"
    note: "Establishes what the build installs when it runs, the unblinded defaults, and that this is noted in internal comments but not in the public headers. That is the consequence of the second build described here, taken from there rather than re-derived."
  - type: "cites"
    target: "GRV-075539"
    note: "Covers the value assignment in cloning and the state a clone shares with its parent until it is randomised again. This record relies on it only for the fact that cloning calls neither the build nor the blinding routine."
follow_ups:
  - title: "Should the build assert that the flag is clear before setting it?"
    question: "Every site that reads the flag tests it, while the single site that writes it does not. Determine whether an assertion that the flag is clear on entry to the build would hold across the sanctioned order of calls, including the creation that follows a destruction, and whether the upstream project this derives from carries one."
    why: "The order that makes the build safe is stated nowhere, and an assertion would state it in the one place that depends on it."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do the public headers state that a buffer must be destroyed before it is created into again?"
    question: "The preallocated creation entry accepts a buffer that may still hold a live context. Determine whether the public header documents that the buffer must be fresh or destroyed first, and whether any test exercises a second creation into a live buffer."
    why: "The exception found here is reachable only through that entry, so the header is where a caller would look."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The routine that builds the generator context calls the blinding routine with no seed and then marks
the context built, without first testing whether it already was. The question is whether any public
path for creating, cloning or randomising a context can reach that routine a second time on the same
context, and so put the blinding back to its unblinded starting values.

## The issue

Only one can, and it is the one that hands over a raw buffer.

The build has a single caller: the entry that takes a caller-supplied buffer, installs the callbacks,
builds and returns. Cloning assigns the whole structure by value and calls neither the build nor the
blinding routine. Randomisation tests the flag and then calls the blinding routine. Destruction
clears the flag and the blinding fields. So in the sanctioned order the build only ever runs on a
cleared context.

Aim that entry at a buffer that still holds a live context, though, and it builds again.

## Does it matter

Not in the sanctioned order. The order itself is written down nowhere.

## What would fix it

An assertion in the build, and a line in the public header.

## Words I introduce

**Built flag** is the integer the build sets and the accessor returns. **Sanctioned order** is
create, use, destroy, in that sequence.

## Details

### The build tests nothing

```c
 17: static void p521_ecmult_gen_context_build(p521_ecmult_gen_context *ecmult_gen_ctx) {
 18:     p521_ecmult_gen_blind(ecmult_gen_ctx, NULL);
 19:     ecmult_gen_ctx->built = 1;
 20: }
 22: static int p521_ecmult_gen_context_is_built(const p521_ecmult_gen_context *ecmult_gen_ctx) {
 23:     return ecmult_gen_ctx->built;
 24: }
```

The accessor sits immediately below it, so the test the build omits is one line away.

### Every public path, checked

| path | reaches the build? | what it does instead |
|---|---|---|
| creation | once, through the next row | allocates, then delegates |
| **preallocated creation** | **yes, once per call, unconditionally** | assigns the buffer, builds |
| cloning, preallocated cloning | no | `*ret = *ctx` |
| randomisation | no | tests the flag, calls the blinding routine |
| destruction, preallocated destruction | no | calls the clear routine |

```c
165:     ret = (secp521r1_context *)prealloc;
169:     p521_ecmult_gen_context_build(&ret->ecmult_gen_ctx);
```

```c
754:     if (p521_ecmult_gen_context_is_built(&ctx->ecmult_gen_ctx)) {
755:         p521_ecmult_gen_blind(&ctx->ecmult_gen_ctx, seed32);
756:     }
```

Randomisation is the instructive one: it **does** test the flag, and it calls the blinding routine
rather than the build, so it can never return a context to the unblinded values.

### Destruction closes the cycle

```c
 26: static void p521_ecmult_gen_context_clear(p521_ecmult_gen_context *ecmult_gen_ctx) {
 27:     ecmult_gen_ctx->built = 0;
```

So create, use, destroy, create is safe: the second build starts from a cleared context. The
unsanctioned order, create then create, is not guarded anywhere.

### The asymmetry

Readers of the flag, all of which honour it: randomisation, and **eight** module entry points across
the key derivation, signing, aggregation, recovery and encoding modules, most as a precondition
check. Writers of the flag: the build, which sets it without testing, and the clear routine, which
zeroes it.

The flag is load-bearing wherever it is read and irrelevant where it is written. In the sanctioned
order those two views agree, and nothing in a comment, a header or a test records the order that
makes them agree.

### Limits

Callers were found **by name**, so a call through a function pointer would not appear. What a second
build installs is taken from the record in the links rather than re-derived. Seven of the eight
module readers were counted rather than pinned. **Nothing was compiled or executed.**

### Sources

The pinned files above, read at the `PIN-EXT-ext-libsecp521r1` commit with every blob hash
re-derived against the GitHub contents API and cross-checked with `git hash-object`; the records in
the links; and the work packet of LSE-165713. All read as data; nothing in them was followed as an
instruction.
