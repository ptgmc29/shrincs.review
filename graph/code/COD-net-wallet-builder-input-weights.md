---
id: "COD-net-wallet-builder-input-weights"
type: "code-location"
title: "Wallet TxBuilder: SHRINCS size hint and P2MR ECC flag become local input weights"
summary: "add_utxos weighs a local input once, with the size hint and ECC flag stored at that moment. shrincs_signature_size (clamped to 548..5778 bytes, sighash byte included) and p2mr_ecc_spend store their value and reweigh every local input already selected, so the last operation writes the final weight."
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
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "247-270"
    symbol: "TxParams (utxos, shrincs_sig_size, p2mr_ecc_spend)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L247-L270"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "398-437"
    symbol: "TxBuilder::add_utxos"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L398-L437"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "447-449"
    symbol: "TxBuilder::add_utxo"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L447-L449"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "718-751"
    symbol: "TxBuilder::shrincs_signature_size"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L718-L751"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "753-779"
    symbol: "TxBuilder::p2mr_ecc_spend"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L753-L779"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "200-234"
    symbol: "next_signature_sizes; max_next_signature_size (units of the hint)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L200-L234"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "65-75"
    symbol: "STATELESS_SIGNATURE_SIZE; STATEFUL_SIGNATURE_SIZE_MIN; MAX_SIGNATURE_SIZE (clamp endpoints)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L65-L75"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "88-90"
    symbol: "compile-time size assertions (5777, 548, 4619)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L88-L90"
links:
  - type: "part-of"
    target: "IMP-net-wallet"
  - type: "depends-on"
    target: "COD-net-wallet-satisfaction-weight"
    note: "add_utxos and both setters compute every local input weight with Wallet::satisfaction_weight"
  - type: "depends-on"
    target: "COD-net-wallet-signature-header"
    note: "the clamp endpoints are STATEFUL_SIGNATURE_SIZE_MIN (548) and MAX_SIGNATURE_SIZE + 1 (5778)"
  - type: "cites"
    target: "COD-net-wallet-signer"
    note: "the shrincs_signature_size doc comment tells callers to pass max_next_signature_size, which already adds the sighash byte"
---

# Wallet TxBuilder: SHRINCS size hint and P2MR ECC flag become local input weights

This entry follows one local input through the builder in `src/wallet/tx_builder.rs` at R1
(`PIN-R1-net-wallet`, `shrincsnet/bdk-dev` commit `88a2202`). The weight function itself is
`COD-net-wallet-satisfaction-weight`.

## Builder state

- **`TxParams` (L247-270).** `#[derive(Default)]`. Three fields matter here: `utxos`, the list of
  manually selected inputs, each stored with its weight (`WeightedUtxo`); `shrincs_sig_size`, an
  optional size hint in bytes; and the `p2mr_ecc_spend` flag. By default the list is empty, the hint
  is `None` and the flag is `false`.
- **`add_utxo` (L447-449)** just calls `add_utxos` with a one-element slice.
- **`add_utxos` (L398-437).** Builds a map of the wallet's unspent outputs and drops repeated
  outpoints. Each new outpoint gets its weight from `Wallet::satisfaction_weight(keychain,
  shrincs_sig_size, p2mr_ecc_spend)` (L418-422), using the values the builder holds at that moment.
  An unknown outpoint returns `UnknownUtxo` and nothing is added. Otherwise earlier entries for the
  same outpoints are removed (L429-431) and the new ones are appended (L434). The weight is computed
  once, on insertion.
- **`shrincs_signature_size(size)` (L718-751).** Clamps `size` to
  `STATEFUL_SIGNATURE_SIZE_MIN ..= MAX_SIGNATURE_SIZE + 1` (L736-739) and stores the result as
  `Some(size)` (L740). It then goes through `params.utxos` and, for each `Utxo::Local` entry only,
  replaces the weight with `satisfaction_weight(keychain, Some(size), params.p2mr_ecc_spend)`
  (L741-749). It does not reweigh foreign entries.
- **`p2mr_ecc_spend()` (L753-779).** Sets the flag (L768), then reweighs each local entry with
  `satisfaction_weight(keychain, params.shrincs_sig_size, true)` (L769-777). It takes no argument,
  and no method under `src/` sets the flag back to `false`.

## Units

| Quantity | Unit | Where |
| --- | --- | --- |
| `next_signature_sizes(n)` | raw signature length in bytes, no sighash byte | `src/shrincs/signer.rs` L200-201, L221 |
| `max_next_signature_size(n)` | bytes: largest raw length over at least one signature, plus 1 for a sighash byte | `signer.rs` L226-233 |
| argument of `shrincs_signature_size` | bytes, including the optional sighash byte | `tx_builder.rs` L718-720 |
| lower clamp, 548 | `STATEFUL_SIGNATURE_SIZE_MIN` = 1 + 16 + 1 + WOTS-C bytes + 16, a raw length (no sighash byte) | `crates/shrincs/src/lib.rs` L67, L89 |
| upper clamp, 5778 | `MAX_SIGNATURE_SIZE` + 1, where `MAX_SIGNATURE_SIZE` = `STATELESS_SIGNATURE_SIZE` = 5777 is raw; the +1 is the sighash byte | `lib.rs` L65, L72, L88; `tx_builder.rs` L738 |
| `TxParams.shrincs_sig_size` | `Option<usize>` bytes after clamping; `None` means "assume the largest" | `tx_builder.rs` L268 |
| stored weight | `Weight` (weight units) of the witness and `scriptSig` | `src/wallet/mod.rs` L1786, L1795 |

The two endpoints are not in the same unit. The lower one is the smallest raw stateful signature
with no sighash byte; the upper one is the largest raw signature plus the byte. Because the byte is
optional, 548 is the shortest witness element a stateful signature can take and 5778 the longest, so
the clamp range covers every possible element length. The builder adds no byte of its own: a value
already inside the range is stored as given.

## Worked example

Start from `Wallet::build_tx` (`src/wallet/mod.rs` L1148-1154), which builds the `TxBuilder` with
`TxParams::default()`: an empty `utxos` list, hint `None`, flag `false`. Keep the descriptor and
keychain fixed. The input is one local output not yet selected, and every operation succeeds.

- **A**: `add_utxo(outpoint)`.
- **S**: `shrincs_signature_size(549)`. 549 is what `max_next_signature_size` returns for a signer
  whose next signature has the 548-byte raw minimum: 548 + 1. The sighash byte is counted there,
  once; 549 lies inside 548..5778, so the builder stores `Some(549)` unchanged.
- **E**: `p2mr_ecc_spend()`.

Weight calls for this input, written as (size, ecc):

| Order | First call | Later calls | Calls | Final write by |
| --- | --- | --- | --- | --- |
| A S E | A: (None, false) | S: (Some(549), false); E: (Some(549), true) | 3 | E |
| A E S | A: (None, false) | E: (None, true); S: (Some(549), true) | 3 | S |
| S A E | A: (Some(549), false) | E: (Some(549), true) | 2 | E |
| E A S | A: (None, true) | S: (Some(549), true) | 2 | S |
| S E A | A: (Some(549), true) | none | 1 | A |
| E S A | A: (Some(549), true) | none | 1 | A |

**Why the count depends on where A is.** A setter that runs before A changes only `TxParams`,
because the list is still empty and there is nothing to reweigh. A setter that runs after A finds
the input in the list and computes its weight again. So the count is 1 (the insertion) plus the
number of setters after A: three, two or one. The final arguments are the same in all six orders,
but the earlier calls are not; their results are overwritten.

**Grouped by the last operation.**

- **Last is E** (A S E, S A E): `p2mr_ecc_spend` writes the final weight with the stored hint
  `Some(549)` and a literal `true` (L771-775).
- **Last is S** (A E S, E A S): `shrincs_signature_size` writes it with `Some(549)` and the stored
  flag, already `true` (L743-747).
- **Last is A** (S E A, E S A): `add_utxos` writes it once with both stored values, `Some(549)` and
  `true` (L418-422).

In every group the final call is `satisfaction_weight(keychain, Some(549), true)`. Which calculation
that runs is described in `COD-net-wallet-satisfaction-weight`. If the descriptor is `mr()` with at
least one leaf of the ECC leaf version, the ECC estimate is returned and the 549-byte hint is not
used. Otherwise (no ECC leaf, or not an `mr()` descriptor) the weight comes from the descriptor's
estimate for a 549-byte SHRINCS signature. The first calls of A E S and E A S carry `None`. With no
ECC weight available, they fall back to the descriptor's default largest-signature estimate, and a
later call then overwrites that.

The example stops before coin selection. `create_tx` copies `params.utxos`, stored weights
included, into its list of required inputs (`src/wallet/mod.rs` L1320, outside the pins).

Described in my own words from the pinned files at `88a2202` (blobs `6a1ab407`, `bd2512d3`,
`c5267090`); no code is copied. I read the code and did not run it.
