#!/usr/bin/env python3
"""TASK-127777: malformed inner parts against the four combiners of combiners.py, in both orders.

Run from pin/scripts/hybrids (combiners.py adds ../shrincs and ../schnorr to sys.path):
    cd /work/pin/scripts/hybrids && python3 /work/inner_parts.py
Uses the pinned combiners.py unchanged, by import; nothing in the pin is edited.
"""
import sys

sys.path.insert(0, ".")
import combiners as C  # noqa: E402

m = C.rand(32)
S = C.S
rows = []


def variants(R, s):
    """Byte-level variants of the EC part that keep its numbers. None needs a key."""
    return {
        "s, 1 zero byte prepended (67 B)": (R, b"\0" + s),
        "s, 34 zero bytes prepended (100 B)": (R, bytes(34) + s),
        "s, 934 zero bytes prepended (1000 B)": (R, bytes(934) + s),
        "s, leading byte dropped (65 B)": (R, s[1:]) if s[0] == 0 else None,
        "R, 1 zero byte prepended (67 B)": (b"\0" + R, s),
        "s with a trailing byte (67 B)": (R, s + b"\0"),
    }


def strict(combiner, m, shrincs, R, s):
    """The same verifier with the fixed lengths the prose assumes: 66-byte R and s."""
    return len(R) == 66 and len(s) == 66 and C.verify(combiner, m, shrincs, R, s)


print("A. EC part re-encoded by someone holding no key (SHRINCS part kept as signed)\n")
print(f"{'variant':40}" + "".join(f"{c:>16}" for c in C.COMBINERS))
results = {}
for combiner in C.COMBINERS:
    honest = C.sign(combiner, m)
    assert C.verify(combiner, m, *honest)
    shrincs, R, s = honest
    for name, v in variants(R, s).items():
        if v is None:
            results[(name, combiner)] = "n/a"
            continue
        lax = C.verify(combiner, m, shrincs, *v)
        tight = strict(combiner, m, shrincs, *v)
        assert not tight
        results[(name, combiner)] = "ACCEPTED" if lax else "rejected"
for name in variants(b"\0" * 66, b"\0" * 66):
    print(f"{name:40}" + "".join(f"{results[(name, c)]:>16}" for c in C.COMBINERS))

# Expected shape, checked so that the run fails if the model behaves otherwise.
for combiner in C.COMBINERS:
    padded = results[("s, 1 zero byte prepended (67 B)", combiner)]
    assert (padded == "ACCEPTED") == (combiner != "sequential"), combiner
    assert results[("R, 1 zero byte prepended (67 B)", combiner)] == "rejected"
    assert results[("s with a trailing byte (67 B)", combiner)] == "rejected"
print("\nstrict verifier (len(R) == len(s) == 66): every variant above rejected, all four combiners")

honest = C.sign("nonce only", m)
w0 = C.weight("nonce only", honest[0])
extra = 934
print(f"nonce only: a 1000-byte s adds {extra} bytes ({extra} WU) to a {w0} WU input; weight() fixes the EC part at 132")

# Mutation check: drop s from the sequential message (that is, 'nonce only'). The padded-s test must flip.
orig = C.shrincs_message
C.shrincs_message = lambda c, m, R, s, ec=C.ec_public: (m + R) if c == "sequential" else orig(c, m, R, s, ec)
shr, R, s = C.sign("sequential", m)
flipped = C.verify("sequential", m, shr, R, b"\0" + s)
C.shrincs_message = orig
assert flipped
print("mutation: sequential with s removed from the SHRINCS message accepts the padded s -> test detects it")

print("\nB. Reverse order: SHRINCS inner, EC outer signs m || SHRINCS signature\n")


def rev_challenge(m, R, shrincs):
    return C.number(C.shake_256(R + C.ec_public + m + shrincs).digest(82)) % C.N


def rev_sign(m, state=0):
    shrincs = S.shrincs_sign(m, b"", C.secret, state, None)
    k, R = C.nonce()
    return shrincs, R, C.field((k + rev_challenge(m, R, shrincs) * C.ec_secret) % C.N)


def rev_verify(m, shrincs, R, s):
    point = C.add(C.mul(C.number(s)), C.mul(-rev_challenge(m, R, shrincs), C.EC_POINT))
    return (
        C.number(s) < C.N
        and point is not None
        and point[1] % 2 == 0
        and C.field(point[0]) == R
        and S.shrincs_verify(m, shrincs, b"", C.public)
    )


shrincs, R, s = rev_sign(m)
assert rev_verify(m, shrincs, R, s) and not rev_verify(C.rand(32), shrincs, R, s)
# With the SHRINCS key only: other states and stateless, all valid SHRINCS signatures on m.
alts = [S.shrincs_sign(m, b"", C.secret, q, None) for q in (1, 2, None)]
assert all(S.shrincs_verify(m, a, b"", C.public) for a in alts)
by_shrincs = [len(a) for a in alts if rev_verify(m, a, R, s)]
print(f"SHRINCS key only, lengths {[len(a) for a in alts]}: accepted {by_shrincs or 'none'}")
# With the EC key only: a fresh nonce over the same SHRINCS part.
k, fresh = C.nonce()
by_ec = rev_verify(m, shrincs, fresh, C.field((k + rev_challenge(m, fresh, shrincs) * C.ec_secret) % C.N))
print(f"EC key only, fresh nonce, same SHRINCS part: {'accepted (same size)' if by_ec else 'rejected'}")
# Malformed inner SHRINCS parts, no key: padded, truncated, trailing.
bad = {
    "SHRINCS + trailing zero byte": shrincs + b"\0",
    "SHRINCS minus last byte": shrincs[:-1],
    "SHRINCS + 5,000 zero bytes": shrincs + bytes(5000),
    "zero-length SHRINCS part": b"",
}
for name, x in bad.items():
    try:
        ok = S.shrincs_verify(m, x, b"", C.public)
    except Exception as exc:  # the reference raising counts as a rejection; recorded
        ok = f"raised {type(exc).__name__}"
    print(f"  {name:32} shrincs_verify -> {ok}; whole hybrid -> {rev_verify(m, x, R, s) if ok is True else False}")
assert not by_shrincs and by_ec

# Witness split for the reverse order: EC part fixed at 132 bytes at the end, SHRINCS takes the rest.
lengths = sorted({len(S.shrincs_sign(m, b"", C.secret, q, None)) for q in (0, 1, 2, None)})
for L in lengths:
    blob = bytes(L) + R + s
    assert blob[:-132] == bytes(L) and blob[-132:] == R + s
print(f"split check: SHRINCS lengths {lengths} each parse back from the 132-byte EC suffix")
print("\nencoding check: m is 32 bytes in every message, so m || x == m || y implies x == y for any x, y")
for x, y in ((b"", b"\0"), (b"\0", b"\0\0"), (C.rand(66), C.rand(67))):
    assert (m + x == m + y) == (x == y)
print("done")
