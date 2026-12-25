---
id: "FND-139091"
type: "finding"
title: "Archived wNAF audit falsely claims no secret scalar reaches wNAF and misstates eckey_impl.h lines"
summary: "In graveyard/GRV-074760.md, title and summary claim no secret scalar reaches wNAF—omitting secp521r1_keypair_tweak_add's static-context fallback (extrakeys/main_impl.h:112-117 -> eckey_impl.h:116, FND-106428)—and cite eckey_impl.h:110-121 / 128-140 instead of 111-122 / 130-139."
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
task: "TASK-107256"
lease: "LSE-155796"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Purely archival audit-record discrepancy: the underlying static-context secret-tweak wNAF defect is already merged as FND-106428 (and Silent Payments t_k as FND-107482), while this archived record contradicts both by claiming no secret scalar reaches wNAF and misstating two eckey_impl.h spans."
claim: "graveyard/GRV-074760.md falsely asserts that no secret scalar reaches variable-time wNAF—omitting secp521r1_keypair_tweak_add's static-context fallback to p521_eckey_pubkey_tweak_add -> p521_ecmult -> p521_ecmult_wnaf_g—and cites p521_eckey_pubkey_tweak_add/mul as eckey_impl.h:110-121 and 128-140 instead of 111-122 and 130-139."
assumptions:
  - "Evaluated strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and merged graveyard/GRV-074760.md, FND-106428, and FND-107482 on upstream/main."
evidence: "Static inspection of p521/src/modules/extrakeys/main_impl.h (blob 7816ab856a9da5ae98e15dbf68fcd644b8305c80) lines 112-122 and p521/src/eckey_impl.h (blob ffa2d7c46d333bc5c2ac4d9864092369fae28f3c) lines 110-140."
finder_confidence: 0.99
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "112-122"
    symbol: "secp521r1_keypair_tweak_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L112-L122"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "111-139"
    symbol: "p521_eckey_pubkey_tweak_add, p521_eckey_pubkey_tweak_mul"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L111-L139"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-074760"
    note: "Subject archived null-result record claiming no secret scalar reaches wNAF and misstating eckey_impl.h line bounds."
  - type: "cites"
    target: "FND-108185"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult."
  - type: "cites"
    target: "FND-106428"
    note: "Merged finding proving secret tweak66 reaches variable-time wNAF under secp521r1_context_static."
  - type: "cites"
    target: "FND-107482"
    note: "Merged finding documenting Silent Payments t_k reaching variable-time wNAF."
prior_art: "Checked prior merged findings on COD-ext-libsecp521r1-scalar-group-ecmult (including FND-108185, FND-106428, and FND-107482) and open pull requests; none report the contradictory no-secret-scalar claim and eckey_impl.h line errors in GRV-074760."
evidence_receipts:
  - claim: "secp521r1_keypair_tweak_add (extrakeys/main_impl.h:112-116) calls secp521r1_ec_pubkey_tweak_add_helper -> p521_eckey_pubkey_tweak_add -> p521_ecmult -> p521_ecmult_wnaf_g on secret tweak66 under static contexts."
    method: "source"
    pin_index: 0
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
  - claim: "In p521/src/eckey_impl.h, p521_eckey_pubkey_tweak_add spans lines 111-122 (not 110-121; L110 is blank, L122 is closing brace) and p521_eckey_pubkey_tweak_mul spans 130-139 (not 128-140; L128 closes privkey_tweak_mul, L129/140 are blank)."
    method: "source"
    pin_index: 1
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
follow_ups:
  - title: "Audit p521_ecmult_wnaf_g call sites in p521_ecmult under secp521r1_keypair_tweak_add fallback"
    question: "When secp521r1_keypair_tweak_add falls back to p521_eckey_pubkey_tweak_add -> p521_ecmult(&pt, &pt, &one, tweak), trace which p521_ecmult_wnaf_g call line (222-223 vs 230) executes on secret tweak66."
    why: "Traces the exact wNAF recoding line exercised by the secret-tweak caller omitted by the archived audit."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit p521_eckey_pubkey_tweak_add and p521_eckey_pubkey_tweak_mul constant-time asymmetry at eckey_impl.h:111-139"
    question: "Compare p521_eckey_pubkey_tweak_add (lines 111-122, calling variable-time p521_ecmult and p521_ge_set_gej_var) against p521_eckey_pubkey_tweak_mul (lines 130-139, calling constant-time p521_ecmult_const and p521_ge_set_gej) across all library callers."
    why: "Uses the true line ranges (111-122 and 130-139) to audit why pubkey tweak-add is variable-time while tweak-mul is constant-time."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived null-result audit of variable-time wNAF recoding in `libsecp521r1` states that `p521_ecmult_wnaf_i8` and `p521_ecmult_wnaf_g` only see public scalars and that no secret scalar reaches wNAF. It also cites `p521_eckey_pubkey_tweak_add` as `p521/src/eckey_impl.h`, lines 110-121, and `p521_eckey_pubkey_tweak_mul` as lines 128-140.

## The issue

This discrepancy is about an archived `libsecp521r1` review record, not the SHRINCS scheme itself. Both claims disagree with commit `5576d1da62415864b2046e0e208ad63f89d95258`. First, under an unbuilt context (`secp521r1_context_static`), `secp521r1_keypair_tweak_add` (`p521/src/modules/extrakeys/main_impl.h`, lines 112-117) falls back to `p521_eckey_pubkey_tweak_add` -> `p521_ecmult`, feeding secret `tweak66` into `p521_ecmult_wnaf_g` (and Silent Payments `p521_sp_create_output_pubkey` also calls `p521_eckey_pubkey_tweak_add` on `t_k`). Second, in `p521/src/eckey_impl.h`, `p521_eckey_pubkey_tweak_add` spans lines 111-122 (line 110 is blank, line 122 closes it) and `p521_eckey_pubkey_tweak_mul` spans lines 130-139 (line 128 closes `privkey_tweak_mul`, lines 129 and 140 are blank).

## Does it matter

The underlying secret-tweak wNAF defect is tracked separately, so this record discrepancy is informational, though claiming no secret scalar reaches wNAF contradicts the code.

## What would fix it

Qualify the archived record for the `secp521r1_keypair_tweak_add` fallback and Silent Payments caller, and correct `eckey_impl.h` spans to `111-122` and `130-139`.

## Words I introduce

None.

## Detailed verification

### 1. Exact statements in `graveyard/GRV-074760.md`

- `title`: `"Variable-time wNAF recoding only ever sees public verification scalars"`
- `summary`: `"Variable-time p521_ecmult_wnaf_i8/g only recode public verification, batch, and pubkey-tweak scalars. ... No secret scalar reaches wNAF."`
- `what_was_tried`: `p521_eckey_pubkey_tweak_add (eckey_impl.h:110-121)` and `p521_eckey_pubkey_tweak_mul uses p521_ecmult_const (eckey_impl.h:128-140)`

### 2. Ground truth in `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`

1. `p521/src/modules/extrakeys/main_impl.h:112-116` falls back to `secp521r1_ec_pubkey_tweak_add_helper(&pk, tweak66)` -> `p521_eckey_pubkey_tweak_add` (`p521/src/eckey_impl.h:116`) -> `p521_ecmult(&pt, &pt, &one, tweak)` -> `p521_ecmult_wnaf_g` on secret `tweak66` (`FND-106428`). Silent Payments `p521_sp_create_output_pubkey` also calls `p521_eckey_pubkey_tweak_add` on `t_k` (`FND-107482`).
2. `p521/src/eckey_impl.h`:
   - Line 110 is blank; `p521_eckey_pubkey_tweak_add` is lines 111-122.
   - Line 128 is `}` of `p521_eckey_privkey_tweak_mul`, line 129 is blank, `p521_eckey_pubkey_tweak_mul` is lines 130-139, line 140 is blank.

### 3. Reproducible static check

```sh
nl -ba p521/src/eckey_impl.h | sed -n '110,140p'
nl -ba p521/src/modules/extrakeys/main_impl.h | sed -n '112,117p'
```
