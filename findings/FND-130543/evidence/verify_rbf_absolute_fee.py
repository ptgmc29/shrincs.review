#!/usr/bin/env python3
"""Clean-room stdlib-only model of Wallet::build_fee_bump + Wallet::create_tx
weight and fee accounting in SatoshiPortal/bdk-hashcover @ 30a15c6995f0318682f0fbda78baf60ad2d5305c
(with miniscript @ 6db34cb14f8b40e9a9603f52b5036f554a472d39).

Models:
  - Standard two-leaf P2MR wallet descriptor from src/p2mr/mod.rs:89-91:
      mr({pk_mr(<ecc>),pk_mr(shrincs(<shrincs>))})
  - Leaf witness weight formulas from miniscript src/descriptor/mr.rs:292-318, 1053-1111.
  - FeeRate * Weight ceiling division and Amount / Weight floor division from bitcoin 0.32.8.
  - Wallet::create_tx FeePolicy::FeeRate and FeePolicy::FeeAmount checks
    (src/wallet/mod.rs:1259-1285, 1316, 1359-1368) and coin selection
    (src/wallet/coin_selection.rs:304-370).
  - BIP 125 Rule 3 (replacement_fee >= conflicting_fees) and Rule 4
    (replacement_fee >= conflicting_fees + incremental_relay_fee * replacement_vsize).
"""

import math

# Constants from crates/shrincs/src/lib.rs:59-90 and miniscript src/descriptor/mr.rs
SECP256K1_PK_LEN = 32
SECP256K1_SIG_LEN = 64
SHRINCS_PK_LEN = 48
SHRINCS_STATELESS_SIG_LEN = 5777
SHRINCS_STATEFUL_MIN_SIG_LEN = 548  # Structure::unbalanced(d), counter 0

# bitcoin 0.32.8 constants
BROADCAST_MIN_SAT_PER_KWU = 250  # 1 sat/vB
TXIN_DEFAULT_SEGWIT_WEIGHT = 41 * 4 + 1  # 165 WU (41 base bytes * 4 + 1 empty witness varint)

# Output script lengths
P2WPKH_SPK_LEN = 22  # tests/p2mr.rs:40 recipient
P2MR_SPK_LEN = 34    # OP_2 <32-byte Merkle root>


def varint_len(n: int) -> int:
    if n < 0xFD:
        return 1
    if n <= 0xFFFF:
        return 3
    if n <= 0xFFFFFFFF:
        return 5
    return 9


def fee_wu(sat_per_kwu: int, wu: int) -> int:
    """bitcoin 0.32 FeeRate::fee_wu: ceiling division (sat_per_kwu * wu) / 1000."""
    return (sat_per_kwu * wu + 999) // 1000


def fee_rate_from_amount_weight(sat: int, wu: int) -> int:
    """bitcoin 0.32 Amount / Weight: floor division (sat * 1000) / wu."""
    return (sat * 1000) // wu


def vsize_from_wu(wu: int) -> int:
    """Bitcoin Core GetVirtualTransactionSize: ceil(weight / 4)."""
    return (wu + 3) // 4


def leaf_script_size(key_lens: list[int], k: int | None) -> int:
    """miniscript src/descriptor/mr.rs:292-300."""
    keys = sum((1 if ln < 76 else 2) + ln + 1 for ln in key_lens)
    assert k is None, "single-key pk_mr leaf"
    return keys


def leaf_witness_size_parts(depth: int, script_len: int, elems: int, sat_len: int) -> int:
    """miniscript src/descriptor/mr.rs:309-318."""
    cb_len = 1 + 32 * depth
    return (
        (varint_len(elems + 2) - varint_len(0))
        + sat_len
        + varint_len(script_len)
        + script_len
        + varint_len(cb_len)
        + cb_len
    )


def estimate_satisfaction_weight(mode: str, shrincs_sig_size: int | None = None) -> int:
    """Wallet::satisfaction_weight (src/wallet/mod.rs:1789-1812) for
    mr({pk_mr(<ecc>),pk_mr(shrincs(<shrincs>))}) where both leaves have depth 1."""
    depth = 1
    if mode == "ecc":
        # p2mr_ecc_spend() -> weight_to_satisfy_with_keys(0, secp256k1)
        script_len = leaf_script_size([SECP256K1_PK_LEN], None)  # 34
        sig_len = SECP256K1_SIG_LEN + 1  # 65 (explicit sighash budget)
        sat_len = varint_len(sig_len) + sig_len  # 66
        return leaf_witness_size_parts(depth, script_len, 1, sat_len)
    elif mode == "shrincs":
        script_len = leaf_script_size([SHRINCS_PK_LEN], None)  # 50
        sig_len = (SHRINCS_STATELESS_SIG_LEN + 1) if shrincs_sig_size is None else shrincs_sig_size
        sat_len = varint_len(sig_len) + sig_len
        return leaf_witness_size_parts(depth, script_len, 1, sat_len)
    raise ValueError(mode)


def actual_witness_bytes(mode: str, sig_len: int) -> int:
    """Actual serialized witness byte count for 1-key depth-1 P2MR spend."""
    depth = 1
    cb_len = 1 + 32 * depth  # 33
    script_len = leaf_script_size([SECP256K1_PK_LEN if mode == "ecc" else SHRINCS_PK_LEN], None)
    # stack: [sig, script, control_block] -> 3 elements
    return (
        varint_len(3)
        + varint_len(sig_len) + sig_len
        + varint_len(script_len) + script_len
        + varint_len(cb_len) + cb_len
    )


def simulate_create_tx_fee(sat_per_kwu: int, sat_wu: int) -> tuple[int, dict[str, int]]:
    """Exact Wallet::create_tx + select_sorted_utxos + decide_change fee model
    for 1 local P2MR input, 1 P2WPKH recipient, and 1 P2MR change output."""
    # L1316: tx has 0 inputs, 1 P2WPKH output -> base = 10 + (8 + 1 + 22) = 41 B = 164 WU
    base_and_recipient_wu = (10 + 8 + 1 + P2WPKH_SPK_LEN) * 4
    base_fee = fee_wu(sat_per_kwu, base_and_recipient_wu)

    # coin_selection.rs:339-352: TxIn::default().segwit_weight() + satisfaction_weight
    input_wu = TXIN_DEFAULT_SEGWIT_WEIGHT + sat_wu
    input_fee = fee_wu(sat_per_kwu, input_wu)

    # coin_selection.rs:304-308: drain_output_len = serialize(drain_script).len() + 8
    change_wu = (8 + 1 + P2MR_SPK_LEN) * 4  # 43 * 4 = 172 WU
    change_fee = fee_wu(sat_per_kwu, change_wu)

    total_fee = base_fee + input_fee + change_fee
    return total_fee, {
        "base_and_recipient_wu": base_and_recipient_wu,
        "input_wu": input_wu,
        "change_wu": change_wu,
        "estimated_total_wu": base_and_recipient_wu + input_wu + change_wu,
        "base_fee": base_fee,
        "input_fee": input_fee,
        "change_fee": change_fee,
        "total_fee": total_fee,
    }


def actual_tx_weight(mode: str, actual_sig_len: int) -> int:
    """Actual BIP 141 transaction weight for 1 input, 1 P2WPKH recipient, 1 P2MR change."""
    base_bytes = 10 + 41 + (8 + 1 + P2WPKH_SPK_LEN) + (8 + 1 + P2MR_SPK_LEN)  # 125 B
    wit_bytes = actual_witness_bytes(mode, actual_sig_len)
    return base_bytes * 4 + 2 + wit_bytes


def main() -> None:
    sat_wu_stateless = estimate_satisfaction_weight("shrincs", None)
    sat_wu_stateful = estimate_satisfaction_weight("shrincs", SHRINCS_STATEFUL_MIN_SIG_LEN + 1)
    sat_wu_ecc = estimate_satisfaction_weight("ecc")

    print("=== Satisfaction weight estimates (mr({pk_mr(ecc),pk_mr(shrincs)})) ===")
    print(f"Default stateless SHRINCS (5778 B budget): {sat_wu_stateless} WU")
    print(f"Compact stateful SHRINCS  (549 B budget):  {sat_wu_stateful} WU")
    print(f"ECC leaf p2mr_ecc_spend() (65 B budget):   {sat_wu_ecc} WU")
    print()

    # Step 1: Original unconfirmed transaction tx1 (stateless SHRINCS @ 2 sat/vB = 500 sat/kwu)
    orig_rate_kwu = 500  # 2.0 sat/vB
    orig_fee, orig_detail = simulate_create_tx_fee(orig_rate_kwu, sat_wu_stateless)
    orig_actual_wu = actual_tx_weight("shrincs", SHRINCS_STATELESS_SIG_LEN)
    orig_vsize = vsize_from_wu(orig_actual_wu)
    prev_rate_kwu = fee_rate_from_amount_weight(orig_fee, orig_actual_wu)
    req_rate_kwu = prev_rate_kwu + BROADCAST_MIN_SAT_PER_KWU

    print("=== Original unconfirmed transaction tx1 (stateless SHRINCS @ 2 sat/vB) ===")
    print(f"Estimated WU: {orig_detail['estimated_total_wu']} WU | Actual finalized WU: {orig_actual_wu} WU ({orig_vsize} vB)")
    print(f"previous_fee.absolute = {orig_fee} sat")
    print(f"previous_fee.rate     = {prev_rate_kwu} sat/kwu ({prev_rate_kwu / 250:.3f} sat/vB)")
    print(f"create_tx required_feerate (L1273-1276) = {req_rate_kwu} sat/kwu ({req_rate_kwu / 250:.3f} sat/vB)")
    print()

    cases = [
        ("Case A: p2mr_ecc_spend() @ 5 sat/vB", "ecc", sat_wu_ecc, SECP256K1_SIG_LEN, 1250),
        ("Case B: shrincs_signature_size(549) @ 5 sat/vB", "shrincs", sat_wu_stateful, SHRINCS_STATEFUL_MIN_SIG_LEN, 1250),
        ("Control: default stateless (no reprice) @ 3 sat/vB", "shrincs", sat_wu_stateless, SHRINCS_STATELESS_SIG_LEN, 750),
    ]

    for label, mode, est_sat_wu, actual_sig_len, bump_rate_kwu in cases:
        passes_create_tx = bump_rate_kwu >= req_rate_kwu
        repl_fee, detail = simulate_create_tx_fee(bump_rate_kwu, est_sat_wu)
        repl_wu = actual_tx_weight(mode, actual_sig_len)
        repl_vsize = vsize_from_wu(repl_wu)

        # BIP 125 Rule 3: repl_fee >= orig_fee
        rule3_pass = repl_fee >= orig_fee
        rule3_delta = repl_fee - orig_fee

        # BIP 125 Rule 4 (incremental relay fee 100 sat/kvB in Core v32 / PIN-R4-net-node, and 1000 sat/kvB legacy)
        inc_100 = (100 * repl_vsize + 999) // 1000
        rule4_100_min = orig_fee + inc_100
        rule4_100_pass = repl_fee >= rule4_100_min

        inc_1000 = repl_vsize  # 1000 sat/kvB = 1 sat/vB
        rule4_1000_min = orig_fee + inc_1000
        rule4_1000_pass = repl_fee >= rule4_1000_min

        # Find smallest integer sat/vB that clears Rule 3 and Rule 4 (100 sat/kvB)
        min_r3_sat_vb = next(
            r for r in range(1, 100) if simulate_create_tx_fee(r * 250, est_sat_wu)[0] >= orig_fee
        )
        min_r4_sat_vb = next(
            r for r in range(1, 100) if simulate_create_tx_fee(r * 250, est_sat_wu)[0] >= rule4_100_min
        )

        print(f"=== {label} ===")
        print(f"  Passes create_tx FeeRate check (L1277): {passes_create_tx} ({bump_rate_kwu} >= {req_rate_kwu} sat/kwu)")
        print(f"  Replacement weight: est {detail['estimated_total_wu']} WU | actual {repl_wu} WU ({repl_vsize} vB, {orig_vsize / repl_vsize:.2f}x smaller)")
        print(f"  Replacement total fee: {repl_fee} sat (vs previous_fee.absolute = {orig_fee} sat, delta = {rule3_delta:+d} sat)")
        print(f"  BIP 125 Rule 3 (>= {orig_fee} sat):             {'PASS' if rule3_pass else 'FAIL'}")
        print(f"  BIP 125 Rule 4 @ 100 sat/kvB (>= {rule4_100_min} sat):  {'PASS' if rule4_100_pass else 'FAIL'} (shortfall {rule4_100_min - repl_fee} sat)")
        print(f"  BIP 125 Rule 4 @ 1000 sat/kvB (>= {rule4_1000_min} sat): {'PASS' if rule4_1000_pass else 'FAIL'} (shortfall {rule4_1000_min - repl_fee} sat)")
        print(f"  Lowest integer sat/vB clearing Rule 3 / Rule 4 (100 sat/kvB): {min_r3_sat_vb} / {min_r4_sat_vb} sat/vB")
        print()

    # Assertions verifying the finding
    fee_a, _ = simulate_create_tx_fee(1250, sat_wu_ecc)
    fee_b, _ = simulate_create_tx_fee(1250, sat_wu_stateful)
    fee_ctrl, _ = simulate_create_tx_fee(750, sat_wu_stateless)
    assert 1250 >= req_rate_kwu and fee_a < orig_fee
    assert 1250 >= req_rate_kwu and fee_b < orig_fee
    assert 750 >= req_rate_kwu and fee_ctrl >= orig_fee + vsize_from_wu(orig_actual_wu)
    print("ALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
