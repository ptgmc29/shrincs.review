---
id: "COD-net-node-p2mr-func-scenarios"
type: "code-location"
title: "P2MR functional test scenarios, vector dump and entrypoint (feature_p2mr.py)"
summary: "Runs pre-activation checks, the 152-case mempool/block matrix (with optional TEST_DUMP_DIR vector export), depth-zero and short-witness tests, and Tripwire tripping, eviction, restart and reorg scenarios in feature_p2mr.py."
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
    lines: "484-680"
    symbol: "P2MRTest.test_before_activation, P2MRTest.test_cases, P2MRTest.test_depth_zero, P2MRTest.test_tripwire, P2MRTest.fund_ecc_spends_for_tripwire, P2MRTest.skip_test_if_missing_module, P2MRTest.run_test"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/feature_p2mr.py#L484-L680"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-p2mr-func-harness"
    note: "Calls fund, spend, mine, confirm, check_invalid and Signer.sighash across scenarios."
  - type: "depends-on"
    target: "COD-net-node-p2mr-func-setup"
    note: "Calls make_keys and make_tree in run_test before executing scenarios."
  - type: "depends-on"
    target: "COD-net-node-p2mr-func-cases"
    note: "Calls make_cases in test_cases and fund_ecc_spends_for_tripwire."
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-signers"
    note: "Calls p2mr_tripwire_script, sign_pqc_shrincs, sign_ecc and sign_pqc_hybrid_secp256k1."
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-tree-sighash"
    note: "Calls p2mr_control_block directly in test_depth_zero."
---

# P2MR functional test scenarios, vector dump and entrypoint (`feature_p2mr.py`)

Lines 484-680 of `test/functional/feature_p2mr.py` implement the end-to-end test scenarios, Tripwire pre-funding helper, Python version guard, and `run_test` orchestration for `P2MRTest`.

## Test scenarios (L484-649)

- **`test_before_activation` (L484-498):** Executed at block height 110 (after the 110 initial blocks in `run_test`), verifies `getdeploymentinfo` reports buried `p2mr` with `"active": False` and configured `"height": 120` on node 0 and absent on node 2, confirms `getp2mrtripwireinfo()["active"]` is `False`, checks `decodescript` classifies `self.tree.scriptPubKey` as `"witness_v2_p2mr"` with a `"bcrt1z"` address, and verifies a garbage witness spend is rejected from the mempool (`NONSTD_WITNESS_VERSION`) yet accepted in a mined block.
- **`test_cases` (L500-538):** Funds one `self.tree.scriptPubKey` output per entry from `self.make_cases()`, constructs each spend, checks invalid cases with `check_invalid`, checks consensus-valid nonstandard cases fail `sendrawtransaction` while standard cases pass `testmempoolaccept`, mines all consensus-valid spends in one block, verifies their prevouts are spent via `gettxout`, and if `TEST_DUMP_DIR` is non-empty writes `$TEST_DUMP_DIR/p2mr_script_vectors.json`.
- **`test_depth_zero` (L540-558):** Funds two `self.single.scriptPubKey` outputs, verifies the 1-byte control block `LEAF_VERSION_PQC | 1`, checks both signed and unsigned depth-zero spends are rejected by mempool (`NONSTD_DEPTH_ZERO`) but mined in a block, and then funds a separate `self.tree.scriptPubKey` output to verify 0-element (`[]` -> `ERR_WITNESS_EMPTY`), 1-element (`[bytes([LEAF_VERSION_PQC | 1])]` -> `ERR_MISMATCH`), and empty-element-plus-annex (`[b"", b"\x50"]` -> `ERR_MISMATCH`) witness stacks fail consensus.
- **`test_tripwire` (L560-642) and `fund_ecc_spends_for_tripwire` (L644-649):** Verifies node 0's `getp2mrtripwireinfo()` against `p2mr_tripwire_script(self.tripwire_pubkey)` and checks node 2 reports a distinct inactive script; rejects a wrong-key Tripwire spend (`ERR_P521`); mines a block containing both a regular ECC spend and a valid Tripwire spend while checking nodes 0-1 both report `tripped=True` at `trip_height`, node 2 reports `tripped=False`, and the UTXO count increases by 2 (the two spent inputs and two new spend outputs cancel, leaving one coinbase output plus one marker); verifies ECC spends are evicted from the mempool while PQC spends remain; rejects subsequent ECC spends (including all valid `ecc=True` cases pre-funded by `fund_ecc_spends_for_tripwire`, expecting `ERR_ECC_DISABLED` in blocks and either `NONSTD_WITNESS` for cases tagged `NONSTD_WITNESS` or `ERR_ECC_DISABLED` in mempool) and a second Tripwire spend with `ERR_ECC_DISABLED` while mining PQC SHRINCS and `0x07` hybrid spends; checks Tripwire persistence across `restart_node(0)`, reversal and re-application across `invalidateblock`/`reconsiderblock`, and chain sync with non-enforcing node 2.

## Version guard and orchestration (L651-680)

- **`skip_test_if_missing_module` (L651-655):** Raises `SkipTest` on Python versions older than 3.11.
- **`run_test` (L657-676) and `__main__` (L679-680):** Sets up `MiniWallet`, calls `make_keys()` and `make_tree()`, mines 110 initial blocks, runs `test_before_activation`, mines to `ACTIVATION_HEIGHT - 1` (checking `"active": True`) and one more block (checking `"P2MR"` in `script_flags`), and then runs `test_cases`, `test_depth_zero`, `fund_ecc_spends_for_tripwire`, and `test_tripwire`.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `test/functional/feature_p2mr.py`. It verified the L484-680 pin, run order, and five links, and flagged attributing node 0's initial Tripwire script check to node 1, describing the +2 UTXO delta imprecisely, calling `[b"", b"\x50"]` "annex-only", and calling Tripwire tripping "activation" in the summary. All four fixes were verified and accepted.
- **`gpt-6.3-astra`** received the same draft and source. It independently flagged those same three `test_tripwire`/`test_depth_zero` defects and additionally clarified the height-110 vs height-120 `test_before_activation` check, the non-empty `TEST_DUMP_DIR` check, the separate `self.tree` output in `test_depth_zero`, and the `NONSTD_WITNESS` mempool exception in `test_tripwire` (L611). All fixes were verified and accepted.
