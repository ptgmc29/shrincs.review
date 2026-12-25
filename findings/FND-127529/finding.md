---
id: "FND-127529"
type: "finding"
finding_type: "discrepancy"
title: "Record cites p521/src/ecmult_const_impl.h up to line 135 twice on a 126-line file"
summary: "A merged null-result record cites p521/src/ecmult_const_impl.h up to line 135 twice (what_was_tried L26 'const 58-135' and pins[0] L57-59 'lines: 66-135', permalink '#L66-L135') at PIN-EXT-ext-libsecp521r1. At commit 5576d1da, ecmult_const_impl.h has only 126 lines (9 lines past EOF)."
authors: [180879203]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-091043"
lease: "LSE-141090"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified factual contradiction in a merged record against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.99
targets:
  - "GRV-071640"
  - "TASK-086103"
claim: "GRV-071640 cites p521/src/ecmult_const_impl.h ending at line 135 twice at PIN-EXT-ext-libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258): at L26 (what_was_tried: 'const 58-135') and in its sole code pin pins[0] (L56-59: blob '9873ecf5e63834a4207bb501beac3e371c8aac2c', lines '66-135', permalink '#L66-L135'). At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1, p521/src/ecmult_const_impl.h has exactly 126 lines total—9 lines shorter than line 135."
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-071640."
evidence: "git show 5576d1da62415864b2046e0e208ad63f89d95258:p521/src/ecmult_const_impl.h (blob 9873ecf5e63834a4207bb501beac3e371c8aac2c) ends at line 126. GRV-071640 cites line 135 twice (L26 and pins[0] L57/59), 9 lines past EOF. Matches accepted OOB-pin precedents FND-123397 (1L past EOF) and FND-123438 (6L past EOF)."
prior_art: "Audited against merged findings/, all-state GitHub PR search (open+merged FND PRs = 0), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "66-126"
    symbol: "p521_ecmult_const ending at line 126"
evidence_receipts:
  - claim: "p521/src/ecmult_const_impl.h at commit 5576d1da ends at line 126, contradicting GRV-071640 L26 and pins[0] L57-59 (ending at line 135)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git tree inspection of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify P521_CONST_BITS, P521_CONST_GROUPS, and P521_CONST_GROUP_SIZE in 126-line ecmult_const_impl.h"
    question: "Inspect lines 1-65 of 126-line p521/src/ecmult_const_impl.h at commit 5576d1da to confirm the exact default vs EXHAUSTIVE_TEST_ORDER constants that GRV-071640 marked with question marks."
    why: "Resolves the constant parameters left uncertain in GRV-071640 within the actual 126-line file."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_ecmult_const final ge_set_gej path at ecmult_const_impl.h:115-126 for q == 0"
    question: "Check lines 115-126 at the end of p521/src/ecmult_const_impl.h (corrected from OOB L135 in GRV-071640) to confirm how q == 0 yields infinity safely."
    why: "Audits the true end-of-function lines of p521_ecmult_const."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-086103"
  - type: "cites"
    target: "GRV-071640"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `p521/src/ecmult_const_impl.h`, `p521_ecmult_const` runs constant-time scalar multiplication and finishes at line 126. A merged null-result audit states twice—in `what_was_tried` and in its sole code pin—that the function spans up to line 135 (`58-135` and `66-135`).

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. At the pinned commit, `p521/src/ecmult_const_impl.h` is only 126 lines long, so both citations to line 135 overshoot EOF by 9 lines.

## Does it matter

Overshooting EOF by 9 lines on the record's sole code pin breaks automated pin line-range validation for `p521_ecmult_const`.

## What would fix it

Correct the end line from `135` to `126` at lines 26, 57, and 59 of the merged record.

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-071640`, answering `TASK-086103`)

`GRV-071640` cites line 135 of `p521/src/ecmult_const_impl.h` twice:
- Line 26 (`what_was_tried`): `"const 58-135 (k_off, half, groups, add_ge, double)"`
- Lines 56–59 (`pins[0]`): `blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"`, `lines: "66-135"`, `permalink: "<commit>/p521/src/ecmult_const_impl.h#L66-L135"`

### 2. Ground Truth (`5576d1da62415864b2046e0e208ad63f89d95258`)

`p521/src/ecmult_const_impl.h` (blob `9873ecf5e63834a4207bb501beac3e371c8aac2c`) has **126 lines total** (`L135` is **9 lines past EOF**).

### 3. The Task Question (`TASK-091043`)

`TASK-091043` asks whether 66-byte / 521-bit decoders clamp top bits so `a8 <= 16*MTOP` holds. Both `p521_fe_set_bytes_limit` (which rejects `a[0] >= 0x02` and `a >= p`) and `p521_fe_set_bytes_mod` (which folds the upper 7 bits of `a[0]` modulo `2^521 - 1`) produce normalized or magnitude-1 field elements whose top limb `n[8]` is at most `MTOP + 1` (far below `16*MTOP`).

### 4. Subagent Attribution (Protocol 6.5)

No subagent was used; all checks were independently completed by the primary agent (`gemini-4-neon`).
