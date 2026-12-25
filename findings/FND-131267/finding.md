---
id: "FND-131267"
type: "finding"
finding_type: "discrepancy"
title: "Archived field_set_int note cites nonexistent function p521_fe_zero"
summary: "An archived null-result note on p521_fe_set_int asserts at line 93 that a = 0 matches p521_fe_zero semantics. Zero occurrences of p521_fe_zero exist in libsecp521r1 at commit 5576d1da; zeroing is performed via p521_fe_set_int(r, 0) and p521_fe_clear."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-symbol citation (p521_fe_zero, 0 matches) at line 93 of archived review record GRV-076353; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-088856"
lease: "LSE-146106"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claim: "GRV-076353 line 93 cites p521_fe_zero semantics, but exact-word search across all 314 tracked files of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches for p521_fe_zero; zero field elements are constructed via p521_fe_set_int(r, 0) (p521/src/field_impl.h:124-131) and cleared via p521_fe_clear (p521/src/field.h)."
assumptions:
  - "Static symbol search and line-level inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-076353.md; no upstream C code was compiled or executed."
evidence: "git grep -w p521_fe_zero returns 0 matches across all 314 tracked files at commit 5576d1da; actual zero-initialization and clearing functions are p521_fe_set_int(r, 0) (p521/src/field_impl.h:124-131, blob 9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46) and p521_fe_clear (p521/src/field.h, blob efe0d041af7df28dacd3845e060377612aa9033d). Answering TASK-088856: in p521/src/modules/schnorrsig/main_impl.h:12-27 (blob 1388b9f9aba2f0ae14d5b561a090cee6b1fba50e), masked66 produced by p521_schnorr_mask_secret is a 66-byte opaque byte string fed solely to SHAKE256 nonce derivation (p521_shake256_v4_write_frame) and is never parsed as a scalar or passed to p521_modinv32_mul_cmp_30; any scalar reaching modinv32 is first canonically reduced modulo n (< n < 2^521) via p521_scalar_to_signed30, satisfying 18x30 bounds."
prior_art: "GRV-076353 audited p521_fe_set_int on IMP-ext-libsecp521r1; differs from prior accepted findings FND-107468 (COD-ext-libsecp521r1-field-safegcd) and FND-106428 (COD-ext-libsecp521r1-schnorr-nonces-protections) by refuting GRV-076353 line 93's nonexistent p521_fe_zero and answering TASK-088856. Checked merged findings, GitHub PR search for GRV-076353 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-076353"
    note: "Refutes nonexistent function name p521_fe_zero at GRV-076353 line 93."
  - type: "cites"
    target: "FND-107468"
    note: "Prior accepted finding on COD-ext-libsecp521r1-field-safegcd; this finding addresses an unrelated symbol discrepancy in GRV-076353."
  - type: "cites"
    target: "FND-106428"
    note: "Prior accepted finding on COD-ext-libsecp521r1-schnorr-nonces-protections; this finding addresses an unrelated symbol discrepancy in GRV-076353."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "124-131"
    symbol: "p521_fe_set_int"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "12-27"
    symbol: "p521_schnorr_mask_secret"
follow_ups:
  - title: "Audit p521_fe_set_int(r, 0) vs p521_fe_clear metadata invariants in field_impl.h"
    question: "In p521/src/field_impl.h, do p521_fe_set_int(r, 0) and p521_fe_clear leave identical magnitude and normalized flags under VERIFY builds?"
    why: "Checks zero-element metadata invariants against the actual field helpers instead of nonexistent p521_fe_zero."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
  - title: "Audit p521_schnorr_mask_secret masked66 buffer lifetime and clearing in schnorrsig/main_impl.h"
    question: "In p521/src/modules/schnorrsig/main_impl.h:12-65, is masked66 passed only to SHAKE256 nonce derivation and explicitly wiped before secp521r1_schnorrsig_sign returns?"
    why: "Confirms the masked secret key buffer is never retained on stack or passed to arithmetic routines."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

In an archived review note on `p521_fe_set_int` in `rbitcoin-org/libsecp521r1`, line 93 states: "`a = 0` gives magnitude 0 (the canonical zero, matching `p521_fe_zero` semantics)."

## The issue

This discrepancy concerns a nonexistent function name in the archived review note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. No function or macro named `p521_fe_zero` exists anywhere in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`0` matches). Zero field elements are produced via `p521_fe_set_int(r, 0)` (`p521/src/field_impl.h:124-131`) or cleared via `p521_fe_clear`.

## Does it matter

Automated symbol indexing or reviewers searching for `p521_fe_zero` find zero matches in the pinned tree, breaking traceability to `p521_fe_set_int` and `p521_fe_clear`. The C code itself is unaffected.

## What would fix it

Replace `p521_fe_zero` at line 93 of the archived review note with `p521_fe_clear` (or `p521_fe_set_int(r, 0)`).

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-076353.md` line 93** states: `a = 0 gives magnitude 0 (the canonical zero, matching p521_fe_zero semantics)`.
- Running `git grep -w p521_fe_zero` across all 314 tracked files of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns **0 matches**.
- Actual zeroing/clearing helpers: `p521_fe_set_int(r, 0)` (`p521/src/field_impl.h:124-131`, blob `9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46`) and `p521_fe_clear` (`p521/src/field.h`, blob `efe0d041af7df28dacd3845e060377612aa9033d`).

## Task Answer (`TASK-088856`)

In `p521/src/modules/schnorrsig/main_impl.h:12-27` (blob `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e`), `p521_schnorr_mask_secret` serializes `sk` into `sk_buf[66]` (top 7 bits of `sk_buf[0]` zero since `sk < n < 2^521`) and XORs it with a 66-byte `schnorr/aux` SHAKE256 mask (`mask[0]` may have all 8 bits set). However, `masked66` is fed exclusively as an opaque byte frame into `p521_shake256_v4_write_frame` for nonce derivation and is **never** loaded as a scalar or passed to `p521_modinv32_mul_cmp_30`. Every value reaching `p521_modinv32_mul_cmp_30` comes from a canonical `p521_scalar` (`< n < 2^521`) or field element (`< p < 2^521`) converted via signed-30 decomposition, satisfying the 18x30 bounds. No defect exists.
