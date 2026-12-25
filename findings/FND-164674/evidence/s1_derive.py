#!/usr/bin/env python3
"""
S1: Re-derive c_632 and b_632 from the srand48(871002724) stream and the
FIPS 186-4 D.5.1-style four-block SHA-1 expansion, independently of the
GRV-066624 record, then cross-check against the constants that record states.

Anchors (data, from GRV-066624 / lane records):
  S_1135 = d09e8800291cb85396cc6717393284aaa0da64ba at stream bytes 22700..22719
  S_632  = bfa21ce947b73c2616fb01914a44caaf208b9ceb at stream bytes 12640..12659
  H_0 = ffa0e01f17b0f65727df8276b6d136376ac08c74 (bit 40, LSB-numbered, = 0)
  H_1 = 0fa1373fe752da5de8e8356686e5d1c892082948
  H_2 = a06e80b02384e7cd9a6d5b4215ca5bee10c3edcf
  H_3 = 815bf1e69468ee55bac6a10c4e159c1570a35317
  c_632 = 0x376ac08c740fa1373fe752da5de8e8356686e5d1c892082948
          a06e80b02384e7cd9a6d5b4215ca5bee10c3edcf815bf1e69468
          ee55bac6a10c4e159c1570a35317  (518 bits)
  b_632 = 0x35c435ac393bb2da2e4e3677d842a9c64db5994fa9c10d852c98bccc8d5735a1
          b27755f6c08947bc5b7e31405967ab5629f456f9f6aedc7940031c04fc37cbe5ce

Pinned (verified blob bb13073c...): p = 2^521-1, CURVE_B, CURVE_GX, CURVE_GY,
CURVE_N from src/crypto/p521.cpp lines 94-112.
"""
import hashlib

P = (1 << 521) - 1

# ---- pinned curve constants (parsed by eye from the pinned file, re-checked below)
CURVE_B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
CURVE_GX = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
CURVE_GY = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650
CURVE_N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409

# GRV-066624 recorded constants (data to cross-check, not trusted blindly)
GRV_C632 = 0x376ac08c740fa1373fe752da5de8e8356686e5d1c892082948a06e80b02384e7cd9a6d5b4215ca5bee10c3edcf815bf1e69468ee55bac6a10c4e159c1570a35317
GRV_B632 = 0x35c435ac393bb2da2e4e3677d842a9c64db5994fa9c10d852c98bccc8d5735a1b27755f6c08947bc5b7e31405967ab5629f456f9f6aedc7940031c04fc37cbe5ce
GRV_H = [0xffa0e01f17b0f65727df8276b6d136376ac08c74,
         0x0fa1373fe752da5de8e8356686e5d1c892082948,
         0xa06e80b02384e7cd9a6d5b4215ca5bee10c3edcf,
         0x815bf1e69468ee55bac6a10c4e159c1570a35317]
GRV_YPLUS  = 0xd68b26450ce5ca9586447d4a19bbbf02a4f0f3e2e8146d1c7f99f28ae0c00a532cc8184bb13df492367967f7de365c961b0992d386b0b369199ca4030d1423b91d
GRV_YMINUS = 0xc2214b4b401613f111ac314765b30724a792993ce99fa911259b87d23ea9ba925b5e6655defc84d5c65389f491cbe76e40a12cab6c892ce7912b26d550727289a4
GRV_RES_PLUS  = 0x1bd1090d285269bff14463a9c873db7aa0ed4122b1d8a590c71ff7bd0437bb682edec342916336d71f98218063d40668dd411ce5918e4fbbb1ec291ad833845932
GRV_RES_MINUS = 0x875974659ac9cf744de0d09978f92f073c5873c2055ac09b205171561ee626ab93cd6f301275c64fd694840116a35d153129cad97eec08ae31f26124d0a31c24ce

S632_STREAM_OFF = 12640
S1135_STREAM_OFF = 22700
S632  = bytes.fromhex("bfa21ce947b73c2616fb01914a44caaf208b9ceb")
S1135 = bytes.fromhex("d09e8800291cb85396cc6717393284aaa0da64ba")


def srand48_stream_bytes(seed: int, n: int) -> bytearray:
    """POSIX srand48(seed)/drand48() top-byte stream: byte_i = (X_i >> 40),
    X_0 = (seed << 16) | 0x330E, X_{i+1} = (0x5DEECE66D * X_i + 0xB) mod 2^48."""
    A = 0x5DEECE66D
    C = 0xB
    M = 1 << 48
    X = ((seed << 16) | 0x330E) % M
    out = bytearray()
    for _ in range(n):
        X = (A * X + C) % M
        out.append(X >> 40)
    return out


def expand_blocks(seed20: bytes, convention: str):
    """Four SHA-1 blocks H_0..H_3 from a 20-byte seed.
    Returns list of 20-byte bytes."""
    if convention == "counter":          # H_i = SHA1(seed || i), i = 0..3
        return [hashlib.sha1(seed20 + bytes([i])).digest() for i in range(4)]
    if convention == "counter1":         # H_i = SHA1(seed || i), i = 1..4
        return [hashlib.sha1(seed20 + bytes([i])).digest() for i in range(1, 5)]
    if convention == "chain":            # H_0 = SHA1(seed), H_{i+1} = SHA1(H_i)
        h = []
        cur = seed20
        for _ in range(4):
            cur = hashlib.sha1(cur).digest()
            h.append(cur)
        return h
    if convention == "increment":       # H_i = SHA1(seed + i as 160-bit int)
        s = int.from_bytes(seed20, "big")
        return [hashlib.sha1(((s + i) % (1 << 160)).to_bytes(20, "big")).digest()
                for i in range(4)]
    raise ValueError(convention)


def assemble_c(blocks, head_bits: int) -> int:
    """Lane convention (GRV-063187 head-width settlement, as applied in
    GRV-066624): c = (H_0 mod 2^head_bits) << 480 | H_1 << 320 | H_2 << 160 | H_3.
    For a 521-bit field from 640 hash bits, head_bits = 41 is the normative
    width (drop 119 leading bits of H_0||H_1||H_2||H_3).  head_bits = 40 gives
    the byte-aligned variant; when bit head_bits-1 of H_0 is 0 both agree."""
    h0 = int.from_bytes(blocks[0], "big")
    head = h0 & ((1 << head_bits) - 1)
    return (head << 480) | (int.from_bytes(blocks[1], "big") << 320) | \
           (int.from_bytes(blocks[2], "big") << 160) | int.from_bytes(blocks[3], "big")


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for sp in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]:
        if n % sp == 0:
            return n == sp
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1

    def witness(a):
        x = pow(a, d, n)
        if x in (1, n - 1):
            return True
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                return True
        return False

    for a in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41]:
        if not witness(a):
            return False
    return True


def legendre(a: int, p: int) -> int:
    a %= p
    if a == 0:
        return 0
    t = pow(a, (p - 1) // 2, p)
    return 1 if t == 1 else (-1 if t == p - 1 else 0)


def main():
    print("=== S1: stream, expansion, Euler gate, principal root ===\n")

    # ---- pinned-source sanity
    assert P == (1 << 521) - 1
    print(f"p = 2^521 - 1: prime (MR, 13 bases): {is_prime(P)}")
    print(f"p mod 4 = {P % 4}  (so -1 is a non-residue: legendre(-1) = {legendre(-1, P)})")
    assert is_prime(P) and P % 4 == 3 and legendre(-1, P) == -1
    assert CURVE_B < P and CURVE_GX < P and CURVE_GY < P and CURVE_N < P
    assert is_prime(CURVE_N), "CURVE_N should be prime (secp521r1)"
    print(f"CURVE_N prime: True; bits: {CURVE_N.bit_length()}")
    # G on the published curve
    assert (CURVE_GY * CURVE_GY - (CURVE_GX ** 3 - 3 * CURVE_GX + CURVE_B)) % P == 0
    print("G = (CURVE_GX, CURVE_GY) on y^2 = x^3 - 3x + CURVE_B (mod p): True")

    # ---- stream
    stream = srand48_stream_bytes(871002724, 22800)
    got_632 = bytes(stream[S632_STREAM_OFF:S632_STREAM_OFF + 20])
    got_1135 = bytes(stream[S1135_STREAM_OFF:S1135_STREAM_OFF + 20])
    print(f"\nstream bytes 12640..12659 == S_632 : {got_632 == S632}")
    print(f"stream bytes 22700..22719 == S_1135: {got_1135 == S1135}")
    assert got_632 == S632 and got_1135 == S1135

    # ---- expansion convention discovery
    print("\nblock-convention test on S_632 (target H_0 = ffa0e01f...ac08c74):")
    conv = None
    for cname in ("increment", "counter", "counter1", "chain"):
        blocks = expand_blocks(S632, cname)
        m0 = "match" if int.from_bytes(blocks[0], "big") == GRV_H[0] else "no"
        print(f"  {cname:9s}: H_0 = {blocks[0].hex()} -> {m0}")
        if all(int.from_bytes(blocks[i], "big") == GRV_H[i] for i in range(4)):
            conv = cname
            print(f"  all four blocks match: True")
            break
    assert conv is not None, "no expansion convention reproduced the recorded H_i"
    print(f"convention: {conv}")

    blocks632 = expand_blocks(S632, conv)
    h0 = int.from_bytes(blocks632[0], "big")
    bit40 = (h0 >> 40) & 1
    print(f"bit 40 (LSB-numbered) of H_0 = {bit40} (record: 0)")
    assert bit40 == 0

    c40 = assemble_c(blocks632, 40)
    c41 = assemble_c(blocks632, 41)
    print(f"head 40-bit assembly == head 41-bit assembly: {c40 == c41}")
    print(f"c_632 reproduced == GRV value: {c41 == GRV_C632}")
    assert c40 == c41 == GRV_C632
    print(f"c_632 bit length: {GRV_C632.bit_length()} (record: 518)")
    assert GRV_C632.bit_length() == 518

    # ---- Euler gate and principal root
    minus27_over_c = (-27 * pow(GRV_C632, -1, P)) % P
    chi = legendre(minus27_over_c, P)
    print(f"\nEuler gate: legendre(-27/c_632) = {chi} (record: passes, +1)")
    assert chi == 1
    b632 = pow(minus27_over_c, (P + 1) // 4, P)
    print(f"b_632 = (-27/c_632)^((p+1)/4): reproduced == GRV value: {b632 == GRV_B632}")
    assert b632 == GRV_B632
    check_disc = (b632 * b632 * GRV_C632 + 27) % P
    print(f"b_632^2 * c_632 + 27 == 0 (mod p): {check_disc == 0}")
    assert check_disc == 0
    print(f"b_632^2 != 4: {(b632 * b632) % P != 4}")
    assert (b632 * b632) % P != 4
    print(f"b_632 bits: {b632.bit_length()}")

    # ---- calibration at S_1135 (deployed coefficient)
    blocks1135 = expand_blocks(S1135, conv)
    c1135 = assemble_c(blocks1135, 41)
    m27 = (-27 * pow(c1135, -1, P)) % P
    assert legendre(m27, P) == 1, "S_1135 should pass the Euler gate"
    b1135 = pow(m27, (P + 1) // 4, P)
    print(f"\ncalibration S_1135: principal root b_1135 == pinned CURVE_B: {b1135 == CURVE_B}")
    assert b1135 == CURVE_B
    print("  (independent confirmation the expansion yields CURVE_B, not its negation)")

    # ---- residuals at G (the identity the parent record claims)
    rhs_plus  = (CURVE_GX ** 3 - 3 * CURVE_GX + b632) % P
    rhs_minus = (CURVE_GX ** 3 - 3 * CURVE_GX - b632) % P
    res_plus  = (CURVE_GY * CURVE_GY - rhs_plus) % P
    res_minus = (CURVE_GY * CURVE_GY - rhs_minus) % P
    print(f"\nresidual at G on E(+b_632): {res_plus.bit_length()} bits (record: 517)")
    print(f"residual at G on E(-b_632): {res_minus.bit_length()} bits (record: 520)")
    assert res_plus == GRV_RES_PLUS and res_minus == GRV_RES_MINUS
    assert res_plus == (CURVE_B - b632) % P and res_minus == (CURVE_B + b632) % P
    print("both residuals equal b_1135 -/+ b_632 identically: True")

    # ---- liftability of x_G and the two recorded y values
    print(f"\nlegendre(x_G^3-3x_G+b_632) = {legendre(rhs_plus, P)}  (lift exists: +1)")
    print(f"legendre(x_G^3-3x_G-b_632) = {legendre(rhs_minus, P)} (lift exists: +1)")
    assert legendre(rhs_plus, P) == 1 and legendre(rhs_minus, P) == 1
    yplus_princ = pow(rhs_plus, (P + 1) // 4, P)
    yminus_princ = pow(rhs_minus, (P + 1) // 4, P)
    print(f"(x_G, GRV y_+) on E(+b_632): {(GRV_YPLUS**2 - rhs_plus) % P == 0}")
    assert (GRV_YPLUS ** 2 - rhs_plus) % P == 0
    print(f"(x_G, GRV y_-) on E(-b_632): {(GRV_YMINUS**2 - rhs_minus) % P == 0}")
    assert (GRV_YMINUS ** 2 - rhs_minus) % P == 0
    # which root is recorded?  principal = r^((p+1)/4)
    def root_kind(y, princ):
        if y == princ:
            return "principal root r^((p+1)/4)"
        if y == (-princ) % P:
            return "negation of principal"
        return "NEITHER?!"
    print(f"recorded y_+ is the: {root_kind(GRV_YPLUS, yplus_princ)}")
    print(f"recorded y_- is the: {root_kind(GRV_YMINUS, yminus_princ)}")
    print(f"y_+ != +/- y_G and y_- != +/- y_G: "
          f"{GRV_YPLUS not in (CURVE_GY, (-CURVE_GY) % P) and GRV_YMINUS not in (CURVE_GY, (-CURVE_GY) % P)}")
    assert GRV_YPLUS not in (CURVE_GY, (-CURVE_GY) % P)
    assert GRV_YMINUS not in (CURVE_GY, (-CURVE_GY) % P)
    print(f"y_+ bits: {GRV_YPLUS.bit_length()}, y_- bits: {GRV_YMINUS.bit_length()}")

    # ---- twist relation: E(-b_632) is the non-trivial quadratic twist of E(+b_632)
    # twist by d: y^2 = x^3 + d^2*a*x + d^3*b ; a = -3, b = +b_632, d = -1:
    #   y^2 = x^3 - 3x - b_632.  Valid non-trivial twist iff -1 is a non-residue.
    print("\ntwist: d = -1, d^2*(-3) = -3, d^3*b_632 = -b_632; -1 non-residue ->")
    print("E(-b_632) is exactly the non-trivial quadratic twist of E(+b_632),")
    print("hence N_+ + N_- = 2(p+1) = 2^522 + 2 exactly.")

    # Hasse interval, exact integer bounds
    import math
    two_sqrt_lo = math.isqrt(4 * P)          # floor(2*sqrt(p)) since isqrt(4p)=floor(2sqrt(p))
    # ceil(2*sqrt(p)) = isqrt(4p) if 4p is a perfect square else isqrt(4p)+1
    two_sqrt_hi = two_sqrt_lo if two_sqrt_lo * two_sqrt_lo == 4 * P else two_sqrt_lo + 1
    lo = P + 1 - two_sqrt_hi                # p+1-ceil(2sqrt(p))
    hi = P + 1 + two_sqrt_hi                # p+1+ceil(2sqrt(p))
    print(f"\nHasse interval: N_+/- in [{lo}, {hi}] (width {hi-lo+1})")
    print(f"  floor(2*sqrt(p)) = {two_sqrt_lo} (~2^{two_sqrt_lo.bit_length()-1})")
    print(f"  t = p+1-N, |t| <= 2*sqrt(p); N_+-N_- = 2*t")

    print("\n=== S1 all assertions passed ===")
    print(f"\nREPRODUCED CONSTANTS:")
    print(f"c_632 = {GRV_C632:#x}")
    print(f"b_632 = {b632:#x}")
    print(f"y_+   = {GRV_YPLUS:#x}")
    print(f"y_-   = {GRV_YMINUS:#x}")


if __name__ == "__main__":
    main()
