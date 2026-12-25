---
id: FND-192584
type: finding
title: No 0xc2 vector or deterministic test pairs a 6,001-byte item with OP_CHECKMULTISIG(VERIFY)
summary: Committed 0xc2 vectors and deterministic tests keep 6,001-byte initial items separate from disabled OP_CHECKMULTISIG(VERIFY); the randomized unit test allows only OP_CHECKMULTISIG as an independent random choice and omits OP_CHECKMULTISIGVERIFY.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-23'
updated: '2026-12-23'
license: MIT
baseline: R4
task: TASK-949694
lease: LSE-224608
finding_type: vector-gap
claim: At the pinned commits, no committed 0xc2 vector and no deterministic pinned test supplies a 6,001-byte initial witness item together with a script that executes OP_CHECKMULTISIG or OP_CHECKMULTISIGVERIFY, so the required SCRIPT_ERR_PUSH_SIZE precedence over SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG is not pinned. The large-stack-item unit test's random_scripts includes 6,001 and OP_CHECKMULTISIG only as independent random choices and omits OP_CHECKMULTISIGVERIFY.
targets:
- COD-hashstone-pr7-tapscript-c2
- COD-hashstone-pr7-shared-stack
claimed_severity: low
severity_argument: A node or implementation that reordered the disabled-opcode check before the initial witness-item size check would diverge from the BIP's specified step order and return SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG instead of SCRIPT_ERR_PUSH_SIZE for a 6,001-byte initial item, while every committed vector and functional test would still pass. The case is wholly untested for OP_CHECKMULTISIGVERIFY.
assumptions:
- A committed vector is a JSON vector in a pinned file; a deterministic pinned test is committed functional or unit-test code, not a fuzz harness or randomized loop.
- The 6,001-byte item is an element of the initial witness stack (the script and control block are excluded), as defined at bip-tapscript-c2.md lines 100-103.
- The disabled-opcode rule for OP_CHECKMULTISIG and OP_CHECKMULTISIGVERIFY is inherited from BIP342 at bip-tapscript-c2.md line 125 and implemented at the script interpreter lines 1217-1220.
- The code and test corpus were read statically at pins on baseline R4; no node was rebuilt or run.
evidence: 'Pinned blobs checked with git hash-object: bip-tapscript-c2.md 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59; bip-tapscript-c2/test-vectors.json 0a57e3e2c891f327d31691cf13b0a9de43875a3f; the script interpreter 49112ff94aa1f95e4c4afdda35a0b3d1d7162330; interpreter.h f4d6ea0391e301f09bc3eb04680e8da3b3a525ab; the script-error source ccb6010a032cfc3b628d8ee3006440aa6297dcc0; pq_script_assets.json bbd10b27dfb115ee1d99ebb7a78e48ca36281e44; the large-stack-item unit test 4f3797fbca5c7a3d8903924486b6bd93447bdbe3; feature_tapscript_c2.py 7663202485a39eaaca42a053ce382aa869c32def; feature_p2mr.py c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0. Read the script interpreter lines 572-575, 1217-1220, 2032-2065: ExecuteWitnessScript scans OP_SUCCESSx (lines 2034-2049), checks initial stack count (line 2053), checks every initial item against MaxScriptElementSize (lines 2056-2060) and returns SCRIPT_ERR_PUSH_SIZE, then runs the script; EvalScriptImpl rejects both multisig opcodes for IsTapscript at lines
  1217-1220. interpreter.h lines 209-222 make TAPSCRIPT_C2 use the 6,000-byte limit and IsTapscript true for it; the script-error source lines 122-123 render SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG as ''OP_CHECKMULTISIG(VERIFY) is not available in tapscript''. Read feature_tapscript_c2.py: line 58 imports OP_CHECKMULTISIG only; line 308 defines the multisig leaf and line 466 exercises it with an empty stack; lines 454 and 456 submit 6,001-byte initial item and in-script push to drop/push_over leaves; line 464 has OP_SUCCESSx with a 6,001-byte item succeeding. Read feature_p2mr.py lines 305-317: the c2_drop leaf is tested with a 6,000-byte item (success) and a 6,001-byte item (ERR_PUSH_SIZE), with no multisig leaf. Read test-vectors.json and pq_script_assets.json: ran read-only python3 scan_relevant.py (saved scan_relevant.out), which parses witness stacks and disassembles leaf scripts in the vector files that carry explicit witness arrays (test-vectors.json and pq_script_assets.json); I inspected
  the transaction-based p2mr_spending.json and p2mr_script_vectors.json entries directly by count, comment, transaction length, and script bytes. In test-vectors.json (200 entries), only entry index 75 (line 77) contains 0xae/0xaf, with empty initial stack, script 000000ae, error SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG; the six >6,000-byte entries are indices 67, 69, 73, 85, 91, 150 (lines 69, 71, 75, 87, 93, 152), and none has 0xae/0xaf in its script; BOTH is empty. In pq_script_assets.json (168 entries), the same single multisig entry (lines 1577-1596, error text at line 1595) and five >6,000 entries (lines 1420-1440, 1460-1479, 1538-1557, 2767-2786, 3187-3208) remain disjoint; BOTH is empty. p2mr_spending.json (blob 77330a1c33e163eb81d6321660c29fd069db3720; 14 entries) has no multisig or >6,000-byte item; shrincsnet p2mr_script_vectors.json (blob 4e357b50574dc2e5c053ace195c1c0aa7d616b5c; 152 entries) has separate entries 86 (6,001-byte stack item, line 691), 88 (6,001-byte push, line 707),
  and 89 (OP_CHECKMULTISIG with a 532-character hex transaction, lines 715-719), with none combined; the older pq_script_assets.json copies at 99618baa (168 entries) and 229c3c2b (153 entries) also keep the sets disjoint. Read the large-stack-item unit test lines 162-206: OTHER_OPS at lines 169-172 lists OP_CHECKMULTISIG but not OP_CHECKMULTISIGVERIFY; SIZES at line 173 includes 6001; random_item line 177 reaches the 6001 slot only when m_rng.randrange(20) is zero; lines 188-193 choose stack items and OP_CHECKMULTISIG independently; lines 195-198 assert only SCRIPT_ERR_PUSH_SIZE whenever any initial item exceeds 6,000, so the script is never executed on that path. Read feature_taproot.py (blob b41792a60133fc4e964afec5553de601e759f343) lines 970-973 and 1053-1055: those disabled-opcode leaf cases use leaf version 0xc0 and do not pair a 6,001-byte item. Read the script-interpreter fuzz source (blob 61e3ddedc964fecc14a6772af2749d6b3fcd7d21) lines 19-71: it only calls SignatureHash for BASE/WITNESS_V0
  and CastToBool, with no witness-script execution.'
finder_confidence: 0.94
prior_art: GRV-120437 and GRV-122269 establish that the script interpreter lines 2058-2060 accept a 6,000-byte initial 0xc2 element and reject 6,001 with SCRIPT_ERR_PUSH_SIZE before script execution, but they do not test whether any committed vector or deterministic test pairs that rejection with OP_CHECKMULTISIG or OP_CHECKMULTISIGVERIFY; this check reads only the pinned test and vector corpus for that conjunction. FND-186986 records that feature_tapscript_c2.py does not exercise OP_CHECKMULTISIGVERIFY, but it does not address the precedence case when a 6,001-byte initial item is present or the committed vectors.
pins:
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 105-117
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L105-L117
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2.md
  blob: 5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59
  lines: 125-130
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L125-L130
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 69-77
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L69-L77
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 87-93
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L87-L93
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 152-152
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L152-L152
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1217-1220
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1217-L1220
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 2056-2060
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2056-L2060
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.h
  blob: f4d6ea0391e301f09bc3eb04680e8da3b3a525ab
  lines: 209-222
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.h#L209-L222
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/script_error.cpp
  blob: ccb6010a032cfc3b628d8ee3006440aa6297dcc0
  lines: 122-125
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script_error.cpp#L122-L125
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 58-58
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L58-L58
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 105-105
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L105-L105
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 300-312
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L300-L312
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 452-468
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L452-L468
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/large_stack_item_tests.cpp
  blob: 4f3797fbca5c7a3d8903924486b6bd93447bdbe3
  lines: 162-206
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/large_stack_item_tests.cpp#L162-L206
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 1420-1440
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1420-L1440
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 1460-1479
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1460-L1479
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 1538-1596
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L1538-L1596
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 2767-2786
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L2767-L2786
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 3187-3208
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L3187-L3208
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 305-317
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L305-L317
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/common/tests/data/p2mr_spending.json
  blob: 77330a1c33e163eb81d6321660c29fd069db3720
  lines: 1-1612
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_spending.json#L1-L1612
- pin: PIN-R4-net-node
  path: src/test/data/p2mr_script_vectors.json
  blob: 4e357b50574dc2e5c053ace195c1c0aa7d616b5c
  lines: 1-1218
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json#L1-L1218
links:
- type: about
  target: COD-hashstone-pr7-tapscript-c2
- type: cites
  target: GRV-120437
- type: cites
  target: GRV-122269
- type: cites
  target: FND-186986
---

# No 0xc2 vector or deterministic test pairs a 6,001-byte item with OP_CHECKMULTISIG(VERIFY)

## What the text says

bip-tapscript-c2.md lines 105-117 place the 6,000-byte initial stack limit before script execution, and line 125 inherits BIP342's rules without reinstating OP_CHECKMULTISIG or OP_CHECKMULTISIGVERIFY. The script interpreter, lines 2056-2060, returns SCRIPT_ERR_PUSH_SIZE for a 6,001-byte initial element before execution; lines 1217-1220 return SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG only on execution of either opcode.

## The issue

This concerns 0xc2 tests and vectors, not SHRINCS itself. No committed vector or deterministic pinned test places a 6,001-byte witness item and an executed OP_CHECKMULTISIG or OP_CHECKMULTISIGVERIFY in one spend. feature_tapscript_c2.py tests those conditions separately (lines 308, 454, 456, 466); test-vectors.json keeps them in separate rows. The large-stack-item unit test (lines 169-199) combines them only through independent random choices and omits OP_CHECKMULTISIGVERIFY.

## Does it matter

An implementation applying the disabled-opcode rejection before the initial element size check would return SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG instead of SCRIPT_ERR_PUSH_SIZE, while every committed vector and functional test would pass. The randomized unit test pairs them only by chance for OP_CHECKMULTISIG and never tests OP_CHECKMULTISIGVERIFY.

## What would fix it

Add a committed 0xc2 vector for each opcode and a functional-test case pairing a 6,001-byte witness item with a script executing either opcode, expecting SCRIPT_ERR_PUSH_SIZE.

## Words I introduce

None.

# Lead LSE-224608 — 6,001-byte item plus OP_CHECKMULTISIG(VERIFY) in 0xc2

Baseline R4. Pins checked:

- `PIN-EXT-ext-hashstone-bips`: bitcoin-hashstone/bips at `621d3bb8e3ccf8643a1313177a997361cb538d52`
- `PIN-EXT-ext-hashstone-rest`: bitcoin-hashstone/bitcoin at `b469e9c9409301429f46a1fbeda005df702e7ca0`
- `PIN-R4-net-node`: shrincsnet/bitcoin-dev at `d8b78453361927175ce9c3c4465bd9294659f26a`

The question is whether any pinned 0xc2 test or committed vector combines a
6,001-byte witness item with `OP_CHECKMULTISIG` or
`OP_CHECKMULTISIGVERIFY`, so that the initial-stack element-size check and the
disabled-opcode check would both be implicated in one spend.

## Result

No committed 0xc2 vector and no deterministic pinned test places a 6,001-byte
initial witness item and an executed `OP_CHECKMULTISIG` or
`OP_CHECKMULTISIGVERIFY` in one spend. They occur only separately:

- the 6,001-byte cases exercise a leaf that does not contain either opcode;
- the multisig cases have an empty or short initial stack;
- the randomized unit test can pair 6,001 with `OP_CHECKMULTISIG` only by
  independent random choices, never deterministically, and it never includes
  `OP_CHECKMULTISIGVERIFY` at all.

This is filed as a low-severity `vector-gap` against the 0xc2 / shared-stack
code nodes. The BIP ordering is unambiguous and the implementation matches it,
but the precedence is not pinned by any committed vector or deterministic test.

## Code path and ordering

Pins:

- `bip-tapscript-c2.md` (blob `5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59`)
  - lines 100-103 define the initial stack as the witness without the script,
    control block, and annex.
  - lines 105-117 specify the ordered validation steps: step 3 (lines 114-115)
    rejects an initial stack with more than 1,000 elements or any element larger
    than 6,000 bytes, before step 4 (line 116) executes the script.
  - line 125 states that execution follows BIP342's rules for tapscript with
    two modifications. The table at lines 127-130 modifies only the push-size
    limit and the `OP_CHECKSIG*` key/signature rules; it does not reinstate
    `OP_CHECKMULTISIG(VERIFY)`.
- The interpreter source under `src/script/` (blob
  `49112ff94aa1f95e4c4afdda35a0b3d1d7162330`)
  - `ExecuteWitnessScript` lines 2032-2065:
    - lines 2034-2049 scan for `OP_SUCCESSx` first and return success, which
      overrides element-size limits.
    - line 2053 rejects an initial stack with more than `MAX_STACK_SIZE`
      elements.
    - lines 2056-2060 loop over the initial stack and return
      `SCRIPT_ERR_PUSH_SIZE` for any element larger than
      `MaxScriptElementSize(sigversion)`.
    - lines 2062-2066 run the script afterwards.
  - `EvalScriptImpl` lines 1217-1220:
    - `OP_CHECKMULTISIG` and `OP_CHECKMULTISIGVERIFY` immediately return
      `SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG` when `IsTapscript(sigversion)`.
  - `EvalScriptImpl` lines 572-575 reject an in-script push larger than
    `MaxScriptElementSize` with `SCRIPT_ERR_PUSH_SIZE` before dispatching the
    opcode; this is independent of `fExec`.
- `src/script/interpreter.h` (blob
  `f4d6ea0391e301f09bc3eb04680e8da3b3a525ab`)
  - line 215 defines `SigVersion::TAPSCRIPT_C2 = 4`.
  - line 219 makes `IsTapscript` true for both `TAPSCRIPT` and `TAPSCRIPT_C2`.
  - line 222 makes `MaxScriptElementSize` return
    `MAX_TAPSCRIPT_C2_ELEMENT_SIZE` (6,000) only for `TAPSCRIPT_C2`, otherwise
    `MAX_SCRIPT_ELEMENT_SIZE` (520).
- The script-error source under `src/script/` (blob
  `ccb6010a032cfc3b628d8ee3006440aa6297dcc0`)
  - lines 122-123 define `SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG` as
    `OP_CHECKMULTISIG(VERIFY) is not available in tapscript`.

Consequence of the code order: for a 6,001-byte initial witness element,
`ExecuteWitnessScript` returns `SCRIPT_ERR_PUSH_SIZE` at lines 2058-2060 before
`EvalScriptImpl` is called, so an executed `OP_CHECKMULTISIG(VERIFY)` cannot be
the reported error for that spend. Conversely, in the multisig cases the
initial stack is small, so execution reaches line 1220 and the reported error is
`SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG`. The two checks cannot both be the
reported failure for the same initial item, but the lead asks whether any test
or committed vector exercises both conditions in one spend.

## Committed vectors

Read-only scan script: `scan_relevant.py` (output:
`scan_relevant.out`). It parses witness arrays, extracts the
script and initial stack, and disassembles push opcodes and `0xae`/`0xaf`.

### `bip-tapscript-c2/test-vectors.json`

Pin: `PIN-EXT-ext-hashstone-bips`; blob
`0a57e3e2c891f327d31691cf13b0a9de43875a3f`; 200 entries.

- Only one multisig entry: index 75, line 77, comment
  `c2/multisig: OP_CHECKMULTISIG is disabled`, initial stack empty, script
  `000000ae`, error `OP_CHECKMULTISIG(VERIFY) is not available in tapscript`.
- Six entries with >6,000-byte data:
  - index 67, line 69: `c2/drop: a 6001-byte witness element`, witness `[6001]`,
    script `7551`, error `Push value size limit exceeded`.
  - index 69, line 71: `c2/push_over: a 6001-byte push`, script
    `4d7117...`, error `Push value size limit exceeded`.
  - index 73, line 75: `c2/success_wins: OP_SUCCESS187 precedes the element
    limit`, witness `[6001]`, script `bb`, expected success.
  - index 85, line 87: `c2/drop: inactive: a 6001-byte witness element`,
    expected success.
  - index 91, line 93: `p2mr/c2_drop: a 6001-byte element in leaf version
    0xc2`, witness `[6001]`, script `7551`, error `Push value size limit
    exceeded`.
  - index 150, line 152: `c2/unexec_over: a 6001-byte push in an unexecuted
    branch`, script `00634d7117...`, error `Push value size limit exceeded`.
- None of these six scripts contains `0xae` or `0xaf`. The multisig entry
  contains no 6,001-byte item. The intersection is empty.

### `src/test/data/pq_script_assets.json`

Pin: `PIN-EXT-ext-hashstone-rest`; blob
`bbd10b27dfb115ee1d99ebb7a78e48ca36281e44`; 168 entries.

- Only one multisig entry: lines 1577-1596, comment at line 1584
  `c2/multisig: OP_CHECKMULTISIG is disabled`, script `000000ae`, error at line
  1595.
- Five entries with >6,000-byte data:
  - lines 1420-1440: index 67, `c2/drop: a 6001-byte witness element`
  - lines 1460-1479: index 69, `c2/push_over: a 6001-byte push`
  - lines 1538-1557: index 73, `c2/success_wins: OP_SUCCESS187 precedes the
    element limit`
  - lines 2767-2786: index 85, `c2/drop: inactive: a 6001-byte witness element`
  - lines 3187-3208: index 105, `p2mr/c2_drop: a 6001-byte element in leaf
    version 0xc2`
- The sets remain disjoint. Older copies at `99618baa` (168 entries) and
  `229c3c2b` (153 entries) also keep them disjoint; in the older copy the two
  >6,000-byte entries are `checkshrincs/drop` and `checkshrincs/push_over` and
  there is no multisig entry.

### Other pinned vector files

- `bip-0360/ref-impl/common/tests/data/p2mr_spending.json` (blob
  `77330a1c33e163eb81d6321660c29fd069db3720`; 14 entries): no multisig and no
  >6,000-byte item; the longest hex string is 10,172 characters, below the
  12,002 hex characters a 6,001-byte item would require.
- `src/test/data/p2mr_script_vectors.json` (shrincsnet, blob
  `d8b78453361927175ce9c3c4465bd9294659f26a`-pinned file; 152 entries):
  - entry 86, line 691, `stack element of 6001 bytes`, error `Push value size
    limit exceeded`;
  - entry 88, line 707, `push of 6001 bytes`, error `Push value size limit
    exceeded`;
  - entry 89, lines 715-719, `OP_CHECKMULTISIG`, error
    `OP_CHECKMULTISIG(VERIFY) is not available in tapscript`; its `tx` is only
    532 hex characters (266 bytes), so it cannot contain a 6,001-byte item.
  - No entry combines the conditions.

## Functional and unit tests

### `test/functional/feature_tapscript_c2.py`

Pin: `PIN-EXT-ext-hashstone-rest`; blob
`7663202485a39eaaca42a053ce382aa869c32def`; 490 lines.

- Line 58 imports `OP_CHECKMULTISIG` only; `OP_CHECKMULTISIGVERIFY` is never
  imported or emitted.
- Line 105 defines `ERR_MULTISIG = "OP_CHECKMULTISIG(VERIFY) is not available
  in tapscript"`.
- Line 308 defines the leaf `multisig` as
  `[OP_0, OP_0, OP_0, OP_CHECKMULTISIG]`.
- Line 454 submits a 6,001-byte initial item to the `drop` leaf
  (`[OP_DROP, OP_1]`), line 455 tests a 6,000-byte push, and line 456 submits a
  6,001-byte in-script push to `push_over`.
- Line 464 tests `success_wins` with a 6,001-byte witness item and script `bb`
  (`OP_SUCCESS187`), expecting success.
- Line 466 exercises `multisig` with an empty stack, expecting `ERR_MULTISIG`.
- No attempt combines a 6,001-byte stack item with the `multisig` leaf or with
  `OP_CHECKMULTISIGVERIFY`.

### `test/functional/feature_p2mr.py`

Pin: `PIN-EXT-ext-hashstone-rest`; blob
`c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0`.

- Lines 305-307 define `shrincs`, `c2_drop`, and `shrincs2` leaves.
- Line 316 tests `c2_drop` with a 6,000-byte item (success); line 317 tests it
  with a 6,001-byte item (`ERR_PUSH_SIZE`).
- There is no `OP_CHECKMULTISIG` or `OP_CHECKMULTISIGVERIFY` leaf.

### The large-stack-item unit test under `src/test/`

Pin: `PIN-EXT-ext-hashstone-rest`; blob
`4f3797fbca5c7a3d8903924486b6bd93447bdbe3`; 208 lines.

- Lines 32-33 enable `SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_TAPSCRIPT_C2`.
- `random_scripts` at lines 162-206:
  - `STACK_OPS` lines 165-168 do not include multisig opcodes.
  - `OTHER_OPS` lines 169-172 include `OP_CHECKMULTISIG` at line 172 but do
    not include `OP_CHECKMULTISIGVERIFY`.
  - `SIZES` line 173 includes 6001.
  - `random_item` line 177 picks the 6001 slot only when
    `m_rng.randrange(20)` is zero; the index is then selected from the full
    array (1/20 * 1/11 chance per generated item), not deterministically.
  - Lines 183-193 generate each iteration's initial stack items and script
    opcodes independently; `OP_CHECKMULTISIG` is only one of 20 choices in
    `OTHER_OPS`.
  - Lines 195-198 check that if any initial stack item exceeds 6,000,
    `Spend(stack, script)` returns `SCRIPT_ERR_PUSH_SIZE`, regardless of
    whether the random script contains `OP_CHECKMULTISIG`; the script is not
    executed on that path because `ExecuteWitnessScript` fails first.
- Thus the random test can include both conditions by chance, but it does not
  pin a deterministic combination, cannot exercise `OP_CHECKMULTISIGVERIFY`,
  and only asserts `SCRIPT_ERR_PUSH_SIZE` for every oversized initial stack.

### Other tests checked

- `test/functional/feature_taproot.py` (blob
  `b41792a60133fc4e964afec5553de601e759f343`) lines 970-973 and 1053-1055
  test `OP_CHECKMULTISIG` and `OP_CHECKMULTISIGVERIFY` disabled in tapscript
  (leaf version 0xc0), but with ordinary small stacks; no 6,001-byte item.
- `test/functional/p2p_segwit.py` (blob
  `f85518bb52af8da28c4af556b6e2faa06d601aec`) line 1861 uses
  `OP_CHECKMULTISIG` only in a legacy segwit witness script with no 0xc2
  context or 6,001-byte item.
- The script-test source under `src/test/` (blob
  `c5e716eabb322c20ac170a89c7de72d31771cde7`) uses `OP_CHECKMULTISIG`
  extensively for BASE/WITNESS_V0 scripts; no 0xc2 leaf or 6,001-byte initial
  item combination.
- The script-standard-test source under `src/test/` (blob
  `21bd925c6a2c4195981992a9e37a97952735cff4`) uses `OP_CHECKMULTISIG` only
  for standardness script recognition, not 0xc2 execution.
- `test/functional/feature_p521_tapscript.py` (blob
  `1c7121fdd89c2baf8be839a70de4957ffcd21a39`) tests P-521 keys/signatures in
  0xc2 leaves; no 6,001-byte item and no multisig opcode.
- The script-interpreter fuzz source under `src/test/fuzz/` (blob
  `61e3ddedc964fecc14a6772af2749d6b3fcd7d21`) lines 19-71 only invoke
  `SignatureHash` for BASE/WITNESS_V0 and `CastToBool`; no witness script
  execution and no committed inputs.

## Prior records

- `GRV-120437`: records that the initial 0xc2 stack check permits 6,000-byte
  elements and rejects 6,001-byte elements with `SCRIPT_ERR_PUSH_SIZE`; no
  finding. It does not address pairing that item with disabled multisig
  opcodes.
- `GRV-122269`: records consensus accepting up to 6,000-byte items in the
  initial 0xc2 stack (and the 5,778-byte relay cap), with 6,001 producing
  `PUSH_SIZE`; no combination with `OP_CHECKMULTISIG(VERIFY)`.
- `FND-186986`: records that `feature_tapscript_c2.py` does not exercise
  `OP_CHECKMULTISIGVERIFY` and similar 0xc2 cases. It does not address the
  precedence case when a 6,001-byte initial item is present or the committed
  vectors.

Difference: the prior records establish the element-size rule and the missing
separate opcode coverage, but none checks whether a committed vector or
deterministic pinned test puts a 6,001-byte item and an executed
`OP_CHECKMULTISIG(VERIFY)` in the same spend. This check does exactly that
conjunction over the pinned corpus.

## Verification limits

This was a static review of the pinned files plus a read-only Python scan of
the vector JSON. No node was rebuilt or run. The randomized unit test was not
executed because its seed and any particular draw would not produce a committed
vector; the source makes clear it can only sample `OP_CHECKMULTISIG` (never
`OP_CHECKMULTISIGVERIFY`) and never executes the script when the oversized
initial item is present.

## Reproduce

```sh
cd the work folder
python3 scan_relevant.py
python3 - <<'PY'
import json
p='PIN-R4-net-node src/test/data/p2mr_script_vectors.json'
d=json.load(open(p))
for i,e in enumerate(d):
    c=e.get('comment','')
    if '6001' in c or 'CHECKMULTISIG' in c.upper():
        print(i, c, len(e.get('tx','')))
PY
```


## Script scan_relevant.py

```python
import json, struct

def disasm(script):
    ops=[]; i=0; n=len(script)
    while i<n:
        op=script[i]; start=i; i+=1
        if op<=75:
            arg=script[i:i+op]; i+=op; ops.append((op,arg,start,None))
        elif op==0x4c:
            if i>=n: break
            l=script[i]; i+=1; arg=script[i:i+l]; i+=l; ops.append((op,arg,start,l))
        elif op==0x4d:
            l=struct.unpack('<H',script[i:i+2])[0]; i+=2; arg=script[i:i+l]; i+=l; ops.append((op,arg,start,l))
        elif op==0x4e:
            l=struct.unpack('<I',script[i:i+4])[0]; i+=4; arg=script[i:i+l]; i+=l; ops.append((op,arg,start,l))
        else:
            ops.append((op,None,start,None))
        if i>n: break
    return ops

paths=[
'pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json',
'pins/bitcoin-hashstone--bitcoin-b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json',
'pins/bitcoin-hashstone--bitcoin-99618baa373ec6071356d464ae70a91950b965db/src/test/data/pq_script_assets.json',
'pins/bitcoin-hashstone--bips-621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_spending.json',
'pins/shrincsnet--bitcoin-dev-d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json',
'pins/bitcoin-hashstone--bitcoin-229c3c2b3ffd91eaf25f9c2339451b49d7272f9a/src/test/data/pq_script_assets.json',
]
for path in paths:
    d=json.load(open(path))
    entries = d if isinstance(d,list) else []
    if isinstance(d,dict):
        for k in ('scriptPathSpending','invalidSpending'):
            v=d.get(k)
            if isinstance(v,list): entries += v
            elif isinstance(v,dict):
                for vv in v.values():
                    if isinstance(vv,list): entries+=vv
    print('\n===',path,'entries',len(entries))
    multi_entries=[]; big_entries=[]; both=[]
    for i,e in enumerate(entries):
        if not isinstance(e,dict): continue
        sec=e.get('success') or e.get('failure') or e
        witness=sec.get('witness') if isinstance(sec,dict) else None
        if witness is None: witness=e.get('witness')
        comment=e.get('comment','')
        if not isinstance(witness,list): continue
        ws=[bytes.fromhex(x) for x in witness]
        if len(ws)<2: continue
        body=ws[:-1] if (ws and len(ws[-1])>1 and ws[-1][0]==0x50) else ws
        if len(body)<2: continue
        control=body[-1]; script=body[-2]; init=body[:-2]
        ops=disasm(script)
        multi=[(hex(op),pos) for op,arg,pos,l in ops if op in (0xae,0xaf)]
        over=[len(x) for x in init if len(x)>6000]
        bigpush=[(hex(op),l,pos) for op,arg,pos,l in ops if arg is not None and len(arg)>6000]
        if multi: multi_entries.append((i,comment,e.get('error'),script.hex(),multi,[len(x) for x in init],e.get('flags')))
        if over: big_entries.append((i,comment,e.get('error'),'witness',over,script.hex(),len(script)))
        if bigpush: big_entries.append((i,comment,e.get('error'),'push',bigpush,script.hex(),len(script)))
        if multi and (over or bigpush): both.append((i,comment))
    print('  multisig entries:',len(multi_entries))
    for x in multi_entries: print('   M',x[0],repr(x[1]),'err=',x[2],'script=',x[3],'multi=',x[4],'initlens=',x[5])
    print('  big(>6000) entries:',len(big_entries))
    for x in big_entries: print('   B',x[0],repr(x[1]),x[2],x[3],x[4],'script=',x[5][:60])
    print('  BOTH:',both)
```
