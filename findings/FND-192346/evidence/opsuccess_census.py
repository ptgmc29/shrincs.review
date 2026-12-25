#!/usr/bin/env python3
"""Census of OP_SUCCESSx opcodes in script-path spends of script_assets-style JSON files.

Usage: python3 -I opsuccess_census.py test-vectors.json [pq_script_assets.json ...]
For every entry, the witness of its one side (success or failure) is read; an annex
(last element starting 0x50, with at least two elements) is dropped; the last element is
taken as the control block when its length is 1 mod 32; the leaf version is
control[0] & 0xfe and the leaf script is the element before it. The script is decoded
opcode by opcode (pushes skipped, a truncated push ends decoding) and every opcode in the
bip-tapscript-c2 step 2.1 set is recorded with its leaf version and 0-indexed entry.
"""
import json, sys, collections

SUCCESS = ({80, 98} | set(range(126, 130)) | set(range(131, 135)) | {137, 138, 141, 142}
           | set(range(149, 154)) | set(range(187, 255)))
assert len(SUCCESS) == 87 and len([v for v in SUCCESS if v < 187]) == 19

def success_ops(s):
    i, out = 0, []
    while i < len(s):
        o = s[i]; i += 1
        if 1 <= o <= 75: n = o
        elif o == 76: n = s[i] if i < len(s) else len(s); i += 1
        elif o == 77: n = int.from_bytes(s[i:i + 2], "little"); i += 2
        elif o == 78: n = int.from_bytes(s[i:i + 4], "little"); i += 4
        else: n = 0
        if o in SUCCESS: out.append(o)
        i += n
    return out

for path in sys.argv[1:]:
    entries = json.load(open(path))
    versions, hits, skipped = collections.Counter(), collections.defaultdict(list), 0
    for k, e in enumerate(entries):
        side = "success" if "success" in e else "failure"
        w = [bytes.fromhex(x) for x in e[side]["witness"]]
        if len(w) >= 2 and w[-1][:1] == b"\x50": w = w[:-1]
        if len(w) < 2 or len(w[-1]) % 32 != 1: skipped += 1; continue
        v = w[-1][0] & 0xfe; versions[hex(v)] += 1
        for o in success_ops(w[-2]): hits[(hex(v), o)].append((k, side, e["comment"][:45]))
    print(f"{path}: {len(entries)} entries, script-path by leaf version {dict(versions)}, other {skipped}")
    for key in sorted(hits): print("  leaf", key[0], "OP_SUCCESS%d" % key[1], hits[key])
    seen = {o for (v, o) in hits if v == "0xc2"}
    print("  0xc2 values exercised:", sorted(seen), "; untested of 87:", len(SUCCESS - seen),
          "; untested below 187:", sorted(v for v in SUCCESS - seen if v < 187))
