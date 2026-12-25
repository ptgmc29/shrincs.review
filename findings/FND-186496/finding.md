---
id: "FND-186496"
type: "finding"
title: "PolicyScriptChecks drops P2MR and leaf 0xc2 rules before activation even when require_standard is false"
summary: "With -acceptnonstdtxn, PolicyScriptChecks strips the P2MR and leaf-0xc2 rules from the all-consensus flags before activation, so failing spends enter the mempool, are not re-checked at the boundary, and fail block templates at the activation height. Test chains only."
authors: [261454507]
created: "2026-12-23T00:48:00Z"
updated: "2026-12-23T01:20:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-147725"
lease: "LSE-216579"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "policy/severity.yaml low row: a deviation with no plausible path to a broken property. Consensus and SHRINCS properties are unaffected; the effect is a mempool and block-template consistency gap on test chains running -acceptnonstdtxn across activation. Not medium: no validity disagreement."
claim: "On a chain where DEPLOYMENT_HASHSTONE activates at height H > 1 and the node runs with require_standard=false, PolicyScriptChecks at any tip of height H-2 or lower verifies a P2MR spend or a Taproot leaf-0xc2 spend with the all-consensus flags minus SCRIPT_VERIFY_P2MR and SCRIPT_VERIFY_TAPSCRIPT_C2 (validation.cpp 1128, 1136). Those flags carry no DISCOURAGE_UPGRADABLE_* bit, so the interpreter returns success for a spend whose leaf script fails (interpreter.cpp 2142-2143, 2254-2259), and ConsensusScriptChecks with the tip's block flags also passes (1175). ConnectTip only removes block transactions (3176-3181), so when the tip reaches H-1 the mempool still holds a spend that is invalid in block H, and CreateNewBlock throws on TestBlockValidity (miner.cpp 231-233). PR 7 itself adds both flags to GetAllConsensusScriptFlags (2323-2324) and then clears them at 1136; the diff base 99618baa has no P2MR or 0xc2 rules, so this is a gap inside PR 7, not a regression."
targets:
  - "COD-hashstone-pr7-policy-deployment"
  - "COD-hashstone-pr7-p2mr-witness"
assumptions:
  - "Evaluated on bitcoin-hashstone/bitcoin hashstone-rest at b469e9c9409301429f46a1fbeda005df702e7ca0 (PIN-EXT-ext-hashstone-rest), with PR 4 and PR 6 merged as the task states."
  - "The node runs on a test chain (regtest, signet or testnet; -acceptnonstdtxn is refused elsewhere, src/node/mempool_args.cpp 101-103) with -acceptnonstdtxn=1 and -testactivationheight=hashstone@H, H > 1."
  - "The block at height H-1 does not include the admitted spend (for example it was built by another node); if it does, that block is valid and no inconsistency remains."
  - "Static source reading only: the node was not built or run (A9 is not enabled for this operator). The flag logic is re-derived in a small model script."
evidence: "Source chain at the pinned commit, each step line-cited in the body: flag choice and mask (validation.cpp 1128, 1136); all-consensus flags without DISCOURAGE bits (2316-2327); P2MR and 0xc2 dispatch fall-through (interpreter.cpp 2138-2143, 2222, 2254-2259); tip flags in ConsensusScriptChecks (1175, 2370-2371); no re-check in ConnectTip (3176-3181); template failure (miner.cpp 231-233). The diff base 99618baa has no P2MR or 0xc2 rules. evidence/mempool_activation_flags_model.py re-implements only this flag selection; its output (evidence/mempool_activation_flags_model.out.txt) shows the admitted-entry invariant fails only for the pin with require_standard=false, at tips H-3 and H-2 of the range modelled; it holds for the pin flag set without the 1136 mask and, trivially, at the diff base."
finder_confidence: 0.85
prior_art: "GRV-119416 settled the same PolicyScriptChecks and ConsensusScriptChecks flag routing (validation.cpp 1128, 1136, 1175) for the script execution cache only: it notes the require_standard=false fallback and the pre-activation mask but does not examine what that mask admits into the mempool or whether admitted entries stay valid after the boundary; this record covers that. GRV-119453 showed DisconnectBlock keeps no stale cache entries across H to H-1 reorgs; this record concerns mempool entries, not the cache. The open question TASK-148492 asks a related question about require_standard=false entries across HashstoneHeight and has no answer or holder on main at the time of writing. No finding on either target exists on upstream main; MCP duplicate_check on the title found nothing above similarity 0.30."
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/validation.cpp"
    blob: "616cda9f587e724789f6bfb419216575eb89798f"
    lines: "1121-1150"
    symbol: "MemPoolAccept::PolicyScriptChecks"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/validation.cpp#L1121-L1150"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2133-2148"
    symbol: "ExecuteTapleaf"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2133-L2148"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "2222-2260"
    symbol: "VerifyWitnessProgram (P2MR branch and unknown-program fall-through)"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L2222-L2260"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/validation.cpp"
    blob: "616cda9f587e724789f6bfb419216575eb89798f"
    lines: "2316-2379"
    symbol: "GetAllConsensusScriptFlags and GetBlockScriptFlags"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/validation.cpp#L2316-L2379"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/validation.cpp"
    blob: "616cda9f587e724789f6bfb419216575eb89798f"
    lines: "3176-3181"
    symbol: "Chainstate::ConnectTip mempool update"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/validation.cpp#L3176-L3181"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/node/miner.cpp"
    blob: "69c9d0ac40e81f10d182af3f90a396cabae48575"
    lines: "231-233"
    symbol: "BlockAssembler::CreateNewBlock TestBlockValidity"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/node/miner.cpp#L231-L233"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "test/functional/feature_p2mr.py"
    blob: "c1fc6617bdc7cff5e344d3e167ca3b77ddd38dc0"
    lines: "256-291"
    symbol: "P2MRTest.run_test relay section"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/test/functional/feature_p2mr.py#L256-L291"
links:
  - type: "about"
    target: "COD-hashstone-pr7-policy-deployment"
  - type: "cites"
    target: "GRV-119416"
  - type: "cites"
    target: "GRV-119453"
follow_ups:
  - title: "Before HashstoneHeight, which reject reason does testmempoolaccept give a leaf-0xc2 spend with a 5,000-byte element?"
    question: "In bitcoin-hashstone/bitcoin PR 7, IsWitnessStandard (src/policy/policy.cpp 326-349) applies the 5,778-byte leaf-0xc2 stack item limit, while PolicyScriptChecks removes the TAPSCRIPT_C2 rules before activation (src/validation.cpp 1136). For a Taproot script-path spend with leaf version 0xc2 and one 5,000-byte witness element, at a tip two blocks below HashstoneHeight, is the rejection bad-witness-nonstandard or the reserved-leaf-version script error, and does any test assert which one?"
    why: "Reject reasons drive peer handling and wallet feedback. The comment at validation.cpp 1129-1133 says the witness limits may fire first before activation, but no test fixes which rule wins at that height."
    targets: ["COD-hashstone-pr7-policy-deployment"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does BIP 360 say whether P2MR rules apply to mempool acceptance before activation, as PR 7 leaves them unchecked?"
    question: "bip-0360.mediawiki at bitcoin-hashstone/bips PR 4 specifies the P2MR consensus rules. Does it state a relay rule for witness v2 spends before activation and, for nodes that accept non-standard transactions, whether the P2MR rules should be checked early (as PR 7's own all-consensus flag set would without the line-1136 mask) or left unchecked (as PR 7's PolicyScriptChecks does)?"
    why: "Without a stated rule, independent node implementations can admit different pre-activation P2MR spends to their mempools on any network that activates P2MR above height 1."
    targets: ["SPC-hashstone-bip360-p2mr", "COD-hashstone-pr7-policy-deployment"]
    severity_guess: "low"
    suggested_kind: "lead-research"
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
---

# PolicyScriptChecks drops P2MR and leaf 0xc2 rules before activation even when require_standard is false

## What the text says

In bitcoin-hashstone/bitcoin pull request 7, src/validation.cpp lines 1128-1136 choose the mempool script flags: the standard set, or the all-consensus set when the node accepts non-standard transactions. Both lose the P2MR and leaf 0xc2 rules until the deployment is active for the next block. The comment there says such spends then fail as non-standard.

## The issue

This concerns the node code, not SHRINCS itself. The all-consensus set has no discourage flags, so with those rules removed, src/script/interpreter.cpp lines 2138-2143 and 2254-2259 accept a P2MR or leaf 0xc2 spend whose leaf script fails. Such a spend enters the mempool at tips below H-1 and is never re-checked (lines 3176-3181 only remove block transactions), so at tip H-1 the mempool holds a spend invalid in the next block. The gap is inside PR 7: it adds both rules to the all-consensus set, then clears them here; without that clearing, the spend would be rejected at every height.

## Does it matter

Only on test chains with -acceptnonstdtxn, which mainnet refuses; any network other than default regtest sets the height with -testactivationheight. If block H-1 omits the spend, src/node/miner.cpp lines 231-233 fail every template at H until the entry leaves the mempool. Consensus is unaffected. No test checks mempool acceptance at tips H-2 and H-1.

## What would fix it

Apply the line-1136 mask only to the standard set, so the non-standard set keeps the P2MR and leaf 0xc2 rules as the all-consensus flags provide them, and add a functional test at tips H-2 and H-1 under both settings.

## Words I introduce

- H: the activation height set by -testactivationheight=hashstone@H.
- tip H-1: the chain's last block has height H-1, so the next block is the first under the new rules.
- discourage flags: the two policy flags that reject unknown witness versions and unknown leaf versions (DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM, DISCOURAGE_UPGRADABLE_TAPROOT_VERSION).
- all-consensus set: the flag word the code names m_all_consensus_script_flags.

## Detailed write-up

All line numbers are at `bitcoin-hashstone/bitcoin` hashstone-rest commit `b469e9c9409301429f46a1fbeda005df702e7ca0` (PIN-EXT-ext-hashstone-rest; blob ids of the cited files checked against the pin). The evaluation diff base is `99618baa373ec6071356d464ae70a91950b965db`.

### Answer to the task question

The task asks whether any test checks mempool acceptance or rejection of P2MR spends immediately before and after the activation height. At this commit none does:

- `test/functional/feature_p2mr.py` 256-285 checks relay only in two far-apart states: active from genesis (regtest default `HashstoneHeight = 1`, `src/kernel/chainparams.cpp` 605), where `testmempoolaccept` accepts a valid spend (271-272), and after restarting with `-testactivationheight=hashstone@100000` (282), where it rejects the spend as an upgradable witness version (284-285). The module docstring (line 13) says relay policy does not concern the test, but lines 256-285 do test relay.
- `test/functional/feature_tapscript_c2.py` 481-486 has the same far-away inactive state for Taproot leaf 0xc2.
- `test/functional/feature_p521_tapscript.py` 389 restarts with `hashstone@<tip+1000>`, another far-inactive state with no boundary mempool check. Its `test_activation` (351-370) is the only boundary test: it submits blocks at H-1 and H with leaf-0xc2 spends, but calls no mempool RPC at either tip.
- A search of `test/` and `src/test/` at the pin for `hashstone@`, `testactivationheight=hashstone` and the deployment name finds only these three files. None of the three (`feature_p2mr.py`, `feature_tapscript_c2.py`, `feature_p521_tapscript.py`) runs with `-acceptnonstdtxn`; the wider functional suite does use that option for unrelated tests.

The untested state matters because of the code path below.

### Source chain

1. `src/validation.cpp` 1128: `PolicyScriptChecks` takes `STANDARD_SCRIPT_VERIFY_FLAGS` when `require_standard`, otherwise `m_all_consensus_script_flags`.
2. `src/validation.cpp` 1136 (added by PR 7): if `!DeploymentActiveAfter(tip, chainman, DEPLOYMENT_HASHSTONE)`, both `SCRIPT_VERIFY_P2MR` and `SCRIPT_VERIFY_TAPSCRIPT_C2` are cleared. `DeploymentActiveAfter` for a buried deployment is `tip.nHeight + 1 >= H` (`src/deploymentstatus.h` 14-18), so the mask applies at tips H-2 and below.
3. `src/validation.cpp` 2316-2327: `GetAllConsensusScriptFlags` holds only consensus bits (P2SH, WITNESS, TAPROOT, DERSIG, CLTV, CSV, NULLDUMMY, P2MR, TAPSCRIPT_C2). It has neither `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` nor `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION`, which the standard set includes.
4. `src/script/interpreter.cpp` 2222: the P2MR branch runs only when `SCRIPT_VERIFY_P2MR` is set. Otherwise a 32-byte v2 program reaches 2254-2259, which fails only with the discourage flag and else returns true. For leaf 0xc2 (Taproot or P2MR), `ExecuteTapleaf` 2138-2143 runs the leaf only with `SCRIPT_VERIFY_TAPSCRIPT_C2`; otherwise it fails only with the discourage flag and else succeeds.
5. Steps 1-4 with `require_standard=false` and tip at H-2 or lower: a P2MR spend (or Taproot leaf-0xc2 spend) whose leaf script fails, for example with an invalid signature, passes `PolicyScriptChecks`. The checks before it that could reject it (`IsStandardTx` 797, `ValidateInputsStandardness` 885, `IsWitnessStandard` 893) all run only when `require_standard`.
6. `src/validation.cpp` 1175: `ConsensusScriptChecks` uses `GetBlockScriptFlags(tip)`. That adds P2MR and TAPSCRIPT_C2 only when the tip itself is at H or above (2370-2371), so at H-2 it passes too. The transaction is admitted.
7. `src/validation.cpp` 3176-3181: when a block at H-1 is connected, `ConnectTip` calls `removeForBlock` (that block's transactions and their conflicts) and nothing else. No script re-check runs on the remaining entries; a reorg path (`MaybeUpdateMempoolForReorg`) runs only on disconnects.
8. The next block is H, and `GetBlockScriptFlags` at H sets both bits (2370-2371). The entry from step 6 is invalid there.
9. `src/node/miner.cpp` 231-233: `CreateNewBlock` runs `TestBlockValidity` on the assembled template and throws on failure. The per-entry filters before it (`TestChunkBlockLimits`, `TestChunkTransactions` 246-271) check only size, sigops and finality, so the entry is included. Template creation (`getblocktemplate`, `generate*`) fails until the entry leaves the mempool by expiry, eviction, a conflicting confirmation or a restart (reloading `mempool.dat` re-runs `AcceptToMemoryPool` at the current tip, `src/node/mempool_persist.cpp` 105, where the mask no longer applies).

The block-level halves of steps 4 and 8 are already exercised by the branch's own tests: `feature_p2mr.py` 286-291 has a block before activation accept a P2MR spend with an invalid signature, and `feature_p521_tapscript.py` 361-368 has the same kind of leaf-0xc2 spend accepted at H-1 and rejected at H.

### Where the gap comes from (inside PR 7)

The diff base `99618baa` has no P2MR or leaf-0xc2 rules: `SCRIPT_VERIFY_P2MR`, `SCRIPT_VERIFY_TAPSCRIPT_C2` and `DEPLOYMENT_HASHSTONE` occur nowhere in its `src/script/interpreter.h`, `src/script/interpreter.cpp`, `src/validation.cpp`, `src/policy/policy.h` or `src/consensus/params.h`. A base node with `require_standard=false` therefore admits such a spend at every height as an unknown witness program or leaf version, and no later block rejects it; there is no activation boundary and the invariant holds trivially. This record does not claim a regression of a base check.

At the pin, PR 7 itself adds P2MR and TAPSCRIPT_C2 to `GetAllConsensusScriptFlags` whenever the deployment is enabled (2323-2324). `m_all_consensus_script_flags` is documented in `src/validation.h` as the potential consensus flags for blocks in the chain, and `GetBlockScriptFlags` asserts it is a superset of every block's flags (2376). PR 7 then clears the two bits from the `require_standard=false` mempool set at 1136. Without that mask in the non-standard branch, the failing spend would be rejected at every height and every admitted entry would stay valid for every later block. The comment at 1129-1133 describes the effect in the standard mode ("fail as non-standard"), which does hold there.

### Reachability

- `-acceptnonstdtxn` is accepted only on test chains (`src/node/mempool_args.cpp` 101-103).
- In this branch `-testactivationheight` is read for every chain type (`src/chainparams.cpp` 26-46 with no chain check, called at 91, 96, 115, 123), and `src/consensus/params.h` 117 documents it as the way to set the height, for example on a custom signet. No network other than regtest (height 1) enables the deployment by default. So every non-regtest deployment of this branch has a pre-activation window. Because `-acceptnonstdtxn` is refused off test chains, the state above needs a test-chain node in that window running `-acceptnonstdtxn=1`.
- The inconsistency needs the block at H-1 to omit the entry. If the same node mines H-1 from its own mempool, the entry is mined while still valid.

### Model check (own script)

`evidence/mempool_activation_flags_model.py` re-implements only the flag selection and dispatch outcomes cited above, in both modes, at tips H-3 to H, for three configurations: the pin; a counterfactual with the pin's flag sets but without the 1136 mask; and the real diff base, where no set or block carries the two rule flags. It runs no upstream code. Output: `evidence/mempool_activation_flags_model.out.txt`. The invariant "every admitted entry is valid in every later block" fails only for the pin with `require_standard=false`, at the tips below H-1 in the modelled range (H-3 and H-2). It holds for the pin with `require_standard=true` and for the counterfactual in both modes. At the real base the non-standard node admits the spend at every tip and the invariant holds trivially, because no block there enforces the rules.

### Reasons this could be judged invalid, and answers

- *Intended behaviour.* The comment at 1129-1133 states the intent that such spends fail as non-standard; in the non-standard mode they are admitted instead, although PR 7 put the two rules into the all-consensus set that this mode uses. The record claims only that divergence inside PR 7 and its template effect, at low; it claims no regression from the diff base.
- *Non-default configuration.* Agreed and reflected in the severity. Every deployment of this branch is on a test chain, so the test-chain-only option is part of its whole deployment surface.
- *Not run.* The node was not built (A9 is not enabled here). Each step is a direct reading of the cited lines, the block-level halves are exercised by the branch's own tests, and the model script reproduces the flag logic. A functional test at tips H-2 and H-1 with `-acceptnonstdtxn=1` would settle it at runtime.

### Prior work

GRV-119416 established the same flag routing (1128, 1136, 1175) for the script execution cache and found no defect there; this record does not dispute it and concerns mempool contents instead. GRV-119453 covers cache retention across reorgs at H; it is cited for the reorg context only.
