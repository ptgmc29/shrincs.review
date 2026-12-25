---
id: "FND-138570"
type: "finding"
finding_type: "discrepancy"
title: "Archived SafeGCD audit cites closing brace field_impl.h:314 for zero check"
summary: "An archived P-521 inversion audit cites field_impl.h:314 for the zero-input outputs-zero contract of p521_fe_inv. At commit 5576d1da, p521/src/field_impl.h L314 is the closing brace '}' of p521_fe_inv, whereas VERIFY_CHECK(p521_fe_normalizes_to_zero(r) == input_is_zero) is L312."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective +2 line-number citation error in archived record GRV-074983 line 43 (pointing to closing brace field_impl.h:314 instead of the VERIFY_CHECK at line 312); no defect in libsecp521r1 is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-099401"
lease: "LSE-155282"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-074983 line 43 states that on input g = 0, p521_fe_inv outputs 0 '(matching field_impl.h:314)', whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 p521/src/field_impl.h line 314 is the closing brace '}' of p521_fe_inv and the zero-preservation assertion VERIFY_CHECK(p521_fe_normalizes_to_zero(r) == input_is_zero) is at line 312."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-074983.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/field_impl.h (blob 9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46) has L312 '    VERIFY_CHECK(p521_fe_normalizes_to_zero(r) == input_is_zero);', L313 '    P521_FE_VERIFY(r);', and L314 '}', contradicting GRV-074983 L43 ('matching field_impl.h:314'). Inline answer to TASK-099401: yes, in p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04), p521_ecmult_multi_var (L661-693) invokes cb strictly with idx in [0, n - 1] via p521_ecmult_multi_simple_var (L501-505: i = 0..n-1) or p521_ecmult_strauss_batch (L591-595, L681-688: offset + k for k = 0..chunk-1 with offset + chunk <= n)."
prior_art: "GRV-074983 audited constant-time zero-input inversion on COD-ext-libsecp521r1-scalar-group-ecmult; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-130272 by documenting GRV-074983 line 43 citing closing brace field_impl.h:314 instead of L312. Checked merged findings, GitHub PR search for GRV-074983 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "306-314"
    symbol: "p521_fe_inv"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L306-L314"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "661-693"
    symbol: "p521_ecmult_multi_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L661-L693"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-074983"
  - type: "cites"
    target: "FND-130272"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Does p521_ecmult_strauss_batch L591-598 restore scratch checkpoint on callback failure?"
    question: "In p521/src/ecmult_impl.h lines 591-598, when cb(&sc, &pt, offset + k, cbdata) returns 0 mid-chunk, does p521_ecmult_strauss_batch call secp256k1_scratch_apply_checkpoint before returning 0?"
    why: "Confirms scratch space cleanup when a multi-scalar callback aborts mid-batch."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_fe_inv_var at field_impl.h L317-325 mirror p521_fe_inv zero-preservation check at L323?"
    question: "In p521/src/field_impl.h lines 317-325, does p521_fe_inv_var enforce VERIFY_CHECK(p521_fe_normalizes_to_zero(r) == input_is_zero) at line 323 just like p521_fe_inv at line 312?"
    why: "Verifies exact parity of zero-input verification assertions across constant-time and variable-time inversion wrappers."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived constant-time SafeGCD audit states that on input `g = 0`, `p521_fe_inv` runs with identical control flow and memory accesses and "outputs 0 (matching `field_impl.h:314`)."

## The issue

In `p521/src/field_impl.h` at the pinned commit, line 314 is only the closing brace `}` of `p521_fe_inv`, not the zero-preservation check. The `VERIFY_CHECK(p521_fe_normalizes_to_zero(r) == input_is_zero);` assertion that enforces zero mapping to zero is two lines earlier at line 312 (followed by `P521_FE_VERIFY(r);` at line 313).

## Does it matter

Impact is informational only. The constant-time behavior and zero-input contract of `p521_fe_inv` are unchanged, but citing a closing brace as the contract anchor misdirects reviewers checking the exact assertion line.

## What would fix it

Update `field_impl.h:314` to `p521/src/field_impl.h:312` (or `306-313`).

## Words I introduce

None.

## Verification

1. Inspected `graveyard/GRV-074983.md` line 43 (`outputs 0 (matching field_impl.h:314).`).
2. Verified `p521/src/field_impl.h` (blob `9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46`) at commit `5576d1da62415864b2046e0e208ad63f89d95258`: L312 is `VERIFY_CHECK(p521_fe_normalizes_to_zero(r) == input_is_zero);`, L313 is `P521_FE_VERIFY(r);`, and L314 is `}`.
3. Checked `git grep GRV-074983 findings/`, `gh pr list -R shrincsnet/shrincs.review --state all --search GRV-074983` (zero discrepancy PRs), and MCP `duplicate_check` (`duplicate: false`).
4. Inline answer to `TASK-099401`: Yes. In `p521/src/ecmult_impl.h` (blob `013586ad1456fa80b01f699955f872480ee61c04`), `p521_ecmult_multi_var` (L661–693) invokes `cb` exclusively with `idx` in `[0, n - 1]`: `p521_ecmult_multi_simple_var` loops `i = 0 .. n - 1` (L501–505), and `p521_ecmult_strauss_batch` loops `k = 0 .. chunk - 1` passing `offset + k` (L591–595) where `offset = i` and `chunk = min(n - i, max_chunk)` (L681–688).
