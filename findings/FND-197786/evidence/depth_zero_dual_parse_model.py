"""Own model of the BIP 360 Script Validation steps for a P2MR input (script, control block, program).

Usage: python3 -I depth_zero_dual_parse_model.py p2mr_spending.json
(p2mr_spending.json is the pinned vector file, blob 77330a1c33e163eb81d6321660c29fd069db3720; read only.)

strict : BIP 360 reading. Control block = control byte + 32*m bytes; the whole tail is the Merkle path.
dual   : the strict check, and, only if the block is exactly 33 bytes and strict fails, a second try that
         reads the 32 bytes after the control byte as a Taproot internal key (depth-zero shape), so the
         root is the tapleaf hash itself.
Only the Merkle-root step is modelled; signatures are not checked, so rows that fail for another reason
(bad signature, hash type) are labelled by the root result only.
"""
import hashlib
import json
import sys


def tagged(tag, m):
    t = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(t + t + m).digest()


def compact(n):
    return bytes([n]) if n < 253 else b"\xfd" + n.to_bytes(2, "little")


def read_compact(b, p):
    n = b[p]
    p += 1
    if n == 253:
        n = int.from_bytes(b[p:p + 2], "little")
        p += 2
    return n, p


def witness_of_input0(raw):
    b = bytes.fromhex(raw)
    p = 4
    assert b[p:p + 2] == b"\x00\x01"
    p += 2
    n, p = read_compact(b, p)
    for _ in range(n):
        p += 36
        length, p = read_compact(b, p)
        p += length + 4
    m, p = read_compact(b, p)
    for _ in range(m):
        p += 8
        length, p = read_compact(b, p)
        p += length
    count, p = read_compact(b, p)
    stack = []
    for _ in range(count):
        length, p = read_compact(b, p)
        stack.append(b[p:p + length])
        p += length
    return stack


def root_from_path(leaf, path):
    k = leaf
    for i in range(0, len(path), 32):
        s = path[i:i + 32]
        k = tagged("TapBranch", min(k, s) + max(k, s))
    return k


def check(spk_hex, stack, dual):
    if len(stack) < 2:
        return "too-few-elements"
    control, script = stack[-1], stack[-2]
    if len(control) < 1 or (len(control) - 1) % 32:
        return "bad-control-size"
    if control[0] & 1 == 0:
        return "control-bit"
    leaf = tagged("TapLeaf", bytes([control[0] & 0xFE]) + compact(len(script)) + script)
    program = bytes.fromhex(spk_hex)[2:]
    if root_from_path(leaf, control[1:]) == program:
        return "root-matches"
    if dual and len(control) == 33 and leaf == program:
        return "root-matches-via-33-byte-fallback"
    return "root-mismatch"


def main(path):
    d = json.load(open(path, encoding="utf-8"))
    print("invalidSpending: id, witness element sizes, strict, dual")
    for i, c in enumerate(d["invalidSpending"]):
        try:
            st = witness_of_input0(c["given"]["rawTx"])
            spk = c["given"]["utxoSpent"]["scriptPubKey"]
        except Exception:
            print(i, c["id"], "not parsed by this model")
            continue
        print(i, c["id"], [len(x) for x in st], check(spk, st, False), check(spk, st, True))
    sizes = {}
    for c in d["scriptPathSpending"]:
        for item in c["inputSpending"]:
            n = len(item["intermediary"]["controlBlock"]) // 2
            sizes[n] = sizes.get(n, 0) + 1
    print("scriptPathSpending control block sizes (bytes: inputs):", sorted(sizes.items()))


if __name__ == "__main__":
    main(sys.argv[1])
