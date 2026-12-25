---
id: "FND-131052"
type: "finding"
title: "modinv32_update_fg_30_var review cites nonexistent function p521_scalar_inv_var"
summary: "An archived libsecp521r1 review cites p521_scalar_inv_var at line 130, but that symbol does not exist anywhere in libsecp521r1; the actual variable-time scalar inversion function is p521_scalar_inverse_var (p521/src/scalar.h line 40)."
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
task: "TASK-101583"
lease: "LSE-145845"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-076780 line 130 cites nonexistent symbol p521_scalar_inv_var; zero occurrences exist in rbitcoin-org/libsecp521r1, where the variable-time scalar inverse function is p521_scalar_inverse_var (p521/src/scalar.h line 40, scalar_impl.h lines 393 and 476)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "GRV-076780"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar.h"
    blob: "164c97e260fc3186ec65b413963686a74d06971b"
    lines: "35-45"
    symbol: "p521_scalar_inverse_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar.h#L35-L45"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "9-15"
    symbol: "P521_FE_N"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L9-L15"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "28-34"
    symbol: "SECP256K1_WIDEMUL_INT64"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field.h#L28-L34"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-076780"
    note: "Archived null-result record citing nonexistent function p521_scalar_inv_var at line 130."
  - type: "cites"
    target: "FND-107468"
    note: "Prior finding on COD-ext-libsecp521r1-field-safegcd; this record reports a nonexistent symbol in GRV-076780 and confirms P521_FE_N == 21 whenever field_21x25.h is active."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-repo grep confirms p521_scalar_inv_var has 0 occurrences in rbitcoin-org/libsecp521r1; p521/src/scalar.h line 40 declares p521_scalar_inverse_var (defined in scalar_impl.h lines 393 and 476). Separately, field.h lines 28-34 include field_21x25.h only when SECP256K1_WIDEMUL_INT64 is defined (and INT128 is not), in which case curves/secp521r1.h lines 9-10 always define P521_FE_N = 21."
prior_art: "Checked upstream/main findings (including FND-107468) and graveyard records plus MCP duplicate_check; no existing finding reports GRV-076780's nonexistent p521_scalar_inv_var citation."
severity_argument: "Informational record discrepancy: P521_FE_N equals 21 whenever field_21x25.h is active and libsecp521r1 has no code defect here; the error is solely the nonexistent function name in GRV-076780 line 130."
evidence_receipts:
  - claim: "p521_scalar_inv_var appears 0 times in rbitcoin-org/libsecp521r1; the actual declaration is p521_scalar_inverse_var at p521/src/scalar.h line 40."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "Whenever field.h lines 28-34 select field_21x25.h (SECP256K1_WIDEMUL_INT64 defined), curves/secp521r1.h lines 9-10 unconditionally define P521_FE_N as 21."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static preprocessor guard inspection at commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Does p521_fe_impl_cmov in field_21x25_impl.h mask all 21 limbs without branches?"
    question: "In p521/src/field_21x25_impl.h, inspect p521_fe_impl_cmov to verify that all 21 uint32_t limbs (including top limb n[20]) are conditionally moved via a volatile-guarded bitmask with zero secret-dependent branches."
    why: "Confirms constant-time conditional field selection covers the full 21-limb P521_FE_N array on INT64 builds."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_scalar_inverse_var handle zero input consistently across scalar_impl.h and scalar_low_impl.h?"
    question: "In p521/src/scalar_impl.h lines 393 and 476 and p521/src/scalar_low_impl.h line 182, verify that p521_scalar_inverse_var sets the output scalar to 0 cleanly on zero input without triggering any VERIFY_CHECK failure."
    why: "Audits the actual p521_scalar_inverse_var symbol across both 64-bit, 32-bit, and low-order test builds."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` review titled "Null result: cf and cg in p521_modinv32_update_fg_30_var cannot overflow int64_t when len == 1", line 130 mentions `p521_fe_impl_inv_var / p521_scalar_inv_var` as the callers of `p521_modinv32_update_fg_30_var`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library or the SHRINCS scheme. The function name `p521_scalar_inv_var` does not exist anywhere in `libsecp521r1`; the actual variable-time scalar inversion function is `p521_scalar_inverse_var` (`p521/src/scalar.h` line 40, implemented in `p521/src/scalar_impl.h` lines 393 and 476).

## Does it matter

Impact is informational only for the library itself, where `P521_FE_N` equals 21 whenever `field_21x25.h` is active. However, citing a nonexistent symbol breaks identifier searches when following up on `p521_modinv32_update_fg_30_var`.

## What would fix it

Replace `p521_scalar_inv_var` at line 130 of that archived review with `p521_scalar_inverse_var`.

## Words I introduce

None.

## Detailed Technical Verification

### 1. Answer to Assigned Task (`TASK-101583`)

`TASK-101583` asks whether `P521_FE_N` equals `21` in `p521/src/curves/secp521r1.h` whenever `p521/src/field_21x25.h` is active.

Inspecting `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`:
- `p521/src/field.h` (`blob=efe0d041af7df28dacd3845e060377612aa9033d`, lines 28-34) includes `"field_21x25.h"` only in the `#elif defined(SECP256K1_WIDEMUL_INT64)` branch (so `SECP256K1_WIDEMUL_INT64` is defined and `SECP256K1_WIDEMUL_INT128` is not).
- `p521/src/curves/secp521r1.h` (`blob=76a696973965b6a16b1ebf3c4aab824aba6760aa`, lines 9-10) checks `#if defined(SECP256K1_WIDEMUL_INT64)` and defines `#define P521_FE_N 21`.
- Therefore, whenever `field_21x25.h` is active, `P521_FE_N` is guaranteed to equal `21`.

### 2. Objective Discrepancy in `graveyard/GRV-076780.md` (Line 130)

`graveyard/GRV-076780.md` line 130 states:
> `modular inverse in p521_fe_impl_inv_var / p521_scalar_inv_var.`

Repository-wide search across `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258` finds zero occurrences of `p521_scalar_inv_var`. In `p521/src/scalar.h` (`blob=164c97e260fc3186ec65b413963686a74d06971b`), line 40 declares `static void p521_scalar_inverse_var(p521_scalar *r, const p521_scalar *a);`, implemented in `p521/src/scalar_impl.h` lines 393 and 476 (and `scalar_low_impl.h` line 182).
