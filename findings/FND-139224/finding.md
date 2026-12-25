---
id: "FND-139224"
type: "finding"
title: "Archived ecmult_compute_table audit falsely claims eckey p521_ge_set_gej_var site is verified public"
summary: "In graveyard/GRV-079981.md, follow_ups[0] asserts the eckey p521_ge_set_gej_var site (eckey_impl.h:120) is verified public and body calls eckey_impl.h:116 public pubkey tweak-add, omitting keypair_tweak_add's static-context secret fallback (extrakeys/main_impl.h:112-116, FND-106428)."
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
task: "TASK-105389"
lease: "LSE-156180"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Purely archival audit-record discrepancy: the underlying static-context secret-tweak inversion defect is already merged as FND-106428, while this record contradicts it by stating that the eckey p521_ge_set_gej_var and p521_ecmult call sites have been verified public-only."
claim: "graveyard/GRV-079981.md claims the eckey p521_ge_set_gej_var site (eckey_impl.h:120) has been verified public and that eckey_impl.h:116 supplies only public inputs, omitting secp521r1_keypair_tweak_add's static-context fallback (extrakeys/main_impl.h:112-116) which feeds secret tweak66 into eckey_impl.h:116 and 120 (FND-106428)."
assumptions:
  - "Evaluated strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and merged graveyard/GRV-079981.md and FND-106428 on upstream/main."
evidence: "Static inspection of p521/src/modules/extrakeys/main_impl.h (blob 7816ab856a9da5ae98e15dbf68fcd644b8305c80) lines 112-116, p521/src/eckey_impl.h (blob ffa2d7c46d333bc5c2ac4d9864092369fae28f3c) lines 111-122, and p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7) lines 131-145."
finder_confidence: 0.99
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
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
    symbol: "p521_eckey_pubkey_tweak_add calling p521_ecmult and p521_ge_set_gej_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L111-L122"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "131-145"
    symbol: "p521_ge_impl_set_gej_var calling p521_fe_inv_var at line 138"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L131-L145"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-079981"
    note: "Subject archived null-result record asserting eckey p521_ge_set_gej_var and p521_ecmult sites are verified public."
  - type: "cites"
    target: "FND-107468"
    note: "Prior merged finding on COD-ext-libsecp521r1-field-safegcd."
  - type: "cites"
    target: "FND-108185"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult."
  - type: "cites"
    target: "FND-106428"
    note: "Merged finding proving secret tweak66 reaches p521_ecmult (eckey_impl.h:116) and p521_ge_set_gej_var (eckey_impl.h:120) under secp521r1_context_static."
prior_art: "Checked prior merged findings on COD-ext-libsecp521r1-field-safegcd (FND-107468), COD-ext-libsecp521r1-scalar-group-ecmult (FND-108185), and FND-106428 plus open pull requests; none report the false public-only claim for eckey_impl.h:116,120 in GRV-079981."
evidence_receipts:
  - claim: "secp521r1_keypair_tweak_add (extrakeys/main_impl.h:112-116) falls back to secp521r1_ec_pubkey_tweak_add_helper(&pk, tweak66) on secret tweak66 when ecmult_gen_ctx is unbuilt."
    method: "source"
    pin_index: 0
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
  - claim: "p521_eckey_pubkey_tweak_add calls p521_ecmult (eckey_impl.h:116) with secret tweak66 as ng and p521_ge_set_gej_var (eckey_impl.h:120) on the resulting Jacobian point."
    method: "source"
    pin_index: 1
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
  - claim: "p521_ge_impl_set_gej_var (group_impl.h:138) calls variable-time p521_fe_inv_var on the tweak66-dependent Jacobian z."
    method: "source"
    pin_index: 2
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
follow_ups:
  - title: "Audit eckey_impl.h:116-120 public-only assumptions across p521_ecmult_compute_table and runtime callers"
    question: "Verify whether any other caller of p521_eckey_pubkey_tweak_add besides secp521r1_keypair_tweak_add fallback passes secret tweaks into p521_ecmult (eckey_impl.h:116) and p521_ge_set_gej_var (eckey_impl.h:120)."
    why: "Ensures all callers of eckey_impl.h:116-120 are classified accurately after correcting the public-only claim."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit p521_ecmult_compute_table_impl.h inclusion guard and EXHAUSTIVE_TEST_ORDER table builder"
    question: "Confirm in p521/src/ecmult_compute_table_impl.h:16-49 and p521/src/tests_exhaustive_order_impl.h:28,378 that no library translation unit includes ecmult_compute_table_impl.h under any build option."
    why: "Confirms the offline-only isolation of the primary table builder audited by the subject record."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived null-result audit of `p521_ecmult_compute_table` enumerates runtime `p521_ge_set_gej_var` sites including `p521/src/eckey_impl.h`, line 120, and states in its first follow-up rationale that the `schnorrsig`, `eckey`, `verify`, and `silentpayments` sites have been verified public, so only `musig`, `ellsq`, and `recovery` remain places where variable-time inversion on secret-derived coordinates could hide. Its body also classifies `p521/src/eckey_impl.h`, line 116 as public-key tweak-add only.

## The issue

This discrepancy is about an archived `libsecp521r1` review record, not the SHRINCS scheme itself. At `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, the `eckey` `p521_ge_set_gej_var` site (`p521/src/eckey_impl.h`, line 120) is not public-only. Under `secp521r1_context_static`, `secp521r1_keypair_tweak_add` (`p521/src/modules/extrakeys/main_impl.h`, lines 112-116) falls back to `secp521r1_ec_pubkey_tweak_add_helper(&pk, tweak66)` -> `p521_eckey_pubkey_tweak_add` on the secret 66-byte `tweak66`. Line 116 passes `tweak66` into variable-time `p521_ecmult`, and line 120 passes the resulting secret-dependent Jacobian `r` into `p521_ge_set_gej_var` -> `p521_fe_inv_var` (`p521/src/group_impl.h`, line 138).

## Does it matter

The underlying static-context secret-tweak defect is tracked separately, so this record discrepancy is informational, though stating the `eckey` site has been verified public misleads follow-up auditors into skipping a known secret-tweak inversion site.

## What would fix it

Update the archived record to note that `p521/src/eckey_impl.h`, lines 116 and 120 receive secret `tweak66` whenever `secp521r1_keypair_tweak_add` runs under an unbuilt context (`extrakeys/main_impl.h`, lines 112-116).

## Words I introduce

None.

## Detailed verification

### 1. Exact statements in `graveyard/GRV-079981.md`

- `reusable_parts` (line 60): `"runtime sites at eckey_impl.h:120, ..."`
- `follow_ups[0].why` (line 115): `"Only the offline precompute path and the schnorrsig/eckey/verify/silentpayments sites have been verified public; the remaining module call sites have not been individually traced and are the last places where a variable-time inversion on secret-derived coordinates could hide."`
- Body (line 141): `"Every production caller of p521_ecmult supplies a public point: ... eckey_impl.h:116 (pubkey tweak-add) ..."`

### 2. Ground truth in `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`

1. `p521/src/modules/extrakeys/main_impl.h:112-116`: `secp521r1_keypair_tweak_add` calls `secp521r1_ec_pubkey_tweak_add_helper(&pk, tweak66)` under `secp521r1_context_static` without declassifying `tweak66` (`FND-106428`).
2. `p521/src/eckey_impl.h:116,120`: `p521_ecmult(&r, &pt, &one, tweak)` computes `r = 1*pk + tweak66*G` via variable-time wNAF and `p521_ge_set_gej_var(key, &r)` inverts `r.z` via `p521_fe_inv_var` (`group_impl.h:138`).

### 3. Reproducible static check

```sh
nl -ba p521/src/modules/extrakeys/main_impl.h | sed -n '112,116p'
nl -ba p521/src/eckey_impl.h | sed -n '111,122p'
nl -ba p521/src/group_impl.h | sed -n '131,145p'
```
