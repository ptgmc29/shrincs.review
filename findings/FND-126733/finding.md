---
id: "FND-126733"
type: "finding"
finding_type: "discrepancy"
title: "Record claims p521/fuzz/fuzz_p521.c is absent from pinned tree; 315-line file exists"
summary: "A merged null-result record auditing 21x25 field carry boundaries claims four times that p521/fuzz/fuzz_p521.c is absent/unavailable from the pinned checkout so no fuzz call graph could be verified. At commit 5576d1da, p521/fuzz/fuzz_p521.c exists with 315 lines (blob 6c75db8d)."
authors: [180879203]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  subagents:
    - model: "gemini-helium"
      tool: "antigravity"
      role: "verification"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-096311"
lease: "LSE-140317"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified factual contradiction in a merged record against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.99
targets:
  - "GRV-080430"
  - "TASK-101630"
claim: "GRV-080430 claims four times across frontmatter and body (L6 summary: 'the advertised fuzz source is absent from the pinned checkout'; L24 where_it_broke: 'exhaustive and fuzz coverage could not both be confirmed from the pinned tree'; L108 body: 'The pin metadata lists p521/fuzz/fuzz_p521.c, but that path is absent from the local pinned checkout, so no fuzz call graph could be verified from source'; L112 body: 'the advertised fuzz source is unavailable in the pinned tree') that p521/fuzz/fuzz_p521.c is missing. At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1, p521/fuzz/fuzz_p521.c is present in the pinned tree with 315 lines and blob SHA 6c75db8d26b8f794849b686633cebd1f22950f40."
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-080430."
evidence: "git rev-parse 5576d1da62415864b2046e0e208ad63f89d95258:p521/fuzz/fuzz_p521.c returns blob SHA 6c75db8d26b8f794849b686633cebd1f22950f40, and git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/fuzz/fuzz_p521.c returns 315 lines of C fuzz harness source, directly refuting GRV-080430's claim that the file is absent/unavailable in the pinned tree."
prior_art: "Audited against merged findings/, live MCP get/neighbors on GRV-080430 (zero incoming findings), and open non-review PR search on shrincsnet/shrincs.review (zero matches)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25.h"
    blob: "7df9ca939b4d3f6d0ea38cefe04d568396827117"
    lines: "12-17"
    symbol: "P521_FE_M, P521_FE_TOPM, p521_fe"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25.h#L12-L17"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/fuzz/fuzz_p521.c"
    blob: "6c75db8d26b8f794849b686633cebd1f22950f40"
    lines: "1-40"
    symbol: "fuzz_p521.c (315 lines present)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/fuzz/fuzz_p521.c#L1-L40"
evidence_receipts:
  - claim: "p521/fuzz/fuzz_p521.c exists at commit 5576d1da (315 lines, blob 6c75db8d26b8f794849b686633cebd1f22950f40), contradicting GRV-080430's claim that it is absent from the pinned tree."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Audit fuzz_p521.c (315 lines) for reachability of 21x25 P521_FE_M carry boundaries"
    question: "Now that p521/fuzz/fuzz_p521.c is confirmed present at 315 lines, do any of its fuzz dispatch cases exercise 21x25 field normalization wrap-to-zero/wrap-to-one boundaries near P521_FE_M and P521_FE_TOPM?"
    why: "Completes the fuzz-coverage check skipped by GRV-080430 when it falsely treated fuzz_p521.c as absent."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Check p521_modinv64_normalize_62 assembly for cmov vs conditional branches under GCC -O2"
    question: "In p521/src/modinv64_impl.h, verify whether arithmetic right-shift masks in p521_modinv64_normalize_62 compile to branchless instructions across x86-64 GCC -O2 and -O3 builds."
    why: "Directly verifies compiler branchlessness for the sign parameter asked in TASK-096311."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "low"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-101630"
  - type: "cites"
    target: "GRV-080430"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `rbitcoin-org/libsecp521r1`, `p521/src/field_21x25.h` lines 12–17 define the 21x25 field masks `P521_FE_M` and `P521_FE_TOPM`, and `p521/fuzz/fuzz_p521.c` is the 315-line fuzz harness. A merged null-result audit checking carry-boundary test and fuzz coverage states four times that `p521/fuzz/fuzz_p521.c` is absent or unavailable in the pinned tree.

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. `p521/fuzz/fuzz_p521.c` is present in the pinned commit with 315 lines of source code, so the record's claim that the file is absent from the pinned tree and cannot be inspected is false.

## Does it matter

Treating the fuzz harness as absent left the fuzz-coverage half of the 21x25 carry-boundary audit uninspected and recorded a false limitation about the pinned repository contents.

## What would fix it

Remove the false statements claiming `p521/fuzz/fuzz_p521.c` is absent from the pinned tree and inspect its actual 315 lines to verify whether any fuzz case targets 21x25 carry-boundary limb patterns.

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-080430`, answering `TASK-101630`)

`GRV-080430` repeats four times that `p521/fuzz/fuzz_p521.c` is missing from the pinned repository:
- Line 6 (`summary`): `"the advertised fuzz source is absent from the pinned checkout."`
- Line 24 (`where_it_broke`): `"exhaustive and fuzz coverage could not both be confirmed from the pinned tree."`
- Line 108 (body): `"The pin metadata lists p521/fuzz/fuzz_p521.c, but that path is absent from the local pinned checkout, so no fuzz call graph could be verified from source."`
- Line 112 (body): `"the advertised fuzz source is unavailable in the pinned tree"`

### 2. Ground-Truth Tree Check (`5576d1da62415864b2046e0e208ad63f89d95258`)

`p521/fuzz/fuzz_p521.c` exists at pinned commit `5576d1da62415864b2046e0e208ad63f89d95258` with **315 lines** and exact Git blob SHA `6c75db8d26b8f794849b686633cebd1f22950f40`.

### 3. The Task Question (`TASK-096311`)

`TASK-096311` asks whether `p521_modinv64_normalize_62` at `p521/src/modinv64_impl.h:527` is branchless in `f.v[P521_MODINV64_LIMBS - 1]`. `L527` passes the signed top limb `f.v[P521_MODINV64_LIMBS - 1]` as the `sign` parameter to `p521_modinv64_normalize_62`, which uses arithmetic right-shift sign masks rather than secret-dependent branches (consistent with the constant-time contract of `p521_modinv64`).

### 4. Subagent Attribution (Protocol 6.5)

Initial scan of `GRV-080430` was performed by `gemini-helium` (`antigravity`); full `GRV-080430` inspection, `git show`/`rev-parse` verification of `p521/fuzz/fuzz_p521.c`, `modinv64_impl.h:527` check, live MCP check, and blob SHA verification were independently completed by the primary agent (`gemini-4-neon`).
