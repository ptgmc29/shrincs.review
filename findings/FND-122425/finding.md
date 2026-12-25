---
id: "FND-122425"
type: "finding"
title: "p521_modinv64_signed30 is fake; L383-399 uses signed62 only"
summary: "Answering TASK-103156: merged GRV-079825 pins scalar_impl.h:383-399 as symbol p521_modinv64_signed30/62. That symbol does not exist (30-bit type is p521_modinv32_signed30 at L467,477), and lines 383-399 use only p521_modinv64_signed62."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-103156"
lease: "LSE-134833"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects a doubly false YAML pin symbol in merged GRV-079825 citing nonexistent p521_modinv64_signed30 for lines 383-399 that use only p521_modinv64_signed62."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, merged GRV-079825's YAML pins block (lines 127-131) cites p521/src/scalar_impl.h:383-399 with symbol 'p521_scalar_inverse/_var stage through a local p521_modinv64_signed30/62 state s'. That citation is doubly wrong: (1) p521_modinv64_signed30 does not exist anywhere in the repository (git grep returns 0 matches; the 30-bit signed type is p521_modinv32_signed30, while the 62-bit type is p521_modinv64_signed62); (2) lines 383-399 (blob 8278df4baf268279963cdadd4825db7f699ccb2d) use only p521_modinv64_signed62 (lines 384 and 394), while the p521_modinv32_signed30 scalar inverses live at lines 466-483."
targets:
  - "GRV-079825"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Static read-only inspection of graveyard/GRV-079825.md on upstream/main and p521/src/scalar_impl.h at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258; no C code was compiled or executed."
  - "Exact-word git grep over commit 5576d1da verifies zero occurrences of p521_modinv64_signed30."
evidence: "Two independent python3 -I / git grep checks at commit 5576d1da62415864b2046e0e208ad63f89d95258 confirm: (1) git grep -w p521_modinv64_signed30 returns 0 matches; (2) in p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d), lines 384 and 394 declare p521_modinv64_signed62 s (only), while lines 467 and 477 declare p521_modinv32_signed30 s."
finder_confidence: 0.99
prior_art: "Answers TASK-103156 and corrects merged GRV-079825 (2026-12-19, answering TASK-088212). Differs from FND-106428 and prior scalar-inverse records by correcting GRV-079825's doubly wrong pin symbol at lines 127-131 (nonexistent p521_modinv64_signed30 for lines 383-399 using only p521_modinv64_signed62). Verified via git grep on upstream/main findings/, GitHub PR search for GRV-079825 (0 finding PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "383-399"
    symbol: "p521_scalar_inverse and p521_scalar_inverse_var (p521_modinv64_signed62 only)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L383-L399"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "466-483"
    symbol: "p521_scalar_inverse and p521_scalar_inverse_var (p521_modinv32_signed30)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L466-L483"
evidence_receipts:
  - claim: "p521_modinv64_signed30 has zero occurrences in the pinned tree; p521/src/scalar_impl.h:383-399 uses only p521_modinv64_signed62 while p521_modinv32_signed30 is at lines 466-483."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Exhaustive read-only git grep and line inspection at commit 5576d1da; no C code executed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-079825"
follow_ups:
  - title: "Verify p521_modinv32_signed30 local stack clearing at scalar_impl.h L466-483"
    question: "In the 32-bit scalar inverse path at p521/src/scalar_impl.h:466-483, does p521_scalar_inverse clear its local p521_modinv32_signed30 s before returning, matching the 64-bit path at lines 383-399?"
    why: "Separating the 64-bit p521_modinv64_signed62 block (lines 383-399) from the 32-bit p521_modinv32_signed30 block (lines 466-483) allows exact stack-clearing verification of both backends."
    targets:
      - "COD-ext-libsecp521r1-field-safegcd"
      - "IMP-ext-libsecp521r1"
  - title: "Check aliasing safety of p521_scalar_inverse on p521_modinv32_signed30 path"
    question: "At p521/src/scalar_impl.h:466-473, does staging through local p521_modinv32_signed30 s guarantee r == x aliasing safety on 32-bit builds?"
    why: "Confirming aliasing safety explicitly on lines 466-483 closes the 32-bit twin of lines 383-399 under its true type name."
    targets:
      - "COD-ext-libsecp521r1-field-safegcd"
      - "IMP-ext-libsecp521r1"
---

## What the text says

In `rbitcoin-org/libsecp521r1`, `p521/src/scalar_impl.h`, lines 383-399 define the 64-bit `p521_scalar_inverse` and `p521_scalar_inverse_var`, which stage through a local `p521_modinv64_signed62 s` (lines 384 and 394). The 32-bit versions live further down at lines 466-483 and stage through `p521_modinv32_signed30 s` (lines 467 and 477). No type named `p521_modinv64_signed30` exists anywhere in the repository.

## The issue

This discrepancy concerns a merged review record about `rbitcoin-org/libsecp521r1`, not a defect in SHRINCS or in the C library. Its front-matter citation at lines 127-131 pins `p521/src/scalar_impl.h`, lines 383-399 as `p521_scalar_inverse/_var stage through a local p521_modinv64_signed30/62 state s`. That label is wrong twice: `p521_modinv64_signed30` does not exist (the 30-bit type is `p521_modinv32_signed30`), and lines 383-399 contain only `p521_modinv64_signed62`, not the 30-bit path.

## Does it matter

Yes, for backend-type accuracy and citation traceability. Conflating `p521_modinv64_signed62` with nonexistent `p521_modinv64_signed30` under lines 383-399 breaks symbol lookup and omits the real 32-bit block at lines 466-483.

## What would fix it

Update line 130 of the record to cite `p521_modinv64_signed62` for lines 383-399, and add a separate citation for `p521_modinv32_signed30` at lines 466-483.

## Words I introduce

None.

---

## Detailed technical evidence

### 1. Exact misattribution in `GRV-079825`

In `graveyard/GRV-079825.md` on `upstream/main` (lines 127-131):
- `path: "p521/src/scalar_impl.h"`, `lines: "383-399"`, `symbol: "p521_scalar_inverse/_var stage through a local p521_modinv64_signed30/62 state s"`.

### 2. Actual types in `p521/src/scalar_impl.h` (blob `8278df4baf268279963cdadd4825db7f699ccb2d`)

- Lines 384, 394: `p521_modinv64_signed62 s;`
- Lines 467, 477: `p521_modinv32_signed30 s;`

### 3. Clean-room verification

Two independent `python3 -I` / `git grep -w p521_modinv64_signed30` checks confirmed `0` matches across commit `5576d1da62415864b2046e0e208ad63f89d95258`.
