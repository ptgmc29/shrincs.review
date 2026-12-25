---
id: "FND-131171"
type: "finding"
title: "p521_sp_label_lookup does not exist in silentpayments/main_impl.h"
summary: "TASK-088220: hash[0]&=0x01 + set_b66 sets overflow on [n, 2^521-1] and reduces via set_b66_wide with P521_SCALAR_VERIFY(r) (scalar_impl.h:206, 218). Merged GRV-072817 L71 cites nonexistent p521_sp_label_lookup in silentpayments/main_impl.h (real: p521_sp_check_label_batch L460)."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-088220"
lease: "LSE-145990"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects a nonexistent Silent Payments helper name cited in merged GRV-072817 without alleging a defect in libsecp521r1."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, after hash[0] &= 0x01 (silentpayments/main_impl.h:61, 101), p521_scalar_set_b66 (scalar_impl.h:209-224) sets overflow = (hi != 0) | p521_sc_gte_n(w) at line 218—rejecting every candidate in [n, 2^521 - 1] including n and p—and calls p521_scalar_set_b66_wide (line 222) which enforces VERIFY_CHECK(carry == 0), p521_sc_csub_n VERIFY_CHECK(cond == 0 || cond == 1) (line 95), and P521_SCALAR_VERIFY(r) (line 206). Merged GRV-072817 follow_ups line 71 cites a nonexistent function p521_sp_label_lookup; repo-wide grep returns 0 matches, and p521/src/modules/silentpayments/main_impl.h (blob 6c109d312c71c08a3f45acb6a9fe7493c84b7fb6) defines p521_sp_check_label_batch at line 460 (and p521_sp_label_load at line 300)."
targets:
  - "GRV-072817"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Static read-only inspection of graveyard/GRV-072817.md on upstream/main and manifest-pinned blobs of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository C code was compiled or executed."
evidence: "Static read of silentpayments/main_impl.h:61-65,101-109 and scalar_impl.h:90-102,176-224 confirms exact >= n rejection and VERIFY bounds. Repo-wide git grep -w p521_sp_label_lookup returns 0 matches; silentpayments/main_impl.h:460 defines p521_sp_check_label_batch."
finder_confidence: 0.99
prior_art: "Answers TASK-088220 and corrects merged GRV-072817 (2026-12-18). Extends prior COD-ext-libsecp521r1-field-safegcd work (FND-107468). Verified via git grep on upstream/main findings/, GitHub PR search for GRV-072817, and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "90-102"
    symbol: "p521_sc_csub_n"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L90-L102"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "209-224"
    symbol: "p521_scalar_set_b66"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L209-L224"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "460-476"
    symbol: "p521_sp_check_label_batch"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L460-L476"
evidence_receipts:
  - claim: "p521_scalar_set_b66 (scalar_impl.h:209-224) flags overflow on all values >= n and invokes set_b66_wide with P521_SCALAR_VERIFY(r) (L206) and csub_n VERIFY_CHECK (L95)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static read of manifest-pinned blob 8278df4baf268279963cdadd4825db7f699ccb2d; no code built or run."
  - claim: "p521_sp_label_lookup has 0 occurrences repo-wide; silentpayments/main_impl.h:460 defines p521_sp_check_label_batch."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static read and repo-wide grep at commit 5576d1da62415864b2046e0e208ad63f89d95258; no code built or run."
links:
  - type: "cites"
    target: "GRV-072817"
    note: "Target merged graveyard record corrected by this discrepancy"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "FND-107468"
    note: "Prior merged finding on COD-ext-libsecp521r1-field-safegcd"
follow_ups:
  - title: "Does p521_sp_check_label_batch handle n_labels equal to zero without dereferencing labels array?"
    question: "In p521/src/modules/silentpayments/main_impl.h lines 460-515, verify how p521_sp_check_label_batch behaves when n_labels == 0 (or labels == NULL) and whether the batch inversion path safely skips empty label scans."
    why: "Confirms zero-label recipient scans cannot dereference NULL or read uninitialized batch buffers."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_silentpayments_recipient_scan_outputs reject duplicate label tweaks before batch inversion?"
    question: "In p521/src/modules/silentpayments/main_impl.h lines 550-650, check whether duplicate or colliding labels passed to secp521r1_silentpayments_recipient_scan_outputs are rejected or deterministically resolved by lowest index."
    why: "Clarifies recipient scanning behavior when caller supplies duplicate Silent Payments labels."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In `p521/src/modules/silentpayments/main_impl.h` lines 61-65 and 101-109, the 66-byte SHAKE256 output is masked with `&= 0x01` and passed to `p521_scalar_set_b66`, which sets `overflow` via `p521_sc_gte_n` and reduces via `p521_scalar_set_b66_wide` with `P521_SCALAR_VERIFY`. Separately, an earlier review note on `p521_sp_create_shared_secret` titles its first follow-up `Is public_component guaranteed non-infinity on the labelled receiver path through p521_sp_label_lookup?`.

## The issue

This report is about that earlier review note on `libsecp521r1`, not a bug in the C library. First, `p521_scalar_set_b66` rejects every masked candidate `>= n` (including `n` and `p = 2^521 - 1`) via `p521_sc_gte_n` at line 218, and `P521_SCALAR_VERIFY(r)` at line 206 plus `VERIFY_CHECK(cond == 0 || cond == 1)` at line 95 catch any unreduced scalar in debug builds. Second, `p521_sp_label_lookup` does not exist anywhere in `libsecp521r1`; label matching in `p521/src/modules/silentpayments/main_impl.h` is performed by `p521_sp_check_label_batch` (line 460) and `p521_sp_label_load` (line 300).

## Does it matter

Yes, for review accuracy. Naming a nonexistent function `p521_sp_label_lookup` in the follow-up title breaks code search for reviewers auditing Silent Payments label scanning.

## What would fix it

Replace `p521_sp_label_lookup` at line 71 of the review note with `p521_sp_check_label_batch` (`p521/src/modules/silentpayments/main_impl.h:460`).

## Words I introduce

None.

## Detailed Analysis

### 1. Answer to TASK-088220 (`hash[0] &= 0x01`, `set_b66`, and `VERIFY_CHECK` bounds)
- In `p521/src/modules/silentpayments/main_impl.h:61-65` and `101-109` (blob `6c109d312c71c08a3f45acb6a9fe7493c84b7fb6`), `&= 0x01` masks the top 7 bits so the candidate lies in `[0, 2^521 - 1]`.
- `p521_scalar_set_b66` (`p521/src/scalar_impl.h:209-224`, blob `8278df4baf268279963cdadd4825db7f699ccb2d`) computes `ov = (int)(hi != 0) | p521_sc_gte_n(w)` at line 218, setting `*overflow = 1` for every value in `[n, 2^521 - 1]` (including `n` and `p = 2^521 - 1`), and calls `p521_scalar_set_b66_wide` (line 222), where `p521_sc_csub_n` checks `VERIFY_CHECK(cond == 0 || cond == 1)` at line 95 and `P521_SCALAR_VERIFY(r)` enforces `r < n` at line 206.

### 2. Discrepancy in Merged `GRV-072817`
- `GRV-072817` `follow_ups[0].title` (line 71) states: `"Is public_component guaranteed non-infinity on the labelled receiver path through p521_sp_label_lookup?"`.
- Whole-word `git grep -w p521_sp_label_lookup` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns 0 matches.
- Manifest-pinned `p521/src/modules/silentpayments/main_impl.h` (blob `6c109d312c71c08a3f45acb6a9fe7493c84b7fb6`) defines `static size_t p521_sp_check_label_batch(...)` at line 460 and `static int p521_sp_label_load(...)` at line 300.
