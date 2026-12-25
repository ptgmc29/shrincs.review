---
id: "FND-186986"
type: "finding"
title: "0xc2 tests omit OP_CHECKMULTISIGVERIFY and large non-minimal OP_IF/OP_NOTIF arguments"
summary: "feature_tapscript_c2.py defines ERR_MULTISIG and ERR_MINIMALIF for 0xc2 but executes only OP_CHECKMULTISIG and OP_IF with the one-byte argument 0x02. OP_CHECKMULTISIGVERIFY, OP_NOTIF and non-minimal 521- or 6,000-byte arguments are untested."
authors: [181161977]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "deepseek-v4.1-flash-1214"
      tool: "opencode"
      role: "independent analysis samples and quote check"
    - model: "gpt-6.3-astra"
      tool: "codex"
      role: "crosscheck"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-147918"
lease: "LSE-217207"
finding_type: "vector-gap"
claim: >-
  At PIN-EXT-ext-hashstone-rest (bitcoin-hashstone/bitcoin commit
  b469e9c9409301429f46a1fbeda005df702e7ca0), bip-tapscript-c2.md L125-145
  (PIN-EXT-ext-hashstone-bips, bitcoin-hashstone/bips commit
  621d3bb8e3ccf8643a1313177a997361cb538d52) says a 0xc2 leaf follows BIP342
  with the 6,000-byte element limit, every other opcode keeps BIP342's
  definition, and OP_IF and OP_NOTIF still fail on an operand that is neither
  empty nor exactly 0x01. In src/script/interpreter.cpp, L730-747
  (blob 49112ff9) returns SCRIPT_ERR_TAPSCRIPT_MINIMALIF for both OP_IF and
  OP_NOTIF when IsTapscript(sigversion) is true and the argument is longer
  than one byte or is a one-byte value other than 0x01; L1217-1220 returns
  SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG for both OP_CHECKMULTISIG and
  OP_CHECKMULTISIGVERIFY when IsTapscript(sigversion) is true; and
  src/script/interpreter.h L219 (blob f4d6ea03) makes IsTapscript true for
  TAPSCRIPT_C2. test/functional/feature_tapscript_c2.py (blob 76632024)
  defines ERR_MULTISIG at L105 and ERR_MINIMALIF at L106 for those strings
  (src/script/script_error.cpp L122-125, blob ccb6010a), but attempts only
  OP_CHECKMULTISIG at L308/L466 and only OP_IF with the one-byte argument
  0x02 at L309/L467. The file does not import OP_CHECKMULTISIGVERIFY or
  OP_NOTIF (L44-87), never executes them, and never supplies an argument
  longer than one byte to OP_IF or OP_NOTIF. The committed vector file
  src/test/data/pq_script_assets.json (blob bbd10b27) has only 0-based
  entries 75 c2/multisig (script 000000ae) and 76 c2/minimalif
  (script 635168, witness 02) for these opcodes. The unit test
  large_stack_item_tests.cpp random_scripts (L162-206, blob 4f3797fb)
  includes OP_IF, OP_NOTIF and OP_CHECKMULTISIG with sizes up to 6000, but
  omits OP_CHECKMULTISIGVERIFY, asserts only aggregate error thresholds for
  executed scripts plus a specific ERR_PUSH_SIZE check for oversized initial
  items (L196-198, L203-205), and compares two instantiations of the same
  EvalScriptImpl template. Therefore the specified behavior for
  OP_CHECKMULTISIGVERIFY and for 521-byte or 6,000-byte non-minimal
  OP_IF/OP_NOTIF arguments is untested; a change that limited those rejects
  to OP_CHECKMULTISIG and OP_IF, or dropped the vch.size() > 1 clause at
  interpreter.cpp L744, would pass the pinned functional test and its
  committed vectors.
targets:
  - "COD-hashstone-pr7-tapscript-c2"
  - "COD-hashstone-pr7-shared-stack"
  - "SPC-hashstone-tapscript-c2"
claimed_severity: "informational"
severity_argument: >-
  Informational row of policy/severity.yaml: "A concrete, actionable clarity,
  documentation, or test-coverage defect in a pinned upstream
  specification, proof, or baseline implementation (not in shrincs.review's
  own contributor records) that can plausibly confuse an implementer or
  leave a specified requirement untested." Both interpreter rules are
  correct today, so there is no deviation, no security or interoperability
  effect, and no low-or-higher consequence. The missing branches are
  concrete and actionable: the test never names two of the four opcodes
  covered by the rule (OP_CHECKMULTISIGVERIFY and OP_NOTIF), and the only
  minimal-if case (one-byte 0x02) does not exercise the vch.size() > 1
  branch that governs 521-byte and 6,000-byte items introduced by 0xc2.
assumptions:
  - "Evaluation assumes bitcoin-hashstone/bips PR 4, bitcoin-hashstone/bitcoin PR 6 and bitcoin-hashstone/bitcoin PR 7 are merged together; the test gap is attributed to PR 7 at PIN-EXT-ext-hashstone-rest, which holds feature_tapscript_c2.py, pq_script_assets.json and interpreter.cpp."
  - "Static reading of the pinned files and an own Python parser over pq_script_assets.json; no upstream code, test harness or node was built or executed."
  - "The inspection covers feature_tapscript_c2.py, all 168 entries of pq_script_assets.json, pq_script_assets_tests.cpp, feature_p521_tapscript.py, large_stack_item_tests.cpp, script_tests.cpp and transaction_tests.cpp. No other 0xc2 execution case was found in these additionally inspected files."
evidence: >-
  Pinned files fetched from raw.githubusercontent.com at commit
  b469e9c9409301429f46a1fbeda005df702e7ca0 (PIN-EXT-ext-hashstone-rest) and
  bips commit 621d3bb8e3ccf8643a1313177a997361cb538d52
  (PIN-EXT-ext-hashstone-bips); git blob SHA-1 values recomputed and matched:
  feature_tapscript_c2.py 7663202485a39eaaca42a053ce382aa869c32def,
  interpreter.cpp 49112ff94aa1f95e4c4afdda35a0b3d1d7162330,
  interpreter.h f4d6ea0391e301f09bc3eb04680e8da3b3a525ab,
  script_error.cpp ccb6010a032cfc3b628d8ee3006440aa6297dcc0,
  pq_script_assets.json bbd10b27dfb115ee1d99ebb7a78e48ca36281e44,
  pq_script_assets_tests.cpp be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c,
  large_stack_item_tests.cpp 4f3797fbca5c7a3d8903924486b6bd93447bdbe3,
  feature_p521_tapscript.py 1c7121fdd89c2baf8be839a70de4957ffcd21a39,
  bip-tapscript-c2.md 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59.
  Source read: feature_tapscript_c2.py L105-106 define the two strings;
  L308 encodes OP_0 OP_0 OP_0 OP_CHECKMULTISIG (0xae) and L466 expects
  ERR_MULTISIG; L309 encodes OP_IF OP_1 OP_ENDIF (0x63 0x51 0x68) and
  L467 passes witness stack [0x02] and expects ERR_MINIMALIF. A full-file
  scan found zero occurrences of OP_CHECKMULTISIGVERIFY, OP_NOTIF, 0xaf or
  0x64 and only these two attempts using the error constants. Own A7 parser
  (work stage file verify_gap.py, run twice with identical output in
  evidence/verify_gap.out) parsed all 168 entries of pq_script_assets.json
  and disassembled each leaf script (accounting for push data and optional
  annex): only 0-based entries 75 and 76 contain any of these opcodes; entry
  75 script 000000ae has an empty initial stack, entry 76 script 635168 has
  initial stack [02] of length 1. interpreter.cpp L730-747 shows the
  tapscript minimal-if check is shared by OP_IF/OP_NOTIF and runs before
  CastToBool; L1217-1220 shows the multisig rejection is shared by both
  opcodes and runs before stack access. large_stack_item_tests.cpp
  random_scripts L169-172 lists OP_IF, OP_NOTIF and OP_CHECKMULTISIG but
  not OP_CHECKMULTISIGVERIFY; L196-198 checks only ERR_PUSH_SIZE for
  oversized initial items, L203-205 asserts error-count thresholds for the
  rest, and Compare L97-116 compares Spend (SharedStackItem) with Reference
  (valtype) through the same EvalScriptImpl template. feature_p521_tapscript.py
  has no relevant opcodes; script_tests.cpp has no TAPSCRIPT_C2 case (only
  ComputeTapleafHash(0xc2, ...) at L1729) and transaction_tests.cpp has none.
  No network testing was performed (read-only source fetches only).
finder_confidence: 0.9
prior_art: >-
  Checked MCP search, context_pack, topic_synthesis and duplicate_check.
  GRV-119900 (TASK-147938) found the single c2/minimalif vector in
  pq_script_assets.json (OP_IF with 0x02, flags without MINIMALIF), concluded
  no defect for whether MINIMALIF is tested without the flag, and noted in
  passing that OP_NOTIF and other sizes are untested; it did not assess
  OP_CHECKMULTISIGVERIFY or treat the overlap as a coverage finding.
  GRV-119855 and GRV-119818 examined feature_tapscript_c2.py for
  OP_CHECKSIGVERIFY and SHRINCS size/hash-type coverage respectively and
  concluded null results for shared-call equivalence; neither covers the
  multisig or minimal-if opcode/argument variants. GRV-056527 and FND-182447
  answer the implementation question (both multisig opcodes rejected and
  minimal-if enforced in tapscript-like leaves), not the test coverage.
  FND-005967 and FND-183089 are informational test-coverage precedents on
  other pins. Open follow-up LEAD-auto-GRV-119900-1 / TASK-948903 targets
  script_tests.cpp and transaction_tests.cpp, not this functional test and
  its committed vectors. duplicate_check on the draft title returned
  duplicate: false (nearest TASK-147918 itself 0.35, LEAD-auto-GRV-119900-1
  0.313, GRV-119900 0.302). No prior record owns this gap.
evidence_receipts:
  - claim: "feature_tapscript_c2.py defines ERR_MULTISIG (L105) and ERR_MINIMALIF (L106) but attempts only OP_CHECKMULTISIG (L466) and OP_IF with 0x02 (L467)."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Full-file scan found no OP_CHECKMULTISIGVERIFY, OP_NOTIF, 0xaf or 0x64 and no OP_IF/OP_NOTIF argument longer than one byte; static reading only."
  - claim: "EvalScriptImpl rejects any executed OP_IF or OP_NOTIF argument longer than one byte or a one-byte value other than 0x01 with SCRIPT_ERR_TAPSCRIPT_MINIMALIF in TAPSCRIPT_C2."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "Static reading of interpreter.cpp and interpreter.h; no build or execution."
  - claim: "EvalScriptImpl returns SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG for both OP_CHECKMULTISIG and OP_CHECKMULTISIGVERIFY when IsTapscript(sigversion) is true."
    pin_index: 6
    method: "source"
    result: "supports"
    limitations: "Static reading; the OP_CHECKMULTISIGVERIFY-specific branch at L1319-1325 is unreachable for TAPSCRIPT_C2."
  - claim: "Only 0-based entries 75 and 76 of the 168 committed pq_script_assets.json vectors contain these opcodes; no OP_CHECKMULTISIGVERIFY, OP_NOTIF or OP_IF/OP_NOTIF argument longer than one byte appears."
    pin_index: 9
    method: "derivation"
    result: "supports"
    limitations: "Own Python parser over the pinned JSON, run twice with identical output; the upstream harness was not executed."
    evidence_path: "findings/FND-186986/evidence/verify_gap.out"
links:
  - type: "about"
    target: "COD-hashstone-pr7-tapscript-c2"
  - type: "about"
    target: "COD-hashstone-pr7-shared-stack"
  - type: "about"
    target: "SPC-hashstone-tapscript-c2"
  - type: "cites"
    target: "GRV-119900"
    note: "Found the single c2/minimalif OP_IF 0x02 vector in pq_script_assets.json and noted missing OP_NOTIF/other sizes; this record treats the missing OP_CHECKMULTISIGVERIFY and >520-byte OP_IF/OP_NOTIF cases as a test-coverage finding and covers feature_tapscript_c2.py."
  - type: "cites"
    target: "GRV-119855"
    note: "Prior null result on feature_tapscript_c2.py coverage for OP_CHECKSIGVERIFY; examines a different opcode family and error path."
  - type: "cites"
    target: "GRV-056527"
    note: "Records the implementation behavior of OP_CHECKMULTISIG(VERIFY) and minimal OP_IF/OP_NOTIF in 0xc2; this record checks the PR 7 test coverage."
pins:
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "125-145"
    symbol: "Script execution: BIP342 inheritance and OP_IF/OP_NOTIF operand rule"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L125-L145"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "100-106"
    symbol: "ERR_SIG_SIZE through ERR_MINIMALIF; ERR_MULTISIG at L105 and ERR_MINIMALIF at L106"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L100-L106"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "44-87"
    symbol: "test_framework.script imports; OP_CHECKMULTISIG at L58 and OP_IF at L69, no OP_CHECKMULTISIGVERIFY or OP_NOTIF"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L44-L87"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "306-310"
    symbol: "leaves multisig (OP_CHECKMULTISIG) at L308 and minimalif (OP_IF) at L309"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L306-L310"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "463-468"
    symbol: "attempts for multisig (L466) and minimalif with [b\"\\x02\"] (L467)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L463-L468"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "730-747"
    symbol: "OP_IF/OP_NOTIF tapscript minimal-argument rule; SCRIPT_ERR_TAPSCRIPT_MINIMALIF at L745"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L730-L747"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "1217-1220"
    symbol: "OP_CHECKMULTISIG/OP_CHECKMULTISIGVERIFY disabled under IsTapscript; SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG at L1220"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1217-L1220"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.h"
    blob: "f4d6ea0391e301f09bc3eb04680e8da3b3a525ab"
    lines: "212-222"
    symbol: "SigVersion::TAPSCRIPT_C2 and IsTapscript(SigVersion)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.h#L212-L222"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/script_error.cpp"
    blob: "ccb6010a032cfc3b628d8ee3006440aa6297dcc0"
    lines: "122-125"
    symbol: "SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG and SCRIPT_ERR_TAPSCRIPT_MINIMALIF strings"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script_error.cpp#L122-L125"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "1584-1616"
    symbol: "0-based entries 75 c2/multisig and 76 c2/minimalif"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1584-L1616"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/large_stack_item_tests.cpp"
    blob: "4f3797fbca5c7a3d8903924486b6bd93447bdbe3"
    lines: "162-206"
    symbol: "random_scripts: OTHER_OPS L169-172, SIZES L173, aggregate assertions L203-205"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/large_stack_item_tests.cpp#L162-L206"
follow_ups:
  - title: "Does large_stack_item_tests random_scripts actually reach the TAPSCRIPT_MINIMALIF and TAPSCRIPT_CHECKMULTISIG errors?"
    question: "In src/test/large_stack_item_tests.cpp at b469e9c94093, random_scripts includes OP_IF, OP_NOTIF and OP_CHECKMULTISIG with item sizes up to 6,000 bytes but asserts aggregate error counts for executed scripts (seen.size() > 8 at L205) plus a specific ERR_PUSH_SIZE check for oversized initial items at L196-198. Does the deterministic random run actually reach SCRIPT_ERR_TAPSCRIPT_MINIMALIF and SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG, and would a change that dropped the minimal-if guard or the multisig rejection still satisfy the assertions?"
    why: "If the randomized comparison never reaches those two errors, or its threshold still passes without them, the unit suite gives no coverage at all for the two rules, and the vch.size() > 1 branch for 6,000-byte items remains unpinned."
    targets: ["COD-hashstone-pr7-shared-stack", "COD-hashstone-pr7-tapscript-c2"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does any pinned 0xc2 test combine a 6,001-byte item with OP_CHECKMULTISIG(VERIFY)?"
    question: "In EvalScriptImpl the initial witness item size check at interpreter.cpp L2056-2060 runs before script execution, so a 6,001-byte witness item yields SCRIPT_ERR_PUSH_SIZE before an executed OP_CHECKMULTISIG(VERIFY) could return SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG. Does any pinned test or committed vector exercise both in one spend?"
    why: "The order between the initial stack-size limit and the disabled-opcode rejection is a consensus-visible error/precedence boundary for 0xc2 leaves that permit 6,000-byte items; feature_tapscript_c2.py tests the two limits with different leaves."
    targets: ["COD-hashstone-pr7-tapscript-c2", "COD-hashstone-pr7-shared-stack"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

bip-tapscript-c2.md, lines 125-145, says a 0xc2 leaf follows BIP 342 with a 6,000-byte element limit, every other opcode keeps BIP 342's definition, and OP_IF and OP_NOTIF still fail on an operand that is neither empty nor exactly 0x01. In src/script/interpreter.cpp, lines 730-747 return SCRIPT_ERR_TAPSCRIPT_MINIMALIF for any argument longer than one byte or a one-byte value other than 0x01, and lines 1217-1220 return SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG for both OP_CHECKMULTISIG and OP_CHECKMULTISIGVERIFY.

## The issue

This is about the 0xc2 functional test in the Bitcoin Core pull request, not SHRINCS itself. test/functional/feature_tapscript_c2.py, lines 105-106, names those errors, but lines 308 and 466 run only OP_CHECKMULTISIG and lines 309 and 467 run only OP_IF with the one-byte argument 0x02. The file never uses OP_CHECKMULTISIGVERIFY or OP_NOTIF, and never passes an argument longer than one byte to OP_IF or OP_NOTIF.

## Does it matter

The code enforces both rules today. A change limiting the rejection to OP_CHECKMULTISIG or OP_IF, or dropping the longer-than-one-byte branch of the minimal-if check, would pass the functional test and its committed vectors, leaving the 6,000-byte case untested.

## What would fix it

Add spends to feature_tapscript_c2.py that run OP_CHECKMULTISIGVERIFY expecting ERR_MULTISIG, and OP_IF and OP_NOTIF with 521-byte and 6,000-byte non-minimal arguments expecting ERR_MINIMALIF.

## Words I introduce

- **size branch**: the first condition in the minimal-if check at src/script/interpreter.cpp line 744, which rejects an argument longer than one byte.

## Detail

### What the functional test covers

`test/functional/feature_tapscript_c2.py` defines both error strings at L105-106. Its leaf list holds:

| Leaf | Line | Script | Attempt |
|---|---|---|---|
| `multisig` | L308 | `OP_0 OP_0 OP_0 OP_CHECKMULTISIG` (`000000ae`) | L466 expects `ERR_MULTISIG` with an empty initial stack |
| `minimalif` | L309 | `OP_IF OP_1 OP_ENDIF` (`635168`) | L467 expects `ERR_MINIMALIF` with witness `[0x02]` |

The import block L44-87 imports `OP_CHECKMULTISIG` (L58) and `OP_IF` (L69), but neither `OP_CHECKMULTISIGVERIFY` nor `OP_NOTIF`. A full-file scan found no occurrence of either name or of their opcode bytes `0xaf`/`0x64`. Large-element attempts L441-461 use stack, hash, size, final and push opcodes, never a conditional or multisig opcode.

The committed `src/test/data/pq_script_assets.json` has 168 entries. Parsing all leaf scripts (handling push data and the optional annex) found only two entries containing any of these opcodes: 0-based entry 75 `c2/multisig` (`000000ae`) and entry 76 `c2/minimalif` (`635168`, witness `02`). `pq_script_assets_tests.cpp` only re-verifies those entries; it adds no vectors. `feature_p521_tapscript.py` uses none of the four opcodes.

### Why other tests do not close it

`large_stack_item_tests.cpp` `random_scripts` (L162-206) includes `OP_IF`, `OP_NOTIF` and `OP_CHECKMULTISIG` in `OTHER_OPS` (L169-172) and item sizes up to 6000 (L173), but it omits `OP_CHECKMULTISIGVERIFY`; for executed scripts it asserts only aggregate thresholds (`seen[SCRIPT_ERR_OK] > 300`, `seen[SCRIPT_ERR_INVALID_STACK_OPERATION] > 100`, `seen.size() > 8` at L203-205), with only a specific `SCRIPT_ERR_PUSH_SIZE` check for oversized initial items at L196-198; and its `Compare` helper (L97-116) compares two instantiations of the same `EvalScriptImpl` template (SharedStackItem versus valtype). A regression in that shared template agrees on both sides, and no assertion there names either error code; whether a regression limited to the `vch.size() > 1` branch would still satisfy the aggregate thresholds was not measured (no build was allowed). `script_tests.cpp` has no `TAPSCRIPT_C2` execution case (only `ComputeTapleafHash(0xc2, ...)` at L1729), and `transaction_tests.cpp` has none.

### Implementation rule at the pin

`IsTapscript` (`interpreter.h` L219) is true for `SigVersion::TAPSCRIPT` and `SigVersion::TAPSCRIPT_C2`. In `interpreter.cpp`:

- L730-747 (`case OP_IF:`/`case OP_NOTIF:`): when `fExec` and `IsTapscript(sigversion)`, `vch.size() > 1 || (vch.size() == 1 && vch[0] != 1)` returns `SCRIPT_ERR_TAPSCRIPT_MINIMALIF`. The check is before `CastToBool` at L755, and `OP_NOTIF` only negates the value at L756-757.
- L1217-1220 (`case OP_CHECKMULTISIG:`/`case OP_CHECKMULTISIGVERIFY:`): `if (IsTapscript(sigversion)) return set_error(serror, SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG);` runs before stack access and before the `OP_CHECKMULTISIGVERIFY`-specific code at L1319-1325.

The spec (`bip-tapscript-c2.md` L125-133, L143-145) requires both opcodes to stay unavailable and both conditionals to reject any argument other than the empty vector or single-byte `0x01`, including arguments above 520 bytes now that the 0xc2 element limit is 6,000.

### Limit

Only static reading and the own JSON/opcode parser were performed; no upstream source, test harness or binary was built or executed.
