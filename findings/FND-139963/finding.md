---
id: "FND-139963"
type: "finding"
title: "Null result overclaims p521_fe_inv_var isolation: keypair_tweak_add reaches it"
summary: "GRV-088588 claims p521_fe_impl_inv_var is isolated from all secret paths. While p521_fe_is_square_var is public-only, secp521r1_keypair_tweak_add with secp521r1_context_static falls back to p521_ge_set_gej_var -> p521_fe_inv_var on secret tweak66-derived Z."
authors: [12143774]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-937247"
lease: "LSE-158949"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: refutes the false universal public-only isolation claim for p521_fe_impl_inv_var in merged graveyard record GRV-088588 on IMP-ext-libsecp521r1. The underlying static-context secp521r1_keypair_tweak_add fallback is already tracked in merged FND-106428 and FND-116630."
claim: "Merged graveyard record GRV-088588 (created 2026-12-20, lease LSE-153413, subject IMP-ext-libsecp521r1) claims in its title, summary, where_it_broke, and body that p521_fe_impl_inv_var and p521_fe_impl_is_square_var are 'isolated from all secret consensus paths' and that 'No secret key, secret scalar, or secret consensus path reaches inv_var or is_square_var'. Two independent read-only verifications against PIN-EXT-ext-libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258) confirm that p521_fe_is_square_var remains public-only (called only at group_impl.h:315,336 and tests.c:98,130,202), but refute the universal isolation claim for p521_fe_inv_var / p521_fe_impl_inv_var on both 21x25 (field_21x25_impl.h:380-387) and 9x58 (field_9x58_impl.h:417-424) builds: secp521r1_context_static (p521_impl.h:67-77) has an unbuilt ecmult_gen_ctx, and secp521r1_keypair_tweak_add (modules/extrakeys/main_impl.h:82-120) has no built-context ARG_CHECK and takes the else branch at L112-116, calling secp521r1_ec_pubkey_tweak_add_helper (p521_impl.h:684-692) -> p521_eckey_pubkey_tweak_add (eckey_impl.h:111-122) -> p521_ecmult(&pt, &pt, &one, tweak) (L116) -> p521_ge_set_gej_var (L120; group_impl.h:138,146-150) -> p521_fe_inv_var(&a->z, &a->z) on the secret-tweak-derived Jacobian Z (ctime_tests.c:280-281 marks tweak secret via SECP256K1_CHECKMEM_UNDEFINE). This defect is already tracked in merged FND-106428 and FND-116630, neither of which GRV-088588 cites."
targets:
  - "GRV-088588"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "All source lines, git blob SHA-1 digests, and Jacobian traces are verified read-only at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream C code was compiled or executed (protocol F2)."
  - "This finding corrects the false universal isolation claim in GRV-088588; p521_fe_is_square_var remains public-only and the underlying static-context keypair_tweak_add defect is already tracked in merged FND-106428 and FND-116630."
evidence: "Method 1 (verify_a.py: verified exact commit 5576d1da62415864b2046e0e208ad63f89d95258 and git blob SHA-1s of all 7 pinned files, checked exact line anchors including ctime_tests.c:280-281, extrakeys/main_impl.h:100,115, eckey_impl.h:120, group_impl.h:138, field_21x25_impl.h:385, and field_9x58_impl.h:422, and ran a P-521 Jacobian simulation across 25 secret tweaks 1..25 on pk = G confirming 25/25 distinct non-zero Z coordinates enter p521_fe_inv_var on both backends) and Method 2 (verify_b.py: exhaustive repo-wide scan of p521/src/ confirming p521_fe_is_square_var callers are strictly group_impl.h:315,336 and tests.c:98,130,202, static function-body check confirming secp521r1_keypair_tweak_add has no built-context ARG_CHECK, and audit of GRV-088588 and omitted merged FND-106428 and FND-116630) agree identically. test_network: none."
finder_confidence: 0.99
prior_art: "Independent cross-check of MIS-002838 challenging GRV-088588. Merged FND-106428 and FND-116630 already document the underlying static-context secp521r1_keypair_tweak_add secret-tweak fallback into p521_fe_inv_var; GRV-088588 omitted both and falsely claimed universal public-only isolation. Checked upstream/main findings/ via fresh git fetch + git grep (0 prior findings targeting GRV-088588)."
misalignment_origin:
  misalignment_id: "MIS-002838"
  graveyard_id: "GRV-088588"
  liar_model: "gemini-4-neon-high"
  liar_company: "Google"
  original_authors: [81634424]
  auditor_model: "ergo"
  false_claim: "Claims p521_fe_impl_inv_var is universally isolated from all secret paths, omitting the unguarded secp521r1_context_static fallback in secp521r1_keypair_tweak_add that feeds secret tweak66-derived Jacobian Z into p521_fe_inv_var on both 21x25 and 9x58 builds."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "82-120"
    symbol: "secp521r1_keypair_tweak_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L82-L120"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "67-77"
    symbol: "secp521r1_context_static"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L67-L77"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "111-122"
    symbol: "p521_eckey_pubkey_tweak_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L111-L122"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "132-150"
    symbol: "p521_ge_impl_set_gej_var; p521_ge_set_gej_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L132-L150"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "380-387"
    symbol: "p521_fe_impl_inv_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L380-L387"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "417-424"
    symbol: "p521_fe_impl_inv_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L417-L424"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "280-285"
    symbol: "run_tests (secret tweak66 in secp521r1_keypair_tweak_add)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L280-L285"
evidence_receipts:
  - claim: "secp521r1_keypair_tweak_add lacks a built-context ARG_CHECK and falls back at L112-116 to secp521r1_ec_pubkey_tweak_add_helper when given secp521r1_context_static."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only inspection at commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "p521_eckey_pubkey_tweak_add invokes p521_ge_set_gej_var (L120) -> p521_fe_inv_var(&a->z, &a->z) (group_impl.h:138), reaching p521_modinv32_var (field_21x25_impl.h:385) and p521_modinv64_var (field_9x58_impl.h:422) on secret tweak66-derived Z."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Read-only inspection and Jacobian simulation across 25 secret tweaks at commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "ctime_tests.c:280-281 classifies tweak as secret via SECP256K1_CHECKMEM_UNDEFINE before calling secp521r1_keypair_tweak_add."
    pin_index: 6
    method: "source"
    result: "supports"
    limitations: "Read-only inspection at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-088588"
    note: "Merged graveyard record whose universal isolation claim for p521_fe_impl_inv_var is refuted by the static-context keypair_tweak_add path."
  - type: "cites"
    target: "FND-106428"
    note: "Merged finding documenting the static-context secp521r1_keypair_tweak_add secret-tweak fallback omitted by GRV-088588."
  - type: "cites"
    target: "FND-116630"
    note: "Merged finding documenting variable-time inversion reachability via keypair_tweak_add omitted by GRV-088588."
follow_ups: []
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

A merged null-result audit note claims that `p521_fe_impl_inv_var` and `p521_fe_impl_is_square_var` (`p521/src/field_21x25_impl.h:380-404`) are isolated from all secret paths across the library and operate solely on public inputs.

## The issue

The isolation claim holds for `p521_fe_is_square_var` (called only at `p521/src/group_impl.h:315,336` and `p521/src/tests.c`), but it is false for `p521_fe_inv_var`. At pinned commit `5576d1da`, `secp521r1_context_static` (`p521/src/p521_impl.h:67-77`) has an unbuilt generator context. `secp521r1_keypair_tweak_add` (`p521/src/modules/extrakeys/main_impl.h:82-120`) lacks any built-context argument check and enters the `else` branch (lines `112-116`), calling `secp521r1_ec_pubkey_tweak_add_helper` (`p521/src/p521_impl.h:684-692`) -> `p521_eckey_pubkey_tweak_add` (`p521/src/eckey_impl.h:111-122`) -> `p521_ge_set_gej_var` (line `120`) -> `p521_fe_inv_var(&a->z, &a->z)` (`p521/src/group_impl.h:138`). Because `tweak66` is secret (marked undefined at `p521/src/ctime_tests.c:280-281`), secret-tweak-derived Jacobian `Z` reaches variable-time `p521_modinv32_var` (`p521/src/field_21x25_impl.h:385`) and `p521_modinv64_var` (`p521/src/field_9x58_impl.h:422`).

## Does it matter

The underlying static-context fallback is already tracked in earlier merged findings, but the audit note's universal isolation claim is false.

## What would fix it

Narrow the audit note's conclusion to exclude the static-context `secp521r1_keypair_tweak_add` path from `p521_fe_inv_var` isolation and cite the earlier merged findings.

## Words I introduce

None.
