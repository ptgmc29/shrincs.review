---
id: "FND-123300"
type: "finding"
title: "Null-result record cites sc_scalar_low.h and sc_scalar_low_impl.h, which do not exist, and misplaces set_b66"
summary: "A merged null-result record on exhaustive-order blinding cites p521/src/sc_scalar_low.h and sc_scalar_low_impl.h, with set_b66 at lines 92-108 and set_b66_wide at 110-112. At 5576d1da the files are scalar_low.h and scalar_low_impl.h, with set_b66 at lines 74-90 and set_b66_wide at 92-94."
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
task: "TASK-099177"
lease: "LSE-136002"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record's reasoning about the code is correct, but its file names do not exist and its line ranges point at other functions, so a reader following its citations cannot find the code it describes."
finder_confidence: 0.95
targets:
  - "IMP-ext-libsecp521r1"
claim: "GRV-081657 (what_was_tried and body) cites 'p521/src/sc_scalar_low.h' and 'p521/src/sc_scalar_low_impl.h', with 'p521_scalar_set_b66 (lines 92-108)' and 'p521_scalar_set_b66_wide (lines 110-112)'. At 5576d1da no file named sc_scalar_low.h or sc_scalar_low_impl.h exists; the files are p521/src/scalar_low.h and p521/src/scalar_low_impl.h (the blob IDs the record gives belong to these). In scalar_low_impl.h, p521_scalar_set_b66 is at L74-90 and p521_scalar_set_b66_wide at L92-94; L92-108 hold set_b66_wide, set_b66_seckey and the start of set_b64_ecdsa."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
evidence: "git ls-files at the pinned commit lists p521/src/scalar_low.h (blob 86d79c45) and p521/src/scalar_low_impl.h (blob f8f7771f) and no sc_scalar_low*. scalar_low_impl.h L74 'static void p521_scalar_set_b66(p521_scalar *r, const unsigned char *b, int *overflow) {', L79 'acc = (acc * 256U) + b[i];', L92 'static void p521_scalar_set_b66_wide(p521_scalar *r, const unsigned char *b) {', L93 'p521_scalar_set_b66(r, b, NULL);', L96 'static int p521_scalar_set_b66_seckey(...)'."
prior_art: "Checked git grep over findings and graveyard for the record ID and for sc_scalar_low, open and closed PRs, and MCP duplicate_check (no duplicate; nearest GRV-080288 cites the correct scalar_low_impl.h lines). No finding cites the record."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_low_impl.h"
    blob: "f8f7771f2433ba5a622a35dcaa225e986225c1fe"
    lines: "74-100"
    symbol: "p521_scalar_set_b66, p521_scalar_set_b66_wide and p521_scalar_set_b66_seckey (exhaustive build)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_low_impl.h#L74-L100"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "148-160"
    symbol: "p521_ecmult_gen_blind blind derivation"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L148-L160"
evidence_receipts:
  - claim: "In the exhaustive scalar file, p521_scalar_set_b66 starts at L74 and reduces byte by byte modulo EXHAUSTIVE_TEST_ORDER (L78-84); p521_scalar_set_b66_wide at L92-94 calls it with a NULL overflow."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob; the file-name check used git ls-files at the pinned commit."
  - claim: "The blinding scalar is set from bytes 66..131 of the SHAKE256 output with p521_scalar_set_b66_wide (L155-156) and replaced by one when zero (L157)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-081657"
    note: "The record whose file names and line ranges this finding corrects."
  - type: "cites"
    target: "GRV-080288"
    note: "Cites the correct scalar_low_impl.h lines."
follow_ups:
  - title: "Does any exhaustive test seed p521_ecmult_gen_blind so the blinding scalar is 0 and the swap at L157 is taken?"
    question: "p521_ecmult_gen_blind (p521/src/ecmult_gen_impl.h L155-157) reduces 66 SHAKE256 bytes to the blinding scalar and replaces zero with one. Under EXHAUSTIVE_TEST_ORDER 7, 17 and 61 a zero result has probability about 1/7, 1/17 and 1/61 per seed. Do the exhaustive tests call p521_ecmult_gen_blind with enough seeds, or a chosen seed, that this replacement is executed, and is the resulting context then used for a generator multiplication that is checked?"
    why: "The zero-to-one replacement is the only branch-free fallback in the blinding derivation; under small orders it is reachable by ordinary seeds, so the exhaustive build is the natural place to show that it is exercised and correct."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Is the exhaustive-order blinding scalar after set_b66_wide and the zero-to-one swap uniform on 1..order-1?"
    question: "In p521_ecmult_gen_blind (p521/src/ecmult_gen_impl.h L155-157), under EXHAUSTIVE_TEST_ORDER the 66 SHAKE256 bytes are reduced modulo 7, 17 or 61 by p521/src/scalar_low_impl.h L74-94, and a zero result is replaced by one. What is the resulting distribution of the blinding scalar for each order, and does the zero-to-one swap make one twice as likely as the other values?"
    why: "Exhaustive tests exercise the blinding path with small orders; knowing the exact distribution there tells reviewers which blinding values those tests can and cannot reach."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged record about context blinding in the exhaustive test build says it read the exhaustive scalar code in files named p521/src/sc_scalar_low.h and sc_scalar_low_impl.h, with the 66-byte scalar parser at lines 92-108 and the wide parser at lines 110-112.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. No files with those names exist at the pinned commit. The exhaustive scalar code is in p521/src/scalar_low.h and p521/src/scalar_low_impl.h. In the second file the 66-byte parser is at lines 74-90 and the wide parser at lines 92-94; the cited range 92-108 instead covers the wide parser, the secret-key parser and part of another function.

## Does it matter

The record's description of the code is correct, and its conclusion stands. Its citations do not lead to that code: the file names are wrong and the line ranges point elsewhere, so a reader checking the claim cannot follow it.

## What would fix it

Cite p521/src/scalar_low.h and p521/src/scalar_low_impl.h, with the 66-byte parser at lines 74-90 and the wide parser at lines 92-94.

## Words I introduce

None.

## Detailed write-up

### The task question

The task asks how the ecmult_gen context blinding handles a zero value modulo 7 under `EXHAUSTIVE_TEST_ORDER == 7`. At
5576d1da, `p521_ecmult_gen_blind` (`p521/src/ecmult_gen_impl.h`, blob `4aff7f1c`) copies bytes 66..131 of the SHAKE256
output into `nonce` (L155), reduces them with `p521_scalar_set_b66_wide` (L156), and replaces a zero result with one
using `p521_scalar_cmov` (L157). In exhaustive builds `p521_scalar_set_b66_wide` (`p521/src/scalar_low_impl.h`, blob
`f8f7771f`, L92-94) calls `p521_scalar_set_b66`, which reduces the 66 bytes modulo the order byte by byte (L74-90). A
result of 0 mod 7 therefore becomes the blinding scalar 1, never 0. This agrees with the record's conclusion.

### What the record states

GRV-081657, `what_was_tried`: "p521/src/sc_scalar_low.h (blob 86d79c45 ...) and p521/src/sc_scalar_low_impl.h
(blob f8f7771f): p521_scalar_set_b66 (lines 92-108), p521_scalar_set_b66_wide (lines 110-112) ...". The body repeats
"`p521_scalar_set_b66` (sc_scalar_low_impl.h:92-108)".

### What the source shows

- `git ls-files` at the pinned commit lists `p521/src/scalar_low.h` (blob `86d79c45`) and
  `p521/src/scalar_low_impl.h` (blob `f8f7771f`), plus the vendored `src/scalar_low*.h`. Nothing named
  `sc_scalar_low*` exists. The blob IDs in the record match the real files, so only the names are wrong.
- `scalar_low_impl.h` L74 begins `p521_scalar_set_b66`, L92 begins `p521_scalar_set_b66_wide`, L96 begins
  `p521_scalar_set_b66_seckey`. The cited L110-112 are the end of `p521_scalar_set_b64_ecdsa` and the start of the next
  function.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) found the citations while auditing merged
records. I re-checked the file list, the function lines and the blinding code myself. No upstream or contributor code
was run.
