---
id: "COD-net-node-p2mr-func-cases"
type: "code-location"
title: "P2MR functional test 152-case spend matrix (feature_p2mr.py)"
summary: "Defines make_cases in feature_p2mr.py, returning 152 Case entries with signing closures and expected consensus/mempool outcomes across PQC, ECC, multisig, push-limit, unknown-version, and control-block/Merkle-proof spends."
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
    lines: "268-482"
    symbol: "P2MRTest.make_cases"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/feature_p2mr.py#L268-L482"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-signers"
    note: "Calls sign_pqc_shrincs, sign_pqc_hybrid, sign_pqc_hybrid_secp256k1, sign_ecc and sign_ecc_hybrid_secp256k1."
  - type: "depends-on"
    target: "COD-net-node-p2mr-func-harness"
    note: "Calls flip to mutate signatures and control blocks, and invokes Signer.sighash inside stack closures."
  - type: "depends-on"
    target: "COD-net-node-p521-test-reference"
    note: "Calls p521.sign_schnorr directly to construct unchained or substituted hybrid signatures."
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-keys"
    note: "Calls ShrincsKey.sign and sign_secp256k1 directly for custom malformed hybrid component cases."
---

# P2MR functional test 152-case spend matrix (`feature_p2mr.py`)

`P2MRTest.make_cases` (`test/functional/feature_p2mr.py`, L268-482) builds the table of 152 `Case` entries with signing closures and expected consensus/policy outcomes (later executed by `test_cases` and filtered by `fund_ecc_spends_for_tripwire`).

## Local stack-builder closures (L279-304)

Inside `make_cases`, helper closures wrap the five signing functions (`shrincs`, `hybrid`, `ecc`, `hybrid3`, `ecc_hybrid`), decompose hybrid signatures into component byte slices (`hybrid_parts`, `hybrid3_parts`), and mutate a single-element witness stack (`changed`).

## Case categories (L306-482)

The returned `cases` list contains 152 `Case` entries (49 marked `ecc=True`), grouped into ten sections:

- **PQC SHRINCS (`0x01`, L308-331):** 23 cases covering stateful, balanced, and stateless signatures, sighash flags (`SIGHASH_ALL`, `SIGHASH_NONE`, `SIGHASH_SINGLE|ANYONECANPAY`), annex rejection as nonstandard, mutated signatures/messages/keys/key versions/hash types, invalid lengths, and empty/negated signatures.
- **PQC hybrid SHRINCS+P-521 (`0x03`, L333-345):** 13 cases covering stateful/stateless spends, component bit flips, a SHRINCS signature whose message omits the P-521 signature (L337), a substituted valid P-521 signature (L338), reversed component order, single-component signatures, wrong `key_version`, and missing/zero hash types.
- **PQC hybrid SHRINCS+P-521+secp256k1 (`0x07`, L347-389):** 37 cases covering stateful/stateless spends, sighash variants, component bit flips and wrong keys, broken message chaining across all three components, swapped secp256k1/P-521 signatures, length and hash-type errors, off-curve secp256k1 pubkey, short/long keys, 2-of-3 multisig spends, and unknown key types `0x04`-`0x06`.
- **PQC multi-key, other keys, limits and opcodes (L391-413):** 18 cases (5 multi-key `pqc_2of3`, 7 other-key, and 6 limit/opcode cases) covering 2-of-3 SHRINCS/hybrid spends, unknown/short/long/empty keys (with L401-402 branching on `self.p521_pubkey1[0] == 0` for a P-521 key in a `0xc2` leaf), 6000/6001-byte stack and push limits, `OP_CHECKMULTISIG`, and `OP_SUCCESS`.
- **ECC P-521 and P-521+secp256k1 (`0xc4`, L415-466):** 49 cases (all `ecc=True`: 13 P-521 cases at L415-427 and 36 P-521+secp256k1 and general ECC cases at L429-466) covering single-key, 2-of-2, and 2-of-3 spends, `SIGHASH_DEFAULT` vs explicit hash types, component mutations and unchained/swapped signatures, wrong `key_version` (`0`, `0x03`, `0x06`, `0x07`), invalid signature lengths, unknown key sizes rejected as `NONSTD_PUBKEY` (97/99/32-byte and SHRINCS keys at L454-460), empty key rejected with `ERR_EMPTY_PUBKEY` (L461), 197/198/520/521-byte stack elements, and `OP_TRUE`.
- **Other leaf versions and control block / Merkle tree (L468-480):** 12 cases (2 undefined leaf versions `0xc0` and `0xc6` at L468-469 and 10 Merkle/control-block cases at L471-480) covering cleared lowest bit of the control block, mismatched leaf version, corrupted/truncated/overlong/129-hash Merkle branches, Taproot-style 32-byte internal key insertion, non-`1+32n` and empty control blocks, and modified revealed script.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `test/functional/feature_p2mr.py`. It independently recounted all 152 cases (49 `ecc=True`), verified all four direct call links, and flagged omitting `0x03` (`HY` at L422) from the ECC wrong-`key_version` list, calling L471 "parity bit" instead of "lowest bit", and attributing `test_cases` execution/dumping to `make_cases`. All three fixes were verified and accepted.
- **`gpt-6.3-astra`** received the same draft and source. It independently verified the 152-case recount and flagged the same missing `0x03` at L422, misattributing L337 (where SHRINCS omits the P-521 signature) vs L338, and conflating policy `NONSTD_PUBKEY` unknown key sizes (L454-460) with consensus-invalid `ERR_EMPTY_PUBKEY` (L461). All fixes were verified and accepted.
