---
id: "COD-net-node-p2mr-hybrid-vector-gen"
type: "code-location"
title: "Deterministic hybrid secp256k1 P2MR vector generator (contrib/p2mr/gen_hybrid_secp256k1_vectors.py)"
summary: "Deterministically generates the eight-vector JSON fixture (four PQC 0x07 and four ECC 98-byte spends, valid and invalid) with keys, unsigned/signed transactions, sighashes, and per-component messages and signatures on stdout."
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
    path: "contrib/p2mr/gen_hybrid_secp256k1_vectors.py"
    blob: "792147e870b3af7f5115dedcad5509ed074320a2"
    lines: "61-190"
    symbol: "main"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/contrib/p2mr/gen_hybrid_secp256k1_vectors.py#L61-L190"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-tree-sighash"
    note: "Calls p2mr_construct, p2mr_sighash and p2mr_control_block to build the two-leaf tree and vector spends."
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-keys"
    note: "Calls ShrincsKey, generate_secp256k1_key, pqc_hybrid_secp256k1_pubkey, ecc_hybrid_secp256k1_pubkey and sign_secp256k1."
  - type: "depends-on"
    target: "COD-net-node-p521-test-reference"
    note: "Calls p521.generate_key in main() and p521.sign_schnorr inside chained()."
---

# Deterministic hybrid secp256k1 P2MR vector generator (`contrib/p2mr/gen_hybrid_secp256k1_vectors.py`)

`contrib/p2mr/gen_hybrid_secp256k1_vectors.py` adds `test/functional` to `sys.path` (L26), sets `AMOUNT = 100_000`, `FEE = 1_000`, and expected error strings (`ERR_SECP256K1`, `ERR_P521`, `ERR_SHRINCS`, L53-58), and emits the deterministic JSON fixture for `src/test/data/p2mr_hybrid_secp256k1_vectors.json` on `stdout` from `main()` (L61-186), invoked via the `if __name__ == "__main__":` guard (L189-190).

## Fixed keys, two-leaf tree and transaction builder (L61-86)

- **Keys and tree (L62-76):** Derives a depth-8 `ShrincsKey`, a P-521 key pair, and a secp256k1 key pair from fixed ASCII seed strings; encodes `pqc_key` (`0x07`, 147 bytes) and `ecc_key` (98 bytes); constructs a two-leaf `p2mr_construct` tree (`"pqc"` under `0xc2`, `"ecc"` under `0xc4`); and sets `spent = CTxOut(AMOUNT, tree.scriptPubKey)` plus a fixed synthetic P2WPKH `destination`.
- **`unsigned_tx(index)` (L78-85):** Builds a version-2, locktime-0 transaction spending `COutPoint(prev_txid, index)` (`nSequence=0xfffffffd`) to `CTxOut(AMOUNT - FEE, destination)` using a SHA-256-derived `prev_txid`.

## Vector assembly and chained signing (L87-186)

- **`add(comment, leaf_name, hash_type, make_parts, error=None)` (L89-134):** Computes `sighash` with `key_version = 0x07` (PQC) or `0x06` (ECC), concatenates `secp256k1_sig || p521_sig [|| shrincs_sig]` plus `bytes([hash_type])` whenever `hash_type != SIGHASH_DEFAULT`, attaches `[sig, leaf_script, control_block]` as witness, and records the full vector entry: `comment`, integer fields (`leaf_version`, `input_index`, `hash_type`, `key_version`, and `shrincs_state_ctr` on PQC rows), hex-encoded byte fields (`pubkey`, `leaf_script`, `leaf_hash`, `control_block`, `merkle_root`, `script_pubkey`, `unsigned_tx`, `sighash`, per-component `*_msg`/`*_sig`, `signature`, `tx`), hex-string arrays (`prevouts`, `witness`), and `error` (string or `null`).
- **`chained(...)` (L136-147):** Calls `sign_secp256k1` and `p521.sign_schnorr` directly—and, when `pqc=True`, captures `shrincs_key.counter` and calls `shrincs_key.sign`—bypassing the composite signers in `p2mr.py` so each intermediate message can be recorded or overridden for negative rows.
- **Eight generated rows (L149-163) and JSON output (L165-186):** Emits four valid rows (PQC `0x07` with `SIGHASH_ALL` and `SIGHASH_SINGLE|ANYONECANPAY`; ECC 98-byte with `SIGHASH_DEFAULT` and `SIGHASH_ALL`) and four invalid rows (PQC P-521 signing bare sighash -> `ERR_P521`; PQC SHRINCS omitting `secp256k1_sig` -> `ERR_SHRINCS`; ECC P-521 signing bare sighash -> `ERR_P521`; and ECC 98-byte where `add()` records the ordinary `key_version=0x06` and its sighash while `chained()` signs a separately computed `key_version=0` sighash -> `ERR_SECP256K1`), wrapped alongside top-level `comment` and `keys` metadata (L165-184) and dumped via `json.dump(..., sys.stdout, indent=1)` (L185) followed by a trailing newline (L186).

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `contrib/p2mr/gen_hybrid_secp256k1_vectors.py`. It verified the eight-row breakdown and three links, and flagged misattributing `p521.generate_key` to `chained()` in the link note, classifying integer/array/error fields as "hex", omitting `comment` and `input_index`, writing `100_000` instead of `AMOUNT`, and combining L149-163 with L165-186. All fixes were verified and accepted.
- **`gpt-6.3-astra`** received the same draft and source. It independently flagged the `p521.generate_key` link note and the field-type/inventory issues, plus scoping `shrincs_key.sign`/counter to `pqc=True` (L143-146) and clarifying how the eighth row records `key_version=0x06` while signing `sighash0` (L159-163). All fixes were verified and accepted.
