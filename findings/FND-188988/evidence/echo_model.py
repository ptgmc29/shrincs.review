#!/usr/bin/env python3
"""Clean-room model of the slot agreement in SHRINCS-MPC (node/src/agreement.rs L75-133 and
node/src/service.rs L232-235 at 431a0145). Written from reading the source; runs no upstream code.
Python 3 standard library only.

It asks which runs tell the pinned logic apart from two edits:
  no-compare : the ECHO comparison (agreement.rs L100-105) is dropped
  zero-tag   : state_tag returns 32 zero bytes
The MPC itself is NOT modelled: "ran" means only that Node::run would have been called.
"""
import hashlib
import struct

EMPTY = (0,)  # Op::encode(None)


def words(b):
    n = len(b)
    b = b + bytes(-n % 8)
    return (n,) + struct.unpack("<%dQ" % (len(b) // 8), b)


def keygen(depth):
    return (1, depth, 1)


def sign(msg):
    return (2, 2) + words(msg) + words(b"")  # cache on, exact off, empty ctx


class Node:
    def __init__(self):
        self.pk, self.used, self.cap, self.ran = bytes(48), 0, 0, 0

    def tag(self, edit):
        if edit == "zero-tag":
            return bytes(32)
        return hashlib.sha256(self.pk + struct.pack("<Q", self.used)).digest()

    def run(self, op):
        self.ran += 1
        if op[0] == 1 and self.pk == bytes(48) and 1 <= op[1] <= 16:
            self.pk, self.cap = hashlib.sha384(b"model key").digest(), 1 << op[1]
        elif op[0] == 2 and self.pk != bytes(48) and self.used < self.cap:
            self.used += 1


def digest(tag, props):
    h = tag
    for e in props:
        h += struct.pack("<Q", len(e)) + struct.pack("<%dQ" % len(e), *e)
    return hashlib.sha256(h).digest()


def slot(nodes, props_seen, edit):
    """props_seen[i] is the tuple of four proposals as node i received them.
    Returns the set of nodes that stopped with an agreement error."""
    d = [digest(nodes[i].tag(edit), props_seen[i]) for i in range(4)]
    stopped = set()
    for i in range(4):
        if edit != "no-compare" and any(d[p] != d[i] for p in range(4) if p != i):
            stopped.add(i)
    for i in set(range(4)) - stopped:
        for op in props_seen[i]:
            if op != EMPTY:
                nodes[i].run(op)
    return stopped


def same(*props):
    return [tuple(props)] * 4


def honest(edit):
    """The request pattern of node/tests/cluster.rs: refused and good keygens, four concurrent
    signs, one refused keygen, four more signs, one sign past the last leaf."""
    n, log = [Node() for _ in range(4)], []
    seq = [same(EMPTY, keygen(0), EMPTY, EMPTY), same(EMPTY, keygen(17), EMPTY, EMPTY),
           same(keygen(3), EMPTY, EMPTY, EMPTY),
           same(*[sign(b"from node %d" % i) for i in range(4)]),
           same(EMPTY, EMPTY, EMPTY, keygen(3))]
    seq += [same(*[sign(b"mode") if j == i % 4 else EMPTY for j in range(4)]) for i in range(5)]
    for s in seq:
        st = slot(n, s, edit)
        log.append((len(st), tuple(x.used for x in n)))
    return log


def diverged(edit):
    """Node 2 has used one leaf more than the others; all four get the same sign request."""
    n = [Node() for _ in range(4)]
    slot(n, same(keygen(3), EMPTY, EMPTY, EMPTY), "pinned")
    n[2].used += 1
    for x in n:
        x.ran = 0
    st = slot(n, same(sign(b"m"), EMPTY, EMPTY, EMPTY), edit)
    return len(st), [x.ran for x in n]


def split(edit):
    """Equal state, but node 3 sent node 0 a different request than it sent nodes 1 and 2."""
    n = [Node() for _ in range(4)]
    slot(n, same(keygen(3), EMPTY, EMPTY, EMPTY), "pinned")
    for x in n:
        x.ran = 0
    a, b = (EMPTY, EMPTY, EMPTY, sign(b"a")), (EMPTY, EMPTY, EMPTY, sign(b"b"))
    st = slot(n, [a, b, b, b], edit)
    return len(st), [x.ran for x in n]


if __name__ == "__main__":
    base = honest("pinned")
    print("honest run, pinned: stops per slot", [s for s, _ in base], "final used", base[-1][1])
    for e in ("no-compare", "zero-tag"):
        print("honest run, %-10s: identical to pinned = %s" % (e, honest(e) == base))
    for name, f in (("counter differs", diverged), ("request differs", split)):
        for e in ("pinned", "no-compare", "zero-tag"):
            st, ran = f(e)
            print("%s, %-10s: nodes stopped %d, ops run per node %s" % (name, e, st, ran))
    t = Node().tag("pinned")
    print("keyless state_tag =", t.hex())
    d = digest(t, (EMPTY,) * 4)
    print("slot digest, keyless, four empty proposals =", d.hex())
    print("as ECHO words =", list(struct.unpack("<4Q", d)))
    print("same with a zero tag =", digest(bytes(32), (EMPTY,) * 4).hex())
