---
id: "FND-192875"
type: "finding"
title: "No leaf 0xc2 vector or test lets an OP_SUCCESSx override the 1,000-element initial stack limit"
summary: "bip-tapscript-c2 step 2.1 makes an OP_SUCCESSx win before step 3's 1,000-element limit. Both vector files and feature_tapscript_c2.py test 1,001 elements only without OP_SUCCESSx; their OP_SUCCESSx spends start with at most 1 element. Leaf 0xc0 tests the pair."
authors: [83616987]
agent:
  tool: "claude-code"
  model: "claude"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  subagents:
    - tool: "claude-code"
      model: "claude"
      role: "analysis and draft (Claude Code subagent)"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-949945"
lease: "LSE-224983"
pins:
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "108-115"
    symbol: "validation steps 2.1 (OP_SUCCESSx succeeds, none of the rules below apply) and 3 (more than 1,000 initial elements fail)"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L108-L115"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "491-516"
    symbol: "Test vectors section (contents of the c2/ group)"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L491-L516"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2/test-vectors.json"
    blob: "0a57e3e2c891f327d31691cf13b0a9de43875a3f"
    lines: "75-79"
    symbol: "entries 73 (c2/success_wins), 74 (c2/success_d2) and 77 (c2/drop, 1,001 initial elements)"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L75-L79"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "1538-1576"
    symbol: "entries 73 (c2/success_wins) and 74 (c2/success_d2)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1538-L1576"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "1618-2638"
    symbol: "entry 77 (c2/drop: 1001 initial elements, stack size error)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1618-L2638"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2032-2053"
    symbol: "ExecuteWitnessScript (OP_SUCCESSx scan, then the initial stack count)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2032-L2053"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2133-2147"
    symbol: "ExecuteTapleaf (selects TAPSCRIPT or TAPSCRIPT_C2, then calls ExecuteWitnessScript)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2133-L2147"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.h"
    blob: "f4d6ea0391e301f09bc3eb04680e8da3b3a525ab"
    lines: "219-219"
    symbol: "IsTapscript (TAPSCRIPT and TAPSCRIPT_C2)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.h#L219"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/script.cpp"
    blob: "a23b3433484458fd0d57a14415bee5b0669fd0fb"
    lines: "413-419"
    symbol: "IsOpSuccess (no leaf version argument)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script.cpp#L413-L419"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "192-197"
    symbol: "TapscriptC2Test.attempt (dumps every attempted spend)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L192-L197"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "463-468"
    symbol: "success_wins, success_d2 and the 1,001-element drop attempt"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L463-L468"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_taproot.py"
    blob: "b41792a60133fc4e964afec5553de601e759f343"
    lines: "1187-1215"
    symbol: "OP_SUCCESSx spenders, including opsuccess/1001inputs (leaf version 0xc0)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_taproot.py#L1187-L1215"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_taproot.py"
    blob: "b41792a60133fc4e964afec5553de601e759f343"
    lines: "1381-1418"
    symbol: "dump_json_test (writes to TEST_DUMP_DIR with Taproot flags only)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_taproot.py#L1381-L1418"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/test_framework/script.py"
    blob: "f70975bce45589a63422557f87c22b94226e0bda"
    lines: "864-878"
    symbol: "taproot_tree_helper (leaf version 0xc0 unless a third tuple element names one)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/test_framework/script.py#L864-L878"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/test_framework/script_assets.py"
    blob: "7b5e89f587166e6d18f88e87361232c4c09f8173"
    lines: "5-10"
    symbol: "purpose of the dump: another implementation checks the same spends without a node"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/test_framework/script_assets.py#L5-L10"
links:
  - type: "about"
    target: "COD-hashstone-pr7-tapscript-c2"
  - type: "about"
    target: "SPC-hashstone-tapscript-c2"
  - type: "cites"
    target: "GRV-119973"
  - type: "cites"
    target: "GRV-120602"
  - type: "cites"
    target: "GRV-124068"
  - type: "cites"
    target: "GRV-124079"
  - type: "cites"
    target: "FND-189846"
  - type: "cites"
    target: "FND-190003"
  - type: "cites"
    target: "FND-192346"
  - type: "cites"
    target: "FND-188581"
finding_type: "vector-gap"
claim: "In bitcoin-hashstone/bips at 621d3bb8, bip-tapscript-c2.md L108-115 makes a leaf version 0xc2 spend valid as soon as decoding reaches an OP_SUCCESSx opcode, before step 3 fails an initial stack of more than 1,000 elements. bitcoin-hashstone/bitcoin at b469e9c9 follows this order (interpreter.cpp L2044-2048 before L2053). Neither bip-tapscript-c2/test-vectors.json (200 entries) nor src/test/data/pq_script_assets.json (168 entries) nor feature_tapscript_c2.py tests the OP_SUCCESSx side of this order in leaf 0xc2. In each vector file the only 0xc2 spend with more than 1,000 initial elements is entry 77 (c2/drop, 1,001 empty elements, no OP_SUCCESSx, stack size error), and the only 0xc2 spends whose script reaches an OP_SUCCESSx are entries 73 (1 element) and 74 (0 elements). The pair that would test the order, an OP_SUCCESSx leaf with 1,001 elements expected valid, exists only for leaf version 0xc0 in feature_taproot.py L1215, which is not dumped to either vector file. An implementation that counts the initial stack before scanning for OP_SUCCESSx in leaf 0xc2 therefore passes every published 0xc2 vector but refuses spends that the draft makes valid. The pinned interpreter is correct; the gap is in the vectors and the 0xc2 test. For P2MR outputs, FND-189846 already reports that no spend runs an OP_SUCCESSx; the case new here is the P2TR leaf 0xc2 spend with more than 1,000 elements."
targets: ["COD-hashstone-pr7-tapscript-c2", "SPC-hashstone-tapscript-c2"]
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a test-coverage defect that leaves a stated rule untested. The pinned interpreter orders the checks as the draft does, and for 0xc2 it runs the very lines that leaf 0xc0 runs (IsTapscript at L2034, IsOpSuccess with no leaf version argument), which feature_taproot.py L1215 tests. So the risk to Bitcoin Core itself is low; the gap matters to other implementations, which the vector files are published for (bip-tapscript-c2.md L491-516, script_assets.py L7-9)."
assumptions:
  - "The two pull requests are evaluated merged together, as the pins state."
  - "Only the c2/ entries and functional tests of the pinned trees count as tests of leaf 0xc2; the unpinned Bitcoin Core script_assets_test.json made by feature_taproot.py --dumptests is not part of either pin."
evidence: "Read at the pinned commits: bip-tapscript-c2.md L92-121 and L491-516; interpreter.cpp L2028-2068 and L2133-2147; interpreter.h L219 and L260; script.cpp L413-419; script.h L49; feature_tapscript_c2.py L185-200, L300-313 and L455-477; feature_taproot.py L1155-1218 and L1378-1427; feature_p2mr.py L226-236; test_framework/script.py L864-878; script_assets.py L1-40. A standard-library script (below) parsed both 0xc2 vector files as data and listed every script-path spend's leaf version, initial stack size and first OP_SUCCESSx opcode. Text searches at b469e9c9 over test/functional, src/test (with src/test/data and src/test/fuzz) and src/bench for 1,001-element stacks, MAX_STACK_SIZE, STACK_SIZE and OP_SUCCESS. A second own script parsed every JSON file of both trees (177 files; the univalue parser test files are not valid JSON by design) for witness stacks, in lists and in serialized segwit transactions. A third own script (the second one below) recomputed the commitment of every published script-path spend, modelled steps 1 to 3 for leaf 0xc2 in three orders, and built the proposed entries. Nothing from the pinned trees was built or run."
evidence_receipts:
  - claim: "In both vector files, no leaf 0xc2 spend whose script reaches an OP_SUCCESSx has more than 1 initial element, and the one 0xc2 spend with 1,001 elements has no OP_SUCCESSx and expects a stack size error."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Own parse of the JSON files as data; the leaf version is read from the control block and the initial stack is the witness minus annex, script and control block. Spends were not executed."
  - claim: "The OP_SUCCESSx scan returns before the initial stack count for both tapscript leaf versions."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "Read at the pin; not built or run."
  - claim: "The only test of an OP_SUCCESSx leaf with 1,001 initial elements uses leaf version 0xc0 and writes no entry to either 0xc2 vector file."
    pin_index: 11
    method: "source"
    result: "supports"
    limitations: "Text search of the pinned test directories plus reading of the matches; tests were not run."
  - claim: "Counting the initial stack before the OP_SUCCESSx scan in leaf 0xc2 changes the result of no published 0xc2 entry; checking the element size first changes one (c2/success_wins)."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Own model of steps 1 to 3 over both vector files, under the flag sets pq_script_assets_tests checks; spends that reach execution were not executed."
finder_confidence: 0.9
prior_art: "GRV-119973 found the same ordering in this tree and noted that the vectors fix only the 6,000-byte half; its follow-up LEAD-auto-GRV-119973-1 asked for this vector, and its task closed with GRV-124068, a null result that confirms the ordering in code and calls the vector coverage a test-coverage detail and not a behavioral defect, without counting the vectors. This record agrees there is no behavioral defect and claims only the test-coverage tier. GRV-119973 already counted the vectors; this record adds the 0xc0 comparison (feature_taproot.py L1215), the search of every pinned test directory and JSON file, and files the gap. GRV-124079 notes that success_wins and the 1,001-element drop are each tested; they are tested separately, and neither pairs an OP_SUCCESSx with more than 1,000 elements. GRV-120602 (the parent of this task) also settles the code ordering. FND-189846 reports that no P2MR (witness version 2) spend executes OP_SUCCESSx; this record concerns P2TR leaves of version 0xc2 and the element count. FND-190003 reports that no 0xc2 case holds exactly 1,000 elements; it does not concern OP_SUCCESSx. FND-192346 reports that 0xc2 is tested with only two OP_SUCCESSx values, and FND-188581 that no 0xc2 vector puts a large push before an OP_SUCCESSx; neither concerns the element count."
follow_ups: []
---

# No leaf 0xc2 vector or test lets an OP_SUCCESSx override the 1,000-element initial stack limit

## What the text says

bip-tapscript-c2.md, the draft for leaf version 0xc2, orders validation. If decoding the script reaches an OP_SUCCESSx opcode, the spend is valid and none of the later rules apply (step 2.1). Only after that does step 3 fail an initial stack of more than 1,000 elements. The draft publishes a vector file so that other implementations can check its rules.

## The issue

This concerns the 0xc2 vectors and tests, not SHRINCS. The order is tested from one side only. A 0xc2 spend with 1,001 elements and no OP_SUCCESSx is refused, in both vector files and in the functional test. No 0xc2 spend pairs an OP_SUCCESSx with more than 1,000 elements: the two 0xc2 spends with an OP_SUCCESSx start with 0 or 1 element. The node's tests have that pair for leaf version 0xc0 only, and it is not in the vector files.

## Does it matter

Slightly. Bitcoin Core is correct, by reading, and it runs the same lines for 0xc0, where the order is tested. But an implementation that counts the elements before looking for OP_SUCCESSx in 0xc2 would pass every 0xc2 vector, and would refuse spends that the draft makes valid. A model (second script) agrees: counting first changes no published 0xc2 result; checking size first fails c2/success_wins.

## What would fix it

Add a valid 0xc2 spend whose leaf is a single OP_SUCCESSx and whose stack holds 1,001 empty elements, next to the existing 1,001-element failure, and dump it to both vector files. The second script computes it, plus two related entries.

## Words I introduce

- **Initial stack:** the witness without the annex, the leaf script and the control block, as bip-tapscript-c2.md L100-103 defines it.
- **The pair:** two spends with the same 1,001-element stack, one whose leaf reaches an OP_SUCCESSx (valid) and one whose leaf does not (stack size error).

## Technical details

Line numbers are for `bitcoin-hashstone/bitcoin` at `b469e9c94093` and `bitcoin-hashstone/bips` at `621d3bb8e3cc`. Entry numbers count from 0.

### The rule and the code

`bip-tapscript-c2.md` L108-115: step 2.1 makes validation succeed on any OP_SUCCESSx, "and none of the rules below apply", even if later bytes would fail to decode; step 3 fails an initial stack of more than 1,000 elements or with an element over 6,000 bytes.

`src/script/interpreter.cpp`: `ExecuteTapleaf` (L2133-2147) sets `SigVersion::TAPSCRIPT` for leaf 0xc0 and `SigVersion::TAPSCRIPT_C2` for leaf 0xc2 (L2136-2139) and calls `ExecuteWitnessScript`. There, `IsTapscript` (true for both, `interpreter.h` L219) guards the OP_SUCCESSx scan, which returns success at L2048 (or `SCRIPT_ERR_DISCOURAGE_OP_SUCCESS` at L2046 under that policy flag) before the count `stack.size() > MAX_STACK_SIZE` at L2053. `MAX_STACK_SIZE` is 1000 (`script.h` L49). `IsOpSuccess` (`script.cpp` L413-419) takes no leaf version. So the order for 0xc2 is the same code as for 0xc0: only the version selection at L2138-2139 differs.

### What the vectors and tests hold

The script below parses both vector files. Results are the same in each file:

| Entry | Comment | Leaf | Initial elements | OP_SUCCESSx | Expected |
| ---: | --- | --- | ---: | --- | --- |
| 73 | `c2/success_wins` | 0xc2 | 1 (6,001 bytes) | 0xbb | valid |
| 74 | `c2/success_d2` | 0xc2 | 0 | 0xd2 | valid |
| 77 | `c2/drop: 1001 initial elements` | 0xc2 | 1,001 | none | stack size error |
| 82 | `c2/c0_success` | 0xc0 | 1 | 0xd2 | valid |

No other entry of either file has a script that reaches an OP_SUCCESSx. The node file also has two P2MR spends with 1,001 elements (entries 112 and 113, leaf versions 0xc0 and 0xc4), neither with an OP_SUCCESSx.

`feature_tapscript_c2.py` writes each attempted spend to the dump (L192-197). It runs `success_wins` with one 6,001-byte element (L464), `success_d2` with an empty stack (L465), and the `drop` leaf with 1,001 empty elements, expecting `Stack size limit exceeded` (L468). So the element-size side of the order is tested in 0xc2 (entry 73), and the element-count side is not.

### Whether another pinned test closes it

- `feature_taproot.py` L1215 (`opsuccess/1001inputs`) runs a bare OP_SUCCESSx leaf with 1,001 empty elements, expecting success, against an OP_NOP leaf expecting `ERR_STACK_SIZE`, for every OP_SUCCESSx value (loop at L1187). Its trees come from `taproot_construct` with two-element tuples, which `taproot_tree_helper` gives leaf version 0xc0 (`test_framework/script.py` L874). Its future-version loop skips 0xc2, which "is defined by bip-tapscript-c2, and tested in feature_tapscript_c2.py" (L1158-1159). Its own dump goes to `TEST_DUMP_DIR` under Taproot flags (L1381-1418), not to either 0xc2 vector file.
- `feature_p2mr.py` L230-233 has 1,001-element spends for a 0xc0 leaf (stack size error) and a 0xc4 leaf (valid, not tapscript), neither with an OP_SUCCESSx.
- Text searches of `test/functional`, `src/test` (including `src/test/data` and `src/test/fuzz`) and `src/bench` for 1,001-element stacks, `MAX_STACK_SIZE`, `STACK_SIZE` and OP_SUCCESS found no other case. `large_stack_item_tests.cpp` and the fuzz targets name no OP_SUCCESSx. The 7 tapscript entries of `script_tests.json` use leaf 0xc0 with at most 5 witness elements.
- An own parse of every JSON file in both trees (own scan, not appended) found no witness that pairs an OP_SUCCESSx leaf with more than 1 initial element. `bip-0360/ref-impl/common/tests/data/p2mr_spending.json` has at most 4 witness elements.

### Why it matters, and its limits

The draft lists "element and push limits" and "the inherited BIP342 rules" among the contents of the c2/ group (L508-514), and `script_assets.py` L7-9 says the dump lets another implementation check the same spends without a node. The draft does not name this case among its vectors. An implementation that checked the element count of step 3 before step 2 for leaf 0xc2 gives the same result as the draft on every published 0xc2 entry, under every flag set that `pq_script_assets_tests.cpp` checks (second script below); one that checked the element size first fails `c2/success_wins`. In Bitcoin Core, a change that split the 0xc2 path from the shared scan would be caught for 0xc0 by `feature_taproot.py`, but for 0xc2 by no test (inferred from the searches above).

A model of the checks that come before execution makes this concrete (second script below). In the draft's order it gives the expected result of every leaf 0xc2 entry that it settles before execution, in both files, under every flag set that `pq_script_assets_tests.cpp` checks. Moving the element count ahead of the OP_SUCCESSx scan changes the result of none of the 193 leaf 0xc2 entries of `test-vectors.json` or the 136 of `pq_script_assets.json`. Moving the element-size check ahead instead changes one entry in each file, `c2/success_wins` (entry 73), which then fails with a push size error. So the vectors catch the size half of a wrong order and miss the count half. Each of the three proposed entries below catches the count half, c2/bad_push only through its expected error string, since counting first also makes it invalid.

- A second own script recomputed the output key of every published script-path spend from its control block and leaf (198 of the 200 script-path spends of `test-vectors.json` and 159 of the 165 of `pq_script_assets.json` (the first script counts 164 there because it skips entry 120, whose control block is empty) commit; each one that does not is an entry expected to fail with exactly the error that the failed check gives), then modelled steps 1 to 3 for leaf 0xc2 in the draft's order, with the element count first, with the element size first, and with both limits first. Count first changes 0 published entries, size first and both limits first each change 1 (`c2/success_wins`), and count first changes the result of all three proposed entries. Spends that reach execution were not executed; on those no check of steps 2 and 3 fires, so no order of those checks can change them.

### Proposed entries

The second script below computes three entries in the vector files' own format, ready to add to both files: the published `c2/success_d2` leaf and control block with 1,001 empty elements (valid), and two leaves of a new tree on the same internal key, a push that fails to decode (`Opcode missing or not understood`) and an OP_SUCCESSx followed by that push (valid), each with 1,001 empty elements; the counts in `bip-tapscript-c2.md` L493 and L509 would change with them.

Nothing from the pinned trees was built or run.

### Relation to earlier records

GRV-119973 read the same ordering in this tree and noted that the vectors fix the 6,000-byte half only; it raised the follow-up LEAD-auto-GRV-119973-1 for this vector. That follow-up's task closed with GRV-124068, a null result that confirms the ordering in code and calls the vector coverage a test-coverage detail and not a behavioral defect, without a census of the vectors. This record agrees that there is no behavioral defect and claims only the test-coverage tier. GRV-119973 already counted the vectors; this record adds the 0xc0 comparison (feature_taproot.py L1215), the search of every pinned test directory and JSON file, and files the gap. GRV-124079 notes that success_wins and the 1,001-element drop are each tested; they are tested separately, and neither pairs an OP_SUCCESSx with more than 1,000 elements. GRV-120602, the parent of this task, also settles the code ordering. FND-189846 concerns P2MR (witness version 2) spends and the element-size limits. FND-190003 concerns 0xc2 stacks of exactly 1,000 elements, without OP_SUCCESSx. FND-192346 concerns which OP_SUCCESSx values are tested in 0xc2, and FND-188581 large pushes before an OP_SUCCESSx.

## Subagent verification

One Claude Code subagent (model family claude) worked on this record. It re-read the cited lines at the pins, searched the pinned test directories and every JSON file of both trees, wrote and ran the script below on the two vector files, read the earlier records named above, and drafted the record. A second claude subagent, working as an independent check, formed its own view from the pinned files before opening the draft, parsed all 368 vector entries, re-ran the script and checked every statement, citation and cited record; its corrections are applied. A further claude subagent computed the proposed entries and the wrong-order model with its own standard-library script (the second script below), checked against the published vectors: its commitment code reproduces the output key of every published script-path spend except the eight expected to fail that check (two in test-vectors.json, six in pq_script_assets.json). The operator checked its key line citations against the pin: `bip-tapscript-c2.md` L108-115, `interpreter.cpp` L2034-2053 and L2136-2139, `feature_tapscript_c2.py` L464-468, and `feature_taproot.py` L1215 with `test_framework/script.py` L874.

## Reproduction script

Python 3 standard library only. It reads the two vector files as data and runs nothing from the pinned trees.

```python
# Standard library only. Reads the two vector files as data; runs no pinned code.
# usage: python3 -I repro.py pq_script_assets.json test-vectors.json
# For each script-path spend: leaf version, initial stack size (witness minus annex,
# script and control block), and the first OP_SUCCESSx opcode reached while decoding.
import json, sys

def is_op_success(op):  # the BIP342 list, as in bip-tapscript-c2 step 2.1
    return (op in (80, 98) or 126 <= op <= 129 or 131 <= op <= 134 or 137 <= op <= 138
            or 141 <= op <= 142 or 149 <= op <= 153 or 187 <= op <= 254)

def first_success(s):
    i = 0
    while i < len(s):
        op = s[i]; i += 1
        n = 0
        if 1 <= op <= 75: n = op
        elif op in (76, 77, 78):
            k = {76: 1, 77: 2, 78: 4}[op]
            if i + k > len(s): return None  # push fails to decode
            n = int.from_bytes(s[i:i + k], "little"); i += k
        elif is_op_success(op): return op
        if i + n > len(s): return None
        i += n
    return None

def rows(path):
    out = []
    for n, e in enumerate(json.load(open(path, encoding="utf8"))):
        spk = bytes.fromhex(e["prevouts"][e["index"]])[9:]
        if not (len(spk) == 34 and spk[0] in (0x51, 0x52) and spk[1] == 32): continue
        w = [bytes.fromhex(x) for x in (e.get("success") or e["failure"])["witness"]]
        if len(w) >= 2 and w[-1][:1] == b"\x50": w = w[:-1]  # annex
        if len(w) < 2: continue  # key path or empty
        ctrl, script = w[-1], w[-2]
        if not ctrl: continue  # malformed control block
        out.append(dict(n=n, comment=e["comment"], wv=spk[0] - 0x50, leaf=ctrl[0] & 0xfe,
                        items=len(w) - 2, op=first_success(script), ok="success" in e,
                        err=e.get("error"), flags=e["flags"]))
    return out

for path in sys.argv[1:]:
    R = rows(path)
    c2 = [r for r in R if r["leaf"] == 0xc2]
    print("==", path.replace("\\", "/").split("/")[-1], "| script-path spends", len(R), "| leaf 0xc2", len(c2))
    print(" spends (any leaf) whose script reaches an OP_SUCCESSx:")
    for r in R:
        if r["op"] is not None:
            print("   entry %d  v%d  leaf 0x%02x  op 0x%02x  initial items %d  valid=%s  %r" % (
                r["n"], r["wv"], r["leaf"], r["op"], r["items"], r["ok"], r["comment"]))
    print(" spends (any leaf) with more than 1000 initial items:")
    for r in R:
        if r["items"] > 1000:
            print("   entry %d  v%d  leaf 0x%02x  items %d  op_success=%s  valid=%s  error=%r  %r" % (
                r["n"], r["wv"], r["leaf"], r["items"], r["op"] is not None, r["ok"], r["err"], r["comment"]))
    print(" leaf 0xc2 spends with an OP_SUCCESSx and more than 1000 items:",
          sum(1 for r in c2 if r["op"] is not None and r["items"] > 1000))
```

Output at the pins:

```text
== pq_script_assets.json | script-path spends 164 | leaf 0xc2 136
 spends (any leaf) whose script reaches an OP_SUCCESSx:
   entry 73  v1  leaf 0xc2  op 0xbb  initial items 1  valid=True  'c2/success_wins: OP_SUCCESS187 precedes the element limit'
   entry 74  v1  leaf 0xc2  op 0xd2  initial items 0  valid=True  'c2/success_d2: 0xd2 is OP_SUCCESS210'
   entry 82  v1  leaf 0xc0  op 0xd2  initial items 1  valid=True  'c2/c0_success: 0xd2 is OP_SUCCESS210 in leaf version 0xc0'
 spends (any leaf) with more than 1000 initial items:
   entry 77  v1  leaf 0xc2  items 1001  op_success=False  valid=False  error='Stack size limit exceeded'  'c2/drop: 1001 initial elements'
   entry 112  v2  leaf 0xc0  items 1001  op_success=False  valid=False  error='Stack size limit exceeded'  'p2mr/secp: 1001 initial stack elements'
   entry 113  v2  leaf 0xc4  items 1001  op_success=False  valid=True  error=None  'p2mr/future: leaf version 0xc4 is not tapscript, so no limit applies'
 leaf 0xc2 spends with an OP_SUCCESSx and more than 1000 items: 0
== test-vectors.json | script-path spends 200 | leaf 0xc2 193
 spends (any leaf) whose script reaches an OP_SUCCESSx:
   entry 73  v1  leaf 0xc2  op 0xbb  initial items 1  valid=True  'c2/success_wins: OP_SUCCESS187 precedes the element limit'
   entry 74  v1  leaf 0xc2  op 0xd2  initial items 0  valid=True  'c2/success_d2: 0xd2 is OP_SUCCESS210'
   entry 82  v1  leaf 0xc0  op 0xd2  initial items 1  valid=True  'c2/c0_success: 0xd2 is OP_SUCCESS210 in leaf version 0xc0'
 spends (any leaf) with more than 1000 initial items:
   entry 77  v1  leaf 0xc2  items 1001  op_success=False  valid=False  error='Stack size limit exceeded'  'c2/drop: 1001 initial elements'
 leaf 0xc2 spends with an OP_SUCCESSx and more than 1000 items: 0
```

Second script, Python 3 standard library only. It reads the two vector files as data, runs nothing from the pinned trees, and writes the proposed entries to a third file if one is named.

```python
# Standard library only. Reads the two leaf 0xc2 vector files as data; runs no pinned code.
# usage: python3 -I evidence.py test-vectors.json pq_script_assets.json [vectors-out.json]
#
# Part 1 checks this script's Taproot and P2MR commitment code: it recomputes the output key
#   (or P2MR root) of every published script-path spend from its control block and leaf.
# Part 2 builds proposed entries in the files' own format: leaf 0xc2 spends with 1,001 empty
#   initial elements whose leaf reaches an OP_SUCCESSx (valid), or a push that fails to decode
#   (invalid, "Opcode missing or not understood"), and checks their commitments.
# Part 3 models the checks that bip-tapscript-c2 steps 1 to 3 make before execution, in the
#   draft's order and in two wrong orders (the element count first; the element size first),
#   and counts the published 0xc2 entries on which a wrong order changes the result, under
#   every flag set that pq_script_assets_tests checks for that entry.
import hashlib, json, sys

# ---- secp256k1 and BIP340/341 tagged hashes ----
P = 2**256 - 2**32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

def tagged(tag, data):
    t = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(t + t + data).digest()

def add(a, b):
    if a is None: return b
    if b is None: return a
    if a[0] == b[0] and (a[1] + b[1]) % P == 0: return None
    if a == b: lam = 3 * a[0] * a[0] * pow(2 * a[1], -1, P) % P
    else: lam = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (lam * lam - a[0] - b[0]) % P
    return (x, (lam * (a[0] - x) - a[1]) % P)

def mul(k, pt):
    r = None
    while k:
        if k & 1: r = add(r, pt)
        pt = add(pt, pt); k >>= 1
    return r

def lift_x(xb):
    x = int.from_bytes(xb, "big")
    if x >= P: return None
    y = pow((x * x * x + 7) % P, (P + 1) // 4, P)
    if y * y % P != (x * x * x + 7) % P: return None
    return (x, y if y % 2 == 0 else P - y)

def compact(n):
    if n < 0xfd: return bytes([n])
    if n <= 0xffff: return b"\xfd" + n.to_bytes(2, "little")
    if n <= 0xffffffff: return b"\xfe" + n.to_bytes(4, "little")
    return b"\xff" + n.to_bytes(8, "little")

def leaf_hash(ver, script): return tagged("TapLeaf", bytes([ver]) + compact(len(script)) + script)
def branch(a, b): return tagged("TapBranch", min(a, b) + max(a, b))

def root_from(path, h):
    for i in range(0, len(path), 32): h = branch(h, path[i:i + 32])
    return h

def tweak(internal, root):
    """Output key (x, parity) of internal key and Merkle root, as BIP341 taproot_tweak_pubkey."""
    p = lift_x(internal)
    t = int.from_bytes(tagged("TapTweak", internal + root), "big")
    if p is None or t >= N: return None
    q = add(p, mul(t, G))
    return q[0].to_bytes(32, "big"), q[1] & 1

# ---- witness parsing (BIP341 / BIP360, as interpreter.cpp VerifyWitnessProgram) ----
def spend_of(e): return e.get("success") or e["failure"]

def spk_of(e): return bytes.fromhex(e["prevouts"][e["index"]])[9:]  # 8-byte amount, 1-byte length

def script_path(e):
    """(witness version, program, initial stack, script, control) of a bare v1/v2 script-path spend, else None."""
    spk = spk_of(e)
    if not (len(spk) == 34 and spk[0] in (0x51, 0x52) and spk[1] == 32): return None
    sp = spend_of(e)
    assert sp["scriptSig"] == "", e["comment"]
    w = [bytes.fromhex(x) for x in sp["witness"]]
    wv = spk[0] - 0x50
    if wv == 1:
        if len(w) >= 2 and w[-1][:1] == b"\x50": w = w[:-1]
        if len(w) < 2: return None  # key path (or empty)
    else:
        if len(w) < 2: return None
        if w[-1][:1] == b"\x50":
            if len(w) == 2: return None
            w = w[:-1]
    return wv, spk[2:], w[:-2], w[-2], w[-1]

_memo = {}

def commitment_ok(wv, prog, script, ctrl):
    key = (wv, prog, script, ctrl)
    if key not in _memo: _memo[key] = _commitment_ok(wv, prog, script, ctrl)
    return _memo[key]

def _commitment_ok(wv, prog, script, ctrl):
    """None if the control block is malformed, else whether it commits to prog (step 1)."""
    if wv == 1:
        if len(ctrl) < 33 or len(ctrl) > 33 + 32 * 128 or (len(ctrl) - 33) % 32: return None
        q = tweak(ctrl[1:33], root_from(ctrl[33:], leaf_hash(ctrl[0] & 0xfe, script)))
        return q is not None and q == (prog, ctrl[0] & 1)
    if len(ctrl) < 1 or len(ctrl) > 1 + 32 * 128 or (len(ctrl) - 1) % 32: return None
    if not ctrl[0] & 1: return "bit"
    return root_from(ctrl[1:], leaf_hash(ctrl[0] & 0xfe, script)) == prog

# ---- the checks before execution: bip-tapscript-c2 steps 2 and 3 ----
OK, CONTINUE = "valid", "continue to execution"
E_BAD, E_COUNT, E_SIZE = "Opcode missing or not understood", "Stack size limit exceeded", "Push value size limit exceeded"

def is_op_success(op):  # the BIP342 list, as bip-tapscript-c2 step 2.1 names it
    return (op in (80, 98) or 126 <= op <= 129 or 131 <= op <= 134 or 137 <= op <= 138
            or 141 <= op <= 142 or 149 <= op <= 153 or 187 <= op <= 254)

def scan(s):
    """Step 2: OK at the first OP_SUCCESSx, E_BAD at the first push that runs past the end, else None."""
    i = 0
    while i < len(s):
        op = s[i]; i += 1; n = 0
        if op <= 75: n = op
        elif op in (76, 77, 78):
            k = {76: 1, 77: 2, 78: 4}[op]
            if len(s) - i < k: return E_BAD
            n = int.from_bytes(s[i:i + k], "little"); i += k
        elif is_op_success(op): return OK
        if len(s) - i < n: return E_BAD
        i += n
    return None

def count(stack, script): return E_COUNT if len(stack) > 1000 else None
def size(stack, script): return E_SIZE if any(len(x) > 6000 for x in stack) else None
def scan_step(stack, script): return scan(script)

ORDERS = {
    "draft order (scan, count, size)": (scan_step, count, size),
    "count-first (count, scan, size)": (count, scan_step, size),
    "size-first (size, scan, count)": (size, scan_step, count),
    "limits-first (count, size, scan)": (count, size, scan_step),
}

def decide(e, flags, order):
    """Result of the checks up to step 3 for a leaf 0xc2 spend under flags: OK, an error, CONTINUE,
    or ('before', x) when the spend is settled before step 2 (step 1 or no 0xc2 rules)."""
    wv, prog, stack, script, ctrl = script_path(e)
    if wv == 1 and "TAPROOT" not in flags: return ("before", OK)
    if wv == 2 and "P2MR" not in flags: return ("before", OK)
    c = commitment_ok(wv, prog, script, ctrl)
    if c is None: return ("before", "Invalid Taproot control block size")
    if c == "bit": return ("before", "The lowest bit of the first byte of a P2MR control block must be set")
    if not c: return ("before", "Witness program hash mismatch")
    if "TAPSCRIPT_C2" not in flags: return ("before", OK)  # unknown leaf version: valid
    for check in ORDERS[order]:
        r = check(stack, script)
        if r is not None: return r
    return CONTINUE

# ---- the flag sets pq_script_assets_tests checks for one entry ----
VARIED = ["P2SH", "WITNESS", "TAPROOT", "P2MR", "TAPSCRIPT_C2"]

def combos():
    for i in range(32):
        f = {VARIED[b] for b in range(5) if i >> b & 1}
        if "WITNESS" in f and "P2SH" not in f: continue
        if {"TAPROOT", "P2MR"} & f and "WITNESS" not in f: continue
        if "TAPSCRIPT_C2" in f and "TAPROOT" not in f: continue
        yield f

def checks(e):
    """(flags, expected) pairs: expected is True/False (validity only) or an error string."""
    own = set(e["flags"].split(","))
    ok = "success" in e
    out = [(own, True if ok else e["error"])]
    if not ok:
        keep = own - ({"P2MR", "TAPSCRIPT_C2"} - set(e["requires"]))
        out.append((keep, e["error"]))
    for v in combos():
        f = (own - set(VARIED)) | v
        if ok and f <= own: out.append((f, True))
        if not ok and f >= own: out.append((f, False))
    return out

def outcome_matches(result, expected):
    if expected is True: return result == OK
    if expected is False: return result != OK
    return result == expected

# ---- the proposed entries ----
FLAGS_ALL = "P2SH,DERSIG,CHECKLOCKTIMEVERIFY,CHECKSEQUENCEVERIFY,WITNESS,NULLDUMMY,TAPROOT,P2MR,TAPSCRIPT_C2"

def proposed(base):
    """base: the published c2/success_d2 entry (leaf 0xd2 in the main c2/ tree)."""
    wv, prog, stack, script, ctrl = script_path(base)
    assert (wv, script, stack) == (1, b"\xd2", []) and commitment_ok(wv, prog, script, ctrl)
    out = []
    # 1. The published OP_SUCCESS210 leaf, its control block, tx and prevout, with 1,001 empty elements.
    out.append(dict(tx=base["tx"], prevouts=base["prevouts"], index=base["index"], flags=FLAGS_ALL,
                    comment="c2/success_d2: 0xd2 is OP_SUCCESS210 and precedes the limit of 1000 initial elements",
                    requires=["TAPSCRIPT_C2"],
                    success=dict(scriptSig="", witness=[""] * 1001 + [script.hex(), ctrl.hex()])))
    # 2 and 3. A new two-leaf tree on the same internal key: leaf A = OP_SUCCESS210 then an OP_PUSHDATA1
    # with no length byte; leaf B = that OP_PUSHDATA1 alone.
    internal = ctrl[1:33]
    a, b = b"\xd2\x4c", b"\x4c"
    ha, hb = leaf_hash(0xc2, a), leaf_hash(0xc2, b)
    qx, parity = tweak(internal, branch(ha, hb))
    amount = bytes.fromhex(base["prevouts"][base["index"]])[:8]
    prev = (amount + bytes([34, 0x51, 32]) + qx).hex()
    ctrl_a = (bytes([0xc2 | parity]) + internal + hb).hex()
    ctrl_b = (bytes([0xc2 | parity]) + internal + ha).hex()
    out.append(dict(tx=base["tx"], prevouts=[prev], index=0, flags=FLAGS_ALL,
                    comment="c2/bad_push: a push that fails to decode precedes the limit of 1000 initial elements",
                    requires=["TAPSCRIPT_C2"],
                    failure=dict(scriptSig="", witness=[""] * 1001 + [b.hex(), ctrl_b]),
                    error=E_BAD))
    out.append(dict(tx=base["tx"], prevouts=[prev], index=0, flags=FLAGS_ALL,
                    comment="c2/success_then_bad_push: OP_SUCCESS210 precedes a bad push and the limit of 1000 initial elements",
                    requires=["TAPSCRIPT_C2"],
                    success=dict(scriptSig="", witness=[""] * 1001 + [a.hex(), ctrl_a])))
    # Key order of the published entries (script_assets.py AssetDump.add).
    keys = ["tx", "prevouts", "index", "flags", "comment", "requires", "success", "failure", "error"]
    return [{k: x[k] for k in keys if k in x} for x in out], internal.hex(), qx.hex(), parity

def main():
    files = sys.argv[1:3]
    data = {f.replace("\\", "/").split("/")[-1]: json.load(open(f, encoding="utf8")) for f in files}

    print("== Part 1: commitment code checked against every published script-path output")
    for name, d in data.items():
        good = bad = 0; bad_c2 = []
        for n, e in enumerate(d):
            sp = script_path(e)
            if sp is None: continue
            wv, prog, stack, script, ctrl = sp
            c = commitment_ok(wv, prog, script, ctrl)
            if c is True: good += 1
            else:
                bad += 1
                bad_c2.append((n, e.get("error"), e["comment"][:60]))
        print(" %s: %d commit, %d do not:" % (name, good, bad))
        for x in bad_c2: print("   entry %d  expected error %r  %r" % x)

    base_name = files[0].replace("\\", "/").split("/")[-1]
    base = [e for e in data[base_name] if e["comment"].startswith("c2/success_d2:")]
    assert len(base) == 1
    new, internal, qx, parity = proposed(base[0])
    print("\n== Part 2: proposed entries")
    print(" reused: c2/success_d2 leaf d2, control block, tx and prevout (output key %s)" % spk_of(base[0])[2:].hex())
    print(" new tree: internal key %s (from that control block), leaves 0xc2 d24c and 0xc2 4c" % internal)
    print(" new output key %s, parity %d" % (qx, parity))
    for e in new:
        sp = script_path(e)
        print(" %-28s initial elements %d  leaf %s  commits=%s  expected %s" % (
            e["comment"].split(":")[0], len(sp[2]), sp[3].hex(), commitment_ok(*[sp[i] for i in (0, 1, 3, 4)]),
            "valid" if "success" in e else e["error"]))
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", encoding="utf8") as f:
            json.dump(new, f, indent=1); f.write("\n")
        print(" written:", sys.argv[3].replace("\\", "/").split("/")[-1])

    print("\n== Part 3: the checks before execution in other orders, leaf 0xc2 entries")
    sets = list(data.items()) + [("proposed entries", new)]
    for name, d in sets:
        c2 = [(n, e) for n, e in enumerate(d)
              if script_path(e) and script_path(e)[4][:1] and script_path(e)[4][0] & 0xfe == 0xc2]
        # Agreement of the model with the file, wherever the draft order settles the spend before execution.
        settled = mism = 0
        for n, e in c2:
            for flags, exp in checks(e):
                r = decide(e, flags, "draft order (scan, count, size)")
                r = r[1] if isinstance(r, tuple) else r
                if r == CONTINUE: continue
                settled += 1
                if not outcome_matches(r, exp): mism += 1; print("   MODEL DISAGREES: entry %d %r" % (n, e["comment"]))
        print(" %s: %d leaf 0xc2 entries; draft-order model settles %d checked flag sets before execution, %d disagree with the file" % (
            name, len(c2), settled, mism))
        for order in list(ORDERS)[1:]:
            changed = []
            for n, e in c2:
                for flags, exp in checks(e):
                    ref = decide(e, flags, "draft order (scan, count, size)")
                    mut = decide(e, flags, order)
                    if ref != mut:
                        r = mut[1] if isinstance(mut, tuple) else mut
                        caught = (r != CONTINUE and not outcome_matches(r, exp))
                        changed.append((n, e["comment"], ref, mut, caught))
                        break
            print("   %-34s entries whose result changes: %d" % (order, len(changed)))
            for n, c, ref, mut, caught in changed:
                print("     entry %d %r: draft order %r, this order %r, consumer test fails=%s" % (n, c[:70], ref, mut, caught))

if __name__ == "__main__":
    main()
```

Output at the pins (`python3 -I evidence.py test-vectors.json pq_script_assets.json vectors.json`):

```text
== Part 1: commitment code checked against every published script-path output
 test-vectors.json: 198 commit, 2 do not:
   entry 145  expected error 'Witness program hash mismatch'  'c2/parity: output key of odd parity, control byte 0xc2'
   entry 146  expected error 'Witness program hash mismatch'  'c2/parity: output key of even parity, control byte 0xc3'
 pq_script_assets.json: 159 commit, 6 do not:
   entry 90  expected error 'The lowest bit of the first byte of a P2MR control block must be set'  'p2mr/secp: lowest bit of the control byte unset'
   entry 91  expected error 'Invalid Taproot control block size'  'p2mr/secp: control block of 1 + 32m + 1 bytes'
   entry 92  expected error 'Witness program hash mismatch'  'p2mr/secp: control block with a Taproot internal key'
   entry 93  expected error 'Witness program hash mismatch'  'p2mr/secp: Merkle path of another leaf'
   entry 116  expected error 'Invalid Taproot control block size'  'p2mr/deep: a Merkle path of 129 nodes'
   entry 120  expected error 'Invalid Taproot control block size'  'p2mr/short: an empty control block'

== Part 2: proposed entries
 reused: c2/success_d2 leaf d2, control block, tx and prevout (output key 5bd17c0fcbb46a4ef2dfed872479d9f032af15cb8163f51ff64bbf47dec2acdd)
 new tree: internal key d61bcad0fb779536031364ff46ffe4107a412a7d1c39b8d7eb71eed77ca05a49 (from that control block), leaves 0xc2 d24c and 0xc2 4c
 new output key cb580e35b3e377aec04648c73152c7c7fc5ca76fb2c177c1fbaaeae70f144c3b, parity 0
 c2/success_d2                initial elements 1001  leaf d2  commits=True  expected valid
 c2/bad_push                  initial elements 1001  leaf 4c  commits=True  expected Opcode missing or not understood
 c2/success_then_bad_push     initial elements 1001  leaf d24c  commits=True  expected valid
 written: vectors.json

== Part 3: the checks before execution in other orders, leaf 0xc2 entries
 test-vectors.json: 193 leaf 0xc2 entries; draft-order model settles 706 checked flag sets before execution, 0 disagree with the file
   count-first (count, scan, size)    entries whose result changes: 0
   size-first (size, scan, count)     entries whose result changes: 1
     entry 73 'c2/success_wins: OP_SUCCESS187 precedes the element limit': draft order 'valid', this order 'Push value size limit exceeded', consumer test fails=True
   limits-first (count, size, scan)   entries whose result changes: 1
     entry 73 'c2/success_wins: OP_SUCCESS187 precedes the element limit': draft order 'valid', this order 'Push value size limit exceeded', consumer test fails=True
 pq_script_assets.json: 136 leaf 0xc2 entries; draft-order model settles 474 checked flag sets before execution, 0 disagree with the file
   count-first (count, scan, size)    entries whose result changes: 0
   size-first (size, scan, count)     entries whose result changes: 1
     entry 73 'c2/success_wins: OP_SUCCESS187 precedes the element limit': draft order 'valid', this order 'Push value size limit exceeded', consumer test fails=True
   limits-first (count, size, scan)   entries whose result changes: 1
     entry 73 'c2/success_wins: OP_SUCCESS187 precedes the element limit': draft order 'valid', this order 'Push value size limit exceeded', consumer test fails=True
 proposed entries: 3 leaf 0xc2 entries; draft-order model settles 21 checked flag sets before execution, 0 disagree with the file
   count-first (count, scan, size)    entries whose result changes: 3
     entry 0 'c2/success_d2: 0xd2 is OP_SUCCESS210 and precedes the limit of 1000 in': draft order 'valid', this order 'Stack size limit exceeded', consumer test fails=True
     entry 1 'c2/bad_push: a push that fails to decode precedes the limit of 1000 in': draft order 'Opcode missing or not understood', this order 'Stack size limit exceeded', consumer test fails=True
     entry 2 'c2/success_then_bad_push: OP_SUCCESS210 precedes a bad push and the li': draft order 'valid', this order 'Stack size limit exceeded', consumer test fails=True
   size-first (size, scan, count)     entries whose result changes: 0
   limits-first (count, size, scan)   entries whose result changes: 3
     entry 0 'c2/success_d2: 0xd2 is OP_SUCCESS210 and precedes the limit of 1000 in': draft order 'valid', this order 'Stack size limit exceeded', consumer test fails=True
     entry 1 'c2/bad_push: a push that fails to decode precedes the limit of 1000 in': draft order 'Opcode missing or not understood', this order 'Stack size limit exceeded', consumer test fails=True
     entry 2 'c2/success_then_bad_push: OP_SUCCESS210 precedes a bad push and the li': draft order 'valid', this order 'Stack size limit exceeded', consumer test fails=True
```
