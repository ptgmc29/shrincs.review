---
id: FND-204980
type: finding
title: No directed test runs a one-element P2MR or 0x50-led witness through relay policy
summary: At the reviewed node commit, the one-element P2MR case runs only in a block and a script vector, never through relay policy; no test gives P2MR or Taproot one witness element starting with 0x50. No listed fuzz target calls the policy check, and none asserts its result.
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
task: TASK-957878
lease: LSE-240160
finding_type: vector-gap
claim: At bitcoin-hashstone/bitcoin b469e9c94093 (PIN-EXT-ext-hashstone-rest), no listed unit, functional or fuzz test calls IsWitnessStandard on a P2MR input whose witness has exactly one element, and no listed test gives a P2MR or Taproot input a one-element witness whose element begins with 0x50. feature_p2mr.py L244-254 submit the one-element P2MR case only through block_submit, its relay checks L262-280 all carry script and control block, and the fuzz files listed for the pin never call IsWitnessStandard; a policy mutation that rejected one-element P2MR or treated a lone 0x50 element as an annex is not caught by any directed test.
targets:
- SPC-net-node-p2mr-limits
- COD-hashstone-pr7-p2mr-witness
claimed_severity: informational
assumptions:
- Static reading at PIN-EXT-ext-hashstone-rest (bitcoin-hashstone/bitcoin b469e9c9409301429f46a1fbeda005df702e7ca0) and PIN-EXT-ext-hashstone-bips (bitcoin-hashstone/bips 621d3bb8e3ccf8643a1313177a997361cb538d52); nothing was built or executed.
- A test covers the policy/consensus split only if it sends a P2MR input with exactly one witness element through the relay-policy path and checks the result or reject reason; block submission and VerifyScript alone exercise consensus only.
- The 93 files listed under PIN-EXT-ext-hashstone-rest are the cited pin surface; src/test/fuzz/transaction.cpp and src/test/fuzz/coins_view.cpp are outside that list and are discussed only as the two call sites found at the same commit.
- A one-element witness starting with 0x50 is a potential key-path signature for Taproot (interpreter.cpp lines 2193-2207) and is rejected by consensus for P2MR before any annex interpretation (BIP 360 lines 224-227).
evidence: 'Read at PIN-EXT-ext-hashstone-rest b469e9c9; blobs recomputed with git hash-object. policy.cpp (01237ac2) L268-365: L277 skips empty witnesses; L329-330 set taproot and p2mr for 32-byte v1/v2 non-P2SH programs; L335-340 read the last element and apply the annex rejection only when stack.size() >= 2; L341-354 handle two or more elements; L355-357 handle exactly one element with the comment ''Taproot key path spend (1 stack element after removing optional annex) (no policy rules apply; for P2MR it is invalid by consensus rules)''. interpreter.cpp (49112ff9) L2222-2237: consensus for P2MR rejects stack size 0 at L2225, stack size < 2 at L2226, exactly two ending in 0x50 at L2227-2229, and treats 0x50 as annex only at three or more. policy.h (6c8fcf0c) L168 says IsWitnessStandard enforces ''a maximum stack item size limit and no annexes for tapscript spends''.


  Requirement quoted: BIP 360 (7f8ab5f1) L224 ''Fail if the witness stack does not have two or more elements.''; L225 ''Fail if the witness stack has exactly two elements and the first byte of the last element is 0x50.''; L226-227 allow an annex only ''If there are at least three witness elements'' and require at least two elements left. interpreter.cpp (49112ff9) L2193 removes an annex only when ''stack.size() >= 2'' and the last element starts 0x50, and L2202-2207 interpret the single remaining element as the key path signature. For the one-element P2MR rejection reason, BIP 360 names no error code; only the policy.cpp L355-357 comment states that policy applies no rule and leaves P2MR to consensus.


  Existing tests examined: feature_p2mr.py (c1fc6617) block_submit L121-136 uses submitblock; L244-254 cover [], [control], [control, 0x50] and [script, empty control] in blocks only, and add them to the asset dump; relay L262-280 builds stack as make_stack + [script, control] + optional annex, so all relay cases have at least two elements, and testmempoolaccept is called only L271, 274, 278, 280. pq_script_assets.json (bbd10b27) L6458-6496 has the same four p2mr/short rows, with the one-element witness c5690f... not 0x50 and the two-element case ending 0x50; pq_script_assets_tests.cpp (be665dc9) L49-62, 81-120 runs only VerifyScript across flag combinations, never IsWitnessStandard. large_stack_item_tests.cpp (4f3797fb) L50-67 calls VerifyScript only. script_standard_tests.cpp (21bd925c) L125-128 and transaction_tests.cpp (dd08046e) L1109-1113 call Solver only. feature_taproot.py (b41792a6) L337-350 builds a key-path witness as [signature] + optional annex, and L743-753 sets standard=False
  for annex spends; key-path spends without annex have one random signature that is not directed to start 0x50, and annex spends have two elements. feature_p521_tapscript.py (1c7121fd) L304-315 appends ANNEX to script-path stacks, three or more elements. feature_tapscript_c2.py (76632024) L216-226 always appends script and control block and builds Taproot outputs only. The three listed fuzz targets script.cpp (51bfc94d), script_flags.cpp (1fcdfc0d) and script_interpreter.cpp (61e3dded) never call IsWitnessStandard; grep of the listed test tree finds no call. Scans of pq_script_assets.json (168 rows), bip-tapscript-c2/test-vectors.json (200 rows) and p2mr_spending.json (invalidSpending, including L1500-1512 and L1514-1525) find no one-element witness starting with 0x50; p2mr_spend_single_witness_element has one element starting 20da9e2f and p2mr_spend_two_elements_ending_in_annex has two elements ending 5078.


  Outside the 93-file pin list, at the same commit: src/test/fuzz/transaction.cpp (a903a6c4) L90-92 calls IsWitnessStandard with an empty CCoinsViewCache whose backend is CoinsViewEmpty::Get(); AccessCoin yields the default spent coin with an empty scriptPubKey, so policy.cpp L308 returns false before the P2MR branch for every non-empty witness. src/test/fuzz/coins_view.cpp (dd362b45) L213-235 deserializes random outpoints, coins and transactions and L359-360 calls IsWitnessStandard on them, discarding the result; reaching a P2MR one-element witness requires aligning a random coin whose scriptPubKey is exactly 52 20 <32 bytes> with the input prevout and gives no assertion even if reached. For comparison at PIN-R4-net-node (shrincsnet/bitcoin-dev d8b78453), feature_p2mr.py (3e9387ac) L552-558 with check_invalid L196-199 does send one-element and two-element-annex P2MR witnesses through both sendrawtransaction and generateblock expecting the consensus error; that older test has no 0x50-leading
  one-element case either and is absent from PR 7''s rewritten feature_p2mr.py.


  Wrong implementations checked: (a) dropping stack.size() >= 2 from the annex test at policy.cpp L337 so a single 0x50-leading element is rejected as nonstandard: feature_taproot''s key-path spends have one random signature and no directed 0x50-leading vector, so no directed check fails, while a valid Taproot key-path signature beginning 0x50 would be refused relay although consensus accepts it (interpreter.cpp L2193, L2202-2207). (b) changing the one-element branch at L355-357 to reject p2mr as nonstandard: feature_p2mr L244-254 use blocks, all relay cases use two or more elements, asset vectors use VerifyScript only, so no directed check fails; only the reject reason changes because consensus refuses the spend at interpreter.cpp L2226. The nearby mutation that removes or weakens the size>=2 annex test for two elements (to size>=3) is caught by feature_taproot L743-753 key-path-plus-annex two-element spends marked standard=False; the size==1 lower boundary is not. Commands: grep -rn ''IsWitnessStandard''
  src/test test/functional; grep -rn ''ANNEX_TAG|0x50'' test/functional; Python JSON scans of the three vector files; git hash-object on all cited files.'
finder_confidence: 0.9
prior_art: FND-065286 covers signature-cache re-verification after a policy rejection in the node (baseline R1), not the witness-size path of IsWitnessStandard; this check is about test coverage of the one-element branch in the PR 7 tree. GRV-132279 settles that policy.cpp L337 guards the annex check with stack.size() >= 2 and that the size-0 branch is dead, but it does not ask whether any test exercises the size-1 branch, the single 0x50-led element, or the policy/consensus split; this record locates that missing coverage. FND-186596 and FND-197783 cover P2MR relay limits on 0xc2 items and witness totals, FND-187427 covers missing 0xc2 annex vectors, and FND-038834 covers the consensus annex precondition at stack size 2; all leave the one-element policy boundary unpinned.
pins:
- pin: PIN-EXT-ext-hashstone-rest
  path: src/policy/policy.cpp
  blob: 01237ac2bc6fff7d49be3bd63947d9928ef50ec7
  lines: 268-365
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/policy/policy.cpp#L268-L365
- pin: PIN-EXT-ext-hashstone-rest
  path: src/script/interpreter.cpp
  blob: 49112ff94aa1f95e4c4afdda35a0b3d1d7162330
  lines: 2222-2237
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2222-L2237
- pin: PIN-EXT-ext-hashstone-rest
  path: src/policy/policy.h
  blob: 6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d
  lines: 163-170
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/policy/policy.h#L163-L170
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p2mr.py
  blob: c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0
  lines: 244-280
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L244-L280
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_taproot.py
  blob: b41792a60133fc4e964afec5553de601e759f343
  lines: 337-350
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_taproot.py#L337-L350
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_taproot.py
  blob: b41792a60133fc4e964afec5553de601e759f343
  lines: 743-753
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_taproot.py#L743-L753
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_p521_tapscript.py
  blob: 1c7121fdd89c2baf8be839a70de4957ffcd21a39
  lines: 304-315
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p521_tapscript.py#L304-L315
- pin: PIN-EXT-ext-hashstone-rest
  path: test/functional/feature_tapscript_c2.py
  blob: 7663202485a39eaaca42a053ce382aa869c32def
  lines: 216-226
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_tapscript_c2.py#L216-L226
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/data/pq_script_assets.json
  blob: bbd10b27dfb115ee1d99ebb7a78e48ca36281e44
  lines: 6458-6496
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/data/pq_script_assets.json#L6458-L6496
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/pq_script_assets_tests.cpp
  blob: be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c
  lines: 49-62
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/pq_script_assets_tests.cpp#L49-L62
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/fuzz/script_interpreter.cpp
  blob: 61e3ddedc964fecc14a6772af2749d6b3fcd7d21
  lines: 19-48
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/fuzz/script_interpreter.cpp#L19-L48
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/large_stack_item_tests.cpp
  blob: 4f3797fbca5c7a3d8903924486b6bd93447bdbe3
  lines: 50-67
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/large_stack_item_tests.cpp#L50-L67
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/script_standard_tests.cpp
  blob: 21bd925c6a2c4195981992a9e37a97952735cff4
  lines: 125-128
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/script_standard_tests.cpp#L125-L128
- pin: PIN-EXT-ext-hashstone-rest
  path: src/test/transaction_tests.cpp
  blob: dd08046e9a5e0212a4dc76c27bac6e1548936b60
  lines: 1109-1113
  permalink: https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/test/transaction_tests.cpp#L1109-L1113
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360.mediawiki
  blob: 7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b
  lines: 224-227
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360.mediawiki#L224-L227
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-0360/ref-impl/common/tests/data/p2mr_spending.json
  blob: 77330a1c33e163eb81d6321660c29fd069db3720
  lines: 1500-1525
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-0360/ref-impl/common/tests/data/p2mr_spending.json#L1500-L1525
- pin: PIN-EXT-ext-hashstone-bips
  path: bip-tapscript-c2/test-vectors.json
  blob: 0a57e3e2c891f327d31691cf13b0a9de43875a3f
  lines: 1-202
  permalink: https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L1-L202
links:
- type: about
  target: SPC-net-node-p2mr-limits
- type: cites
  target: FND-065286
- type: cites
  target: GRV-132279
- type: cites
  target: FND-038834
- type: cites
  target: FND-186596
- type: cites
  target: FND-187427
- type: cites
  target: FND-197783
---

# No directed test runs a one-element P2MR or 0x50-led witness through relay policy

## What the text says

BIP 360, lines 224-227, fails a P2MR witness with fewer than two elements, or exactly two when the last starts 0x50; only with at least three is such an element an annex. The witness interpreter, interpreter.cpp lines 2193-2206, recognizes an annex only with at least two elements, so one element starting 0x50 is a key path signature. Policy code, policy.cpp lines 335-361, tests for an annex only at two or more and applies no rule to a single element.

## The issue

This is about the node's tests, not SHRINCS itself. feature_p2mr.py lines 244-254 send its one-element P2MR case only in a block; its relay checks lines 262-280 all carry a script and control block. The one-element asset vector runs only through script verification. No checked-in test gives P2MR or Taproot one element starting with 0x50, and the listed fuzz targets do not call the policy function.

## Does it matter

A policy version that took a lone 0x50-prefixed element for an annex, or rejected a one-element P2MR witness as nonstandard instead of leaving it to script validation, would not fail any directed check. On Taproot it would refuse relay of a valid key path spend whose signature begins with 0x50; on P2MR only the rejection reason changes. Today's code is correct; this is a coverage gap.

## What would fix it

Add a relay check of a one-element P2MR witness expecting the script error, and of a Taproot key path spend whose signature begins with 0x50 accepted as standard. A unit test can call the policy function with both stacks.

## Words I introduce

None. 'Coverage gap', 'directed check' and 'rejection reason' are descriptive phrases, not scheme terms; the scheme terms (annex, key path, witness stack, policy, script validation) are used by the cited source text.

# LSE-240160 / TASK-957878 / LEAD-auto-GRV-132279-2

## Question

Does a unit or fuzz test cover `IsWitnessStandard` with a P2MR spend whose witness
has exactly one element? Expanded: is there a test case (policy, unit,
`feature_p2mr.py`, fuzz) for a P2MR or Taproot input with one witness element
starting with `0x50`, and for a P2MR input with exactly one element, checking
policy against consensus?

Targets: `SPC-net-node-p2mr-limits`, `COD-hashstone-pr7-p2mr-witness`.
Pins: `PIN-EXT-ext-hashstone-rest` (bitcoin b469e9c9409301429f46a1fbeda005df702e7ca0),
`PIN-EXT-ext-hashstone-bips` (bips 621d3bb8e3ccf8643a1313177a997361cb538d52).

## Answer

No directed test in the pinned surface does this. Outcome: finding,
`vector-gap`, informational.

1. No listed unit, functional or fuzz test calls `IsWitnessStandard` on a P2MR
   input whose witness has exactly one element.
2. No listed test gives P2MR or Taproot a one-element witness starting `0x50`.
3. The P2MR one-element case exists only as a consensus/block case
   (`feature_p2mr.py` L244-254) and a `VerifyScript` asset vector
   (`p2mr/short: one element`), not as a relay-policy test.
4. The only two full-tree callers of `IsWitnessStandard` are unpinned fuzz
   targets; one uses an empty coin view (P2MR branch unreachable), the other
   discards the result.

## Source facts (PR 7 / REST, b469e9c9)

All blobs recomputed with `git hash-object`.

### Policy code

`src/policy/policy.cpp` blob `01237ac2bc6fff7d49be3bd63947d9928ef50ec7`
- L268-365 `IsWitnessStandard`
- L272-278 skip empty witnesses
- L283-285 reject P2TR/P2A anchors
- L287-302 P2SH unwrap
- L329-330 Taproot = 32-byte v1, P2MR = 32-byte v2
- L335-340:
  `if (stack.size() >= 2 && !stack.back().empty() && stack.back()[0] == ANNEX_TAG) return false;`
  -> two elements ending in `0x50` are nonstandard; one element never is
- L355-357 size == 1 branch comment:
  "Taproot key path spend (1 stack element after removing optional annex)
  (no policy rules apply; for P2MR it is invalid by consensus rules)"
- L266 `static_assert(MAX_STANDARD_TAPSCRIPT_C2_STACK_ITEM_SIZE == shrincs::SIGNATURE_SIZE_MAX + 1)`

`src/script/interpreter.cpp` blob `49112ff94aa1f95e4c4afdda35a0b3d1d7162330`
- L2193 removes an annex only when `stack.size() >= 2` and the last element
  starts `0x50`; L2202-2207 interpret a single remaining element as the key path
  signature.
- L2222-2237 P2MR consensus branch: stack size 0 fail L2225; `< 2` fail
  L2226; size 2 ending `0x50` fail L2227-2229; annex only at size >= 3.

`src/policy/policy.h` blob `6c8fcf0cc1e4d31bcb4fd12a835f27d4b9f38f2d`
- L168 doc: "enforces ... a maximum stack item size limit and no annexes for
  tapscript spends".

### Specification

`bip-0360.mediawiki` blob `7f8ab5f1fad8ee4957d25e1133816dd5d113cb7b`
- L224 "Fail if the witness stack does not have two or more elements."
- L225 "Fail if the witness stack has exactly two elements and the first byte
  of the last element is 0x50."
- L226-227 annex only with at least three elements, and at least two left.

For P2MR one-element rejection, BIP 360 names no error code; the policy/consensus
split is stated only in the `policy.cpp` L355-357 comment.

## Existing tests examined

### Functional tests

- `feature_p2mr.py` blob `c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0`
  - L121-136 `block_submit` uses `submitblock`.
  - L244-254 cases `[]`, `[control]`, `[control, 0x50]`, `[script, b""]`
    are submitted through `block_submit` only; no relay.
  - L262-280 relay helper builds `make_stack(utxos) + [leaf_script, control] +
    optional annex`, so every relay stack has >= 2 elements; `testmempoolaccept`
    only at L271, 274, 278, 280.
- `feature_taproot.py` blob `b41792a60133fc4e964afec5553de601e759f343`
  - L337-350 key-path witness = `[sign] + optional annex`.
  - L743-753 annex spends marked `standard=False`.
  - Key-path non-annex spends use one random Schnorr signature; no directed
    signature beginning `0x50`.
  - Annex cases: key path has 2 elements (`sign` + annex); script path has >= 4.
  - Note: the two-element annex test does pin the policy `>= 2` lower bound
    (mutating to `>= 3` would make a 2-element key-path+annex standard and fail
    this test). The size-1 boundary is not pinned.
- `feature_p521_tapscript.py` blob `1c7121fdd89c2baf8be839a70de4957ffcd21a39`
  - L304-315 annex appended to script-path stacks (>= 3 elements).
- `feature_tapscript_c2.py` blob `7663202485a39eaaca42a053ce382aa869c32def`
  - L216-226 relay helper always adds script and control block; Taproot
    outputs, no P2MR output and no 1-element witness.

### Unit / asset tests

- `src/test/data/pq_script_assets.json` blob
  `bbd10b27dfb115ee1d99ebb7a78e48ca36281e44`
  - L6458-6496 `p2mr/short` rows:
    - no elements: error "Witness program was passed an empty witness"
    - one element: witness starts `c5690f...`, error "Witness program hash mismatch"
    - two elements, last annex: last starts `50`
    - script + empty control
  - Whole file scan: 168 rows; the only length-1 witness is `p2mr/short: one element`;
    none has length 1 starting `0x50`.
- `pq_script_assets_tests.cpp` blob
  `be665dc9f96bfee5ac12eb9f8e6eb0bba1ff159c`
  - L49-62 calls `VerifyScript` with P2MR flags; L81-120 flag-combination loops;
    never `IsWitnessStandard`.
- `large_stack_item_tests.cpp` blob
  `4f3797fbca5c7a3d8903924486b6bd93447bdbe3`
  - L50-67 calls `VerifyScript` only.
- `script_standard_tests.cpp` blob
  `21bd925c6a2c4195981992a9e37a97952735cff4`
  - L125-128 `Solver` only.
- `transaction_tests.cpp` blob
  `dd08046e9a5e0212a4dc76c27bac6e1548936b60`
  - L1109-1113 `Solver` only.

`grep -rn "IsWitnessStandard" src/test test/functional` in the full tree found
only:
- `src/test/fuzz/coins_view.cpp:360`
- `src/test/fuzz/transaction.cpp:92`

Neither file is in the 93-file pin list.

### BIP test vectors

- `bip-0360/ref-impl/common/tests/data/p2mr_spending.json` blob
  `77330a1c33e163eb81d6321660c29fd069db3720`
  - dict keys version, comment, `scriptPathSpending` (3), `invalidSpending` (11)
  - `p2mr_spend_single_witness_element` L1500-1512: one witness element starting
    `20da9e2f...`, expected "fewer than two witness elements".
  - `p2mr_spend_two_elements_ending_in_annex` L1514-1525: two elements ending
    `5078`, expected "annex with fewer than two remaining witness elements".
  - these are consensus vectors; no policy assertion.
- `bip-tapscript-c2/test-vectors.json` blob
  `0a57e3e2c891f327d31691cf13b0a9de43875a3f`
  - 200 rows scanned; no length-1 witness starting `0x50`.

## Fuzz reachability

At the same commit (outside pin list):

- `src/test/fuzz/transaction.cpp` blob
  `a903a6c40e95946502e5283026e4d287a7754bab`
  - L90-92 `CCoinsViewCache coins_view_cache{&CoinsViewEmpty::Get()};`
    `(void)IsWitnessStandard(tx, coins_view_cache);`
  - Empty backend yields default spent coin / empty scriptPubKey, so
    `IsWitnessProgram` fails (policy.cpp L308) before the P2MR branch for any
    non-empty witness.
- `src/test/fuzz/coins_view.cpp` blob
  `dd362b45018fa7f4d9330ecd46241d8cc8acf7fa`
  - L213-235 deserializes random outpoint, coin, transaction.
  - L315 `ValidateInputsStandardness`; L359-360 calls `IsWitnessStandard` and
    casts to void (result ignored).
  - To reach P2MR branch by chance a random coin's scriptPubKey must be exactly
    `52 20 <32 bytes>` aligned with an input prevout; even then a wrong boolean
    cannot fail the fuzz target.

Listed fuzz targets (in pin list): `script.cpp` blob `51bfc94d...`,
`script_flags.cpp` blob `1fcdfc0d...`, `script_interpreter.cpp` blob
`61e3dded...`; none calls `IsWitnessStandard`. `script_interpreter.cpp` uses only
`SigVersion::BASE` / `WITNESS_V0`.

## Mutations checked against existing tests

1. Remove `stack.size() >= 2` from `policy.cpp` L337.
   - A single Taproot key-path signature beginning `0x50` would be rejected as
     nonstandard although consensus accepts it (interpreter L2193, 2202-2207).
   - No directed test fails: `feature_taproot` key-path signatures are random
     and not targeted to `0x50`; annex tests have >= 2 elements.
2. Reject `p2mr` in the `stack.size() == 1` branch (L355-357).
   - Only rejection reason changes, because consensus rejects one-element P2MR
     at interpreter L2226 and BIP 360 names no error code.
   - No directed test fails: `feature_p2mr` one-element is block_submit;
     relay cases have >= 2 elements; asset vector is VerifyScript only.
3. Change `stack.size() >= 2` to `>= 3` in policy annex check.
   - Caught by `feature_taproot` L743-753 two-element key-path+annex case marked
     `standard=False` (would become standard and relay).
   - Exactly pins the 2-element lower bound for Taproot but not size 1.

## Baseline comparison (R4 net-node, not cited as PR 7 pin)

`PIN-R4-net-node` shrincsnet/bitcoin-dev d8b78453361927175ce9c3c4465bd9294659f26a:
- `test/functional/feature_p2mr.py` blob
  `3e9387acd9aec9119c7053ecd25b466d0b985882` L552-558 with `check_invalid`
  L196-199 sends `[]`, `[LEAF_VERSION_PQC|1]`, `[b"", b"\x50"]` through both
  `sendrawtransaction` and `generateblock`, expecting `ERR_MISMATCH`.
- `src/policy/policy.cpp` blob `5b73ce16ea5c0997fbb3f04a478d46bb83a5b9b1`
- `src/script/interpreter.cpp` blob `2f3989308d270872db9e1c869b9084d232eb8925`
- This older test does check the one-element P2MR policy/consensus error split,
  but still has no one-element witness starting `0x50` (its `[b"", b"\x50"]` is
  two elements). The rewritten PR 7 `feature_p2mr.py` dropped the mempool part.

## Prior records

Read: FND-001608, FND-006019, FND-065286, FND-065289, FND-065344, GRV-131558,
GRV-132279, FND-038834, FND-186596, FND-187427, FND-197783.

Required-list citation used: FND-065286 (signature-cache re-verification after
policy rejection in baseline R1; different check). Direct parent GRV-132279 settled the
policy annex `>= 2` guard / dead size-0 branch; this record adds the missing
test coverage and the size-1/`0x50` boundary.

## Words I introduce

None. "Coverage gap", "directed check" and "rejection reason" are descriptive
phrases, not scheme terms; the scheme terms (annex, key path, witness stack,
policy, script validation) are used by the cited source text.

## Commands / artifacts

- `grep -rn "IsWitnessStandard" src/test test/functional`
- `grep -rn "ANNEX_TAG\|0x50" test/functional`
- Python JSON scans of `pq_script_assets.json`, `bip-tapscript-c2/test-vectors.json`,
  `p2mr_spending.json`
- `git hash-object` on all cited files
- `answer.json` written with JSON validation; first-four sections 249 words,
  title 81 chars, summary 269 chars; no project IDs/banned words in title,
  summary, or first four sections.

No build or runtime tests were run; all evidence is static. `/data/repo` stayed
read-only and nothing was written outside `the work folder`.
