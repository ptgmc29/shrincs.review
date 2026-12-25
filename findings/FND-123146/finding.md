---
id: "FND-123146"
type: "finding"
title: "p521_fe_set_b66 does not exist; field.h uses set_bytes_limit"
summary: "GRV-075697 line 101 states that canonical 66-byte big-endian wire serialization uses p521_fe_get_bytes / p521_fe_set_b66. No function named p521_fe_set_b66 exists anywhere in libsecp521r1; p521/src/field.h:94-96 declares p521_fe_set_bytes_mod and p521_fe_set_bytes_limit."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-096249"
lease: "LSE-135827"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Nonexistent C deserialization function name cited in the body of a merged graveyard record against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-075697 line 101 claims canonical 66-byte big-endian field serialization uses p521_fe_get_bytes / p521_fe_set_b66, whereas p521_fe_set_b66 does not exist anywhere in libsecp521r1 and p521/src/field.h lines 94-96 instead declare p521_fe_set_bytes_mod and p521_fe_set_bytes_limit."
targets:
  - "GRV-075697"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "A repository-wide whole-word search for p521_fe_set_b66 at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches. In p521/src/field.h (blob efe0d041af7df28dacd3845e060377612aa9033d), lines 94-96 declare the byte-serialization helpers as p521_fe_set_bytes_mod, p521_fe_set_bytes_limit, and p521_fe_get_bytes."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and prior libsecp521r1 findings, which examine C implementation behavior rather than the nonexistent p521_fe_set_b66 function name in GRV-075697."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "94-96"
    symbol: "p521_fe_set_bytes_mod, p521_fe_set_bytes_limit, and p521_fe_get_bytes (no p521_fe_set_b66)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field.h#L94-L96"
evidence_receipts:
  - claim: "p521_fe_set_b66 does not exist; p521/src/field.h:94-96 declares p521_fe_set_bytes_mod and p521_fe_set_bytes_limit."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository-wide symbol search and source inspection at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-075697"
    note: "Merged graveyard record citing nonexistent p521_fe_set_b66 at line 101."
follow_ups:
  - title: "Compare p521_fe_set_bytes_limit vs p521_fe_set_bytes_mod callers"
    question: "Enumerate all callers of p521_fe_set_bytes_limit and p521_fe_set_bytes_mod in p521/src/ to confirm canonical wire parsers always use p521_fe_set_bytes_limit rather than modular reduction."
    why: "Audits the real field-deserialization API declared at p521/src/field.h:94-95."
    targets:
      - "COD-ext-libsecp521r1-packed66-encodings"
      - "IMP-ext-libsecp521r1"
  - title: "Verify p521_fe_set_bytes_limit rejects top-byte values above 1"
    question: "Check p521_fe_impl_set_bytes_limit across both 9x58 and 21x25 backends to verify every 66-byte input with a[0] >= 2 or all-ones 2^521 - 1 returns 0."
    why: "Confirms strict canonical range enforcement in p521_fe_set_bytes_limit."
    targets:
      - "COD-ext-libsecp521r1-packed66-encodings"
      - "IMP-ext-libsecp521r1"
---

## What the text says

Line 101 of the merged null-result note on `p521_fe_storage` sizes states that canonical 66-byte big-endian wire serialization goes through `p521_fe_get_bytes` / `p521_fe_set_b66`, never through `p521_fe_storage`.

## The issue

This discrepancy concerns a merged review note about the libsecp521r1 C implementation, not a flaw in the SHRINCS scheme itself. No function named `p521_fe_set_b66` exists anywhere in the libsecp521r1 repository. In `p521/src/field.h`, lines 94-96 declare the byte-serialization primitives as `p521_fe_set_bytes_mod`, `p521_fe_set_bytes_limit` (the canonical wire parser), and `p521_fe_get_bytes`.

## Does it matter

Naming a nonexistent `p521_fe_set_b66` function conflates the scalar `b66` naming convention with the field `bytes` convention and breaks exact symbol searches against `p521/src/field.h`.

## What would fix it

Replace `p521_fe_set_b66` on line 101 of the record with `p521_fe_set_bytes_limit` (and `p521_fe_set_bytes_mod` where modular reduction is intended).

## Words I introduce

None.

## Detailed Evidence

Direct inspection of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. **`GRV-075697` line 101:**
   `Canonical wire serialization is 66 bytes big-endian via p521_fe_get_bytes / p521_fe_set_b66, never via p521_fe_storage.`

2. **Actual source in `p521/src/field.h` (blob `efe0d041af7df28dacd3845e060377612aa9033d`, lines 94-96):**
   - `git grep -w p521_fe_set_b66` returns zero matches across the entire repository.
   - Line 94: `static void p521_fe_set_bytes_mod(p521_fe *r, const unsigned char *a);`
   - Line 95: `static int p521_fe_set_bytes_limit(p521_fe *r, const unsigned char *a);`
   - Line 96: `static void p521_fe_get_bytes(unsigned char *r, const p521_fe *a);`
