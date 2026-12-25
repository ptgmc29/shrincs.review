---
id: "FND-146144"
type: "finding"
title: "Null result misstates Silent Payments ARG_CHECK ordering and zeroing"
summary: "Confirms MIS-002934 on GRV-092448: L6, L24, L129, and L131 assert Silent Payments zeros every non-null output before validation; in fact ARG_CHECK exits at silentpayments/main_impl.h:177,179,182 and :541,545,547 precede or abort zeroing (previously filed in FND-108602 and FND-120108)."
authors: [12143774]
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
task: "TASK-938181"
lease: "LSE-166478"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Fits the informational row of policy/severity.yaml: confirms MIS-002934 by documenting concrete factual errors in merged null-result record GRV-092448 (TASK-088082), which misstates the relative order of ARG_CHECK exits and memset zeroing in both Silent Payments entry points, omits the scan zeroing contract (secp521r1_silentpayments.h:207-214), and omits accepted FND-108602 and FND-120108 while closing as claim-survived. No new library contract defect beyond FND-108602 and FND-120108 is claimed."
claim: "GRV-092448 (L6, L22 reason_code claim-survived, L24, L129, L131) falsely claims that explicit zeroing covers all documented Silent Payments failure outputs, that secp521r1_silentpayments_sender_create_outputs 'first zeros every non-null output pointer before continuing validation', and that secp521r1_silentpayments_recipient_scan_outputs 'zeros each found-output object before validating the array', while citing only secp521r1_silentpayments.h:55-64 (omitting L207-214) and omitting accepted FND-108602, FND-115175, and FND-120108. At pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1), both secp521r1_silentpayments.h:57-64 (sender: returns 0 on illegal argument; generated_outputs zeroed on error) and :207-214 (scan: returns 0 on invalid arguments; found_outputs zeroed on failure) promise zeroed outputs on error, while ARG_CHECK (p521/src/p521_impl.h:40-45) invokes ctx->illegal_callback and returns 0 without clearing outputs and secp521r1_context_set_illegal_callback (:223-231) permits returning callbacks (with secp521r1_context_preallocated_destroy at :208-213 clearing ecmult_gen_ctx without resetting illegal_callback). In p521/src/modules/silentpayments/main_impl.h:177-184, ARG_CHECK exits at L177 (is_built) and L179 (recipients != NULL) precede the zeroing loop at L181-184, and L182 (generated_outputs[i] != NULL) exits mid-loop before zeroing subsequent non-null entries (38/41 failing non-null-output states across n in 0..3 leave stale 0xAA buffers: L177=22, L179=11, L182=5). In main_impl.h:541-549, ARG_CHECK exits at L541 (n_found_outputs != NULL) and L545 (tx_outputs != NULL) precede the zeroing loop at L546-549, and L547 (found_outputs[i] != NULL) exits mid-loop before zeroing subsequent non-null entries (38/41 failing non-null-output states across n in 0..3 leave stale 0xAA buffers: L541=22, L545=11, L547=5). By contrast, recipient_prevouts_summary_create (L426-428) clears prevouts_summary at L427 immediately after its own NULL check (0/24 violations)."
targets:
  - "GRV-092448"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Verified read-only against merged graveyard/GRV-092448.md, findings/FND-108602/finding.md, findings/FND-120108/finding.md, and pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) via two independent clean-room stdlib python3 -I scripts; no C code was compiled or executed."
  - "The underlying library postcondition mismatches in sender_create_outputs and recipient_scan_outputs are already documented by accepted FND-108602 and FND-120108; this informational discrepancy specifically documents and corrects GRV-092448's false ordering/coverage assertions and claim-survived disposition."
evidence: "Two independent clean-room stdlib python3 -I scripts agree completely: (1) check_m1.py verifies commit 5576d1da62415864b2046e0e208ad63f89d95258 and all 5 pinned git blob SHAs (p521_impl.h 96863a2c, secp521r1_silentpayments.h 0770169b, silentpayments/main_impl.h 6c109d31, schnorrsig/main_impl.h 1388b9f9, scalar_impl.h 8278df4b), extracts exact ARG_CHECK/memset line ordering proving pre-loop ARG_CHECKs [177,178,179,180] and mid-loop 182 before memset 183 in sender_create_outputs plus pre-loop [541,544,545] and mid-loop 547 before memset 548 in recipient_scan_outputs (contrasted with L426->L427->L428 in recipient_prevouts_summary_create), and passes 7/7 exact line assertions and 5 omission checks on GRV-092448.md; (2) check_m2.py runs an exhaustive 72-state control-flow simulation over n in {0,1,2,3} for both functions under a returning illegal callback, proving 38/41 failing non-null-output states leave stale 0xAA bytes in sender_create_outputs ({L177:22, L179:11, L182:5}) and 38/41 in recipient_scan_outputs ({L541:22, L545:11, L547:5}) vs 0/24 in the prevouts control, with 6 minimal concrete witnesses."
finder_confidence: 0.99
prior_art: "Confirms MIS-002934 challenging GRV-092448 (TASK-088082). The underlying library postcondition mismatches are already covered by accepted FND-108602 (sender_create_outputs), FND-115175 (sender_create_outputs), and FND-120108 (recipient_scan_outputs), all omitted by GRV-092448. Checked upstream/main findings/ via git grep for GRV-092448 and ran MCP duplicate_check: 0 prior findings target GRV-092448."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "176-185"
    symbol: "secp521r1_silentpayments_sender_create_outputs"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L176-L185"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "540-555"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L540-L555"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    blob: "0770169b74e1b7a70339859f5cfdf465e2b82ed0"
    lines: "55-64"
    symbol: "secp521r1_silentpayments_sender_create_outputs contract"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L55-L64"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    blob: "0770169b74e1b7a70339859f5cfdf465e2b82ed0"
    lines: "207-214"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs contract"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L207-L214"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "40-45"
    symbol: "ARG_CHECK"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L40-L45"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "208-231"
    symbol: "secp521r1_context_preallocated_destroy / secp521r1_context_set_illegal_callback"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L208-L231"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-092448"
    note: "Subject archived null-result record asserting at L6, L24, L129, and L131 that Silent Payments zeros all non-null failure outputs before validation."
  - type: "cites"
    target: "FND-108602"
    note: "Accepted prior finding establishing the underlying sender_create_outputs early-ARG_CHECK unzeroed-output mismatch omitted by GRV-092448."
  - type: "cites"
    target: "FND-120108"
    note: "Accepted prior finding establishing the underlying recipient_scan_outputs early-ARG_CHECK unzeroed-output mismatch omitted by GRV-092448."
---

## What the text says

An archived null-result record (lines 6, 22, 24, 129, and 131) states that explicit zeroing covers all documented Silent Payments failure outputs, that `secp521r1_silentpayments_sender_create_outputs` first zeros every non-null output pointer before continuing validation, and that `secp521r1_silentpayments_recipient_scan_outputs` zeros each found-output object before validating the array. It pins only lines 55-64 of `p521/include/secp521r1_silentpayments.h` and omits both the scan zeroing contract at lines 207-214 and earlier accepted reports documenting these paths.

## The issue

At commit `5576d1da62415864b2046e0e208ad63f89d95258`, `ARG_CHECK` (`p521/src/p521_impl.h:40-45`) invokes `ctx->illegal_callback` and returns `0` without clearing caller buffers, and `secp521r1_context_set_illegal_callback` (`L223-231`) permits returning callbacks. In `p521/src/modules/silentpayments/main_impl.h:177-184`, `ARG_CHECK` exits on `is_built` (`L177`) and `recipients != NULL` (`L179`) precede the zeroing loop (`L181-184`), and `L182` (`generated_outputs[i] != NULL`) exits mid-loop before clearing later non-null entries. In `L541-549`, `n_found_outputs != NULL` (`L541`) and `tx_outputs != NULL` (`L545`) precede the scan zeroing loop (`L546-549`), and `L547` (`found_outputs[i] != NULL`) exits mid-loop before clearing later non-null entries.

## Does it matter

Yes for audit-record accuracy: the archived null-result record misstates the control-flow order of both Silent Payments entry points and closes on a false premise. No new library contract defect beyond the two earlier accepted reports is claimed.

## What would fix it

Mark the archived null-result record overturned and cross-reference the earlier accepted reports, whose code-level fix is to zero every non-null output buffer unconditionally before `ARG_CHECK` returns in both functions.

## Words I introduce

- **Returning illegal callback**: A caller-installed callback registered via `secp521r1_context_set_illegal_callback` (`p521/src/p521_impl.h:223-231`) that returns to `ARG_CHECK` instead of aborting the process, allowing `ARG_CHECK` to execute `return 0;`.
- **Mid-loop abort**: An early `return 0` triggered by a `NULL` pointer element at index `j` inside a per-element clearing loop (`L182` or `L547`), leaving indices `0..j-1` zeroed and non-null indices `j+1..n-1` untouched.

## Detailed technical verification

Two independent clean-room stdlib `python3 -I` scripts verify the exact source order, blob hashes, header contracts, and state transitions against commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`):

1. **Method 1 (`check_m1.py`) — Pin, blob, statement-order, and record-assertion check**:
   - Verified `HEAD == 5576d1da62415864b2046e0e208ad63f89d95258` and all 5 git blob SHAs:
     - `p521/src/p521_impl.h`: `96863a2cd061c76388cd4fe181b1edc6cbefa648`
     - `p521/include/secp521r1_silentpayments.h`: `0770169b74e1b7a70339859f5cfdf465e2b82ed0`
     - `p521/src/modules/silentpayments/main_impl.h`: `6c109d312c71c08a3f45acb6a9fe7493c84b7fb6`
     - `p521/src/modules/schnorrsig/main_impl.h`: `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e`
     - `p521/src/scalar_impl.h`: `8278df4baf268279963cdadd4825db7f699ccb2d`
   - Verified header contracts: `secp521r1_silentpayments.h:59` (`or illegal argument`) and `:64` (`(zeroed on error).`) for `sender_create_outputs`; `:207` (`0 on invalid arguments`) and `:214` (`Zeroed on failure.`) for `recipient_scan_outputs`.
   - Extracted exact entry-block statement order from `p521/src/modules/silentpayments/main_impl.h`:
     - `sender_create_outputs`: pre-loop `ARG_CHECK`s at `[177, 178, 179, 180]`, loop `L181`, mid-loop `ARG_CHECK` at `L182` before `memset` at `L183`.
     - `recipient_scan_outputs`: pre-loop `ARG_CHECK`s at `[541, 544, 545]`, loop `L546`, mid-loop `ARG_CHECK` at `L547` before `memset` at `L548`.
     - Contrast control `recipient_prevouts_summary_create`: `L426` (`prevouts_summary != NULL`) immediately followed by `L427` (`memset(prevouts_summary, 0, sizeof(*prevouts_summary))`) before `L428` (`outpoint_smallest36 != NULL`).
   - Verified 7/7 exact line assertions against `GRV-092448.md` (`L6`, `L22`, `L24`, `L91`, `L129` x2, `L131`) and 5 omissions (`FND-108602`, `FND-120108`, `FND-115175`, `199-214`, `207-214`), plus existence of `FND-108602`, `FND-115175`, and `FND-120108` on `upstream/main`.

2. **Method 2 (`check_m2.py`) — Exhaustive entry control-flow state-machine simulation**:
   - Modeled `ARG_CHECK` under a returning illegal callback across all 72 combinations of entry parameters for `n in {0, 1, 2, 3}`:
     - `sender_create_outputs`: `38/41` failing states that supply at least one non-null output buffer leave stale `0xAA` bytes (`L177`: 22 states, `L179`: 11 states, `L182`: 5 states). Concrete minimal witnesses:
       - `L177`: `built=0`, `generated_outputs=[0xAA, 0xAA]`, `recipients!=NULL`, `n_recipients=2` -> returns `0`, final buffers `[0xAA, 0xAA]`.
       - `L179`: `built=1`, `generated_outputs=[0xAA, 0xAA]`, `recipients=NULL`, `n_recipients=2` -> returns `0`, final buffers `[0xAA, 0xAA]`.
       - `L182`: `built=1`, `generated_outputs=[0xAA, NULL, 0xAA]`, `recipients!=NULL`, `n_recipients=3` -> returns `0`, final buffers `[0x00, NULL, 0xAA]`.
     - `recipient_scan_outputs`: `38/41` failing states that supply at least one non-null output buffer leave stale `0xAA` bytes (`L541`: 22 states, `L545`: 11 states, `L547`: 5 states). Concrete minimal witnesses:
       - `L541`: `n_found_outputs=NULL`, `n_tx_outputs=2`, `found_outputs=[0xAA, 0xAA]`, `tx_outputs!=NULL` -> returns `0`, final buffers `[0xAA, 0xAA]`.
       - `L545`: `n_found_outputs!=NULL`, `n_tx_outputs=2`, `found_outputs=[0xAA, 0xAA]`, `tx_outputs=NULL` -> returns `0`, final buffers `[0xAA, 0xAA]`.
       - `L547`: `n_found_outputs!=NULL`, `n_tx_outputs=3`, `found_outputs=[0xAA, NULL, 0xAA]`, `tx_outputs!=NULL` -> returns `0`, final buffers `[0x00, NULL, 0xAA]`.
     - `recipient_prevouts_summary_create` control: `0/24` violating states.
