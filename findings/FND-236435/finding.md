---
id: "FND-236435"
type: "finding"
title: "No node test checks that P2SH-wrapped or bare scripts embedding the Tripwire program do not trip it"
summary: "ConnectBlock restricts the P2MR Tripwire trigger to an exact scriptPubKey byte match, so P2SH-wrapped, bare embedded, and non-v2 scripts with the same program bytes do not trip it. No test spends any such lookalike while P2MR is active, leaving substring or version-blind mutations uncaught."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "gemini-4-neon-high"
      role: "adversarial finding skeptic"
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-120278"
lease: "LSE-274603"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml (severity-4): a concrete test-coverage defect in the pinned baseline implementation where the code itself enforces exact scriptPubKey equality, but zero unit or functional tests exercise negative lookalike inputs (P2SH-wrapped, bare embedded, or non-v2 witness outputs containing the Tripwire program bytes), leaving consensus-breaking mutations to the Tripwire match predicate undetected. Same severity tier as accepted test-coverage findings FND-030874, FND-030875, FND-035161, and FND-207424."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R4-net-node), Chainstate::ConnectBlock (src/validation.cpp:2628-2635) compares each non-coinbase input's spent coin scriptPubKey byte-for-byte against tripwire_script (OP_2 <32-byte merkle root>), so P2SH-wrapped, bare data-push, and non-v2 witness outputs containing the Tripwire program bytes do not trip the Tripwire. However, no unit test, functional test, or fuzz target spends any such lookalike output in a P2MR-active block prior to the Tripwire spend; mutating src/validation.cpp:2630 to a substring match, a witness-version-agnostic 32-byte program match, or a P2SH redeemScript match leaves 100% of shrincsnet/bitcoin-dev tests passing."
targets:
  - "COD-net-node-tripwire-marker"
assumptions:
  - "Static read-only inspection of shrincsnet/bitcoin-dev at pinned commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R4-net-node); no upstream C++ or test code was compiled or executed."
  - "Assessment covers all P2MR and Tripwire tests in the pinned repository: test/functional/feature_p2mr.py, src/test/p2mr_tests.cpp, src/test/transaction_tests.cpp, and test/functional/rpc_blockchain.py."
evidence: "Inspected shrincsnet/bitcoin-dev @ d8b78453361927175ce9c3c4465bd9294659f26a: src/validation.cpp (blob eba2764918c84faf84d79da5546a1df8e25420a5) L2511-2518 and L2628-2648; src/script/p2mr.cpp (blob 278cd0967b1820b5cfd21f2438c3ae7f04743952) L25-32; src/script/interpreter.cpp (blob 2f3989308d270872db9e1c869b9084d232eb8925) L2242-2305 and L2386-2401; doc/p2mr-pqc.md (blob 3b020bd70810c933a4b8315e2915e1bd0ffa10ea) L186-199; test/functional/feature_p2mr.py (blob 3e9387acd9aec9119c7053ecd25b466d0b985882) L83, L145-167, L211-267, L484-595, L644-678; src/test/p2mr_tests.cpp (blob ca0e2ed550a0428f227bc8214aacd1a8085b41d5) L255-287; src/test/transaction_tests.cpp (blob 95c09c65e77876e811fead8877e0f140eeaaa24d) L1375-1394. Every P2MR-active block-connected spend in feature_p2mr.py before test_tripwire's tripping block at L592 uses MiniWallet's fixed ADDRESS_OP_TRUE P2TR script, self.tree.scriptPubKey, or self.single.scriptPubKey (all derived from unrelated keys), never an output containing the Tripwire program bytes under P2SH, a bare script, or another witness version."
prior_art: "Checked /work/repo/findings/ and /work/repo/graveyard/ plus MCP duplicate_check. GRV-113364, GRV-111623, and GRV-109887 verified that ConnectBlock performs exact byte equality on scriptPubKey (with GRV-109887 noting OP_1 lookalikes are untested). Accepted vector-gap findings FND-030874 (pre-activation p2mr_active guard), FND-030875 (VerifyWitnessProgram/IsWitnessStandard !is_p2sh guards), FND-035161 (same-block post-Tripwire ECC spend), and FND-207424 (fScriptChecks=false skip-checks path) each target distinct branches; none covers negative lookalike scripts against ConnectBlock's Tripwire comparison at src/validation.cpp:2630."
finder_confidence: 0.94
pins:
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2511-2518"
    symbol: "Chainstate::ConnectBlock (tripwire_script and flags setup)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2511-L2518"
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2628-2635"
    symbol: "Chainstate::ConnectBlock (prevout scriptPubKey == tripwire_script check)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2628-L2635"
  - pin: "PIN-R4-net-node"
    path: "src/script/p2mr.cpp"
    blob: "278cd0967b1820b5cfd21f2438c3ae7f04743952"
    lines: "25-32"
    symbol: "GetP2MRTripwireScript"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/p2mr.cpp#L25-L32"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2242-2305"
    symbol: "VerifyWitnessProgram (native-only P2MR and upgradable witness fallback)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2242-L2305"
  - pin: "PIN-R4-net-node"
    path: "test/functional/feature_p2mr.py"
    blob: "3e9387acd9aec9119c7053ecd25b466d0b985882"
    lines: "560-595"
    symbol: "P2MRTest::test_tripwire"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/feature_p2mr.py#L560-L595"
  - pin: "PIN-R4-net-node"
    path: "src/test/p2mr_tests.cpp"
    blob: "ca0e2ed550a0428f227bc8214aacd1a8085b41d5"
    lines: "255-287"
    symbol: "p2mr_tests::tripwire"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/p2mr_tests.cpp#L255-L287"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "186-199"
    symbol: "The Tripwire"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L186-L199"
evidence_receipts:
  - claim: "ConnectBlock checks exact CScript equality view.AccessCoin(txin.prevout).out.scriptPubKey == tripwire_script."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static source reading only; no C++ compilation or regtest execution."
  - claim: "feature_p2mr.py test_tripwire funds only exact Tripwire scripts and unrelated P2MR tree scripts before mining trip at line 592."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Static inspection of test/functional/feature_p2mr.py and all other test files mentioning P2MR or Tripwire."
  - claim: "p2mr_tests::tripwire checks key derivation, script construction, and marker outpoint only and never invokes ConnectBlock."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "Static inspection of src/test/p2mr_tests.cpp only."
links:
  - type: "about"
    target: "COD-net-node-tripwire-marker"
  - type: "cites"
    target: "GRV-113364"
    note: "Verified whole-scriptPubKey equality at src/validation.cpp:2630; this finding extends that verification by demonstrating the test-suite coverage gap for P2SH-wrapped, bare embedded, and non-v2 lookalike spends."
  - type: "cites"
    target: "GRV-111623"
    note: "Verified that one-byte mutations of the 34-byte Tripwire script do not match ConnectBlock's comparison."
  - type: "cites"
    target: "GRV-109887"
    note: "Verified that an OP_1 output reusing the 32-byte Tripwire program does not match ConnectBlock's comparison and observed that no test exercises that lookalike."
  - type: "cites"
    target: "FND-030875"
    note: "Accepted vector-gap finding covering untested !is_p2sh/!p2sh guards in VerifyWitnessProgram and IsWitnessStandard; this finding covers the distinct ConnectBlock Tripwire marker comparison in src/validation.cpp:2628-2635."
  - type: "cites"
    target: "FND-030874"
    note: "Accepted vector-gap finding covering the untested p2mr_active guard on pre-activation Tripwire spends; this finding covers the active-mode exact scriptPubKey match predicate at line 2630."
follow_ups: []
---

## What the text says

In `shrincsnet/bitcoin-dev`, `doc/p2mr-pqc.md` (lines 186-199) specifies that once P2MR is active, a block that spends an output with the Tripwire script trips the Tripwire. `Chainstate::ConnectBlock` (`src/validation.cpp`, lines 2514-2518 and 2628-2635) enforces this by comparing each spent coin's full `scriptPubKey` byte-for-byte with `tripwire_script`, the 34-byte native witness version 2 script built by `GetP2MRTripwireScript` (`src/script/p2mr.cpp`, lines 25-32).

## The issue

This finding is about the P2MR Tripwire in the node that deploys SHRINCS, not about SHRINCS itself. No unit or functional test in `shrincsnet/bitcoin-dev` spends a non-Tripwire output that embeds the Tripwire program bytes—such as a P2SH-wrapped Tripwire script, a bare script pushing the 34-byte Tripwire script, or a different witness version carrying the same 32-byte program—in a P2MR-active block before tripping the Tripwire.

## Does it matter

The current comparison correctly rejects all three lookalike outputs. However, because no test exercises them, a refactor or alternative implementation that matches substrings of `scriptPubKey`, checks only the 32-byte witness program while ignoring witness version 2, or matches a P2SH `redeemScript` in `scriptSig` passes every existing test while letting anyone trip the consensus Tripwire without breaking P-521.

## What would fix it

In `test/functional/feature_p2mr.py` (`test_tripwire`, lines 560-595), before mining the real Tripwire spend, mine funding and spending blocks for a P2SH-wrapped Tripwire script, a bare script pushing the 34-byte Tripwire script, and a witness version 3 output with the same 32-byte program, asserting `getp2mrtripwireinfo()["tripped"]` stays `False`.

## Words I introduce

- **bare script**: an output script (`scriptPubKey`) that executes directly without P2SH or witness program wrapping, such as pushing the 34-byte Tripwire script followed by `OP_DROP OP_TRUE`.
- **lookalike output**: a spendable output that contains the Tripwire's 32-byte program or 34-byte script inside a different outer script type (P2SH, bare script, or another witness version) rather than being the exact native witness version 2 Tripwire `scriptPubKey`.

---

## Detailed Analysis

### 1. Direct Verification of the `ConnectBlock` Exact-Match Invariant (`TASK-120278`)

In `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R4-net-node`):

- `GetP2MRTripwireScript` (`src/script/p2mr.cpp:25-32`) builds the 34-byte consensus Tripwire script:
  `CScript{} << OP_2 << std::vector<unsigned char>{merkle_root.begin(), merkle_root.end()}` (bytes `52 20 <32-byte merkle_root>`).
- `Chainstate::ConnectBlock` (`src/validation.cpp:2515`) constructs `const CScript tripwire_script{params.GetConsensus().p2mr_tripwire_script.begin(), params.GetConsensus().p2mr_tripwire_script.end()};`.
- For every non-coinbase transaction when `p2mr_active && !tripwire_tripped && !trips_tripwire` (`src/validation.cpp:2628-2635`), `ConnectBlock` checks each input:
  ```cpp
  if (view.AccessCoin(txin.prevout).out.scriptPubKey == tripwire_script) {
      trips_tripwire = true;
      break;
  }
  ```
- Because `CScript` inherits `prevector<28, unsigned char>::operator==`, the comparison requires identical length (34 bytes) and byte-for-byte equality against `out.scriptPubKey` only:
  1. **P2SH-wrapped Tripwire** (`OP_HASH160 <HASH160(tripwire_script)> OP_EQUAL`, 23 bytes): `out.scriptPubKey` has length 23 and starts with `0xa9 0x14`, never matching the 34-byte `tripwire_script`; `txin.scriptSig` (which pushes `tripwire_script`) is never inspected by `ConnectBlock`'s Tripwire loop. Under `VerifyScript` (`src/script/interpreter.cpp:2386-2401`) and `VerifyWitnessProgram` (`src/script/interpreter.cpp:2242, 2299-2305`), `is_p2sh == true` bypasses the P2MR branch and returns `true` in a block without `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` (unset by `GetBlockScriptFlags`, `src/validation.cpp:2269-2313`), so anyone can spend such an output in a block with an empty witness and no Tripwire secret key.
  2. **Bare script embedding the Tripwire script or program** (e.g., `<34-byte tripwire_script> OP_DROP OP_TRUE`, 37 bytes, which contains both the 34-byte `52 20 <32B>` script and the 32-byte program as contiguous subsequences): `out.scriptPubKey` differs in length and framing opcodes, so `operator==` returns `false`. Such an output is consensus-spendable in a block with an empty `scriptSig` and empty witness.
  3. **Non-v2 witness output reusing the 32-byte Tripwire program** (e.g., `OP_3 <32-byte merkle_root>`, 34 bytes): `out.scriptPubKey[0]` is `0x53` (`OP_3`) instead of `0x52` (`OP_2`), so `operator==` returns `false`. Under `VerifyWitnessProgram` (`src/script/interpreter.cpp:2299-2305`), unknown witness versions are consensus anyone-can-spend in a block with an empty witness.

Thus, the pinned implementation correctly ensures that P2SH-wrapped, bare embedded, and non-v2 lookalike outputs evade the `ConnectBlock` Tripwire marker comparison.

### 2. Audit of Test Coverage Across All `shrincsnet/bitcoin-dev` Tests

Searching all files under `src/test/` and `test/` for `p2mr` and `tripwire` shows that only four test files reference P2MR or the Tripwire, and only `test/functional/feature_p2mr.py` sets `-testactivationheight=p2mr@...`:

1. **`test/functional/feature_p2mr.py`** (the only test in the repository that invokes `ConnectBlock` with `p2mr_active == true`):
   - `ACTIVATION_HEIGHT = 120` (L83); `set_test_params` (L146-157) configures `self.tripwire_pubkey = p521.generate_key(b"tripwire")[1]`, `-testactivationheight=p2mr@120`, and `-acceptnonstdtxn=0`.
   - Before `test_tripwire()` mines the tripping block `self.mine([in_block, trip])` at L592, every P2MR-active non-coinbase input connected in a block spends only:
     - `MiniWallet`'s default `ADDRESS_OP_TRUE` P2TR script (`feature_p2mr.py:659`, fixed `bcrt1p` taproot script unrelated to `b"tripwire"`),
     - `self.tree.scriptPubKey` (`feature_p2mr.py:223-264`, funded after activation at L504, L553, L574, L647; derived from keys `b"one"`, `b"two"`, `b"three"`, none containing the Tripwire's 32-byte merkle root), or
     - `self.single.scriptPubKey` (`feature_p2mr.py:266`, funded at L543; single-leaf SHRINCS tree for `b"one"`).
   - In `test_tripwire()` (L560-595), `funded = self.fund([script, script] + [self.tree.scriptPubKey] * 8)` funds only the exact Tripwire script and `self.tree.scriptPubKey`. The invalid-signature spend `bad` (L580-581) is rejected by `CheckInputScripts` before a block connects, and L592 immediately trips the Tripwire with `trip`.
   - Zero transactions in `feature_p2mr.py` construct or spend a P2SH-wrapped Tripwire script, a bare script containing the 34-byte Tripwire script or 32-byte program, or a non-v2 witness output reusing the 32-byte Tripwire program.
2. **`src/test/p2mr_tests.cpp`** (`tripwire`, L255-287): tests only `P2MR_TRIPWIRE_NUMS_KEY` derivation, `GetP2MRTripwireScript` length/prefix/`ComputeP2MRMerkleRoot` round-trip, default `p2mr_tripwire_script` across chain params, and `GetP2MRTripwireMarker` non-nullness. It never invokes `ConnectBlock`.
3. **`src/test/transaction_tests.cpp`** (L1375-1394): tests `Solver` and `SpendsNonAnchorWitnessProg` on synthetic P2SH-wrapped witness v2..16 scripts derived from a test `CPubKey`, never `ConnectBlock` or the Tripwire.
4. **`test/functional/rpc_blockchain.py`** (`_test_getp2mrtripwireinfo`, L482-489): runs without `-testactivationheight=p2mr` (`active: False`) and performs no Tripwire spends.
5. **Fuzz targets** (`src/test/fuzz/`): as recorded in `GRV-111215`, no fuzz target activates P2MR (`P2MRHeight` stays `INT_MAX`), so `src/validation.cpp:2628-2635` is unreachable in fuzzing.

### 3. Mutation Blindness

Because no test spends any output sharing the Tripwire's 32-byte program or 34-byte script under a different outer script type while `p2mr_active && !tripwire_tripped`, all three of the following consensus-breaking mutations to `src/validation.cpp:2630` pass 100% of the node's unit and functional test suites:

1. **Substring match on `scriptPubKey`:** replacing `out.scriptPubKey == tripwire_script` with a contiguous subsequence search (`std::search`) for either `tripwire_script` (34 bytes) or `std::span{tripwire_script}.subspan(2)` (the 32-byte program). Since no connected test input before L592 contains those bytes, every test passes, yet any party could trip the Tripwire by spending `<34-byte tripwire_script> OP_DROP OP_TRUE`.
2. **Witness-version-agnostic program match:** replacing exact `CScript` equality with `out.scriptPubKey.IsWitnessProgram(ver, prog) && std::ranges::equal(prog, std::span{tripwire_script}.subspan(2))` (dropping `ver == 2`). Every test passes, yet spending an anyone-can-spend `OP_3 <32-byte program>` output in a block would trip the Tripwire without breaking P-521.
3. **P2SH `redeemScript` / `scriptSig` fallback:** additionally triggering when `out.scriptPubKey.IsPayToScriptHash()` and `txin.scriptSig == (CScript{} << std::vector<unsigned char>{tripwire_script.begin(), tripwire_script.end()})`. Every test passes, yet spending an anyone-can-spend P2SH-wrapped Tripwire output in a block would trip the Tripwire without breaking P-521.

### 4. Relation to Prior Work

- `GRV-113364`, `GRV-111623`, and `GRV-109887` confirmed that `ConnectBlock` performs whole-`scriptPubKey` equality (and `GRV-109887` noted that no test checks an `OP_1` lookalike). None filed a finding or analyzed P2SH-wrapped and bare embedded mutation blindness.
- `FND-030875` documented missing tests for `!is_p2sh` in `VerifyWitnessProgram` (`src/script/interpreter.cpp:2242`) and `!p2sh` in `IsWitnessStandard` (`src/policy/policy.cpp:324`). This finding addresses a distinct consensus path: `ConnectBlock`'s Tripwire marker trigger (`src/validation.cpp:2628-2635`), which operates independently of script verification (`VerifyWitnessProgram`).
- `FND-030874` documented missing tests for the `p2mr_active` guard before activation (`src/validation.cpp:2628`), and `FND-207424` documented missing tests when `fScriptChecks` is `false`. This finding targets the active-mode comparison predicate itself (`src/validation.cpp:2630`).

### 5. Recommended Test Addition

In `test/functional/feature_p2mr.py` (`test_tripwire`, immediately before L583), construct and mine funding and spending transactions directly via `self.mine(...)` (because `feature_p2mr.py:153` sets `-acceptnonstdtxn=0`, so `self.fund()` / `sendrawtransaction` rejects the non-standard bare funding output as well as all three non-standard spends) for:
1. A P2SH-wrapped Tripwire script: `CScript([OP_HASH160, hash160(script), OP_EQUAL])`, spent with `scriptSig = CScript([bytes(script)])` and empty witness.
2. A bare script embedding the full 34-byte Tripwire script (which contains both the 34-byte `52 20 <32B>` sequence and the 32-byte program as substrings): `CScript([bytes(script), OP_DROP, OP_TRUE])`, spent with empty `scriptSig` and empty witness.
3. A non-v2 witness output reusing the 32-byte Tripwire program: `CScript([OP_3, bytes(script[2:])])`, spent with empty `scriptSig` and empty witness.

Assert `node.getp2mrtripwireinfo()["tripped"] == False` after mining the spending block(s).
