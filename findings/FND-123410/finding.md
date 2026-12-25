---
id: "FND-123410"
type: "finding"
title: "Wide-decode blinding review wrongly attributes blinding to v4 SHAKE256 framing and cites OOB line 150"
summary: "An archived libsecp521r1 blinding-decode review claims p521/src/shake256_impl.h lines 122-150 (v4 framing) feed p521_ecmult_gen_blind, but generator blinding uses raw unframed SHAKE256 (lines 76-120) and the file ends at line 149."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-098756"
lease: "LSE-136122"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-074882 states that p521/src/shake256_impl.h lines 122-150 are 'the framing that feeds both' blinding factors in p521_ecmult_gen_blind, but p521_ecmult_gen_blind uses raw unframed SHAKE256 (lines 76-120), not v4 framing (lines 122-147), and shake256_impl.h ends at line 149."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "GRV-074882"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/shake256_impl.h"
    blob: "c83552060c21676b6322ce9bc6d93e13d68b273c"
    lines: "76-149"
    symbol: "p521_shake256_initialize, p521_shake256_v4_init, p521_shake256_v4_finish"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/shake256_impl.h#L76-L149"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "140-148"
    symbol: "p521_ecmult_gen_blind"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L140-L148"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "cites"
    target: "GRV-074882"
    note: "Archived null-result record wrongly attributing p521_ecmult_gen_blind to v4 framing at shake256_impl.h:122-150 and citing non-existent line 150."
  - type: "cites"
    target: "GRV-071097"
    note: "Prior libsecp521r1 SHAKE256/hash sizing review record."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "p521/src/ecmult_gen_impl.h lines 141-147 call raw unframed p521_shake256_initialize/write/finalize/squeeze/clear (shake256_impl.h lines 76-120), never v4 framing (lines 122-147). Additionally, p521/src/shake256_impl.h (blob c83552060c21676b6322ce9bc6d93e13d68b273c) has 149 lines total, making GRV-074882's lines 122-150 citations (lines 23 and 45) out of bounds. Separately, a second p521_shake256_v4_finish call after p521_shake256_clear resets finalized=0 and hashes the empty string."
prior_art: "Checked upstream/main findings and graveyard records plus MCP duplicate_check; no existing finding reports the wrong framing attribution and out-of-bounds line 150 in GRV-074882."
severity_argument: "Informational record discrepancy: p521_ecmult_gen_blind preserves domain separation via raw ASCII 'p' prefix and no library caller invokes p521_shake256_v4_finish twice on one state, so impact is confined to two factual errors in the archived review record."
evidence_receipts:
  - claim: "p521/src/ecmult_gen_impl.h lines 141-147 invoke raw p521_shake256_* primitives (shake256_impl.h:76-120), never p521_shake256_v4_init/write_frame/finish (lines 122-147)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "p521/src/shake256_impl.h has 149 lines (#endif at line 149); p521_shake256_v4_finish (lines 143-147) clears st to all zeros including finalized=0."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static source verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Should p521_shake256_clear leave a poison sentinel or rely on callers against post-clear reuse?"
    question: "In p521/src/shake256_impl.h lines 118-120 and 143-147, p521_shake256_clear zeroes st->finalized and st->pos to 0, making a cleared struct indistinguishable from a freshly initialized state so VERIFY_CHECK(!st->finalized) in p521_shake256_write and p521_shake256_finalize cannot catch accidental post-clear writes or double-finish calls. Audit whether any module can pass a cleared st to write or v4_finish."
    why: "Evaluates defense-in-depth against accidental SHAKE256 state reuse after p521_shake256_v4_finish."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_shake256_finalize assert st->pos < P521_SHAKE256_RATE in VERIFY builds?"
    question: "In p521/src/shake256_impl.h lines 95-103, p521_shake256_finalize checks VERIFY_CHECK(!st->finalized) and indexes st->s[st->pos >> 3] directly. Verify whether an uninitialized stack p521_shake256 struct or corrupted pos could index past st->s[24] if a caller skips initialize."
    why: "Checks bounds safety of the sponge finalization write."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` blinding-decode review titled "Null result: the wide 66-byte decode is exactly reduction modulo the order, leaving the blinding offsets about 2^-262 from uniform", line 23 states that `p521/src/shake256_impl.h` lines 122-150 contain "the framing that feeds both" the projective factor and scalar blind, and lines 43-46 repeat the `p521/src/shake256_impl.h` lines 122-150 reference.

## The issue

This finding is about the archived `libsecp521r1` blinding-decode review record, not a bug in the C library. First, `p521/src/shake256_impl.h` lines 122-147 define the length-framed `v4` helpers, which `p521_ecmult_gen_blind` never calls; lines 141-147 of `p521/src/ecmult_gen_impl.h` call the raw unframed SHAKE256 primitives at lines 76-120 instead. Second, `p521/src/shake256_impl.h` has only 149 lines, so line 150 does not exist.

## Does it matter

Impact is informational only. Generator blinding still maintains clean domain separation from `v4` streams and `p521_shake256_v4_finish` is never called twice by any library caller, but the archived review points to the wrong function family and past end of file.

## What would fix it

Correct the archived review record to cite raw SHAKE256 lines 76-120 of `p521/src/shake256_impl.h` as what feeds `p521_ecmult_gen_blind` (or cap any `v4` framing range at line 147 / EOF line 149).

## Words I introduce

None. All terms come directly from `p521/src/shake256_impl.h`, `p521/src/ecmult_gen_impl.h`, and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-098756` (Double-Finish or Use-After-Clear on `p521_shake256_v4_finish`)

Inspecting `p521/src/shake256_impl.h` lines 76-147 (commit `5576d1da62415864b2046e0e208ad63f89d95258`, blob `c83552060c21676b6322ce9bc6d93e13d68b273c`):

- `p521_shake256_v4_finish` (lines 143-147) calls `p521_shake256_finalize(st)`, then `p521_shake256_squeeze(st, out, out_len)`, then `p521_shake256_clear(st)` (which zeroes `sizeof(*st)` including `st->s`, `st->pos = 0`, and `st->finalized = 0`).
- **Effect of double-finish / use-after-clear:** Because `p521_shake256_clear` zeroes `st->finalized` back to `0` and `st->pos` back to `0`, a cleared `p521_shake256` state is identical to a freshly initialized empty sponge. Calling `p521_shake256_v4_finish` a second time does NOT trip `VERIFY_CHECK(!st->finalized)` (line 96) and does NOT leak prior secret state; instead it silently computes raw `SHAKE256("", out_len)` and clears `st` again. Calling `p521_shake256_squeeze` directly after `v4_finish` DOES trip `VERIFY_CHECK(st->finalized)` at line 107 in `VERIFY` builds.
- **Caller audit:** Every `p521_shake256_v4_finish` caller in `p521/src/` initializes a local `p521_shake256 st`, calls `v4_finish` at most once, and returns without reusing `st`.

### 2. Two Objective Discrepancies in `GRV-074882`

1. **Wrong SHAKE256 function family attributed to `p521_ecmult_gen_blind` (`graveyard/GRV-074882.md` line 23):**
   - `GRV-074882` describes `p521/src/shake256_impl.h L122-150` as `(the framing that feeds both)` the projective factor and scalar blind in `p521_ecmult_gen_blind`.
   - Lines 122-147 of `p521/src/shake256_impl.h` define `p521_shake256_v4_write_frame`, `p521_shake256_v4_init`, and `p521_shake256_v4_finish`.
   - `p521_ecmult_gen_blind` (`p521/src/ecmult_gen_impl.h:141-147`) never calls any `v4` function; it calls raw `p521_shake256_initialize`, `p521_shake256_write`, `p521_shake256_finalize`, `p521_shake256_squeeze`, and `p521_shake256_clear` (`shake256_impl.h:76-120`).
2. **Out-of-bounds line 150 (`graveyard/GRV-074882.md` lines 23 and 43-46):**
   - Both `what_was_tried` (line 23) and `pins[3]` (lines 43-46) cite `p521/src/shake256_impl.h` lines `122-150`.
   - `p521/src/shake256_impl.h` has exactly **149 lines** (`#endif /* P521_SHAKE256_IMPL_H */` is line 149); line 150 does not exist.
