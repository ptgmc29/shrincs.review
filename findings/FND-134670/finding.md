---
id: "FND-134670"
type: "finding"
title: "Null-result record cites shake256.h lines 13-36 and 33-35 past 34-line EOF"
summary: "secp521r1_adaptor_adapt returns valid without declassify (L273) because ctime_tests.c declassifies ret at L247. Separately, a merged null-result record cites p521/src/shake256.h L13-36 (2 lines past EOF) and L33-35 (1 line past EOF) on a 34-line file."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097937"
lease: "LSE-149532"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: corrects out-of-bounds line ranges L13-36 (2 lines past EOF) and L33-35 (1 line past EOF) on p521/src/shake256.h in merged GRV-075727 without alleging a defect in libsecp521r1."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, secp521r1_adaptor_adapt (p521/src/modules/schnorrsig/main_impl.h:251-274) computes valid from secret adaptor_secret66 at line 262 and returns valid without calling secp521r1_declassify (unlike secp521r1_adaptor_extract at line 332); ctime_tests.c line 246 passes ctgrind by declassifying the returned ret in the test harness, while any caller branching directly on an undeclassified return under Valgrind tainting of adaptor_secret66 would trigger a taint alert unless it declassifies the boolean status. Separately, merged GRV-075727 cites p521/src/shake256.h L13-36 (line 27, 2 lines past EOF) and shake256.h L33-35 (line 34, 1 line past EOF), whereas blob 9a9e80e5357f84a2b8967fd8b6b833bd68625ecf has exactly 34 lines ending with #endif on line 34."
targets:
  - "GRV-075727"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
assumptions:
  - "Static read-only inspection of graveyard/GRV-075727.md on upstream/main and pinned blobs of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository C code was compiled or executed."
evidence: "Exact line count of p521/src/shake256.h (blob 9a9e80e5357f84a2b8967fd8b6b833bd68625ecf) is 34 lines; GRV-075727 cites L13-36 (L27) and L33-35 (L34). Static read of schnorrsig/main_impl.h L251-274 and ctime_tests.c L240-255 verifies adaptor_adapt return handling."
finder_confidence: 0.99
prior_art: "Answers TASK-097937 and corrects merged GRV-075727 (2026-12-19). Extends prior COD-ext-libsecp521r1-schnorr-nonces-protections work (FND-106428). Verified via git grep on upstream/main findings/, GitHub PR search for GRV-075727, and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/shake256.h"
    blob: "9a9e80e5357f84a2b8967fd8b6b833bd68625ecf"
    lines: "1-34"
    symbol: "p521_shake256 header file"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/shake256.h#L1-L34"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "251-274"
    symbol: "secp521r1_adaptor_adapt"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L251-L274"
links:
  - type: "cites"
    target: "GRV-075727"
    note: "Merged null-result record citing p521/src/shake256.h L13-36 and L33-35 past its 34-line EOF."
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "FND-106428"
    note: "Prior accepted finding on COD-ext-libsecp521r1-schnorr-nonces-protections; this finding answers TASK-097937 and corrects two past-EOF line ranges in GRV-075727."
evidence_receipts:
  - claim: "p521/src/shake256.h (blob 9a9e80e5357f84a2b8967fd8b6b833bd68625ecf) has 34 lines, so GRV-075727 L27 (L13-36) and L34 (L33-35) run 2 lines and 1 line past EOF respectively."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static line-count and source verification at commit 5576d1da62415864b2046e0e208ad63f89d95258; no C code compiled or run."
follow_ups:
  - title: "Does ctime_tests.c test secp521r1_adaptor_adapt with an invalid classified adaptor_secret66 such as 0 or >= n?"
    question: "In rbitcoin-org/libsecp521r1 p521/src/ctime_tests.c lines 238-260, check whether secp521r1_adaptor_adapt is exercised with an invalid classified adaptor_secret66 (0 or >= n) so that the memczero(sig132, 132, !valid) failure path at main_impl.h:268 is covered under Valgrind ctgrind."
    why: "Confirms constant-time failure-path scrubbing of sig132 is tested under ctgrind in addition to the valid path."
    targets:
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_adaptor_adapt clear z, t, and s via p521_scalar_clear on every execution path including overflow?"
    question: "In rbitcoin-org/libsecp521r1 p521/src/modules/schnorrsig/main_impl.h lines 251-274, verify that p521_scalar_clear clears z, t, and s unconditionally on both valid and invalid adaptor_secret66 or overflowing presig132 inputs without early return."
    why: "Ensures secret adaptor scalar t and derived s cannot persist on stack across error returns."
    targets:
      - "COD-ext-libsecp521r1-schnorr-nonces-protections"
      - "IMP-ext-libsecp521r1"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In an archived review record checking SHAKE256 header definitions in `libsecp521r1`, the summary of files read (line 27) cites `p521/src/shake256.h` lines 13 through 36, and the analysis body (line 34) cites `shake256.h` lines 33 through 35.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the SHRINCS scheme or in the C library. The file `p521/src/shake256.h` in `rbitcoin-org/libsecp521r1` has exactly 34 lines, ending with its include-guard `#endif` on line 34. Both `L13-36` (two lines past end of file) and `L33-35` (one line past end of file) reference nonexistent line numbers.

## Does it matter

Impact is informational only. The SHAKE256 implementation and domain-separation behavior in the library are unaffected, but out-of-bounds line ranges fail automated line-range verification against the source tree.

## What would fix it

Update the two line ranges in the archived review record from `L13-36` and `L33-35` to `L13-34` and `L33-34` so they stay within the 34-line file.

## Words I introduce

None. Every file path and line range comes directly from `rbitcoin-org/libsecp521r1` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-097937` (`secp521r1_adaptor_adapt` Return `valid` Under ctgrind)

Inspecting `p521/src/modules/schnorrsig/main_impl.h` (`L251-274`) and `p521/src/ctime_tests.c` (`L238-260`) at commit `5576d1da62415864b2046e0e208ad63f89d95258`:
- `secp521r1_adaptor_adapt` computes `valid = (int)(!overflow) & p521_scalar_set_b66_seckey(&t, adaptor_secret66)` (`L262`), conditionally zeros `sig132` (`L268`), clears `z`, `t`, `s` (`L270-272`), and returns `valid` directly (`L273`) without calling `secp521r1_declassify(ctx, &valid, sizeof(valid))`.
- Because `valid` depends on whether secret `adaptor_secret66` is in `[1, n-1]`, under Valgrind/ctgrind `valid` remains tainted on return; `ctime_tests.c` avoids a test failure by explicitly declassifying the return value in the harness, whereas a caller branching directly on `valid` with a classified `adaptor_secret66` without declassifying it would trigger a Valgrind conditional-jump taint warning (consistent with prior `TASK-094154` / `TASK-109200` analyses).

### 2. Objective Past-EOF Discrepancies in `GRV-075727`

In `graveyard/GRV-075727.md`:
- Line 27 (`what_was_tried`): cites `p521/src/shake256.h L13-36` (2 lines past EOF).
- Line 34 (`where_it_broke`): cites `shake256.h L33-35` (1 line past EOF).
- Exact line count of `p521/src/shake256.h` (blob `9a9e80e5357f84a2b8967fd8b6b833bd68625ecf`) at commit `5576d1da62415864b2046e0e208ad63f89d95258` is **34 lines**.
