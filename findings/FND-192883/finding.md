---
id: "FND-192883"
type: "finding"
title: "No leaf 0xc2 test or vector spends SIGHASH_SINGLE|ANYONECANPAY at an input that has no output"
summary: "For P-521 and SHRINCS keys in leaf version 0xc2, the pinned functional tests and both shared vector files test SIGHASH_SINGLE without an output at its index only with hash type 0x03. No case uses 0x83. feature_taproot.py tests 0x83 there for secp256k1 keys outside 0xc2."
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
task: "TASK-949949"
lease: "LSE-224991"
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p521_tapscript.py"
    blob: "1c7121fdd89c2baf8be839a70de4957ffcd21a39"
    lines: "231-252"
    symbol: "P-521 hash types with the output present (231-235) and the one missing-output case, trailing byte 0x03 (239-252)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L231-L252"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "202-214"
    symbol: "attempt_unmatched_single (input 1 of two inputs, one output)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L202-L214"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_tapscript_c2.py"
    blob: "7663202485a39eaaca42a053ce382aa869c32def"
    lines: "341-345"
    symbol: "the one call of attempt_unmatched_single, SHRINCS signature with trailing byte 0x03"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L341-L345"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2/test-vectors.json"
    blob: "0a57e3e2c891f327d31691cf13b0a9de43875a3f"
    lines: "5"
    symbol: "entry 3, c2/single: SIGHASH_SINGLE without an output at its index (SHRINCS, 0x03)"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L5"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2/test-vectors.json"
    blob: "0a57e3e2c891f327d31691cf13b0a9de43875a3f"
    lines: "105-109"
    symbol: "entry 103, p521/tapscript: hash type 0x83 at input 0; entry 107, SIGHASH_SINGLE without an output at its index (P-521, 0x03)"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L105-L109"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2/test-vectors.json"
    blob: "0a57e3e2c891f327d31691cf13b0a9de43875a3f"
    lines: "185"
    symbol: "entry 183, c2/single: hash type 0x83 at input 0 (SHRINCS)"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L185"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "62-83"
    symbol: "entry 3, c2/single: SIGHASH_SINGLE without an output at its index (SHRINCS, 0x03)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L62-L83"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/data/pq_script_assets.json"
    blob: "bbd10b27dfb115ee1d99ebb7a78e48ca36281e44"
    lines: "6741-6762"
    symbol: "entry 132, p521/tapscript: SIGHASH_SINGLE without an output at its index (P-521, 0x03)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L6741-L6762"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "1632-1668"
    symbol: "SignatureHashSchnorr: output type, ANYONECANPAY reads, SIGHASH_SINGLE output bound"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1632-L1668"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "1891-1926"
    symbol: "CheckP521Signature and CheckShrincsSignature: a false message maps to the hash-type error"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1891-L1926"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_taproot.py"
    blob: "b41792a60133fc4e964afec5553de601e759f343"
    lines: "761-767"
    symbol: "spenders_taproot_active: SIGHASH_SINGLE and 0x83 with no matching output, secp256k1 key path and script path"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_taproot.py#L761-L767"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/test_framework/script.py"
    blob: "f70975bce45589a63422557f87c22b94226e0bda"
    lines: "874"
    symbol: "taproot_tree_helper: default leaf version LEAF_VERSION_TAPSCRIPT (0xc0)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/test_framework/script.py#L874"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "214-230"
    symbol: "Step 7 (fail if the message is not defined) and the signature message section"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md?plain=1#L214-L230"
links:
  - type: "about"
    target: "COD-hashstone-pr7-tapscript-c2"
  - type: "about"
    target: "SPC-hashstone-tapscript-c2"
  - type: "cites"
    target: "FND-187608"
    note: "Related, not a duplicate: no P2MR test or vector runs an out-of-range SIGHASH_SINGLE. That is about P2MR outputs; this record is about leaf 0xc2 spends, where 0x03 is tested and 0x83 is not."
  - type: "cites"
    target: "FND-190079"
    note: "Related: reports that 57 of the draft's 200 vectors are missing from pq_script_assets.json. The SHRINCS 0x83 entry 183 has no counterpart there (script below), but it spends input 0 with its output present. Neither file has the missing-output 0x83 case."
  - type: "cites"
    target: "FND-187282"
    note: "Related, not a duplicate: reports that feature_tapscript_c2.py signs with no NONE or ANYONECANPAY type. This record is the missing-output 0x83 case across both leaf 0xc2 functional tests and both vector files, where P-521 and the bips vectors do have 0x83 at input 0; adding its input-0 cases would leave this case open."
  - type: "cites"
    target: "GRV-121259"
    note: "Null result that found the same code answer for 0x03 and 0x83 and noted that the vectors and the functional test use only 0x03. It did not file the gap."
  - type: "cites"
    target: "FND-067409"
    note: "Accepted informational precedent for the same kind of gap (missing-output SIGHASH_SINGLE absent from vectors) in another repository."
  - type: "cites"
    target: "GRV-120608"
    note: "Parent record: settled the plain 0x03 case of feature_p521_tapscript.py 239-252 and asked this follow-up."
  - type: "cites"
    target: "GRV-122260"
    note: "Null result: attempt_unmatched_single is called once, with a SHRINCS 0x03 signature."
finding_type: "vector-gap"
claim: "In leaf version 0xc2 of bitcoin-hashstone/bitcoin PR 7 (b469e9c94093) and bitcoin-hashstone/bips PR 4 (621d3bb8e3cc), the case of SIGHASH_SINGLE at an input with no output at its index is tested with hash type 0x03 only. feature_p521_tapscript.py L239-252 appends 0x03 (L250) and feature_tapscript_c2.py L343-345 appends 0x03 (L344). In bip-tapscript-c2/test-vectors.json and src/test/data/pq_script_assets.json, exactly two entries each spend an input at or past the output count (one SHRINCS, one P-521), all with trailing byte 0x03. The 0x83 (SIGHASH_SINGLE|ANYONECANPAY) entries and test cases in leaf 0xc2 all spend input 0 of a one-input, one-output transaction. For 0x83 the message code reads the input's prevout, spent output and sequence (interpreter.cpp L1655-1658) before the output bound at L1668, so it is a different path from 0x03. By reading, both key types fail it with their hash-type error (L1898-1899, L1923-1924). feature_taproot.py L764-767 tests 0x83 at a missing output, but with secp256k1 keys on the key path and in leaf version 0xc0 only. The pinned code is correct by reading; the gap is in the tests and vectors."
targets: ["COD-hashstone-pr7-tapscript-c2", "SPC-hashstone-tapscript-c2"]
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a test-coverage defect that leaves a stated rule (bip-tapscript-c2.md L214-215 and L229-230, which defer to BIP341's missing-output rule) untested for one defined hash type in leaf 0xc2. No behaviour is wrong today: the pinned code fails 0x83 at a missing output with the hash-type error by reading, and feature_taproot.py runs the same bound for 0x83 with secp256k1 keys. Same tier as accepted FND-067409 (missing-output SIGHASH_SINGLE absent from another repository's vectors)."
assumptions:
  - "The bips PR 4 vectors and the node's PR 7 tests are taken together as the test surface of leaf version 0xc2."
  - "A trailing byte counts as the hash type only when the signature has its full size plus one byte; the two missing-output entries fail with the hash-type error, which shows that their last byte was read as one."
evidence: "Read at the pinned commits: test/functional/feature_p521_tapscript.py L60-70 and L226-254; feature_tapscript_c2.py L198-216 and L338-348; feature_taproot.py L651-664, L755-767 and L1156-1160; test_framework/script.py L37 and L870-876; src/script/interpreter.cpp L1628-1670 and L1890-1928; bip-tapscript-c2.md L210-232 and L500-506; bip-0341.mediawiki L93-95 in the bips tree. Searched both pinned trees with git grep for ANYONECANPAY, 0x83 and SIGHASH in test/functional, src/test (with src/test/data and src/test/fuzz) and src/bench, and parsed every tracked JSON file of both trees that holds spend entries (tx, prevouts, index). The script below reads the two vector files and the two leaf 0xc2 functional tests. A second own script (below) checks its P-521 signer against bip-p521-schnorr/test-vectors.csv, models ten wrong verifiers and builds the proposed entries; feature_p521_tapscript.py L195-203, feature_taproot.py L312-320 and test_framework/script.py L845-853 were also read. Nothing from the pinned trees was built or run."
evidence_receipts:
  - claim: "Each functional test's case without an output at its index appends trailing byte 0x03; feature_tapscript_c2.py names no 0x83."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read from the test source and scanned by the script; the tests were not run."
  - claim: "Each vector file has exactly two entries at or past the output count, both with trailing byte 0x03; the 0x83 leaf 0xc2 entries all spend input 0 of one input and one output."
    pin_index: 4
    method: "derivation"
    result: "supports"
    limitations: "A stdlib parse of the transactions and witnesses in both files. The trailing byte is read from the first witness element."
  - claim: "0x83 at a missing output fails with the per-scheme hash-type error after the ANYONECANPAY reads."
    pin_index: 9
    method: "source"
    result: "supports"
    limitations: "By reading the pinned C++ only; no build or test run confirms the error string."
  - claim: "feature_taproot.py covers 0x83 at a missing output for secp256k1 keys on the key path and in leaf 0xc0, not 0xc2."
    pin_index: 10
    method: "source"
    result: "supports"
    limitations: "Read from the test source; the spenders were not run."
  - claim: "Five modelled verifiers that check 0x03 but not 0x83 at a missing output change no published leaf 0xc2 P-521 entry; two proposed entries signed over two of their messages are rejected by the correct rule and accepted by the matching wrong one."
    pin_index: 4
    method: "derivation"
    result: "supports"
    limitations: "A stdlib model of the message rule only, not of the whole interpreter: an entry counts as unchanged when every wrong verifier builds the same message as the correct rule for all its P-521 signatures. SHRINCS signatures are not verified. The proposed entries were not run through the node."
finder_confidence: 0.9
prior_art: "GRV-121259 reached the same code answer for 0x03 and 0x83 and noted that the vectors and the functional test use only 0x03, but filed it as a null result. GRV-120608 (the parent) settled the 0x03 case; GRV-122260 found attempt_unmatched_single called once with a SHRINCS 0x03 signature; GRV-123264 found that the draft defines no error names. FND-187608 reports that P2MR tests and vectors never run an out-of-range SIGHASH_SINGLE; this record is about leaf 0xc2 spends, where 0x03 is covered and 0x83 is not, so adding its P2MR rows would leave this case open. FND-190079 lists draft vectors missing from the node's file. FND-187282 reports that feature_tapscript_c2.py signs with no NONE or ANYONECANPAY type; this record covers the missing-output 0x83 case across both leaf 0xc2 functional tests and both vector files, where P-521 and the bips vectors do have 0x83 at input 0, so adding that finding's input-0 cases would leave this case open. FND-067409 is the accepted precedent for this kind of gap in another repository. Searches for SIGHASH_SINGLE ANYONECANPAY missing output, 0x83 without an output at its index, attempt_unmatched_single and SHRINCS SIGHASH_SINGLE missing output vector found no finding on this case."
follow_ups: []
---

# No leaf 0xc2 test or vector spends SIGHASH_SINGLE|ANYONECANPAY at an input that has no output

## What the text says

The leaf version 0xc2 draft says that a signature check fails when its signature message is not defined (Step 7). The message is not defined where BIP341 fails it. BIP341 fails it when SIGHASH_SINGLE is used at an input that has no output at the same index. Two hash types select SIGHASH_SINGLE: 0x03, and 0x83, which adds ANYONECANPAY.

## The issue

The node's tests of leaf version 0xc2 and both shared vector files check this rule with 0x03 only, for P-521 keys and for SHRINCS keys. None of them signs with 0x83 at an input that has no output. The 0x83 cases they do have all spend the first input of a transaction with one output, so the output exists. The node's general Taproot test does run 0x83 without an output, but only with secp256k1 keys and not in leaf version 0xc2.

## Does it matter

Slightly. By reading, the node's code fails the 0x83 case correctly today. But for 0x83 the code reads the input's own data before it checks for the output, so it takes a different path from 0x03. In a model of ten wrong verifiers (second script), the five that check 0x03 but not 0x83 change no published leaf 0xc2 P-521 result.

## What would fix it

Add the 0x83 version of each existing missing-output case: in both functional tests, and as one P-521 and one SHRINCS entry in each vector file, expecting the same hash-type error. The second script writes ready-made P-521 and SHRINCS entries ("Proposed vectors" below).

## Words I introduce

- **Missing-output spend:** a spend whose input index is at or past the transaction's output count, so SIGHASH_SINGLE has no output to sign.

## Technical details

Line numbers are for `bitcoin-hashstone/bitcoin` PR 7 at `b469e9c94093` and `bitcoin-hashstone/bips` PR 4 at `621d3bb8e3cc`. Entry numbers count from 0.

### The rule

`bip-tapscript-c2.md` L214-215 (Step 7) fails the script when *msg* is not defined, for every key type. L229-230 say *msg* is not defined where BIP341 fails the computation. `bip-0341.mediawiki` L95 in the same bips tree fails `SIGHASH_SINGLE` without a corresponding output. The output type is the low bits of the hash type, so this covers 0x03 and 0x83.

### What the tests and vectors cover

| Source | Missing-output case | Trailing byte | 0x83 cases |
| --- | --- | --- | --- |
| `feature_p521_tapscript.py` | L239-252, input 1 of two inputs, one output | 0x03 (L250) | L233-235: input 0, one input, one output (comment L231-232) |
| `feature_tapscript_c2.py` | `attempt_unmatched_single` L202-214, called once at L343-345 | 0x03 (L344) | none named |
| `bip-tapscript-c2/test-vectors.json` | entries 3 (SHRINCS, L5) and 107 (P-521, L109) | 0x03 | entries 103 (L105) and 183 (L185): input 0, one input, one output |
| `src/test/data/pq_script_assets.json` | entries 3 (SHRINCS, L62-83) and 132 (P-521, L6741-6762) | 0x03 | entry 128 (L6658-6677): input 0, one input, one output |

In each vector file these are the only two entries that spend an input at or past the output count (script below). `feature_p2mr.py` names no `SIGHASH` constant. The unit, fuzz and bench sources that name P-521, SHRINCS or `TAPSCRIPT_C2` do not name `SIGHASH_SINGLE` or `ANYONECANPAY`. The BIP360 spending vectors use 0x83 only where the output exists.

### The code

In `src/script/interpreter.cpp`, `SignatureHashSchnorr` takes the output type from the low bits (L1632), so 0x83 selects `SIGHASH_SINGLE`. With ANYONECANPAY it first writes the input's prevout, spent output and sequence (L1655-1658). Then L1668 returns false when the input index is at or past the output count. `CheckP521Signature` maps that false to `SCRIPT_ERR_P521_SIG_HASHTYPE` (L1898-1899), and `CheckShrincsSignature` to `SCRIPT_ERR_SHRINCS_SIG_HASHTYPE` (L1923-1924), before any signature is verified. So a 0x83 missing-output spend fails with the hash-type error for both key types, by reading. No test asserts this.

### The strongest case against this finding

`feature_taproot.py` does test 0x83 at a missing output. `VALID_SIGHASHES_TAPROOT_SINGLE` (L661-664) holds 0x03 and 0x83, and for each the spenders at L764-767 expect the hash-type error with `need_vin_vout_mismatch`. They exercise the same `SignatureHashSchnorr` bound. But they use secp256k1 keys, on the key path (L766) and in a leaf built by `taproot_construct`, whose default leaf version is 0xc0 (`test_framework/script.py` L874, L37). L1158 leaves leaf 0xc2 to `feature_tapscript_c2.py`. So the shared bound is tested for 0x83, but not through the P-521 and SHRINCS checkers or in leaf 0xc2, and not in the vectors that other implementations of the draft run.

### What a missed change would look like

A change that applied the output bound only on the path without ANYONECANPAY, or a leaf 0xc2 implementation that checked the bound only when the hash type byte is 0x03, would still pass every leaf 0xc2 test and vector (inferred). The first would still fail `feature_taproot.py` in this node; the second, in another implementation of the draft, would meet no test of the draft (inferred).

The second script below models ten wrong versions of the missing-output rule. Five of them keep the check for 0x03 but let 0x83 through, as a check written against the whole hash type byte 0x03, or placed on the path without ANYONECANPAY, would. Past the check, each writes something else in place of the output hash: nothing, 32 zero bytes (what the node's own test framework writes, `test_framework/script.py` L849-853), the hash of an empty output, the SIGHASH_NONE message, or the legacy value one. None of those five changes the outcome or the error string of any leaf 0xc2 entry with a P-521 signature in either vector file. The other five drop the check for 0x03 too. The published 0x03 missing-output entries carry a signature that does not sign that input's message. `feature_p521_tapscript.py` L247-250 signs input 0 with SIGHASH_DEFAULT (its `sign` passes input index 0, L198) and appends 0x03 at input 1; the script verifies this for entries 107 and 132. `feature_tapscript_c2.py` L344 signs 32 zero bytes. So a verifier with no bound check still fails the P-521 entries, with `Invalid P-521 signature` in place of the listed hash-type error. For SHRINCS this is inferred: the script neither verifies SHRINCS signatures nor ties entry 3 to L344.

### Proposed vectors

The second script below writes two P-521 entries and one SHRINCS entry in the format of `bip-tapscript-c2/test-vectors.json` when run with `--write` (they are not copied here, since they are long hex). The P-521 entries reuse entry 107's transaction, amounts, internal key and Merkle path, with a new P-521 key in a `<key> OP_CHECKSIG` leaf, and spend input 1 of two inputs and one output with hash type 0x83. The first is signed with 32 zero bytes in place of the output hash, the message `feature_taproot.py` L766-767 signs for its secp256k1 failure cases. The second is signed over the SIGHASH_NONE|ANYONECANPAY message, the hash type that `default_hashtype_actual` in feature_taproot.py (L312-320) puts in place of SIGHASH_SINGLE at an input with no output. The correct rule fails both with `Invalid P-521 signature hash type`; each is accepted by the two wrong verifiers, with and without the 0x03 check, that build the message it signs, and the other eight fail it with `Invalid P-521 signature`. The SHRINCS entry is entry 3 with its trailing byte changed from 0x03 to 0x83 and its comment changed to `c2/single: SIGHASH_SINGLE|ANYONECANPAY without an output at its index`; it expects `Invalid SHRINCS signature hash type` and has no new signature, since signing for SHRINCS needs its secret keys, so it can catch a wrong verifier only through the error string.

### Limits

Nothing was built or run. The 0x83 error comes from reading L1632, L1655-1668, L1898-1899 and L1923-1924. The search covered `test/functional`, `src/test` (with its data and fuzz folders) and `src/bench` of the node tree and every tracked JSON file of both trees that holds spend entries.

### Relation to earlier records

GRV-120608 settled the 0x03 case of `feature_p521_tapscript.py` L239-252 and asked whether 0x83 is covered. GRV-121259 reached the same code answer for 0x03 and 0x83 and noted that the vectors and the functional test use only 0x03, but recorded it as a null result. GRV-122260 found `attempt_unmatched_single` called once, with a SHRINCS 0x03 signature. FND-187608 reports that P2MR tests and vectors never run an out-of-range `SIGHASH_SINGLE`; its subject is P2MR outputs, and the rows it asks for would leave the 0x83 leaf 0xc2 case open. FND-190079 lists draft vectors missing from the node's file; the missing-output 0x83 case is in neither file. FND-067409, accepted at this tier, reports the same kind of gap in another repository. FND-187282 reports that `feature_tapscript_c2.py` signs with no NONE or ANYONECANPAY type; it does not concern P-521 or the vector files, and its fix (0x81-0x83 at input 0) would leave the missing-output 0x83 case open.

## Subagent verification

A Claude Code subagent read the pinned files listed under `evidence`, searched both trees, wrote and ran the script below, read the earlier records through the platform's search and get tools, and drafted this record. A second claude subagent, working as an independent check, scanned every spend-vector file in both pins with its own decoder before opening the draft, re-ran the script and checked every statement, citation and cited record; its corrections are applied. A further claude subagent computed the proposed vectors and the wrong-verifier model with its own standard-library script (the second script below), checked against the published vectors: its P-521 signer reproduces the five signing vectors of `bip-p521-schnorr/test-vectors.csv` byte for byte. The operator checked its key line citations against the pin: `feature_p521_tapscript.py` L231-252, `feature_tapscript_c2.py` L343-345, `interpreter.cpp` L1632, L1655-1668, L1898-1899 and L1923-1924, `test-vectors.json` L5, L105, L109 and L185, and `feature_taproot.py` L661-664 and L764-767.

## Reproduction script

Python 3 standard library only. It reads the two vector files as data and the two functional tests as text, and runs nothing from the pinned trees.

```python
# Standard library only. Reads the pinned files as text and data; runs no pinned code.
# usage: python3 -I repro.py test-vectors.json pq_script_assets.json feature_p521_tapscript.py feature_tapscript_c2.py
# For each vector file: every entry that spends an input at or past the transaction's
# output count, with its leaf version, the last byte of its first witness element
# (the hash type byte of the signature) and its error. For each functional test: the
# trailing hash type byte appended in its cases "without an output at its index".
import json, re, sys

def varint(b, i):
    x = b[i]
    if x < 0xfd: return x, i + 1
    n = {0xfd: 2, 0xfe: 4, 0xff: 8}[x]
    return int.from_bytes(b[i + 1:i + 1 + n], "little"), i + 1 + n

def in_out_counts(tx_hex):
    b = bytes.fromhex(tx_hex); i = 4
    if b[i] == 0 and b[i + 1] == 1: i += 2  # segwit marker and flag
    n, i = varint(b, i)
    for _ in range(n):
        i += 36; l, i = varint(b, i); i += l + 4
    m, i = varint(b, i)
    return n, m

def leaf_version(wit):
    w = [bytes.fromhex(x) for x in wit]
    if len(w) >= 2 and w[-1][:1] == b"\x50": w = w[:-1]  # annex
    return w[-1][0] & 0xfe if len(w) >= 2 and w[-1] else None

for path in sys.argv[1:]:
    name = path.rsplit("/", 1)[-1]
    if path.endswith(".json"):
        entries = json.load(open(path, encoding="utf8"))
        print(f"{name}: {len(entries)} entries")
        hits = 0
        for k, e in enumerate(entries):
            nin, nout = in_out_counts(e["tx"])
            if e["index"] < nout: continue
            hits += 1
            for kind in ("success", "failure"):
                if kind not in e: continue
                wit = e[kind]["witness"]
                lv = leaf_version(wit)
                hb = wit[0][-2:] if wit and wit[0] else "-"
                print(f"  entry {k} {kind}: input {e['index']} of {nin} inputs, {nout} outputs; "
                      f"leaf {lv:#04x}; hash type byte 0x{hb}; error {e.get('error')!r}; {e.get('comment')!r}")
        print(f"  entries spending an input at or past the output count: {hits}")
        for k, e in enumerate(entries):
            for kind in ("success", "failure"):
                wit = e.get(kind, {}).get("witness") or []
                if wit and wit[0][-2:] == "83" and leaf_version(wit) == 0xc2:
                    nin, nout = in_out_counts(e["tx"])
                    print(f"  leaf 0xc2 entry {k} {kind} with hash type byte 0x83: input {e['index']} of {nin} inputs, {nout} outputs; {e.get('comment')!r}")
    else:
        lines = open(path, encoding="utf8").read().splitlines()
        print(f"{name}:")
        for n, s in enumerate(lines, 1):
            if "without an output at its index" in s:
                win = range(max(0, n - 12), min(len(lines), n + 12))
                bytes_ = sorted({(j + 1, m) for j in win for m in re.findall(r"bytes\(\[(SIGHASH_[A-Z_| ]+|0x[0-9a-f]+)\]\)", lines[j])})
                print(f"  line {n}: case message; trailing bytes appended within lines {win.start + 1}-{win.stop}: {bytes_}")
        acp = [n for n, s in enumerate(lines, 1) if re.search(r"SIGHASH_SINGLE \| SIGHASH_ANYONECANPAY|0x83", s)]
        print(f"  lines naming SIGHASH_SINGLE | SIGHASH_ANYONECANPAY or 0x83: {acp}")
```

Output at the pins (`python3 -I repro.py test-vectors.json pq_script_assets.json feature_p521_tapscript.py feature_tapscript_c2.py`):

```text
test-vectors.json: 200 entries
  entry 3 failure: input 1 of 2 inputs, 1 outputs; leaf 0xc2; hash type byte 0x03; error 'Invalid SHRINCS signature hash type'; 'c2/single: SIGHASH_SINGLE without an output at its index'
  entry 107 failure: input 1 of 2 inputs, 1 outputs; leaf 0xc2; hash type byte 0x03; error 'Invalid P-521 signature hash type'; 'p521/tapscript: SIGHASH_SINGLE without an output at its index'
  entries spending an input at or past the output count: 2
  leaf 0xc2 entry 103 success with hash type byte 0x83: input 0 of 1 inputs, 1 outputs; 'p521/tapscript: hash type 0x83'
  leaf 0xc2 entry 183 success with hash type byte 0x83: input 0 of 1 inputs, 1 outputs; 'c2/single: hash type 0x83'
pq_script_assets.json: 168 entries
  entry 3 failure: input 1 of 2 inputs, 1 outputs; leaf 0xc2; hash type byte 0x03; error 'Invalid SHRINCS signature hash type'; 'c2/single: SIGHASH_SINGLE without an output at its index'
  entry 132 failure: input 1 of 2 inputs, 1 outputs; leaf 0xc2; hash type byte 0x03; error 'Invalid P-521 signature hash type'; 'p521/tapscript: SIGHASH_SINGLE without an output at its index'
  entries spending an input at or past the output count: 2
  leaf 0xc2 entry 128 success with hash type byte 0x83: input 0 of 1 inputs, 1 outputs; 'p521/tapscript: hash type 0x83'
feature_p521_tapscript.py:
  line 241: case message; trailing bytes appended within lines 230-253: [(250, 'SIGHASH_SINGLE')]
  lines naming SIGHASH_SINGLE | SIGHASH_ANYONECANPAY or 0x83: [234]
feature_tapscript_c2.py:
  line 345: case message; trailing bytes appended within lines 334-357: [(344, 'SIGHASH_SINGLE')]
  lines naming SIGHASH_SINGLE | SIGHASH_ANYONECANPAY or 0x83: []
```

Second script, Python 3 standard library only. It reads both vector files and the P-521 signing vectors as data, checks its signer against `bip-p521-schnorr/test-vectors.csv` and its taproot tweak against entry 107, and runs nothing from the pinned trees.

```python
#!/usr/bin/env python3
# Standard library only. Reads the pinned vector files as JSON data; imports and runs nothing
# from the pinned trees.
#
# usage: python3 -I evidence.py <bips bip-tapscript-c2/test-vectors.json> <node src/test/data/pq_script_assets.json>
#        [<bips bip-p521-schnorr/test-vectors.csv>] [--write vectors.json]
#
# Written from bip-p521-schnorr.md (Default signing, Verification), bip-tapscript-c2.md
# (Signature message, key_version 0x04 for P-521), BIP341 SigMsg and BIP342 ext, and a reading
# of SignatureHashSchnorr in src/script/interpreter.cpp L1631-1680.
#
# Part B models wrong verifiers: each differs from the correct message rule only where
# SIGHASH_SINGLE is used at an input index at or past the output count. For every leaf 0xc2
# entry of both files with a P-521 signature it reports whether the entry's outcome or its
# error string changes under each wrong verifier.
# Part A builds proposed vectors: P-521 spends at input 1 of a 2-input, 1-output transaction
# with hash type 0x83, each signed over the message one wrong verifier builds, so that the
# correct rule rejects them with the hash-type error and that wrong verifier accepts them.
import hashlib, json, sys

# ---------------------------------------------------------------- P-521 (SEC 2, 2.6.1)
P = 2**521 - 1
B = 0x0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00
N = 0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
G = (0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66,
     0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650)
assert (G[1] ** 2 - (G[0] ** 3 - 3 * G[0] + B)) % P == 0

def jdbl(p):
    X, Y, Z = p
    if Y == 0 or Z == 0: return (0, 1, 0)
    YY = Y * Y % P; S = 4 * X * YY % P; ZZ = Z * Z % P
    M = 3 * (X - ZZ) * (X + ZZ) % P
    X3 = (M * M - 2 * S) % P
    return (X3, (M * (S - X3) - 8 * YY * YY) % P, 2 * Y * Z % P)

def jadd(p, q):
    if p[2] == 0: return q
    if q[2] == 0: return p
    X1, Y1, Z1 = p; X2, Y2, Z2 = q
    Z1Z1 = Z1 * Z1 % P; Z2Z2 = Z2 * Z2 % P
    U1 = X1 * Z2Z2 % P; U2 = X2 * Z1Z1 % P
    S1 = Y1 * Z2 * Z2Z2 % P; S2 = Y2 * Z1 * Z1Z1 % P
    if U1 == U2: return jdbl(p) if S1 == S2 else (0, 1, 0)
    H = (U2 - U1) % P; R = (S2 - S1) % P
    HH = H * H % P; HHH = H * HH % P; V = U1 * HH % P
    X3 = (R * R - HHH - 2 * V) % P
    return (X3, (R * (V - X3) - S1 * HHH) % P, Z1 * Z2 * H % P)

def jmul(k, pt):
    r = (0, 1, 0); q = (pt[0], pt[1], 1)
    for bit in bin(k)[2:]:
        r = jdbl(r)
        if bit == "1": r = jadd(r, q)
    return r

def affine(p):
    if p[2] == 0: return None
    zi = pow(p[2], P - 2, P)
    return (p[0] * zi * zi % P, p[1] * zi * zi * zi % P)

assert jmul(N, G)[2] == 0

def decode_point(enc):
    if len(enc) != 66 or enc[0] & 0x7E: return None
    x = int.from_bytes(enc, "big") % (1 << 527)
    if x >= P: return None
    c = (x * x * x - 3 * x + B) % P
    y = pow(c, 1 << 519, P)
    if y * y % P != c: return None
    return (x, y) if y % 2 == enc[0] >> 7 else (x, P - y)

def encode_point(pt): return (pt[0] + (1 << 527) * (pt[1] % 2)).to_bytes(66, "big")
def u64(n): return n.to_bytes(8, "big")
def frame(b): return u64(len(b)) + b
def expand(tag, *parts):
    t = frame(b"libp521/v4") + frame(b"SHAKE256") + frame(tag) + u64(66) + b"".join(frame(p) for p in parts)
    return hashlib.shake_256(t).digest(66)
def hash_to_scalar(tag, *parts): return int.from_bytes(expand(tag, *parts), "big") % N

def p521_verify(pk, m, sig):
    if len(pk) != 66 or len(sig) != 132: return False
    Pp = decode_point(pk); r = sig[:66]
    if Pp is None or decode_point(r) is None: return False
    s = int.from_bytes(sig[66:], "big")
    if s >= N: return False
    e = hash_to_scalar(b"schnorr/challenge", r, pk, m)
    Rp = affine(jadd(jmul(s, G), jmul((N - e) % N, Pp)))
    return Rp is not None and encode_point(Rp) == r

def p521_pubkey(d): return encode_point(affine(jmul(d, G)))

def p521_sign(d, m, aux=bytes(32)):
    """bip-p521-schnorr.md, Default signing, steps 1 to 9."""
    assert 0 < d < N and len(aux) == 32
    pk = p521_pubkey(d)
    t = bytes(a ^ b for a, b in zip(d.to_bytes(66, "big"), expand(b"schnorr/aux", aux)))
    k = hash_to_scalar(b"schnorr/nonce", t, pk, m)
    assert k != 0
    r = encode_point(affine(jmul(k, G)))
    e = hash_to_scalar(b"schnorr/challenge", r, pk, m)
    sig = r + ((k + e * d) % N).to_bytes(66, "big")
    assert p521_verify(pk, m, sig)
    return sig

# ---------------------------------------------------------------- secp256k1 (taproot tweak only)
SP = 2**256 - 2**32 - 977
SN = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
SG = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
      0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
def s_add(a, b):
    if a is None: return b
    if b is None: return a
    if a[0] == b[0] and (a[1] + b[1]) % SP == 0: return None
    lam = (3 * a[0] * a[0] * pow(2 * a[1], -1, SP) if a == b else (b[1] - a[1]) * pow(b[0] - a[0], -1, SP)) % SP
    x = (lam * lam - a[0] - b[0]) % SP
    return (x, (lam * (a[0] - x) - a[1]) % SP)
def s_mul(k, pt):
    r = None
    while k:
        if k & 1: r = s_add(r, pt)
        pt = s_add(pt, pt); k >>= 1
    return r
def lift_x(x):
    y = pow((x ** 3 + 7) % SP, (SP + 1) // 4, SP)
    assert y * y % SP == (x ** 3 + 7) % SP
    return (x, y if y % 2 == 0 else SP - y)

# ---------------------------------------------------------------- transactions and hashes
def sha256(b): return hashlib.sha256(b).digest()
def tagged(tag, b):
    t = sha256(tag.encode()); return sha256(t + t + b)
def compact(n):
    if n < 0xfd: return bytes([n])
    if n <= 0xffff: return b"\xfd" + n.to_bytes(2, "little")
    return b"\xfe" + n.to_bytes(4, "little")

class Rd:
    def __init__(s, b): s.b = b; s.i = 0
    def take(s, n): v = s.b[s.i:s.i + n]; s.i += n; return v
    def cs(s):
        f = s.take(1)[0]
        return f if f < 0xfd else int.from_bytes(s.take({0xfd: 2, 0xfe: 4, 0xff: 8}[f]), "little")

def parse_tx(h):
    r = Rd(bytes.fromhex(h)); ver = r.take(4); vin = []
    for _ in range(r.cs()):
        op = r.take(36); r.take(r.cs()); vin.append((op, r.take(4)))
    vout = []
    for _ in range(r.cs()):
        amt = r.take(8); n = r.cs(); vout.append(amt + compact(n) + r.take(n))
    lock = r.take(4)
    assert r.i == len(r.b)
    return ver, vin, vout, lock

def ops(script):
    out, i, pos = [], 0, 0
    while i < len(script):
        o = script[i]; i += 1; d = b""
        if 1 <= o <= 75: d = script[i:i + o]; i += o
        elif o == 76: n = script[i]; d = script[i + 1:i + 1 + n]; i += 1 + n
        elif o == 77: n = int.from_bytes(script[i:i + 2], "little"); d = script[i + 2:i + 2 + n]; i += 2 + n
        out.append((pos, o, d)); pos += 1
    return out

# ---------------------------------------------------------------- the message, and the wrong verifiers
ONE = b"\x01" + bytes(31)  # uint256 one, as the legacy SIGHASH_SINGLE bug returns it

def sighash(tx, prevouts, idx, ht, annex, leaf_hash, kv, codesep, mutant=None):
    """TapSighash of BIP341 SigMsg + BIP342 ext with spend_type ext_flag 1, or None where the
    message is not defined. mutant: None (the correct rule) or (bound, variant)."""
    ver, vin, vout, lock = tx
    if not (ht <= 3 or 0x81 <= ht <= 0x83): return None
    out_t = 1 if ht == 0 else ht & 3
    acp = ht & 0x80
    missing = out_t == 3 and idx >= len(vout)
    variant = None
    if missing:
        if mutant is None: return None
        bound, variant = mutant
        # "masked": the bound is missing for every SIGHASH_SINGLE type (0x03 and 0x83).
        # "unmasked": the bound compares the whole hash type with 0x03, or sits on the path
        # without ANYONECANPAY, so it fails 0x03 and lets 0x83 through.
        if bound == "unmasked" and ht == 0x03: return None
        if variant == "one": return ONE
        if variant == "none":
            return sighash(tx, prevouts, idx, (ht & ~3) | 2, annex, leaf_hash, kv, codesep)
    m = bytes([0, ht]) + ver + lock
    if not acp:
        m += sha256(b"".join(op for op, _ in vin))
        m += sha256(b"".join(p[:8] for p in prevouts))
        m += sha256(b"".join(p[8:] for p in prevouts))
        m += sha256(b"".join(sq for _, sq in vin))
    if out_t == 1: m += sha256(b"".join(vout))
    st = 2 + (annex is not None)
    m += bytes([st])
    m += (vin[idx][0] + prevouts[idx] + vin[idx][1]) if acp else idx.to_bytes(4, "little")
    if annex is not None: m += sha256(compact(len(annex)) + annex)
    if out_t == 3:
        if not missing: m += sha256(vout[idx])
        elif variant == "zeros": m += bytes(32)
        elif variant == "sha_empty": m += sha256(b"")
        elif variant == "omit": pass
        else: raise AssertionError(variant)
    m += leaf_hash + bytes([kv]) + codesep.to_bytes(4, "little")
    return tagged("TapSighash", m)

VARIANTS = {
    "omit": "no output hash is written",
    "zeros": "32 zero bytes are written in place of the output hash (test_framework/script.py L849-853; the message feature_taproot.py L766-767 signs in its failure cases)",
    "sha_empty": "the hash of an empty output is written (sha256 of zero bytes)",
    "none": "the message of the SIGHASH_NONE type with the same input type is used (feature_taproot.py default_hashtype_actual, L312-320)",
    "one": "the sighash is uint256 one (the legacy SIGHASH_SINGLE rule)",
}
MUTANTS = [(b, v) for b in ("unmasked", "masked") for v in VARIANTS]
def mname(m): return f"{m[0]}/{m[1]}"

# ---------------------------------------------------------------- entries
def load(path):
    rows = []
    for k, v in enumerate(json.load(open(path, encoding="utf8"))):
        sp = v.get("success") or v.get("failure")
        w = [bytes.fromhex(e) for e in sp["witness"]]
        annex = w[-1] if len(w) >= 2 and w[-1][:1] == b"\x50" else None
        st = w[:-1] if annex is not None else w
        if len(st) < 2 or not st[-1] or st[-1][0] & 0xfe != 0xc2: continue
        script = st[-2]
        keys = [d for _, o, d in ops(script) if o == 66 and len(d) == 66]
        sigs = [e for e in st[:-2] if len(e) in (132, 133)]
        rows.append(dict(k=k, v=v, ok="success" in v, err=v.get("error"), tx=parse_tx(v["tx"]),
                         prev=[bytes.fromhex(p) for p in v["prevouts"]], idx=v["index"], annex=annex,
                         script=script, keys=keys, sigs=sigs, stack=st,
                         lh=tagged("TapLeaf", bytes([0xc2]) + compact(len(script)) + script),
                         seps=[0xffffffff] + [p for p, o, _ in ops(script) if o == 0xab]))
    return rows

def p521_checks(row, mutant=None):
    """For each 132/133-byte stack element: the hash type, and whether its first 132 bytes
    verify under some 66-byte key of the leaf and some codeseparator position ('undefined' if
    the message is not defined)."""
    out = []
    for sig in row["sigs"]:
        ht = sig[132] if len(sig) == 133 else 0
        res = False; undefined = True
        for key in row["keys"]:
            for cs in row["seps"]:
                h = sighash(row["tx"], row["prev"], row["idx"], ht, row["annex"], row["lh"], 4, cs, mutant)
                if h is None: continue
                undefined = False
                if p521_verify(key, h, sig[:132]): res = True; break
            if res: break
        out.append((ht, "undefined" if undefined else res))
    return out

def simple_outcome(row, mutant):
    """Outcome of a <66-byte key> OP_CHECKSIG leaf with a one-element signature stack."""
    assert row["script"] == bytes([66]) + row["keys"][0] + b"\xac" and len(row["stack"]) == 3
    sig = row["stack"][0]
    ht = sig[132] if len(sig) == 133 else 0
    if len(sig) == 133 and ht == 0: return "failure: Invalid P-521 signature hash type"
    h = sighash(row["tx"], row["prev"], row["idx"], ht, row["annex"], row["lh"], 4, 0xffffffff, mutant)
    if h is None: return "failure: Invalid P-521 signature hash type"
    return "success" if p521_verify(row["keys"][0], h, sig[:132]) else "failure: Invalid P-521 signature"

def listed(row): return "success" if row["ok"] else f"failure: {row['err']}"

def touched(row, mutant):
    """True if the mutant gives a different message from the correct rule for any P-521
    signature, key and codeseparator position of the entry."""
    for sig in row["sigs"]:
        ht = sig[132] if len(sig) == 133 else 0
        for cs in row["seps"]:
            a = sighash(row["tx"], row["prev"], row["idx"], ht, row["annex"], row["lh"], 4, cs)
            b = sighash(row["tx"], row["prev"], row["idx"], ht, row["annex"], row["lh"], 4, cs, mutant)
            if a != b: return True
    return False

# ---------------------------------------------------------------- main
def main():
    args = [a for a in sys.argv[1:] if a != "--write"]
    write = None
    if "--write" in sys.argv:
        write = sys.argv[sys.argv.index("--write") + 1]; args.remove(write)
    bips_path, node_path = args[0], args[1]
    csv_path = args[2] if len(args) > 2 else None

    if csv_path:
        import csv
        n_ok = 0
        for row in list(csv.DictReader(open(csv_path, encoding="utf8"))):
            if row["secret key"] and row["verification result"] == "TRUE":
                d = int(row["secret key"], 16)
                sig = p521_sign(d, bytes.fromhex(row["message"]), bytes.fromhex(row["aux_rand"]))
                assert p521_pubkey(d).hex().upper() == row["public key"]
                assert sig.hex().upper() == row["signature"], row["index"]
                n_ok += 1
        print(f"signer check: {n_ok} signing vectors of bip-p521-schnorr/test-vectors.csv reproduced byte for byte")

    files = (("bip-tapscript-c2/test-vectors.json", bips_path), ("pq_script_assets.json", node_path))
    print("\n== Part B: wrong verifiers over the published leaf 0xc2 entries with a P-521 signature")
    print("Each wrong verifier differs from the correct rule only for SIGHASH_SINGLE at an input index at or past the output count.")
    for m in MUTANTS:
        print(f"  {mname(m)}: {'bound fails 0x03 only' if m[0] == 'unmasked' else 'no bound for 0x03 or 0x83'}; past it, {VARIANTS[m[1]]}")
    loaded = {}
    for name, path in files:
        rows = load(path)
        loaded[name] = rows
        p521 = [r for r in rows if r["sigs"] and r["keys"]]
        print(f"\n-- {name}: {len(rows)} leaf 0xc2 entries; {len(p521)} with a 66-byte key push and a 132/133-byte stack element")
        nver = nsig = 0
        for r in p521:
            for ht, res in p521_checks(r):
                nsig += 1; nver += res is True
        print(f"  correct rule: {nver} of {nsig} such stack elements verify under a key of their leaf")
        miss = [r for r in rows if r["idx"] >= len(r["tx"][2])]
        print(f"  entries spending an input at or past the output count: {[r['k'] for r in miss]}")
        for r in p521:
            for sig in r["sigs"]:
                if len(sig) == 133 and sig[132] == 0x83:
                    print(f"  0x83 P-521 entry {r['k']}: input {r['idx']} of {len(r['tx'][1])} inputs, {len(r['tx'][2])} outputs; listed {listed(r)}")
        for r in p521:
            if r["idx"] >= len(r["tx"][2]):
                sig = r["stack"][0]
                h0 = sighash(r["tx"], r["prev"], 0, 0, r["annex"], r["lh"], 4, 0xffffffff)
                print(f"  entry {r['k']} ({r['v']['comment']}): trailing byte {sig[132]:#04x}; listed {listed(r)}; "
                      f"its 132-byte prefix verifies as the SIGHASH_DEFAULT signature of input 0: {p521_verify(r['keys'][0], h0, sig[:132])}")
        print(f"  {'wrong verifier':<20} {'touched':>7} {'pass/fail changes':>18} {'error string changes':>21}  detail")
        for m in MUTANTS:
            t = [r for r in p521 if touched(r, m)]
            pf = []; es = []; det = []
            for r in t:
                o = simple_outcome(r, m)
                det.append(f"entry {r['k']}: {o}")
                if (o == "success") != r["ok"]: pf.append(r["k"])
                elif o != listed(r): es.append(r["k"])
            print(f"  {mname(m):<20} {len(t):>7} {len(pf):>18} {len(es):>21}  {'; '.join(det) or '-'}")
        shr = [r for r in miss if not (r["sigs"] and r["keys"])]
        for r in shr:
            sig = r["stack"][0]
            print(f"  SHRINCS entry {r['k']} ({r['v']['comment']}): trailing byte {sig[-1]:#04x}; listed {listed(r)}. "
                  f"Unmasked wrong verifiers leave it unchanged (0x03 still fails at the bound); under masked ones the "
                  f"message is defined and the result rests on SHRINCS verification, not modelled here.")

    # ------------------------------------------------------------ Part A
    print("\n== Part A: proposed vectors")
    base = next(r for r in loaded["bip-tapscript-c2/test-vectors.json"]
                if r["v"]["comment"] == "p521/tapscript: SIGHASH_SINGLE without an output at its index")
    cb = base["stack"][-1]
    internal, path = cb[1:33], cb[33:]
    def output_key(leaf_hash):
        h = leaf_hash
        for i in range(0, len(path), 32):
            s = path[i:i + 32]; h = tagged("TapBranch", min(h, s) + max(h, s))
        t = int.from_bytes(tagged("TapTweak", internal + h), "big"); assert t < SN
        Q = s_add(lift_x(int.from_bytes(internal, "big")), s_mul(t, SG))
        return Q[0].to_bytes(32, "big"), Q[1] % 2
    qx, par = output_key(base["lh"])
    spk = base["prev"][base["idx"]][8:]
    print(f"taproot check: entry {base['k']}'s control block and leaf give output key {qx.hex()[:16]}..., parity {par}; "
          f"matches its prevout: {spk == bytes([34, 0x51, 32]) + qx}; control byte {cb[0]:#04x} matches 0xc2|parity: {cb[0] == 0xc2 | par}")

    d = int.from_bytes(hashlib.shake_256(b"leaf 0xc2 SIGHASH_SINGLE|ANYONECANPAY missing-output vector key").digest(66), "big") % N
    assert d
    pk = p521_pubkey(d)
    script = bytes([66]) + pk + b"\xac"
    lh = tagged("TapLeaf", bytes([0xc2]) + compact(len(script)) + script)
    qx, par = output_key(lh)
    newspk = bytes([0x51, 32]) + qx
    amount = base["prev"][0][:8]
    prev = [amount + compact(len(newspk)) + newspk] * 2
    tx = base["tx"]
    ctrl = bytes([0xc2 | par]) + internal + path
    print(f"new P-521 key {pk.hex()[:16]}... (secret from SHAKE256 of a fixed label); leaf <key> OP_CHECKSIG; "
          f"same internal key, Merkle path, transaction and amounts as entry {base['k']}")

    vectors = []
    plan = [("zeros", "p521/tapscript: SIGHASH_SINGLE|ANYONECANPAY without an output at its index, signed with a zero output hash"),
            ("none", "p521/tapscript: SIGHASH_SINGLE|ANYONECANPAY without an output at its index, signed as SIGHASH_NONE|ANYONECANPAY")]
    built = []
    for variant, comment in plan:
        h = sighash(tx, prev, 1, 0x83, None, lh, 4, 0xffffffff, ("unmasked", variant))
        sig = p521_sign(d, h) + b"\x83"
        stack = [sig, script, ctrl]
        e = {"tx": base["v"]["tx"], "prevouts": [p.hex() for p in prev], "index": 1, "flags": base["v"]["flags"],
             "comment": comment, "requires": ["TAPSCRIPT_C2"],
             "failure": {"scriptSig": "", "witness": [x.hex() for x in stack]}, "error": "Invalid P-521 signature hash type"}
        vectors.append(e)
        built.append(dict(k=f"new:{variant}", v=e, ok=False, err=e["error"], tx=tx, prev=prev, idx=1, annex=None,
                          script=script, keys=[pk], sigs=[sig], stack=stack, lh=lh, seps=[0xffffffff]))
    shr = next(r for r in loaded["bip-tapscript-c2/test-vectors.json"]
               if r["v"]["comment"] == "c2/single: SIGHASH_SINGLE without an output at its index")
    sw = list(shr["v"]["failure"]["witness"]); assert sw[0][-2:] == "03"
    sw[0] = sw[0][:-2] + "83"
    vectors.append({"tx": shr["v"]["tx"], "prevouts": shr["v"]["prevouts"], "index": 1, "flags": shr["v"]["flags"],
                    "comment": "c2/single: SIGHASH_SINGLE|ANYONECANPAY without an output at its index",
                    "requires": ["TAPSCRIPT_C2"], "failure": {"scriptSig": "", "witness": sw},
                    "error": "Invalid SHRINCS signature hash type"})
    print(f"SHRINCS entry: entry {shr['k']} with its trailing byte 0x03 changed to 0x83 (no new SHRINCS signature: "
          f"the correct rule fails before verification, so it catches wrong verifiers only by the error string)")

    print(f"\n  {'verifier':<20} " + "  ".join(f"{b['k']:<44}" for b in built))
    for m in [None] + MUTANTS:
        print(f"  {'correct' if m is None else mname(m):<20} " + "  ".join(f"{simple_outcome(b, m):<44}" for b in built))

    if write:
        with open(write, "w", encoding="utf8") as f:
            f.write("[\n" + ",\n".join(json.dumps(v, separators=(",", ":")) for v in vectors) + "\n]\n")
        print(f"\nwrote {len(vectors)} entries to {write.rsplit('/', 1)[-1]}")

if __name__ == "__main__":
    main()
```

Output at the pins (`python3 -I evidence.py bip-tapscript-c2/test-vectors.json pq_script_assets.json bip-p521-schnorr/test-vectors.csv --write vectors.json`):

```text
signer check: 5 signing vectors of bip-p521-schnorr/test-vectors.csv reproduced byte for byte

== Part B: wrong verifiers over the published leaf 0xc2 entries with a P-521 signature
Each wrong verifier differs from the correct rule only for SIGHASH_SINGLE at an input index at or past the output count.
  unmasked/omit: bound fails 0x03 only; past it, no output hash is written
  unmasked/zeros: bound fails 0x03 only; past it, 32 zero bytes are written in place of the output hash (test_framework/script.py L849-853; the message feature_taproot.py L766-767 signs in its failure cases)
  unmasked/sha_empty: bound fails 0x03 only; past it, the hash of an empty output is written (sha256 of zero bytes)
  unmasked/none: bound fails 0x03 only; past it, the message of the SIGHASH_NONE type with the same input type is used (feature_taproot.py default_hashtype_actual, L312-320)
  unmasked/one: bound fails 0x03 only; past it, the sighash is uint256 one (the legacy SIGHASH_SINGLE rule)
  masked/omit: no bound for 0x03 or 0x83; past it, no output hash is written
  masked/zeros: no bound for 0x03 or 0x83; past it, 32 zero bytes are written in place of the output hash (test_framework/script.py L849-853; the message feature_taproot.py L766-767 signs in its failure cases)
  masked/sha_empty: no bound for 0x03 or 0x83; past it, the hash of an empty output is written (sha256 of zero bytes)
  masked/none: no bound for 0x03 or 0x83; past it, the message of the SIGHASH_NONE type with the same input type is used (feature_taproot.py default_hashtype_actual, L312-320)
  masked/one: no bound for 0x03 or 0x83; past it, the sighash is uint256 one (the legacy SIGHASH_SINGLE rule)

-- bip-tapscript-c2/test-vectors.json: 193 leaf 0xc2 entries; 44 with a 66-byte key push and a 132/133-byte stack element
  correct rule: 32 of 48 such stack elements verify under a key of their leaf
  entries spending an input at or past the output count: [3, 107]
  0x83 P-521 entry 103: input 0 of 1 inputs, 1 outputs; listed success
  entry 107 (p521/tapscript: SIGHASH_SINGLE without an output at its index): trailing byte 0x03; listed failure: Invalid P-521 signature hash type; its 132-byte prefix verifies as the SIGHASH_DEFAULT signature of input 0: True
  wrong verifier       touched  pass/fail changes  error string changes  detail
  unmasked/omit              0                  0                     0  -
  unmasked/zeros             0                  0                     0  -
  unmasked/sha_empty         0                  0                     0  -
  unmasked/none              0                  0                     0  -
  unmasked/one               0                  0                     0  -
  masked/omit                1                  0                     1  entry 107: failure: Invalid P-521 signature
  masked/zeros               1                  0                     1  entry 107: failure: Invalid P-521 signature
  masked/sha_empty           1                  0                     1  entry 107: failure: Invalid P-521 signature
  masked/none                1                  0                     1  entry 107: failure: Invalid P-521 signature
  masked/one                 1                  0                     1  entry 107: failure: Invalid P-521 signature
  SHRINCS entry 3 (c2/single: SIGHASH_SINGLE without an output at its index): trailing byte 0x03; listed failure: Invalid SHRINCS signature hash type. Unmasked wrong verifiers leave it unchanged (0x03 still fails at the bound); under masked ones the message is defined and the result rests on SHRINCS verification, not modelled here.

-- pq_script_assets.json: 136 leaf 0xc2 entries; 39 with a 66-byte key push and a 132/133-byte stack element
  correct rule: 27 of 43 such stack elements verify under a key of their leaf
  entries spending an input at or past the output count: [3, 132]
  0x83 P-521 entry 128: input 0 of 1 inputs, 1 outputs; listed success
  entry 132 (p521/tapscript: SIGHASH_SINGLE without an output at its index): trailing byte 0x03; listed failure: Invalid P-521 signature hash type; its 132-byte prefix verifies as the SIGHASH_DEFAULT signature of input 0: True
  wrong verifier       touched  pass/fail changes  error string changes  detail
  unmasked/omit              0                  0                     0  -
  unmasked/zeros             0                  0                     0  -
  unmasked/sha_empty         0                  0                     0  -
  unmasked/none              0                  0                     0  -
  unmasked/one               0                  0                     0  -
  masked/omit                1                  0                     1  entry 132: failure: Invalid P-521 signature
  masked/zeros               1                  0                     1  entry 132: failure: Invalid P-521 signature
  masked/sha_empty           1                  0                     1  entry 132: failure: Invalid P-521 signature
  masked/none                1                  0                     1  entry 132: failure: Invalid P-521 signature
  masked/one                 1                  0                     1  entry 132: failure: Invalid P-521 signature
  SHRINCS entry 3 (c2/single: SIGHASH_SINGLE without an output at its index): trailing byte 0x03; listed failure: Invalid SHRINCS signature hash type. Unmasked wrong verifiers leave it unchanged (0x03 still fails at the bound); under masked ones the message is defined and the result rests on SHRINCS verification, not modelled here.

== Part A: proposed vectors
taproot check: entry 107's control block and leaf give output key 4f68a4eba4026a90..., parity 0; matches its prevout: True; control byte 0xc2 matches 0xc2|parity: True
new P-521 key 81dfd822e9ecd998... (secret from SHAKE256 of a fixed label); leaf <key> OP_CHECKSIG; same internal key, Merkle path, transaction and amounts as entry 107
SHRINCS entry: entry 3 with its trailing byte 0x03 changed to 0x83 (no new SHRINCS signature: the correct rule fails before verification, so it catches wrong verifiers only by the error string)

  verifier             new:zeros                                     new:none                                    
  correct              failure: Invalid P-521 signature hash type    failure: Invalid P-521 signature hash type  
  unmasked/omit        failure: Invalid P-521 signature              failure: Invalid P-521 signature            
  unmasked/zeros       success                                       failure: Invalid P-521 signature            
  unmasked/sha_empty   failure: Invalid P-521 signature              failure: Invalid P-521 signature            
  unmasked/none        failure: Invalid P-521 signature              success                                     
  unmasked/one         failure: Invalid P-521 signature              failure: Invalid P-521 signature            
  masked/omit          failure: Invalid P-521 signature              failure: Invalid P-521 signature            
  masked/zeros         success                                       failure: Invalid P-521 signature            
  masked/sha_empty     failure: Invalid P-521 signature              failure: Invalid P-521 signature            
  masked/none          failure: Invalid P-521 signature              success                                     
  masked/one           failure: Invalid P-521 signature              failure: Invalid P-521 signature            

wrote 3 entries to vectors.json
```
