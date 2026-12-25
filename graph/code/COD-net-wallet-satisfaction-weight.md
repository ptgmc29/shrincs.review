---
id: "COD-net-wallet-satisfaction-weight"
type: "code-location"
title: "Wallet satisfaction_weight: ECC estimate, SHRINCS size hint or default for a local input"
summary: "Wallet::satisfaction_weight gives the weight of one local input. With the ECC flag on an mr() descriptor it returns the cheapest ECC leaf if one exists; otherwise the size-hinted estimate, or the default one when there is no hint. filter_utxos weighs optional inputs the same way."
authors: [289396684]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1148-1154"
    symbol: "Wallet::build_tx"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1148-L1154"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1788-1812"
    symbol: "Wallet::satisfaction_weight"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1788-L1812"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1933-1947"
    symbol: "filter_utxos: weight of optional local inputs"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1933-L1947"
links:
  - type: "part-of"
    target: "IMP-net-wallet"
  - type: "depends-on"
    target: "COD-net-miniscript-mr-leaf"
    note: "the ECC branch calls Mr::weight_to_satisfy_with_keys(0, predicate) with a predicate that keeps keys of the ECC leaf version"
  - type: "cites"
    target: "COD-net-wallet-signer"
    note: "the size hint it receives is meant to be max_next_signature_size, a raw length plus one sighash byte, passed through the builder"
---

# Wallet satisfaction_weight: ECC estimate, SHRINCS size hint or default for a local input

This entry covers the wallet side of the input-weight estimate in `src/wallet/mod.rs` at R1
(`PIN-R1-net-wallet`, `shrincsnet/bdk-dev` commit `88a2202`, blob `4c8fa002`). The builder
side, which decides when this function is called and with which arguments, is
`COD-net-wallet-builder-input-weights`.

## Entry: `build_tx` (L1148-1154)

`build_tx` returns a `TxBuilder` with `TxParams::default()` and the default coin selection.
For a fresh builder, then, no input is selected, there is no size hint (`None`) and the ECC
flag is `false`.

## `satisfaction_weight(keychain, shrincs_sig_size, p2mr_ecc_spend)` (L1788-1812)

The doc comment (L1786-1789) says the result is the largest weight of the witness and
`scriptSig` needed to spend an output of the keychain, and that `None` means the largest
SHRINCS signature. The function reads the keychain's public descriptor (L1796) and tries three
calculations in order:

1. **ECC estimate (L1800-1806).** Only when the flag is `true` and the descriptor is `mr()`.
   It calls `weight_to_satisfy_with_keys(0, ...)` with a predicate that accepts keys whose
   leaf version is `MrLeafVersion::Ecc`. If that returns a weight, the function returns it
   at once, and the size hint plays no part. If it returns nothing (no ECC leaf in the tree),
   or the descriptor is not `mr()`, the function goes on to step 2 or 3.
2. **Explicit size (L1807-1808).** With `Some(size)` it returns
   `max_weight_to_satisfy_with_shrincs_sig_size(size)` on the descriptor. The size is passed
   on unchanged: this function adds and removes no byte.
3. **Default (L1809).** With `None` it returns `max_weight_to_satisfy()` on the descriptor.

Steps 2 and 3 end in `.expect("descriptor should be satisfiable")` (L1811): a descriptor
without a satisfaction would panic here instead of returning an error. The unit throughout is
`Weight` (weight units), not bytes.

## Optional inputs: `filter_utxos` (L1933-1947)

Inputs the caller did not select are weighed in `filter_utxos`, once the builder has handed
over its parameters. After it filters out unspendable outputs (L1933) and, when bumping a
fee, unconfirmed ones (L1935-1937), each remaining local output becomes a `WeightedUtxo` whose
weight is `satisfaction_weight(keychain, params.shrincs_sig_size, params.p2mr_ecc_spend)`
(L1938-1945). These are the final builder values, so for optional inputs the order of the
builder calls does not matter. For manually selected inputs it does matter, through which
call writes last; see the builder entry. `filter_utxos` skips outpoints that are already
selected manually (L1925, just above the pin), so one input never gets a weight from both
places.

## Which calculation applies

With the hint `Some(549)` and the flag `true`, which is the final state in all six orders of the
builder example:

| Descriptor | Calculation | Hint used |
| --- | --- | --- |
| `mr()` with an ECC-version leaf | cheapest ECC leaf (step 1) | no |
| `mr()` without an ECC leaf | size-hinted estimate (step 2) | yes, 549 |
| any other descriptor (for example `tr()` with 0xc2 leaves) | size-hinted estimate (step 2) | yes, 549 |

Without a hint and with the flag `false` (the defaults), every descriptor takes step 3.

Described in my own words from `src/wallet/mod.rs` at `88a2202`; no code is copied. I read
the code and did not run it. The descriptor methods named in steps 2 and 3 are in the
miniscript dependency. I did not read them for this entry.
