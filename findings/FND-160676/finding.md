---
id: "FND-160676"
type: "finding"
title: "CreateRolledBackUTXOSnapshot skips unreadable coins and ignores DISCONNECT_UNCLEAN"
summary: >-
  In shrincsnet/bitcoin-dev src/rpc/blockchain.cpp, CreateRolledBackUTXOSnapshot silently skips
  CoinsDB cursor entries where GetKey/GetValue returns false and ignores DISCONNECT_UNCLEAN from
  DisconnectBlock, writing a corrupted rolled-back UTXO snapshot with JSON success.
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "gemini-4-neon"
      tool: "antigravity"
      role: "independent candidate cross-check (Gemini8)"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
task: "TASK-111881"
lease: "LSE-181327"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: >-
  Matches the low row of policy/severity.yaml: a deterministic functional and integrity-checking
  defect in dumptxoutset rollback snapshot creation without any consensus break, key exposure,
  signature forgery, node crash, or unauthenticated remote denial of service. Hardcoded mainnet
  AssumeutxoData guards loadtxoutset against a mismatched txoutset_hash on mainnet, bounding
  impact to low. When CoinsDB contains an unreadable coin record or when rolling back a block
  encounters missing/mismatched outputs or an undo-restore overwrite (DISCONNECT_UNCLEAN),
  CreateRolledBackUTXOSnapshot emits a silently corrupted snapshot file and wrong txoutset_hash
  with JSON success (affecting snapshot generation, txoutset_hash calculation, and signet/audit
  tooling), whereas dumptxoutset latest, DisconnectTip, and VerifyDB all fail closed on the same
  conditions.
claim: >-
  In shrincsnet/bitcoin-dev at PIN-R4-net-node (d8b78453361927175ce9c3c4465bd9294659f26a),
  CreateRolledBackUTXOSnapshot (src/rpc/blockchain.cpp:3283-3419; verbatim upstream Bitcoin Core
  v32.1 code inherited unchanged in the pinned node) has two compounding silent-failure defects
  when generating rolled-back UTXO snapshots for dumptxoutset. First, the CoinsDB copy loop
  (lines 3333-3353) wraps temp_cache.AddCoin in if (cursor->GetKey(key) && cursor->GetValue(coin))
  with no else branch and no coin-count check, silently omitting any coin whose LevelDB value
  fails deserialization in CDBIterator::GetValue (whereas dumptxoutset latest via
  ComputeUTXOStats fails closed with RPC_INTERNAL_ERROR). Second, the block-rollback loop
  (lines 3369-3393) checks only if (res == DISCONNECT_FAILED) after calling
  chainstate.DisconnectBlock(block, block_index, rollback_cache) (lines 3378-3382), silently
  ignoring DisconnectResult::DISCONNECT_UNCLEAN — unlike DisconnectTip (src/validation.cpp:3005)
  and VerifyDB Level 3 (src/validation.cpp:4763-4783) — even though rollback starts from a full
  ForceFlushStateToDisk coins flush rather than crash-recovery replay. Because GetUTXOStats
  (line 3399) then hashes temp_db itself, WriteUTXOSnapshot line 3521 passes, temppath is renamed
  to path (line 3256), and dumptxoutset returns success with corrupted coins_written and
  txoutset_hash.
targets:
  - "IMP-net-node"
assumptions:
  - "An authenticated RPC caller invokes dumptxoutset with a rollback target strictly below the active chain tip (target_index != tip), triggering CreateRolledBackUTXOSnapshot."
  - "Either at least one CoinsDB record fails CDBIterator::GetValue deserialization (corrupt or truncated Coin entry) or at least one disconnected block triggers DISCONNECT_UNCLEAN in Chainstate::DisconnectBlock or ApplyTxInUndo."
  - "All analysis is static source inspection plus clean-room stdlib Python verification; no upstream code was built or executed."
evidence: >-
  Static inspection of pinned files src/rpc/blockchain.cpp:2302-2325, 3228-3258, 3283-3536
  (blob 4a38e20869ca21293f7144323812c437bd57dd5d), src/validation.cpp:2158-2262, 3000-3010,
  4760-4783, 4895-4915 (blob eba2764918c84faf84d79da5546a1df8e25420a5), and
  src/crypto/shrincs.cpp:28-56, 75-94, 214-223, 280-289 (blob
  74d6838f409dd5d9856c448f94de7663683cc78b), plus companion files src/txdb.cpp:253-301,
  src/dbwrapper.h:167-187, src/kernel/coinstats.cpp:112-153, and
  test/functional/rpc_dumptxoutset.py:1-97 at PIN-R4-net-node. Clean-room stdlib Python
  (python3 -I) verified four rollback scenarios (healthy baseline, unreadable coin at height <=
  target silently dropped while latest fails closed, unreadable coin at height > target causing
  swallowed DISCONNECT_UNCLEAN, and ApplyTxInUndo overwrite causing swallowed DISCONNECT_UNCLEAN
  with corrupted snapshot hash) and verified the TASK-111881 tree_index byte-width sweep for bits
  1..72 (including the exact b == 64 shift-UB boundary at src/crypto/shrincs.cpp:284).
finder_confidence: 0.96
prior_art: >-
  Checked upstream/main findings/ and graveyard/ and ran MCP search and duplicate_check
  (duplicate: false, max similarity 0.167). Distinct from FND-021803 (off-chain rollback hashes
  via ParseHashOrHeight), FND-021804 (concurrent rollback temp_utxo_<height> and prune-lock
  collision), FND-022063 (CDBIterator ignoring leveldb::Iterator::status()), FND-096105
  (DisconnectBlock not flagging missing/corrupt P2MR Tripwire marker coins), and FND-160002
  (scanblocks skipping failed LookupFilterRange chunks).
pins:
  - pin: "PIN-R4-net-node"
    path: "src/rpc/blockchain.cpp"
    blob: "4a38e20869ca21293f7144323812c437bd57dd5d"
    lines: "3283-3419"
    symbol: "CreateRolledBackUTXOSnapshot (silent cursor skip at L3338-3351 and ignored DISCONNECT_UNCLEAN at L3378-3382)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/blockchain.cpp#L3283-L3419"
  - pin: "PIN-R4-net-node"
    path: "src/rpc/blockchain.cpp"
    blob: "4a38e20869ca21293f7144323812c437bd57dd5d"
    lines: "3421-3536"
    symbol: "PrepareUTXOSnapshot and WriteUTXOSnapshot (contrast: latest fails closed via ComputeUTXOStats; L3521 self-checks temp_db)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/blockchain.cpp#L3421-L3536"
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2158-2262"
    symbol: "ApplyTxInUndo and Chainstate::DisconnectBlock (DISCONNECT_UNCLEAN conditions and BIP30 exemption)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2158-L2262"
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "3000-3010"
    symbol: "Chainstate::DisconnectTip (contrast: rejects any res != DISCONNECT_OK)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L3000-L3010"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "280-289"
    symbol: "slh_dsa_verify tree_index byte accumulation (L280-283) and bit mask (L284)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L280-L289"
evidence_receipts:
  - claim: "CreateRolledBackUTXOSnapshot has no else branch when cursor->GetKey(key) && cursor->GetValue(coin) returns false (L3338-3351) and checks only res == DISCONNECT_FAILED after DisconnectBlock (L3378-3382), ignoring DISCONNECT_UNCLEAN."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static source inspection of src/rpc/blockchain.cpp; upstream C++ binary was not compiled or executed."
  - claim: "PrepareUTXOSnapshot fails closed on unreadable CoinsDB entries via ComputeUTXOStats, whereas WriteUTXOSnapshot L3521 only checks written_coins_count against maybe_stats computed from temp_db."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static source inspection of src/rpc/blockchain.cpp L3421-3536 and companion src/kernel/coinstats.cpp L129-141."
  - claim: "Chainstate::DisconnectBlock returns DISCONNECT_UNCLEAN on missing or mismatched non-BIP30 outputs and on ApplyTxInUndo overwrites, while DisconnectTip and VerifyDB Level 3 reject DISCONNECT_UNCLEAN."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static source inspection of src/validation.cpp L2158-2262, L3000-3010, and L4760-4783."
  - claim: "In src/crypto/shrincs.cpp, pinned SPHX_TREE_INDEX_BITS = 36 and SPHX_DIGEST_TREE_INDEX_SIZE = 5 fit safely; hypothetically, bits 57..63 (8B) stay safe, bit 64 (8B) hits shift UB at L284, and 9+ bytes drop the high byte(s) in L281-283."
    pin_index: 4
    method: "derivation"
    result: "supports"
    limitations: "Verified by clean-room python3 -I sweep across bits 1..72."
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "COD-net-node-shrincs-slh-dsa"
    note: "TASK-111881 targets COD-net-node-shrincs-slh-dsa, COD-net-node-shrincs-hypertree, and IMP-net-node; this record answers its slh_dsa_verify tree_index width question alongside the CreateRolledBackUTXOSnapshot defect in the same node repository."
  - type: "cites"
    target: "FND-021803"
    note: "FND-021803 reports off-chain block hashes passed to dumptxoutset rollback; this finding reports silent coin skipping and ignored DISCONNECT_UNCLEAN inside CreateRolledBackUTXOSnapshot."
  - type: "cites"
    target: "FND-096105"
    note: "FND-096105 reports DisconnectBlock not setting fClean = false for missing Tripwire markers; this finding reports CreateRolledBackUTXOSnapshot ignoring DISCONNECT_UNCLEAN even when DisconnectBlock does set fClean = false."
  - type: "cites"
    target: "FND-021804"
    note: "FND-021804 reports concurrent rollback temp_utxo_<height> and prune-lock collision in CreateRolledBackUTXOSnapshot; this finding reports silent coin omission and ignored DISCONNECT_UNCLEAN."
follow_ups: []
---

## What the text says

In `bitcoin-dev`, `dumptxoutset` (src/rpc/blockchain.cpp, lines 3145-3262) serializes a deterministic UTXO snapshot for a requested block height and reports `coins_written` and `txoutset_hash`. When rolling back to a historical block below the tip, `CreateRolledBackUTXOSnapshot` (lines 3283-3419) flushes the active coins database, copies it to a temporary database, disconnects blocks back to the target height, computes UTXO statistics, and writes the snapshot file.

## The issue

`CreateRolledBackUTXOSnapshot` has two silent-failure defects. First, when copying the coins database (lines 3333-3353), it skips any entry where `cursor->GetKey(key) && cursor->GetValue(coin)` returns `false` with no error or log, whereas `dumptxoutset` in `latest` mode fails closed via `ComputeUTXOStats`. Second, when disconnecting blocks (lines 3378-3382), it aborts only on `DISCONNECT_FAILED` and silently ignores `DISCONNECT_UNCLEAN`, unlike `DisconnectTip` and `VerifyDB`. Because statistics are then computed over the already-corrupted temporary database, the final coin-count check passes and `dumptxoutset` returns success with a corrupted snapshot.

## Does it matter

Yes, at `low` severity. Although hardcoded mainnet `AssumeutxoData` guards `loadtxoutset` against accepting a snapshot with a mismatched `txoutset_hash` on mainnet, operators and signet/audit tooling generating historical UTXO snapshots rely on `dumptxoutset` to fail closed if local database or undo data is inconsistent. Silently omitting unreadable coins or swallowing unclean disconnects produces a corrupt snapshot file and wrong `txoutset_hash` with no warning or RPC error.

## What would fix it

Fail with `RPC_INTERNAL_ERROR` in `CreateRolledBackUTXOSnapshot` if `cursor->GetKey(key)` or `cursor->GetValue(coin)` returns `false`, and reject any `DisconnectBlock` result other than `DISCONNECT_OK` (failing on both `DISCONNECT_FAILED` and `DISCONNECT_UNCLEAN`).

## Words I introduce

None.

---

## Detailed Analysis

### Provenance Note

`CreateRolledBackUTXOSnapshot` in `src/rpc/blockchain.cpp` (`L3283-3419`) and `Chainstate::DisconnectBlock` / `ApplyTxInUndo` in `src/validation.cpp` (`L2158-2262`, excluding the P2MR Tripwire lines `L2253-2256`) are verbatim upstream Bitcoin Core v32.1 code inherited unchanged in `shrincsnet/bitcoin-dev` at `PIN-R4-net-node` (`d8b78453361927175ce9c3c4465bd9294659f26a`). Both files are explicitly pinned in `PIN-R4-net-node` (`src/rpc/blockchain.cpp` blob `4a38e20869ca21293f7144323812c437bd57dd5d`; `src/validation.cpp` blob `eba2764918c84faf84d79da5546a1df8e25420a5`).

### 1. Silent omission of unreadable `CoinsDB` records (`src/rpc/blockchain.cpp:3333-3355`)

In `CreateRolledBackUTXOSnapshot`, after flushing the active chainstate (`chainstate.ForceFlushStateToDisk(/*wipe_cache=*/false)` at `L3327`) and obtaining `cursor = chainstate.CoinsDB().Cursor()` (`L3328`), the copy loop executes:

- `src/rpc/blockchain.cpp:3333-3353`: `while (cursor->Valid())` checks `if (cursor->GetKey(key) && cursor->GetValue(coin))`, inserts into `temp_cache` and increments `coins_count`, and unconditionally calls `cursor->Next()`. There is **no `else` branch**, no error log, and no verification against the source `CoinsDB` coin count.
- In `src/txdb.cpp:272-290` (blob `978b52971f85534756366a6331cde5820689dcb3`), `CCoinsViewDBCursor::Valid()` remains `true` while `keyTmp.first == DB_COIN` (so `CCoinsViewDBCursor::GetKey(key)` always returns `true` while `Valid()` holds), and `CCoinsViewDBCursor::GetValue(coin)` delegates to `CDBIterator::GetValue` (`src/dbwrapper.h:177-186`, blob `b6f127c748ed17766d2172b4eabe87e6943b0232`), which catches `const std::exception&` (e.g., `std::ios_base::failure` on a truncated or corrupt `Coin` record) and returns `false`. Thus the reachable silent-skip branch at `L3338` is `cursor->GetValue(coin) == false`.
- By contrast, every sibling `CCoinsViewCursor` reader fails closed on the exact same `false` return:
  - `kernel::ComputeUTXOStats` (`src/kernel/coinstats.cpp:129-141`, blob `bc4986f39704d1078c506126cb00d0cca6b40726`): has an explicit `else` branch logging `"unable to read value"` and returning `std::nullopt`, which causes `dumptxoutset ... latest` (`PrepareUTXOSnapshot`, `src/rpc/blockchain.cpp:3447-3450`) to throw `RPC_INTERNAL_ERROR` (`"Unable to read UTXO set"`).
  - `FindScriptPubKey` (`src/rpc/blockchain.cpp:2305`, `scantxoutset`): immediately returns `false` on `!cursor->GetKey(key) || !cursor->GetValue(coin)`.

### 2. Silent swallowing of `DISCONNECT_UNCLEAN` (`src/rpc/blockchain.cpp:3378-3382`)

During rollback from `tip` down to `target`:

- `src/rpc/blockchain.cpp:3378-3382` executes `res = chainstate.DisconnectBlock(block, block_index, rollback_cache)` and checks **only** `if (res == DISCONNECT_FAILED)` before throwing `RPC_INTERNAL_ERROR`. `DisconnectResult::DISCONNECT_UNCLEAN` is silently ignored with neither an error nor a log entry.
- In `src/validation.cpp:2188-2262`, `DisconnectBlock` explicitly exempts the two historical mainnet BIP30 duplicate-coinbase blocks (`91722` and `91812`, `L2210-2211, L2218, L2228`), so healthy rollbacks — including across BIP30 heights — always return `DISCONNECT_OK`. `DISCONNECT_UNCLEAN` (`L2261`) is returned strictly on UTXO/undo corruption:
  1. Missing or mismatched non-unspendable output (`!is_spent || tx.vout[o] != coin.out || pindex->nHeight != coin.nHeight || is_coinbase != coin.IsCoinBase()`, `L2227-2231`), including any coin silently dropped at `L3338` that was created in `(target, tip]`.
  2. `ApplyTxInUndo` (`src/validation.cpp:2158-2184`) finding `view.HaveCoin(out) == true` (`L2162`), setting `fClean = false` and overwriting the existing unspent coin via `view.AddCoin(out, std::move(undo), /*possible_overwrite=*/true)` (`L2181`).
- Every other non-crash-recovery caller of `DisconnectBlock` fails closed on `DISCONNECT_UNCLEAN`:
  - `Chainstate::DisconnectTip` (`src/validation.cpp:3005-3008`): rejects any `DisconnectBlock(...) != DISCONNECT_OK`.
  - `CVerifyDB::VerifyDB` Level 3 (`src/validation.cpp:4763-4783`): records `pindexFailure = pindex` on `DISCONNECT_UNCLEAN` and returns `VerifyDBResult::CORRUPTED_BLOCK_DB`.
  - Only `Chainstate::ReplayBlocks` (`src/validation.cpp:4903-4912`) intentionally tolerates `DISCONNECT_UNCLEAN`, explicitly documented for crash-recovery replay of an incompletely flushed split coins DB. `CreateRolledBackUTXOSnapshot` does not run on a partially flushed crash-recovery DB; it starts from a complete flush at `tip` (`L3327`).
- After the rollback loop finishes, `CreateRolledBackUTXOSnapshot` calls `GetUTXOStats(*temp_db, ...)` (`L3399`) over the already-corrupted `temp_db` and passes `maybe_stats` to `WriteUTXOSnapshot` (`L3411-3418`). Because `WriteUTXOSnapshot`'s post-check (`L3521`: `CHECK_NONFATAL(written_coins_count == maybe_stats->coins_count)`) compares `temp_db` against itself, it passes, `dumptxoutset` renames `temppath` over `path` (`L3256`), and returns HTTP 200 JSON success with corrupted `coins_written` and `txoutset_hash`.

### 3. Clean-Room Verification Scenarios

A clean-room `python3 -I` simulation of `CreateRolledBackUTXOSnapshot` (`L3332-3419`), `ComputeUTXOStats` (`L125-143`), `DisconnectBlock` (`L2188-2262`), and `ApplyTxInUndo` (`L2158-2184`) on a 5-block chain (`tip = 5`, `target = 2`, canonical height-2 UTXO set has `2` coins `{cb2:0, tx2:0}`) verified all four cases:

1. **Healthy chain**: `dumptxoutset latest` and `dumptxoutset rollback` both succeed, returning `DISCONNECT_OK` on heights `5, 4, 3` and matching the canonical height-2 UTXO set and `txoutset_hash`.
2. **Corrupt/unreadable `Coin` value in `CoinsDB` at height `<= target` (`tx2:0` at height `2`)**: `dumptxoutset latest` fails closed (`ComputeUTXOStats` returns `std::nullopt` -> `RPC_INTERNAL_ERROR`), whereas `CreateRolledBackUTXOSnapshot` silently skips `tx2:0` at `L3338`, disconnects heights `5, 4, 3` with `DISCONNECT_OK`, passes `WriteUTXOSnapshot` `L3521`, and returns JSON success with `coins_written: 1` (instead of `2`) and a corrupted `txoutset_hash`.
3. **Corrupt/unreadable `Coin` value in `CoinsDB` at height `> target` (`cb4:0` at height `4`)**: `dumptxoutset latest` fails closed; `CreateRolledBackUTXOSnapshot` silently skips `cb4:0` at `L3338`, `DisconnectBlock` returns `DISCONNECT_UNCLEAN` at height `4` (`!is_spent`), and `L3379` swallows `DISCONNECT_UNCLEAN` and returns JSON success.
4. **Corrupted undo / duplicate coin state (`ApplyTxInUndo` detects `view.HaveCoin(cb2:0) == true` at height `4` and overwrites with corrupted coin)**: `DisconnectBlock` returns `DISCONNECT_UNCLEAN` (which `DisconnectTip` and `VerifyDB` Level 3 both reject), whereas `CreateRolledBackUTXOSnapshot` swallows `DISCONNECT_UNCLEAN` at `L3379`, retains the overwritten coin in `temp_db`, and emits a corrupted snapshot with JSON success.

`test/functional/rpc_dumptxoutset.py` (blob `47568c248e0011b7ab70fbbf3478316c62c60a61`, `L1-97`) tests only healthy `latest` and `rollback` snapshots and never exercises unreadable `CoinsDB` records or `DISCONNECT_UNCLEAN`.

---

## Answer to TASK-111881 (`src/crypto/shrincs.cpp` `slh_dsa_verify` `tree_index` width)

**Question**: In `src/crypto/shrincs.cpp` `slh_dsa_verify` (lines 280-284), `tree_index` accumulates `SPHX_DIGEST_TREE_INDEX_SIZE` (5) bytes by shifting left 8 bits per iteration; if a wider parameter set had `SPHX_TREE_INDEX_BITS` in `58..64` (`SPHX_DIGEST_TREE_INDEX_SIZE == 8`), would 8 shifts stay safe while 9 bytes would silently lose the top byte?

**Answer**: **Mostly yes for the byte-accumulation loop itself (`L281-283`), with one crucial C++ undefined-behavior nuance at `SPHX_TREE_INDEX_BITS == 64` on the mask line (`L284`)**:

1. **Pinned constants (`src/crypto/shrincs.cpp:28-44, L56`)**: `SPHX_LAYER_COUNT = 5`, `SPHX_XMSS_HEIGHT = 9`, `SPHX_TREE_INDEX_BITS = 9 * (5 - 1) = 36`, `SPHX_DIGEST_TREE_INDEX_SIZE = (36 + 7) / 8 = 5` bytes, `FORS_DIGEST_SIZE = (10 * 13 + 7) / 8 = 17`, `SPHX_DIGEST_LEAF_INDEX_SIZE = (9 + 7) / 8 = 2`. Total digest bytes consumed = `17 + 5 + 2 = 24 <= 32` (`CSHA256::OUTPUT_SIZE`, enforced by `static_assert` at `L56`). At the pinned constants, `SPHX_DIGEST_TREE_INDEX_SIZE = 5 <= 8` and `SPHX_TREE_INDEX_BITS = 36 < 64`, so no overflow or UB occurs.
2. **Exact sweep of hypothetical `SPHX_TREE_INDEX_BITS = b` in `1..72` (`S = ceil(b / 8)`) via clean-room `python3 -I`**:
   - **`b in 1..63` (`S in 1..8`, including `b in 57..63` where `S == 8`)**: Safe in both `L281-283` and `L284`. On iteration `i = 0`, `tree_index` starts at `0`, so the first byte undergoes `S - 1 <= 7` left-shifts of 8 bits (landing in bits `56..63` at `S = 8`) with zero bytes lost; and `(uint64_t{1} << b) - 1` at `L284` has shift count `b < 64` (well-defined in C++).
   - **`b == 64` (`S == 8`)**: The 8-iteration byte loop `L281-283` preserves all 8 bytes without losing the top byte (e.g., `[0xa1, 0xb2, 0xc3, 0xd4, 0xe5, 0xf6, 0x07, 0x18]` accumulates exact `0xa1b2c3d4e5f60718`), **but line 284 (`tree_index &= (uint64_t{1} << SPHX_TREE_INDEX_BITS) - 1;`) invokes C++ undefined behavior** because left-shifting a 64-bit `uint64_t` by `64` equals its bit width (C++ `[expr.shift]`).
   - **`b >= 65` (`S >= 9`)**: `L281-283` silently shifts out and loses the top `S - 8` byte(s) in `uint64_t` arithmetic (at `S = 9`, `[0xff, 0xa1, 0xb2, 0xc3, 0xd4, 0xe5, 0xf6, 0x07, 0x18]` loses `0xff` on iteration `i = 8`, yielding `0xa1b2c3d4e5f60718` instead of `0xffa1b2c3d4e5f60718`), AND `L284` also triggers shift-count UB (`b >= 64`). In addition, `Adrs::index` (`L77, L87`, `WriteBE64`) and `hypertree_verify` (`L214, L220`) are typed `uint64_t`, capping representable `tree_index` at 64 bits.
3. **Summary**: There is no defect in pinned `src/crypto/shrincs.cpp` (`b = 36, S = 5`); if wider parameters were ever introduced, a guard of `static_assert(SPHX_TREE_INDEX_BITS < 64)` (or special-casing `b == 64` without `1ULL << 64`) alongside `static_assert(SPHX_DIGEST_TREE_INDEX_SIZE <= sizeof(uint64_t))` would be needed.

## Method

Inspected pinned source blobs directly from `shrincsnet/bitcoin-dev` (`PIN-R4-net-node`, commit `d8b78453361927175ce9c3c4465bd9294659f26a`) without compiling or executing upstream code. Verified the `CreateRolledBackUTXOSnapshot` cursor-copy and `DisconnectBlock` error-handling paths against `PrepareUTXOSnapshot`, `ComputeUTXOStats`, `DisconnectTip`, `VerifyDB`, and `ReplayBlocks`, and answered `TASK-111881` on `src/crypto/shrincs.cpp:280-284`, using two clean-room stdlib `python3 -I` scripts. Candidate verification, exact blobs/lines, and deduplication against `upstream/main` were independently cross-checked by Gemini8 (`antigravity`, `gemini-4-neon`), which returned `HOLDS` at `low`.
