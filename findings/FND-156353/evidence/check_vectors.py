# Evidence script (own work, pure integer arithmetic on the public P-521 constants; no third-party code).
# Usage: python3 -I check_vectors.py p521_schnorr_vectors.json   (the file from bitcoin-dev at d8b78453)
# Part 1 checks that a strict model reproduces all 64 expected results, then runs rows 56-59 through
# five lenient public-key parsers. Part 2 builds rows signed for the public test key d = 1 (P = G)
# that separate the strict parser from the lenient ones, and writes them to new_vectors.json.
import hashlib, json, sys

p = 2**521 - 1
n = int("01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409", 16)
b = int("0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00", 16)
Gx = int("00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66", 16)
Gy = int("011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650", 16)

def f(x): return (x * x * x - 3 * x + b) % p
def is_qr(a): return a % p == 0 or pow(a, (p - 1) // 2, p) == 1

# ---- Mirror of p521.cpp Jacobian formulas (a = -3, b never used) ----
INF = None
def dbl(P):
    if P is INF: return INF
    X, Y, Z = P
    delta = Z * Z % p; gamma = Y * Y % p; beta = X * gamma % p
    t = (X - delta) * (X + delta) % p; alpha = 3 * t % p
    X3 = (alpha * alpha - 8 * beta) % p
    Z3 = ((Y + Z) ** 2 - gamma - delta) % p
    Y3 = (alpha * (4 * beta - X3) - 8 * gamma * gamma) % p
    return (X3, Y3, Z3)
def add_aff(P, Q):  # P Jacobian, Q affine (x, y)
    if P is INF: return (Q[0], Q[1], 1)
    X1, Y1, Z1 = P
    z1z1 = Z1 * Z1 % p; u2 = Q[0] * z1z1 % p; s2 = Q[1] * Z1 * z1z1 % p
    h = (u2 - X1) % p; r = (s2 - Y1) % p
    if h == 0: return dbl(P) if r == 0 else INF
    hh = h * h % p; hhh = h * hh % p; v = X1 * hh % p
    X3 = (r * r - hhh - 2 * v) % p
    Y3 = (r * (v - X3) - Y1 * hhh) % p
    return (X3, Y3, Z1 * h % p)
def to_aff(P):
    if P is INF: return INF
    zi = pow(P[2], p - 2, p)
    return (P[0] * zi * zi % p, P[1] * zi * zi * zi % p)
def mul(k, Q):  # left-to-right double-and-add, as VerifySchnorr does
    acc = INF
    for i in reversed(range(max(k.bit_length(), 1))):
        acc = dbl(acc)
        if (k >> i) & 1: acc = add_aff(acc, Q)
    return to_aff(acc)
def add_pts(A, B):
    if A is INF: return B
    if B is INF: return A
    return to_aff(add_aff((A[0], A[1], 1), B))
def neg(A): return INF if A is INF else (A[0], (-A[1]) % p)

G = (Gx, Gy)
assert f(Gx) == Gy * Gy % p

def unchecked_lift(x):
    y = pow(f(x), (p + 1) // 4, p)   # NO check that y^2 == f(x)
    if y & 1: y = p - y
    return (x, y)
def checked_lift(x):
    y = unchecked_lift(x)[1]
    return (x, y) if y * y % p == f(x) else None

def on_curve_b(Pt):  # the 'b' that a=-3 formulas implicitly use for this point
    x, y = Pt; return (y * y - x * x * x + 3 * x) % p


TAG = hashlib.sha512(b"P521Schnorr/challenge").digest()
def challenge(r_bytes, pk_bytes, msg):  # as TaggedChallenge in p521.cpp: no reduction, 512-bit e
    return int.from_bytes(hashlib.sha512(TAG + TAG + r_bytes + pk_bytes + msg).digest(), "big")

def lift(x):
    if x >= p: return None
    y2 = f(x); y = pow(y2, (p + 1) // 4, p)
    if y * y % p != y2: return None
    return (x, y if y % 2 == 0 else p - y)

PARSERS = {
    "strict (x < p, 66 bytes)": lambda bs: int.from_bytes(bs, "big") if len(bs) == 66 and int.from_bytes(bs, "big") < p else None,
    "first-byte only, reduce mod p": lambda bs: int.from_bytes(bs, "big") % p if len(bs) == 66 and bs[0] < 2 else None,
    "first-byte only, no reduction": lambda bs: int.from_bytes(bs, "big") if len(bs) == 66 and bs[0] < 2 else None,
    "mask to 521 bits": lambda bs: (int.from_bytes(bs, "big") & (2**521 - 1)) if len(bs) == 66 else None,
    "mask to 521 bits, reduce mod p": lambda bs: (int.from_bytes(bs, "big") & (2**521 - 1)) % p if len(bs) == 66 else None,
    "any length, reduce mod p": lambda bs: int.from_bytes(bs, "big") % p,
}

def verify(parse, pk_bytes, msg, sig):
    x = parse(pk_bytes)
    if x is None or len(sig) != 132: return False
    P = lift(x % p) if x < 2**528 else None
    if P is None: return False
    r_b, s_b = sig[:66], sig[66:]
    r, s = int.from_bytes(r_b, "big"), int.from_bytes(s_b, "big")
    if r >= p or s >= n: return False
    e = challenge(r_b, pk_bytes, msg)
    R = add_pts(mul(s, G), neg(mul(e, P)))
    return R is not INF and R[1] % 2 == 0 and R[0] == r

vecs = json.load(open(sys.argv[1]))
# sanity: the strict parser must reproduce every expected result
bad = [i for i, v in enumerate(vecs) if verify(PARSERS["strict (x < p, 66 bytes)"], bytes.fromhex(v["pubkey"]), bytes.fromhex(v["msg"]), bytes.fromhex(v["sig"])) != v["valid"]]
print("strict model mismatches against the 64 expected results:", bad)
for i in (56, 57, 58, 59):
    v = vecs[i]; pk = bytes.fromhex(v["pubkey"]); m = bytes.fromhex(v["msg"]); sg = bytes.fromhex(v["sig"])
    print(f"\n#{i} '{v['comment']}' expected valid={v['valid']} pubkey={v['pubkey'][:8]}..{v['pubkey'][-6:]} ({len(pk)} bytes)")
    for name, parse in PARSERS.items():
        x = parse(pk)
        print(f"   {name:34s} parsed x={'reject' if x is None else (hex(x)[:10] + '..')}  accepts={verify(parse, pk, m, sg)}")

# ---- Part 2 ----
d = 1
assert G[1] % 2 == 0  # key 1 needs no negation
msg = bytes(32)  # 32 zero bytes
def sign(pk_bytes):
    k = int.from_bytes(hashlib.sha512(b"shrincs.review non-secret test nonce" + pk_bytes).digest(), "big") % n
    R = mul(k, G)
    if R[1] % 2: k = n - k; R = neg(R)
    r_b = R[0].to_bytes(66, "big")
    e = challenge(r_b, pk_bytes, msg)
    return r_b + ((k + e * d) % n).to_bytes(66, "big")

rows = []
for comment, x in (("public key + 2^521 (signed for G)", G[0] + 2**521),
                   ("public key + p (signed for G)", G[0] + p),
                   ("control: public key G (valid)", G[0])):
    pk = x.to_bytes(66, "big"); sig = sign(pk)
    rows.append({"pubkey": pk.hex(), "msg": msg.hex(), "sig": sig.hex(), "valid": x < p, "comment": comment})
    print(f"\n{comment}: pubkey {pk.hex()[:8]}..{pk.hex()[-6:]}")
    for name, parse in PARSERS.items():
        print(f"   {name:34s} accepts={verify(parse, pk, msg, sig)}")
json.dump(rows, open("new_vectors.json", "w"), indent=1)
print("\nwritten new_vectors.json")
