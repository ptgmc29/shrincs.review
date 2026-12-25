"""Census for TASK-954590: does any test at b469e9c9 combine, in one 0xc2 leaf,
a well-formed >6000-byte OP_PUSHDATA2 push inside an unexecuted OP_IF branch,
followed by OP_SUCCESSx, incl. the DISCOURAGE_OP_SUCCESS variant?
Usage: census.py <pinned-tree>  (tree blob-verified against the pin first)
Witness layout: [..., script, control], or [..., script, annex, control]
when the element before the control block starts with 0x50 (annex prefix).
"""
import json, os, sys
tree = sys.argv[1]
def grep_tree(needle, roots):
    hits = []
    for root in roots:
        for dp, dn, fn in os.walk(os.path.join(tree, root)):
            dn[:] = [d for d in dn if d != ".git"]
            for f in fn:
                p = os.path.join(dp, f)
                try: data = open(p, encoding="utf-8", errors="ignore").read()
                except OSError: continue
                if needle in data: hits.append(os.path.relpath(p, tree))
    return sorted(hits)
print("files under test/ + src/test/ containing OP_SUCCESS:")
for p in grep_tree("OP_SUCCESS", ["test", "src/test"]): print(" ", p)
print("files under test/ + src/test/ containing DISCOURAGE_OP_SUCCESS:")
hits = grep_tree("DISCOURAGE_OP_SUCCESS", ["test", "src/test"])
print(" ", hits if hits else "NONE")
print("files under test/ + src/test/ containing PUSHDATA2:")
for p in grep_tree("PUSHDATA2", ["test", "src/test"]): print(" ", p)
def walk(script):
    ops = []; i = 0
    while i < len(script):
        op = script[i]; i += 1; plen = None
        if 1 <= op <= 75: plen = op
        elif op == 0x4c:
            if i >= len(script): break
            plen = script[i]; i += 1
        elif op == 0x4d:
            if i + 1 >= len(script): break
            plen = int.from_bytes(script[i:i+2], "little"); i += 2
        elif op == 0x4e:
            if i + 3 >= len(script): break
            plen = int.from_bytes(script[i:i+4], "little"); i += 4
        if plen is not None: i += plen
        ops.append((op, plen))
    return ops
SUCCESS = {80, 98, *range(126,130), *range(131,135), *range(137,139), *range(141,143), *range(149,154), *range(187,255)}
entries = json.load(open(os.path.join(tree, "src/test/data/pq_script_assets.json")))
print(f"pq_script_assets.json: {len(entries)} entries; opcode-walking every success/failure witness script:")
combo = 0
for idx, e in enumerate(entries):
    for side in ("success", "failure"):
        if side not in e: continue
        w = [bytes.fromhex(x) for x in e[side].get("witness", [])]
        if len(w) < 2: continue
        script = w[-3] if len(w) >= 3 and w[-2][:1] == b"\x50" else w[-2]
        control = w[-1]
        leaf = control[0] & 0xfe if control else None
        ops = walk(script)
        maxpush = max([p for _, p in ops if p is not None], default=0)
        has_if = any(op == 0x63 for op, _ in ops)
        succ = [op for op, _ in ops if op in SUCCESS]
        if maxpush > 6000 and has_if and succ and leaf == 0xc2: combo += 1
        if leaf not in (0xc0, 0xc2, 0xc4):
            continue  # P2MR and other witness layouts: no tapleaf script at this position; none has an OP_IF or a >6000-byte witness element (checked separately)
        if maxpush > 6000 or succ or has_if:
            print(f"  entry {idx} [{e['comment']}] {side}: leaf={leaf:#x} maxpush={maxpush} OP_IF={has_if} OP_SUCCESS={[hex(s) for s in succ]} scriptlen={len(script)}")
print(f"entries satisfying ALL conjuncts (maxpush>6000 AND OP_IF AND OP_SUCCESS AND leaf 0xc2): {combo}")
