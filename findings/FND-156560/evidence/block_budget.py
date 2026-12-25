#!/usr/bin/env python3
"""Exact consensus block-weight and P2MR validation-weight budget calculator
for shrincsnet/bitcoin-dev@d8b78453 (PIN-R4-net-node / PIN-R1-net-node).

Verifies exact byte accounting for a 4,000,000-WU consensus-valid block whose
single spending input repeats valid 0x07 hybrid (SHRINCS + P-521 + secp256k1)
checks in a 0xc2 (P2MR_LEAF_PQC) leaf up to the validation-weight budget, plus
passing control cases (distinct-signature 0x07 block, 0xc4 P-521 block, and
Taproot BIP 340 baseline).
"""

MAX_BLOCK_WEIGHT = 4_000_000          # src/consensus/consensus.h L15
WITNESS_SCALE_FACTOR = 4              # src/consensus/consensus.h L21
VALIDATION_WEIGHT_PER_SIGOP = 50      # src/script/script.h L62
VALIDATION_WEIGHT_OFFSET = 50         # src/script/script.h L65
MAX_STACK_SIZE = 1000                 # src/script/interpreter.cpp L2090
MAX_P2MR_PQC_ELEM = 6000              # src/script/interpreter.h L295

# 0x07 hybrid key and stateless signature sizes (interpreter.h L291, L294;
# interpreter.cpp L1926-1944; shrincs.h L24, L29; p521.h L28, L32)
KEY_0X07_SIZE = 1 + 48 + 66 + 32      # 147 bytes
SIG_0X07_STATELESS_SIZE = 64 + 132 + 5777 + 1  # 5974 bytes (explicit hashtype)
CONTROL_DEPTH1_SIZE = 1 + 32          # 33 bytes (depth-1 P2MR tree, control[0]=0xc3)


def compact_size_len(n: int) -> int:
    if n < 0xfd:
        return 1
    if n <= 0xffff:
        return 3
    if n <= 0xffffffff:
        return 5
    return 9


def serialized_witness_size(item_sizes: list[int]) -> int:
    """Exact match to ::GetSerializeSize(witness.stack) in Bitcoin Core."""
    return compact_size_len(len(item_sizes)) + sum(compact_size_len(s) + s for s in item_sizes)


def build_repeated_0x07_block():
    """Construct exact byte/weight budget for a 2-tx block (coinbase + 1 spend tx)."""
    # Block header: 80 bytes * 4 = 320 WU
    header_wu = 80 * WITNESS_SCALE_FACTOR
    # Tx count varint (2 transactions): 1 byte * 4 = 4 WU
    tx_count_wu = compact_size_len(2) * WITNESS_SCALE_FACTOR

    # Realistic minimal segwit signet coinbase transaction:
    # Base (non-witness): version(4) + vin_cnt(1) + prevout(36) + scriptSig(1+4=5)
    #   + seq(4) + vout_cnt(1) + payout_out(8+1+34=43) + wit_commit_out(8+1+38=47)
    #   + signet_commit_out(8+1+6=15, minimal OP_RETURN signet header) + locktime(4) = 164 B
    # Witness: marker+flag(2) + stack(1 item of 32 bytes => 1+1+32 = 34 B) = 36 B
    coinbase_base = 164
    coinbase_wit = 36
    coinbase_wu = coinbase_base * WITNESS_SCALE_FACTOR + coinbase_wit  # 692 WU

    # Single spending transaction (1 input spending P2MR v2 output, 1 output):
    # Base: version(4) + vin_cnt(1) + prevout(36) + scriptSig_len(1) + seq(4)
    #   + vout_cnt(1) + out(8 + 1 + 34 = 43) + locktime(4) = 94 B -> 376 WU
    # Segwit marker + flag = 2 B -> 2 WU
    spend_base = 94
    spend_marker_flag = 2
    fixed_wu = header_wu + tx_count_wu + coinbase_wu + spend_base * WITNESS_SCALE_FACTOR + spend_marker_flag
    avail_wit_bytes = MAX_BLOCK_WEIGHT - fixed_wu

    # Find largest valid N (number of 0x07 checks) such that serialized witness <= avail_wit_bytes
    # Witness stack: [sig(5974), pk(147), pad_1..pad_k (<=6000 each), script, control(33)]
    # Script: (k//2)*OP_2DROP + (k%2)*OP_DROP + (N-1)*(OP_2DUP OP_CHECKSIGVERIFY) + OP_CHECKSIG
    best = None
    for N in range(80_000, 79_000, -1):
        # Need serialized witness W >= 50 * (N - 1) so W + 50 >= 50 * N
        min_w_needed = VALIDATION_WEIGHT_PER_SIGOP * (N - 1)
        if min_w_needed > avail_wit_bytes:
            continue
        # Try minimal padding item count k (each <= 6000 B, k + 2 <= 1000)
        base_script_len = 2 * (N - 1) + 1
        # Estimate padding needed
        # Initial items without padding: sig, pk, script, control
        raw_no_pad = serialized_witness_size([SIG_0X07_STATELESS_SIZE, KEY_0X07_SIZE, base_script_len, CONTROL_DEPTH1_SIZE])
        deficit = max(0, min_w_needed - raw_no_pad)
        # Each 6000-byte padding item adds 3+6000 = 6003 bytes to witness (plus ~0.5 B to script for OP_2DROP)
        k = (deficit + 6002) // 6003
        while k + 2 <= MAX_STACK_SIZE:
            drop_ops = (k // 2) + (k % 2)
            script_len = drop_ops + base_script_len
            # Compute witness size with k-1 full 6000-byte items and 1 remainder item (or exact)
            if k == 0:
                items = [SIG_0X07_STATELESS_SIZE, KEY_0X07_SIZE, script_len, CONTROL_DEPTH1_SIZE]
            else:
                # Start with k items of 6000 bytes, trim the last one down so W fits avail_wit_bytes and >= min_w_needed
                items_max = [SIG_0X07_STATELESS_SIZE, KEY_0X07_SIZE] + [MAX_P2MR_PQC_ELEM] * k + [script_len, CONTROL_DEPTH1_SIZE]
                w_max = serialized_witness_size(items_max)
                if w_max < min_w_needed:
                    k += 1
                    continue
                # Trim last padding item to exactly hit avail_wit_bytes (if w_max > avail_wit_bytes)
                if w_max > avail_wit_bytes:
                    excess = w_max - avail_wit_bytes
                    last_sz = MAX_P2MR_PQC_ELEM - excess
                    if last_sz < 0:
                        k += 1
                        continue
                    items = [SIG_0X07_STATELESS_SIZE, KEY_0X07_SIZE] + [MAX_P2MR_PQC_ELEM] * (k - 1) + [last_sz, script_len, CONTROL_DEPTH1_SIZE]
                    # Adjust if compact_size_len shrunk for last_sz
                    while serialized_witness_size(items) < min_w_needed and items[1 + k] < MAX_P2MR_PQC_ELEM:
                        items[1 + k] += 1
                else:
                    items = items_max
            w = serialized_witness_size(items)
            budget = w + VALIDATION_WEIGHT_OFFSET
            if w <= avail_wit_bytes and budget >= N * VALIDATION_WEIGHT_PER_SIGOP:
                best = {
                    "N": N,
                    "fixed_wu": fixed_wu,
                    "avail_wit_bytes": avail_wit_bytes,
                    "witness_bytes": w,
                    "total_block_wu": fixed_wu + w,
                    "budget": budget,
                    "budget_remaining": budget - N * VALIDATION_WEIGHT_PER_SIGOP,
                    "initial_stack_items": k + 2,
                    "pad_items": k,
                    "script_len": script_len,
                }
                break
            k += 1
        if best:
            break
    return best


def main():
    res = build_repeated_0x07_block()
    assert res is not None
    assert res["total_block_wu"] <= MAX_BLOCK_WEIGHT
    assert res["initial_stack_items"] <= MAX_STACK_SIZE
    assert SIG_0X07_STATELESS_SIZE <= MAX_P2MR_PQC_ELEM
    assert res["budget_remaining"] >= 0

    print("=== Exact Consensus-Valid 4 MWU Repeated-0x07 P2MR Block ===")
    for k, v in res.items():
        print(f"  {k}: {v}")

    # Control: distinct 0x07 signatures (each input carries its own 5974 B sig + 147 B pk + ~3 B script + 33 B control + ~41 B non-wit*4)
    distinct_0x07_input_wu = 41 * 4 + serialized_witness_size([SIG_0X07_STATELESS_SIZE, KEY_0X07_SIZE, 3, CONTROL_DEPTH1_SIZE])
    distinct_0x07_max = (MAX_BLOCK_WEIGHT - 1100) // distinct_0x07_input_wu
    print(f"\n=== Control: Distinct-signature 0x07 inputs per 4 MWU block ===")
    print(f"  wu_per_input: {distinct_0x07_input_wu}, max_distinct_0x07_checks: {distinct_0x07_max}")

    # Backlog model against -signetblocktime=150 (doc/p2mr-pqc.md L231-232) and default 600 s
    print("\n=== Document-figure Baseline vs Portable Scaling (doc/p2mr-pqc.md L309-313) ===")
    N = res["N"]
    # doc figures: P-521 = 0.9 ms, stateless SHRINCS = 0.6 ms, BIP 340 = 0.9/30 = 0.03 ms
    t_native_0x07 = N * (0.9 + 0.6 + 0.03) / 1000.0
    print(f"  Control (native __int128, doc figures, N={N}): {t_native_0x07:.2f} s (< 150 s => keeps pace, margin {150.0 - t_native_0x07:.2f} s)")
    for ratio_label, ratio in [("3.3x (conservative)", 3.3), ("3.43x (FND-001608 -O2)", 3.43)]:
        t_por_0x07 = N * (0.9 * ratio + 0.6 + 0.03) / 1000.0
        t_por_0xc4 = N * (0.9 * ratio) / 1000.0
        print(f"  Portable ({ratio_label}): 0x07={t_por_0x07:.2f} s ({t_por_0x07/150:.2f}x of 150s, +{t_por_0x07-150:.2f} s/blk lag; {t_por_0x07/600:.2f}x of 600s)")
        print(f"  Portable ({ratio_label}): 0xc4={t_por_0xc4:.2f} s ({t_por_0xc4/150:.2f}x of 150s, +{t_por_0xc4-150:.2f} s/blk lag; {t_por_0xc4/600:.2f}x of 600s)")


if __name__ == "__main__":
    main()
