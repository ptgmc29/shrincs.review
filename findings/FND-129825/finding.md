---
id: "FND-129825"
type: "finding"
title: "silentpayments_recipient_create_output_pubkey"
summary: "GRV-072205 line 176 attributes p521/src/modules/silentpayments/main_impl.h line 581 to secp521r1_silentpayments_recipient_create_output_pubkey. No such function exists anywhere in libsecp521r1; line 581 lies inside secp521r1_silentpayments_recipient_scan_outputs (L519)."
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
task: "TASK-932011"
lease: "LSE-144460"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Nonexistent C public API function name cited in the body of a merged graveyard record against pinned libsecp521r1 source; no C runtime defect is claimed."
claim: "Merged graveyard record GRV-072205 line 176 attributes p521/src/modules/silentpayments/main_impl.h line 581 to a nonexistent function secp521r1_silentpayments_recipient_create_output_pubkey, whereas line 581 actually resides inside secp521r1_silentpayments_recipient_scan_outputs (defined at line 519)."
targets:
  - "GRV-072205"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "A repository-wide whole-word search for secp521r1_silentpayments_recipient_create_output_pubkey at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches. In p521/src/modules/silentpayments/main_impl.h (blob 6c109d312c71c08a3f45acb6a9fe7493c84b7fb6), line 581 (if (p521_fe_is_zero(&prevouts_pubkey_sum_ge.y) || !p521_ge_is_valid_var(&prevouts_pubkey_sum_ge))) is inside secp521r1_silentpayments_recipient_scan_outputs, defined at line 519."
finder_confidence: 0.99
prior_art: "Differs from FND-106428 and prior libsecp521r1 findings, which examine C implementation behavior rather than the nonexistent secp521r1_silentpayments_recipient_create_output_pubkey name in GRV-072205."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "519-585"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs (encloses L581; create_output_pubkey does not exist)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L519-L585"
evidence_receipts:
  - claim: "secp521r1_silentpayments_recipient_create_output_pubkey does not exist; silentpayments/main_impl.h:581 is inside secp521r1_silentpayments_recipient_scan_outputs."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static repository-wide symbol search and source inspection at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-072205"
    note: "Merged graveyard record citing nonexistent secp521r1_silentpayments_recipient_create_output_pubkey at line 176."
---

## What the text says

Line 176 of the merged null-result note on field zero-check callers attributes line 581 of `p521/src/modules/silentpayments/main_impl.h` to `secp521r1_silentpayments_recipient_create_output_pubkey`.

## The issue

This discrepancy concerns a merged review note about the libsecp521r1 C implementation, not a flaw in the SHRINCS scheme itself. No function named `secp521r1_silentpayments_recipient_create_output_pubkey` exists anywhere in the libsecp521r1 repository. In `p521/src/modules/silentpayments/main_impl.h`, line 581 (`if (p521_fe_is_zero(&prevouts_pubkey_sum_ge.y) || !p521_ge_is_valid_var(&prevouts_pubkey_sum_ge))`) is inside `secp521r1_silentpayments_recipient_scan_outputs`, which begins at line 519.

## Does it matter

Attributing a call site in the Silent Payments scanner to a nonexistent public API name breaks exact symbol search and mislabels the caller inventory.

## What would fix it

Replace `secp521r1_silentpayments_recipient_create_output_pubkey` on line 176 of the record with `secp521r1_silentpayments_recipient_scan_outputs`.

## Words I introduce

None.

## Detailed Evidence

Direct inspection of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. **`GRV-072205` line 176:**
   `p521/src/modules/silentpayments/main_impl.h:305 (p521_sp_label_load) and L581 (secp521r1_silentpayments_recipient_create_output_pubkey / prevouts loader)`

2. **Actual source in `p521/src/modules/silentpayments/main_impl.h` (blob `6c109d312c71c08a3f45acb6a9fe7493c84b7fb6`):**
   - `git grep -w secp521r1_silentpayments_recipient_create_output_pubkey` returns zero matches across the entire repository.
   - Line 519: `int secp521r1_silentpayments_recipient_scan_outputs(...)`
   - Line 581: `if (p521_fe_is_zero(&prevouts_pubkey_sum_ge.y) || !p521_ge_is_valid_var(&prevouts_pubkey_sum_ge)) {`
