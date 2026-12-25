# Own clean-room stdlib model of RFC 9496 decaf448 (Section 5) for vector checks and mutation testing.
import re, sys
P = 2**448 - 2**224 - 1
L = 2**446 - 0x8335dc163bb124b65129c96fde933d8d723a70aadc873d6d54a7bb0d
D = (-39081) % P
ONE_MINUS_D = 39082
ONE_MINUS_TWO_D = 78163
SQRT_MINUS_D = 98944233647732219769177004876929019128417576295529901074099889598043702116001257856802131563896515373927712232092845883226922417596214
INVSQRT_MINUS_D = 315019913931389607337177038330951043522456072897266928557328499619017160722351061360252776265186336876723201881398623946864393857820716
assert (SQRT_MINUS_D * SQRT_MINUS_D) % P == (-D) % P and (SQRT_MINUS_D * INVSQRT_MINUS_D) % P == 1

def is_neg(x): return x % 2 == 1
def ct_abs(x): x %= P; return (-x) % P if is_neg(x) else x

MUTANT = {"on": False}
def sqrt_ratio_m1(u, v):
    u %= P; v %= P
    r = u * pow(u * v, (P - 3) // 4, P) % P
    check = v * r * r % P
    was_square = (check == u)
    r = ct_abs(r)
    if MUTANT["on"] and v == 0 and u != 0:
        return (False, 1)           # the defect under test: nonzero result when v = 0
    return (was_square, r)

def decode(b):
    if len(b) != 56: return None
    s = int.from_bytes(b, "little")
    if s >= P or is_neg(s): return None
    ss = s * s % P; u1 = (1 + ss) % P; u2 = (u1 * u1 - 4 * D * ss) % P
    was_square, invsqrt = sqrt_ratio_m1(1, u2 * u1 * u1 % P)
    u3 = ct_abs(2 * s * invsqrt * u1 * SQRT_MINUS_D)
    x = u3 * invsqrt * u2 * INVSQRT_MINUS_D % P
    y = (1 - ss) * invsqrt * u1 % P
    t = x * y % P
    return (x, y, 1, t) if was_square else None

def encode(Pt):
    x0, y0, z0, t0 = Pt
    u1 = (x0 + t0) * (x0 - t0) % P
    _, invsqrt = sqrt_ratio_m1(1, u1 * ONE_MINUS_D * x0 * x0 % P)
    ratio = ct_abs(invsqrt * u1 * SQRT_MINUS_D)
    u2 = (INVSQRT_MINUS_D * ratio * z0 - t0) % P
    s = ct_abs(ONE_MINUS_D * invsqrt * x0 * u2)
    return s.to_bytes(56, "little")

def map_(b):
    t = int.from_bytes(b, "little") % P
    r = (-t * t) % P
    u0 = D * (r - 1) % P
    u1 = (u0 + 1) * (u0 - r) % P
    was_square, v = sqrt_ratio_m1(ONE_MINUS_TWO_D, (r + 1) * u1 % P)
    v_prime = v if was_square else t * v % P
    sgn = 1 if was_square else P - 1
    s = v_prime * (r + 1) % P
    w0 = 2 * ct_abs(s) % P; w1 = (s * s + 1) % P; w2 = (s * s - 1) % P
    w3 = (v_prime * s * (r - 1) * ONE_MINUS_TWO_D + sgn) % P
    return (w0 * w3 % P, w2 * w1 % P, w1 * w3 % P, w0 * w2 % P)

# extended twisted/untwisted Edwards (a = 1, d = D) on edwards448: x^2 + y^2 = 1 + d x^2 y^2, T = XY/Z
def add(A, B):
    X1, Y1, Z1, T1 = A; X2, Y2, Z2, T2 = B
    # unified addition for a = 1 (RFC 8032 style "add-2008-hwcd" with a=1)
    A_ = X1 * X2 % P; B_ = Y1 * Y2 % P; C_ = D * T1 * T2 % P; D_ = Z1 * Z2 % P
    E_ = ((X1 + Y1) * (X2 + Y2) - A_ - B_) % P; F_ = (D_ - C_) % P; G_ = (D_ + C_) % P; H_ = (B_ - A_) % P
    return (E_ * F_ % P, G_ * H_ % P, F_ * G_ % P, E_ * H_ % P)

def on_curve(Pt):
    X, Y, Z, T = Pt
    return (Z * Z * (X * X + Y * Y) - (Z ** 4 + D * X * X * Y * Y)) % P == 0 and (X * Y - Z * T) % P == 0

def equals(A, B):
    return (A[0] * B[1] - A[1] * B[0]) % P == 0

def scalar_mul(k, Pt):
    R = (0, 1, 1, 0)
    for bit in bin(k)[2:]:
        R = add(R, R)
        if bit == "1": R = add(R, Pt)
    return R

def derive(b):
    return add(map_(b[:56]), map_(b[56:]))

def parse_vectors(path):
    txt = open(path).read()
    b1 = re.findall(r'B\[\s*\d+\]:\s*((?:[0-9a-f]{8}\s*){14})', txt[txt.rindex('B.1.  Multiples'):])
    b1 = [bytes.fromhex(re.sub(r'\s', '', h)) for h in b1]
    sec = txt[txt.rindex("B.2.  Invalid Encodings"):txt.rindex("B.3.  Group Elements")]
    bad = [bytes.fromhex(re.sub(r'\s', '', h)) for h in re.findall(r'((?:[0-9a-f]{8}\s+){13}[0-9a-f]{8})', sec)]
    sec3 = txt[txt.rindex("B.3.  Group Elements"):txt.rindex("Acknowledgements")]
    ins = [bytes.fromhex(re.sub(r'\s', '', h)) for h in re.findall(r'I:\s*((?:[0-9a-f]{56}\s*){4})', sec3)]
    outs = [bytes.fromhex(re.sub(r'\s', '', h)) for h in re.findall(r'O:\s*((?:[0-9a-f]{8}\s*){14})', sec3)]
    return b1, bad, ins, outs

def run_vectors(path):
    b1, bad, ins, outs = parse_vectors(path)
    res = {"B1_count": len(b1), "B2_count": len(bad), "B3_count": len(ins)}
    G = decode(b1[1]); ok1 = G is not None and on_curve(G)
    acc = (0, 1, 1, 0); b1_ok = True
    for i in range(16):
        if encode(acc) != b1[i]: b1_ok = False
        dec = decode(b1[i])
        if dec is None or not equals(dec, acc): b1_ok = False
        acc = add(acc, G)
    res["B1_ok"] = b1_ok and ok1
    res["B2_ok"] = all(decode(b) is None for b in bad)
    res["B3_ok"] = all(encode(derive(i)) == o for i, o in zip(ins, outs)) and len(ins) == len(outs) == 7
    res["l_times_G_is_identity"] = equals(scalar_mul(L, G), (0, 1, 1, 0))
    return res

if __name__ == "__main__":
    print("reference:", run_vectors(sys.argv[1]))
    MUTANT["on"] = True
    print("mutant   :", run_vectors(sys.argv[1]))
