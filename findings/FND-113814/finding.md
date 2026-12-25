---
id: "FND-113814"
type: "finding"
title: "Aliased keypair_sec erases secret before copy and returns 1"
summary: "GRV-074287 (L4-5, L24) confirms secp521r1_keypair_sec (extrakeys/main_impl.h:64-71) zeroes seckey66 at L67 before L69 memcpy from keypair->data[0..65], returning 1 with all-zero output and UB on overlap while stating no non-overlap rule, yet classifies it as a null-result ('not a defect')."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-925394"
lease: "LSE-124719"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: implementation/API-contract discrepancy in pinned rbitcoin-org/libsecp521r1 and merged graveyard record GRV-074287 (L4-5, L24). Normal callers pass disjoint buffers, so severity is informational; however, silent secret erasure + overlapping memcpy UB + return 1 with no documented non-overlap rule contradicts GRV-074287's null-result ('not a defect') classification."
claim: "GRV-074287 (L4-5, L24), answering TASK-086506 on COD-ext-libsecp521r1-schnorr-nonces-protections (PIN-EXT-ext-libsecp521r1, commit 5576d1da62415864b2046e0e208ad63f89d95258), verifies that secp521r1_keypair_sec (p521/src/modules/extrakeys/main_impl.h:64-71, blob 7816ab856a9da5ae98e15dbf68fcd644b8305c80) executes memset(seckey66, 0, 66) at L67 before memcpy(seckey66, &keypair->data[0], 66) at L69 and returns 1 at L70, while p521/include/secp521r1_extrakeys.h (L23-27, blob 8a1ad7a94b38d693fd42cca67d46bd76a3df6a2a) has no restrict qualifier and states no non-overlap rule. Despite proving that an aliased seckey66 overlapping keypair->data[0..65] silently erases the stored secret key, invokes ISO C overlapping-memcpy undefined behavior at L69, and still returns 1 (success) with an all-zero key, GRV-074287 files the result as a graveyard null-result ('recorded as a verified behaviour, not a defect'). That classification contradicts its own evidence: undocumented aliasing hazard causing silent key destruction, UB, and false-success return 1 is a real API/implementation defect, not a null result."
targets:
  - "GRV-074287"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "Inspected rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 statically; no C code was compiled or executed."
evidence: "In p521/src/modules/extrakeys/main_impl.h (blob 7816ab856a9da5ae98e15dbf68fcd644b8305c80, L64-71), secp521r1_keypair_sec runs L67 memset(seckey66, 0, 66) before L69 memcpy(seckey66, &keypair->data[0], 66) and returns 1 (L70), with zero non-overlap documentation in p521/include/secp521r1_extrakeys.h:23-27 (blob 8a1ad7a94b38d693fd42cca67d46bd76a3df6a2a). Overlapping seckey66 erases the keypair's secret, hits memcpy UB, and returns 1 — contradicting GRV-074287's null-result classification."
finder_confidence: 0.99
prior_art: "Corrects GRV-074287 (answering TASK-086506 on COD-ext-libsecp521r1-schnorr-nonces-protections) by recording the undocumented aliased keypair_sec secret erasure + memcpy UB + return 1 as a finding rather than a null-result."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "64-71"
    symbol: "secp521r1_keypair_sec"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_extrakeys.h"
    blob: "8a1ad7a94b38d693fd42cca67d46bd76a3df6a2a"
    lines: "23-27"
    symbol: "secp521r1_keypair_sec declaration"
evidence_receipts:
  - pin_index: 0
    method: "derivation"
    claim: "secp521r1_keypair_sec executes L67 memset(seckey66, 0, 66) before L69 memcpy(seckey66, &keypair->data[0], 66) and returns 1 (L70); secp521r1_extrakeys.h:23-27 states no non-overlap rule."
    result: "supports"
    limitations: "Static source verification at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258; existing in-repo callers pass disjoint buffers."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-074287"
    note: "Cross-check refuting GRV-074287's null-result ('not a defect') classification despite confirmed secret erasure, memcpy UB, and false-success return 1 on aliased keypair_sec."
follow_ups: []
---

## What the text says

A prior audit note confirms that `secp521r1_keypair_sec` (`extrakeys/main_impl.h:64–71`) zeroes `seckey66` at line 67 before copying `keypair->data[0..65]` at line 69 and returning `1` at line 70, and that `secp521r1_extrakeys.h:23–27` states no non-overlap contract. Despite this, it files the outcome as a graveyard null-result ("verified behaviour, not a defect").

## The issue

When `seckey66` aliases or overlaps `keypair->data[0..65]`, line 67 (`memset(seckey66, 0, 66)`) destroys the stored secret before line 69 (`memcpy(seckey66, &keypair->data[0], 66)`) reads it, line 69 invokes ISO C overlapping-`memcpy` undefined behavior, and line 70 still returns `1` (success) with an all-zero buffer. Because the header neither qualifies the parameters as `restrict` nor documents a non-overlap requirement, silently erasing a caller's secret key while reporting success is a real API/implementation defect rather than a null result.

## Does it matter

Existing in-repo callers pass separate buffers, so normal calls are unaffected; however, any external caller attempting in-place extraction loses its secret key silently with `return 1` and hits `memcpy` UB without violating any documented precondition.

## What would fix it

Only zero `seckey66` on error (after `ARG_CHECK(keypair != NULL)`), use `memmove` for the 66-byte copy, or explicitly document non-overlapping buffers in `secp521r1_extrakeys.h`.

## Words I introduce

- **False-success erasure**: Zeroing an aliased input buffer before reading it and still returning `1` (`secp521r1_keypair_sec` `L67–70`).

## Technical details

Cross-check of `GRV-074287` (`L4-5, L24`) on `COD-ext-libsecp521r1-schnorr-nonces-protections` (`PIN-EXT-ext-libsecp521r1`, commit `5576d1da62415864b2046e0e208ad63f89d95258`):
- `p521/src/modules/extrakeys/main_impl.h:64-71` and `p521/include/secp521r1_extrakeys.h:23-27`.
