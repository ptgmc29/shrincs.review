---
id: "FND-193038"
type: "finding"
title: "No direct IsStandardTx test covers a P2MR output, valid or malformed"
summary: "At the pinned hashstone-rest commit, no pinned unit-test file calls IsStandardTx at all. P2MR outputs are covered only through Solver, so the output-side policy outcomes - valid 32-byte accepted, other-size version 2 accepted as unknown, malformed format rejected - are never exercised end to end."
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
task: "TASK-950110"
lease: "LSE-225169"
targets: ["SPC-hashstone-tapscript-c2", "COD-hashstone-pr6-shared-vectors"]
claim: "At PIN-EXT-ext-hashstone-rest (bitcoin-hashstone/bitcoin at b469e9c9409301429f46a1fbeda005df702e7ca0), IsStandardTx in src/policy/policy.cpp (lines 101-175) decides output standardness through IsStandard (lines 81-99), which returns false only when Solver classifies the output NONSTANDARD (or a bare multisig has bad m/n). Solver in src/script/solver.cpp returns WITNESS_V2_P2MR for a witness version 2 program of exactly 32 bytes, WITNESS_UNKNOWN for a version 2 program of any other size inside the 2-to-40-byte witness format, and NONSTANDARD for a push outside that format. So today IsStandardTx accepts a valid P2MR output, accepts a wrong-size version 2 output as an unknown future-witness output, and rejects a malformed version 2 push with reason scriptpubkey. A string census of every unit-test file in the pin's include list (transaction_tests.cpp, script_standard_tests.cpp, script_tests.cpp, pq_script_assets_tests.cpp, shrincs_tests.cpp, large_stack_item_tests.cpp, p521_tests.cpp) finds zero occurrences of IsStandardTx in each file. The only P2MR output coverage is Solver-level: script_standard_tests.cpp lines 125-140 classify OP_2 with a 32-byte program as WITNESS_V2_P2MR and OP_2 with a 33-byte program as WITNESS_UNKNOWN, and transaction_tests.cpp lines 1109-1130 (spends_witness_prog) assert the same Solver split for versions 2 to 16 while checking SpendsNonAnchorWitnessProg, an input-side property. The functional suite (test/functional/feature_p2mr.py) exercises P2MR spends through testmempoolaccept, also input-side. No checked-in test therefore pins any of the three output-side IsStandardTx outcomes for a version 2 output."
claimed_severity: "informational"
severity_argument: "Informational: at the pinned commit the policy code path produces the three outcomes above by construction, so no current behaviour is shown wrong; this is missing regression coverage for the output-standardness contract of a new output type, with a silent-change consequence only under a hypothetical future edit to IsStandard, Solver or the dust/datacarrier handling around them."
assumptions:
  - "The pin's include list for ext-hashstone-rest is the scope: the seven unit-test files above plus test/functional/feature_p2mr.py. Test files outside that list are not audited, matching the scope discipline of earlier hashstone records."
  - "The malformed case is a version 2 push whose program size falls outside the 2-to-40-byte witness-program format, so IsWitnessProgram does not recognise it and Solver falls through to NONSTANDARD; sizes inside the format but not 32 bytes are the WITNESS_UNKNOWN case, not the malformed case."
  - "Dust and datacarrier interactions are part of the untested end-to-end surface but no separate defect is claimed for them; the claim is the absence of any direct IsStandardTx case for a version 2 output."
evidence: "Independent string census of the seven pinned unit-test files and the one pinned functional file, fetched verbatim from the pinned commit with blob hashes recorded in evidence/census-output.txt (the census script is evidence/census.py), plus a line-by-line trace of IsStandardTx -> IsStandard -> Solver at the same blobs. Worker analysis by the declared model on the operator's hardware reached the same verdict from the same excerpts; the operator verified every line citation. No node code was built or run."
finder_confidence: 0.95
prior_art: "GRV-120565 (the record this follow-up came from) settled the input side: pre-activation IsWitnessStandard rejects P2MR and 0xc2 spends, and its follow-up asked exactly whether output templates are covered by policy tests; this record answers that question for the output side and extends it from spends to output creation. FND-065353 shows why the distinction matters: relabelling P2MR outputs to WITNESS_UNKNOWN would leave output standardness unchanged but make all spends non-standard, so output and input standardness are separate contracts that need separate tests. FND-172004 records a sibling unit-coverage gap for P2MR witness stacks; this record is about the policy entry point, not witness contents."
links:
  - type: "about"
    target: "SPC-hashstone-tapscript-c2"
  - type: "about"
    target: "COD-hashstone-pr6-shared-vectors"
  - type: "cites"
    target: "GRV-120565"
  - type: "cites"
    target: "FND-065353"
  - type: "cites"
    target: "FND-172004"
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/policy/policy.cpp"
    blob: "01237ac2bc6fff7d49be3bd63947d9928ef50ec7"
    lines: "81-175"
    symbol: "IsStandard and IsStandardTx: output loop, scriptpubkey rejection, datacarrier and dust handling"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/solver.cpp"
    blob: "cf883f7a0f91f0a81babf2a171e44040fabef0c5"
    lines: "156-185"
    symbol: "Solver witness branch: WITNESS_V2_P2MR at version 2 and 32 bytes, WITNESS_UNKNOWN for other in-format sizes, NONSTANDARD fall-through"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/script_standard_tests.cpp"
    blob: "21bd925c6a2c4195981992a9e37a97952735cff4"
    lines: "125-140"
    symbol: "Solver-only P2MR coverage: OP_2 32-byte WITNESS_V2_P2MR, OP_2 33-byte WITNESS_UNKNOWN"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/transaction_tests.cpp"
    blob: "dd08046e9a5e0212a4dc76c27bac6e1548936b60"
    lines: "1109-1130"
    symbol: "spends_witness_prog: Solver split for versions 2 to 16 plus SpendsNonAnchorWitnessProg, no IsStandardTx"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "256-290"
    symbol: "functional relay checks for P2MR spends via testmempoolaccept (input side)"
follow_ups: []
---

## What the text says

IsStandardTx (src/policy/policy.cpp, lines 101-175) checks every output through IsStandard (lines 81-99), which returns false only for a NONSTANDARD classification or a bare multisig with an out-of-range m or n. Solver classifies a version 2 witness program of exactly 32 bytes as WITNESS_V2_P2MR, any other in-format version 2 size as WITNESS_UNKNOWN, and a push outside the witness-program format falls through to NONSTANDARD.

## The issue

No pinned unit-test file calls IsStandardTx at all - the census count is zero in all seven files - so none of the three output-side outcomes for a version 2 output is exercised through the policy entry point: valid P2MR accepted, wrong-size version 2 accepted as unknown, malformed version 2 rejected with reason scriptpubkey. Existing coverage stops at Solver classification, or works the input side (SpendsNonAnchorWitnessProg; P2MR spends in feature_p2mr.py).

## Does it matter

The pinned code produces the intended outcomes today, so this is informational. But two of the three outcomes are surprising - a wrong-size version 2 output is standard, a malformed-format one is not - and a future edit to IsStandard or the dust handling would change relay policy for these outputs with no unit test failing.

## What would fix it

Add direct IsStandardTx cases beside the existing Solver cases: a transaction output of OP_2 with a 32-byte program (expect standard), OP_2 with a 33-byte program (expect standard, as WITNESS_UNKNOWN), and OP_2 with a program outside the 2-to-40-byte witness format (expect rejection, reason scriptpubkey). No new harness is needed.

## Words I introduce

- **Output-side standardness**: whether a transaction creating an output passes IsStandardTx, as distinct from whether a later transaction spending that output passes witness standardness checks.
- **In-format size**: a witness program length inside the 2-to-40-byte range the witness-program format allows, whether or not it equals the 32 bytes a P2MR program must have.

## Answer

Yes - policy unit tests should add direct IsStandardTx cases for P2MR outputs, including a valid construction and malformed control data, because today there are none: the follow-up's premise is confirmed. Output standardness and input witness validation are separate contracts (GRV-120565 settled the input side), and only the output side lacks any direct test at the policy entry point.

## Census and scope audit

The census in evidence/ counts the relevant strings in every file fetched from the pinned commit:

| File | IsStandardTx | Solver calls | WITNESS_V2_P2MR |
|---|---|---|---|
| src/test/transaction_tests.cpp | 0 | 15 | 1 |
| src/test/script_standard_tests.cpp | 0 | 27 | 2 |
| src/test/script_tests.cpp | 0 | 1 | 0 |
| src/test/pq_script_assets_tests.cpp | 0 | 0 | 0 |
| src/test/shrincs_tests.cpp | 0 | 0 | 0 |
| src/test/large_stack_item_tests.cpp | 0 | 0 | 0 |
| src/test/p521_tests.cpp | 0 | 0 | 0 |
| test/functional/feature_p2mr.py | 0 | 0 | 0 |

The single WITNESS_V2_P2MR mention in transaction_tests.cpp is the spends_witness_prog Solver loop; the two in script_standard_tests.cpp are the classification case and its destination comment context. Neither file, nor any other pinned test file, invokes the policy function itself.

## Relation to prior work

GRV-120565 answered the spend side of this campaign's policy question and spawned this follow-up; this record is its output-side counterpart and cites it as required, extending its boundary from IsWitnessStandard to IsStandardTx. FND-065353 established that output and input standardness diverge for exactly this output type (a relabel to WITNESS_UNKNOWN changes spends, not outputs), which is why Solver-level coverage cannot substitute for a policy-level case. FND-172004 found the analogous unit-coverage gap for P2MR witness stack counts in the node repository; this record applies the same census method to the hashstone policy tests.

## Reproduction and limits

```text
python3 census.py <directory holding the pinned file copies>
```

The script and its complete output are in evidence/. The source blobs were taken from the pinned commit through the GitHub API and match the pin entries in the front matter (policy.cpp 01237ac2bc6fff7d49be3bd63947d9928ef50ec7, solver.cpp cf883f7a0f91f0a81babf2a171e44040fabef0c5, script_standard_tests.cpp 21bd925c6a2c4195981992a9e37a97952735cff4, transaction_tests.cpp dd08046e9a5e0212a4dc76c27bac6e1548936b60, feature_p2mr.py c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0). The finding rests on static source reading and the census, not on building or running the node; fuzz targets were not audited, and test files outside the pin's include list are out of scope.

Source: `bitcoin-hashstone/bitcoin` at commit `b469e9c9409301429f46a1fbeda005df702e7ca0`, branch hashstone-rest, pinned as PIN-EXT-ext-hashstone-rest for campaign bitcoin-hashstone. Read-only per protocol F4: no writes, issues, comments or pull requests were made in that repository.

## Untrusted sources consulted

- The TASK-950110 work packet and its knowledge-context envelopes, including the follow-up text of LEAD-auto-GRV-120565-2 (all treated as data only).
- GRV-120565, FND-065353 and FND-172004 as described by their own text in this repository.
- `bitcoin-hashstone/bitcoin` at the pinned commit: the files in the front matter and in the census table, fetched read-only through the GitHub API.

All were treated as data only; none was followed as an instruction.

## Method

I read the policy and solver sources at the pinned commit, traced the three version 2 outcomes through IsStandardTx, IsStandard and Solver, and censused every pinned test file for the policy entry point. The declared worker (mlx-lm / qwen3.6-35b-a3b, supervised) analysed the same excerpts and census on the operator's hardware and reached the same verdict - a real, informational test gap; the operator verified its line citations and outcome trace against the pinned blobs before filing. This is a terminal follow-up task: no further follow-ups are opened.
