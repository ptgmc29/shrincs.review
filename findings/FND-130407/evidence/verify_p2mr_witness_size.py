#!/usr/bin/env python3
"""Clean-room stdlib-only verification of util::witness_size vs exact BIP 141
serialized witness weight on SatoshiPortal/bdk-hashcover branch miniscript
(PIN-EXT-ext-bdk-hashcover-miniscript @ 6db34cb14f8b40e9a9603f52b5036f554a472d39).

Models:
  - src/util.rs:13        varint_len(n)
  - src/util.rs:41-48     ItemSize for Vec<u8> and util::witness_size
  - src/descriptor/mr.rs:292-318  leaf_script_size, leaf_max_satisfaction_size,
                                  leaf_witness_size_parts
  - src/descriptor/mr.rs:1127-1153 Mr::get_satisfaction (.min_by_key(|wit| witness_size(wit)))
  - src/psbt/finalizer.rs:329-363  construct_mr_witness (witness_size(&wit) < witness_size(min))
"""

from __future__ import annotations

SECP256K1_PUBLIC_KEY_SIZE = 32
SHRINCS_PUBLIC_KEY_SIZE = 48
ECC_SIG_DEFAULT = 64
SHRINCS_MIN_SIG = 548
SHRINCS_STATEFUL_MAX_SIG = 4619
SHRINCS_MAX_SIG = 5777


def varint_len(n: int) -> int:
    """Exact model of bitcoin::VarInt(n as u64).size() (src/util.rs:13)."""
    if n < 0xFD:
        return 1
    if n <= 0xFFFF:
        return 3
    if n <= 0xFFFFFFFF:
        return 5
    return 9


def push_int_len(k: int) -> int:
    """Exact byte length of script::Builder::new().push_int(k as i64) for 1 <= k <= 999."""
    if 1 <= k <= 16:
        return 1  # OP_1..OP_16
    if 17 <= k <= 127:
        return 2  # OP_PUSHBYTES_1 <k>
    if 128 <= k <= 999:
        return 3  # OP_PUSHBYTES_2 <lo> <hi>
    raise ValueError(f"unsupported threshold k={k}")


def leaf_script_size(key_lens: list[int], k: int | None) -> int:
    """Exact model of leaf_script_size (src/descriptor/mr.rs:292-300)."""
    keys_bytes = sum((1 if length < 76 else 2) + length + 1 for length in key_lens)
    if k is None:
        return keys_bytes
    return keys_bytes + push_int_len(k) + 1


def leaf_witness_size_parts(depth: int, script_len: int, elems: int, sat_len: int) -> int:
    """Exact model of leaf_witness_size_parts (src/descriptor/mr.rs:309-318).

    Returns witness delta weight (exact BIP 141 witness weight minus varint_len(0)=1).
    """
    cb_len = 1 + 32 * depth
    return (
        (varint_len(elems + 2) - varint_len(0))
        + sat_len
        + varint_len(script_len)
        + script_len
        + varint_len(cb_len)
        + cb_len
    )


def witness_size_buggy(item_lens: list[int]) -> int:
    """Exact model of util::witness_size for &[Vec<u8>] (src/util.rs:41-48)."""
    return sum(item_lens) + varint_len(len(item_lens))


def witness_size_exact(item_lens: list[int]) -> int:
    """Exact BIP 141 serialized witness weight in WU (bitcoin::Witness::size)."""
    return varint_len(len(item_lens)) + sum(varint_len(x) + x for x in item_lens)


def verify_case(
    name: str,
    wit_a: list[int],
    wit_b: list[int],
    mr_parts_a: tuple[int, int, int, int],
    mr_parts_b: tuple[int, int, int, int],
) -> None:
    bug_a = witness_size_buggy(wit_a)
    bug_b = witness_size_buggy(wit_b)
    ex_a = witness_size_exact(wit_a)
    ex_b = witness_size_exact(wit_b)
    delta_a = ex_a - bug_a
    delta_b = ex_b - bug_b

    # Cross-check exact BIP 141 witness weight against mr.rs leaf_witness_size_parts + 1
    assert leaf_witness_size_parts(*mr_parts_a) + 1 == ex_a, f"{name} Leaf A mismatch"
    assert leaf_witness_size_parts(*mr_parts_b) + 1 == ex_b, f"{name} Leaf B mismatch"

    # Strict inequality guarantees order-independent mis-selection in both:
    #   - Mr::get_satisfaction (.min_by_key(|wit| witness_size(wit)))
    #   - construct_mr_witness (witness_size(&wit) < witness_size(min))
    assert bug_a < bug_b, f"{name}: expected buggy A ({bug_a}) < B ({bug_b})"
    assert ex_a > ex_b, f"{name}: expected exact A ({ex_a}) > B ({ex_b})"

    # Verify both visitation orders in construct_mr_witness pick A
    for order in [("A", wit_a, "B", wit_b), ("B", wit_b, "A", wit_a)]:
        min_label, min_wit = order[0], order[1]
        if witness_size_buggy(order[3]) < witness_size_buggy(min_wit):
            min_label, min_wit = order[2], order[3]
        assert min_label == "A", f"{name}: order-dependent pick!"

    excess_wu = ex_a - ex_b
    print(
        f"[CONFIRMED] {name}\n"
        f"  Leaf A: items={len(wit_a):4d}, buggy={bug_a:5d}, exact={ex_a:5d} WU (omitted={delta_a:4d} WU)\n"
        f"  Leaf B: items={len(wit_b):4d}, buggy={bug_b:5d}, exact={ex_b:5d} WU (omitted={delta_b:4d} WU)\n"
        f"  Buggy picks Leaf A (score {bug_a} < {bug_b}); exact smallest is Leaf B ({ex_b} < {ex_a} WU)\n"
        f"  Excess wire weight: +{excess_wu} WU (+{excess_wu / 4:.2f} vB)"
    )


def main() -> None:
    # Case 1: Balanced 2-leaf P2MR (depth 1 vs depth 1)
    #   mr({multi_mr(1, ECC x 169), pk_mr(shrincs(S))})
    #   Leaf A: 1 ECC sig (64 B) + 168 empty slots + 5748 B script + 33 B control block
    #   Leaf B: 1 stateless SHRINCS sig (5777 B) + 50 B script + 33 B control block
    s1_a = leaf_script_size([SECP256K1_PUBLIC_KEY_SIZE] * 169, 1)
    s1_b = leaf_script_size([SHRINCS_PUBLIC_KEY_SIZE], None)
    assert s1_a == 5748 and s1_b == 50
    wit1_a = [ECC_SIG_DEFAULT] + [0] * 168 + [s1_a, 1 + 32 * 1]
    wit1_b = [SHRINCS_MAX_SIG, s1_b, 1 + 32 * 1]
    verify_case(
        "Case 1: Balanced 2-leaf mr({multi_mr(1, ECC x 169), pk_mr(SHRINCS)})",
        wit1_a,
        wit1_b,
        (1, s1_a, 169, (1 + ECC_SIG_DEFAULT) + 168),
        (1, s1_b, 1, 3 + SHRINCS_MAX_SIG),
    )

    # Case 2: Balanced 2-leaf P2MR with ZERO empty dissatisfaction slots (k = n)
    #   mr({multi_mr(59, ECC x 59), pk_mr(shrincs(S))})
    #   Leaf A: 59 ECC sigs (64 B each, 0 empty slots) + 2009 B script + 33 B control block
    #   Leaf B: 1 stateless SHRINCS sig (5777 B) + 50 B script + 33 B control block
    s2_a = leaf_script_size([SECP256K1_PUBLIC_KEY_SIZE] * 59, 59)
    s2_b = leaf_script_size([SHRINCS_PUBLIC_KEY_SIZE], None)
    assert s2_a == 2009 and s2_b == 50
    wit2_a = [ECC_SIG_DEFAULT] * 59 + [s2_a, 1 + 32 * 1]
    wit2_b = [SHRINCS_MAX_SIG, s2_b, 1 + 32 * 1]
    verify_case(
        "Case 2: Zero-empty balanced mr({multi_mr(59, ECC x 59), pk_mr(SHRINCS)})",
        wit2_a,
        wit2_b,
        (1, s2_a, 59, 59 * (1 + ECC_SIG_DEFAULT)),
        (1, s2_b, 1, 3 + SHRINCS_MAX_SIG),
    )

    # Case 3: Small all-ECC P2MR (zero SHRINCS keys, 410 B script)
    #   Leaf A: multi_mr(1, ECC x 12) at depth 1 (cb = 33 B)
    #   Leaf B: pk_mr(ECC) at depth 13 (cb = 417 B <= MR_MAX_DEPTH=128)
    s3_a = leaf_script_size([SECP256K1_PUBLIC_KEY_SIZE] * 12, 1)
    s3_b = leaf_script_size([SECP256K1_PUBLIC_KEY_SIZE], None)
    assert s3_a == 410 and s3_b == 34
    wit3_a = [ECC_SIG_DEFAULT] + [0] * 11 + [s3_a, 1 + 32 * 1]
    wit3_b = [ECC_SIG_DEFAULT, s3_b, 1 + 32 * 13]
    verify_case(
        "Case 3: Small pure-ECC P2MR (multi_mr(1, ECC x 12) d=1 vs pk_mr(ECC) d=13)",
        wit3_a,
        wit3_b,
        (1, s3_a, 12, (1 + ECC_SIG_DEFAULT) + 11),
        (13, s3_b, 1, 1 + ECC_SIG_DEFAULT),
    )

    # Case 4: Balanced 2-leaf upper bound under MR_MAX_KEYS = 999 (depth 1 vs depth 1)
    #   Leaf A: multi_mr(1, ECC x 999) (peak tapscript stack = 999 + 1 = 1000)
    #   Leaf B: multi_mr(9, SHRINCS x 6, ECC x 3) with 5 stateless (5777 B) +
    #           1 max-stateful (4619 B) SHRINCS sigs + 3 ECC sigs (64 B)
    s4_a = leaf_script_size([SECP256K1_PUBLIC_KEY_SIZE] * 999, 1)
    s4_b = leaf_script_size(
        [SHRINCS_PUBLIC_KEY_SIZE] * 6 + [SECP256K1_PUBLIC_KEY_SIZE] * 3, 9
    )
    assert s4_a == 33968 and s4_b == 404
    wit4_a = [ECC_SIG_DEFAULT] + [0] * 998 + [s4_a, 1 + 32 * 1]
    wit4_b = (
        [SHRINCS_MAX_SIG] * 5
        + [SHRINCS_STATEFUL_MAX_SIG]
        + [ECC_SIG_DEFAULT] * 3
        + [s4_b, 1 + 32 * 1]
    )
    verify_case(
        "Case 4: MR_MAX_KEYS=999 balanced mr({multi_mr(1, ECC x 999), multi_mr(9, 6*SHRINCS+3*ECC)})",
        wit4_a,
        wit4_b,
        (1, s4_a, 999, (1 + ECC_SIG_DEFAULT) + 998),
        (
            1,
            s4_b,
            9,
            5 * (3 + SHRINCS_MAX_SIG)
            + (3 + SHRINCS_STATEFUL_MAX_SIG)
            + 3 * (1 + ECC_SIG_DEFAULT),
        ),
    )

    # Control: single-leaf or wide-margin case matching descriptor() test (mr.rs:1475-1481)
    #   pk_mr(ECC) at depth 2 (64 B sig) vs pk_mr(SHRINCS) at depth 1 (548 B sig)
    ctrl_ecc = [ECC_SIG_DEFAULT, 34, 1 + 32 * 2]
    ctrl_shr = [SHRINCS_MIN_SIG, 50, 1 + 32 * 1]
    assert witness_size_buggy(ctrl_ecc) < witness_size_buggy(ctrl_shr)
    assert witness_size_exact(ctrl_ecc) < witness_size_exact(ctrl_shr)
    print(
        f"[CONTROL] src/descriptor/mr.rs:1475-1481 wide-margin case (64B ECC d=2 vs 548B SHRINCS d=1): "
        f"buggy {witness_size_buggy(ctrl_ecc)}<{witness_size_buggy(ctrl_shr)}, "
        f"exact {witness_size_exact(ctrl_ecc)}<{witness_size_exact(ctrl_shr)} (agrees)"
    )


if __name__ == "__main__":
    main()
