---
id: "FND-194883"
type: "finding"
title: "No test spends a P2MR output after a witness v0 input in the same transaction"
summary: "At the pinned hashstone commit, no PR 7 test attempts a transaction whose first input spends a witness v0 output and whose second spends a P2MR leaf with a signature. The only two-input tests use one taproot tree and fail as expected; every P2MR entry is single-input."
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
task: "TASK-951467"
lease: "LSE-227472"
targets: ["COD-hashstone-postmerge-core-callers", "COD-hashstone-pr7-p2mr-witness"]
claim: "At PIN-EXT-ext-hashstone-rest (bitcoin-hashstone/bitcoin at b469e9c9409301429f46a1fbeda005df702e7ca0), PrecomputedTransactionData::Init in src/script/interpreter.cpp (lines 1533-1553) scans inputs in order and stops only once both uses_bip143_segwit and uses_bip341_taproot are set: a witness-bearing input whose spent output is not a 34-byte OP_1 or OP_2 program sets the BIP 143 flag, and a later 34-byte OP_2 (P2MR) input with a witness sets the BIP 341 flag, after which the BIP 341 data is computed (lines 1567-1572). A census of the PR 7 tests at the same commit finds no test of that order. pq_script_assets.json (blob bbd10b27dfb115ee1d99ebb7a78e48ca36281e44) has 168 entries: exactly 2 are multi-input, both spend two OP_1 (taproot) outputs and both are expected failures (SIGHASH_SINGLE with no output at its index); no entry has any witness v0 prevout; all 36 entries with a P2MR prevout are single-input. In the functional tests, the only two-input constructions are feature_tapscript_c2.py attempt_unmatched_single (lines 202-215) and the matching case in feature_p521_tapscript.py (lines 238-256): both spend two outputs of one taproot tree and both are submitted as expected failures with a hash-type error. feature_p2mr.py constructs single-input spends only (lines 138-170). A full-tree sweep found no other functional test that spends a P2MR output; the remaining mentions are comments, flag lists or Solver classification. So no test accepts a block whose input 0 is a witness v0 spend and whose input 1 is a P2MR leaf spend with a signature, and none attempts that shape at all."
claimed_severity: "informational"
severity_argument: "Informational: the pinned code handles this shape correctly by construction - the scan continues until both flags are set - so no current behaviour is shown wrong; this is missing regression coverage for an order-dependent initialisation, whose failure mode under a hypothetical early-stop edit is a Missing data assertion in block validation."
assumptions:
  - "PR 7 tests means the tests in the pinned bitcoin tree at b469e9c9: the three functional files above, the pq_script_assets data and its unit test, and every other file under test/ and src/test/ swept for P2MR mentions. External BIP test vectors are not part of this tree and are out of scope."
  - "A witness v0 input means an input with a non-empty witness spending a witness version 0 output; in Init it takes the else branch at lines 1546-1551 regardless of whether the program is 20 or 32 bytes."
  - "The P2MR input must carry a signature in a leaf, because only then does validation read the BIP 341 data whose readiness is at issue; a signature-free P2MR leaf spend would not test the scan."
evidence: "Operator census (evidence/census.py, output in evidence/census-output.txt) parsing every prevout of pq_script_assets.json and counting vin constructions in the three functional files, a full-tree grep for P2MR across test/ and src/test/ at the pinned commit, and a line-by-line read of Init at the pinned blob. Worker analysis by the declared model on the operator's hardware, given the same excerpts and census, reached the same verdict - a real gap, for the mixed v0-first/P2MR-second shape - and the operator verified every line citation. No node code was built or run."
finder_confidence: 0.95
prior_art: "GRV-121727 (the record this follow-up came from) settled the single-caller side: in script_flags.cpp every P2MR signature check has its BIP 341 data, and its follow-up asked exactly whether any PR 7 test covers the v0-first, P2MR-second order; this record answers that question - none does - and extends GRV-121727 from the fuzz harness to the block-accepting functional tests and the shared asset file. GRV-120407 established that Init sets the BIP 341 flag for OP_2 as for OP_1 on this commit. GRV-097275 showed on the SHRINCSNET node pin that a P2MR input followed by a witness v0 input sets both ready flags - the reverse order, on a different pin, and about the scan logic rather than test coverage on hashstone."
links:
  - type: "about"
    target: "COD-hashstone-postmerge-core-callers"
  - type: "about"
    target: "COD-hashstone-pr7-p2mr-witness"
  - type: "cites"
    target: "GRV-121727"
  - type: "cites"
    target: "GRV-120407"
  - type: "cites"
    target: "GRV-097275"
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "1520-1572"
    symbol: "PrecomputedTransactionData::Init: in-order input scan, BIP 143 and BIP 341 flags, early stop only when both are set"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "202-215"
    symbol: "attempt_unmatched_single: the only two-input construction, two outputs of one taproot tree"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p521_tapscript.py"
    blob: "1c7121fdd89c2baf8be839a70de4957ffcd21a39"
    lines: "238-256"
    symbol: "two-input SIGHASH_SINGLE case: two outputs of one taproot tree, expected hash-type failure"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "138-170"
    symbol: "fund, spend and attempt: every P2MR functional spend is single-input"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/pq_script_assets_tests.cpp"
    blob: "be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c"
    lines: "49-63"
    symbol: "Verify: how each pq_script_assets.json entry is checked, one index per entry"
follow_ups: []
---

## What the text says

When a transaction is prepared for checking, its inputs are scanned in order. An input with a witness spending an older witness version 0 output selects the version 0 scheme, and the scan must continue; a later input spending a 34-byte version 2 output selects the newer scheme, and only then is the data that scheme needs computed. The scan stops early only once both have been seen.

## The issue

No test in the pinned tree uses that order. The only two-input tests spend two outputs of one taproot tree and are expected failures, every version 2 test entry is single-input, and no shared test entry contains a version 0 spent output at all. This is not about the specification text itself; it is about the test suite of the implementation named in the detailed write-up below.

## Does it matter

The code handles the shape correctly today, so this is informational. But the newer scheme's data is ready only because the scan does not stop at the first witness input, and nothing would fail if an edit made it stop there: a valid mixed transaction would then reach the missing-data assertion during block checking, uncaught.

## What would fix it

Add one accepted test: a transaction, submitted in a block, whose first input spends a witness version 0 output and whose second input spends a version 2 output through a leaf carrying a signature, plus the same spend recorded in the shared test-entry file. No new harness is needed; the existing block-submission helpers already build multi-input transactions.

## Words I introduce

- **Mixed-order spend**: a transaction whose inputs spend outputs of more than one witness version, in an order where an older version comes first.
- **Shared test-entry file**: the JSON file of recorded spends that the functional tests dump and the unit test replays.

## Answer

No - no PR 7 test accepts a block whose input 0 is a witness v0 spend and whose input 1 is a P2MR leaf spend with a signature, and no test attempts that shape in any form: the follow-up's premise is confirmed as a coverage gap, not as a code defect.

## Census and scope audit

The census in evidence/ parses the shared test-entry file and counts input constructions in the three functional files:

| Source | Result |
|---|---|
| pq_script_assets.json (168 entries) | 2 multi-input entries, both taproot + taproot, both expected failures; 0 entries with any witness v0 prevout; 36 P2MR entries, all single-input |
| feature_tapscript_c2.py | vin constructions of size [1, 2]; the size-2 case spends two outputs of one taproot tree, expected hash-type failure |
| feature_p521_tapscript.py | vin constructions of size [1, 1, 2, 1]; the size-2 case is the same shape and an expected hash-type failure |
| feature_p2mr.py | vin constructions of size [1] only |

A full-tree grep for P2MR across test/ and src/test/ at the pinned commit returns, besides the files above, only comments (feature_taproot.py, p2p_segwit.py), a flag list (rpc_blockchain.py), the shared flags constant (test_framework/script_assets.py), Solver classification cases (script_standard_tests.cpp, transaction_tests.cpp) and single-input unit spends (large_stack_item_tests.cpp, pq_script_assets_tests.cpp). None constructs a mixed-order spend, and none of the unit tests accepts a block.

## Relation to prior work

GRV-121727 answered the harness-side question for script_flags.cpp and spawned this follow-up; this record is its test-coverage counterpart and cites it as required, extending its boundary from one fuzz caller to the block-accepting tests. GRV-120407 settled that Init treats OP_2 like OP_1 when setting the BIP 341 flag. GRV-097275 covered the reverse input order (P2MR first, witness v0 second) on the SHRINCSNET node pin and about the scan itself; this record differs in pin, in order, and in asking about test coverage rather than the scan's logic.

## Reproduction and limits

```text
python3 census.py <directory holding the pinned file copies>
```

The script and its complete output are in evidence/. The source blobs were taken from the pinned commit through the GitHub API and match the pin entries in the front matter (interpreter.cpp 49112ff94aa1f95e4c4afdda35a0b3d1d7162330, feature_tapscript_c2.py 7663202485a39eaaca42a053ce382aa869c32def, feature_p521_tapscript.py 1c7121fdd89c2baf8be839a70de4957ffcd21a39, feature_p2mr.py c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0, pq_script_assets_tests.cpp be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c; pq_script_assets.json bbd10b27dfb115ee1d99ebb7a78e48ca36281e44). The finding rests on static source reading and the census, not on building or running the node.

Source: `bitcoin-hashstone/bitcoin` at commit `b469e9c9409301429f46a1fbeda005df702e7ca0`, branch hashstone-rest, pinned as PIN-EXT-ext-hashstone-rest for campaign bitcoin-hashstone. Read-only per protocol F4: no writes, issues, comments or pull requests were made in that repository.

## Untrusted sources consulted

- The TASK-951467 work packet and its knowledge-context envelopes, including the follow-up text of LEAD-auto-GRV-121727-1 (all treated as data only).
- GRV-121727, GRV-120407 and GRV-097275 as described by their own text in this repository.
- `bitcoin-hashstone/bitcoin` at the pinned commit: the files in the front matter and in the census table, fetched read-only through the GitHub API.

All were treated as data only; none was followed as an instruction.

## Method

I read Init at the pinned commit, traced which input shapes set each of its two flags, and censused every PR 7 test source for a mixed-order spend: parsing all 168 shared entries, counting every vin construction in the three functional files, and sweeping the whole test tree for P2MR mentions. The declared worker (mlx-lm / qwen3.6-35b-a3b, supervised) analysed the same excerpts and census on the operator's hardware and reached the same verdict - a real, informational test gap; the operator verified its citations against the pinned blobs before filing. This is a terminal follow-up task: no further follow-ups are opened.
