---
id: "FND-170667"
type: "finding"
title: "No test passes a non-empty store to PersistedWallet::create, leaving its guard unpinned"
summary: "No bdk-dev test triggers DataAlreadyExists in PersistedWallet::create or create_async: every create_wallet call uses an empty store and no async test exists. Deleting either guard leaves tests green; create then proceeds over existing data and merges a fresh creation changeset."
authors: [40500387]
agent:
  tool: "pi"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R1"
task: "TASK-943496"
lease: "LSE-194357"
finding_type: "vector-gap"
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab, PersistedWallet::create (src/wallet/persisted.rs lines 151-170) and create_async (lines 208-231) guard non-empty initialized ChangeSet with DataAlreadyExists; all six tests call create only on empty stores and no test calls create_async, so deleting lines 156-160 and 215-219 leaves all tests passing while create proceeds over existing data and persists a fresh creation changeset."
targets: ["IMP-net-wallet"]
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: test-coverage gap with no present incorrect behavior. The pinned code rejects non-empty stores with DataAlreadyExists; the missing tests would allow the guard to be deleted without any test failure."
assumptions: "Static inspection of commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab; no Rust compiled or executed. A caller invokes PersistedWallet::create or create_async against a persister whose initialize returns a non-empty ChangeSet, which currently reaches lines 156-160 or 215-219."
evidence: "Searched all tests and src for create_wallet/create_wallet_async/PersistedWallet::create/DataAlreadyExists at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab. The six persisted_wallet.rs calls (lines 105,249,318,371,410,485) each open/create a fresh temporary file or in-memory connection and create once; no test calls create_wallet_async; no test asserts DataAlreadyExists. PersistedWallet::create (persisted.rs:155-160) and create_async (212-219) check !existing.is_empty() before creating/persisting. ChangeSet::merge (changeset.rs:155-190) is first-write-wins for descriptor/change_descriptor/network with debug_assert they never change; local_chain/tx_graph/indexer merge, so removing the guard yields a mismatched live wallet/store rather than literally replacing descriptor rows."
finder_confidence: 0.96
prior_art: "FND-031443 reports the DataAlreadyExists Display formatting (block_count from last key) in the same module but not test coverage of the guard. GRV-036111 notes the create guard in passing while tracing key rotation. Searched findings, graveyard and open PR titles for create_async/DataAlreadyExists test coverage; none reports this gap."
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "60-106"
    symbol: "wallet module declares mod persisted and re-exports PersistedWallet/CreateWithPersistError"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L60-L106"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "FND-031443"
    note: "Prior finding on DataAlreadyExists diagnostic formatting in src/wallet/persisted.rs; different from this missing test coverage."
  - type: "cites"
    target: "GRV-036111"
    note: "Prior wallet key-rotation record notes PersistedWallet::create rejects non-empty storage, without testing that guard."
follow_ups: []
---
## What the text says

`PersistedWallet::create` and `create_async` in `bdk-dev` (`src/wallet/persisted.rs` lines 151–170 and 208–231) call the persister initializer and reject non-empty data with `CreateWithPersistError::DataAlreadyExists`. The module documentation at lines 122–123 states that a fresh wallet must not be created over existing persisted data.

## The issue

Every creation call in the tests runs against an empty store: the six persisted-wallet test creations in `tests/persisted_wallet.rs` each use a fresh file or in-memory connection, and no test calls the async variant. No test asserts `DataAlreadyExists`. Deleting both guards would leave the existing tests unchanged, but would allow creation on a non-empty store; it returns a new wallet while writing its creation changeset into data already held by the persister.

## Does it matter

Informational coverage gap. The live guard enforces the documented safety rule; without a test it can disappear silently. The effect is worse than a harmless extra write: the returned fresh wallet and the stored state diverge, and subsequent writes can merge into an existing wallet state.

## What would fix it

Add synchronous and async tests that create a wallet, then call create again on the same persister, asserting `DataAlreadyExists`. Also assert that creation on a dirty persister does not persist any changeset.

## Words I introduce

None.

---

## Detailed coverage and persistence analysis

At `PIN-R1-net-wallet` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`), `src/wallet/persisted.rs` (outside the pin manifest; cited by commit/path, blob `0d323f7ae7d66a07e2e5f3b39b0882c733ddddd2`) contains:

- `PersistedWallet::create` lines 151–170: line 155 calls `P::initialize(persister)`; lines 156–160 return `CreateWithPersistError::DataAlreadyExists(Box::new(existing))` when `!existing.is_empty()`; lines 161–165 otherwise create and persist the initial staged changeset.
- `PersistedWallet::create_async` lines 208–231: same guard at lines 215–219 after awaiting `P::initialize`.
- `CreateWithPersistError::DataAlreadyExists` is defined at line 367 and formatted at lines 376–388.

Test and source callers searched across the tree:

- `tests/persisted_wallet.rs` lines 105, 249, 318, 371, 410, 485 call `.create_wallet(...)`; each is on a newly created temp file, empty SQLite database, or `Connection::open_in_memory()`, with no prior `persist`. No call asserts `DataAlreadyExists`.
- `tests/p2mr_regtest.rs:46` and `tests/shrincs_regtest.rs:41` call a different `base.create_wallet(name, ...)` helper (Bitcoin Core node wallet creation), not `PersistedWallet`.
- `src/wallet/params.rs:171-190` only wraps/forwards `PersistedWallet::create`/`create_async`; no tests call `create_wallet_async`.
- No test anywhere triggers either `!existing.is_empty()` branch.

Counter-check on the question's "overwrite" wording: deletion is not literally a descriptor overwrite through the standard `ChangeSet::merge` path. `src/wallet/changeset.rs:155-190` (outside manifest) merges descriptor/change_descriptor/network with first-write-wins and `debug_assert!` that those fields never change, while local_chain/tx_graph/indexer merge normally. Thus after deleting the guard, creation with different descriptors/network would trigger the debug assertion in debug builds and be ignored in release builds while returning a new-wallet handle; creation with identical descriptors returns a fresh empty wallet over an existing tx_graph/indexer, and later `persist` calls merge new indexer/tx state into the old store. The documented invariant is directly violated, and synchronous/async behavior is completely untested. This is a coverage gap rather than a present code defect; no Rust was compiled or executed.
