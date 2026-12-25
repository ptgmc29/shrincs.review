---
id: "COD-net-node-p2mr-func-setup"
type: "code-location"
title: "P2MR functional test key derivation and 40-leaf script tree setup (feature_p2mr.py)"
summary: "Derives deterministic SHRINCS, P-521 and secp256k1 key sets in make_keys and builds a 40-leaf P2MR script tree spanning PQC, ECC, malformed-key and unknown-version leaves plus a depth-zero single-leaf tree in make_tree."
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
    lines: "201-266"
    symbol: "P2MRTest.make_keys, P2MRTest.make_tree"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/feature_p2mr.py#L201-L266"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-keys"
    note: "Calls ShrincsKey, generate_secp256k1_key, and the PQC and ECC public-key encoders."
  - type: "depends-on"
    target: "COD-net-node-p521-test-reference"
    note: "Calls p521.generate_key to derive two deterministic P-521 key pairs."
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-tree-sighash"
    note: "Calls p2mr_construct to assemble self.tree and self.single."
---

# P2MR functional test key derivation and 40-leaf script tree setup (`feature_p2mr.py`)

Lines 201-266 of `test/functional/feature_p2mr.py` construct the deterministic key material and the P2MR script trees used across all functional test scenarios.

## Key generation (`make_keys`, L201-209)

`make_keys` initializes seven test key pairs on `self`:

- Three `ShrincsKey` instances: `shrincs1` (`b"one"`, unbalanced `depth=60`), `shrincs2` (`b"two"`, `balanced=True`, `depth=5`), and `shrincs3` (`b"three"`, unbalanced `depth=60`).
- Two P-521 key pairs via `p521.generate_key`: `(p521_seckey1, p521_pubkey1)` from `b"one"` and `(p521_seckey2, p521_pubkey2)` from `b"two"`.
- Two secp256k1 key pairs via `generate_secp256k1_key`: `(secp_seckey1, secp_pubkey1)` from `b"one"` and `(secp_seckey2, secp_pubkey2)` from `b"two"`.

## Script-tree construction (`make_tree`, L211-266)

`make_tree` encodes script public keys (`k_shrincs1`, `k_shrincs2`, `k_hybrid`, `k_hybrid3`, `e_hybrid1`, `e_hybrid2`) plus two keys carrying an off-curve secp256k1 X coordinate `bad_secp = b"\xff" * 32` (`k_hybrid3_bad_secp`, `e_hybrid_bad_secp`), and passes 40 leaves to `p2mr_construct` to build `self.tree` (L223-264):

- **24 PQC (`0xc2`) leaves (L224-247):** Single-key `OP_CHECKSIG` leaves for SHRINCS (`0x01`), hybrid SHRINCS+P-521 (`0x03`), and hybrid SHRINCS+P-521+secp256k1 (`0x07`); two 2-of-3 `OP_CHECKSIG`/`OP_CHECKSIGADD` multisigs (`pqc_2of3` at L227, `pqc_hybrid3_2of3` at L230); valid-key `OP_NOT` negated checks for SHRINCS (`pqc_not` at L228) and `0x07` hybrid (`pqc_hybrid3_not` at L231); bad-secp256k1, truncated/extended (including `pqc_long_hybrid_key` with `OP_NOT` at L241), empty, P-521, and unknown-type (`0x02`, `0x04`, `0x05`, `0x06`) keys; `OP_DROP` and 6000/6001-byte push-limit leaves; an `OP_CHECKMULTISIG` leaf; and an `OP_SUCCESS` (`0x50`) leaf.
- **14 ECC (`0xc4`) leaves (L248-261):** Single-key `OP_CHECKSIG` and `OP_NOT` leaves for P-521 (`ecc_p521`, `ecc_not`) and 98-byte P-521+secp256k1 (`ecc_hybrid`, `ecc_hybrid_not`); a 2-of-2 `OP_CHECKSIGVERIFY` leaf with two P-521 keys (`ecc_2of2`, L249); a 2-of-3 `OP_CHECKSIGADD` leaf with two 98-byte hybrid keys and one P-521 key (`ecc_hybrid_2of3`, L252); off-curve secp256k1, 97/99-byte, 32-byte, SHRINCS, and empty keys; plus `OP_DROP` and `OP_TRUE` leaves.
- **2 other leaf-version leaves (L262-263):** `"tapscript"` with version `0xc0` and `"unknown_leaf_version"` with version `0xc6` (both `CScript([OP_0])`).

At L266, `self.single` constructs a depth-zero P2MR tree containing a single `0xc2` leaf (`"only"`, `CScript([k_shrincs1, OP_CHECKSIG])`).

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `test/functional/feature_p2mr.py`. It verified the 7 key pairs, 40-leaf breakdown (24 PQC + 14 ECC + 2 other), single-leaf tree, and three links, and flagged overgeneralized descriptions of `OP_NOT` PQC leaves and ECC 2-of-2/2-of-3 key combinations. Verified against L224-261 and accepted.
- **`gpt-6.3-astra`** received the same draft and source and independently flagged the same two distributive inaccuracies on L224-231 (`pqc_long_hybrid_key` at L241 vs valid-key `OP_NOT` leaves) and L248-253 (`ecc_2of2` vs `ecc_hybrid_2of3`). Both fixes were verified and accepted.
