---
id: "FND-139206"
type: "finding"
title: "Archived fe_inv_var provenance audit omits keypair_tweak_add fallback and Silent Payments label batch"
summary: "In graveyard/GRV-084900.md, title and text claim p521_fe_inv_var sees only public z values and never secrets, omitting keypair_tweak_add's static-context fallback (extrakeys/main_impl.h:112-116 -> eckey_impl.h:120, FND-106428) and Silent Payments label batch (main_impl.h:475)."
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
task: "TASK-106114"
lease: "LSE-156059"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Purely archival audit-record discrepancy: the underlying static-context secret-tweak inversion defect is already merged as FND-106428, while this record contradicts it by asserting fe_inv_var sees only public z values and omitting both keypair_tweak_add and Silent Payments callers."
claim: "graveyard/GRV-084900.md asserts p521_fe_inv_var sees only public z values and never secrets, omitting secp521r1_keypair_tweak_add's static-context fallback (extrakeys/main_impl.h:112-116 -> eckey_impl.h:120 -> p521_ge_set_gej_var -> group_impl.h:138) on secret tweak66-derived z and Silent Payments p521_sp_check_label_batch (silentpayments/main_impl.h:475)."
assumptions:
  - "Evaluated strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and merged graveyard/GRV-084900.md and FND-106428 on upstream/main."
evidence: "Static inspection of p521/src/modules/extrakeys/main_impl.h (blob 7816ab856a9da5ae98e15dbf68fcd644b8305c80) lines 112-116, p521/src/eckey_impl.h (blob ffa2d7c46d333bc5c2ac4d9864092369fae28f3c) lines 111-122, p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) lines 131-148 and 190-227, and p521/src/modules/silentpayments/main_impl.h (blob 6c109d312c71c08a3f45acb6a9fe7493c84b7fb6) line 475."
finder_confidence: 0.99
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "112-116"
    symbol: "secp521r1_keypair_tweak_add static-context fallback"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L112-L116"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "111-122"
    symbol: "p521_eckey_pubkey_tweak_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L111-L122"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "470-480"
    symbol: "p521_sp_check_label_batch"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L470-L480"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-084900"
    note: "Subject archived null-result record asserting p521_fe_inv_var sees only public z values and omitting keypair_tweak_add and Silent Payments callers."
  - type: "cites"
    target: "FND-107468"
    note: "Prior merged finding on COD-ext-libsecp521r1-field-safegcd."
  - type: "cites"
    target: "FND-106428"
    note: "Merged finding proving secret tweak66 reaches variable-time p521_fe_inv_var under secp521r1_context_static."
prior_art: "Checked prior merged findings on COD-ext-libsecp521r1-field-safegcd (including FND-107468) and FND-106428 and open pull requests; none report the omitted keypair_tweak_add and Silent Payments callers in GRV-084900."
evidence_receipts:
  - claim: "secp521r1_keypair_tweak_add (extrakeys/main_impl.h:112-116) falls back to p521_eckey_pubkey_tweak_add on secret tweak66 under secp521r1_context_static."
    method: "source"
    pin_index: 0
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
  - claim: "p521_eckey_pubkey_tweak_add (eckey_impl.h:120) calls p521_ge_set_gej_var -> p521_fe_inv_var (group_impl.h:138) on the Jacobian z derived from secret tweak66."
    method: "source"
    pin_index: 1
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
  - claim: "p521_sp_check_label_batch (silentpayments/main_impl.h:475) calls p521_ge_set_all_gej_var -> p521_fe_inv_var (group_impl.h:208) on label candidates derived from Silent Payments tweak t_k."
    method: "source"
    pin_index: 2
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
follow_ups:
  - title: "Audit p521_fe_inv_var call chain in p521_ge_set_all_gej_var for Silent Payments label candidate batch"
    question: "In p521/src/modules/silentpayments/main_impl.h:475 and p521/src/group_impl.h:208, verify whether p521_sp_check_label_batch passes declassified-tweak-derived z products into p521_fe_inv_var without leaking secret scan key material."
    why: "Covers the Silent Payments p521_ge_set_all_gej_var caller omitted from the archived fe_inv_var provenance census."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit p521_fe_inv_var call chain in p521_eckey_pubkey_tweak_add when called from keypair_tweak_add fallback"
    question: "In p521/src/eckey_impl.h:120 and p521/src/group_impl.h:138, confirm how p521_ge_set_gej_var passes secret tweak66-dependent Jacobian z into p521_fe_inv_var whenever secp521r1_keypair_tweak_add runs on secp521r1_context_static."
    why: "Directly traces the secret-tweak p521_fe_inv_var path omitted from the archived census."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived null-result provenance census of `p521_fe_inv_var` concludes that `p521_fe_inv_var` sees only public `z` values and never secrets, stating that `p521_ge_set_gej_var` (`p521/src/group_impl.h`, line 138) only converts public or verification points and that `p521_ge_set_all_gej_var` (line 208) only inverts public table `z` values.

## The issue

This discrepancy is about an archived `libsecp521r1` review record, not the SHRINCS scheme itself. At `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, the census omits two non-table production callers. First, under `secp521r1_context_static`, `secp521r1_keypair_tweak_add` (`p521/src/modules/extrakeys/main_impl.h`, lines 112-116) falls back to `p521_eckey_pubkey_tweak_add`, calling `p521_ge_set_gej_var` (`p521/src/eckey_impl.h`, line 120) -> `p521_fe_inv_var` (`group_impl.h`, line 138) on the Jacobian `z` coordinate derived from secret `tweak66`. Second, `p521_sp_check_label_batch` (`p521/src/modules/silentpayments/main_impl.h`, line 475) calls `p521_ge_set_all_gej_var` -> `p521_fe_inv_var` (line 208) on candidate points derived from the Silent Payments tweak `t_k`, not only public generator tables.

## Does it matter

The underlying static-context secret-tweak inversion defect is tracked separately, so this record discrepancy is informational, though claiming `p521_fe_inv_var` never receives secret-derived coordinates contradicts the pinned code.

## What would fix it

Update the archived census to document both the `secp521r1_keypair_tweak_add` static-context fallback into `p521_ge_set_gej_var` and the Silent Payments `p521_sp_check_label_batch` caller of `p521_ge_set_all_gej_var`.

## Words I introduce

None.

## Detailed verification

### 1. Exact statements in `graveyard/GRV-084900.md`

- `title`: `"Answer: fe_inv_var sees only public z values, never secrets"`
- `where_it_broke`: `"Direct sites: group_impl.h line 138 inverts a->z inside ge_set_gej_var, whose production callers convert public or verification points (ecmult table construction, verification fallbacks, public-key tweak addition on a public key); group_impl.h line 208 inverts the batch product of public table z values in set_all_gej_var."`

### 2. Ground truth in `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`

1. `p521/src/modules/extrakeys/main_impl.h:112-116` -> `secp521r1_ec_pubkey_tweak_add_helper` -> `p521_eckey_pubkey_tweak_add` (`p521/src/eckey_impl.h:120`) -> `p521_ge_set_gej_var` -> `p521_fe_inv_var` (`p521/src/group_impl.h:138`) on secret `tweak66`-derived `z` (`FND-106428`).
2. `p521/src/modules/silentpayments/main_impl.h:475` (`p521_sp_check_label_batch`) calls `p521_ge_set_all_gej_var(label_candidates_ge, label_candidates_gej, n_batch)` -> `p521_fe_inv_var` (`p521/src/group_impl.h:208`) on label-candidate points built from Silent Payments tweak `t_k`.

### 3. Reproducible static check

```sh
nl -ba p521/src/modules/extrakeys/main_impl.h | sed -n '112,116p'
nl -ba p521/src/eckey_impl.h | sed -n '116,122p'
nl -ba p521/src/modules/silentpayments/main_impl.h | sed -n '470,480p'
```
