---
id: "FND-136530"
type: "finding"
finding_type: "discrepancy"
title: "Archived adaptor-nonce pin cites nonexistent symbol p521_schnorr_adaptor_nonce"
summary: "Lines 70-75 of an archived nonce-derivation audit pin schnorrsig/main_impl.h:153-160 with symbol p521_schnorr_adaptor_nonce derivation. At commit 5576d1da, p521_schnorr_adaptor_nonce has zero matches; lines 153-160 live inside secp521r1_adaptor_presign."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-symbol pin error in archived record GRV-085023 lines 70-75 (cites nonexistent p521_schnorr_adaptor_nonce instead of enclosing secp521r1_adaptor_presign); no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098708"
lease: "LSE-151765"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claim: "GRV-085023 lines 70-75 pin p521/src/modules/schnorrsig/main_impl.h lines 153-160 under symbol p521_schnorr_adaptor_nonce derivation, whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 no symbol named p521_schnorr_adaptor_nonce exists anywhere in rbitcoin-org/libsecp521r1; lines 153-160 are inline SHAKE256 nonce derivation inside secp521r1_adaptor_presign (L127-209) using domain tag \"schnorr/adaptor/nonce\"."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-085023.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, git grep p521_schnorr_adaptor_nonce returns 0 matches; p521/src/modules/schnorrsig/main_impl.h (blob 1388b9f9aba2f0ae14d5b561a090cee6b1fba50e) lines 153-160 lie directly inside secp521r1_adaptor_presign (L127-209) and call p521_shake256_v4_init(&st, \"schnorr/adaptor/nonce\", 21, 66). Inline note on TASK-098708: p521_gej_impl_double_var (p521/src/group_impl.h:509-515) sets *rzr = 1 on infinity so batch-inversion callers accumulating Z-ratio products do not multiply by 0 and collapse the batch inverse."
prior_art: "GRV-085023 audited nonce derivation on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-schnorr-nonces-protections finding FND-106428 by documenting GRV-085023 line 74's nonexistent symbol p521_schnorr_adaptor_nonce. Checked merged findings, GitHub PR search for GRV-085023 (0 discrepancy PRs on this pin), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "153-160"
    symbol: "secp521r1_adaptor_presign"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L153-L160"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-085023"
  - type: "cites"
    target: "FND-106428"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Verify secp521r1_adaptor_presign at schnorrsig/main_impl.h:153-158 frames all four inputs"
    question: "In p521/src/modules/schnorrsig/main_impl.h:153-158, does p521_shake256_v4_init with tag schnorr/adaptor/nonce frame masked, pk_enc, t_enc, and msg in exact spec order?"
    why: "Audits adaptor nonce framing under the actual secp521r1_adaptor_presign symbol."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify secp521r1_adaptor_presign at schnorrsig/main_impl.h:161-166 rejects zero nonce and infinity R"
    question: "In p521/src/modules/schnorrsig/main_impl.h:161-166, does adaptor presigning fail cleanly when k == 0 or R = k*G + T is infinity?"
    why: "Checks the nonce-zero and infinity-R checks immediately following lines 153-160."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Lines 70-75 of an archived nonce-derivation audit pin `p521/src/modules/schnorrsig/main_impl.h` lines `153-160` under `symbol: p521_schnorr_adaptor_nonce derivation`.

## The issue

At the pinned commit, no C identifier named `p521_schnorr_adaptor_nonce` exists anywhere in `rbitcoin-org/libsecp521r1` (zero matches). Lines `153-160` of `p521/src/modules/schnorrsig/main_impl.h` lie inline inside `secp521r1_adaptor_presign` (lines `127-209`) and initialize SHAKE256 with the domain string `"schnorr/adaptor/nonce"`.

## Does it matter

Recording a nonexistent C identifier in a pin's `symbol` field breaks automated symbol lookup and implies a standalone helper function that does not exist. The C code is unaffected.

## What would fix it

Update line 74 of the archived record to `symbol: "secp521r1_adaptor_presign"` (optionally noting inline `schnorr/adaptor/nonce` derivation).

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` inspection (`5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/modules/schnorrsig/main_impl.h` blob `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e`):**
   - `git grep -n p521_schnorr_adaptor_nonce` returns exit code 1 (0 matches).
   - Lines 153-160 lie directly inside `secp521r1_adaptor_presign` (L127-209) using domain string `"schnorr/adaptor/nonce"`.
   - `graveyard/GRV-085023.md` L73-74: `lines: 153-160`, `symbol: p521_schnorr_adaptor_nonce derivation`.
2. **Inline answer to `TASK-098708`:** `p521_gej_impl_double_var` (`p521/src/group_impl.h:509-515`) sets `*rzr = 1` on infinity so Montgomery batch-inversion callers multiplying `rzr` into a cumulative Z-ratio product avoid multiplying by zero and collapsing the shared inverse.
