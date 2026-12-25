---
id: "COD-net-node-p2mr-test-signers"
type: "code-location"
title: "P2MR composite signing helpers and Tripwire script builder (p2mr.py)"
summary: "Assembles PQC (SHRINCS, SHRINCS+P-521, SHRINCS+P-521+secp256k1) and ECC (P-521, P-521+secp256k1) witness signatures—chaining component messages on hybrid types and appending hash-type bytes (ECC: only if non-zero)—and builds the Tripwire output."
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
    lines: "134-183"
    symbol: "sign_pqc_shrincs, sign_pqc_hybrid, sign_pqc_hybrid_secp256k1, sign_ecc, sign_ecc_hybrid_secp256k1, p2mr_tripwire_script"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/p2mr.py#L134-L183"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-keys"
    note: "Calls ShrincsKey.sign and sign_secp256k1 for SHRINCS and secp256k1 signature components."
  - type: "depends-on"
    target: "COD-net-node-p521-test-reference"
    note: "Calls p521.sign_schnorr for P-521 signature components in hybrid and ECC signers."
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-tree-sighash"
    note: "Calls p2mr_construct inside p2mr_tripwire_script to build the two-leaf Tripwire output."
---

# P2MR composite signing helpers and Tripwire script builder (`p2mr.py`)

Lines 134-183 of `test/functional/test_framework/p2mr.py` implement the five P2MR witness-signature builders for PQC (`0xc2`) and ECC (`0xc4`) leaf scripts, plus the Tripwire output builder.

## PQC leaf signing helpers (L134-159)

Each PQC signer always appends the explicit 1-byte `hash_type` suffix and forwards `**kwargs` (such as `stateless=True`) to `shrincs_key.sign`.

- **`sign_pqc_shrincs(shrincs_key, sighash, hash_type, **kwargs)` (L134-136):** Returns `shrincs_key.sign(sighash, **kwargs) || hash_type`.
- **`sign_pqc_hybrid(shrincs_key, p521_seckey, sighash, hash_type, **kwargs)` (L139-143):** Signs `sighash` with `p521.sign_schnorr`, then signs `sighash || p521_sig` with `shrincs_key.sign`, returning `p521_sig || shrincs_sig || hash_type`.
- **`sign_pqc_hybrid_secp256k1(shrincs_key, p521_seckey, secp256k1_seckey, sighash, hash_type, **kwargs)` (L146-159):** Chains signatures weakest-first: `secp_sig = sign_secp256k1(secp256k1_seckey, sighash)`, `p521_sig = p521.sign_schnorr(p521_seckey, sighash || secp_sig)`, and `shrincs_sig = shrincs_key.sign(sighash || secp_sig || p521_sig, **kwargs)`, returning `secp_sig || p521_sig || shrincs_sig || hash_type`.

## ECC leaf signing helpers and Tripwire script (L162-183)

Both ECC signers default to `hash_type=0` (`SIGHASH_DEFAULT`) and append `bytes([hash_type])` only when `hash_type` is non-zero.

- **`sign_ecc(p521_seckey, sighash, hash_type=0)` (L162-164):** Produces a 132-byte (or 133-byte with explicit hash type) P-521 Schnorr signature.
- **`sign_ecc_hybrid_secp256k1(p521_seckey, secp256k1_seckey, sighash, hash_type=0)` (L167-176):** Signs `sighash` with `sign_secp256k1`, then signs `sighash || secp_sig` with `p521.sign_schnorr`, returning `secp_sig || p521_sig` (196 bytes) plus an optional `hash_type` byte (197 bytes).
- **`p2mr_tripwire_script(p521_pubkey)` (L179-183):** Builds a two-leaf `LEAF_VERSION_ECC` P2MR tree whose two leaves (`"a"` and `"b"`) share the identical script `CScript([p521_pubkey, OP_CHECKSIG])`, returning `(info.scriptPubKey, info.leaves["a"])`.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `test/functional/test_framework/p2mr.py`. It verified the L134-183 pin, signature layouts, and all three direct call dependencies, and flagged the summary overgeneralizing "chained component messages" to the single-component `sign_pqc_shrincs` and `sign_ecc` helpers. Verified and tightened in the summary.
- **`gpt-6.3-astra`** received the same draft and source and returned `OK` across all six functions, byte lengths, and links.
