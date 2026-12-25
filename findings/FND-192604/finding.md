---
id: FND-192604
type: finding
title: No functional test asserts the mempool reject reason at the boundary tip
summary: At the checked commit, feature_p521_tapscript.py submits a garbage P-521 0xc2 spend only in blocks at H-1 and H, while its only testmempoolaccept calls are far below H and while fully active. No functional test asserts the H-1 mempool refusal, so a one-block flag-boundary regression passes.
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
task: TASK-949719
lease: LSE-224629
finding_type: vector-gap
claim: At bitcoin-hashstone/bitcoin commit b469e9c9409301429f46a1fbeda005df702e7ca0, feature_p521_tapscript.py calls testmempoolaccept only at line 326 (deployment long active) and line 347 (at least 997 blocks below the activation height), and test_activation (lines 351-370) submits the garbage-signature 0xc2 spend only in blocks at H-1 and H. No pinned functional test offers a 0xc2 spend to the mempool at tip H-1 or asserts that its reject reason is 'Invalid P-521 signature size' rather than 'Taproot version reserved for soft-fork upgrades'.
targets:
- COD-hashstone-pr7-tapscript-c2
- COD-hashstone-pr7-shared-stack
- COD-hashstone-pr7-policy-deployment
claimed_severity: informational
assumptions:
- Evaluation assumes bitcoin-hashstone/bitcoin PR 6 and PR 7 are merged together as the task states; all cited code is at b469e9c9409301429f46a1fbeda005df702e7ca0 (PIN-EXT-ext-hashstone-rest), blobs recomputed with git blob sha1.
- The spend at issue is a standard one-input, one-output P2TR 0xc2 spend with a 66-byte P-521 key and a three-byte non-empty signature, as built at feature_p521_tapscript.py lines 361-362; the default standard mempool path (require_standard=true) applies.
- Static source reading plus a Python source-derived model; no node, unit test or functional test was built or executed.
- The functional-test scan covered all 339 Python files under test/functional in the pinned checkout, but only the functional tests listed in sources.txt are cited.
evidence: 'Blobs recomputed with git blob sha1 and checked by check_boundary_mempool.py (python3 check_boundary_mempool.py). The exact pinned paths are in the pins array; prose refers to them by pin index. pins[0] (test/functional/feature_p521_tapscript.py, blob 1c7121fdd89c2baf8be839a70de4957ffcd21a39), lines 167-181: block_submit calls submitblock. pins[1], lines 318-335: test_relay calls testmempoolaccept at L326 only for allowed cases while HashstoneHeight=1 makes the deployment active. pins[2], lines 337-349: test_inactive calls testmempoolaccept at L347 and asserts ERR_LEAF_VERSION at L348. pins[3], lines 351-370: test_activation has no testmempoolaccept; L363 block-submits garbage at h-1 accepted; L368 block-submits garbage at h and asserts ERR_SIZE; L369-370 block-submits valid signature accepted. pins[4], lines 383-392: L389 sets activation to current+1000 before test_inactive; test_activation computes h = count+2 after fund_unchecked. Arithmetic from those lines: test_inactive''s
  two testmempoolaccept tips are at least 997 blocks below the activation height set at L389; test_activation''s tip is h-1 after L363 and the next test action is the block submission at L368, with no mempool call in between. pins[5] (validation implementation, blob 616cda9f587e724789f6bfb419216575eb89798f), L1128 selects standard flags when require_standard; L1130-1135 states that until a deployment is active for the next block its script rules stay unknown to the mempool; L1136 clears SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_TAPSCRIPT_C2 only when !DeploymentActiveAfter(tip). pins[6], L2370-2371 sets both consensus flags only when DeploymentActiveAt(block_index). pins[7] (consensus parameters, blob 2df69c122c84b2d0b898918aa93ef6c407c9743f), L151-168 maps DEPLOYMENT_HASHSTONE to HashstoneHeight, the height restarted in pins[3]. pins[8] (interpreter implementation, blob 49112ff94aa1f95e4c4afdda35a0b3d1d7162330), L2138 dispatches leaf 0xc2 when SCRIPT_VERIFY_TAPSCRIPT_C2 is set, L2140 returns the
  discourage error when it is not, L2142-2143 accepts an unexecuted future leaf; pins[9], L1889 rejects any signature whose size is neither 132 nor 133 with SCRIPT_ERR_P521_SIG_SIZE. pins[10] and pins[11] (script-error strings, blob ccb6010a032cfc3b628d8ee3006440aa6297dcc0), L77 returns ''Taproot version reserved for soft-fork upgrades'' and L111 returns ''Invalid P-521 signature size''. pins[12] (policy flags header, blob 6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d), L109-110 includes SCRIPT_VERIFY_TAPSCRIPT_C2 in mandatory flags and L129 includes SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION. pins[13] (regtest chain parameters, blob 3d2a484d6c531e174a2663c1d69152661c9b8871), L605 sets regtest HashstoneHeight=1. Other pinned hashstone activation tests: pins[14] (test/functional/feature_p2mr.py blob c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0) L282-291 and pins[15] (test/functional/feature_tapscript_c2.py blob 7663202485a39eaaca42a053ce382aa869c32def) L480-486 both restart with hashstone@100000
  and are far from a boundary tip. The 339-file scan found -testactivationheight=hashstone only in feature_p521_tapscript.py (L352 docstring, L358 dynamic h, L389 dynamic +1000), feature_p2mr.py (L282 100000) and feature_tapscript_c2.py (L481 100000); no such line also calls testmempoolaccept. Source-derived model: at tip H-2 mempool returns ''Taproot version reserved for soft-fork upgrades'', block H-2 (and block H-1) accepts unexecuted; at tip H-1 mempool returns ''Invalid P-521 signature size'', block H returns ''Invalid P-521 signature size''. No test asserts the tip H-1 mempool result.'
finder_confidence: 0.95
prior_art: 'GRV-120325 checked feature_p521_tapscript.py''s activation heights and derived the H-1 mempool reject reason from source, explicitly recording that it was not observed and raising this follow-up. GRV-120294 mapped the file''s mempool calls to test_relay and test_inactive and left open whether any other test or boundary assertion exists. GRV-123294 noted that test_activation has no testmempoolaccept at H-1 and opened a follow-up asking whether any functional test checks 0xc2 mempool rejection at tip H-1. GRV-123385 scanned the functional suite for 0xc2 witness use, not for the H-1 mempool reject reason. This check answers that open question: the 339-file scan shows no test sets an activation height H and calls testmempoolaccept at tip H-1, and the source model confirms the expected reject reason and that a one-block flag shift is untested.'
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 167-181
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L167-L181
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 318-335
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L318-L335
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 337-349
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L337-L349
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 351-370
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L351-L370
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 383-392
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L383-L392
- pin: PIN-EXT-ext-hashstone-rest
  path: src/validation.cpp
  blob: 616cda9f587e724789f6bfb419216575eb89798f
  lines: 1128-1147
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/validation.cpp#L1128-L1147
- pin: PIN-EXT-ext-hashstone-rest
  path: src/validation.cpp
  blob: 616cda9f587e724789f6bfb419216575eb89798f
  lines: 2369-2372
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/validation.cpp#L2369-L2372
- pin: PIN-EXT-ext-hashstone-rest
  path: src/consensus/params.h
  blob: 2df69c122c84b2d0b898918aa93ef6c407c9743f
  lines: 151-168
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/consensus/params.h#L151-L168
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 2133-2147
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2133-L2147
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 1883-1902
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L1883-L1902
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/script_error.cpp
  blob: ccb6010a032cfc3b628d8ee3006440aa6297dcc0
  lines: 76-77
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script_error.cpp#L76-L77
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/script_error.cpp
  blob: ccb6010a032cfc3b628d8ee3006440aa6297dcc0
  lines: 110-111
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/script_error.cpp#L110-L111
- pin: PIN-EXT-ext-hashstone-rest
  path: src/policy/policy.h
  blob: 6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d
  lines: 102-131
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/policy/policy.h#L102-L131
- pin: PIN-EXT-ext-hashstone-rest
  path: src/kernel/chainparams.cpp
  blob: 3d2a484d6c531e174a2663c1d69152661c9b8871
  lines: 605-605
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/kernel/chainparams.cpp#L605-L605
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 282-291
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L282-L291
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 480-486
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L480-L486
links:
- type: about
  target: COD-hashstone-pr7-tapscript-c2
- type: cites
  target: GRV-120325
- type: cites
  target: GRV-120294
- type: cites
  target: GRV-123294
- type: cites
  target: GRV-123385
---

# No functional test asserts the mempool reject reason at the boundary tip

## What the text says

feature_p521_tapscript.py, lines 351-370, submits a leaf-version-0xc2 P-521 spend with a three-byte garbage signature in blocks at H-1 and H. At H the block is rejected with 'Invalid P-521 signature size' (the script-error strings at pins[11], lines 110-111). PolicyScriptChecks, the validation implementation at pins[5], lines 1128-1136, stops clearing SCRIPT_VERIFY_TAPSCRIPT_C2 when the next block is at the activation height, so at tip H-1 the mempool should reject the same spend with that size error.

## The issue

This is about the Bitcoin Hashstone node test suite, not the SHRINCS scheme. In feature_p521_tapscript.py the only testmempoolaccept calls are line 326, with the deployment long active, and line 347, at least 997 blocks below the activation height set at line 389. test_activation (lines 351-370) submits the garbage spend only in blocks at H-1 and H and never calls testmempoolaccept at tip H-1. The other hashstone activation tests use height 100000, and none asserts the H-1 rejection.

## Does it matter

A one-block shift of the script-flag boundary would change that rejection without any functional test failing, leaving the one height where block and mempool policy differ untested.

## What would fix it

Add testmempoolaccept at tip H-1 in test_activation for the same garbage spend, assert 'Invalid P-521 signature size', and add the matching assertion at H-2 for 'Taproot version reserved for soft-fork upgrades'.

## Words I introduce

Boundary tip: the chain tip at height H-1 when the deployment activates at height H. Flag clearing: removing SCRIPT_VERIFY_TAPSCRIPT_C2 at pins[5], line 1136.

# LSE-224629 / TASK-949719 — boundary tip H-1 mempool assertion

## Question

Is `testmempoolaccept` asserted for a 0xc2 spend at the boundary tip H-1?
The lead asks whether any functional test asserts the mempool reject reason at the one
height where the block at H-1 leaves a 0xc2 leaf unexecuted but the mempool validates
for the activating block H.

## Answer

**No.** At `bitcoin-hashstone/bitcoin` commit
`b469e9c9409301429f46a1fbeda005df702e7ca0` (`PIN-EXT-ext-hashstone-rest`), no pinned
functional test offers a 0xc2 spend to `testmempoolaccept` at tip H-1 or asserts that its
reject reason is `Invalid P-521 signature size`.

The property the lead derives from source holds: at tip H-1 the mempool would reject the
garbage 0xc2 P-521 spend with `Invalid P-521 signature size` (not `Taproot version
reserved for soft-fork upgrades`). The gap is test coverage at that boundary: a one-block
shift in the `PolicyScriptChecks` flag mask would not be caught.

This is filed as a `vector-gap` finding, informational.

## Source chain (all blobs recomputed with git blob sha1)

The exact pinned paths are spelled in the `pins` array of `answer.json`; the table below
identifies them by pin index. All files are at `PIN-EXT-ext-hashstone-rest`
(`b469e9c94093`).

| Pin | Blob | Lines | Point |
| --- | --- | --- | --- |
| pins[0], pins[1], pins[2], pins[3], pins[4] | `1c7121fdd89c2baf8be839a70de4957ffcd21a39` | 167-181, 318-335, 337-349, 351-370, 383-392 | `feature_p521_tapscript.py`: `block_submit`, `test_relay`, `test_inactive`, `test_activation`, `run_test` |
| pins[5], pins[6] | `616cda9f587e724789f6bfb419216575eb89798f` | 1128-1147, 2369-2372 | `PolicyScriptChecks`: standard flag choice L1128; deployment comment L1130-1135; mask L1136; `GetBlockScriptFlags` L2370-2371 |
| pins[7] | `2df69c122c84b2d0b898918aa93ef6c407c9743f` | 151-168 | `DeploymentHeight`: `DEPLOYMENT_HASHSTONE` returns `HashstoneHeight` |
| pins[8], pins[9] | `49112ff94aa1f95e4c4afdda35a0b3d1d7162330` | 2133-2147, 1883-1902 | `ExecuteTapleaf`: L2138 C2 branch bounded by flag; L2140 discourage; L2142-2143 unexecuted success; `CheckP521Signature` L1889 rejects sizes other than 132/133 with `SCRIPT_ERR_P521_SIG_SIZE` |
| pins[10], pins[11] | `ccb6010a032cfc3b628d8ee3006440aa6297dcc0` | 76-77, 110-111 | strings for reserved taproot version and invalid P-521 signature size |
| pins[12] | `6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d` | 102-131 | standard flags include C2 (L109-110) and discourage (L129) |
| pins[13] | `3d2a484d6c531e174a2663c1d69152661c9b8871` | 605 | regtest `HashstoneHeight = 1` |
| pins[14] | `c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0` | 282-291 | `feature_p2mr.py` inactive test uses `hashstone@100000` |
| pins[15] | `7663202485a39eaaca42a053ce382aa869c32def` | 480-486 | `feature_tapscript_c2.py` inactive test uses `hashstone@100000` |

### Height arithmetic in `feature_p521_tapscript.py`

- `run_test` L389 restarts with `hashstone@{count+1000}` before `test_inactive`.
- `test_inactive` calls `fund_unchecked(case, 2)`: `send_to` plus one generated block,
  then `block_submit` adds one split block. Its first `testmempoolaccept` at L347 is at
  tip `c0+2`, at least 998 blocks below the activation height; after the accompanying
  block submission the second call is at `c0+3`, at least 997 below. The script summary
  uses the conservative bound "at least 997 below". Both are far from H-1.
- `test_activation` calls `fund_unchecked(case, 2)` (two more blocks), then
  `h = getblockcount() + 2`, restarts with `hashstone@h`, and submits the garbage spend
  in a block at `h-1` (L363, accepted). At that point the tip is `h-1`. The next action
  is L368, a block submission at height `h` (rejected with `ERR_SIZE`); no
  `testmempoolaccept` call occurs while the tip is `h-1`.

### Expected reject reason at tip H-1

1. `PolicyScriptChecks` (pins[5], L1128) uses `STANDARD_SCRIPT_VERIFY_FLAGS`,
   which includes `SCRIPT_VERIFY_TAPSCRIPT_C2` and
   `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION` (pins[12], L109-110, L129).
2. At tip `H-1`, the next block is at the activation height `H`, so the deployment is
   active for the next block as the pinned comment at pins[5] L1130-1135 describes, and
   L1136 does **not** clear `SCRIPT_VERIFY_TAPSCRIPT_C2`. The activation height is
   `HashstoneHeight`, which pins[7] L164-165 returns for `DEPLOYMENT_HASHSTONE`.
3. `ExecuteTapleaf` (pins[8], L2138) therefore enters
   `SigVersion::TAPSCRIPT_C2` for the 0xc2 leaf, before the discouragement branch at
   L2140.
4. The garbage signature is 3 bytes. `EvalChecksigTapscript` routes a 66-byte key with a
   non-empty signature to `CheckP521Signature` (L408-411); pins[9] L1889 rejects sizes
   other than 132/133 with `SCRIPT_ERR_P521_SIG_SIZE`, whose string is
   `Invalid P-521 signature size` (pins[11], L110-111).
5. At tip H-2 the mask clears the flag and the mempool rejects with
   `Taproot version reserved for soft-fork upgrades` (pins[10], L76-77); at block H-1
   the consensus flags omit C2 and permit the unexecuted leaf (pins[8], L2142-2143); at
   block H the consensus flags include C2 and reject with `ERR_SIZE`.

The lead's derived reject reason is therefore correct; it is simply not observed by any
test.

## Functional-test coverage audit

A scan of all 339 Python files under `test/functional` in the pinned checkout found
`-testactivationheight=hashstone` only in:

- `feature_p521_tapscript.py` L352 (docstring), L358 (dynamic `h`), L389 (dynamic
  `count+1000`);
- `feature_p2mr.py` L282 (`hashstone@100000`);
- `feature_tapscript_c2.py` L481 (`hashstone@100000`).

No `testactivationheight=hashstone` line also calls `testmempoolaccept`. Within
`feature_p521_tapscript.py`, `testmempoolaccept` occurs only at L326 (test_relay, active
deployment) and L347 (test_inactive, far below H). The only mempool call in the fixed
height tests is far from activation. `rpc_blockchain.py` L226 only checks the
`getdeploymentinfo` expectation for hashstone (height 1, active); it does not spend a
0xc2 output.

Thus no functional test combines tip H-1 with `testmempoolaccept` or asserts the
`Invalid P-521 signature size` rejection at that tip.

## Why a coverage gap rather than an implementation defect

The code itself implements the expected behavior at H-2, H-1 and H by source reading.
The defect reported here is that the functional suite omits the boundary assertion:
`test_activation` jumps from the block at H-1 directly to block H, and all other 0xc2
mempool reject assertions are at non-boundary heights. A regression that masks the flag
one block too long (or too short) would change the H-1 mempool reject reason without
failing `test_inactive` (far below H), `test_relay` (active), or `test_activation`
(block-only at H-1/H). This matches the vector-gap finding class and is informational.

## Limits

- Static source reading plus a source-derived Python model; no C++ node was built or run
  and no functional test was executed.
- The functional-test scan used the 339 Python files present in the pinned checkout; only
  the functional tests listed in `sources.txt` are cited in `answer.json`.
- The reject reason at H-1 is derived from the pinned flag and interpreter lines, not
  observed from a live `testmempoolaccept` call.

## Prior records

- **GRV-120325** derived the pre-activation vs post-activation behavior and the H-1
  mempool reject reason from source, explicitly stated the H-1 reject reason was derived
  not observed, and opened this question as its first follow-up.
- **GRV-120294** mapped `feature_p521_tapscript.py`'s mempool policy calls to
  `test_relay` (L318-335) and `test_inactive` (L347-348), and did not assert an H-1
  boundary test.
- **GRV-123294** noted that `test_activation` block-submits at H-1 without a
  `testmempoolaccept` call and opened a follow-up asking whether any pinned functional
  test checks 0xc2 mempool rejection at tip H-1.
- **GRV-123385** scanned all functional tests for 0xc2 witness use (including the
  1,001-element case) but did not examine the H-1 mempool reject reason.
- **FND-176330** is the analogous finding on the R4 net-node pin for a valid 0xc2
  SHRINCS spend at `ACTIVATION_HEIGHT - 1`; this record covers the hashstone PR 7 P-521
  garbage-signature path and its mempool reject reason.

## Reproducer

`check_boundary_mempool.py` in this work folder re-checks all cited blobs and line
anchors, scans all 339 functional Python files, and prints the H-2/H-1/H model. It also
checks the local deployment-status header to model the boundary; that header is not a
listed pin and is not cited in `answer.json`.

```
verified 13 pinned blobs
source anchors OK
feature_p521_tapscript.py: testmempoolaccept only at L326 (active) and L347 (>=997 blocks below H0)
feature_p521_tapscript.py: test_activation L351-370 has zero testmempoolaccept calls
feature_p521_tapscript.py: at tip h-1, L363 block_submit advances tip; L368 submits block h with no mempool call
scanned 339 test/functional Python files
hashstone activation-height sites:
  ('test/functional/feature_p2mr.py', 282, ... hashstone@100000 ...)
  ('test/functional/feature_p521_tapscript.py', 352, ... docstring ...)
  ('test/functional/feature_p521_tapscript.py', 358, ... dynamic h ...)
  ('test/functional/feature_p521_tapscript.py', 389, ... count+1000 ...)
  ('test/functional/feature_tapscript_c2.py', 481, ... hashstone@100000 ...)
testmempoolaccept call sites in feature_p521_tapscript.py:
  L326, L347
height/tip model (garbage 3-byte signature in 0xc2 P-521 leaf):
tip=98: mempool='Taproot version reserved for soft-fork upgrades'; next-block(height 99)='accepted (0xc2 leaf unexecuted)'
tip=99: mempool='Invalid P-521 signature size'; next-block(height 100)='Invalid P-521 signature size'
tip=100: mempool='Invalid P-521 signature size'; next-block(height 101)='Invalid P-521 signature size'
RESULT: at tip H-1 mempool rejects with 'Invalid P-521 signature size' while block H-1 accepts;
        no pinned functional test asserts that mempool reject reason.
```


The agent wrote check_boundary_mempool.py (8341 characters) as well. That is too long to carry here, so what it establishes is stated above instead.
