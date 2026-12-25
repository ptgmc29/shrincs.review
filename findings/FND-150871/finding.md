---
id: "FND-150871"
type: "finding"
title: "Mid-sign stateful-to-stateless SHRINCS fallback can push P2MR transactions below FeeRate::BROADCAST_MIN"
summary: "With TxBuilder::shrincs_signature_size(max_next_signature_size(inputs)), multi-leaf PQC key reuse or TOCTOU state exhaustion causes p2mr::sign_pqc to fall back mid-sign to 5778B stateless sigs, dropping feerate to 0.19-0.33 sat/vB (< BROADCAST_MIN) after burning stateful counters."
authors:
  - 291074033
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-113005"
lease: "LSE-171335"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Calibrated as low (matching accepted FND-030776): no funds are stolen or consensus rules broken, because the transaction remains consensus-valid, but callers following the documented shrincs_signature_size(max_next_signature_size(inputs)) flow at FeeRate::BROADCAST_MIN (1 sat/vB) can irreversibly burn scarce stateful SHRINCS one-time counters on a transaction whose finalized feerate drops to 0.19-0.33 sat/vB and is rejected by network minrelaytxfee on broadcast."
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet), opting into compact fee estimation via TxBuilder::shrincs_signature_size(signer.max_next_signature_size(inputs)) (recommended in src/wallet/tx_builder.rs L725-727 and used in examples/p2mr_signet.rs L282) does not prevent mid-sign stateful-to-stateless SHRINCS fallback from violating FeeRate::BROADCAST_MIN (1 sat/vB = 250 sat/kwu). Two independent paths trigger mid-sign fallback after the transaction fee is frozen at builder.finish(): (1) multi-leaf PQC descriptors where the same SHRINCS key appears in two or more distinct PQC leaves, because max_next_signature_size(inputs) counts inputs while p2mr::sign_pqc (src/p2mr/mod.rs L419-470) consumes one stateful counter per (input, leaf, key); and (2) TOCTOU between read-only next_signature_sizes (src/shrincs/signer.rs L206-224) and per-signature store.reserve (L254-256) or lock-bypassing FileStateStore::mark_exhausted (src/shrincs/state.rs L348-351). Because neither sign_pqc, Wallet::finalize_psbt, verify_finalized_psbt_input, nor examples/p2mr_signet.rs enforces FeeRate::BROADCAST_MIN after signing, a 549-790 B stateful estimate expanding to a 5778 B stateless signature (+4988..+5229 WU) drops the effective feerate to 0.19-0.33 sat/vB after burning earlier stateful counters."
targets:
  - "COD-net-wallet-psbt"
  - "COD-net-wallet-p2mr-inputs"
  - "IMP-net-wallet"
assumptions:
  - "Caller uses TxBuilder::shrincs_signature_size with a compact stateful size (e.g., via signer.max_next_signature_size(inputs)) and a target fee rate at or near FeeRate::BROADCAST_MIN (default 1 sat/vB, up to ~4.8 sat/vB for 1-input spends)."
  - "Relaying nodes enforce Bitcoin Core's default minrelaytxfee of 1 sat/vB (FeeRate::BROADCAST_MIN = 250 sat/kwu)."
evidence: "Static inspection of pinned shrincsnet/bdk-dev@88a2202a (src/wallet/tx_builder.rs, src/wallet/mod.rs, src/p2mr/mod.rs, src/shrincs/signer.rs, src/shrincs/state.rs, examples/p2mr_signet.rs) combined with clean-room Python SegWit/P2MR weight and feerate calculations across four concrete single-input and multi-input fallback scenarios."
finder_confidence: 0.95
prior_art: "FND-030776 (accepted, low) reported that examples/p2mr_signet.rs accepts explicit --fee-rate 0 (FeeRate::ZERO), burning stateful counters on a 0-fee tx. GRV-012100 verified that mixed mux/P2MR PSBTs share one StateStore. This finding is distinct: even when the caller explicitly requests fee_rate >= FeeRate::BROADCAST_MIN (default 1 sat/vB) and follows the documented max_next_signature_size(inputs) API, mid-sign stateful-to-stateless fallback drops the finalized feerate 3x-5.4x below BROADCAST_MIN and burns stateful counters."
follow_ups: []
pins:
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "285-287"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L285-L287"
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "718-751"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L718-L751"
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1790-1812"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1790-L1812"
  - pin: "PIN-R4-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "400-474"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L400-L474"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "200-269"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L200-L269"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "340-352"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L340-L352"
  - pin: "PIN-R4-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "273-337"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L273-L337"
evidence_receipts:
  - claim: "TxBuilder defaults to FeeRate::BROADCAST_MIN (1 sat/vB) and recommends passing signer.max_next_signature_size(inputs) to shrincs_signature_size, fixing output values and total fee before signing."
    method: "source"
    result: "supports"
    pin_index: 1
    limitations: "Static inspection of src/wallet/tx_builder.rs L285-287 and L718-751 without compiling Rust code."
  - claim: "p2mr::sign_pqc iterates over every committed PQC leaf and matching key per input, calling signer.sign_message() (consuming one stateful counter per signature), while max_next_signature_size(n) is read-only and sized by input count."
    method: "source"
    result: "supports"
    pin_index: 3
    limitations: "Static inspection of src/p2mr/mod.rs L400-474 and src/shrincs/signer.rs L200-269."
  - claim: "FileStateStore::mark_exhausted ignores the lock and concurrent callers can consume counters between max_next_signature_size and store.reserve; neither sign_pqc, finalize_psbt, verify_finalized_psbt_input, nor p2mr_signet checks final feerate against BROADCAST_MIN."
    method: "source"
    result: "supports"
    pin_index: 5
    limitations: "Static inspection of src/shrincs/state.rs L340-352, src/wallet/mod.rs L1687-1770, and examples/p2mr_signet.rs L273-337."
  - claim: "Exact Python weight calculations show a 1-input multi-leaf or 2-input TOCTOU stateless fallback (+4988 to +5229 WU) drops a 1 sat/vB P2MR transaction to 0.19-0.33 sat/vB (46-83 sat/kwu), 3.0x to 5.4x below FeeRate::BROADCAST_MIN."
    method: "derivation"
    result: "supports"
    pin_index: 6
    limitations: "Clean-room Python Bitcoin weight/vsize calculation; Rust test binary was not compiled or run."
links:
  - type: "about"
    target: "COD-net-wallet-psbt"
  - type: "cites"
    target: "FND-030776"
  - type: "cites"
    target: "GRV-012100"
---

## What the text says

The wallet's transaction builder defaults to one satoshi per virtual byte and assumes 5,778-byte stateless signatures by default. To avoid overpaying on compact stateful spends, its documentation tells callers to ask the signer for the maximum size of its next signatures for the expected number of inputs and pass that size to the builder.

## The issue

Following that documented flow can still trigger a mid-sign fallback from compact stateful signatures (~549 to 790 bytes) to 5,778-byte stateless signatures after the fee is fixed. First, the builder counts inputs, whereas the signer consumes one stateful counter per distinct post-quantum leaf and key per input; a one-input tree with two distinct leaves sharing a key exhausts its last counter on leaf one and falls back to stateless on leaf two. Second, the size query does not reserve state, so concurrent spends or lock-bypassing exhaustion between build and signing trigger the same fallback. Neither signing, finalization, verification, nor the signet example checks the final fee rate.

## Does it matter

Yes, at low severity. Each unexpected stateless fallback adds roughly 5,000 witness weight units (~1,250 virtual bytes), dropping a one satoshi per virtual byte transaction to 0.19–0.33 satoshis per virtual byte. Peers reject it on broadcast after scarce stateful counters have already been permanently burned on disk.

## What would fix it

Count total distinct post-quantum signing slots across all leaves during size estimation, reserve counters atomically or reject unexpected stateless fallback when stateful sizes were budgeted, and check the finalized fee rate against the minimum relay floor before broadcast.

## Words I introduce

- **Mid-sign fallback:** When a signer switches from compact stateful signatures to full 5,778-byte stateless signatures partway through signing a transaction's inputs or script leaves because the stateful counter budget becomes exhausted.
- **Minimum broadcast fee rate:** The standard one satoshi per virtual byte (250 satoshis per thousand weight units) relay floor expected by default network mempool policy.

## Technical details

### Code-path analysis (`shrincsnet/bdk-dev@88a2202a`)

1. **Fee policy and weight estimation:**
   - `FeePolicy::default()` in `src/wallet/tx_builder.rs` L285–287 sets `FeePolicy::FeeRate(FeeRate::BROADCAST_MIN)` (`1 sat/vB` = `250 sat/kwu`).
   - With default `shrincs_sig_size: None`, `Wallet::satisfaction_weight` (`src/wallet/mod.rs` L1807–1810) calls `descriptor.max_weight_to_satisfy()`, budgeting the full 5778-byte stateless signature (`5777` B + `1` B sighash). In that default mode, fallback cannot drop below `FeeRate::BROADCAST_MIN`.
   - When the caller calls `TxBuilder::shrincs_signature_size(size)` (`src/wallet/tx_builder.rs` L735–751), `Wallet::satisfaction_weight` calls `descriptor.max_weight_to_satisfy_with_shrincs_sig_size(size)`. Both `tx_builder.rs` L725–727 and `examples/p2mr_signet.rs` L273/L282 compute `size` via `signer.max_next_signature_size(inputs)`.
2. **Signature-count mismatch in `p2mr::sign_pqc` (`src/p2mr/mod.rs` L400–474):**
   - `sign_pqc` loops over `input_index` (L413), then every committed `InputLeaf` in `input_leaves(psbt, input_index, ...)` (L419, ordered by `BTreeMap` control-block key in `input.proprietary`, L206–221), then every matching `key` in `leaf.keys()` (L421).
   - Identical leaves (as in `shrincs_descriptor`, L142–144) share a `leaf_hash` and are deduplicated by `psbt_key` at L444–451, but any two **distinct** PQC leaves referencing the same SHRINCS key (for example `mr({multi_mr(2, shrincs(A), shrincs(B)), pk_mr(shrincs(A))})` or `mr({pk_mr(hybrid(A, P521)), pk_mr(shrincs(A))})`) have distinct `leaf_hash` values and each call `signer.sign_message(&shrincs_message)?` (L456), consuming one stateful counter per distinct leaf.
   - When 1 stateful counter remains, `signer.max_next_signature_size(1)` returns the compact stateful size (e.g., `565` B at unbalanced depth 2), yet `sign_pqc` burns that last counter on the first leaf in `BTreeMap` order and silently falls back to a `5777`-byte stateless signature (`5778` B with sighash) on the second leaf.
3. **TOCTOU between `max_next_signature_size` and `store.reserve` (`src/shrincs/signer.rs` L200–269, `src/shrincs/state.rs` L340–352):**
   - `next_signature_sizes` (L206–224) is read-only (`"Does not consume state"`, L201).
   - `sign_message` (L242–269) calls `store.reserve(&self.public_key, structure)` once per signature (L254–256), returning `Ok(None)` upon exhaustion and passing `counter = None` into `bdk_shrincs::sign_with_limit` (L260–267), which produces a `5777`-byte stateless signature.
   - `FileStateStore::mark_exhausted` (`src/shrincs/state.rs` L348–351) deliberately ignores the lock (`self.write(key, KeyState::Exhausted)`), and any concurrent signer process sharing the state directory can consume counters between `builder.finish()` and `sign_pqc`.
4. **Absence of post-sign / pre-broadcast feerate check:**
   - `Wallet::try_finalize_psbt_with` (`src/wallet/mod.rs` L1687–1770) and `p2mr::verify_finalized_psbt_input` (`src/p2mr/mod.rs` L800) do not check the finalized feerate.
   - `examples/p2mr_signet.rs` L326–336 logs the computed `sat/vB` and immediately calls `client.transaction_broadcast(&tx)?` without checking `fee / tx.weight() >= FeeRate::BROADCAST_MIN` (and `psbt.extract_tx()` only enforces an upper max-fee-rate ceiling).

### Clean-room weight and feerate derivation

For standard 2-output P2MR transactions (`43` B per P2MR output, `41` B non-witness per input, `10` B tx header, `2` WU SegWit marker/flag, `51` B `pk_mr(shrincs)` leaf script, `33` B control block for a 2-leaf tree) budgeted at `FeeRate::BROADCAST_MIN` (`1 sat/vB`):

| Scenario | Budgeted sig(s) | Budgeted vsize & fee (`1 sat/vB`) | Actual post-fallback sig(s) | Final vsize | Final effective feerate | Ratio vs `BROADCAST_MIN` |
|---|---:|---:|---|---:|---:|---:|
| 1-in `mr({multi_mr(2,A,B), pk_mr(A)})`, depth 2 (deterministic multi-leaf) | `2 x 565 B` (`multi_mr` max) | `457 vB` (`457 sat`) | `1 x 5778 B` stateless (`pk_mr` leaf) | `1605 vB` (`6418 WU`) | `0.2847 sat/vB` (`71.2 sat/kwu`) | `3.51x` below |
| 1-in `mr({pk_mr(hybrid(A,P)), pk_mr(A)})`, depth 2 (deterministic multi-leaf) | `1 x 697 B` (hybrid max) | `351 vB` (`351 sat`) | `1 x 5778 B` stateless (`pk_mr` leaf) | `1605 vB` (`6418 WU`) | `0.2187 sat/vB` (`54.7 sat/kwu`) | `4.57x` below |
| 2-in `pqc_and_ecc`, `TREE_DEPTH = 16` (TOCTOU: 1 stateful burned + 1 stateless) | `2 x 790 B` | `619 vB` (`619 sat`) | `790 B` stateful + `5778 B` stateless | `1866 vB` (`7462 WU`) | `0.3317 sat/vB` (`83.0 sat/kwu`) | `3.01x` below |
| 1-in `pqc_and_ecc`, depth 1 (TOCTOU: 1 stateless fallback) | `1 x 549 B` | `298 vB` (`298 sat`) | `1 x 5778 B` stateless | `1605 vB` (`6418 WU`) | `0.1857 sat/vB` (`46.4 sat/kwu`) | `5.39x` below |
