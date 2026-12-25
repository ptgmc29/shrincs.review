---
id: "FND-129886"
type: "finding"
title: "HD key-access review cites out-of-bounds lines 257-357 in 356-line hd/main_impl.h"
summary: "An archived libsecp521r1 HD-key review cites p521/src/modules/hd/main_impl.h lines 257-357 in its source pin, but the file ends at line 356 and line 357 does not exist."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099725"
lease: "LSE-144518"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-077371 pins p521/src/modules/hd/main_impl.h lines 257-357 (line 42), exceeding the 356-line file length where #endif sits at line 356."
targets:
  - "IMP-ext-libsecp521r1"
  - "GRV-077371"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "81-93"
    symbol: "p521_hd_validate_xpriv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L81-L93"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "257-356"
    symbol: "secp521r1_hd_xpriv_parse"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L257-L356"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-077371"
    note: "Archived null-result record containing the out-of-bounds p521/src/modules/hd/main_impl.h lines 257-357 pin."
  - type: "cites"
    target: "GRV-072889"
    note: "Prior libsecp521r1 implementation review record."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Direct line count of p521/src/modules/hd/main_impl.h (blob 31370d670de098ffc26d7814324f28f8257b9b87) confirms 356 total lines, making GRV-077371's lines 257-357 pin (line 42) out of bounds. Separately, secp521r1_hd_xpriv_parse (lines 306-326) delegates to p521_hd_validate_xpriv -> p521_scalar_set_b66_seckey (line 92), rejecting 0, >= n, and any nonzero upper 7 bits of byte 0."
prior_art: "Checked upstream/main findings, all open PRs, and MCP duplicate_check; no existing finding reports the out-of-bounds lines 257-357 pin in GRV-077371."
severity_argument: "Informational record discrepancy: secp521r1_hd_xpriv_parse properly rejects invalid scalars (0, >= n, and nonzero top bits > 0x01) and scrubs temporaries on failure, so there is no code defect, only a past-EOF line citation in the archived record."
evidence_receipts:
  - claim: "p521/src/modules/hd/main_impl.h has 356 total lines at commit 5576d1da, so line 357 cited in GRV-077371 does not exist."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "secp521r1_hd_xpriv_parse (lines 306-326) calls p521_hd_validate_xpriv (lines 81-93), which validates the 66-byte secret scalar via p521_scalar_set_b66_seckey (rejecting 0, >= n, and top-byte bits > 0x01)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static source verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Does p521_hd_validate_xpriv check parent fingerprint and child index when depth > 0?"
    question: "In p521/src/modules/hd/main_impl.h lines 81-93, p521_hd_validate_xpriv enforces 8 zero bytes at offset 8..15 when depth == 0 (xpriv->data[7] == 0) but does not constrain bytes 8..15 when depth > 0. Verify whether BIP32-style P-521 HD semantics require any additional header check on non-root extended private keys."
    why: "Clarifies exact header validation rules accepted by secp521r1_hd_xpriv_parse."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_hd_xpriv_parse scrub *xpriv if in146 == NULL triggers ARG_CHECK?"
    question: "In p521/src/modules/hd/main_impl.h lines 311-313, secp521r1_hd_xpriv_parse calls memset(xpriv, 0, sizeof(*xpriv)) before ARG_CHECK(in146 != NULL). Verify whether secp521r1_hd_xpub_parse follows the same output-zeroing order before ARG_CHECK(in146 != NULL)."
    why: "Confirms consistent defensive output zeroing across both 146-byte HD parser functions."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` HD key review record, the source reference at line 42 cites `p521/src/modules/hd/main_impl.h` lines 257-357.

## The issue

This finding is about the archived `libsecp521r1` HD key review record, not a bug in the C library itself. The file `p521/src/modules/hd/main_impl.h` has only 356 lines in total; line 357 does not exist.

## Does it matter

Impact is informational only. The HD private-key parser `secp521r1_hd_xpriv_parse` properly validates the 66-byte secret scalar via `p521_scalar_set_b66_seckey` (rejecting zero, values at or above the curve order, and any nonzero upper 7 bits in byte 0) and scrubs temporary copies on every exit. However, citing an out-of-bounds line breaks automated range lookups on the archived review.

## What would fix it

Update the `p521/src/modules/hd/main_impl.h` line range in the archived review record from lines 257-357 to lines 257-356.

## Words I introduce

None. All terms come directly from `p521/src/modules/hd/main_impl.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-099725` (`secp521r1_hd_xpriv_parse` Scalar Rejection)

Inspecting `p521/src/modules/hd/main_impl.h` lines 81-93 and 306-326 (commit `5576d1da62415864b2046e0e208ad63f89d95258`, blob `31370d670de098ffc26d7814324f28f8257b9b87`) confirms **yes**:

- `secp521r1_hd_xpriv_parse` (lines 306-326) copies the 146-byte input into `tmp` and invokes `p521_hd_validate_xpriv(&tmp, &d)` (line 315).
- `p521_hd_validate_xpriv` checks the 7-byte private header (`'P','5','2','1', 0x04, 0x01, 0x00`), checks 8 zero bytes for `depth == 0`, and calls `p521_scalar_set_b66_seckey(d, xpriv->data + 80)` at line 92.
- `p521_scalar_set_b66_seckey` rejects `0`, any value `>= n`, and any nonzero bits 7..1 of byte 0 (`> 0x01`, which sets `hi = w[8] >> 9 != 0` and flags overflow). On failure, lines 318-320 explicitly clear `tmp` and `d` and return `0` with `*xpriv` zeroed.

### 2. Objective Discrepancy in `GRV-077371`

`graveyard/GRV-077371.md` line 42 cites `p521/src/modules/hd/main_impl.h` lines `257-357`. Direct line count of `p521/src/modules/hd/main_impl.h` (blob `31370d670de098ffc26d7814324f28f8257b9b87`) confirms **356 lines total**; line 357 does not exist.
