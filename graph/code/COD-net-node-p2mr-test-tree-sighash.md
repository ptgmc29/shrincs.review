---
id: "COD-net-node-p2mr-test-tree-sighash"
type: "code-location"
title: "P2MR tree construction, control block and sighash helpers (p2mr.py, script.py)"
summary: "Constructs witness-v2 P2MR outputs and leaf metadata via taproot_tree_helper, builds P2MR control blocks with the leaf version's lowest bit set and no internal key, and computes BIP-342 script-path sighashes with a configurable key_version byte."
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
    path: "test/functional/test_framework/p2mr.py"
    blob: "c60c44d37441c2a1f128e05fe415a28bc49f39b3"
    lines: "55-74"
    symbol: "p2mr_construct, p2mr_control_block, p2mr_sighash"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/p2mr.py#L55-L74"
  - pin: "PIN-R4-net-node"
    path: "test/functional/test_framework/script.py"
    blob: "4db7bd882bbd698b400f2241ea2a0bcd2a36f683"
    lines: "817-855"
    symbol: "TaprootSignatureMsg"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/script.py#L817-L855"
links:
  - type: "part-of"
    target: "IMP-net-node"
---

# P2MR tree construction, control block and sighash helpers (`p2mr.py`, `script.py`)

`test/functional/test_framework/p2mr.py` (L55-74) and `test/functional/test_framework/script.py` (L817-855) implement P2MR script-tree construction, control-block encoding, and key-versioned script-path sighash calculation for the Python test framework. Module constants and namedtuples at `p2mr.py` L29-52 define `LEAF_VERSION_PQC = 0xc2`, `LEAF_VERSION_ECC = 0xc4`, PQC key-type bytes (`0x01`, `0x03`, `0x07`), `ECC_KEY_VERSION_HYBRID_SECP256K1 = 0x06`, key/signature/element size constants, `P2MRInfo(scriptPubKey, leaves, merkle_root)`, and `P2MRLeafInfo(script, version, merklebranch, leaf_hash)`.

## Tree, control block and sighash wrappers (`test_framework/p2mr.py` L55-74)

- **`p2mr_construct(scripts)` (L55-62):** Delegates `(name, script, leaf_version)` trees to `taproot_tree_helper(scripts)`, maps each returned named leaf into a `P2MRLeafInfo` (unnamed leaves are omitted by `taproot_tree_helper`), and returns `P2MRInfo(CScript([OP_2, h]), leaves, h)`—producing a witness-v2 P2MR output committing to the 32-byte Merkle root `h` for any nonempty tree (or `CScript([OP_2, bytes()])` when `scripts` is empty).
- **`p2mr_control_block(leaf)` (L65-67):** Encodes `bytes([leaf.version | 1]) + leaf.merklebranch`, unconditionally setting the lowest bit of the leaf-version byte and omitting any 32-byte Taproot internal key.
- **`p2mr_sighash(tx, spent_utxos, hash_type, input_index, leaf, *, key_version=0, **kwargs)` (L70-74):** Defaults `codeseparator_pos` to `0xffffffff` and forwards to `TaprootSignatureHash` with `scriptpath=True`, `leaf_script=leaf.script`, `leaf_ver=leaf.version`, and `key_version=key_version`.

## Parameterized `key_version` in BIP-341/342 sighash (`test_framework/script.py` L817-855)

- **`TaprootSignatureMsg(..., key_version=0)` (L817-855):** Adds keyword-only parameter `key_version=0` to the signature at L817 and serializes `bytes([key_version])` inside the `if scriptpath:` branch at L855 immediately after the `TapLeaf` tagged hash (L854), so `p2mr_sighash` can supply per-key-type `key_version` values through `TaprootSignatureHash`.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `test/functional/test_framework/p2mr.py` and `script.py`. It flagged the `script.py` pin extending to L861 instead of the scoped L817-855 `key_version` change, and flagged "odd-parity" as misleading for `leaf.version | 1`. Both were verified and accepted.
- **`gpt-6.3-astra`** received the same draft and sources. It independently flagged "odd-parity", noted that `taproot_tree_helper` returns `bytes()` for an empty tree and omits unnamed leaves from the returned list, and flagged the length-assertion phrasing. All points were verified and accepted.
