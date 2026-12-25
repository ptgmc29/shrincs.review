"""Static read-only census of OP_SUCCESSx and P2MR coverage across pinned bitcoin-hashstone corpora."""
import hashlib
import json
import sys
from pathlib import Path

def is_op_success(op: int) -> bool:
    return (
        op == 80 or op == 98
        or (126 <= op <= 129)
        or (131 <= op <= 134)
        or (137 <= op <= 138)
        or (141 <= op <= 142)
        or (149 <= op <= 153)
        or (187 <= op <= 254)
    )

def decode_script_op_success(raw: bytes):
    i, n = 0, len(raw)
    found = []
    truncated = False
    while i < n:
        op = raw[i]
        i += 1
        if 1 <= op <= 75:
            if i + op > n:
                truncated = True
                break
            i += op
        elif op == 76:
            if i + 1 > n or i + 1 + raw[i] > n:
                truncated = True
                break
            i += 1 + raw[i]
        elif op == 77:
            if i + 2 > n:
                truncated = True
                break
            sz = int.from_bytes(raw[i:i+2], "little")
            if i + 2 + sz > n:
                truncated = True
                break
            i += 2 + sz
        elif op == 78:
            if i + 4 > n:
                truncated = True
                break
            sz = int.from_bytes(raw[i:i+4], "little")
            if i + 4 + sz > n:
                truncated = True
                break
            i += 4 + sz
        elif is_op_success(op):
            found.append(op)
    return found, truncated

def read_varint(buf: bytes, off: int):
    v = buf[off]
    if v < 0xfd:
        return v, off + 1
    if v == 0xfd:
        return int.from_bytes(buf[off+1:off+3], "little"), off + 3
    if v == 0xfe:
        return int.from_bytes(buf[off+1:off+5], "little"), off + 5
    return int.from_bytes(buf[off+1:off+9], "little"), off + 9

def parse_tx_witnesses(raw: bytes):
    off = 4  # version
    if raw[off] == 0x00 and raw[off+1] == 0x01:
        has_wit = True
        off += 2
    else:
        has_wit = False
    n_in, off = read_varint(raw, off)
    for _ in range(n_in):
        off += 36  # prevout
        slen, off = read_varint(raw, off)
        off += slen + 4  # scriptSig + sequence
    n_out, off = read_varint(raw, off)
    for _ in range(n_out):
        off += 8  # value
        slen, off = read_varint(raw, off)
        off += slen
    wits = []
    if has_wit:
        for _ in range(n_in):
            n_items, off = read_varint(raw, off)
            items = []
            for _ in range(n_items):
                ilen, off = read_varint(raw, off)
                items.append(raw[off:off+ilen])
                off += ilen
            wits.append(items)
    return wits

def extract_script_path(wit: list[bytes], witver: int | None):
    """Mirror VerifyWitnessProgram (interpreter.cpp:2193-2240) to extract (ctrl, script, stack)."""
    w = list(wit)
    if len(w) < 2:
        return b"", b"", w
    if w[-1] and w[-1][0] == 0x50:
        if witver == 2 and len(w) == 2:
            # BIP 360: 2-element witness ending in annex fails before popping control/script.
            return b"", b"", w
        w = w[:-1]
    if len(w) < 2:
        return b"", b"", w
    return w[-1], w[-2], w[:-2]

def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def witness_version_from_txout(hex_txout: str):
    b = bytes.fromhex(hex_txout)
    spk_len, off = read_varint(b, 8)
    spk = b[off:off + spk_len]
    if len(spk) >= 2 and 0x51 <= spk[0] <= 0x60:
        return spk[0] - 0x50
    if len(spk) >= 2 and spk[0] == 0x00:
        return 0
    return None

def analyze_corpus(path: Path, label: str):
    raw = path.read_bytes()
    rows = json.loads(raw.decode("utf-8"))
    print(f"=== {label} ===")
    print(f"git_blob_sha1: {git_blob_sha1(raw)}")
    print(f"total_rows: {len(rows)}")
    p2mr_rows = []
    op_success_rows = []
    p2mr_op_success_rows = []
    p2mr_leaf_counts = {}
    for idx, r in enumerate(rows):
        comment = r.get("comment", "")
        witver = witness_version_from_txout(r["prevouts"][r["index"]])
        outcome = "success" if "success" in r else "failure"
        spend = r.get("success") or r.get("failure") or {}
        wit_bytes = [bytes.fromhex(x) for x in spend.get("witness", [])]
        ctrl, scr, stack = extract_script_path(wit_bytes, witver)
        leaf_ver = hex(ctrl[0] & 0xfe) if len(ctrl) >= 1 else "none"
        stack_lens = [len(x) for x in stack]
        ops, trunc = decode_script_op_success(scr) if scr else ([], False)
        if witver == 2:
            p2mr_rows.append(idx)
            p2mr_leaf_counts[leaf_ver] = p2mr_leaf_counts.get(leaf_ver, 0) + 1
        if ops:
            rec = (idx, witver, leaf_ver, outcome, ops, stack_lens, comment)
            op_success_rows.append(rec)
            if witver == 2:
                p2mr_op_success_rows.append(rec)
    print(f"p2mr_rows (witver=2): {len(p2mr_rows)} (leaf_versions={dict(sorted(p2mr_leaf_counts.items()))})")
    print(f"all_op_success_rows: {len(op_success_rows)}")
    for rec in op_success_rows:
        print(f"  index={rec[0]} witver={rec[1]} leaf={rec[2]} outcome={rec[3]} op_success={rec[4]} stack_lens={rec[5]} comment={rec[6]!r}")
    print(f"p2mr_op_success_rows: {len(p2mr_op_success_rows)}")
    print()

def analyze_p2mr_spending(path: Path):
    raw = path.read_bytes()
    doc = json.loads(raw.decode("utf-8"))
    scripts_checked = 0
    op_succ_hits = 0
    def walk(obj):
        nonlocal scripts_checked, op_succ_hits
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k == "script" and isinstance(v, str):
                    scripts_checked += 1
                    ops, _ = decode_script_op_success(bytes.fromhex(v))
                    if ops:
                        op_succ_hits += 1
                walk(v)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)
    walk(doc["scriptPathSpending"])
    inv_checked = 0
    inv_op_succ = 0
    for item in doc["invalidSpending"]:
        wits = parse_tx_witnesses(bytes.fromhex(item["given"]["rawTx"]))
        for w in wits:
            ctrl, scr, _ = extract_script_path(w, 2)
            if scr:
                inv_checked += 1
                ops, _ = decode_script_op_success(scr)
                if ops:
                    inv_op_succ += 1
    print("=== bip-0360/ref-impl/common/tests/data/p2mr_spending.json ===")
    print(f"git_blob_sha1: {git_blob_sha1(raw)}")
    print(f"scriptPathSpending: {len(doc['scriptPathSpending'])} (leaf_scripts={scripts_checked}, op_success_hits={op_succ_hits})")
    print(f"invalidSpending: {len(doc['invalidSpending'])} (witness_scripts={inv_checked}, op_success_hits={inv_op_succ})")
    print()

if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/scratch/tmp/src")
    analyze_corpus(root / "bips/bip-tapscript-c2/test-vectors.json", "bip-tapscript-c2/test-vectors.json")
    analyze_corpus(root / "btc-rest/src/test/data/pq_script_assets.json", "src/test/data/pq_script_assets.json")
    analyze_p2mr_spending(root / "bips/bip-0360/ref-impl/common/tests/data/p2mr_spending.json")
