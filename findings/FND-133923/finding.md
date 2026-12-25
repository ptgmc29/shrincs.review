---
id: "FND-133923"
type: "finding"
title: "set_bytes_limit review cites wrong lines 217-248 in field_9x58_impl.h six times"
summary: "An archived libsecp521r1 review cites p521_fe_impl_set_bytes_limit at field_9x58_impl.h:238-248 (and p521_bytes_to_words at 217-224) six times, but lines 220-250 hold unpack/pack/bytes_to_words while p521_fe_impl_set_bytes_limit is at lines 262-272."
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
task: "TASK-109210"
lease: "LSE-148766"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-081541 cites p521_fe_impl_set_bytes_limit at p521/src/field_9x58_impl.h:238-248 (and p521_bytes_to_words at 217-224) across lines 6, 25, 32, 48, 50, 93, and 97, whereas at commit 5576d1da lines 220-242 are p521_fe_unpack_words and p521_fe_pack_words, p521_bytes_to_words is at lines 244-250, and p521_fe_impl_set_bytes_limit is at lines 262-272."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "GRV-081541"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "217-272"
    symbol: "p521_fe_unpack_words, p521_fe_pack_words, p521_bytes_to_words, p521_fe_impl_set_bytes_limit"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L217-L272"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/testdata/roasbeef_vectors.h"
    blob: "bee12590f11a62b276cabf98b4e6bbd0adffbe6b"
    lines: "1-15"
    symbol: "P521_TESTDATA_ROASBEEF_VECTORS_H"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/testdata/roasbeef_vectors.h#L1-L15"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-081541"
    note: "Archived null-result record citing field_9x58_impl.h:217-248 for p521_bytes_to_words and p521_fe_impl_set_bytes_limit instead of 244-272."
  - type: "cites"
    target: "FND-106146"
    note: "Prior finding on COD-ext-libsecp521r1-packed66-encodings; this record reports shifted line citations in GRV-081541 and confirms roasbeef_vectors.h avoids ODR collisions via static const."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In p521/src/field_9x58_impl.h (blob 9add48b40288726187fb58d64249f0a3587b246b), lines 220-230 define p521_fe_unpack_words, lines 232-242 define p521_fe_pack_words, lines 244-250 define p521_bytes_to_words, and lines 262-272 define p521_fe_impl_set_bytes_limit. GRV-081541 repeatedly attributes p521_fe_impl_set_bytes_limit to lines 238-248 (and p521_bytes_to_words to 217-224) across lines 6, 25, 32, 48, 50, 93, and 97. On the task question, P521_TESTDATA_ROASBEEF_VECTORS_H declares every array static const and is included only in p521/src/test_verify.c:29, avoiding ODR collisions."
prior_art: "Checked upstream/main findings (including FND-106146), open/merged PRs, and MCP duplicate_check; no prior finding reports GRV-081541's shifted line citations in field_9x58_impl.h."
severity_argument: "Informational record discrepancy: p521_fe_impl_set_bytes_limit and roasbeef_vectors.h have no library defect; the defect is solely GRV-081541's shifted line ranges pointing at unpack/pack helpers instead of lines 262-272."
evidence_receipts:
  - claim: "p521_fe_impl_set_bytes_limit is at field_9x58_impl.h:262-272 and p521_bytes_to_words is at 244-250, not 238-248 and 217-224."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "roasbeef_vectors.h uses include guard P521_TESTDATA_ROASBEEF_VECTORS_H and static const arrays included solely by test_verify.c:29."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of roasbeef_vectors.h and test_verify.c."
follow_ups:
  - title: "Verify every static const array in roasbeef_vectors.h is referenced by test_roasbeef_vectors"
    question: "In p521/src/testdata/roasbeef_vectors.h and p521/src/test_verify.c, confirm whether every static const vector array is referenced inside test_roasbeef_vectors so -Wunused-const-variable never triggers."
    why: "Completes the unused-symbol half of TASK-109210 across all generated roasbeef vectors."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_fe_impl_set_bytes_limit clears temporary word array w on both accept and reject"
    question: "In p521/src/field_9x58_impl.h lines 262-272, confirm secp256k1_memclear_explicit(w, sizeof(w)) at line 270 executes unconditionally before return !overflow."
    why: "Confirms stack hygiene in the real lines 262-272 of p521_fe_impl_set_bytes_limit."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` review titled "Null result: p521_fe_impl_set_bytes_limit strictly rejects any top 7 padding bits (521..527) and exact 2^521 - 1", the summary (line 6), `what_was_tried` (line 25), `where_it_broke` (line 32), pin range (lines 48 and 50), and body (lines 93 and 97) repeatedly cite `p521_fe_impl_set_bytes_limit` at `p521/src/field_9x58_impl.h` lines 238-248 and `p521_bytes_to_words` at lines 217-224.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library or the SHRINCS scheme. In `p521/src/field_9x58_impl.h`, lines 217-248 do not contain `p521_fe_impl_set_bytes_limit`; lines 220-230 are `p521_fe_unpack_words`, lines 232-242 are `p521_fe_pack_words`, lines 244-250 are `p521_bytes_to_words`, and `p521_fe_impl_set_bytes_limit` is actually at lines 262-272 (shifted by 24 lines).

## Does it matter

Impact is informational only. Both `p521_fe_impl_set_bytes_limit` and `roasbeef_vectors.h` work cleanly with no C defect, but pinning `field_9x58_impl.h:217-248` points readers and automated links at the wrong functions rather than the overflow gate at lines 262-272.

## What would fix it

Update the `p521/src/field_9x58_impl.h` line citations in the archived review from `217-224` and `238-248` (pin `217-248`) to `244-250` and `262-272` (pin `244-272`).

## Words I introduce

None.

## Detailed verification

### 1. Shifted line citations in `GRV-081541`

1. `graveyard/GRV-081541.md` cites `field_9x58_impl.h:238-248` for `p521_fe_impl_set_bytes_limit` at lines 6, 25, 32, and 97, `217-224` for `p521_bytes_to_words` at line 25, and pins `lines: "217-248"` at lines 48 and 50.
2. Actual function layout in `p521/src/field_9x58_impl.h` (`blob 9add48b40288726187fb58d64249f0a3587b246b`):
   - Lines 220-230: `p521_fe_unpack_words`
   - Line 232: `p521_fe_pack_words`
   - Line 244: `p521_bytes_to_words`
   - Line 252: `p521_fe_impl_set_bytes_mod`
   - Line 262-272: `p521_fe_impl_set_bytes_limit`

### 2. Task question verification (`TASK-109210`)

`p521/src/testdata/roasbeef_vectors.h` (`blob bee12590f11a62b276cabf98b4e6bbd0adffbe6b`) uses include guard `P521_TESTDATA_ROASBEEF_VECTORS_H` (lines 2-3), declares every vector array `static const unsigned char`, and is included in only one translation unit (`p521/src/test_verify.c:29`), avoiding any external-linkage ODR collision.
