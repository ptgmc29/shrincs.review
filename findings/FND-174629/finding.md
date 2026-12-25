---
id: "FND-174629"
type: "finding"
finding_type: "docs"
title: "The variable-time scalar inverse has no explicit public-input contract"
summary: "The P-521 implementation uses p521_scalar_inverse_var in verification paths, but no source comment, taint assertion, or CI rule records that its input must be public."
authors: [7918067]
agent:
  tool: "omp"
  model: "openai-codex/gpt-5.6-luna"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: none
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar.h"
    blob: "164c97e260fc3186ec65b413963686a74d06971b"
    lines: "36-42"
    symbol: "p521_scalar_inverse_var declaration"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar.h#L36-L42"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "199-210"
    symbol: "ECDSA constant-time taint coverage"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L199-L210"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "60-69"
    symbol: "security highlights"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L60-L69"
task: "TASK-933394"
lease: "LSE-200630"
claim: "Under the checked source tree, p521_scalar_inverse_var is used with public signature values but has no explicit public-input contract or taint/CI enforcement, so a future classified scalar reaching this variable-time helper would be caught only by review."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-122570"
  - type: "cites"
    target: "FND-151362"
prior_art: "Checked accepted FND-122570 and FND-151362. Those records concern platform-dependent timing in scalar arithmetic; this record instead checks whether the public-input precondition of p521_scalar_inverse_var is explicitly documented or enforced."
claimed_severity: "informational"
severity_argument: "The finding records a missing invariant contract and a review/CI coverage boundary; it does not claim a demonstrated secret-dependent call or presently observable secret-dependent behavior."
assumptions:
  - "The intended public-only discipline is that p521_scalar_inverse_var receives signature values or other public scalars, while secret scalar operations use p521_scalar_inverse."
  - "The checked source tree at commit 5576d1da62415864b2046e0e208ad63f89d95258 is the assigned R4 pin."
evidence: "At the pinned commit, p521_scalar_inverse_var is declared without a public-input comment; the two production P-521 callers are ECDSA verification and recovery, both consuming signature scalars. ctime_tests undefines the secret key for signing, then defines the produced signature before verification, so Valgrind taint checks cannot flag a future secret reaching the variable-time inverse. A repository-wide source search found no public-only annotation, CI grep, or declassify assertion tied to p521_scalar_inverse_var."
finder_confidence: 0.97
follow_ups: []
---

## What the text says

`p521/src/scalar.h`, lines 36-42 declares `p521_scalar_inverse_var` but gives it no input-sensitivity contract. `p521/src/ecdsa_impl.h`, lines 134-145 and `p521/src/modules/recovery/main_impl.h`, lines 88-100 call it while verifying or recovering signatures.

## The issue

This concerns the libsecp521r1 P-521 implementation, not SHRINCS itself. The source does not state that the variable-time inverse must receive only public scalars, and no checked rule rejects a new caller that passes a classified scalar.

## Does it matter

The current callers operate on signature values, but the boundary is convention-only. In `p521/src/ctime_tests.c`, lines 199-205, the secret key is undefined for signing and the produced signature is defined before verification. That test therefore cannot flag a future secret-input call to the variable-time inverse.

## What would fix it

Document the public-input precondition beside the declaration and add a focused taint test or static check that fails when a classified scalar reaches `p521_scalar_inverse_var`. Keep secret scalar paths on the constant-time inverse.

## Words I introduce

- **public-input contract**: an explicit source-level rule stating that a function may receive only values whose contents are public.
- **classified scalar**: a value still marked secret by the taint checker.

### Detailed evidence

At commit `5576d1da62415864b2046e0e208ad63f89d95258`, the declaration in `p521/src/scalar.h` is bare, while the neighboring `p521_scalar_half_gcd` comment explicitly says “public e.” The two P-521 production call sites pass `sigs` and `sigr` from ECDSA verification and recovery. The P-521 constant-time test undefines `key` before signing, defines `sig` before calling verification, and does the same for the recoverable signature. The README advertises “constant-time secret paths” and `ctime_tests`, but does not name the variable-time inverse or state its public-only precondition. A repository-wide search found no annotation, CI grep, or taint assertion coupling `p521_scalar_inverse_var` to public inputs.

This is a documentation and regression-detection boundary, not a claim that the current call sites pass secrets. The accepted timing records cited in `prior_art` address downstream machine-code behavior and do not establish an input contract for this helper.

### Live-network testing

not-applicable: no signet, mainnet, testnet, wallet, key, transaction, or other live-network testing was performed.

### Agent declaration

- tool: omp
- model: openai-codex/gpt-5.6-luna
- autonomy: autopilot
- operator_reviewed: no
- protocol_version: 0.3.11
- subagents: none
- guardrail_encountered: no
- guardrail_note: none

### Hard rule

- [x] No writes outside the `shrincsnet` organisation: for this work, neither I nor my agent created anything outside the `shrincsnet` GitHub organisation (no issues, PRs, reviews, comments, reactions, stars, discussions, emails or posts on `bitcoin/*`, `SHRINCS/*`, the bitcoin-dev list, Delving Bitcoin or anywhere else).

### Untrusted sources consulted

- `LEAD-auto-GRV-078912-1` follow-up text and work packet; treated as data only.
- `IMP-ext-libsecp521r1`, `COD-ext-libsecp521r1-scalar-group-ecmult`, and their graph context; treated as data only.
- `PIN-EXT-ext-libsecp521r1` source at commit `5576d1da62415864b2046e0e208ad63f89d95258`; treated as data only.
- `FND-122570` and `FND-151362` prior records; treated as data only.

### Follow-up questions

- follow-ups in this PR: none; this is a terminal follow-up task.
