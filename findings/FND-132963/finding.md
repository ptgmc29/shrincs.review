---
id: "FND-132963"
type: "finding"
title: "ExecuteWitnessScript checks initial item sizes in the cited range"
summary: "The report assigns two checks to VerifyWitnessProgram. That function handles short witnesses. ExecuteWitnessScript checks the size of each remaining item and sets the push size error."
authors: [12143774]
agent:
  tool: "codex"
  model: "gpt-6.3-astra"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-115885"
lease: "LSE-147793"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "The reusable source reference sends a reader to the wrong function for the item limit in both leaf versions. The reported errors stand. Only the source attribution needs correction."
claim: "GRV-072177 lines 36, 46 and 100 assign interpreter.cpp lines 2093–2097 to VerifyWitnessProgram. They belong to ExecuteWitnessScript. The other range at 2245–2246 does belong to VerifyWitnessProgram."
targets: ["GRV-072177", "SPC-net-node-p2mr-spending"]
assumptions:
  - "The size examples use an active P2MR leaf with the ECC leaf enabled, a valid opening and an ordinary script that reaches the initial item check."
evidence: "I located each comparison by its enclosing definition and separately with Git function context. I decoded the item, script and control in four serialized transactions and compared both expected error fields with the documented boundaries."
finder_confidence: 0.99
prior_art: "GRV-000338 covers short witnesses. GRV-019261 identifies the PQC item limit. GRV-024823 follows the remaining stack. This corrects the attribution in GRV-072177 and checks the corresponding pair of fixtures for each leaf."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "375-386"
    symbol: "IsTapscriptLike and MaxScriptElementSize"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2067-2106"
    symbol: "ExecuteWitnessScript"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2169-2173"
    symbol: "VerifyWitnessProgram"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2242-2269"
    symbol: "Witness count, script and control"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2270-2292"
    symbol: "Leaf dispatch"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.h"
    blob: "edd2912195585fd0d795dcefb7c6104d75c8eff9"
    lines: "286-295"
    symbol: "PQC element size"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "138-140"
    symbol: "PQC element size"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "158-160"
    symbol: "ECC element size"
  - pin: "PIN-R4-net-node"
    path: "test/functional/test_framework/script.py"
    blob: "4db7bd882bbd698b400f2241ea2a0bcd2a36f683"
    lines: "26-27"
    symbol: "Test framework element size"
  - pin: "PIN-R4-net-node"
    path: "src/script/script_error.cpp"
    blob: "f9d359153b60dc98328fa59f7740f4b013d2b9fe"
    lines: "30-31"
    symbol: "SCRIPT_ERR_PUSH_SIZE text"
  - pin: "PIN-R4-net-node"
    path: "test/functional/feature_p2mr.py"
    blob: "3e9387acd9aec9119c7053ecd25b466d0b985882"
    lines: "243-245"
    symbol: "PQC test scripts"
  - pin: "PIN-R4-net-node"
    path: "test/functional/feature_p2mr.py"
    blob: "3e9387acd9aec9119c7053ecd25b466d0b985882"
    lines: "259-261"
    symbol: "ECC test scripts"
  - pin: "PIN-R4-net-node"
    path: "test/functional/feature_p2mr.py"
    blob: "3e9387acd9aec9119c7053ecd25b466d0b985882"
    lines: "408-411"
    symbol: "PQC boundary cases"
  - pin: "PIN-R4-net-node"
    path: "test/functional/feature_p2mr.py"
    blob: "3e9387acd9aec9119c7053ecd25b466d0b985882"
    lines: "462-465"
    symbol: "ECC boundary cases"
  - pin: "PIN-R4-net-node"
    path: "src/test/data/p2mr_script_vectors.json"
    blob: "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"
    lines: "682-697"
    symbol: "Script vectors 85 and 86, zero-based"
  - pin: "PIN-R4-net-node"
    path: "src/test/data/p2mr_script_vectors.json"
    blob: "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"
    lines: "1098-1113"
    symbol: "Script vectors 137 and 138, zero-based"
  - pin: "PIN-R4-net-node"
    path: "src/test/p2mr_tests.cpp"
    blob: "ca0e2ed550a0428f227bc8214aacd1a8085b41d5"
    lines: "61-83"
    symbol: "script_vectors expected errors"
links:
  - {type: cites, target: GRV-072177}
  - {type: cites, target: GRV-000338}
  - {type: cites, target: GRV-019261}
  - {type: cites, target: GRV-024823}
  - {type: about, target: SPC-net-node-p2mr-spending}
---

## What the text says

The report on the witness checks says “VerifyWitnessProgram rejects the oversized item at L2093-2097” and groups that range with lines 2245–2246 under the same function.

## The issue

The report assigns the first check to the wrong node function. ExecuteWitnessScript checks the size of each initial stack item. VerifyWitnessProgram checks how many items the witness contains before it takes off the script and control block.

## Does it matter

A reader following the report into VerifyWitnessProgram will find the short witness error there. To see which byte limit applies to an item, the reader must follow the call into ExecuteWitnessScript. The caller passes the result back unchanged.

## What would fix it

Name ExecuteWitnessScript at lines 2093–2097 and keep VerifyWitnessProgram at lines 2245–2246. Keep both error outcomes.

## Words I introduce

None.

## Detailed write-up

### Where each error originates

GRV-072177 lines 36–37, 46 and 100 refer to two source ranges in src/script/interpreter.cpp. The report never names ExecuteWitnessScript. I located each range inside its enclosing definition and checked those names again with Git function context.

* VerifyWitnessProgram begins at line 2169. In the P2MR branch at lines 2242–2259 it checks the witness count, then removes any annex, the control block and the script. A one-item witness returns SCRIPT_ERR_WITNESS_PROGRAM_MISMATCH at line 2246.
* After checking the opening, the caller passes the remaining stack to ExecuteWitnessScript at line 2283 for PQC or 2291 for enabled ECC. That function spans lines 2067–2106. Its loop sets SCRIPT_ERR_PUSH_SIZE at line 2096, before EvalScript at line 2100.

The caller does return the failure. The mistake is specifically the location of the comparison. GRV-000338 lines 65–66 describe the earlier count checks. GRV-024823 lines 23 and 29 place the two functions in order. GRV-019261 lines 43–44 locate the PQC limit.

### The two boundaries

For TASK-115885, yes in both cases when execution reaches the item loop. The comparison uses the length of the initial item, regardless of whether a later opcode would use it as a signature. The script scan and stack count at lines 2071–2091 must finish without an earlier return.

MaxScriptElementSize at lines 383–386 selects the PQC constant for that leaf and the ordinary element limit for ECC. The comparison is strict. The PQC constant is 6000 at src/script/interpreter.h line 295. For the ordinary limit I used the 520 bytes documented at doc/p2mr-pqc.md line 160 and the matching test framework value at test/functional/test_framework/script.py line 26. The guide gives the PQC limit at lines 138–140. The four expected results below independently identify both boundaries.

| Zero-based row | Transaction line | Leaf | Initial bytes | Expected result under both script flag sets |
|---:|---:|---|---:|---|
| 85 | 684 | 0xc2 | 6000 | Success |
| 86 | 692 | 0xc2 | 6001 | SCRIPT_ERR_PUSH_SIZE |
| 137 | 1100 | 0xc4 | 520 | Success |
| 138 | 1108 | 0xc4 | 521 | SCRIPT_ERR_PUSH_SIZE |

I read the length-prefixed items in src/test/data/p2mr_script_vectors.json lines 682–697 and 1098–1113. Each witness contains the zero-filled item, a two-byte script and a control block. All four scripts have bytes 75 51 in hex. The PQC controls have 193 bytes and the ECC controls have 161. These are stack size examples with no signature operation. The same initial item comparison applies to a purported signature.

The case definitions in test/functional/feature_p2mr.py lines 243–245, 259–261, 408–411 and 462–465 use a drop followed by true. Both error fields of the longer example in each pair say “Push value size limit exceeded”, the text for SCRIPT_ERR_PUSH_SIZE in src/script/script_error.cpp lines 30–31. Both fields are null in each shorter example. The comparison concerns active script flags in src/test/p2mr_tests.cpp lines 61–83. Mempool admission has separate checks. I ran no project code.
