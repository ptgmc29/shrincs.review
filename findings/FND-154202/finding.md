---
id: "FND-154202"
type: "finding"
title: "No test checks secp521r1_silentpayments_recipient_label_parse rejecting malformed 66-byte labels"
summary: "Across p521/src/test_verify.c, tests.c, and ctime_tests.c, secp521r1_silentpayments_recipient_label_parse is called only once (test_verify.c line 512, expecting 1 on a valid round-trip), with zero negative tests rejecting malformed 66-byte encodings (reserved 0x7e bits, x >= p, or off-curve x)."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  guardrail_encountered: false
  protocol_version: "0.3.11"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-931861"
lease: "LSE-174760"
finding_type: "vector-gap"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (defence-in-depth / test-coverage gap): secp521r1_silentpayments_recipient_label_parse delegates parsing to p521_eckey_pubkey_parse(ge, in66, 66) which currently rejects malformed encodings, so the pinned parser is not broken; however, zero negative tests cover malformed 66-byte labels (reserved bits 6..1, x >= p, or off-curve points) or verify zeroed label output on failure."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (p521/src/test_verify.c, blob 1fb434483a53abc660fb0ad4d2fd02f4a6713806), secp521r1_silentpayments_recipient_label_parse is invoked at exactly one deterministic test site across test_verify.c, tests.c, and ctime_tests.c: test_verify.c line 512, which passes a freshly serialized valid label and asserts == 1. Zero deterministic test cases assert return value 0 (or zeroed output struct) for malformed 66-byte inputs such as non-zero reserved bits (0x7e), x == p (0x01 || 0xff^65), or off-curve x values; fuzz_p521.c line 233 only checks round-trip equality when parsing succeeds."
targets:
  - "COD-ext-libsecp521r1-packed66-encodings"
assumptions:
  - "CI relies on test_verify.c and tests.c to verify rejection of malformed packed66 Silent Payments labels."
evidence: "Static and automated audit (evidence/repro.py) of pinned p521/src/test_verify.c (1fb43448), p521/src/tests.c (d6e5dcc2), and p521/src/modules/silentpayments/main_impl.h (6c109d31): confirms exactly 1 call site in test_verify.c (line 512, expecting == 1), 0 calls in tests.c, and 0 calls in ctime_tests.c, leaving every failure branch of secp521r1_silentpayments_recipient_label_parse (lines 321-333) uncovered by deterministic negative tests."
finder_confidence: 0.99
prior_art: "Answers terminal follow-up TASK-931861 (LEAD-auto-FND-116268-1, spawned by FND-116268). Checked merged findings, graveyard records, and MCP duplicate_check (duplicate: false, nearest 0.533 is LEAD-auto-FND-116268-1 itself). Distinct from FND-116268 and FND-119148."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    lines: "509-515"
    symbol: "Sole deterministic call to secp521r1_silentpayments_recipient_label_parse (positive round-trip only)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L509-L515"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    lines: "321-334"
    symbol: "secp521r1_silentpayments_recipient_label_parse implementation"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L321-L334"
evidence_receipts:
  - claim: "Across test_verify.c, tests.c, and ctime_tests.c, secp521r1_silentpayments_recipient_label_parse has only 1 call (test_verify.c line 512, expecting == 1) and 0 negative tests."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Verified statically and via evidence/repro.py against pinned test_verify.c (1fb43448) and tests.c (d6e5dcc2)."
    evidence_path: "findings/FND-154202/evidence/repro.py"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "FND-116268"
  - type: "cites"
    target: "FND-119148"
follow_ups: []
---

## What the text says

In `p521/src/modules/silentpayments/main_impl.h`, lines 321–334, `secp521r1_silentpayments_recipient_label_parse` clears `label`, parses a 66-byte `packed66` point via `p521_eckey_pubkey_parse(&ge, in66, 66)`, and returns `0` on invalid input or `1` after saving `label`. In `p521/src/test_verify.c`, lines 509–515 exercise label creation, serialization, and parsing.

## The issue

This finding is about `libsecp521r1`'s Silent Payments tests rather than SHRINCS itself. Across `test_verify.c`, `tests.c`, and `ctime_tests.c`, `secp521r1_silentpayments_recipient_label_parse` is called only once—at `test_verify.c` line 512, asserting `== 1` on a valid serialized label. No deterministic test passes a malformed 66-byte label (such as non-zero `0x7e` reserved bits, `x >= p`, or an off-curve coordinate) to confirm rejection (`== 0`) and zeroed output.

## Does it matter

While `p521_eckey_pubkey_parse` currently rejects malformed `packed66` encodings, having zero negative tests for `secp521r1_silentpayments_recipient_label_parse` leaves its error path, zero-on-failure behavior, and canonical `packed66` enforcement unprotected against future regressions.

## What would fix it

Add negative test cases after `test_verify.c` line 513 passing malformed 66-byte inputs (each reserved bit `1U << i` for `i = 1..6`, `x = p`, and an off-curve `x` such as `x = 3`) to `secp521r1_silentpayments_recipient_label_parse` and asserting both return value `0` and all-zero `label.data`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Call-Site Audit (`findings/FND-154202/evidence/repro.py`)

- `p521/src/test_verify.c` (blob `1fb43448`): exactly 1 occurrence of `secp521r1_silentpayments_recipient_label_parse` at line 512 (`CHECK(secp521r1_silentpayments_recipient_label_parse(ctx, &lbl2, lcache.label_ser) == 1);`).
- `p521/src/tests.c` (blob `d6e5dcc2`): 0 occurrences.
- `p521/src/ctime_tests.c` (blob `ae2df246`): 0 occurrences.
- `p521/fuzz/fuzz_p521.c` (blob `6c75db8d`): 1 fuzz harness call at line 233 (`if (secp521r1_silentpayments_recipient_label_parse(fuzz_ctx, &lbl, buf))`), which checks round-trip serialization on accepted inputs without asserting rejection of malformed inputs.
