#!/usr/bin/env python3
"""Arithmetic model for ASK-012682 (TASK-935346), static source reading only.

Models src/wallet/feebumper.cpp EstimateFeeRate and src/wallet/spend.cpp
MaxInputWeight / CalculateMaximumSignedTxSize at commit
d8b78453361927175ce9c3c4465bd9294659f26a.

Tx shape: one wallet-owned P2TR input spent through a 2000-byte Tapscript leaf
(33-byte control block, no stack arguments), two 22-byte P2WPKH outputs.
"""
from math import ceil

LEAF_BYTES = 2000
CTRL_BYTES = 33
OUT_BYTES = 31  # 8 value + 1 script length + 22 P2WPKH scriptPubKey
N_OUTPUTS = 2
WALLET_INCREMENTAL_RELAY_FEE_PER_K = 5000  # src/wallet/wallet.h:124
NODE_INCREMENTAL_RELAY_FEE_PER_K = 1000    # default -incrementalrelayfee


def old_signed_weight():
    base = 4 * (4 + 4 + 1 + 1 + N_OUTPUTS * OUT_BYTES + 41)  # hdr, counts, outputs, vin base
    segwit_marker = 2
    witness = 1 + (3 + LEAF_BYTES) + (1 + CTRL_BYTES)  # stack count + leaf + control
    return base + segwit_marker + witness


def estimated_weight_from_code():
    # MaxInputWeight: (32+4+4+1)*4 + GetSizeOfCompactSize(1) + sat_weight(66)
    input_weight = (32 + 4 + 4 + 1) * 4 + 1 + 66
    base = 4 * (4 + 4 + 1 + 1 + N_OUTPUTS * OUT_BYTES)
    return base + 2 + input_weight


def vsize(weight):
    return (weight + 3) // 4


def feeperk(fee, vbytes):
    # CFeeRate::GetFeePerK() uses EvaluateFeeDown(1000)
    return (fee * 1000) // vbytes


def get_fee(fee_per_k, vbytes):
    # CFeeRate::GetFee() rounds up
    return (fee_per_k * vbytes + 999) // 1000


def main():
    old_w = old_signed_weight()
    est_w = estimated_weight_from_code()
    old_v = vsize(old_w)
    est_v = vsize(est_w)
    print(f"old_signed_weight={old_w} old_vsize={old_v}")
    print(f"estimated_weight={est_w} estimated_vsize={est_v}")
    for old_feerate in (1, 2, 5, 10):
        old_fee = ceil(old_feerate * old_v)
        estimate_per_k = feeperk(old_fee, old_v)
        replacement_per_k = (estimate_per_k + 1 +
                             max(NODE_INCREMENTAL_RELAY_FEE_PER_K, WALLET_INCREMENTAL_RELAY_FEE_PER_K))
        new_fee = get_fee(replacement_per_k, est_v)
        min_increment = get_fee(NODE_INCREMENTAL_RELAY_FEE_PER_K, est_v)
        print(f"old_feerate={old_feerate} sat/vB old_fee={old_fee} "
              f"estimate_fee_per_k={estimate_per_k} replacement_fee_per_k={replacement_per_k} "
              f"new_fee={new_fee} below_old_fee={new_fee < old_fee} "
              f"below_old_plus_increment={new_fee < old_fee + min_increment}")


if __name__ == "__main__":
    main()
