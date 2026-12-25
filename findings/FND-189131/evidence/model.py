"""Clean-room model of p2mr.py tree helpers at blob c07132c9 (own code, stdlib only).

Implements the same control flow as pw_frame/walk functions in the pinned blob to
observe: collect_leaf_hashes accepts non-binary branches and depth > 128, while
compute_merkle_root rejects them.
"""
import hashlib

MAX_NODES = 128


def sha256(b):
    return hashlib.sha256(b).digest()


def tagged(tag, data):
    th = sha256(tag.encode())
    return sha256(th + th + data)


def leaf_hash(script, ver):
    if not script:
        raise ValueError("script required")
    return tagged("TapLeaf", bytes([ver & 0xFE]) + bytes([len(script)]) + script)


def branch_hash(a, b):
    return tagged("TapBranch", b"".join(sorted((a, b))))


def root(tree, depth=0):
    if isinstance(tree, dict):
        return leaf_hash(bytes.fromhex(tree["script"]), tree["leafVersion"])
    if isinstance(tree, list):
        if depth >= MAX_NODES:
            raise ValueError("too deep")
        if len(tree) != 2:
            raise ValueError("not binary: %d children" % len(tree))
        return branch_hash(root(tree[0], depth + 1), root(tree[1], depth + 1))
    raise ValueError("bad node")


def collect(tree):
    if isinstance(tree, dict):
        return [leaf_hash(bytes.fromhex(tree["script"]), tree["leafVersion"])]
    if isinstance(tree, list):
        out = []
        for sub in tree:
            out.extend(collect(sub))
        return out
    raise ValueError("bad node")


def walk(tree, path=0, depth=0):
    if isinstance(tree, dict):
        return [path]
    assert isinstance(tree, list) and len(tree) == 2
    return (walk(tree[0], path, depth + 1)
            + walk(tree[1], path | (1 << depth), depth + 1))


A = {"leafVersion": 0xC0, "script": "51"}
B = {"leafVersion": 0xC0, "script": "52"}
C = {"leafVersion": 0xC0, "script": "53"}

cases = {
    "ternary [a,b,c]": [A, B, C],
    "unary [a]": [A],
    "empty []": [],
    "depth-129 chain": (lambda: [x for x in ()] or None)(),
}
t = A
for _ in range(129):
    t = [t, B]
cases["depth-129 chain"] = t

for name, tree in cases.items():
    row = [name]
    for fn, label in ((collect, "collect"), (root, "root"), (walk, "walk")):
        try:
            r = fn(tree)
            row.append("%s=ok(%d)" % (label, len(r)))
        except Exception as e:
            row.append("%s=%s(%s)" % (label, type(e).__name__, str(e)[:30]))
    print(" | ".join(row))
