import json
import struct
import sys

def read_varint(buf, off):
    v = buf[off]
    off += 1
    if v < 0xfd:
        return v, off
    if v == 0xfd:
        return struct.unpack_from("<H", buf, off)[0], off + 2
    if v == 0xfe:
        return struct.unpack_from("<I", buf, off)[0], off + 4
    return struct.unpack_from("<Q", buf, off)[0], off + 8

def parse_txout_spk(txout_hex):
    buf = bytes.fromhex(txout_hex)
    slen, off = read_varint(buf, 8)
    return buf[off:off + slen]

def is_op_success(op):
    return (
        op == 80 or op == 98
        or (126 <= op <= 129)
        or (131 <= op <= 134)
        or (137 <= op <= 138)
        or (141 <= op <= 142)
        or (149 <= op <= 153)
        or (187 <= op <= 254)
    )

def scan_op_success(script_bytes):
    i, n = 0, len(script_bytes)
    found = []
    while i < n:
        op = script_bytes[i]
        i += 1
        if 1 <= op <= 75:
            if i + op > n:
                return found, True
            i += op
        elif op == 76:
            if i + 1 > n:
                return found, True
            sz = script_bytes[i]
            i += 1
            if i + sz > n:
                return found, True
            i += sz
        elif op == 77:
            if i + 2 > n:
                return found, True
            sz = struct.unpack_from("<H", script_bytes, i)[0]
            i += 2
            if i + sz > n:
                return found, True
            i += sz
        elif op == 78:
            if i + 4 > n:
                return found, True
            sz = struct.unpack_from("<I", script_bytes, i)[0]
            i += 4
            if i + sz > n:
                return found, True
            i += sz
        else:
            if is_op_success(op):
                found.append(op)
    return found, False

def audit_file(label, path):
    rows = json.load(open(path, "r", encoding="utf-8"))
    annex_rows = []
    opsucc_rows = []
    combined_c2 = []
    combined_any = []
    p2mr_opsucc = []
    for idx, row in enumerate(rows):
        spk = parse_txout_spk(row["prevouts"][row["index"]])
        wver = (spk[0] - 0x50) if (len(spk) == 34 and spk[0] in (0x51, 0x52) and spk[1] == 0x20) else None
        outcome = "success" if "success" in row else "failure"
        wit = [bytes.fromhex(x) for x in row[outcome]["witness"]]
        has_annex = False
        annex_len = 0
        rem = list(wit)
        if wver == 1 and len(rem) >= 2 and len(rem[-1]) > 0 and rem[-1][0] == 0x50:
            has_annex = True
            annex_len = len(rem[-1])
            rem = rem[:-1]
        elif wver == 2 and len(rem) >= 3 and len(rem[-1]) > 0 and rem[-1][0] == 0x50:
            has_annex = True
            annex_len = len(rem[-1])
            rem = rem[:-1]

        # P2MR two-element witness ending in 0x50 fails before leaf decoding (interpreter.cpp L2229).
        p2mr_two_elem_50 = (wver == 2 and len(wit) == 2 and len(wit[-1]) > 0 and wit[-1][0] == 0x50)
        leaf_ver = None
        ops = []
        trunc = False
        if not p2mr_two_elem_50 and len(rem) >= 2:
            ctrl = rem[-1]
            scr = rem[-2]
            if len(ctrl) >= 1:
                leaf_ver = ctrl[0] & 0xfe
            ops, trunc = scan_op_success(scr)

        rec = {
            "idx": idx,
            "outcome": outcome,
            "wver": wver,
            "leaf": f"0x{leaf_ver:02x}" if leaf_ver is not None else None,
            "annex": has_annex,
            "annex_len": annex_len,
            "op_success": ops,
            "comment": row.get("comment", ""),
        }
        if has_annex:
            annex_rows.append(rec)
        if ops:
            opsucc_rows.append(rec)
            if wver == 2:
                p2mr_opsucc.append(rec)
        if has_annex and ops:
            combined_any.append(rec)
            if leaf_ver == 0xc2:
                combined_c2.append(rec)

    print(f"=== {label} ===")
    print(f"total_rows={len(rows)}")
    print(f"recognized_annex_rows={len(annex_rows)}")
    for r in annex_rows:
        print(f"  annex idx={r['idx']} wver={r['wver']} leaf={r['leaf']} len={r['annex_len']} outcome={r['outcome']} comment={r['comment']}")
    print(f"op_success_rows={len(opsucc_rows)}")
    for r in opsucc_rows:
        print(f"  op_success idx={r['idx']} wver={r['wver']} leaf={r['leaf']} ops={r['op_success']} annex={r['annex']} outcome={r['outcome']} comment={r['comment']}")
    print(f"p2mr_op_success_rows={len(p2mr_opsucc)}")
    print(f"combined_any_leaf={len(combined_any)}")
    print(f"combined_leaf_0xc2={len(combined_c2)}")

if __name__ == "__main__":
    audit_file("bip-tapscript-c2/test-vectors.json", sys.argv[1])
    audit_file("src/test/data/pq_script_assets.json", sys.argv[2])
