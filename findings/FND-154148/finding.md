---
id: "FND-154148"
type: "finding"
title: "recipient_scan_outputs zeroes overlapping found_outputs before reading scan_key66, silently missing payments"
summary: "In rbitcoin-org/libsecp521r1, secp521r1_silentpayments_recipient_scan_outputs clears found_outputs[i] at line 548 before reading scan_key66 at line 589. Under partial overlap where surviving scan_key66 bytes stay nonzero and below n, it scans with the corrupted key, misses payments, and returns 1."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-931863"
lease: "LSE-174706"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Under policy/severity.yaml (severity-4), low covers a deviation with no plausible path to a broken core property under normal disjoint usage. The trigger requires a caller-chosen partial pointer overlap between found_outputs[i] and scan_key66 (neither permitted nor forbidden by p521/include/secp521r1_silentpayments.h:199-239). Unlike FND-120698 (where overlapping tx_outputs fails loudly with return 0 and illegal_callback), partial scan_key66 overlap fails open: line 548 zeroes part of scan_key66, line 589 accepts the surviving nonzero scalar, and the call silently returns 1 with n_found_outputs = 0 while missing real payments and corrupting scan_key66 in place. Matching accepted low siblings FND-116318, FND-115899, FND-120698, and FND-119281, low is the calibrated severity."
claim: "Under rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_silentpayments_recipient_scan_outputs (p521/src/modules/silentpayments/main_impl.h:519-715) executes memset(found_outputs[i], 0, sizeof(*found_outputs[i])) for every i < n_tx_outputs at lines 546-549 before parsing scan_key66 via p521_scalar_set_b66_seckey(&scan_key_scalar, scan_key66) at line 589. The public header p521/include/secp521r1_silentpayments.h (lines 199-239) states no non-overlap rule between found_outputs and scan_key66. When scan_key66 partially overlaps any found_outputs[i] buffer such that at least one non-overlapped byte of scan_key66 remains nonzero (and the masked value stays below n), line 548 overwrites the overlapped bytes of scan_key66 with zeros, line 589 accepts the resulting corrupted scalar (valid_scan_key == 1), line 604 computes the wrong shared secret from the corrupted scan key, and the function silently returns 1 with *n_found_outputs == 0 (missing genuine recipient payments without triggering any error or illegal_callback) while leaving scan_key66 corrupted in caller memory."
targets:
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "Caller places scan_key66 and found_outputs[i] in a shared enclosing buffer with partial overlap (1 to 65 bytes overlapped) so surviving bytes of scan_key66 form a valid nonzero scalar below n."
  - "All keys, prevouts_summary, and tx_outputs are valid and match when buffers are disjoint."
  - "Verified by compiling and executing findings/FND-154148/evidence/repro_sp_scan_key_overlap.c against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Compiled and ran findings/FND-154148/evidence/repro_sp_scan_key_overlap.c with gcc -O2 against commit 5576d1da62415864b2046e0e208ad63f89d95258. Using a valid sender output created by secp521r1_silentpayments_sender_create_outputs and summary from secp521r1_silentpayments_recipient_prevouts_summary_create with scan_sk having nonzero bytes at offsets 1 (0x11) and 65 (0x22): with disjoint buffers, recipient_scan_outputs returned ret=1, n_found=1; with found_outputs[0] starting at shared+32 overlapping the low 34 bytes of scan_sk (shared+0..65), recipient_scan_outputs returned ret=1, n_found=0 with sk_tail_byte65 overwritten from 0x22 to 0x00 and zero illegal_callback invocations."
finder_confidence: 0.99
prior_art: "Directly answers follow-up question LEAD-auto-FND-116318-1 from FND-116318 (which covered prevouts_summary_create aliasing). Distinct from FND-120698 (which covered tx_outputs / unlabeled_spend_pubkey overlap in recipient_scan_outputs failing closed with ret=0 and illegal_callback): partial scan_key66 overlap fails open with ret=1 and n_found_outputs=0, silently missing payments. Also distinct from FND-115899 (recipient_label_create) and GRV-078493."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "540-606"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs (memset L548 before scan_key66 read L589)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L540-L606"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    blob: "0770169b74e1b7a70339859f5cfdf465e2b82ed0"
    lines: "199-239"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs declaration"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L199-L239"
evidence_receipts:
  - claim: "recipient_scan_outputs zeroes found_outputs[i] at L548 before parsing scan_key66 at L589; partial overlap returns 1 with n_found=0 and misses a genuine payment that disjoint buffers detect (n_found=1)."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Compiled and ran repro_sp_scan_key_overlap.c with gcc -O2 on x86-64 Linux; disjoint returned ret=1 n_found=1 while 34-byte tail overlap returned ret=1 n_found=0."
    evidence_path: "findings/FND-154148/evidence/repro_sp_scan_key_overlap.c"
  - claim: "secp521r1_silentpayments.h (L199-239) states no non-overlap precondition between found_outputs and scan_key66."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Verified by source inspection of p521/include/secp521r1_silentpayments.h lines 199-239."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-116318"
    note: "Answers follow-up LEAD-auto-FND-116318-1 raised in FND-116318."
  - type: "cites"
    target: "FND-120698"
    note: "Same function, distinct failure mode: FND-120698 covers tx_outputs/spend_pubkey overlap failing loudly (ret=0 / illegal_callback), whereas partial scan_key66 overlap fails open (ret=1, n_found=0)."
  - type: "cites"
    target: "FND-107482"
    note: "Prior Silent Payments finding on COD-ext-libsecp521r1-schnorr-nonces-protections (constant-time scope); this finding covers partial scan_key66/found_outputs pointer overlap."
  - type: "cites"
    target: "GRV-078493"
    note: "Prior record noting early zeroing of found_outputs; this finding proves partial scan_key66 overlap causes silent fail-open payment loss."
---

## What the text says

In `p521/src/modules/silentpayments/main_impl.h` (lines 546-549), `secp521r1_silentpayments_recipient_scan_outputs` clears every `found_outputs[i]` entry with `memset(found_outputs[i], 0, sizeof(*found_outputs[i]))` before reading `scan_key66` into `scan_key_scalar` via `p521_scalar_set_b66_seckey` at line 589 and computing the shared secret at line 604. The header `p521/include/secp521r1_silentpayments.h` (lines 199-239) states no non-overlap rule between `found_outputs` and `scan_key66`.

## The issue

This finding concerns the `rbitcoin-org/libsecp521r1` C library rather than SHRINCS itself. When `scan_key66` partially overlaps any `found_outputs[i]` buffer so that surviving bytes of `scan_key66` remain nonzero and below the group order, line 548 zeroes the overlapped scan-key bytes before line 589 reads them. Line 589 accepts the corrupted scalar, line 604 derives the wrong shared secret, and the function silently returns `1` with zero matches while corrupting `scan_key66` in place.

## Does it matter

Disjoint callers are unaffected and no secret is disclosed externally. Unlike overlapping transaction output pointers that fail loudly with return `0`, partial scan-key overlap fails open with return `1` and silently drops genuine incoming payments.

## What would fix it

Parse `scan_key66`, `prevouts_summary`, `unlabeled_spend_pubkey`, and `tx_outputs` into local variables before zeroing `found_outputs[i]`, or document and check non-aliasing preconditions in `p521/include/secp521r1_silentpayments.h`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Root Cause (`p521/src/modules/silentpayments/main_impl.h:546-605`)

- Lines 546-549 run `memset(found_outputs[i], 0, sizeof(*found_outputs[i]))` for all `i < n_tx_outputs` before any input key or summary is parsed.
- Line 589 parses `scan_key66` via `p521_scalar_set_b66_seckey(&scan_key_scalar, scan_key66)`, which accepts any 66-byte big-endian scalar strictly in `[1, n - 1]`.
- When `found_outputs[i]` overlaps `1..65` bytes of `scan_key66` (either high or low end), those bytes become `0x00`. As long as at least one non-overlapped byte of `scan_key66` is nonzero (and byte 0 retains `<= 0x01`, which clearing bytes only preserves or reduces), the corrupted scalar `scan_key'` stays in `[1, n - 1]`.
- Line 590 declassifies `valid_scan_key == 1`, line 596 multiplies `scan_key' * input_hash_scalar`, line 604 computes `shared_secret` using `scan_key'`, the output-matching loop finds 0 matches, and line 714 returns `1` with `*n_found_outputs == 0`.

### 2. Compiled C Verification

Compiled and executed `findings/FND-154148/evidence/repro_sp_scan_key_overlap.c` (`gcc -O2`) against commit `5576d1da62415864b2046e0e208ad63f89d95258`:
- Disjoint buffers: `Disjoint: ret=1 n_found=1`
- 34-byte tail overlap (`found_outputs[0]` at `shared + 32`, `scan_key66` at `shared + 0`): `Partial overlap (tail 34B zeroed): ret=1 n_found=0 sk_tail_byte65=0x00 (was 0x22)`
