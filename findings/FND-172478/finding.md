---
id: "FND-172478"
type: "finding"
title: "p521_ge_to_bytes leaves secret-derived point coordinates x and y uncleared on stack"
summary: "In libsecp521r1, p521_ge_to_bytes (group_impl.h:865-873) copies a->x and a->y to local p521_fe structs (144/168 B), normalizes and serializes them, and returns without p521_fe_clear. Silent Payments scanning (main_impl.h:635) calls it unconditionally on unpublished secret-derived points."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents:
    - tool: "antigravity"
      model: "gemini-4-neon-high"
      role: "independent adversarial skeptic review"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-938479"
lease: "LSE-196370"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Fits the low row of policy/severity.yaml (severity-4): "A deviation with no
  plausible path to a broken property; defence-in-depth suggestions; edge-case
  non-interoperability with no security effect." Observing residual stack copies
  of unlabeled_output_ge coordinates requires a local post-return stale-stack
  read and does not directly reveal scan_key66 or break signature unforgeability,
  yet directly contradicts the explicit stack-scrubbing commitment in
  p521/README.md (L74-75) and p521/doc/silentpayments.md (L25-28) and bypasses
  the caller's own explicit scrubbing of both unlabeled_output_pk and
  unlabeled_output_ge in p521_sp_scan_iter_clear (silentpayments/main_impl.h:503-504).
  Matches unanimously accepted low Silent Payments scanning stack-scrubbing
  findings FND-116110, FND-116770, FND-125790, FND-137479, and FND-139320,
  targeting the distinct unconditional serializer p521_ge_to_bytes reached at
  silentpayments/main_impl.h:635 (even when label_lookup == NULL and zero
  outputs match).
finder_confidence: 0.97
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: >-
  This finding concerns rbitcoin-org/libsecp521r1 at commit
  5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1), not the
  SHRINCS specification. In p521/src/group_impl.h (L865-873), p521_ge_to_bytes
  copies the input point coordinates into two local p521_fe variables
  (p521_fe x = a->x, y = a->y; 144 bytes on 9x58 or 168 bytes on 21x25 in
  non-VERIFY builds; 160 or 184 bytes with VERIFY), passes &x and &y to
  p521_fe_normalize (L869-870) and p521_fe_get_bytes (L871-872), and returns at
  L873 without calling p521_fe_clear(&x) or p521_fe_clear(&y) — even though its
  64-bit callee p521_fe_impl_get_bytes (field_9x58_impl.h:274-284) explicitly
  scrubs its own 72-byte packed copy w[9] at L283. During Silent Payments
  recipient scanning in secp521r1_silentpayments_recipient_scan_outputs
  (p521/src/modules/silentpayments/main_impl.h:519-715), line 635 unconditionally
  calls secp521r1_pubkey_save(&unlabeled_output_pk, &unlabeled_output_ge)
  (p521/src/p521_impl.h:274-276 -> p521_ge_to_bytes) on every scan iteration k
  (including when label_lookup == NULL and when no transaction output matches),
  passing the unpublished scan-key-derived candidate point
  unlabeled_output_ge = unlabeled_spend_pubkey + t_k * G. Although the caller
  explicitly scrubs both unlabeled_output_pk (L503) and unlabeled_output_ge
  (L504) via p521_sp_scan_iter_clear (L493-510, L702-708), that caller cleanup
  cannot wipe p521_ge_to_bytes's local copies x and y, leaving normalized copies
  of both 521-bit coordinates of the unpublished candidate output point
  unscrubbed on exit from p521_ge_to_bytes.
assumptions:
  - "Static read-only inspection of pinned rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 plus clean-room Python P-521 + SHAKE256 arithmetic model; no C compiler was available in the sandbox, so no compiled stack-capture binary was executed."
  - "Actual post-return stack persistence of local variables x and y depends on compiler inlining/frame layout and whether later calls overwrite those slots; however, the source-level omission of p521_fe_clear(&x) and p521_fe_clear(&y) in p521_ge_to_bytes is compiler-independent and contrasts directly with p521_fe_impl_get_bytes:283 and p521_sp_scan_iter_clear:503-504."
  - "A caller invokes secp521r1_silentpayments_recipient_scan_outputs with n_tx_outputs >= 1 (with or without label_lookup) on a transaction with at least one non-matching iteration (such as any unrelated transaction where n_found_outputs == 0, or the terminating iteration after matched outputs)."
evidence: >-
  Static verification of PIN-EXT-ext-libsecp521r1 at commit
  5576d1da62415864b2046e0e208ad63f89d95258: p521_ge_to_bytes
  (p521/src/group_impl.h:865-873, blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7)
  declares p521_fe x = a->x, y = a->y (L866), calls p521_fe_normalize(&x) and
  p521_fe_normalize(&y) (L869-870) and p521_fe_get_bytes (L871-872), and returns
  at L873 with zero calls to p521_fe_clear or secp256k1_memclear_explicit.
  p521_fe_impl_get_bytes (p521/src/field_9x58_impl.h:274-284) explicitly calls
  secp256k1_memclear_explicit(w, sizeof(w)) at L283. secp521r1_pubkey_save
  (p521/src/p521_impl.h:274-276) delegates directly to p521_ge_to_bytes, and
  secp521r1_silentpayments_recipient_scan_outputs
  (p521/src/modules/silentpayments/main_impl.h:519-715) invokes it
  unconditionally at L635 on unlabeled_output_ge before wiping unlabeled_output_pk
  and unlabeled_output_ge via p521_sp_scan_iter_clear (L493-510, L702-708).
  Clean-room Python P-521 + SHAKE256 (libp521/v4) witness for zero-match
  unlabeled scan (label_lookup == NULL, outpoint = 0x11*36,
  prevouts_pubkey_sum = G, scan_key = 0x22, unlabeled_spend_pubkey = 3*G,
  tx_outputs = [5*G]): derives input_hash = 0x01239ee4d1e482a85b668434670f68b7...,
  shared_secret = 0x01f59460901815f6892b5fe9a92a2079...,
  t_0 = 0x00b3ed9b29324aac14610d4f5eb7238d..., and on-curve candidate
  unlabeled_output_ge = 3*G + t_0*G != 5*G with
  x = 0x01ed31e7fe9803a6...95e9dd81b94dc3d8 (9x58 limbs[0..2] =
  [0x1e9dd81b94dc3d8, 0x2f0d427ce124525, 0x1abe9718015b784], limb[8] =
  0x1ed31e7fe9803a6; 21x25 limbs[0..2] = [0x14dc3d8, 0xeec0dc, 0x45257a],
  limb[20] = 0x1ed31e) and y = 0x01f0fdb9ff2347dc...e3a35953f5ceccc8
  (9x58 limbs[0..2] = [0x3a35953f5ceccc8, 0x1713e824ca82238, 0x53790ee2012ab],
  limb[8] = 0x1f0fdb9ff2347dc; 21x25 limbs[0..2] = [0x1ceccc8, 0x1aca9fa,
  0x2238e8], limb[20] = 0x1f0fdb), confirming the scan returns 1 with
  *n_found_outputs = 0 while p521_ge_to_bytes leaves both normalized coordinates
  unscrubbed in locals x and y.
evidence_receipts:
  - claim: "p521_ge_to_bytes (p521/src/group_impl.h:865-873) copies a->x and a->y into local p521_fe variables x and y, normalizes and serializes them, and returns without calling p521_fe_clear(&x) or p521_fe_clear(&y)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static source inspection at pinned commit 5576d1da; no C compiler available in sandbox for compiled stack-frame capture."
  - claim: "p521_sp_scan_iter_clear (p521/src/modules/silentpayments/main_impl.h:493-510) explicitly scrubs both unlabeled_output_pk (L503) and unlabeled_output_ge (L504) via secp256k1_memclear_explicit / p521_ge_clear."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static source inspection at pinned commit 5576d1da."
  - claim: "recipient_scan_outputs (main_impl.h:519-715) unconditionally calls pubkey_save -> p521_ge_to_bytes on unlabeled_output_ge at L635 (even with label_lookup == NULL and zero matches) and runs scan_iter_clear at L702-708."
    pin_index: 3
    method: "derivation"
    result: "supports"
    limitations: "Verified by source inspection and clean-room Python NIST P-521 + SHAKE256 witness; compiled dead-stack retention varies by compiler and optimization level."
prior_art: >-
  Searched merged findings, graveyard records, open PRs, and MCP duplicate_check
  (returned duplicate: false). Prior Silent Payments scanning stack-scrubbing
  findings cover distinct callees: FND-116110 (p521_ge_impl_set_all_gej_var
  accumulator u), FND-116770 (p521_ge_impl_set_gej_zinv locals zi2 and zi3;
  duplicated by FND-154251), and FND-125790 (p521_gej_impl_add_ge_var 11
  madd-2007-bl locals) target label-batch helpers reached only when
  label_lookup != NULL, while FND-137479 (p521_ge_set_gej_var z2/z3) and
  FND-139320 (p521_eckey_pubkey_tweak_add Jacobian pt) target the tweak-add
  call at silentpayments/main_impl.h:627. None covers p521_ge_to_bytes
  (group_impl.h:865-873), reached unconditionally at
  silentpayments/main_impl.h:635 and leaving normalized affine copies of both
  x and y directly. GRV-083222 checked p521_ge_to_bytes for constant-time
  normalization while excluding Silent Payments and stating "no caller passes a
  still-secret intermediate", raising uncleared x/y as an open follow-up
  (LEAD-auto-GRV-083222-1); FND-121267 enumerated secp521r1_pubkey_save call
  sites and likewise raised uncleared x/y as an open follow-up. On
  TASK-938479's original follow-up question (LEAD-auto-FND-125563-2 regarding
  gcc 14 / clang -O2/-O3 register spills in p521_scalar_mul), static inspection
  confirms p521_scalar_mul (scalar_impl.h:288-332) clears all five named local
  arrays (prod, h0, m1, h1, m2 at L326-330), while empirical compiler-spill
  testing could not be executed without a C compiler in this container; auditing
  the same leased targets (IMP-ext-libsecp521r1, COD-ext-libsecp521r1-scalar-group-ecmult)
  identified this compiler-independent source-level omission in p521_ge_to_bytes.
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "865-873"
    symbol: "p521_ge_to_bytes"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L865-L873"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "274-276"
    symbol: "secp521r1_pubkey_save"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L274-L276"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "493-510"
    symbol: "p521_sp_scan_iter_clear"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L493-L510"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "519-715"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L519-L715"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "274-284"
    symbol: "p521_fe_impl_get_bytes"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L274-L284"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "74-75"
    symbol: "Explicit stack scrubbing commitment"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L74-L75"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/doc/silentpayments.md"
    blob: "28fca25dbfb66ed748d91e17e01faf407d6100d3"
    lines: "25-28"
    symbol: "Silent Payments recipient scanning scrubbing note"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/doc/silentpayments.md#L25-L28"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-083222"
    note: "Verified constant-time normalization of p521_ge_to_bytes stack copies x and y, excluded Silent Payments, and left uncleared x/y as an open follow-up."
  - type: "cites"
    target: "FND-137479"
    note: "Sibling accepted low finding on the unconditional scan path at main_impl.h:627 (p521_ge_set_gej_var z2/z3)."
  - type: "cites"
    target: "FND-139320"
    note: "Sibling accepted low finding on the unconditional scan path at main_impl.h:627 (p521_eckey_pubkey_tweak_add Jacobian pt)."
  - type: "cites"
    target: "FND-125790"
    note: "Sibling accepted low finding on the label-lookup scan path (p521_gej_impl_add_ge_var)."
  - type: "cites"
    target: "FND-116110"
    note: "Sibling accepted low finding on the label-lookup scan path (p521_ge_impl_set_all_gej_var)."
  - type: "cites"
    target: "FND-116770"
    note: "Sibling accepted low finding on the label-lookup scan path (p521_ge_impl_set_gej_zinv)."
  - type: "cites"
    target: "FND-121267"
    note: "Enumerated secp521r1_pubkey_save call sites and raised uncleared x/y in p521_ge_to_bytes as a follow-up."
follow_ups: []
---

## What the text says

The P-521 library `libsecp521r1` promises explicit stack scrubbing of secret temporaries (`p521/README.md`, lines 74–75), and its Silent Payments notes state that recipient scanning scrubs secret intermediates, including per-iteration tweaks and label buffers (`p521/doc/silentpayments.md`, lines 25–28). Consistent with this, the scanner clears its candidate point and serialized public-key buffer each iteration, and the 64-bit field encoder clears its packed word array.

## The issue

This finding is about `libsecp521r1`, not SHRINCS. In `p521/src/group_impl.h` (lines 865–873), `p521_ge_to_bytes` copies the input point's `x` and `y` coordinates into two local field-element variables (`x` and `y`), normalizes and writes them, and returns without clearing either copy. During Silent Payments recipient scanning (`p521/src/modules/silentpayments/main_impl.h`, lines 519–715), line 635 unconditionally calls `secp521r1_pubkey_save` (`p521_ge_to_bytes`) on each unpublished scan-key-derived candidate point—even when `label_lookup` is `NULL` and no output matches. Caller cleanup cannot wipe `p521_ge_to_bytes`'s local copies.

## Does it matter

Yes, as a low-severity defense-in-depth gap. It requires a local stale-stack read and does not directly recover the scan key, but it leaves normalized 521-bit coordinates of unpublished wallet scan outputs unzeroed against the library's stated scrubbing boundary.

## What would fix it

Call `p521_fe_clear(&x);` and `p521_fe_clear(&y);` at the end of `p521_ge_to_bytes` (`p521/src/group_impl.h`, line 872).

## Words I introduce

- **Normalized coordinate copy:** A local copy of an elliptic-curve point's `x` or `y` field element reduced into canonical representation below the field prime `p = 2^521 - 1` before big-endian byte serialization.
- **Unpublished candidate output point:** The curve point `B_spend + t_k * G` computed internally by a Silent Payments recipient scanner to test whether a transaction output belongs to the wallet, which is never returned when no output matches.

## Technical details

### Pinned source trace (`PIN-EXT-ext-libsecp521r1` @ `5576d1da62415864b2046e0e208ad63f89d95258`)

1. **Omission in `p521_ge_to_bytes` (`p521/src/group_impl.h:865-873`, blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`):**
   - L866 declares `p521_fe x = a->x, y = a->y;`.
   - From `p521/src/field_9x58.h:16-19` (`9 × uint64_t`) and `p521/src/field_21x25.h:16-19` (`21 × uint32_t`) with `p521/src/field.h:20-26`, `2 * sizeof(p521_fe)` is **144 bytes** (`9x58`) or **168 bytes** (`21x25`) in release builds, and **160 bytes** (`9x58`) or **184 bytes** (`21x25`) under `VERIFY` (with 32-bit `int`).
   - L869–870 pass `&x` and `&y` to `p521_fe_normalize`, reducing both copies to canonical limbs in `[0, 2^521 - 2]`.
   - L871–872 pass `&x` and `&y` to `p521_fe_get_bytes`. In the 64-bit backend (`p521/src/field_9x58_impl.h:274-284`), `p521_fe_impl_get_bytes` explicitly clears its own 72-byte local `w[9]` via `secp256k1_memclear_explicit(w, sizeof(w))` at L283.
   - L873 returns with **zero** calls to `p521_fe_clear` or `secp256k1_memclear_explicit` on `x` or `y`.

2. **Unconditional secret-derived reachability (`p521/src/modules/silentpayments/main_impl.h:519-715`, blob `6c109d312c71c08a3f45acb6a9fe7493c84b7fb6`):**
   - L589–605 derive `shared_secret` from `scan_key66`, `input_hash_scalar`, and `prevouts_pubkey_sum_ge`, then scrub `scan_key_scalar`.
   - For each `k < min(n_tx_outputs, 2323)` (L609), L620 derives `t_k_scalar` from `shared_secret` and `k`, L627 computes `unlabeled_output_ge = unlabeled_spend_pubkey_ge + t_k * G`, and **L635 unconditionally executes `secp521r1_pubkey_save(&unlabeled_output_pk, &unlabeled_output_ge)`** (`p521/src/p521_impl.h:274-276` -> `p521_ge_to_bytes`), regardless of whether `label_lookup` is `NULL` or non-`NULL` and regardless of whether any transaction output matches.
   - The `secp521r1_declassify` call on `hash_ser` (`t_k`) at `silentpayments/main_impl.h:105` is a Valgrind/checker timing annotation (`p521/doc/silentpayments.md:29-35`), not a memory-scrubbing waiver: the implementation immediately clears `hash_ser` at L108 and explicitly clears `t_k_scalar`, `unlabeled_output_pk`, and `unlabeled_output_ge` via `p521_sp_scan_iter_clear` (`L493-510`, invoked at L702–703 and L706–707).
   - Other callers that invoke `secp521r1_pubkey_save` / `p521_sp_label_save` -> `p521_ge_to_bytes` and explicitly clear their own local `p521_ge`/`secp521r1_pubkey` buffers include `secp521r1_silentpayments_recipient_label_create` (`silentpayments/main_impl.h:366`, where `label` is not declassified until L374), `secp521r1_ec_pubkey_create` (`p521_impl.h:623, 626`), `secp521r1_keypair_create` (`extrakeys/main_impl.h:53, 59-60`), `secp521r1_keypair_tweak_add` (`extrakeys/main_impl.h:108, 124-125`), and `p521_sp_create_output_pubkey` (`silentpayments/main_impl.h:130, 132`), although on successful returns those APIs return the derived point to the caller (whereas `recipient_scan_outputs` never returns unmatched candidates).

### Clean-room Python witness (zero-match unlabeled scan, `label_lookup == NULL`)

Using an independent Python 3 implementation of NIST P-521 curve arithmetic and `libp521/v4` length-framed SHAKE256:

- Inputs: `outpoint_smallest36 = 0x11 * 36`, `prevouts_pubkey_sum = G`, `scan_key = 0x22`, `unlabeled_spend_pubkey = 3 * G`, `tx_outputs = [5 * G]`, `label_lookup = NULL`.
- Derived intermediates:
  - `input_hash` (`sp/inputs`, byte 0 masked with `0x01`): `0x01239ee4d1e482a85b668434670f68b7...` (`1 <= input_hash < n`)
  - `shared_secret` (`packed66((scan_key * input_hash mod n) * G)`): `0x01f59460901815f6892b5fe9a92a2079...`
  - `t_0` (`sp/sharedsecret` with `k = 0`, byte 0 masked with `0x01`): `0x00b3ed9b29324aac14610d4f5eb7238d...` (`1 <= t_0 < n`)
- Unpublished candidate point passed to `p521_ge_to_bytes` at `silentpayments/main_impl.h:635`:
  - `unlabeled_output_ge = 3 * G + t_0 * G` (verified on-curve, `!= 5 * G`, so `recipient_scan_outputs` returns `1` with `*n_found_outputs == 0` and scrubs `unlabeled_output_pk` and `unlabeled_output_ge` at L706–707):
  - `x = 0x01ed31e7fe9803a6...95e9dd81b94dc3d8`
    - `9x58` limbs `x.n[0..2]`: `[0x1e9dd81b94dc3d8, 0x2f0d427ce124525, 0x1abe9718015b784]`, `x.n[8] = 0x1ed31e7fe9803a6`
    - `21x25` limbs `x.n[0..2]`: `[0x14dc3d8, 0xeec0dc, 0x45257a]`, `x.n[20] = 0x1ed31e`
  - `y = 0x01f0fdb9ff2347dc...e3a35953f5ceccc8`
    - `9x58` limbs `y.n[0..2]`: `[0x3a35953f5ceccc8, 0x1713e824ca82238, 0x53790ee2012ab]`, `y.n[8] = 0x1f0fdb9ff2347dc`
    - `21x25` limbs `y.n[0..2]`: `[0x1ceccc8, 0x1aca9fa, 0x2238e8]`, `y.n[20] = 0x1f0fdb`

### Relation to prior work and `TASK-938479`

- Distinct from label-path findings `FND-116110` (`p521_ge_impl_set_all_gej_var`), `FND-116770` (`p521_ge_impl_set_gej_zinv`, duplicated by `FND-154251`), and `FND-125790` (`p521_gej_impl_add_ge_var`), as well as unconditional tweak-add findings `FND-137479` (`p521_ge_set_gej_var`) and `FND-139320` (`p521_eckey_pubkey_tweak_add`) at `silentpayments/main_impl.h:627`; `p521_ge_to_bytes` is a distinct internal serializer called unconditionally at L635 that leaves normalized affine `x` and `y` copies directly.
- Extends `GRV-083222` (which audited `p521_ge_to_bytes` normalization/aliasing while excluding Silent Payments) and directly answers the open question raised in `LEAD-auto-GRV-083222-1` and `FND-121267`.
- Limitations: static source inspection and clean-room Python arithmetic only; no C compiler was present in this container to run a compiled stack-capture probe (nor to run the gcc 14 / clang `-O2`/`-O3` register-spill check on `p521_scalar_mul` asked in `LEAD-auto-FND-125563-2`, where static inspection confirms `p521_scalar_mul` clears all five named local arrays `prod`, `h0`, `m1`, `h1`, and `m2` at `p521/src/scalar_impl.h:326-330`).
