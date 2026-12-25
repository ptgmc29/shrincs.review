---
id: "FND-126332"
type: "finding"
title: "Audit record says the port's ARG_CHECK differs from upstream by returning 0; both return 0, wrong macro cited"
summary: "A merged null-result record says this port's ARG_CHECK differs from upstream libsecp256k1 because it returns 0 after the illegal callback, citing p521_impl.h lines 53-58. ARG_CHECK is at p521_impl.h:40-45, upstream's (src/secp256k1.c:45-50) also returns 0, and 53-58 is ARG_CHECK_NO_RETURN."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "screened merged records for candidate errors"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-106295"
lease: "LSE-139914"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml (definitions.informational): a concrete code-attribution defect in a merged record. GRV-072230 offers 'the reusable distinction from upstream libsecp256k1 (whose ARG_CHECK falls through without returning)' and pins it to lines that hold the macro which does not return. The distinction does not exist and the pin points to the opposite behaviour; anyone reusing the record to reason about error paths would be misled. Its fail-closed conclusion holds; no runtime defect is claimed."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/p521_impl.h:40-45 defines ARG_CHECK(cond) as: on !cond, call secp256k1_callback_call(&ctx->illegal_callback, #cond) and return 0. Lines 47-52 define ARG_CHECK_VOID (return;) and lines 53-58 define ARG_CHECK_NO_RETURN, which calls the callback and continues. The upstream file in the same tree, src/secp256k1.c:45-50, defines ARG_CHECK identically, ending in return 0. Merged GRV-072230 says 'this port's ARG_CHECK macro differs from upstream libsecp256k1 - after calling the illegal callback it executes return 0 (p521_impl.h lines 53-58)' (where_it_broke), 'The reusable distinction from upstream libsecp256k1 (whose ARG_CHECK falls through without returning)' (reusable_parts), and pins lines 53-58 as 'ARG_CHECK macro (returns 0)'."
targets:
  - "GRV-072230"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
assumptions:
  - "Static read-only inspection of graveyard/GRV-072230.md on upstream/main and of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, including the upstream src/secp256k1.c in the same tree; no upstream or contributor code was compiled or executed."
evidence: "Source reading of p521/src/p521_impl.h:40-58, src/secp256k1.c:45-50 (an unregistered pin path, cited by path and line at the pinned commit) and p521/src/modules/extrakeys/main_impl.h:15-38. git grep finds no use of ARG_CHECK_NO_RETURN outside its definition."
finder_confidence: 0.98
prior_art: "Answers TASK-106295 and corrects merged GRV-072230 (answering TASK-085692). GRV-081845, a prior hold on this target, traced ARG_CHECK in Schnorr verification (callback then return 0); FND-106209 examined what callers see after a failed public-key load; this finding corrects GRV-072230's claim that the port's ARG_CHECK differs from upstream and its line citation. Checked git grep for GRV-072230 under findings/ on upstream/main (no match), GitHub PR search for GRV-072230 in shrincsnet/shrincs.review (only PR 86847, which added the record) and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "40-58"
    symbol: "ARG_CHECK (40-45, returns 0), ARG_CHECK_VOID (47-52), ARG_CHECK_NO_RETURN (53-58, continues)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L40-L58"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "15-38"
    symbol: "secp521r1_keypair_load: on invalid secret half, clear sk and ARG_CHECK(0) at line 34"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L15-L38"
evidence_receipts:
  - claim: "The port's ARG_CHECK and upstream's both call the illegal callback and return 0; lines 53-58 hold ARG_CHECK_NO_RETURN."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading; src/secp256k1.c is cited by path and line in the body."
  - claim: "ARG_CHECK(0) at extrakeys line 34 clears sk first, then calls the callback and returns 0."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-072230"
    note: "Merged null-result record that says the port's ARG_CHECK differs from upstream."
  - type: "cites"
    target: "GRV-081845"
    note: "Prior record on ARG_CHECK behaviour in Schnorr verification."
  - type: "cites"
    target: "FND-106209"
    note: "Earlier finding on how failed pubkey loads surface to callers."
follow_ups:
  - title: "When keypair_load returns 0 at extrakeys line 34, *pk already holds a point; does every caller skip it on failure?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_keypair_load (p521/src/modules/extrakeys/main_impl.h:15-38) writes the public point into *pk before it validates the secret half, and returns 0 through ARG_CHECK(0) at line 34 if the secret half is invalid. With a custom illegal callback that returns, do all in-scope callers (schnorrsig main_impl.h:43 and 142, silentpayments main_impl.h:223, extrakeys main_impl.h:92) discard *pk on failure and leave their outputs zeroed?"
    why: "A caller that read the point after a failed load would act on a keypair whose secret half was rejected."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "If pubkey_load fails at p521_impl.h:270 under a returning callback, *ge holds an off-curve point; do callers use it?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_pubkey_load (p521/src/p521_impl.h:262-273) sets *ge with p521_ge_set_xy before ARG_CHECK(p521_ge_is_valid_var(ge)) at line 270, so on failure with a returning illegal callback *ge holds an off-curve point and the function returns 0. Does every caller of secp521r1_pubkey_load, in scope, stop on a 0 return and never pass that point to arithmetic or serialization?"
    why: "Off-curve points fed to group arithmetic are how invalid-curve inputs reach scalar multiplication; only the callers' handling of the return value keeps them out."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result audit record on libsecp521r1's keypair loading says this port's argument-check macro (ARG_CHECK) differs from the upstream secp256k1 library. It says the port returns 0 after reporting an illegal argument, while upstream continues, and cites p521/src/p521_impl.h, lines 53-58.

## The issue

This concerns an audit record on the libsecp521r1 P-521 library, not the SHRINCS scheme. The port's ARG_CHECK is at p521/src/p521_impl.h, lines 40-45. The upstream file in the same tree (src/secp256k1.c, lines 45-50) defines it identically: both report and then return 0. Lines 53-58 hold a different macro, ARG_CHECK_NO_RETURN, which reports and continues. That is the opposite of what the record says.

## Does it matter

The record offers a difference from upstream that does not exist, and pins it to a macro with the opposite behaviour.

## What would fix it

Cite lines 40-45, and drop the claimed difference from upstream: both return 0.

## Words I introduce

None.

## Verification

### 1. Answer to TASK-106295

At `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/modules/extrakeys/main_impl.h:30-35` handles an invalid secret half like this:

- `secp521r1_keypair_load` parses the secret half with `p521_scalar_set_b66_seckey` and declassifies `sk_ok`.
- If `!sk_ok`, it runs `p521_scalar_clear(sk)` (line 33) and then `ARG_CHECK(0)` (line 34).

`ARG_CHECK` (`p521/src/p521_impl.h:40-45`) expands to `if (EXPECT(!(cond), 0)) { secp256k1_callback_call(&ctx->illegal_callback, #cond); return 0; }`. So line 34 first calls the illegal callback. The default callback prints and aborts. If a custom callback returns, `keypair_load` returns 0 with `sk` already cleared. The public point has already been written to `*pk` (line 22); the comment at line 14 says callers must not read it on failure.

### 2. The exact discrepancy in GRV-072230

`graveyard/GRV-072230.md` (answering `TASK-085692`):

- `where_it_broke`: "this port's ARG_CHECK macro differs from upstream libsecp256k1 - after calling the illegal callback it executes return 0 (p521_impl.h lines 53-58)".
- `reusable_parts`: "The reusable distinction from upstream libsecp256k1 (whose ARG_CHECK falls through without returning) is exactly the p521_impl.h lines 53-58 macro".
- The pin: lines 53-58, "ARG_CHECK macro (returns 0)".

In `p521/src/p521_impl.h`, line 40 defines `ARG_CHECK` (returns 0), line 47 defines `ARG_CHECK_VOID` (`return;`), and line 53 defines `ARG_CHECK_NO_RETURN`, which calls the callback and does not return. `git grep` finds no use of `ARG_CHECK_NO_RETURN` outside its definition. Upstream's `src/secp256k1.c:45-50` in the same checkout reads `#define ARG_CHECK(cond) do { if (EXPECT(!(cond), 0)) { secp256k1_callback_call(&ctx->illegal_callback, #cond); return 0; } } while(0)`, the same as the port.

The record's conclusion that both call sites fail closed is correct.

The candidate was first flagged by a screening subagent (same model) given the merged records and the pinned source; I re-read both macro definitions and the call site myself and agree. Nothing upstream was compiled or run.
