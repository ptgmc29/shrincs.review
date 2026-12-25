---
id: "FND-135012"
type: "finding"
finding_type: "discrepancy"
title: "Archived packed66 parity audit cites nonexistent header schnorr_impl.h"
summary: "An archived packed66 parity-extraction audit states p521_eckey_pubkey_serialize_packed is called from the sign path at schnorr_impl.h L64 (line 95). At commit 5576d1da, schnorr_impl.h does not exist (0 matches); the pinned file is p521/src/modules/schnorrsig/main_impl.h:64."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-filename discrepancy in archived record GRV-076122 line 95 citing schnorr_impl.h L64 instead of p521/src/modules/schnorrsig/main_impl.h:64; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098050"
lease: "LSE-150207"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claim: "GRV-076122 line 95 states that p521_eckey_pubkey_serialize_packed is called from the Schnorr sign path at schnorr_impl.h L64, whereas no file named schnorr_impl.h exists anywhere in rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (0 matches); the actual call site at line 64 resides in p521/src/modules/schnorrsig/main_impl.h."
assumptions:
  - "Read-only file-tree inspection and grep of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-076122.md; no upstream C code was compiled or executed."
evidence: "Running git ls-files '*schnorr_impl*' at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns 0 matches. The Schnorr signing call p521_eckey_pubkey_serialize_packed(&R, r_enc) resides at line 64 of p521/src/modules/schnorrsig/main_impl.h (blob 1388b9f9aba2f0ae14d5b561a090cee6b1fba50e). Inline note on TASK-098050: y-negation in p521/src/field_9x58_impl.h and field_21x25_impl.h uses biased subtraction c - a->n[i] where c = 2*(m+1)*P521_FE_M (and TOPM), guaranteeing non-negative unsigned differences without borrow/underflow whenever magnitude <= m."
prior_art: "GRV-076122 audited packed66 y-parity extraction after normalization on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-schnorr-nonces-protections finding FND-106428 by documenting GRV-076122 line 95's nonexistent schnorr_impl.h filename. Checked merged findings, GitHub PR search for GRV-076122 (0 discrepancy PRs on GRV-076122), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "60-66"
    symbol: "secp521r1_schnorrsig_sign"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L60-L66"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-076122"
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
  - title: "Verify p521/src/modules/schnorrsig/main_impl.h line 64 normalizes R before packed66 serialization"
    question: "Does the call to p521_eckey_pubkey_serialize_packed at p521/src/modules/schnorrsig/main_impl.h:64 receive a non-infinity affine point R with valid field magnitudes?"
    why: "Checks the actual Schnorr signing caller at p521/src/modules/schnorrsig/main_impl.h:64."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521/src/modules/schnorrsig/main_impl.h line 65 passes the 66-byte packed R directly to p521_schnorr_challenge"
    question: "Does secp521r1_schnorrsig_sign at p521/src/modules/schnorrsig/main_impl.h:64-66 feed the exact serialized r_enc buffer to p521_schnorr_challenge and signature output?"
    why: "Confirms byte-exact binding between serialized R and the Schnorr challenge digest."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Line 95 of an archived packed66 parity-extraction audit states that `p521_eckey_pubkey_serialize_packed` is called from the Schnorr signing path at `schnorr_impl.h` line 64.

## The issue

No file named `schnorr_impl.h` exists anywhere in the pinned repository. The Schnorr signing call `p521_eckey_pubkey_serialize_packed(&R, r_enc)` at line 64 resides in `p521/src/modules/schnorrsig/main_impl.h`.

## Does it matter

Citing a nonexistent filename in the evidence body breaks direct path lookup for reviewers verifying the Schnorr signing call site. The C implementation is unaffected.

## What would fix it

Replace `schnorr_impl.h L64` on line 95 of the archived record with `p521/src/modules/schnorrsig/main_impl.h:64`.

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` inspection (`5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/modules/schnorrsig/main_impl.h` blob `1388b9f9aba2f0ae14d5b561a090cee6b1fba50e`):**
   - `git ls-files '*schnorr_impl*'` returns **0 matches**.
   - `p521/src/modules/schnorrsig/main_impl.h:64` executes `p521_eckey_pubkey_serialize_packed(&R, r_enc);`.
   - `graveyard/GRV-076122.md` line 95 writes `(called from the sign path at schnorr_impl.h L64)`.
2. **Inline answer to `TASK-098050`:** Field negation (`p521_fe_negate`) uses biased multiple `2*(m+1)*p` per limb (`P521_FE_M` and `P521_FE_TOPM`) so every unsigned limb subtraction `c - a->n[i]` stays non-negative without borrow/underflow whenever input magnitude is `<= m`.
