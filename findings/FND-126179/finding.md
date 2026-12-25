---
id: "FND-126179"
type: "finding"
title: "Record cites ECDSA signature_normalize as Schnorr verification branching on s; Schnorr verify never negates s"
summary: "A merged null-result record on p521_scalar_cond_negate says Schnorr verification, at p521_impl.h L438-441, branches on the public s. Those lines are the ECDSA function secp521r1_ecdsa_signature_normalize. Schnorr verification (L857-892) never branches on or negates s."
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
task: "TASK-104114"
lease: "LSE-139758"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a wrong-function attribution in a merged record, which turns a fact about ECDSA signature normalisation into a false claim about how Schnorr verification handles s; the record's conclusion about cond_negate is unaffected."
finder_confidence: 0.95
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-083662 pins p521_impl.h L438-441 with symbol 'Schnorr verify uses a plain branch on public s instead of cond_negate' (L55) and says at L147 'Schnorr verification at p521/src/p521_impl.h:438-441 uses an explicit branch on the public s instead'. At the pinned commit p521_impl.h L431-446 is secp521r1_ecdsa_signature_normalize: ret = p521_scalar_is_high(&s); if (ret) p521_scalar_negate(&s, &s). Schnorr verification is p521_schnorr_verify_equation (L857-892), which computes w = -(v * s) unconditionally on the main path and passes s unchanged to p521_ecmult on the fallback path; it has no branch on s and never negates s."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git rev-parse; no upstream code was compiled or run."
  - "ECDSA is outside this review's scope; it is named here only to identify the function the record actually cites."
evidence: "p521/src/p521_impl.h (blob 96863a2c) L431 'int secp521r1_ecdsa_signature_normalize(...)', L438-443 'ret = p521_scalar_is_high(&s); if (sigout != NULL) { if (ret) { p521_scalar_negate(&s, &s); } ...'. L857-892 p521_schnorr_verify_equation: branches only on R_eff/P infinity, e == 0 and the half-GCD result; main path 'p521_scalar_mul(&w, &v, s); p521_scalar_negate(&w, &w);' (L870-871); fallback 'p521_ecmult(&rj, &pj, &neg_e, s);' (L885)."
prior_art: "Checked git grep over findings and graveyard for the record ID (none besides the record), gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate). FND-108611 is a prior finding on this target's ecmult code; this finding corrects a wrong-function citation about how verification treats s."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "431-446"
    symbol: "secp521r1_ecdsa_signature_normalize (the lines the record cites)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L431-L446"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "857-892"
    symbol: "p521_schnorr_verify_equation"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L857-L892"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "522-544"
    symbol: "p521_scalar_negate and p521_scalar_cond_negate"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L522-L544"
evidence_receipts:
  - claim: "The cited lines are inside secp521r1_ecdsa_signature_normalize, which branches on is_high(s) and negates s."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "p521_schnorr_verify_equation has no branch on s and never negates s; it negates the product v * s unconditionally."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "cond_negate negates via a masked negate and cmov, maps 0 to 0, and returns 1 for flag 0 and -1 for flag 1."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading; compiled code was not examined."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-083662"
    note: "The record whose citation this finding corrects."
  - type: "cites"
    target: "FND-108611"
    note: "Prior finding on this target's ecmult code."
follow_ups:
  - title: "Does the exhaustive-order p521_scalar_cond_negate match the production one on every scalar of each small group?"
    question: "The test-only p521_scalar_cond_negate in p521/src/scalar_low_impl.h L142-149 branches on flag and negates in place, while the production version (scalar_impl.h L537-544) uses negate plus cmov. For every scalar r of each exhaustive test order and flag 0 and 1, do both leave the same r and return the same sign (1 or -1), including r = 0, and does any test compare them, given that exhaustive tests only ever run the test-only version?"
    why: "Exhaustive tests validate callers of cond_negate against a different implementation than production uses; a divergence would be invisible to them."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does any test check p521_scalar_negate against an independent n - a for a = 1, n - 1 and a top-limb-only scalar?"
    question: "p521_scalar_negate (p521/src/scalar_impl.h L522-535) computes (n - a) limb by limb with a borrow chain and masks the result to zero when a is zero. Does any test in p521/src/tests.c compare its output, for a = 1, a = n - 1, a = 2^512 (only the top limb set) and a random scalar, with n - a computed from the constant n independently (for example by byte vectors), rather than only checking a + (-a) == 0?"
    why: "A round-trip check a + (-a) == 0 can pass when negate and add share a wrong constant; an independent expected value catches that."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the conditional scalar negation in libsecp521r1 explains why only one production caller uses it. It says "Schnorr verification at p521/src/p521_impl.h:438-441 uses an explicit branch on the public s instead", and pins those lines under that description.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. Lines 438-441 of p521_impl.h are inside the ECDSA function that normalises a signature to low-S (lines 431-446): it checks whether s is high and, if so, negates it. Schnorr verification is a different function (lines 857-892). It never branches on s and never negates s; it negates the product of s and another scalar unconditionally.

## Does it matter

The library is unaffected and the record's conclusion about the negation function holds. A reader would wrongly believe Schnorr verification branches on s.

## What would fix it

Name the cited lines as the ECDSA normalisation function, and drop the statement about Schnorr verification.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-083662 (merged):
- L55, pin symbol: "Schnorr verify uses a plain branch on public s instead of cond_negate" for `p521_impl.h` L438-441.
- L147: "Schnorr verification at `p521/src/p521_impl.h:438-441` uses an explicit branch on the public `s` instead, and the
  variable-time `p521_ecmult`/wNAF paths ...".

### What the source has

`p521/src/p521_impl.h` (blob `96863a2c`):

- **The lines the record cites.** L431-446 are `secp521r1_ecdsa_signature_normalize`. L438 is
  `ret = p521_scalar_is_high(&s);`, and L440-442 are `if (ret) { p521_scalar_negate(&s, &s); }`. This is ECDSA
  low-S normalisation, which is outside this review's scope.
- **Schnorr verification.** `p521_schnorr_verify_equation` is at L857-892.
  - It branches on R or P being infinity, on `e` being zero, and on the half-GCD result.
  - Main path: `p521_scalar_mul(&w, &v, s); p521_scalar_negate(&w, &w);` (L870-871), then the Antipa multiply.
  - Fallback path: `p521_ecmult(&rj, &pj, &neg_e, s)` (L885), with `s` unchanged.
  - Nowhere does it test the value of `s` or negate it.

### The task question

The task asks whether `p521_scalar_cond_negate` keeps a == 0 unchanged and returns the expected sign factor.
`p521/src/scalar_impl.h` (blob `8278df4b`):
- **Zero input.** `p521_scalar_negate` (L522 onward) builds `mask = -(uint64_t)!is_zero(a)` and writes
  `(n - a) & mask`, so `-0 = 0`.
- **Selection.** `p521_scalar_cond_negate` (L537-544) computes `neg = -r` and does `p521_scalar_cmov(r, &neg, flag)`.
  With `r = 0`, both choices are 0, so r stays 0.
- **Return value.** It returns `2 * (flag == 0) - 1`, which is 1 for flag 0 and -1 for flag 1.
- **Test-only variant.** The branching variant in `scalar_low_impl.h` L142-149 is compiled only for the exhaustive
  test order, as the record says.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the citation while auditing merged
records. I re-read the pinned blobs myself. No upstream or contributor code was run.
