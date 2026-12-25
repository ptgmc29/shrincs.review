---
id: "COD-net-node-p2mr-func-harness"
type: "code-location"
title: "P2MR functional test harness, transaction builders and RPC assertions (feature_p2mr.py)"
summary: "Defines Signer, bit-flip helper flip, 3-node P2MR/Tripwire test configuration in set_test_params, and the fund, spend, mine, confirm and check_invalid helpers driving mempool and block checks in feature_p2mr.py."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - tool: "claude"
      model: "claude-opus-5-5"
      role: "hostile object-review gate"
    - tool: "codex"
      model: "gpt-6.3-astra"
      role: "hostile object-review gate"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-net-node"
    path: "test/functional/feature_p2mr.py"
    blob: "3e9387acd9aec9119c7053ecd25b466d0b985882"
    lines: "126-199"
    symbol: "Signer, flip, P2MRTest.set_test_params, P2MRTest.fund, P2MRTest.spend, P2MRTest.mine, P2MRTest.confirm, P2MRTest.check_invalid"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/feature_p2mr.py#L126-L199"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-tree-sighash"
    note: "Calls p2mr_sighash in Signer.sighash and p2mr_control_block in P2MRTest.spend."
  - type: "depends-on"
    target: "COD-net-node-p521-test-reference"
    note: "Calls p521.generate_key in set_test_params to derive the test Tripwire key pair."
---

# P2MR functional test harness, transaction builders and RPC assertions (`feature_p2mr.py`)

Lines 126-199 of `test/functional/feature_p2mr.py` provide the signing context, byte-mutation utility, 3-node network setup, and transaction funding, spending, mining, and rejection helpers for `P2MRTest`. Module-level definitions at L83-123 declare `ACTIVATION_HEIGHT = 120`, `AMOUNT = 100_000`, `FEE = 20_000`, `ANYONE = "raw(51)"`, expected script/policy error strings (`ERR_*`, `NONSTD_*`), and the `Case` namedtuple.

## Signing context and mutation utility (L126-142)

- **`Signer` (L126-136):** Holds `(tx, spent, leaf, annex)` for a single-input spend and exposes `sighash(hash_type=SIGHASH_ALL, key_version=0)`, which delegates to `p2mr_sighash(self.tx, [self.spent], hash_type, 0, self.leaf, key_version=key_version, annex=self.annex)`.
- **`flip(data, pos=0)` (L139-142):** Returns a copy of `data` with bit 0 of byte `pos` XOR-flipped.

## Node setup and transaction helpers on `P2MRTest` (L145-199)

- **`set_test_params(self)` (L146-157):** Configures 3 clean-chain nodes with `rpc_timeout = 240` and derives `(self.tripwire_seckey, self.tripwire_pubkey)` via `p521.generate_key(b"tripwire")`. Nodes 0 and 1 receive `-testactivationheight=p2mr@120`, `-testp2mrtripwirekey={self.tripwire_pubkey.hex()}`, and `-acceptnonstdtxn=0`; node 2 receives only `-acceptnonstdtxn=0` so P2MR remains inactive on node 2.
- **`fund(self, scripts)` (L159-166):** Creates one `MiniWallet` self-transfer transaction paying `AMOUNT` satoshis to each script in `scripts` (deducting `AMOUNT * len(scripts) + FEE` from change output 0), broadcasts it via node 0, and returns `(COutPoint, CTxOut)` pairs for outputs `1..len(scripts)`.
- **`spend(self, outpoint, spent, leaf, case)` (L168-186):** Builds a version-2 transaction spending `outpoint` (`nSequence=0xfffffffd`) to `AMOUNT - FEE` at the wallet output script, computes the base stack via `case.stack(Signer(...))`, applies optional `case.script` and `case.control` transforms to `bytes(leaf.script)` and `p2mr_control_block(leaf)`, appends `[script, control]` and optional `case.annex`, and attaches the witness.
- **`mine(self, txs=())` (L188-190) and `confirm(self)` (L192-194):** `mine` calls `generateblock` on node 0 paying `ANYONE` with the given raw transactions and syncs blocks; `confirm` mines 1 block from node 0's mempool via `generate` and syncs.
- **`check_invalid(self, tx, error, mempool_error=None)` (L196-199):** Asserts that `sendrawtransaction` fails with RPC code `-26` matching `mempool_error or error`, and `generateblock` fails with RPC code `-25` matching `error`.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `test/functional/feature_p2mr.py`, verified the L126-199 range, symbols, RPC error codes (-26/-25), and both direct call dependencies, and returned `OK`.
- **`gpt-6.3-astra`** received the same draft and source, verified all constants, 3-node configuration, funding/spending helpers, and links, and returned `OK`.
