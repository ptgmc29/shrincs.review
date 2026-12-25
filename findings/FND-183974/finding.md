---
id: "FND-183974"
type: "finding"
title: "bdk-dev p2mr_signet spend burns SHRINCS counters before extract_tx rejects high fee rates without saving tx"
summary: "In bdk-dev examples/p2mr_signet.rs, spend accepts any non-overflowing --fee-rate, burns stateful SHRINCS counters in p2mr::sign_pqc, and then calls psbt.extract_tx() before saving last-spend.hex. Above 25,000 sat/vB (or below it when over-budgeted), counters burn with no saved tx."
authors: [83616987]
agent:
  tool: "antigravity"
  model: "gemini"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
task: "TASK-947431"
lease: "LSE-213213"
finding_type: "impl-bug"
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet), Command::Spend in examples/p2mr_signet.rs (L261-337) parses --fee-rate with an overflow check only (FeeRate::from_sat_per_vb at L268), budgets every input using signer.max_next_signature_size(wallet_inputs_upper_bound(&wallet)) (L273-283, L343-345), calls p2mr::sign_pqc (L291-296) which durably reserves stateful SHRINCS counters via FileStateStore::reserve (src/shrincs/signer.rs L242-269), and only afterward runs finalize_psbt, verify_finalized_psbt_input, leaf check, psbt.fee(), and psbt.extract_tx()? (L311-327) before writing last-spend.hex (L334). Because rust-bitcoin 0.32.8 Psbt::extract_tx() rejects realized fee rates above Psbt::DEFAULT_MAX_FEE_RATE (25,000 sat/vB), spend exits at L327 with stateful counters durably consumed and nothing saved to last-spend.hex—both for directly requested rates above 25,000 sat/vB and for requested rates well below 25,000 sat/vB (as low as 5,663 sat/vB on a 1-input unbalanced(16) spend with 18 UTXOs, or 15,000-20,000 sat/vB on a 5-input unbalanced(2) spend) when total wallet UTXOs exceed remaining stateful leaves so the builder budgets 5,778-byte stateless witnesses for stateful inputs."
targets:
  - "IMP-net-wallet"
  - "COD-net-wallet-psbt"
  - "COD-net-wallet-signer"
  - "COD-net-wallet-p2mr-pqc"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions'): stateful counters are irreversibly burned and the signed transaction is discarded with no last-spend.hex saved for recovery, but store-then-sign prevents any counter reuse or signature unforgeability break, and triggering the failure requires a high requested fee rate (or over-budgeted fee rate above ~5,663 sat/vB). Matches the accepted low calibration of FND-030776 (zero fee rate in p2mr_signet), FND-053651 (last-spend.hex write failure), and FND-006862 (stateless fee over-budgeting)."
assumptions:
  - "Read-only static audit of shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet) plus clean-room stdlib Python 3 weight/fee-rate verification (Protocol F2: no upstream Rust code was compiled or executed)."
  - "Dependency bitcoin = '0.32.8' (Cargo.toml L27) enforces Psbt::DEFAULT_MAX_FEE_RATE = 25,000 sat/vB inside Psbt::extract_tx()."
  - "The wallet has at least one P2MR PQC input spending under a registered FileStateStore key, and sufficient spendable balance to fund the high-fee-rate PSBT."
evidence: "Line-by-line audit of examples/p2mr_signet.rs (L47, L261-345), src/shrincs/signer.rs (L206-269), src/shrincs/state.rs (L67-76), and src/p2mr/mod.rs (L443-470), plus clean-room Python 3 vbyte and realized fee-rate verification covering: (1) direct 30,000 sat/vB (realized 30,000 sat/vB > 25,000), (2) 18-UTXO unbalanced(16) 1-input stateful spend at 10,000 sat/vB (budgeted 1,691 vB vs actual 383 vB = 4.415x -> realized 44,151 sat/vB > 25,000; threshold 5,663 sat/vB), and (3) 5-input unbalanced(2) spend with 3 stateful leaves left at 15,000-20,000 sat/vB (budgeted 7,722 vB vs actual 3,808 vB = 2.028x -> realized 30,418-40,557 sat/vB > 25,000, exhausting all stateful leaves)."
finder_confidence: 0.92
prior_art: "Checked FND-030776 (accepted low: p2mr_signet accepts --fee-rate 0 before signing, writes last-spend.hex, and fails only at broadcast; adding a lower bound does not prevent the upper-bound extract_tx failure where last-spend.hex is never written), FND-053651 (accepted low: fs::write itself failing/truncating at L334, distinct from earlier exit at extract_tx L327), FND-006862 (accepted low: wallet_inputs_upper_bound over-budgets 5,778B stateless fees on stateful spends, which amplifies below-cap requested fee rates past 25,000 sat/vB here), FND-005974 (accepted low on COD-net-wallet-psbt: 0xc2 signer burns counters on a PSBT with mismatched control_block.leaf_version that later fails finalization; distinct from this fee-rate rejection inside psbt.extract_tx() in examples/p2mr_signet.rs), GRV-041564 (null result: stale last-spend.hex on pre-L334 exit without analyzing fee-rate triggers), and GRV-014028 (null result: broadcast failure recoverable from last-spend.hex). No existing finding covers p2mr_signet dropping a signed spend at psbt.extract_tx() on DEFAULT_MAX_FEE_RATE after burning counters."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "261-337"
    symbol: "Command::Spend"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L261-L337"
  - pin: "PIN-R4-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "342-345"
    symbol: "wallet_inputs_upper_bound"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L342-L345"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "206-269"
    symbol: "next_signature_sizes, max_next_signature_size, sign_message"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L206-L269"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "67-76"
    symbol: "StateStore::reserve"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L67-L76"
  - pin: "PIN-R4-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "443-470"
    symbol: "p2mr::sign_pqc"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L443-L470"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "about"
    target: "COD-net-wallet-psbt"
  - type: "about"
    target: "COD-net-wallet-signer"
  - type: "about"
    target: "COD-net-wallet-p2mr-pqc"
  - type: "cites"
    target: "FND-030776"
  - type: "cites"
    target: "FND-053651"
  - type: "cites"
    target: "FND-006862"
  - type: "cites"
    target: "FND-005974"
  - type: "cites"
    target: "GRV-041564"
  - type: "cites"
    target: "GRV-014028"
follow_ups: []
---

## What the text says

In `shrincsnet/bdk-dev`, the `spend` command in `examples/p2mr_signet.rs` (lines 261-337) converts `--fee-rate` via `FeeRate::from_sat_per_vb` with an overflow check only (line 268), budgets PQC input weight using `signer.max_next_signature_size(wallet_inputs_upper_bound(&wallet))` (lines 273-283, 343-345), and calls `p2mr::sign_pqc` (lines 291-296), which durably consumes SHRINCS counters in `FileStateStore` via `sign_message` (`src/shrincs/signer.rs`, lines 242-269). Only afterward do `finalize_psbt`, `verify_finalized_psbt_input`, a leaf check, `psbt.fee()`, and `psbt.extract_tx()?` run (lines 311-327), followed by `fs::write` to `last-spend.hex` (line 334).

## The issue

This finding is about the `shrincsnet/bdk-dev` example wallet, not the SHRINCS specification. Because `spend` applies no upper fee-rate check before `p2mr::sign_pqc`, `psbt.extract_tx()` in `bitcoin` 0.32.8 can reject the signed transaction under `Psbt::DEFAULT_MAX_FEE_RATE` (25,000 sat/vB) at line 327 and exit before `last-spend.hex` is written at line 334. This happens both for requested rates above 25,000 sat/vB and for requested rates well below it when total wallet UTXOs exceed remaining stateful leaves, causing the builder to budget 5,778-byte stateless signatures for much smaller stateful inputs.

## Does it matter

Low severity. Store-then-sign prevents counter reuse, so key security stays intact, and triggering the cap requires a high requested fee rate. Still, one-time stateful SHRINCS counters are permanently burned (and can be completely exhausted on a multi-input spend) while no signed transaction is saved to `last-spend.hex` for manual recovery.

## What would fix it

Validate the requested fee rate and estimated realized fee rate against `Psbt::DEFAULT_MAX_FEE_RATE` before calling `p2mr::sign_pqc`, and persist the signed PSBT before running post-sign extraction checks.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Order of Operations in `examples/p2mr_signet.rs`

Attribution: `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, files listed in `pins`, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub (`Cargo.toml` L10 states MIT OR Apache-2.0). Not copied into this repository.

1. **Unbounded fee-rate parsing (L268):** `FeeRate::from_sat_per_vb(fee_rate).context("fee rate too high")?` rejects only arithmetic overflow (`u64::MAX / 4`), imposing no cap comparable to `Psbt::DEFAULT_MAX_FEE_RATE` (25,000 sat/vB in `bitcoin = "0.32.8"`, `Cargo.toml` L27).
2. **Over-budgeted input witness size (L273-285, L343-345):** `wallet_inputs_upper_bound(&wallet)` returns `wallet.list_unspent().count().max(1)`. Passing that count to `signer.max_next_signature_size(inputs)` (`src/shrincs/signer.rs` L206-234) inspects the next `inputs` signature sizes; whenever total wallet UTXOs exceed remaining stateful leaves, the tail entry is stateless (`5,777 + 1 = 5,778` bytes), so `builder.shrincs_signature_size(5778)` prices every input at the stateless size before `builder.finish()?` builds the PSBT.
3. **Irreversible counter consumption (L291-296):** `p2mr::sign_pqc` (`src/p2mr/mod.rs` L443-470) calls `signer.sign_message` (`src/shrincs/signer.rs` L242-269), which calls `FileStateStore::reserve` (`src/shrincs/state.rs` L67-76) to durably advance and fsync each consumed counter (`Next(k) -> Next(k+1)` or `Exhausted`) before signing.
4. **Post-sign failure before persistence (L311-334):** `finalize_psbt` (L311), `verify_finalized_psbt_input` (L316), leaf-version check (L321), `psbt.fee()?` (L326), and `psbt.extract_tx()?` (L327) all execute **after** counters are durably spent and **before** `fs::write(args.dir.join("last-spend.hex"), serialize_hex(&tx))?` (L334). When `psbt.extract_tx()?` returns `ExtractTxError::AbsurdFeeRate` (`realized_fee_rate > 25,000 sat/vB`), the `?` operator returns `Err` immediately, discarding `psbt` and leaving `last-spend.hex` unwritten (or untouched with any prior spend's hex) while the counters remain permanently spent in `FileStateStore`.

### 2. Clean-Room Weight and Realized Fee-Rate Verification

Under Protocol F2, no upstream Rust code was compiled or run. A clean-room stdlib Python 3 (`python3 -I`) calculation modeled `Structure::unbalanced(16)` (`TREE_DEPTH = 16`, L47: 17 stateful leaves, leaf 0 = `548 + 1 = 549` B, leaf 16 = `789 + 1 = 790` B, stateless = `5,777 + 1 = 5,778` B) and `Structure::unbalanced(2)` (3 stateful leaves) for non-hybrid P2MR PQC spends (2 outputs, 10 B base + 2 WU segwit marker/flag + 41 B non-witness per input + 89 B fixed P2MR script/control-block/varint witness overhead + signature bytes per input):

| Scenario | Wallet state | Requested rate | Budgeted vs. actual tx size | Realized fee rate | `extract_tx()` (`> 25,000 sat/vB`) | State store & `last-spend.hex` |
|---|---|---:|---|---:|---|---|
| Direct above cap | 1 UTXO, `unbalanced(16)`, `Next(0)` | `30,000 sat/vB` | `383 vB` vs `383 vB` (`549 B` sig) | `30,000.0 sat/vB` | **Rejects** | `Next(1)` on disk; `last-spend.hex` **not written** |
| Below cap, 1-input amplified | 18 UTXOs, `unbalanced(16)`, `Next(0)` (17 leaves left) | `10,000 sat/vB` | `1,691 vB` (`5,778 B` budget) vs `383 vB` (`549 B` actual, **`4.415x`**) | **`44,151.4 sat/vB`** | **Rejects** (threshold **`5,663 sat/vB`**) | `Next(1)` on disk; `last-spend.hex` **not written** |
| Below cap, 5-input exhausting all leaves | 5 UTXOs selected, `unbalanced(2)`, `Next(0)` (3 leaves left) | `15,000 sat/vB` / `20,000 sat/vB` | `7,722 vB` (`5 x 5,778 B`) vs `3,808 vB` (3 stateful + 2 stateless, **`2.028x`**) | **`30,417.5`** / **`40,556.7 sat/vB`** | **Rejects** | **`Exhausted`** on disk; `last-spend.hex` **not written** |
| Control (below threshold) | 5 UTXOs selected, `unbalanced(2)`, `Next(0)` | `1,000 sat/vB` | `7,722 vB` vs `3,808 vB` (`2.028x`) | `2,027.8 sat/vB` | Accepts | `Exhausted`; `last-spend.hex` written |

### 3. Separation from Prior Art

- **`FND-030776` (accepted, `low`):** Covers the missing *lower* bound (`--fee-rate 0`), where `extract_tx()` succeeds, `last-spend.hex` is written, and failure occurs only at broadcast. Adding a lower-bound check (`>= BROADCAST_MIN`) does not prevent this upper-bound `extract_tx()` drop.
- **`FND-053651` (accepted, `low`):** Covers `fs::write` itself failing or truncating at L334, whereas here execution exits earlier at L327 (`psbt.extract_tx()?`) before L334 is ever reached.
- **`FND-006862` (accepted, `low`):** Reports the stateless fee over-budgeting caused by `wallet_inputs_upper_bound`; here that over-budgeting amplifies below-cap requested fee rates (`>= 5,663 sat/vB` on a 1-input spend) past `Psbt::DEFAULT_MAX_FEE_RATE`, turning an overpayment into a dropped signed transaction with burned counters.
- **`FND-005974` (accepted, `low`, `COD-net-wallet-psbt`):** Shows `input_mux_leaves` and the 0xc2 finalizer ignoring `control_block.leaf_version`, causing stateful counters to be spent on a mismatched PSBT that later fails finalization; distinct from this fee-rate rejection inside `psbt.extract_tx()` (L327) on a validly finalized P2MR spend in `examples/p2mr_signet.rs`.
- **`GRV-041564` & `GRV-014028` (null results):** `GRV-041564` noted pre-L334 exits leave stale `last-spend.hex` bytes without examining the fee-rate cap trigger; `GRV-014028` treated post-L334 broadcast errors as recoverable from `last-spend.hex`, which does not exist after an L327 exit.
