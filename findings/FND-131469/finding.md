---
id: "FND-131469"
type: "finding"
title: "affine rescaling review cites nonexistent p521_ecmult_multi_batch at ecmult_impl.h:556"
summary: "An archived libsecp521r1 review pins p521/src/ecmult_impl.h lines 556-607 with symbol p521_ecmult_multi_batch (line 56), but that symbol does not exist anywhere in libsecp521r1; line 556 defines p521_ecmult_strauss_batch."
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
task: "TASK-102650"
lease: "LSE-146315"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-085310 line 56 labels p521/src/ecmult_impl.h lines 556-607 with nonexistent symbol p521_ecmult_multi_batch; zero occurrences exist in rbitcoin-org/libsecp521r1, where line 556 defines p521_ecmult_strauss_batch."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-085310"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "554-576"
    symbol: "p521_ecmult_strauss_batch"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L554-L576"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/tools/gen_curve.py"
    blob: "6e467acfad26909f08b2526063b4dc77e17cf932"
    lines: "118-122"
    symbol: "swu_exc_x"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/tools/gen_curve.py#L118-L122"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "21-22"
    symbol: "P521_SWU_EXC_X_LIMBS"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L21-L22"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-085310"
    note: "Archived null-result record whose pin at lines 52-57 attributes nonexistent symbol p521_ecmult_multi_batch to ecmult_impl.h:556-607."
  - type: "cites"
    target: "FND-113440"
    note: "Prior finding on COD-ext-libsecp521r1-scalar-group-ecmult; this record reports a nonexistent symbol in GRV-085310 and confirms P521_SWU_EXC_X_LIMBS matches gen_curve.py."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-repo grep confirms p521_ecmult_multi_batch has 0 occurrences in rbitcoin-org/libsecp521r1; p521/src/ecmult_impl.h line 556 defines p521_ecmult_strauss_batch. Separately, gen_curve.py lines 118-120 compute swu_exc_x = B / (Z * A) mod p and emit P521_SWU_EXC_X_LIMBS at lines 159 (21x25) and 183 (9x58), matching curves/secp521r1.h."
prior_art: "Checked upstream/main findings (including FND-113440) and graveyard records plus MCP duplicate_check; no existing finding reports GRV-085310's nonexistent p521_ecmult_multi_batch pin symbol."
severity_argument: "Informational record discrepancy: P521_SWU_EXC_X_LIMBS matches gen_curve.py with no code bug; the error is solely the nonexistent symbol name in GRV-085310 line 56."
evidence_receipts:
  - claim: "p521_ecmult_multi_batch appears 0 times in rbitcoin-org/libsecp521r1; p521/src/ecmult_impl.h line 556 defines p521_ecmult_strauss_batch."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "p521/tools/gen_curve.py lines 118-120, 159, and 183 derive and emit P521_SWU_EXC_X_LIMBS = B / (Z * A) mod p into secp521r1.h."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Direct inspection of code generator at commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Does ellsq/main_impl.h use P521_SWU_EXC_X_LIMBS strictly for the Z*u^2 == 0 exceptional case?"
    question: "In p521/src/modules/ellsq/main_impl.h, verify how P521_SWU_EXC_X_LIMBS is selected when the simplified SWU denominator vanishes (tv2 == 0) and confirm the resulting point satisfies y^2 = x^3 - 3x + b."
    why: "Verifies the runtime consumer of P521_SWU_EXC_X_LIMBS beyond generator parity."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_ecmult_strauss_batch restore scratch checkpoint on every early return?"
    question: "In p521/src/ecmult_impl.h lines 556-630, check every failure and return path inside p521_ecmult_strauss_batch to confirm secp256k1_scratch_apply_checkpoint is always called after secp256k1_scratch_checkpoint at line 574."
    why: "Confirms the Strauss batch routine never leaks scratch allocations on callback failure or allocation exhaustion."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` review titled "Null result: in-place P-521 affine rescaling tolerates inverse aliases", lines 52 through 57 reference `p521/src/ecmult_impl.h` lines 556 through 607 under the symbol name `p521_ecmult_multi_batch`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library or the SHRINCS scheme. The function name `p521_ecmult_multi_batch` does not exist anywhere in `libsecp521r1`; line 556 of `p521/src/ecmult_impl.h` actually defines `p521_ecmult_strauss_batch`.

## Does it matter

Impact is informational only. `P521_SWU_EXC_X_LIMBS` in `curves/secp521r1.h` matches the SWU exceptional coordinate in `gen_curve.py` with no library defect, but citing a nonexistent symbol breaks symbol lookups on the archived review.

## What would fix it

Replace `symbol: p521_ecmult_multi_batch` at line 56 of that archived review with `symbol: p521_ecmult_strauss_batch`.

## Words I introduce

None.

## Detailed Technical Verification

### 1. Answer to Assigned Task (`TASK-102650`)

`TASK-102650` asks whether `P521_SWU_EXC_X_LIMBS` matches the SWU exceptional coordinate in `p521/tools/gen_curve.py`.

Inspecting `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`:
- `p521/tools/gen_curve.py` (`blob=6e467acfad26909f08b2526063b4dc77e17cf932`, lines 118-120) computes `swu_exc_x = (ref.B * pow((swu_z * ref.A) % p, p - 2, p)) % p` with `swu_z = ref.SWU_Z = -4 mod p` and `ref.A = -3 mod p`.
- Lines 159 and 183 emit `#define P521_SWU_EXC_X_LIMBS` in 21x25 and 9x58 limb representations directly into `p521/src/curves/secp521r1.h` (lines 21 and 45), so the header macro matches `gen_curve.py` identically.

### 2. Objective Discrepancy in `graveyard/GRV-085310.md` (Line 56)

`graveyard/GRV-085310.md` lines 52-57 record `path: p521/src/ecmult_impl.h`, `lines: 556-607`, `symbol: p521_ecmult_multi_batch`.
Repository-wide search finds **zero** occurrences of `p521_ecmult_multi_batch`. At line 556 of `p521/src/ecmult_impl.h` (`blob=013586ad1456fa80b01f699955f872480ee61c04`), the function is `static int p521_ecmult_strauss_batch(...)`.
