---
id: "FND-154020"
type: "finding"
title: "recipient_scan_outputs accepts t_k + label_tweak == 0 mod n and writes an all-zero tweak"
summary: "In p521/src/modules/silentpayments/main_impl.h (lines 681-696), secp521r1_silentpayments_recipient_scan_outputs checks label_tweak != 0 before adding it to t_k, but omits a zero check on the sum t_k + label_tweak mod n, writing 66 zero bytes into found_outputs[k]->tweak and returning 1."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  guardrail_encountered: false
  protocol_version: "0.3.11"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-931873"
lease: "LSE-174578"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (deviation with no plausible path to a broken property for honestly generated random labels, where t_k + label_tweak == 0 mod n has probability 1/n ~ 2^-521; defence-in-depth and edge-case API contract violation): secp521r1_silentpayments.h (lines 207-208) documents returning 0 on an invalid derived tweak, and secp521r1_ec_seckey_verify rejects the resulting 0x00^66 tweak, yet recipient_scan_outputs returns 1 with found_outputs[k]->tweak == 0x00^66."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (p521/src/modules/silentpayments/main_impl.h, lines 681-696), when secp521r1_silentpayments_recipient_scan_outputs matches a labeled transaction output via label_lookup, it validates that label_tweak_scalar is non-zero and in [1, n-1] (line 683), computes p521_scalar_add(&t_k_scalar, &t_k_scalar, &label_tweak_scalar) (line 691), and immediately serializes t_k_scalar to found_outputs[k]->tweak (line 693) without checking p521_scalar_is_zero(&t_k_scalar). Whenever label_tweak == n - t_k (which occurs for tx_output == unlabeled_spend_pubkey and label L = (n - t_k)*G), both t_k and label_tweak pass their individual non-zero checks, t_k + label_tweak wraps to 0 mod n, and the function returns 1 with *n_found_outputs incremented and found_outputs[k]->tweak set to 66 zero bytes (0x00^66), contrary to secp521r1_silentpayments.h lines 207-208."
targets:
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "A labeled scan hits label_tweak == n - t_k (either via a 2^-521 accidental collision or a caller/callback supplying a custom or corrupted label_tweak equal to n - t_k for tx_output == unlabeled_spend_pubkey)."
  - "Downstream wallet code expects every returned found_outputs[k]->tweak to be a valid non-zero scalar tweak (passing secp521r1_ec_seckey_verify and distinct from an un-tweaked spend key)."
evidence: "Static inspection of p521/src/modules/silentpayments/main_impl.h (blob 6c109d312c71c08a3f45acb6a9fe7493c84b7fb6, lines 681-696) and p521/include/secp521r1_silentpayments.h (blob 0770169b74e1b7a70339859f5cfdf465e2b82ed0, lines 192-215), plus clean-room NIST P-521 witness (evidence/repro.py): with sender key a=7, recipient b_scan=11, b_spend=13, outpoint=0x01^36, k=0 yields valid non-zero t_0 = 0x01affdb9...8d50e7 and valid non-zero label_tweak = n - t_0 = 0x00500246...2ab1322; for tx_output = B_spend, candidate label tx_output - (B_spend + t_0*G) equals L = label_tweak*G, both individual scalar checks at lines 108 and 683 pass, p521_scalar_add at line 691 wraps to 0 mod n, and line 693 writes 0x00^66 into found_outputs[0]->tweak while returning 1."
finder_confidence: 0.99
prior_art: "Answers terminal follow-up TASK-931873 (LEAD-auto-FND-117061-1, spawned by FND-117061). Checked merged findings, graveyard records, and MCP duplicate_check (duplicate: false, nearest 0.563 is LEAD-auto-FND-117061-1 itself). Distinct from FND-117061 (sender_create_outputs overlapping-buffer zeroing), FND-120698 (recipient_scan_outputs found_outputs/tx_outputs aliasing), FND-117318 / FND-117378 (secret-dependent branch on label_tweak validation at line 683), and FND-110840 (label_context with NULL label_lookup)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    lines: "678-702"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs label_tweak addition without zero check"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L678-L702"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    lines: "191-215"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs documented return contract"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L191-L215"
evidence_receipts:
  - claim: "In silentpayments/main_impl.h lines 681-696, p521_scalar_add(&t_k_scalar, &t_k_scalar, &label_tweak_scalar) lacks a post-addition p521_scalar_is_zero check, writing 0x00^66 to found_outputs[k]->tweak and returning 1 on a concrete witness."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Verified statically against pinned C source (blob 6c109d31) and algebraically via clean-room NIST P-521 arithmetic in evidence/repro.py; honest random labels hit t_k + label_tweak == 0 with probability 1/n."
    evidence_path: "findings/FND-154020/evidence/repro.py"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-117061"
  - type: "cites"
    target: "FND-120698"
  - type: "cites"
    target: "FND-117318"
follow_ups: []
---

## What the text says

In `p521/include/secp521r1_silentpayments.h`, lines 207–208, `secp521r1_silentpayments_recipient_scan_outputs` documents returning `0` on an invalid derived tweak. In `p521/src/modules/silentpayments/main_impl.h`, `p521_sp_create_output_tweak` (line 108) rejects `t_k == 0`, and lines 683–689 reject `label_tweak` if it overflows or equals zero, clearing outputs and returning `0`.

## The issue

This finding is about the `libsecp521r1` Silent Payments module rather than SHRINCS itself. At line 691 of `p521/src/modules/silentpayments/main_impl.h`, `p521_scalar_add(&t_k_scalar, &t_k_scalar, &label_tweak_scalar)` is followed directly by `p521_scalar_get_b66(found_outputs[k]->tweak, &t_k_scalar)` at line 693 with no check that the combined tweak is non-zero. Whenever `label_tweak == n - t_k`, both individual checks pass, the sum wraps to `0 mod n`, and the function returns `1` with `found_outputs[k]->tweak` set to 66 zero bytes.

## Does it matter

For honest random labels, `t_k + label_tweak == 0 mod n` occurs with probability `1 / n`, so normal operation is not threatened. However, the missing check violates the header's invalid-tweak rejection contract, allows an all-zero tweak that `secp521r1_ec_seckey_verify` rejects, and maps a matched output directly onto the raw `unlabeled_spend_pubkey` without failing if a callback supplies `n - t_k`.

## What would fix it

After `p521_scalar_add(&t_k_scalar, &t_k_scalar, &label_tweak_scalar)` at line 691, check `if (p521_scalar_is_zero(&t_k_scalar))` and take the same cleanup-and-return-`0` path used at lines 683–689.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Exact Code Path (`p521/src/modules/silentpayments/main_impl.h`, Lines 678–702)

1. Line 627 calls `p521_sp_create_output_tweak(ctx, &t_k_scalar, shared_secret, k)`, which enforces `0 < t_k < n` (line 108).
2. Line 642 checks if `tx_outputs[j]` matches `unlabeled_output_pk = unlabeled_spend_pubkey + t_k * G`. When `tx_outputs[j] == unlabeled_spend_pubkey`, this equality is `False` (since `t_k != 0`), so execution enters the label-lookup path.
3. Line 665 computes `label_candidate = tx_output - unlabeled_output = B_spend - (B_spend + t_k * G) = (-t_k) * G = (n - t_k) * G`.
4. Line 682 parses the returned `label_tweak` via `p521_scalar_set_b66(&label_tweak_scalar, label_tweak, &overflow)`.
5. Line 683 checks `if (overflow || p521_scalar_is_zero(&label_tweak_scalar))`, which **passes** because `label_tweak = n - t_k` satisfies `1 <= label_tweak < n`.
6. Line 691 executes `p521_scalar_add(&t_k_scalar, &t_k_scalar, &label_tweak_scalar)`, producing `t_k + (n - t_k) == 0 mod n`.
7. **Missing guard:** There is no `if (p521_scalar_is_zero(&t_k_scalar))` check. Line 693 serializes `0x00^66` into `found_outputs[k]->tweak`, line 694 sets `found_with_label = 1`, line 695 saves `label_ge = (n - t_k) * G`, and the function increments `*n_found_outputs` and returns `1`.

### 2. Concrete NIST P-521 Witness (`findings/FND-154020/evidence/repro.py`)

- Sender private key: `a = 7` (`A_sum = 7 * G`)
- Recipient keys: `b_scan = 11`, `b_spend = 13` (`B_spend = 13 * G`)
- `outpoint_smallest36`: `0x01` repeated 36 times
- `k = 0`:
  - `t_0 = 0x01affdb9e7c81e3dfbcbaca4c0e96241994a7420bc031e5e6c908951783e82c1548fa86d60c392de38e881e4434a2ec2b009d8caa465ea4d1538cdf75d2ece8d50e7` (`0 < t_0 < n`)
  - `label_tweak = n - t_0 = 0x005002461837e1c20434535b3f169dbe66b58bdf43fce1a1936f76ae87c17d3eab6aa91926c02c515d82fde7bdfec846f5c662eb25529f4f3275ed7859efc2ab1322` (`0 < label_tweak < n`)
  - `tx_output = B_spend = unlabeled_output + label_tweak * G`
  - Candidate label `tx_output - unlabeled_output == label_tweak * G`
  - Combined tweak `(t_0 + label_tweak) mod n == 0` -> `0x00^66` written to `found_outputs[0]->tweak` with return value `1`.
