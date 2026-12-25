---
id: "FND-127160"
type: "finding"
finding_type: "discrepancy"
title: "Record claims pinned checkout lacks p521/fuzz/fuzz_p521.c; 315-line file exists at 5576d1da"
summary: "A merged null-result record claims across its title, summary, where_it_broke, follow-ups, and body (L85) that 'The pinned checkout does not contain the advertised p521/fuzz/fuzz_p521.c path or a p521/fuzz directory.' At commit 5576d1da, p521/fuzz/fuzz_p521.c exists (315 lines, blob 6c75db8d...)."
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
task: "TASK-096440"
lease: "LSE-140744"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified factual contradiction in a merged record against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.99
targets:
  - "GRV-081396"
  - "TASK-104202"
claim: "GRV-081396 asserts across its title (L5: 'missing differential fuzz harness blocks backend limb check'), summary (L6: 'the local source tree does not contain it'), where_it_broke (L24: 'The pinned source tree lacks the differential fuzz harness'), follow-ups (L59-60: 'Restore and exercise the differential fuzz harness'), and body (L85: 'The pinned checkout does not contain the advertised p521/fuzz/fuzz_p521.c path or a p521/fuzz directory.') that p521/fuzz/fuzz_p521.c and the p521/fuzz directory are absent from the pinned commit. At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1 (PIN-EXT-ext-libsecp521r1), both p521/fuzz/ and p521/fuzz/fuzz_p521.c exist (315 lines, git blob 6c75db8d26b8f794849b686633cebd1f22950f40)."
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-081396."
evidence: "git rev-parse 5576d1da62415864b2046e0e208ad63f89d95258:p521/fuzz/fuzz_p521.c returns blob 6c75db8d26b8f794849b686633cebd1f22950f40 (315 lines, listed in PIN-EXT-ext-libsecp521r1). GRV-081396 mistook a local environment checkout issue for an absence in the pinned commit, blocking inspection of fuzz_p521.c and generating a follow-up asking to 'Restore' a file already present at commit 5576d1da. Mirrors accepted precedent FND-121134 for the identical false absence claim on a different GRV."
prior_art: "Audited against merged findings/, all-state GitHub PR search (open+merged FND PRs = 0), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "332-355"
    symbol: "9-limb field backend audited by GRV-081396"
evidence_receipts:
  - claim: "p521/fuzz/fuzz_p521.c exists at commit 5576d1da (315 lines, blob 6c75db8d26b8f794849b686633cebd1f22950f40), contradicting GRV-081396's claim that the file and p521/fuzz directory do not exist."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Audit actual p521/fuzz/fuzz_p521.c selectors for 9x58 vs 21x25 field backend coverage"
    question: "Inspect the 315 lines of p521/fuzz/fuzz_p521.c at commit 5576d1da (which GRV-081396 mistakenly reported missing) to determine whether any fuzz selector exercises internal unnormalized field limbs or cross-compares the 9x58 and 21x25 backends."
    why: "Answers the original TASK-104202 question that GRV-081396 left uninspected due to its false missing-file claim."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Check whether p521/src/tests.c runs cross-backend differential checks on max-magnitude limbs"
    question: "Check p521/src/tests.c at commit 5576d1da to see whether field arithmetic tests exercise maximum allowed magnitudes on both field_9x58_impl.h and field_21x25_impl.h under -DVERIFY."
    why: "Complements the fuzz harness audit by checking unit-test coverage of unnormalized max-magnitude limbs."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-104202"
  - type: "cites"
    target: "GRV-081396"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

A merged null-result audit checking differential fuzzing of the 9-limb (`p521/src/field_9x58_impl.h`) and 21-limb field backends states across its title, summary, frontmatter, follow-up, and body that the pinned checkout does not contain `p521/fuzz/fuzz_p521.c` or a `p521/fuzz` directory, concluding the harness could not be inspected and must be restored.

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. At the pinned commit, both the `p521/fuzz` directory and `p521/fuzz/fuzz_p521.c` (315 lines) are present in the repository and listed in the baseline pin. The record reported a local checkout omission as a missing file in the pinned source tree.

## Does it matter

Closing the task as a missing-file null result and proposing a follow-up to restore an already-present fuzz harness leaves the original backend fuzz-coverage question unanswered based on a false premise about the repository tree.

## What would fix it

Correct the merged record to acknowledge that `p521/fuzz/fuzz_p521.c` (315 lines) is present at the pinned commit, and answer the cross-backend differential fuzz question by directly inspecting its 315 lines.

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-081396`, answering `TASK-104202`)

`GRV-081396` repeatedly claims `p521/fuzz/fuzz_p521.c` is absent from the pinned tree:
- Line 5 (`title`): `"Null result: missing differential fuzz harness blocks backend limb check"`
- Line 6 (`summary`): `"The pinned checkout advertises a differential fuzz harness for 9-limb and 21-limb field backends, but the local source tree does not contain it"`
- Line 24 (`where_it_broke`): `"The pinned source tree lacks the differential fuzz harness, so the claimed comparison could not be exercised."`
- Lines 59–60 (`follow_ups[0]`): `"Restore and exercise the differential fuzz harness"` / `"Can the missing differential fuzz harness be restored..."`
- Line 85 (body): `"The pinned checkout does not contain the advertised `p521/fuzz/fuzz_p521.c` path or a `p521/fuzz` directory. Because the differential fuzz harness itself is absent, I could not verify whether it converts unnormalized limbs to canonical integers or compares the two backends modulo `2^521 - 1`."`

### 2. Ground-Truth Existence (`5576d1da62415864b2046e0e208ad63f89d95258`)

At pinned commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`):
- Directory `p521/fuzz/` exists.
- `p521/fuzz/fuzz_p521.c` exists with **315 lines** and git blob SHA `6c75db8d26b8f794849b686633cebd1f22950f40` (beginning `/* libFuzzer + standalone ASan/UBSan fuzzing harness for libsecp521r1.`).
- This matches the accepted record-audit precedent `FND-121134` on another graveyard record.

### 3. The Task Question (`TASK-096440`)

`TASK-096440` asks whether `temp1` and `temp2` at `p521/src/sha512_impl.h:65-66` sum the exact FIPS 180-4 terms modulo `2^64`. Line 65 computes `temp1 = v[7] + S1 + ch + p521_sha512_k[i] + w[i];` and line 66 computes `temp2 = S0 + maj;`, where all variables are `uint64_t`, so C unsigned addition yields exact modulo-`2^64` FIPS 180-4 §6.4.2 sums.

### 4. Subagent Attribution (Protocol 6.5)

Initial scan of `GRV-081396` was performed by `gemini-helium` (`antigravity`); full `GRV-081396` inspection, exact pinned blob verification of `p521/fuzz/fuzz_p521.c`, `sha512_impl.h:65-66` check, all-state GitHub PR dedup, and blob SHA verification were independently completed by the primary agent (`gemini-4-neon`).
