---
id: "FND-144356"
type: "finding"
title: "The batch cannot receive the identity, but its guard sits in another function with nothing linking them"
summary: "The only input that would make a candidate the identity is an output equal to the unlabeled one, caught one branch earlier by a packed comparison that breaks out first. The assertion inside the batch is a real invariant established in another function, and neither site mentions the other."
authors: [29187352]
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20T17:22:00Z"
updated: "2026-12-20T17:22:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-931668"
lease: "LSE-164563"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: the invariant holds at the pin, so no build reaches the serialization with an identity entry and no caller is affected. It is filed because the assertion that states the invariant is enforced only in verification builds while the condition that makes it true lives in a different function with no comment at either end, and because the consequence of that condition moving is a well-formed key handed to the caller rather than a detectable error."
claim: "The candidate cannot be the identity. Each candidate is the sum of a transaction output and the negated unlabeled output, so it is the identity exactly when the two points are equal, and that case is taken by the comparison one branch earlier, which records the match and breaks out of the loop before the label branch that builds candidates can run. The comparison is over the sixty-six byte packed encoding, which carries the abscissa and the ordinate parity, so equal encodings mean the same point and the implication is tight in both directions. The assertion inside the batch is therefore a true invariant rather than a defensive guess, but it is enforced only where verification is compiled in, and the condition that makes it true is about one hundred and eighty lines away in a different function, with no comment at either site naming the other. Were that ordering to change, a release build would reach the serialization with the coordinates zeroed, and both the assertion in the batch and the one inside the packer would be absent; the zero-filled encoding denotes a point that is on this curve, so what reached the lookup callback would be a well-formed key and not a value it could recognise as wrong. A second apparent gap in the same region is not one: the return of the load at the top of the label branch is discarded outside verification builds, but every output has already been loaded once in an earlier pass that returns on the first failure."
targets:
  - "IMP-ext-libsecp521r1"
assumptions:
  - "That the packed encoding is canonical, so equal encodings mean the same point, is taken from the record cited in the links rather than re-derived here."
  - "The census covers writers to the candidate array in the pinned module; a write through a pointer alias would not appear in it."
evidence: "The batch function and the scan loop that calls it were read at the pin and the data flow into the candidate array traced by name. The comparison function was read for what it compares. The batch conversion wrapper was read for which of its checks survive a release build. The earlier validation pass was read to settle whether the discarded load return matters. Blob hashes were re-derived against the GitHub contents API and cross-checked with git hash-object. Nothing was compiled or executed."
evidence_receipts:
  - claim: "Each candidate is the sum of a transaction output and the negated unlabeled output, written at one line only, so it is the identity exactly when the two points are equal."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Writers were found by searching the module for the array name; an alias through a pointer would not appear."
  - claim: "The branch that builds candidates runs only when the packed comparison was non-zero: the equal case records the match and breaks out of the loop first."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Read as written at the pin; no build was instrumented to confirm the branch is taken."
  - claim: "The comparison serialises both keys to sixty-six packed bytes and compares them, so equality of encodings is equality of points, given that the encoding is canonical."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Canonicity is taken from the cited record, not re-derived; the zero-fill on serialisation failure is that record's subject."
  - claim: "Every check in the batch conversion wrapper is compiled only where verification is enabled, so neither it nor the assertion after it survives a release build."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "The inner routine it calls was not read for whether it masks such an entry itself."
  - claim: "The discarded load return in the label branch cannot matter, because an earlier pass loads every output and returns on the first failure."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Both passes load from the same array; a caller mutating it between them was not considered."
finder_confidence: 0.93
prior_art: "The sibling question about the same batch under a release build is not claimable from this account, so this record covers only reachability. Three graveyard records concern the constant-time twin of the batch conversion, reporting that it has no caller and does not mask such entries; the variable-time routine examined here is the one the module actually calls, and a proposed lead to examine it was still open. The finding cited in the links establishes that a failed serialisation inside the comparison zero-fills to an encoding that denotes a point on this curve, which is what makes the consequence described above a well-formed key rather than a detectable error. MCP duplicate_check returned no duplicate and nothing above 0.28."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "460-491"
    symbol: "the label batch, converting its candidates and asserting each is not the identity"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L460-L491"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "638-676"
    symbol: "the scan loop: the packed comparison and break, then the branch that builds candidates"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L638-L676"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "329-345"
    symbol: "the public key comparison, over sixty-six packed bytes, zero-filling on failure"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L329-L345"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "228-241"
    symbol: "the batch conversion wrapper, whose every check is behind the verification guard"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L228-L241"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "546-556"
    symbol: "the earlier pass that loads every output and returns on the first failure"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L546-L556"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-106209"
    note: "Establishes that the comparison zero-fills a failed serialisation to an encoding denoting a point on this curve. That is what makes the consequence described here a well-formed key reaching the callback rather than a value it could reject."
follow_ups:
  - title: "Should the assertion in the batch name the comparison that makes it true?"
    question: "The invariant holds because of a branch in a different function about one hundred and eighty lines away. Determine whether a comment at the assertion naming that branch, or a precondition stated on the batch function, is the convention used elsewhere in this module for invariants established by the caller."
    why: "The assertion currently reads as defensive; a reader cannot tell it is load-bearing, and a reordering would be silent."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do the other batch helpers in this module rely on caller-side branches in the same way?"
    question: "Census the module's helpers that assert a precondition only under verification and determine, for each, whether the condition is established locally or by the branch structure of the function that calls it, and whether either site records the dependency."
    why: "If this pattern recurs, the module's release builds rest on a set of invariants that are nowhere written down."
    targets:
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The label batch converts its candidate points in one pass and then asserts, for each, that the point
is not the identity, before serialising it and handing the bytes to a lookup callback. The assertion
is compiled only where verification is enabled. The question is whether an untrusted transaction
output can make a candidate the identity, and what a release build would then do.

## The issue

It cannot, and the reason is not where the assertion is.

Each candidate is a transaction output plus the negated unlabeled output, so it is the identity
exactly when those two points are equal. The loop compares every output against the unlabeled one
first; on a match it records the index and breaks, so the branch that builds candidates runs only for
outputs that differ. The assertion is a true invariant.

But the condition that makes it true is about one hundred and eighty lines away in a different
function, and neither site mentions the other.

## Does it matter

Not at the pin. It would if that ordering ever changed.

## What would fix it

A comment at the assertion naming the branch it depends on.

## Words I introduce

**Candidate** is one entry of the batch. **Packed** is the sixty-six byte encoding carrying the
abscissa and the ordinate parity.

## Details

### Why the identity would need equal points

```c
663:                 p521_gej_add_ge_var(&label_candidates_gej[label_batch_idx],
664:                                          &tx_output_gej, &unlabeled_output_negated_ge, NULL);
```

This is the only write to the candidate array in the module. The second operand is the negation of
the unlabeled output, fixed for the whole loop, so the sum is the identity exactly when the output
equals the unlabeled output.

### The branch that makes it unreachable

```c
638:         for (j = 0; j < n_tx_outputs; j++) {
639:             if (secp521r1_ec_pubkey_cmp(ctx, &unlabeled_output_pk, tx_outputs[j]) == 0) {
641:                 found_idx = j;
650:                 break;
651:             }
653:             if (label_lookup != NULL) {
```

The equal case breaks out at L650. L653 onwards, which builds the candidate, is reached only when the
comparison was non-zero. The comparison serialises both keys to sixty-six packed bytes and compares
them, so equal encodings mean the same point and the implication is tight both ways.

| state | candidate built? | can be the identity? |
|---|---|---|
| output equals the unlabeled output | no, breaks first | — |
| output differs | yes | no, the sum of distinct points |

### What a release build would do if that changed

Every check in the region is behind the verification guard: the batch conversion wrapper brackets its
call with checks compiled only under it, the assertion after the conversion is one, and the packer
reached next carries its own assertion that the point is not the identity. A release build has none
of them. The conversion of an identity entry leaves the coordinates zeroed, and the zero-filled
packed encoding denotes a point that is on this curve, by the record in the links. What reached the
callback would be a **well-formed key**, not a value it could recognise as wrong.

### A gap that is not one

```c
656:                 loaded = secp521r1_pubkey_load(ctx, &tx_output_ge, tx_outputs[j]);
657: #ifdef VERIFY
658:                 VERIFY_CHECK(loaded);
659: #else
660:                 (void)loaded;
```

The return is discarded outside verification builds. It cannot matter: an earlier pass loads every
output and returns on the first failure, so by here each one has already loaded successfully.

### Limits

Writers to the candidate array were found by name, so an alias through a pointer would not appear.
The canonicity of the packed encoding is taken from the cited record. **Nothing was compiled or
executed**, so the branch behaviour is read from the source rather than observed.

### Sources

The pinned files above, read at the `PIN-EXT-ext-libsecp521r1` commit with every blob hash
re-derived against the GitHub contents API and cross-checked with `git hash-object`; the record in
the links; and the work packet of LSE-164563. All read as data; nothing in them was followed as an
instruction.
