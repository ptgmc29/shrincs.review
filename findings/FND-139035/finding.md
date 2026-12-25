---
id: "FND-139035"
type: "finding"
finding_type: "discrepancy"
title: "Archived ecmult_multi audit cites comment line ecmult.h:26 instead of L27"
summary: "An archived audit of p521_ecmult_multi_var cites its declaration at p521/src/ecmult.h:26. At commit 5576d1da, p521/src/ecmult.h line 26 is only the explanatory comment line, whereas the declaration 'static int p521_ecmult_multi_var(...)' is on line 27."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective -1 line-number error in archived record GRV-079523 line 25 (citing comment line p521/src/ecmult.h:26 instead of declaration line 27 for p521_ecmult_multi_var); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099593"
lease: "LSE-155740"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-079523 line 25 cites 'p521_ecmult_multi_var (p521/src/ecmult.h:26)', whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 p521/src/ecmult.h line 26 is the comment '/* Multi-multiply: r = inp_g_sc * G + sum_{i=0}^{n-1} sc_i * pt_i (variable time). */' and the declaration of p521_ecmult_multi_var is on line 27."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-079523.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/ecmult.h (blob 122c2f78a136d48dc41e77c589f217bdfdd2a9a0) has L26 '/* Multi-multiply: r = inp_g_sc * G + sum_{i=0}^{n-1} sc_i * pt_i (variable time). */' and L27 'static int p521_ecmult_multi_var(...);', contradicting GRV-079523 L25. Inline answer to TASK-099593: yes, in p521/src/modinv32_impl.h:80-83 (blob c12dd1872493b669593e0f4769da8660484751cf), copying volatile vcond_negate = sign >> 31 (L80) once into non-volatile cond_negate (L82) before '(v[i] ^ cond_negate) - cond_negate' (L83) prevents unsequenced multiple volatile reads in one expression (C UB) while retaining the volatile optimization barrier against compiler branch conversion."
prior_art: "GRV-079523 audited stack cleanup and failure-atomic *r in p521_ecmult_multi_var on COD-ext-libsecp521r1-scalar-group-ecmult; differs from prior COD-ext-libsecp521r1-field-safegcd finding FND-107468 by documenting GRV-079523 line 25 citing comment line ecmult.h:26 instead of L27. Checked merged findings, GitHub PR search for GRV-079523 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult.h"
    blob: "122c2f78a136d48dc41e77c589f217bdfdd2a9a0"
    lines: "26-27"
    symbol: "p521_ecmult_multi_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult.h#L26-L27"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "80-84"
    symbol: "p521_modinv32_normalize_30"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L80-L84"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-079523"
  - type: "cites"
    target: "FND-107468"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Does p521_modinv32_normalize_30 L80-83 preserve exact two's-complement negation on cond_negate = -1?"
    question: "In p521/src/modinv32_impl.h lines 80-83, when sign < 0 gives vcond_negate = cond_negate = -1, does (v[i] ^ cond_negate) - cond_negate negate every limb in [-M30, 2*M30] without signed int32_t overflow?"
    why: "Confirms overflow-free branchless two's-complement limb negation in normalize_30."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521/src/ecmult.h L26-27 document and declare p521_ecmult_multi_var as variable-time?"
    question: "In p521/src/ecmult.h lines 26-27, is p521_ecmult_multi_var declared exclusively for variable-time public multi-scalar multiplication with secp521r1_musig_pubkey_agg as its only production caller?"
    why: "Verifies the exact public-only declaration and caller scope of p521_ecmult_multi_var."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived `p521_ecmult_multi_var` audit states in its findings summary that "`p521_ecmult_multi_var` (`p521/src/ecmult.h:26`) is strictly a variable-time public multi-scalar multiplication."

## The issue

In `p521/src/ecmult.h` at the pinned commit, line 26 is only the one-line comment `/* Multi-multiply: r = inp_g_sc * G + sum_{i=0}^{n-1} sc_i * pt_i (variable time). */`, not the function declaration. The declaration `static int p521_ecmult_multi_var(...)` is one line lower on line 27.

## Does it matter

Impact is informational only. The variable-time public-only contract of `p521_ecmult_multi_var` is unaffected, but citing line 26 for the declaration is off by one line.

## What would fix it

Update `p521/src/ecmult.h:26` to `p521/src/ecmult.h:27` (or `26-27` to include both the comment and declaration).

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-079523.md` line 25 (`p521_ecmult_multi_var (p521/src/ecmult.h:26)`).
2. Verified `p521/src/ecmult.h` (blob `122c2f78a136d48dc41e77c589f217bdfdd2a9a0`) at commit `5576d1da62415864b2046e0e208ad63f89d95258`: L26 is the comment and L27 is `static int p521_ecmult_multi_var(...);`.
3. Checked `git grep GRV-079523 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-079523` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
4. Inline answer to `TASK-099593`: Yes. In `p521/src/modinv32_impl.h` lines 80–83 (blob `c12dd1872493b669593e0f4769da8660484751cf`), copying `volatile int32_t vcond_negate = sign >> 31` (L80) once into non-volatile `cond_negate` (L82) before `(v[i] ^ cond_negate) - cond_negate` (L83) eliminates unsequenced dual volatile reads (C UB) while preserving the `volatile` barrier that prevents the compiler from converting the masked negation into a secret-dependent branch.
