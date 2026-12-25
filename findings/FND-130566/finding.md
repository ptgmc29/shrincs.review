---
id: "FND-130566"
type: "finding"
finding_type: "discrepancy"
title: "Archived modinv note cites nonexistent API secp521r1_ecdsa_sig_sign"
summary: "An archived null-result note on scalar inversion refers at line 215 to external API users of secp521r1_ecdsa_sig_sign. Zero occurrences exist at commit 5576d1da; internal signing is p521_ecdsa_sig_sign (ecdsa.h:22) and the public API is secp521r1_ecdsa_sign (secp521r1.h:275)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-symbol citation at line 215 of archived review record GRV-076743 that misnames the ECDSA signing API in rbitcoin-org/libsecp521r1; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097312"
lease: "LSE-145200"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-076743 line 215 refers to external API users of secp521r1_ecdsa_sig_sign, but exact-word search across all 314 tracked files of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches for secp521r1_ecdsa_sig_sign; the internal static helper is p521_ecdsa_sig_sign (p521/src/ecdsa.h:22, p521/src/ecdsa_impl.h:183) and the exported external API is secp521r1_ecdsa_sign (p521/include/secp521r1.h:275)."
assumptions:
  - "Static symbol search and line-level inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-076743.md; no upstream C code was compiled or executed."
evidence: "git grep -w secp521r1_ecdsa_sig_sign returns 0 matches across all 314 tracked files at commit 5576d1da. Actual declarations are static p521_ecdsa_sig_sign at p521/src/ecdsa.h:22 (blob 8c16d24141deb2b218b93edadd2bcde66cff3f75) and SECP521R1_API secp521r1_ecdsa_sign at p521/include/secp521r1.h:275 (blob af846ba67a23e32a20e0dd7029c91af005a806dd). Answering TASK-097312: in p521/src/ecmult_impl.h:97-119 (blob 013586ad1456fa80b01f699955f872480ee61c04), p521_fe_negate(&r->y, &r->y, 1) at lines 105 and 117 computes 2*p - y (magnitude 2); because secp521r1 has prime order n and no point on the curve has y == 0, every valid precomputed table entry has y != 0, and even if y were 0 the result 2*p is congruent to 0 mod p and handled safely by downstream field operations."
prior_art: "GRV-076743 audited p521_scalar_inverse at x = 0 on COD-ext-libsecp521r1-scalar-group-ecmult; differs from prior accepted finding FND-108164 on COD-ext-libsecp521r1-scalar-group-ecmult by refuting GRV-076743 line 215's nonexistent secp521r1_ecdsa_sig_sign and answering TASK-097312. Checked merged findings, GitHub PR search for GRV-076743 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-076743"
    note: "Refutes nonexistent API name secp521r1_ecdsa_sig_sign at GRV-076743 line 215."
  - type: "cites"
    target: "FND-108164"
    note: "Prior accepted finding on COD-ext-libsecp521r1-scalar-group-ecmult; this finding addresses an unrelated symbol discrepancy in GRV-076743."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "270-280"
    symbol: "secp521r1_ecdsa_sign"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "97-119"
    symbol: "p521_ecmult_table_get_ge and p521_ecmult_table_get_ge_storage"
follow_ups:
  - title: "Audit p521_ecdsa_sig_sign caller scalar reduction before p521_scalar_inverse"
    question: "Do all call sites of internal p521_ecdsa_sig_sign in p521/src/p521_impl.h guarantee strictly reduced nonzero nonce and seckey scalars before scalar inversion?"
    why: "Directs scalar-reduction verification to the actual internal signing function p521_ecdsa_sig_sign."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Audit secp521r1_ecdsa_sign low-S normalization and zero-output clearing on failure"
    question: "Does public secp521r1_ecdsa_sign in p521/src/p521_impl.h clear the output signature buffer on every error or retry path?"
    why: "Verifies public ECDSA signing API hygiene under the real exported symbol secp521r1_ecdsa_sign."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

In an archived review note on constant-time scalar inversion in `rbitcoin-org/libsecp521r1`, line 215 asks to audit whether any release-build caller — "including external API users of `secp521r1_ecdsa_sig_sign`" — can pass an unreduced scalar `x >= n` to `p521_scalar_inverse`.

## The issue

This discrepancy concerns a nonexistent API symbol name in the archived review note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. No function named `secp521r1_ecdsa_sig_sign` exists anywhere in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`. The internal static helper is `p521_ecdsa_sig_sign` (`p521/src/ecdsa.h:22`, `p521/src/ecdsa_impl.h:183`), and the public external signing API is `secp521r1_ecdsa_sign` (`p521/include/secp521r1.h:275`).

## Does it matter

Automated symbol indexing or reviewers searching for `secp521r1_ecdsa_sig_sign` find zero matches and may incorrectly assume internal scalar-level signing is exposed to external API callers. The C code itself is unaffected.

## What would fix it

Replace `secp521r1_ecdsa_sig_sign` at line 215 of the archived review note with `secp521r1_ecdsa_sign` (for external API users) or `p521_ecdsa_sig_sign` (for the internal static helper).

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-076743.md` line 215** states: `audit whether any release-build caller (including external API users of secp521r1_ecdsa_sig_sign or future Schnorr/adaptor code) can pass an unreduced scalar x >= n to p521_scalar_inverse`.
- Running `git grep -w secp521r1_ecdsa_sig_sign` across all 314 tracked files of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns **0 matches**.
- Actual symbols:
  - Internal static helper: `p521_ecdsa_sig_sign` (`p521/src/ecdsa.h:22`, blob `8c16d24141deb2b218b93edadd2bcde66cff3f75`; `p521/src/ecdsa_impl.h:183`).
  - Exported external API: `secp521r1_ecdsa_sign` (`p521/include/secp521r1.h:275`, blob `af846ba67a23e32a20e0dd7029c91af005a806dd`).

## Task Answer (`TASK-097312`)

In `p521/src/ecmult_impl.h:97-119` (blob `013586ad1456fa80b01f699955f872480ee61c04`), `p521_fe_negate(&r->y, &r->y, 1)` at lines 105 and 117 negates a magnitude-1 normalized `y`-coordinate (producing magnitude 2 via `2*p - y`). Because NIST P-521 has prime group order `n`, no valid affine curve point has `y = 0` (2-torsion does not exist), so no valid table entry ever feeds `y = 0` to `p521_fe_negate`; furthermore, even on a synthetic zero input `2*p` represents `0 mod p` cleanly within magnitude 2 and reduces to canonical zero on normalization. No defect exists at lines 105 or 117.
