---
id: "FND-131154"
type: "finding"
title: "secp521r1_pubkey_create does not exist; real is secp521r1_ec_pubkey_create"
summary: "TASK-088188: an unreduced a>=n would flip p521_scalar_is_even (n is odd), but constructors maintain a<n and VERIFY enforces P521_SCALAR_VERIFY. Merged GRV-083357 L53 cites nonexistent secp521r1_pubkey_create (real: secp521r1_ec_pubkey_create at p521_impl.h:611)."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-088188"
lease: "LSE-145975"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects a nonexistent public API name cited in merged GRV-083357 without alleging a defect in libsecp521r1."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_scalar_is_even (p521/src/scalar_impl.h:505-508) tests (a->d[0] & 1ULL) == 0; because P-521 order n is odd, an unreduced a >= n would invert parity, but all scalar constructors maintain a < n and VERIFY builds check P521_SCALAR_VERIFY(a) at line 506. Merged GRV-083357 follow_ups line 53 cites a nonexistent API secp521r1_pubkey_create; repo-wide whole-word grep returns 0 matches, and p521/src/p521_impl.h:611 (header p521/include/secp521r1.h:289) defines secp521r1_ec_pubkey_create."
targets:
  - "GRV-083357"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Static read-only inspection of graveyard/GRV-083357.md on upstream/main and manifest-pinned blobs of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository C code was compiled or executed."
evidence: "Static read of scalar_impl.h:505-508 confirms LSB parity test with P521_SCALAR_VERIFY. Repo-wide git grep -w secp521r1_pubkey_create returns 0 matches; p521_impl.h:611 and secp521r1.h:289 define secp521r1_ec_pubkey_create."
finder_confidence: 0.99
prior_art: "Answers TASK-088188 and corrects merged GRV-083357 (2026-12-19). Extends prior COD-ext-libsecp521r1-scalar-group-ecmult work (FND-106430). Verified via git grep on upstream/main findings/, GitHub PR search for GRV-083357, and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "505-508"
    symbol: "p521_scalar_is_even"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L505-L508"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "611-626"
    symbol: "secp521r1_ec_pubkey_create"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L611-L626"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "289-294"
    symbol: "secp521r1_ec_pubkey_create"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L289-L294"
evidence_receipts:
  - claim: "p521_scalar_is_even (scalar_impl.h:505-508) checks (a->d[0] & 1ULL) == 0 after P521_SCALAR_VERIFY(a)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read of manifest-pinned blob 8278df4baf268279963cdadd4825db7f699ccb2d; no code built or run."
  - claim: "secp521r1_pubkey_create has 0 occurrences; p521_impl.h:611 and include/secp521r1.h:289 define secp521r1_ec_pubkey_create."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read and repo-wide grep at commit 5576d1da62415864b2046e0e208ad63f89d95258; no code built or run."
links:
  - type: "cites"
    target: "GRV-083357"
    note: "Target merged graveyard record corrected by this discrepancy"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "FND-106430"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult"
follow_ups:
  - title: "Does secp521r1_ec_pubkey_create clear seckey_scalar on both success and failure exits in p521_impl.h?"
    question: "In p521/src/p521_impl.h lines 600-630, verify whether secp521r1_ec_pubkey_create scrubs seckey_scalar and point p via p521_scalar_clear and p521_ge_clear on both valid and invalid seckey66 inputs."
    why: "Confirms secret scalar temporaries cannot remain on the stack after public key derivation."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_ec_pubkey_create zero the 132-byte pubkey buffer before validating seckey66 in p521_impl.h?"
    question: "In p521/src/p521_impl.h lines 611-626, confirm whether memset(pubkey, 0, sizeof(*pubkey)) runs unconditionally before secp521r1_ec_pubkey_create_helper so invalid secret keys always yield a zeroed output buffer."
    why: "Verifies fail-closed output clearing on rejected secret key inputs."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-packed66-encodings"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `p521/src/scalar_impl.h` lines 505-508, `p521_scalar_is_even` invokes `P521_SCALAR_VERIFY(a)` and returns `(int)((a->d[0] & 1ULL) == 0)`. Separately, an earlier review note on SEC 2 generator coordinates titles its second follow-up question `Does secp521r1_pubkey_create reject or handle an all-zero or >= n seckey before calling ecmult_gen?`.

## The issue

This report is about that earlier review note on `libsecp521r1`, not a bug in the C library. First, because P-521 order `n` is odd, an unreduced scalar `a >= n` would invert `p521_scalar_is_even`, but every scalar constructor reduces modulo `n` strictly and debug builds enforce `P521_SCALAR_VERIFY(a)`. Second, `secp521r1_pubkey_create` does not exist anywhere in `libsecp521r1`; the public key creation API in `p521/include/secp521r1.h` line 289 and `p521/src/p521_impl.h` line 611 is `secp521r1_ec_pubkey_create`.

## Does it matter

Yes, for review accuracy. Naming a nonexistent public API symbol `secp521r1_pubkey_create` in the follow-up title breaks symbol search and contradicts the very next line of that same note, which names `secp521r1_ec_pubkey_create`.

## What would fix it

Replace `secp521r1_pubkey_create` at line 53 of the review note with `secp521r1_ec_pubkey_create` (`p521/src/p521_impl.h:611`).

## Words I introduce

None.

## Detailed Analysis

### 1. Answer to TASK-088188 (`p521_scalar_is_even` and unreduced scalars)
- `p521_scalar_is_even` (`p521/src/scalar_impl.h:505-508`, blob `8278df4baf268279963cdadd4825db7f699ccb2d`) checks `P521_SCALAR_VERIFY(a);` and returns `(int)((a->d[0] & 1ULL) == 0);`.
- Because `n` is odd (`p521_sc_n[0] = 0xbb6fb71e91386409ULL`), `a` and `a - n` have opposite parity; an unreduced `a >= n` would therefore flip `p521_scalar_is_even` in non-VERIFY builds. All library scalar constructors (`p521_scalar_set_b66`, `p521_scalar_set_b66_wide`, `p521_scalar_add`, `p521_scalar_mul`, `p521_scalar_negate`) maintain `a < n` strictly.

### 2. Discrepancy in Merged `GRV-083357`
- `GRV-083357` `follow_ups[1].title` (line 53) states: `"Does secp521r1_pubkey_create reject or handle an all-zero or >= n seckey before calling ecmult_gen?"`.
- Whole-word `git grep -w secp521r1_pubkey_create` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns 0 matches.
- Manifest-pinned `p521/include/secp521r1.h:289` (blob `af846ba67a23e32a20e0dd7029c91af005a806dd`) and `p521/src/p521_impl.h:611` (blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`) define `int secp521r1_ec_pubkey_create(...)`.
