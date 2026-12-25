"""Read-only differential model for MaySpendP2MREccLeaf leaf-version check (L55).

Compares the pinned predicate in shrincsnet/bitcoin-dev@d8b78453 (src/script/p2mr.cpp:45-58):
    (control[0] & 0xfe) == 0xc4
against the mutant:
    (control[0] & 0xfe) != 0xc2

Optional CLI argument: path to pinned src/test/data/p2mr_script_vectors.json
(blob 4e357b50574dc2e5c053ace195c1c0aa7d616b5c) to census all 152 rows.
"""

import json
import sys


ANNEX_TAG = 0x50
TAPROOT_CONTROL_NODE_SIZE = 32
P2MR_CONTROL_BASE_SIZE = 1
TAPROOT_LEAF_MASK = 0xFE
P2MR_LEAF_PQC = 0xC2
P2MR_LEAF_ECC = 0xC4


def may_spend_pinned(witness_stacks):
    for stack in witness_stacks:
        s = list(stack)
        if len(s) >= 3 and len(s[-1]) > 0 and s[-1][0] == ANNEX_TAG:
            s = s[:-1]
        if len(s) < 2:
            continue
        control = s[-1]
        if len(control) % TAPROOT_CONTROL_NODE_SIZE != P2MR_CONTROL_BASE_SIZE:
            continue
        if (control[0] & TAPROOT_LEAF_MASK) == P2MR_LEAF_ECC:
            return True
    return False


def may_spend_not_pqc_mutant(witness_stacks):
    for stack in witness_stacks:
        s = list(stack)
        if len(s) >= 3 and len(s[-1]) > 0 and s[-1][0] == ANNEX_TAG:
            s = s[:-1]
        if len(s) < 2:
            continue
        control = s[-1]
        if len(control) % TAPROOT_CONTROL_NODE_SIZE != P2MR_CONTROL_BASE_SIZE:
            continue
        if (control[0] & TAPROOT_LEAF_MASK) != P2MR_LEAF_PQC:
            return True
    return False


def parse_tx_witnesses(tx_hex):
    b = bytes.fromhex(tx_hex)
    pos = 4
    has_wit = b[pos] == 0x00 and b[pos + 1] == 0x01
    if has_wit:
        pos += 2

    def read_varint():
        nonlocal pos
        v = b[pos]
        pos += 1
        if v < 0xFD:
            return v
        if v == 0xFD:
            r = int.from_bytes(b[pos : pos + 2], "little")
            pos += 2
            return r
        if v == 0xFE:
            r = int.from_bytes(b[pos : pos + 4], "little")
            pos += 4
            return r
        r = int.from_bytes(b[pos : pos + 8], "little")
        pos += 8
        return r

    n_in = read_varint()
    for _ in range(n_in):
        pos += 36
        sl = read_varint()
        pos += sl + 4
    n_out = read_varint()
    for _ in range(n_out):
        pos += 8
        sl = read_varint()
        pos += sl
    wits = []
    if has_wit:
        for _ in range(n_in):
            n_items = read_varint()
            stack = []
            for _ in range(n_items):
                item_len = read_varint()
                stack.append(b[pos : pos + item_len])
                pos += item_len
            wits.append(stack)
    else:
        wits = [[] for _ in range(n_in)]
    assert pos + 4 == len(b)
    return wits


def main():
    unit_cases = [
        ("p2mr_tests.cpp:294 empty", [[]], False),
        ("p2mr_tests.cpp:295 {{}, {0xc5}}", [[b"", b"\xc5"]], True),
        ("p2mr_tests.cpp:297 {{}, 65x0xc4}", [[b"", b"\xc4" * 65]], True),
        ("p2mr_tests.cpp:300 {{}, 65x0xc4, {0x50}}", [[b"", b"\xc4" * 65, b"\x50"]], True),
        ("p2mr_tests.cpp:303 {{}, {0xc3}}", [[b"", b"\xc3"]], False),
        ("p2mr_tests.cpp:305 {{}, 64x0xc4}", [[b"", b"\xc4" * 64]], False),
        ("p2mr_tests.cpp:307 {{0xc5}}", [[b"\xc5"]], False),
    ]
    for label, wits, expected in unit_cases:
        p, m = may_spend_pinned(wits), may_spend_not_pqc_mutant(wits)
        assert p == expected and m == expected, (label, p, m, expected)
    print(f"may_spend_ecc_leaf: {len(unit_cases)}/7 assertions identical (pinned == mutant == expected)")

    tripwire_mempool_cases = [
        ("feature_p2mr.py:584 in_mempool (ecc_p521, 193B 0xc5)", [[b"\x01" * 132, b"\x00" * 68, b"\xc5" + b"\x00" * 192]], True),
        ("feature_p2mr.py:586 in_mempool_pqc (pqc_shrincs, 161B 0xc3)", [[b"\x01" * 600, b"\x00" * 51, b"\xc3" + b"\x00" * 160]], False),
    ]
    for label, wits, expected in tripwire_mempool_cases:
        p, m = may_spend_pinned(wits), may_spend_not_pqc_mutant(wits)
        assert p == expected and m == expected, (label, p, m, expected)
    print(f"feature_p2mr.py test_tripwire: {len(tripwire_mempool_cases)}/2 mempool entries identical")

    if len(sys.argv) > 1:
        vecs = json.load(open(sys.argv[1]))
        ecc_rows = 0
        non_ecc_divergent = []
        for idx, row in enumerate(vecs):
            wits = parse_tx_witnesses(row["tx"])
            p, m = may_spend_pinned(wits), may_spend_not_pqc_mutant(wits)
            if row["ecc"]:
                assert p is True and m is True, (idx, row["comment"], p, m)
                ecc_rows += 1
            elif p != m:
                non_ecc_divergent.append((idx, row["comment"], hex(wits[0][-1][0]), len(wits[0][-1]), p, m))
        print(f"p2mr_script_vectors.json: {ecc_rows}/49 ecc=true rows identical; {len(non_ecc_divergent)} untested ecc=false rows diverge:")
        for item in non_ecc_divergent:
            print(" ", item)

    divergent_standard_cases = [
        ("Standard P2WPKH (0x02 compressed pubkey, 33B)", [[b"\x30" * 71, b"\x02" + b"\x11" * 32]]),
        ("Standard P2WPKH (0x03 compressed pubkey, 33B)", [[b"\x30" * 71, b"\x03" + b"\x11" * 32]]),
        ("Standard Taproot BIP 342 script-path (0xc0, 33B)", [[b"\xaa" * 64, b"\x51", b"\xc0" + b"\x22" * 32]]),
        ("Standard Taproot BIP 342 script-path (0xc1, 65B)", [[b"\xaa" * 64, b"\x51", b"\xc1" + b"\x22" * 64]]),
        ("Standard >=2-item P2WSH (33B script starting 0x20)", [[b"\x51", b"\x20" + b"\x33" * 32]]),
        ("Standard >=2-item P2WSH (65B script starting 0x52)", [[b"", b"\x30" * 71, b"\x52" + b"\x44" * 64]]),
        ("Unknown P2MR leaf 0xc0 (control 0xc1, 33B)", [[b"", b"\x51", b"\xc1" + b"\x00" * 32]]),
        ("Unknown P2MR leaf 0xc6 (control 0xc7, 33B)", [[b"", b"\x51", b"\xc7" + b"\x00" * 32]]),
    ]
    print("Divergent witnesses (pinned=False, mutant=True):")
    for label, wits in divergent_standard_cases:
        p, m = may_spend_pinned(wits), may_spend_not_pqc_mutant(wits)
        assert p is False and m is True, (label, p, m)
        print(f"  {label}: pinned={p}, mutant={m}")


if __name__ == "__main__":
    main()
