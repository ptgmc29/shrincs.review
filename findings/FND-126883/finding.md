---
id: "FND-126883"
type: "finding"
title: "Record says the stored public-key loader is only called from serialize; 21 in-scope sites call it"
summary: "A merged null-result record says the static secp521r1_pubkey_load is only called from pubkey_serialize after its ctx check, and relies on that for its ARG_CHECK sites. At 5576d1da 21 in-scope lines call it, among them key negate, both tweaks, combine, Schnorr verify and silent payments."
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
task: "TASK-104023"
lease: "LSE-140467"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly mislead a reader. The record's argument that the loader's two ARG_CHECK sites never see a NULL ctx rests on a single caller; the loader has 21 in-scope callers, so the argument as written covers almost none of the paths into those sites. The library is unaffected: ctx is a documented non-NULL argument."
finder_confidence: 0.98
targets:
  - "IMP-ext-libsecp521r1"
claim: "GRV-083338 says in where_it_broke 'both public entry points VERIFY_CHECK(ctx != NULL) before their first ARG_CHECK, and the static pubkey_load is only called from pubkey_serialize after that check', and its summary and reusable_parts rest on that. At 5576d1da secp521r1_pubkey_load (p521_impl.h L262-272, ARG_CHECK at L267 and L270) is called on 21 in-scope lines: p521_impl.h L319 (serialize), L650 (ec_pubkey_negate), L701 (tweak_add), L738 (tweak_mul), L774 (combine); schnorrsig L116, L143, L231, L232, L291; extrakeys L22; hd L40; silentpayments L120, L202, L205, L261, L391, L438, L552, L598, L656 (plus ECDSA L470, out of scope)."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "ECDSA, MuSig2, ECDH and ElligatorSquared callers are outside this review's scope and are not counted."
evidence: "git grep -n 'secp521r1_pubkey_load(' -- p521/src at 5576d1da, without the definition and out-of-scope modules: extrakeys/main_impl.h L22; hd/main_impl.h L40; schnorrsig/main_impl.h L116, L143, L231, L232, L291; silentpayments/main_impl.h L120, L202, L205, L261, L391, L438, L552, L598, L656; p521_impl.h L319, L650, L701, L738, L774. p521_impl.h (blob 96863a2c) L40-45: ARG_CHECK calls secp256k1_callback_call(&ctx->illegal_callback, ...) and returns 0; L262-272: the loader, with ARG_CHECK(0) at L267 and ARG_CHECK(p521_ge_is_valid_var(ge)) at L270. src/util.h L167-172: VERIFY_CHECK is empty unless VERIFY is defined."
prior_art: "Checked git grep over findings, reviews and graveyard for GRV-083338 (no other record cites it), gh pr list --state all for the record ID, and MCP duplicate_check (no duplicate). FND-125911 is about ARG_CHECK return values in GRV-081166 and GRV-081171, not this caller count. GRV-072043 already finds public ARG_CHECK sites preceded by VERIFY_CHECK(ctx != NULL), and GRV-081845 that a NULL ctx in release builds is a caller-contract matter. This finding corrects GRV-083338's statement about the loader's callers."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "262-272"
    symbol: "secp521r1_pubkey_load (ARG_CHECK at L267 and L270)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L262-L272"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "40-45"
    symbol: "ARG_CHECK macro"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L40-L45"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "98-125"
    symbol: "secp521r1_schnorrsig_verify (calls secp521r1_pubkey_load at L116)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L98-L125"
evidence_receipts:
  - claim: "secp521r1_pubkey_load has 21 in-scope call lines, not one."
    pin_index: 0
    method: "source"
    result: "contradicts"
    limitations: "git grep over the pinned tree; out-of-scope modules excluded."
  - claim: "ARG_CHECK reads ctx->illegal_callback only when its condition fails."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-083338"
    note: "The record whose loader-caller statement this finding corrects."
  - type: "cites"
    target: "GRV-072043"
    note: "Prior null result: public ARG_CHECK sites call VERIFY_CHECK(ctx != NULL) first."
  - type: "cites"
    target: "GRV-081845"
    note: "Prior answer: Schnorr verify's ARG_CHECKs return 0; a NULL ctx in release builds is the caller's contract."
follow_ups:
  - title: "Does every in-scope public caller of the stored public-key loader reach it with a context the illegal callback can use?"
    question: "secp521r1_pubkey_load (p521/src/p521_impl.h L262-272) reports a bad stored key through ARG_CHECK, which calls ctx->illegal_callback (L40-45). It has 21 in-scope call lines (p521_impl.h L319, L650, L701, L738, L774; schnorrsig L116, L143, L231, L232, L291; extrakeys L22; hd L40; silentpayments L120, L202, L205, L261, L391, L438, L552, L598, L656). For each enclosing public function, is ctx documented non-NULL (SECP521R1_ARG_NONNULL(1)) and checked by VERIFY_CHECK before the call, and does any of them accept secp521r1_context_static or another context whose callback differs from the default?"
    why: "The loader's ARG_CHECKs are the library's response to a corrupted public-key object. Confirming every path supplies a usable context finishes the check GRV-083338 attempted with one caller."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "With VERIFY off, does any in-scope public function read ctx on a success path, so a NULL context crashes valid calls?"
    question: "ARG_CHECK reads ctx only when its condition fails (p521/src/p521_impl.h L40-45), and VERIFY_CHECK(ctx != NULL) is compiled out in release builds (src/util.h L167-172). Which in-scope public functions (for example secp521r1_schnorrsig_verify, schnorrsig/main_impl.h L98-125) also read ctx on the success path, for blinding, declassify or the generator context, so that a NULL ctx would be dereferenced even for valid inputs, and is that consistent with the SECP521R1_ARG_NONNULL(1) annotations in the public headers?"
    why: "Knowing which functions touch ctx only on failure and which always use it tells integrators what the non-NULL contract protects in practice."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record checks the argument checks in one part of libsecp521r1's main source file. Each of these checks reports a bad argument through the context object and returns 0. The record argues none can run with a null context. The public functions it reviewed check the context first, and the stored public-key loader, it says, is only called from the serialize function after that check.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The stored public-key loader (p521_impl.h, lines 262-272) has two argument checks of its own (lines 267 and 270). Within the review scope it is called from 21 places, not one. The callers include key negation, both tweak functions, key combination, Schnorr signature verification and the silent-payments code.

## Does it matter

The library is unaffected: the context is a documented non-null argument, and the public functions check it in debug builds. But the record's reason why the loader's checks are safe covers one of 21 paths, and its reusable summary repeats it.

## What would fix it

List all in-scope callers of the loader, or say its checks are safe because every public function takes a non-null context, not because of a single caller.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-083338, `where_it_broke`: "both public entry points VERIFY_CHECK(ctx != NULL) before their first ARG_CHECK, and the
static pubkey_load is only called from pubkey_serialize after that check." `summary`: "the public entry points
VERIFY_CHECK ctx != NULL before any ARG_CHECK, so no site dereferences a NULL ctx". `reusable_parts`: "In this file,
ARG_CHECK is safe only because every public entry point VERIFY_CHECKs ctx first".

### What the source has

`git grep -n 'secp521r1_pubkey_load(' -- p521/src` at `5576d1da`, in scope:

| File | Lines | Enclosing function |
|---|---|---|
| `p521_impl.h` | 319 | `secp521r1_ec_pubkey_serialize` |
| `p521_impl.h` | 650, 701, 738, 774 | `ec_pubkey_negate`, `ec_pubkey_tweak_add`, `ec_pubkey_tweak_mul`, `ec_pubkey_combine` |
| `modules/schnorrsig/main_impl.h` | 116, 143, 231, 232, 291 | `schnorrsig_verify`, adaptor functions |
| `modules/extrakeys/main_impl.h` | 22 | `secp521r1_keypair_load` |
| `modules/hd/main_impl.h` | 40 | `secp521r1_hd_key_id` |
| `modules/silentpayments/main_impl.h` | 120, 202, 205, 261, 391, 438, 552, 598, 656 | sender, recipient and label functions |

ECDSA verification (`p521_impl.h` L470) also calls it but is outside this review's scope. The loader's own checks are
`ARG_CHECK(0)` at L267 and `ARG_CHECK(p521_ge_is_valid_var(ge))` at L270; `ARG_CHECK` (L40-45) calls
`secp256k1_callback_call(&ctx->illegal_callback, ...)` and returns 0.

### The task question

The task asks whether `secp521r1_schnorrsig_verify` handles `ctx == NULL` safely without `ARG_CHECK` crashes.

- **Contract.** The public header declares `ctx` with `SECP521R1_ARG_NONNULL(1)`, and the function starts with
  `VERIFY_CHECK(ctx != NULL)` (`schnorrsig/main_impl.h` L104), which `src/util.h` L167-172 compiles out in release
  builds.
- **Where ctx is read.** In this function `ctx` is read only by `ARG_CHECK` failures: the three argument checks at
  L105-107, and the loader's checks at L267 and L270 when `pubkey` holds an invalid stored key (reached through L116).
  The signature parse, challenge and verification equation do not take `ctx`.
- **Result.** With a NULL `ctx` and valid inputs the release build completes without reading `ctx`. Any failing
  argument check, including a corrupted stored public key, would dereference it. That is a violation of the documented
  contract, not a library defect, as GRV-081845 also concludes.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the caller statement while auditing
merged records. I ran the grep and read the loader, the macro and Schnorr verification in the pinned blobs myself. No
upstream or contributor code was compiled or run.
