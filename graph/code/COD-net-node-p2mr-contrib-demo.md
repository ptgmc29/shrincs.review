---
id: "COD-net-node-p2mr-contrib-demo"
type: "code-location"
title: "Contrib P2MR end-to-end spend demo script (contrib/p2mr/demo.py)"
summary: "Drives a P2MR-active node via bitcoin-cli to fund five separate outputs sharing one five-leaf P2MR tree (three PQC and two ECC key types; three outputs if Tripwire is tripped) and spend each output back to the wallet."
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
    path: "contrib/p2mr/demo.py"
    blob: "b92d3cb27e2e29e62b06f9ef86fb2c7ba5fdef91"
    lines: "61-150"
    symbol: "main"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/contrib/p2mr/demo.py#L61-L150"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-tree-sighash"
    note: "Calls p2mr_construct, p2mr_sighash and p2mr_control_block to build and spend the five-leaf P2MR output."
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-keys"
    note: "Calls ShrincsKey, generate_secp256k1_key and the PQC/ECC public-key encoders."
  - type: "depends-on"
    target: "COD-net-node-p2mr-test-signers"
    note: "Calls all five PQC and ECC signing helpers to sign the spending transactions."
  - type: "depends-on"
    target: "COD-net-node-p521-test-reference"
    note: "Calls p521.generate_key to derive the demo P-521 key pair."
---

# Contrib P2MR end-to-end spend demo script (`contrib/p2mr/demo.py`)

`contrib/p2mr/demo.py` is a standalone demonstration script that inserts `test/functional` onto `sys.path` (L29), defines `AMOUNT = 100_000` and `FEE = 10_000` (L57-58), and drives a running node through `bitcoin-cli` in `main()` (L61-146), invoked via the `if __name__ == "__main__":` entrypoint (L149-150).

## CLI wrapper, activation check and tree construction (L61-114)

- **Arguments and helpers (L62-81):** Accepts required `--cli` and optional `--mine-cmd`. `cli(*params)` runs `shlex.split(args.cli) + [str(p) for p in params]` via `subprocess.run`, parses JSON output when valid, and exits on non-zero return codes. `next_block()` runs `--mine-cmd` (if supplied) and polls `getblockcount` every second until the height changes from the initial count.
- **Activation guard (L83-85):** Queries `getp2mrtripwireinfo` and exits if `tripwire["active"]` is `False`.
- **Deterministic keys and 5-leaf tree (L87-101):** Generates three depth-16 `ShrincsKey` instances (`b"demo shrincs"`, `b"demo hybrid"`, `b"demo hybrid secp256k1"`), a P-521 key (`b"demo p521"`), and a secp256k1 key (`b"demo secp256k1"`), builds a five-leaf `p2mr_construct` tree (`"shrincs"`, `"hybrid"`, `"hybrid_secp256k1"` under `0xc2`; `"p521"`, `"p521_secp256k1"` under `0xc4`), and resolves the output address via `decodescript`.
- **Tripwire handling (L103-113):** Maps each leaf name to its corresponding `sign_*` closure using `SIGHASH_ALL` and its key version; if `tripwire["tripped"]` is true, deletes `"p521"` and `"p521_secp256k1"` from `signers`.

## Funding, spending and confirmation (L115-146)

- **Funding (L116-124):** Loops over the active entries in `signers`, sending `AMOUNT` satoshis to `address` per entry via `sendtoaddress`, locating each matching output index via `gettransaction` + `decoderawtransaction`, and appending the `COutPoint`; after the entire funding loop finishes, calls `next_block()` once.
- **Spending and verification (L126-146):** Fetches one wallet return scriptPubKey (`back`, L127) via `getnewaddress` + `getaddressinfo` and reuses it across all spends; builds one version-2 RBF transaction (`nSequence=0xfffffffd`, value `AMOUNT - FEE`) per active signer, signs with `p2mr_sighash(..., SIGHASH_ALL, 0, leaf, key_version=...)`, attaches `[sig, bytes(leaf.script), p2mr_control_block(leaf)]`, and broadcasts via `sendrawtransaction`; after broadcasting all spends, calls `next_block()` once and asserts `confirmations >= 1` for every spend.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `contrib/p2mr/demo.py`. It verified the L61-150 pin and all four links, and flagged placing `next_block()` inside the funding loop, the singular "five-leaf P2MR output" summary wording, inferring "bech32m" at L100, and saying "per leaf" instead of "per active signer" at L129. All fixes were verified and accepted.
- **`gpt-6.3-astra`** received the same draft and source. It independently flagged the output count in the summary and `next_block()` loop placement, plus the `[str(p) for p in params]` list conversion at L68, the height-change polling check at L80, and the single reused return script at L127. All fixes were verified and accepted.
