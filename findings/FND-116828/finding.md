---
id: "FND-116828"
type: "finding"
title: "Silent Payments scanning feeds secret-derived label candidates into p521_ge_impl_set_gej_zinv"
summary: "Confirms MIS-002479 on GRV-078272: GRV-078272 falsely claims zero secret-derived points reach p521_ge_impl_set_gej_zinv and calls Silent Payments label_candidates_gej public (P_out - t_k*G). In fact, scanning passes secret-derived P_out - (B_spend + t_k*G) into set_gej_zinv without clearing zi2/zi3."
authors: [12143774]
created: "2026-12-19T09:34:00Z"
updated: "2026-12-19T09:34:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-925650"
lease: "LSE-128054"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete catalog discrepancy in merged GRV-078272 claiming that p521_ge_impl_set_gej_zinv (group_impl.h:53-61) is reached exclusively by public-point callers so uncleared zi2/zi3 never hold secret-derived data, while misstating the Silent Payments candidate expression and misinterpreting a Valgrind declassify annotation as publicness."
claim: "GRV-078272 (TASK-092244, lines 4-5, 25-26) claims that zero secret-bearing callers reach p521_ge_impl_set_gej_zinv (p521/src/group_impl.h:53-61), so its uncleared locals zi2 and zi3 hold only public data, explicitly characterizing silentpayments/main_impl.h:475 as public Silent Payments label candidates 'on-chain P_out - t_k*G with declassified t_k'. That characterization is false at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258. In secp521r1_silentpayments_recipient_scan_outputs (p521/src/modules/silentpayments/main_impl.h:519-715), line 604 computes shared_secret from the recipient's private scan_key66, line 620 derives private output spend tweak t_k (p521_sp_create_output_tweak, L90-110; the L105 declassify is solely a Valgrind annotation for variable-time eckey_pubkey_tweak_add, while L108 explicitly wipes hash_ser and L694/L698 output t_k as the spending tweak), lines 612, 627, 634 form unlabeled_output_negated_ge = -(B_spend + t_k*G), and lines 662-664 compute label_candidates_gej[idx] = P_out - (B_spend + t_k*G) (not P_out - t_k*G). For non-matching on-chain outputs, these candidates never appear on-chain, and the module explicitly scrubs label_ser, label_candidates_ge, label_candidates_gej, t_k_scalar, and unlabeled_output_ge (L486-489, L502-509). Yet p521_sp_check_label_batch (L475) calls p521_ge_set_all_gej_var -> p521_ge_set_gej_zinv (group_impl.h:224) -> p521_ge_impl_set_gej_zinv (L53-61), where madd-2007-bl (group_impl.h:600-645) sets Z_i = 2*(unlabeled_output_ge.x - tx_outputs[i].x) and leaves zi2 = Z_i^-2 and zi3 = Z_i^-3 uncleared on the stack; from (zi2, zi3) alone, unlabeled_output_ge.x = tx_outputs[last].x + (zi2 / zi3) / 2 mod p is recovered exactly."
targets:
  - "GRV-078272"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Evaluated read-only against PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository or contributor code was compiled or executed."
  - "Disputed: GRV-078272's claims that Silent Payments label candidates at silentpayments/main_impl.h:475 are public ('P_out - t_k*G with declassified t_k') and that uncleared zi2/zi3 in p521_ge_impl_set_gej_zinv never hold secret-derived data. Not disputed: p521_ge_set_all_gej has 0 callers and ecmult_gen_compute_table_impl.h:71 / ecmult_impl.h:58,70 process public base-point tables."
evidence: "Two independent clean-room python3 -I scripts (verify_m1.py: audits silentpayments/main_impl.h:90-110,460-510,604-715 and group_impl.h:53-66,190-235,586-646, confirming the exact P_out-(B_spend+t_k*G) expression, explicit scrubbing of sibling intermediates, and missing clears on zi2/zi3; verify_m2.py: runs exact NIST P-521 madd-2007-bl + Montgomery batch inversion + set_gej_zinv for scan_key=0x12345, B_spend=7G, prevouts=11G, tx_outputs=[13G,17G,19G]) agree identically: Z_i == 2*(unlabeled_output.x - tx_output.x) for 3/3 entries, P_out-(B_spend+t_k*G) != P_out-t_k*G, and tx_outputs[2].x + (zi2/zi3)/2 mod p recovers all 521 bits of secret unlabeled_output.x."
finder_confidence: 0.99
prior_art: "Corrects merged GRV-078272 (TASK-092244); zero prior or open FND-* target GRV-078272 (verified via fresh git fetch + git grep on upstream/main and MCP duplicate_check returning duplicate=false, max sim 0.450). Cites FND-116110 (sibling finding on uncleared batch-inversion u in p521_ge_impl_set_all_gej_var during the same Silent Payments scanning call)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "53-66"
    symbol: "p521_ge_impl_set_gej_zinv (uncleared zi2, zi3)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L53-L66"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "190-235"
    symbol: "p521_ge_impl_set_all_gej_var (calls p521_ge_set_gej_zinv at L224)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L190-L235"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "600-645"
    symbol: "p521_gej_impl_add_ge_var (madd-2007-bl setting r->z = 2*(b->x - a->x))"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L600-L645"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "460-510"
    symbol: "p521_sp_check_label_batch, p521_sp_scan_iter_clear"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L460-L510"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "604-675"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs (label_candidates_gej)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L604-L675"
evidence_receipts:
  - claim: "secp521r1_silentpayments_recipient_scan_outputs (L604-671) builds label_candidates_gej = P_out - (B_spend + t_k*G) from secret scan_key66, scrubs all sibling buffers (L486-489, L502-509), and passes candidates to p521_ge_set_all_gej_var -> p521_ge_impl_set_gej_zinv (uncleared zi2/zi3)."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Read-only call-graph and scrubbing-boundary inspection at commit 5576d1da; no binary stack dump run."
  - claim: "Clean-room NIST P-521 simulation of madd-2007-bl (group_impl.h:600-645), set_all_gej_var, and set_gej_zinv confirms Z_i = 2*(unlabeled_output.x - tx_output.x) and recovers all 521 bits of secret unlabeled_output.x from unscrubbed (zi2, zi3) via tx_outputs[last].x + (zi2/zi3)/2 mod p."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room python3 -I field/curve computation; exploits require a post-return stack-read primitive."
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-078272"
    note: "Merged null-result record for TASK-092244 whose public-only claim for p521_ge_impl_set_gej_zinv and Silent Payments label candidates this finding refutes."
  - type: "cites"
    target: "FND-116110"
    note: "Sibling finding documenting uncleared batch-inversion inverse u in p521_ge_impl_set_all_gej_var on the same Silent Payments scanning call path."
follow_ups: []
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

A merged null-result audit of `p521_ge_impl_set_gej_zinv` (`p521/src/group_impl.h` lines 53-61) confirms that `zi2` and `zi3` are never cleared, but concludes zero secret-bearing callers reach it because `p521/src/modules/silentpayments/main_impl.h` line 475 supposedly passes only public candidates (`P_out - t_k*G` with declassified `t_k`).

## The issue

That public-only premise is false. During Silent Payments recipient scanning (`silentpayments/main_impl.h` lines 604-671), `t_k` is the recipient's private spend tweak derived from secret `scan_key66`, and `label_candidates_gej` holds `P_out - (B_spend + t_k*G)`, not `P_out - t_k*G`. Line 105's `declassify` is only a Valgrind timing annotation; the module explicitly wipes `hash_ser`, `label_ser`, `label_candidates_ge`, `label_candidates_gej`, `t_k_scalar`, and `unlabeled_output_ge` (lines 108, 486-489, 502-509). Passing `label_candidates_gej` to `p521_ge_set_all_gej_var` reaches `p521_ge_impl_set_gej_zinv`, leaving `zi2 = Z^-2` and `zi3 = Z^-3` uncleared, where `Z = 2 * ((B_spend + t_k*G).x - P_out.x)` recovers the secret candidate x-coordinate.

## Does it matter

A reader or implementer relying on this archived record would mistakenly treat `p521_ge_impl_set_gej_zinv` as unreachable from secret-derived inputs and leave `zi2` and `zi3` unscrubbed, breaking the Silent Payments scanner's explicit stack-zeroization boundary.

## What would fix it

Correct the archived record to note that Silent Payments scanning feeds secret-derived `P_out - (B_spend + t_k*G)` into `p521_ge_impl_set_gej_zinv`, so uncleared `zi2` and `zi3` retain secret-derived residue.

## Words I introduce

None.

## Detailed write-up

Confirms `MIS-002479` against `GRV-078272` (`TASK-092244`, `LSE-127069`; zero prior or open `FND-*` target `GRV-078272`).

### 1. False public-only claim and wrong formula in `GRV-078272`

`GRV-078272` asserts:
- Lines 4-5 (`title`, `summary`): *"p521_ge_impl_set_gej_zinv (group_impl.h:54) is reached exclusively by public-point callers, so zi2/zi3 never hold secrets"* / *"zero secret points reach set_gej_zinv, so zi2/zi3 hold only public data."*
- Line 25 (`where_it_broke` item 2): *"p521_ge_set_all_gej_var (L224) is called exclusively on public generator/verification precomputation tables ... and public Silent Payments label candidates (silentpayments/main_impl.h:475: on-chain P_out - t_k*G with declassified t_k)."*

### 2. Exact secret-derivation path and scrubbing boundary at commit `5576d1da62415864b2046e0e208ad63f89d95258`

In `p521/src/modules/silentpayments/main_impl.h` (blob `6c109d31`):
1. **Secret derivation:** `secp521r1_silentpayments_recipient_scan_outputs` computes `shared_secret = (b_scan * input_hash) * A_sum` from private `scan_key66` (L604), then calls `p521_sp_create_output_tweak(ctx, &t_k_scalar, shared_secret, k)` (L620 -> L90-110) to derive the recipient's private output spend tweak `t_k` (copied to `found_outputs[k]->tweak` at L694/L698). The `secp521r1_declassify(ctx, hash_ser, sizeof(hash_ser))` at L105 is strictly a Valgrind constant-time annotation for `p521_eckey_pubkey_tweak_add` (comment L103-104); L108 immediately scrubs `hash_ser` with `secp256k1_memclear_explicit`.
2. **Actual candidate formula:** Lines 612, 627, 634 set `unlabeled_output_ge = B_spend + t_k*G` and `unlabeled_output_negated_ge = -(B_spend + t_k*G)`. Lines 662-664 compute `label_candidates_gej[idx] = tx_output_gej + unlabeled_output_negated_ge = P_out - (B_spend + t_k*G)` (disproving `GRV-078272`'s `P_out - t_k*G`). For non-matching on-chain outputs, `B_spend + t_k*G` and `label_candidates_gej` never appear on-chain.
3. **Explicit scrubbing boundary:** `p521_sp_check_label_batch` (L486-489) explicitly wipes `label_ser` and every `label_candidates_ge[j]`, and `p521_sp_scan_iter_clear` (L502-509) explicitly wipes `t_k_scalar`, `unlabeled_output_pk`, `unlabeled_output_ge`, `unlabeled_output_negated_ge`, `label_ge`, and every `label_candidates_gej[i]`.
4. **Unscrubbed `zi2`/`zi3` in `p521_ge_impl_set_gej_zinv`:** At L475, `p521_sp_check_label_batch` calls `p521_ge_set_all_gej_var` (`p521/src/group_impl.h:228-235`, blob `e4879a33`) -> `p521_ge_impl_set_all_gej_var` (L190-227) -> `p521_ge_set_gej_zinv` (L224) -> `p521_ge_impl_set_gej_zinv` (L53-61). Because `tx_output_gej` has `Z_1 = 1` (L662), `p521_gej_impl_add_ge_var` (`group_impl.h:600-645`, `madd-2007-bl`) sets `a[i].z = (1 + h)^2 - (1 + h^2) = 2 * (unlabeled_output_ge.x - tx_outputs[i].x)`. Inside `p521_ge_impl_set_gej_zinv`, `zi2 = Z_i^-2` and `zi3 = Z_i^-3` are computed at L56-57 and never cleared. From `(zi2, zi3)` of the last batch entry alone, `Z = zi2 / zi3 mod p` and `unlabeled_output_ge.x = tx_outputs[last].x + Z / 2 mod p` recover the recipient's secret candidate output x-coordinate exactly (complementing sibling finding `FND-116110` on uncleared `u` in `p521_ge_impl_set_all_gej_var`).

### 3. Independent verification

Two independent clean-room `python3 -I` scripts confirm every claim:
- `verify_m1.py`: verifies every line of the call chain (`silentpayments/main_impl.h:90-110, 460-510, 604-715` -> `group_impl.h:53-66, 190-235, 600-645`), the explicit wipes of all sibling buffers, and the absence of any `p521_fe_clear` / `memclear` on `zi2` and `zi3`.
- `verify_m2.py`: executes exact NIST P-521 `madd-2007-bl` + Montgomery batch inversion + `set_gej_zinv` for `scan_key = 0x12345`, `B_spend = 7G`, `prevouts_sum = 11G`, and 3 non-matching public outputs `[13G, 17G, 19G]`, verifying `Z_i == 2*(unlabeled_output.x - tx_output.x)` for 3/3 entries, `P_out - (B_spend + t_0*G) != P_out - t_0*G`, and exact 521-bit recovery of `unlabeled_output.x` (`0x12ac4b9cd625801a37e346a45b...`) from unscrubbed `(zi2, zi3)` alone.

## Independent refutation check

Tried to defend `GRV-078272` by checking whether (a) `secp521r1_declassify` at `silentpayments/main_impl.h:105` makes `t_k` and `label_candidates_gej` public rather than merely silencing Valgrind for variable-time `eckey_pubkey_tweak_add`, (b) `label_candidates_gej` omits `B_spend`, or (c) `p521_ge_impl_set_gej_zinv` clears `zi2`/`zi3`. All three defenses fail: `t_k` is the recipient's private spend tweak and all sibling buffers (`hash_ser`, `label_ser`, `label_candidates_ge`, `label_candidates_gej`, `unlabeled_output_ge`) are explicitly scrubbed; `label_candidates_gej` subtracts `B_spend + t_k*G`; and `group_impl.h:53-61` contains zero clears. Refutation failed; discrepancy confirmed.
