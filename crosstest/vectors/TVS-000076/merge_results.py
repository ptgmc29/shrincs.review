#!/usr/bin/env python3
"""Merge the three verdict files into the final shrincs-vector/1 file and the results table (stdlib only).

  python3 -I merge_results.py <out-dir> [--tvs-id TVS-nnnnnn]

Reads <out-dir>/vectors.base.jsonl, py.tsv (impl/shrincs.py), node.tsv (shrincs.cpp), wallet.tsv
(bdk_shrincs). Writes <out-dir>/vectors.jsonl (rows + `observed`, ids re-prefixed with --tvs-id) and
<out-dir>/results.tsv, and prints the table and a JSON summary. `expected` is never changed: a verdict that
differs from it is a DIVERGENCE (exit 3), to be filed as a finding with the row attached.
"""
import json
import os
import sys

PLACEHOLDER = "TVS-PENDING"


def read_tsv(path, width):
    got = {}
    if not os.path.exists(path):
        return got
    with open(path, encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\r\n").split("\t")
            if p and p[0]:
                got[p[0]] = (p[1:] + ["?"] * width)[:width]
    return got


def as_bool(v):
    return True if v == "1" else False if v == "0" else (v or "missing")


def main(argv):
    out = argv[1]
    tvs = argv[argv.index("--tvs-id") + 1] if "--tvs-id" in argv else PLACEHOLDER
    py = read_tsv(os.path.join(out, "py.tsv"), 1)
    node = read_tsv(os.path.join(out, "node.tsv"), 1)
    wal = read_tsv(os.path.join(out, "wallet.tsv"), 3)
    rows, table, div = [], [], []
    with open(os.path.join(out, "vectors.base.jsonl"), encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
    for k, r in enumerate(rows):
        rid = r["id"]
        exp = r["expected"]
        p = as_bool(py.get(rid, ["missing"])[0])
        n = as_bool(node.get(rid, ["missing"])[0])
        w = wal.get(rid, ["missing", "missing", "missing"])
        wv, ws, wp = as_bool(w[0]), w[1], w[2]
        obs = {"bip_py": {"valid": p}, "wallet_rust": {"valid": wv}, "node_cpp": {"valid": n}}
        bad = [name for name, v in (("bip_py", p), ("node_cpp", n), ("wallet_rust", wv)) if v is not exp["valid"]]
        if r["op"] == "shrincs_sign_verify":
            obs["wallet_rust"]["sig_match"] = as_bool(ws)
            obs["wallet_rust"]["pk_match"] = as_bool(wp)
            if ws != "1":
                bad.append("sig_match")
            if wp != "1":
                bad.append("pk_match")
        status = "ok" if not bad else "DIVERGENCE:" + ",".join(bad)
        new_id = rid.replace(PLACEHOLDER, tvs, 1)
        if bad:
            div.append(new_id)
        r2 = dict(r)
        r2["id"] = new_id
        if "base_id" in r2.get("fors", {}):
            r2["fors"] = dict(r2["fors"], base_id=r2["fors"]["base_id"].replace(PLACEHOLDER, tvs, 1))
        r2["observed"] = obs
        rows[k] = r2
        fmt = lambda v: "1" if v is True else "0" if v is False else str(v)
        table.append([new_id, r["class"], fmt(exp["valid"]), fmt(p), fmt(n), fmt(wv),
                      ws if r["op"] == "shrincs_sign_verify" else "-",
                      wp if r["op"] == "shrincs_sign_verify" else "-", status])
    with open(os.path.join(out, "vectors.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, separators=(", ", ": ")) + "\n")
    head = ["id", "class", "expected", "bip_py", "node_cpp", "wallet_rust", "sig_match", "pk_match", "status"]
    with open(os.path.join(out, "results.tsv"), "w", encoding="utf-8", newline="\n") as f:
        for t in [head] + table:
            f.write("\t".join(t) + "\n")
    for t in [head] + table:
        print("\t".join(t))
    classes = {}
    for r in rows:
        c = classes.setdefault(r["class"], {"rows": 0, "valid": 0})
        c["rows"] += 1
        c["valid"] += r["expected"]["valid"] is True
    print(json.dumps({"tvs_id": tvs, "rows": len(rows), "classes": classes, "divergences": len(div),
                      "divergent_ids": div}, sort_keys=True))
    return 3 if div else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
