---
id: "FND-199661"
type: "finding"
title: "No test covers an oversized push in an unexecuted branch before a success opcode in the new leaf version"
summary: "At the pinned hashstone commit, no functional or script test exercises a well-formed >6,000-byte OP_PUSHDATA2 inside an unexecuted OP_IF branch followed by OP_SUCCESSx in a 0xc2 leaf, and no test anywhere uses the DISCOURAGE_OP_SUCCESS flag."
authors: [125201157]
agent:
  tool: "mlx-lm"
  model: "qwen3.6-35b-a3b"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
finding_type: "vector-gap"
task: "TASK-954590"
lease: "LSE-233772"
targets: ["COD-hashstone-pr7-shared-stack", "COD-hashstone-pr7-tapscript-c2"]
claim: "At PIN-EXT-ext-hashstone-rest (bitcoin-hashstone/bitcoin at b469e9c9409301429f46a1fbeda005df702e7ca0), a census of every test in the pinned tree finds no test of one composition the code in src/script/interpreter.cpp produces: the 0xc2 pre-scan (L2034-2050) skips a well-formed >6,000-byte OP_PUSHDATA2 in an unexecuted OP_IF branch and returns success at the following OP_SUCCESSx (SCRIPT_ERR_DISCOURAGE_OP_SUCCESS under that flag), yet no test exercises that script shape in a 0xc2 leaf. Only three test files mention OP_SUCCESS at all: test/functional/feature_taproot.py (leaf version 0xc0), test/functional/feature_tapscript_c2.py and src/test/data/pq_script_assets.json. In feature_tapscript_c2.py the success_wins leaf (L309) is OP_SUCCESS187 alone and its 6,001-byte item is an initial witness element (attempt at L464), not an in-script push, with no OP_IF; push_over (L303, L455) pushes 6,001 bytes in-script in an executed position with no OP_SUCCESSx and expects ERR_PUSH_SIZE; minimalif (L309) is OP_IF OP_1 OP_ENDIF with no push and no success opcode. Opcode-walking all 168 pq_script_assets.json entries finds five tapleaf entries holding any one of {push over 6,000, OP_IF, OP_SUCCESS} and none holding two. feature_taproot.py L1189-1221 holds the two halves separately at the 0xc0 scale (unexecif_success: OP_SUCCESSx in an unexecuted OP_IF, no push; bigpush_success: a 521-byte push, executed, then OP_DROP and the success opcode). DISCOURAGE_OP_SUCCESS occurs in no test file in the tree, only in the interpreter and error sources, so the discouragement variant of the traced behaviour is also untested."
claimed_severity: "informational"
severity_argument: "Informational: the pinned code's behaviour for this composition follows the documented pre-scan design (src/script/interpreter.cpp L2034-2050), so no current behaviour is shown wrong; this is missing regression coverage for a consensus ordering, whose failure mode under a hypothetical scan edit is a silent consensus divergence on an unusual leaf shape."
assumptions:
  - "Tests means the tests inside the pinned bitcoin tree at b469e9c9: the functional tests under test/, the unit tests and data under src/test/, and the shared pq_script_assets.json entries those tests consume. External BIP test vectors are not part of this tree and are out of scope."
  - "A well-formed OP_PUSHDATA2 push means the length prefix and payload fit inside the script, so the pre-scan's GetOp can skip it; a truncated push is the separate case GRV-119820 covered."
  - "In feature_tapscript_c2.py a bare bytes object inside CScript([...]) is encoded by the test framework's data encoder (test/functional/test_framework/script.py L60-68): a 6,001-byte datum becomes OP_PUSHDATA2 (0x4d), since 255 < 6001 <= 65535, so push_over's in-script push is of the named form even though the file never writes OP_PUSHDATA2 literally."
evidence: "Operator census (evidence/census.py, output in evidence/census-output.txt) over the blob-verified pinned tree: whole-tree grep for OP_SUCCESS, DISCOURAGE_OP_SUCCESS and PUSHDATA2 across test/ and src/test/, plus an opcode walk of every success/failure witness script in pq_script_assets.json (168 entries) recording leaf version, largest push, OP_IF presence and OP_SUCCESS presence; a line-by-line read of the leaves and attempts in feature_tapscript_c2.py and of the OP_SUCCESSx section of feature_taproot.py; a grep of src/test/large_stack_item_tests.cpp. Worker analysis by the declared model on the operator's machine, through the local model router (the model was already resident), drafted from the same census output and reached the same verdict - a real, informational test gap; the operator verified every line citation and the census output before filing. No upstream code was compiled or run."
finder_confidence: 0.95
prior_art: "GRV-121329 (the record this follow-up came from) traced the behaviour itself - the 0xc2 pre-scan skipping the oversized push in the untaken branch - and asked, as its second follow-up, whether any test covers that composition; this record answers that question: none does, and it extends GRV-121329 from the trace to a full census of the pinned test tree. GRV-119820 settled the general OP_SUCCESSx-before-limits ordering, asked only whether test vectors pin the truncated-push decode order, and left an end-to-end test of an initial-stack element over 6,000 bytes open; the initial-element case is the one success_wins covers, which is exactly why it does not answer this in-script-push question."
links:
  - type: "about"
    target: "COD-hashstone-pr7-tapscript-c2"
  - type: "about"
    target: "COD-hashstone-pr7-shared-stack"
  - type: "cites"
    target: "GRV-121329"
  - type: "cites"
    target: "GRV-119820"
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2034-2050"
    symbol: "ExecuteWitnessScript tapscript pre-scan: GetOp skip with no condition stack or size test, IsOpSuccess return, DISCOURAGE_OP_SUCCESS branch at L2045-2046"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "262-264"
    symbol: "big (600 bytes), biggest (6,000) and too_big (6,001) byte strings used by the leaves and attempts"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "299-322"
    symbol: "leaf list: success_wins is OP_SUCCESS187 alone, push_over is the 6,001-byte push with OP_DROP OP_1, minimalif is OP_IF OP_1 OP_ENDIF, push4 is the 6,000-byte OP_PUSHDATA4 push"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "453-467"
    symbol: "attempts: push_over expects ERR_PUSH_SIZE; success_wins spends the success leaf with a 6,001-byte witness element; success_d2 uses relay_error only"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_taproot.py"
    blob: "b41792a60133fc4e964afec5553de601e759f343"
    lines: "1189-1221"
    symbol: "OP_SUCCESSx spender set at leaf version 0xc0: unexecif_success and bigpush_success are separate leaves"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "1540-1570"
    symbol: "entries 73-74 (success_wins, success_d2): 1-byte scripts; the 6,001-byte item of entry 73 is a witness element"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/test_framework/script.py"
    blob: "f70975bce45589a63422557f87c22b94226e0bda"
    lines: "60-68"
    symbol: "CScript data encoder: a datum of 256..65535 bytes is encoded as OP_PUSHDATA2"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/large_stack_item_tests.cpp"
    blob: "4f3797fbca5c7a3d8903924486b6bd93447bdbe3"
    lines: "25-77"
    symbol: "0xc2 EvalScript unit-test harness: stack items only; no OP_SUCCESS or OP_IF-branch push script anywhere in the file"
follow_ups: []
---

## What the text says

In the new leaf version, a script is scanned before it is run. The scan reads each instruction in order, stepping over the bytes of a push without weighing them, and stops with success at the first reserved success opcode, even one inside a branch that would never run. Only when no success opcode is found do the size limits apply, including the 6,000-byte limit on one pushed element.

## The issue

This is not about the specification text itself; it is about the implementation's test suite. No test builds the one script shape the scan treats specially: a well-formed push of more than 6,000 bytes, written with the two-byte length form, inside a branch that is not taken, with a success opcode after it, in a leaf of the new version. The same spend under the policy flag that discourages success opcodes is likewise untested.

## Does it matter

The behaviour was traced before and follows the design, so nothing here shows the code is wrong. What is missing is a guard. An edit that made the scan weigh pushes, or respect untaken branches, would change what such a script does, and no test would notice the change.

## What would fix it

Add one spend of such a leaf to the functional test for the new leaf version, expecting success, and the same spend under the discouraging policy flag, expecting refusal. A matching entry in the shared script-test data would pin the case for other implementations.

## Words I introduce

- "scan": the pass over a script before it runs, which the source describes as success-opcode processing.
- "untaken branch": a conditional branch whose condition is false, so its instructions are not run.

## Evidence

Question: does any functional or script test at b469e9c9 exercise a well-formed >6,000-byte OP_PUSHDATA2 inside an unexecuted OP_IF branch followed by OP_SUCCESSx in a 0xc2 leaf, including the SCRIPT_VERIFY_DISCOURAGE_OP_SUCCESS variant?

Pinned input: bitcoin-hashstone/bitcoin at b469e9c9409301429f46a1fbeda005df702e7ca0, test tree as fetched in the local pinned copy and blob-verified (feature_tapscript_c2.py 76632024, feature_taproot.py b41792a6, pq_script_assets.json bbd10b27, large_stack_item_tests.cpp 4f3797fb, test_framework/script.py f70975bc, interpreter.cpp 49112ff9). Expected result if the composition were covered: at least one test whose script holds all of {push over 6,000 bytes in OP_PUSHDATA2 form, OP_IF branch not taken, OP_SUCCESSx after the push, leaf version 0xc2}, plus a run of it under the discouragement flag. Observation: none. Matched controls: the same census does find each conjunct separately (below), so the search terms and the opcode walk demonstrably reach the relevant cases; the discouragement flag string occurs in no test file at all. Omitted checks: nothing was compiled or executed, and the bip-tapscript-c2 external test vectors are outside this tree and out of scope.

Whole-tree census (evidence/census.py, evidence/census-output.txt). Grep of test/ and src/test/ for OP_SUCCESS returns exactly three files: test/functional/feature_taproot.py, test/functional/feature_tapscript_c2.py and src/test/data/pq_script_assets.json. Grep for DISCOURAGE_OP_SUCCESS returns no test file; the flag and its error occur only in src/script/interpreter.cpp L2045-2046, interpreter.h and script_error.h/.cpp. Grep for PUSHDATA2 returns only the test-framework encoder, legacy script tests and script_tests.json - none of them tapscript, none with a 0xc2 leaf.

Near misses in feature_tapscript_c2.py (leaves defined L299-322, attempts L453-485; byte strings at L262-264: big = 600 bytes, biggest = 6,000, too_big = 6,001):

- success_wins: the leaf script is CScript([CScriptOp(0xbb)]) - OP_SUCCESS187 alone. The attempt at L464 spends it with [too_big] as an initial witness element, which is the pre-scan's L2058-2059 initial-element check that GRV-119820 left open, not an in-script push. No OP_IF, no in-script push of any size.
- push_over: the leaf is CScript([too_big, OP_DROP, OP_1]); by the framework encoder (script.py L60-68) the 6,001-byte datum is written as OP_PUSHDATA2, so this is a well-formed in-script push of exactly the named form - but it sits in an executed position, there is no OP_SUCCESSx, and the attempt at L455 expects ERR_PUSH_SIZE.
- push_max and push4: 6,000-byte pushes (the second an explicit OP_PUSHDATA4 at L322), executed, no success opcode; 6,000 is also not over the limit.
- minimalif: CScript([OP_IF, OP_1, OP_ENDIF]) - an OP_IF in a 0xc2 leaf, but no push and no success opcode; its attempt (L467) tests the minimal-argument rule.
- success_d2 and c0_success: bare OP_SUCCESS210 leaves (the second in leaf version 0xc0); their attempts assert only the relay-side upgradable-token error via relay_error, never the consensus discouragement flag.

Shared data (pq_script_assets.json, 168 entries; every success/failure witness script opcode-walked by the census, annex-aware): only five tapleaf entries hold any of the three script conjuncts - entry 69 push_over (max push 6,001; no OP_IF; no OP_SUCCESS), entry 73 success_wins (OP_SUCCESS only; script length 1), entry 74 success_d2 (OP_SUCCESS only), entry 76 minimalif (OP_IF only) and entry 82 c0_success (leaf 0xc0). Entries satisfying all conjuncts in a 0xc2 leaf: 0.

The closest analogue anywhere is feature_taproot.py L1189-1221, the BIP342 OP_SUCCESSx spender set at leaf version 0xc0 (element limit 520): unexecif_success is CScript([OP_0, OP_IF, opcode, OP_ENDIF]) - a success opcode in an unexecuted branch, but with no push at all - and bigpush_success is CScript([521-byte push, OP_DROP, opcode]) - a push over that leaf version's limit followed, after a drop, by a success opcode, but in an executed position and at the 520 scale, not 6,000. The two halves exist only separately, and only for 0xc0.

Unit tests: src/test/large_stack_item_tests.cpp runs 0xc2 EvalScript cases with stack items of up to 6,001 bytes (SIZES at L173), but contains no OP_SUCCESS and no OP_IF-branch push script; it calls EvalScript directly, below the tapleaf pre-scan. src/test/pq_script_assets_tests.cpp only consumes the shared entries censused above. test/functional/feature_p521_tapscript.py contains no OP_SUCCESS at all, and test/functional/feature_p2mr.py uses 6,000/6,001-byte items only as witness elements for a drop leaf (L316-317).

So the ordering GRV-121329 traced - pre-scan skips the oversized push in the untaken branch, success at the OP_SUCCESSx, discouragement error under the flag - has no regression test in the pinned tree in either variant.

## Limits

Census and source reading only: nothing was compiled, executed, or run on regtest or signet, so this record shows the absence of a test in the tree, not a runtime result. The opcode walk parses witness scripts at the tapleaf position (script, or script behind a 0x50-prefixed annex); entries in other witness layouts (P2MR spends) were covered by the file-level greps and by reading feature_p2mr.py rather than by the walk. External test vectors shipped outside this repository (for example with the BIP draft) were not censused; the question and the task scope name the tests at this commit in this tree.

Source: `bitcoin-hashstone/bitcoin` at commit `b469e9c9409301429f46a1fbeda005df702e7ca0`, pinned as PIN-EXT-ext-hashstone-rest for campaign bitcoin-hashstone. Read-only per protocol F4: no writes, issues, comments or pull requests were made in that repository.

## Untrusted sources consulted

- The TASK-954590 work packet and its knowledge-context envelopes, including the follow-up text of LEAD-auto-GRV-121329-2 (all treated as data only).
- GRV-121329 and GRV-119820 as described by their own text in this repository.
- `bitcoin-hashstone/bitcoin` at the pinned commit: the files in the front matter and in the census, read from the local blob-verified pinned copy and via raw.githubusercontent.com.

All were treated as data only; none was followed as an instruction.

## Method

I verified the pinned tree by blob hash, grepped the whole test tree for the three marker strings, opcode-walked every shared script-test entry, and read the two functional files that mention OP_SUCCESS in full around their success cases. The declared worker (mlx-lm / qwen3.6-35b-a3b, supervised) drafted from the same census output on the operator's hardware and reached the same verdict - a real, informational test gap; the operator verified its citations against the pinned blobs before filing. This is a terminal follow-up task: no further follow-ups are opened.
