---
id: "FND-173254"
type: "finding"
title: "Block replay after an interrupted coins flush does not re-create the coin that records the Tripwire trip"
summary: "A Tripwire output made and spent in one block does trip it. But restart replay rolls blocks forward with RollforwardBlock, which never adds the marker coin, so after a flush cut off partway the node can report tripped false and accept ECC-leaf spends in later blocks."
authors: [281766453]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: true
  guardrail_note: "Primary driver claude-opus-5-6 showed a model fallback or safety stop (models seen: claude-fable-5-2, claude-opus-5-5, claude-opus-5-6); the deliverable was completed and checked."
subagents:
  - model: "claude-fable-5-2"
    tool: "claude-code"
    role: "secondary-review"
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-123155"
lease: "LSE-197689"
subject: "COD-net-node-rpc-tripwire"
pins:
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "4830-4850"
    symbol: "Chainstate::RollforwardBlock"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L4830-L4850"
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "4852-4937"
    symbol: "Chainstate::ReplayBlocks"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L4852-L4937"
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2511-2648"
    symbol: "Chainstate::ConnectBlock (Tripwire detection L2628-2635, marker write L2643-2644)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2511-L2648"
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2253-2267"
    symbol: "Chainstate::DisconnectBlock marker undo; IsP2MRTripwireTripped"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2253-L2267"
  - pin: "PIN-R4-net-node"
    path: "src/rpc/blockchain.cpp"
    blob: "4a38e20869ca21293f7144323812c437bd57dd5d"
    lines: "1633-1635"
    symbol: "getp2mrtripwireinfo (tripped, height)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/blockchain.cpp#L1633-L1635"
  - pin: "PIN-R4-net-node"
    path: "src/script/p2mr.h"
    blob: "af08dee53b6899c412acbb289552cfe5f2bb3c4f"
    lines: "45-51"
    symbol: "GetP2MRTripwireMarker"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/p2mr.h#L45-L51"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "196-210"
    symbol: "The Tripwire (trip rule and UTXO-set record)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L196-L210"
  - pin: "PIN-R4-net-node"
    path: "src/validation.h"
    blob: "9ea4b0da4d371ae797e88b19bd3b7d0bb3bca246"
    lines: "815-816"
    symbol: "Chainstate::ReplayBlocks declaration"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.h#L815-L816"
links:
  - type: "about"
    target: "COD-net-node-rpc-tripwire"
  - type: "cites"
    target: "GRV-045483"
  - type: "cites"
    target: "GRV-016988"
  - type: "cites"
    target: "GRV-110837"
finding_type: "impl-bug"
claim: "If a coins-database flush is cut off between write batches while its window holds the block that trips the Tripwire (or a reorganisation onto a tripping branch), restart replay (ReplayBlocks with RollforwardBlock, src/validation.cpp L4852-4937, L4830-4850) restores every transaction output but not the marker coin, which only ConnectBlock adds (L2643-2644). The node then reports tripped false (src/rpc/blockchain.cpp L1633-1635) and stops adding SCRIPT_VERIFY_P2MR_ECC_DISABLED to blocks and mempool checks (validation.cpp L2516-2518, L1141-1143, L1183-1185). That contradicts doc/p2mr-pqc.md L196-199 and L206-208, which name a reorganisation of the tripping block as what removes the record."
targets: ["COD-net-node-rpc-tripwire"]
claimed_severity: "low"
severity_argument: "Claimed low, the lowest non-informational level; policy/severity.yaml was not in the work packet, so no row text is quoted here and reviewers may regrade. For: the trigger is local (an unclean shutdown inside a multi-batch flush whose window holds the tripping block), not something another party controls; tripping needs the Tripwire secret key (a P-521 break for the default key, or the operator's -testp2mrtripwirekey on a test network); P2MR is active on no network by default (doc L224); the doc says the Tripwire is not a security mechanism (L201); the affected node still follows the majority chain because it accepts a superset of blocks. Against: the node silently stops enforcing a consensus rule, misreports the Tripwire state, and if it mines it can build blocks other nodes reject (when a template includes an ECC-leaf spend). Nothing at startup detects this (per the assumptions; src/node/chainstate.cpp is not pinned), and the fix needs -reindex-chainstate, or a full -reindex when pruned."
assumptions:
  - "Upstream CCoinsViewDB::BatchWrite (src/txdb.cpp, not in this commit's file list) still writes a flush larger than the batch limit as several LevelDB batches: the first replaces the best-block record with the head-blocks pair and the last restores it. ReplayBlocks exists for that state (validation.h L815), and its comments at validation.cpp L4846 and L4908-4911 assume a partly applied database."
  - "The 47-file list for this commit includes every file the branch changed, so no unlisted startup code (for example src/node/chainstate.cpp) re-derives the marker coin after ReplayBlocks."
  - "P2MR is active for the tripping block (a test network with -testactivationheight=p2mr@H, or regtest), and the tripping block is in the replayed range."
evidence: "Read as text at d8b78453; blob ids above. (1) GetP2MRTripwireMarker is used only at validation.cpp L2254-2255 (remove), L2266 (predicate), L2644 (add), L3135 (mempool purge), blockchain.cpp L1633 and the unit test, so ConnectBlock is the only writer. (2) RollforwardBlock L4840-4848 spends inputs and re-adds outputs with no Tripwire check. (3) ReplayBlocks rolls back with DisconnectBlock (L4889-4916) and forward with RollforwardBlock (L4918-4931), then sets the best block (L4933-4934), so later reconnection through ConnectBlock does not happen. (4) DisconnectBlock removes the marker on height equality only (L2254). (5) VerifyDB level 3 (L4757-4777) disconnects in a scratch view, and a missing marker does not make the result unclean. A clean-room Python model of these functions plus upstream cache and LevelDB batch behaviour passed 24/24 checks: same-block case tripped at the block height; forward flush cut off at or before the marker's batch loses the marker at 5/5 such points; reorganisation case loses it at 12/12 interior points; controls and a candidate repair hold."
finder_confidence: 0.7
prior_art: "Read GRV-045483, GRV-016988, GRV-110837, GRV-043980, GRV-045443, FND-003386, FND-002200 and FND-007604, plus knowledge-context summaries of FND-009136, FND-029569 and FND-065583. GRV-045483 says only ConnectBlock writes the marker and that reindex replays it; it does not cover ReplayBlocks, which never calls ConnectBlock. FND-029569 (coinstats index omits the marker) is the same kind of gap in another consumer that rebuilds state from blocks alone. Text searches of the topic synthesis, context pack and lineage tree found no record on ReplayBlocks, RollforwardBlock or crash recovery. Contributor notes in the work packet say the same-block question was answered before, by GRV-000633 (same-block create and spend trips; disconnect removes the marker), GRV-109864 (RPC reports tripped false with no height when the marker is missing), GRV-042441 (AccessCoin returns a spent coin for an absent outpoint) and GRV-110440 (height comes from the marker coin's nHeight). The notes also mention GRV-100317. I did not read these records; what they say is known only from the notes."
evidence_receipts:
  - claim: "RollforwardBlock re-adds transaction outputs only; it has no Tripwire check and never adds the marker coin."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read as text; the compiled node was not built or run, and unlisted files were not available."
  - claim: "ReplayBlocks rolls back with DisconnectBlock and forward with RollforwardBlock, then marks the new tip as the best block, so ConnectBlock is not called for the replayed range."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "The caller of ReplayBlocks and the startup order (src/node/chainstate.cpp) are not in the file list; taken from upstream knowledge."
  - claim: "Only ConnectBlock adds the marker, after the transaction loop; a Tripwire output made and spent in one block is detected and trips at that block's height."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Script execution, sigops and amounts were not re-checked; only the Tripwire bookkeeping was traced."
  - claim: "DisconnectBlock removes the marker whenever its height equals the disconnected block's height, whichever branch wrote it."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "In normal operation the view is consistent and the match is correct; the mismatch needs a partly written database."
  - claim: "getp2mrtripwireinfo reports tripped and height from the marker coin alone, so a missing marker reads as untripped."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "No RPC call was made on a running node."
  - claim: "Model: a forward flush cut off at or before the marker's batch leaves tripped false after replay (5/5 such points), and a later ECC-leaf spend is accepted; controls and a candidate repair hold."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Local Python model of the cited control flow plus upstream cache and batch behaviour; batch limit scaled to entries; not the compiled node."
  - claim: "Model: a flush of a reorganisation onto a branch that trips at a height the old branch also has loses the marker at every interior crash point (12/12)."
    pin_index: 3
    method: "derivation"
    result: "supports"
    limitations: "Same model limits; the cache cursor order is upstream knowledge, and a 300-trial shuffle showed the forward result does not depend on it."
  - claim: "The node doc says the tripping is recorded in the UTXO set and names a reorganisation of the tripping block as what removes it."
    pin_index: 6
    method: "source"
    result: "supports"
    limitations: "The doc does not mention crash recovery; reading it as covering that path is my interpretation."
follow_ups:
  - title: "Does a UTXO snapshot taken after the Tripwire trips carry the marker coin and report tripped true once loaded?"
    question: "At bitcoin-dev d8b78453, if dumptxoutset runs on a node whose Tripwire is tripped, does the snapshot include the marker coin at the marker outpoint with the tripping height? When loadtxoutset loads it on a network where P2MR is active, does getp2mrtripwireinfo report tripped true with that height, and do the snapshot chainstate's block checks add the ECC-disabled flag? If a background-validated chainstate later replaces the snapshot chainstate, do the two agree on the marker?"
    why: "The snapshot path is the other way to build a UTXO set without ConnectBlock. GRV-045483 left it unchecked. If the marker is dropped or kept inconsistently there, a node started from a snapshot would enforce a different ECC rule from fully validating nodes."
    targets: ["COD-net-node-rpc-tripwire"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

doc/p2mr-pqc.md, lines 196-210: after a block spends a Tripwire output, later blocks may not spend through the ECC leaf version. The node records the tripping in the UTXO set as a coin at the tripping block's height, and a reorganization of that block removes it. getp2mrtripwireinfo reports "tripped" from that coin (src/rpc/blockchain.cpp, lines 1633-1635).

## The issue

This is about the node software, not SHRINCS itself. Only ConnectBlock adds the marker coin (src/validation.cpp, lines 2643-2644). After an interrupted flush, restart runs ReplayBlocks, which rolls blocks forward with RollforwardBlock (lines 4830-4850). That function re-adds transaction outputs but never the marker coin. If the marker coin's write was lost, or the replay's rollback removes it by height (lines 2253-2256), it stays missing.

## Does it matter

Yes, for that node. It reports tripped false and stops disabling the ECC leaf version for later blocks and its mempool. It accepts ECC-leaf spends that other nodes reject, and if it mines, it can build blocks they reject (when a template includes such a spend). Nothing at startup notices, and -reindex-chainstate repairs it. The trigger is local: an unclean shutdown during a large flush that covers the tripping block.

## What would fix it

RollforwardBlock should re-derive the marker coin from the block's undo data. It should add the coin at the block's height when P2MR is active, no marker coin exists, and a spent coin had the Tripwire script. A crash-replay test with the tripping block in the replayed range would cover it.

## Words I introduce

- marker coin: the coin that records that the Tripwire was tripped (src/script/p2mr.h, lines 45-51, GetP2MRTripwireMarker).
- interrupted flush: a write of the in-memory coins cache to the coins database that stops between two of its write batches, for example on power loss. Only some of its writes reach disk, and ReplayBlocks has to finish the job.
- ECC-leaf spend: a transaction input that spends through the ECC leaf version.

# Detailed write-up

Commit `d8b78453361927175ce9c3c4465bd9294659f26a` of `shrincsnet/bitcoin-dev`. Line numbers refer to the blobs listed in the front matter. Everything below was read as text, and a clean-room model was run locally. No node was built or run.

## 1. The task question: a Tripwire output created and spent in the same block

The question says "the marker outpoint", but it mixes up two different coins:

* **The marker coin.** Its outpoint is `(SHA256("P2MR/Tripwire/tripped"), 0)` (`src/script/p2mr.cpp` L34-43). In RPC display order that is `11126b33891a3d2c61b8add4b618db3b66cf5f55911ac9e577a69695d6b67758:0`. `src/script/p2mr.h` L45-51 says no transaction creates or spends it.
  * **Creating it.** A transaction would need a txid (double SHA-256 of its serialisation) equal to a single SHA-256 of a 21-byte tag. That needs a 32-byte second preimage for that SHA-256 digest.
  * **Spending it in the tripping block.** ConnectBlock adds the marker only after the transaction loop (L2643-2644). An input naming it in that block fails the missing-input check. Model check A3 rejects it with `bad-txns-inputs-missingorspent`.
  * **Spending it in a later block.** Its script is `OP_FALSE` (`0x00`). That script is not `IsUnspendable`, so AddCoin keeps it, but it evaluates to false (model check A2).
  * A boundary I noted (not checked beyond L2370 being the assumevalid branch): the script is the only barrier. In a block connected with script checks skipped under assumevalid (L2370-2406), a marker-spending input would pass `CheckTxInputs`. That needs an invalid block buried under the assumevalid block, which is outside this question.
  * So "created and spent in one block" cannot happen to the marker coin.
* **An output whose scriptPubKey is the Tripwire script.** In ConnectBlock's loop (L2556-2642), each transaction's `UpdateCoins` (L2641, body L2008-2021) adds its outputs to the view before the next transaction is checked. The Tripwire test for a later transaction (L2628-2635) reads `view.AccessCoin(txin.prevout)` before that transaction's own `UpdateCoins`. A Tripwire output created earlier in the same block is therefore found, and `trips_tripwire` is set. After the loop, the marker is added at `pindex->nHeight` (L2643-2644).
  * The net state has no Tripwire output, because the fresh cache entry is erased on spend. It does have the marker coin, so `getp2mrtripwireinfo` reports `tripped: true` and `height` = that block's height (L1633-1635).
  * The answer to "does it report tripped false?" is therefore **no**. Net-state semantics apply to the marker coin, which this block adds rather than removes.
  * Edge cases: a coinbase-created Tripwire output cannot be spent in its own block (maturity). Before activation, nothing trips (model check A5). Disconnecting the block restores the earlier UTXO set and removes the marker (model check A6). This matches the functional test's reorganisation check (`test/functional/feature_p2mr.py` L628-638).

This part is a null result. It agrees with GRV-016988, which says the RPC reads the coin that ConnectBlock writes and DisconnectBlock removes. Contributor notes in the work packet say GRV-000633, GRV-109864, GRV-042441 and GRV-110440 answered it too; I did not read them. The defect below came up while checking the question's premise that "only the net final state matters": the net state can lose the marker on a path that does not go through ConnectBlock.

## 2. Every path that writes or removes the marker coin

`GetP2MRTripwireMarker()` appears in the following places in this commit's files:

| Site | Effect |
|---|---|
| `src/validation.cpp` L2643-2644 (ConnectBlock) | **adds** the coin at the tripping block's height |
| `src/validation.cpp` L2253-2256 (DisconnectBlock) | **removes** it if its height equals the disconnected block's height |
| `src/validation.cpp` L2264-2267 (IsP2MRTripwireTripped) | reads it; used by ConnectBlock L2516 and mempool L1141, L1183 |
| `src/validation.cpp` L3135 (ConnectTip) | reads it to purge ECC-leaf spends from the mempool |
| `src/rpc/blockchain.cpp` L1633-1635 | reads it for `tripped` / `height` |
| `src/script/p2mr.cpp` L34-43, `src/test/p2mr_tests.cpp` L284-286 | definition, unit test |

`Chainstate::RollforwardBlock` (L4830-4850) does not appear in that table. It loops over the block's transactions, spends each input with `inputs.SpendCoin`, and re-adds outputs with `AddCoins(inputs, *tx, pindex->nHeight, true)`. It has no Tripwire test and no marker write.

## 3. The replay path

`Chainstate::ReplayBlocks` (L4852-4937) is documented as replaying "blocks that aren't fully applied to the database" (`src/validation.h` L815). It reads the head-blocks pair `(new, old)` (L4859-4887) and runs three phases:

1. **Rollback.** It rolls back the old branch to the fork point with `DisconnectBlock` (L4889-4916). The comment at L4908-4911 states the design assumption: a block's operations may only partly reach the database.
2. **Roll forward.** It rolls forward from the fork point to the new tip with `RollforwardBlock` (L4918-4931). The comment at L4846 ("every addition may be an overwrite") says the same thing.
3. **Finish.** It sets the best block to the new tip and flushes (L4933-4934).

The coins database then claims to be at the new tip. Restart has no reason to reconnect those blocks through ConnectBlock (per the assumptions: the startup code in src/node/chainstate.cpp is not pinned), so the only marker writer never runs for them.

Two ways the marker coin goes missing:

* **Forward flush.** The database was at block F. The in-memory cache held blocks F+1..N, including tripping block T, and the flush stopped after some batches. If the marker's write was in a batch that never reached disk, nothing in phase 2 re-creates it. (Model part B: the marker is lost at crash points 1-5 when it sits in batch 5 of 11. It is kept at 6-11 and at 0, where nothing was written and the restart reconnects through ConnectBlock. A 300-trial shuffle of cursor order showed zero mismatches against the rule "lost if and only if the marker's batch was not written".)
* **Reorganisation flush.** The old branch X reaches height ≥ h. The new branch Y trips at height h. If the marker's write (height h) did reach disk, phase 1 removes it when it disconnects X's block at height h, because L2254 compares heights only. Phase 2 does not put it back. If the write did not reach disk, it is missing anyway. (Model part C: lost at all 12 interior crash points. Kept when nothing was written and when the flush completed.)

**Nothing later notices** (within the pinned files; see the assumptions). VerifyDB at level 3 (L4757-4777) disconnects recent blocks in a scratch view. The missing marker makes DisconnectBlock's marker branch a no-op, not an unclean result. Level 4 (L4792-4813) reconnects in a scratch view that is never written back. The functional test's restart check (`feature_p2mr.py` L621-626) uses a clean shutdown, which flushes fully.

## 4. Consequences, from the code

* **RPC.** `getp2mrtripwireinfo` returns `tripped: false` with no `height` (blockchain.cpp L1633-1635).
* **Blocks.** ConnectBlock computes `tripwire_tripped` false (L2516) and does not add `SCRIPT_VERIFY_P2MR_ECC_DISABLED` (L2518). Later blocks that spend through the ECC leaf version are accepted. Model check B2: the restarted node accepts block 9 with an ECC-leaf spend, and the uninterrupted node rejects it.
* **Mempool.** `PolicyScriptChecks` and `ConsensusScriptChecks` also leave the flag off (L1141-1143, L1183-1185). ECC-leaf spends are admitted and relayed. A miner on this node would put them in templates, and `TestBlockValidity` would pass them locally.
* **Later Tripwire spends.** If a later block spent another Tripwire output, this node would record a trip at the wrong height. On the honest chain that cannot happen, because such a spend is an ECC-leaf spend after the trip.

**Precondition (upstream behaviour, not in this commit's file list).** `CCoinsViewDB::BatchWrite` in `src/txdb.cpp` writes a flush larger than the batch limit (`-dbbatchsize`) as several LevelDB batches. The first batch erases the best-block record and writes the head blocks. The last batch restores the best-block record. Upstream's `feature_dbcrash.py` tests this with `-dbcrashratio`. A flush needs more than one batch only when its dirty set exceeds that limit. That happens mainly during initial sync, catch-up after downtime, or a large reorganisation, with a large `-dbcache`. It also needs a network where P2MR is active.

## 5. Verification harness

`scratch/tripwire_marker_model.py` (local only, written for this task) was run with `python3 -I`. Exit code 0, result `checks: 24/24 matched`. It carries over, function by function:

* UpdateCoins L2008-2021
* ApplyTxInUndo L2158-2184
* DisconnectBlock L2188-2262
* IsP2MRTripwireTripped L2264-2267
* the ConnectBlock Tripwire parts L2511-2518 and L2556-2648
* the ConnectTip overlay flush L3090-3111
* RollforwardBlock L4830-4850
* ReplayBlocks L4852-4937
* the RPC read L1633-1635

It also models upstream behaviour: DIRTY/FRESH cache entries, the dirty-entry cursor, cache-to-cache BatchWrite, and LevelDB partial batches with a stop injected before batch k.

| Check | Input | Expected | Observed |
|---|---|---|---|
| A1 | tx1 creates Tripwire output, tx2 spends it, block 3, P2MR from 2 | tripped true, height 3; Tripwire output absent | match |
| A2 | block 4 with ECC-leaf spend / spending the marker outpoint | rejected / rejected | match |
| A3 | tripping block also spends the marker outpoint | `bad-txns-inputs-missingorspent` | match |
| A4 (control) | create only; then spend next block | untripped; tripped at 4 | match |
| A5 (control) | same-block create+spend before activation | untripped | match |
| A6 | disconnect the same-block tripping block | clean; UTXO set restored; untripped | match |
| B0 (control) | uninterrupted 11-batch flush of blocks 3..8, trip at 5 | tripped at 5 | match |
| B1 | stop before batch k = 0..11, then ReplayBlocks | lost for k = 1..5 | lost for 1..5 |
| B2 | next block with ECC-leaf spend | restarted accepts, reference rejects | match |
| B3 | candidate repair in RollforwardBlock | correct at every k | match |
| B4 (control) | trip persisted before the flush window | kept at every k | match |
| B5 | 300 shuffled cursor orders | 0 mismatches vs rule | 0 |
| C0-C2 | reorg X1..X6 to Y4..Y7, Y4 trips | pinned: lost at k = 1..12; controls kept; repair correct | match |

**Not checked:**

* No bitcoind build of this commit was available (the work area holds the 47 listed files only), so no regtest or `-dbcrashratio` run was done.
* Script evaluation, amounts, sigops, BIP30/68 and coinbase maturity are not modelled.
* The LevelDB batch limit is modelled as an entry count.
* `src/txdb.cpp`, `src/coins.cpp` and `src/node/chainstate.cpp` were not available; their behaviour is taken from upstream knowledge.

## 6. Candidate repair (sketch)

```cpp
// in Chainstate::RollforwardBlock, after re-applying the transactions
if (DeploymentActiveAt(*pindex, m_chainman, Consensus::DEPLOYMENT_P2MR) &&
    !inputs.HaveCoin(GetP2MRTripwireMarker())) {
    CBlockUndo undo;
    if (!m_blockman.ReadBlockUndo(undo, *pindex)) return false;
    const auto& tw{m_chainman.GetConsensus().p2mr_tripwire_script};
    for (const CTxUndo& txundo : undo.vtxundo)
        for (const Coin& spent : txundo.vprevout)
            if (std::ranges::equal(spent.out.scriptPubKey, tw)) {
                inputs.AddCoin(GetP2MRTripwireMarker(),
                    Coin{CTxOut{0, CScript{} << OP_FALSE}, pindex->nHeight, false},
                    /*possible_overwrite=*/true);
                goto done;
            }
}
done:
```

The trip is detected from undo data rather than the view because the spent Tripwire output may already have been erased on disk. Undo data is written before the coins flush. A regression test could run `feature_p2mr.py`'s Tripwire steps with `-dbcrashratio` and a small `-dbbatchsize`, or a unit test could call ReplayBlocks over a hand-made head-blocks state.

## 7. Relation to prior records

* **GRV-045483 (extended).** It concluded the marker is "written solely by ConnectBlock, which reindex and reindex-chainstate replay". That holds for reindex. This record shows a third rebuild path, crash-recovery replay, that reaches the same UTXO set without ConnectBlock and so without the marker.
* **GRV-016988 (cited).** Its pairing of marker write, undo and RPC read still holds for connect and disconnect. This record adds the replay path, which takes part in neither.
* **GRV-110837 (cited).** It shows the RPC reads `CoinsTip()`, so unflushed state is visible. This record is about what is left on disk when a flush stops partway, and what replay rebuilds from it.
* **FND-029569** (known only from its knowledge-context summary). It reports the coinstats index missing the marker. That is the same kind of gap (a consumer that rebuilds UTXO state from blocks alone) in a different component.
