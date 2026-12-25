#!/usr/bin/env python3
"""Clean-room verification of goldilocks_448_point_valid on odd-subgroup points.

Models otrv4/libgoldilocks (d07cb5b423995bae1155702aa949846c95d855c1)
src/goldilocks.c L41-48, L98-176, L205-230, L644-673 and src/f_arithmetic.c L14-47.
Pure Python standard library only; no upstream C/C++ code is compiled or executed.
"""

P = (1 << 448) - (1 << 224) - 1
EDWARDS_D = -39081
TWISTED_D = EDWARDS_D - 1  # -39082
EFF_D = -TWISTED_D         # +39082
MINUS_ONE_MINUS_TD = -1 - TWISTED_D  # +39081

L = (1 << 446) - 13818066809895115352007386748515426880336692474882178609894547503885

# GOLDILOCKS_448_FACTOR from src/goldilocks.c L41-43 (8 x 56-bit limbs, little-endian)
_FACTOR_LIMBS = [
    0x42ef0f45572736, 0x7bf6aa20ce5296, 0xf4fd6eded26033, 0x968c14ba839a66,
    0xb8d54b64a2d780, 0x6aa0a1f1a7b8a5, 0x683bf68d722fa2, 0x22d962fbeb24f7,
]
GOLDILOCKS_448_FACTOR = sum(w << (56 * i) for i, w in enumerate(_FACTOR_LIMBS))


def modp(x: int) -> int:
    return x % P


def lobit(x: int) -> int:
    return modp(x) & 1


def gf_isr(x: int) -> tuple[int, bool]:
    """Exact model of src/f_arithmetic.c L14-47: a = x^((p-3)/4), mask = (a^2*x == 1)."""
    xm = modp(x)
    a = pow(xm, (P - 3) // 4, P) if xm != 0 else 0
    check = modp(a * a * xm)
    return a, (check == 1)


def point_valid(pt: tuple[int, int, int, int]) -> bool:
    """Exact model of src/goldilocks.c L655-673 goldilocks_448_point_valid."""
    x, y, z, t = (modp(v) for v in pt)
    cond1 = modp(x * y) == modp(z * t)
    cond2 = modp(y * y - x * x) == modp(z * z + TWISTED_D * t * t)
    cond3 = z != 0
    return cond1 and cond2 and cond3


def point_eq(p1: tuple[int, int, int, int], p2: tuple[int, int, int, int]) -> bool:
    """Exact model of src/goldilocks.c L644-653 goldilocks_448_point_eq."""
    return modp(p1[1] * p2[0]) == modp(p2[1] * p1[0])


def point_add(q: tuple[int, int, int, int], r: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    """Exact model of src/goldilocks.c L205-230 goldilocks_448_point_add."""
    qx, qy, qz, qt = q
    rx, ry, rz, rt = r
    b = modp(qy - qx)
    c = modp(ry - rx)
    d = modp(ry + rx)
    a = modp(c * b)
    b = modp(qy + qx)
    py = modp(d * b)
    b = modp(rt * qt)
    px = modp(2 * EFF_D * b)
    b = modp(a + py)
    c = modp(py - a)
    a = modp(2 * qz * rz)
    py = modp(a + px)
    a = modp(a - px)
    pz = modp(a * py)
    px = modp(py * c)
    py = modp(a * b)
    pt = modp(b * c)
    return (px, py, pz, pt)


def point_scalarmul(pt: tuple[int, int, int, int], k: int) -> tuple[int, int, int, int]:
    acc = (0, 1, 1, 0)
    cur = pt
    n = k
    while n > 0:
        if n & 1:
            acc = point_add(acc, cur)
        cur = point_add(cur, cur)
        n >>= 1
    return acc


def deisogenize(pt: tuple[int, int, int, int]) -> tuple[int, bool]:
    """Exact model of src/goldilocks.c L98-134 (toggle_s=0, toggle_altx=0, toggle_rotation=0)."""
    px, py, pz, pt_coord = (modp(v) for v in pt)
    t1 = modp(px + pt_coord)
    t2 = modp(px - pt_coord)
    t3 = modp(t1 * t2)
    t2 = modp(px * px)
    t1 = modp(t2 * t3)
    t2 = modp(t1 * MINUS_ONE_MINUS_TD)
    t1, isr_ok = gf_isr(t2)  # return mask is ignored by deisogenize!
    t2 = modp(t1 * t3)
    t4 = modp(t2 * GOLDILOCKS_448_FACTOR)
    negx = lobit(t4)
    if negx:
        t2 = modp(-t2)
    t3 = modp(t2 * pz)
    t3 = modp(t3 - pt_coord)
    t2 = modp(t3 * px)
    t4 = modp(t2 * MINUS_ONE_MINUS_TD)
    s = modp(t4 * t1)
    if lobit(s):
        s = modp(-s)
    return s, isr_ok


def point_encode(pt: tuple[int, int, int, int]) -> tuple[bytes, bool]:
    s, isr_ok = deisogenize(pt)
    return s.to_bytes(56, "little"), isr_ok


def point_decode(ser: bytes, allow_identity: bool = True) -> tuple[bool, tuple[int, int, int, int] | None]:
    """Exact model of src/goldilocks.c L142-176 goldilocks_448_point_decode."""
    if len(ser) != 56:
        return False, None
    s = int.from_bytes(ser, "little")
    succ = s < P
    if not allow_identity and s == 0:
        succ = False
    if lobit(s) != 0:
        succ = False

    s2 = modp(s * s)
    den = modp(1 - s2)
    ynum = modp(1 + s2)
    num = modp((-4 * TWISTED_D) * s2 + den * den)
    tmp2 = modp(num * den * den)
    isr, ok_isr = gf_isr(tmp2)
    succ = succ and ok_isr
    tmp = modp(isr * den)
    py = modp(tmp * ynum)
    tmp2 = modp(2 * s * tmp)
    tmp = modp(tmp2 * isr)
    px = modp(tmp * num)
    tmp = modp(tmp2 * GOLDILOCKS_448_FACTOR)
    if lobit(tmp):
        px = modp(-px)
    pz = 1
    pt = modp(px * py)
    return succ, (px, py, pz, pt) if succ else None


def is_in_decaf_2e_subgroup(pt: tuple[int, int, int, int]) -> bool:
    """Proposed 2E membership predicate for twisted curve E_{-1, TWISTED_D}."""
    if not point_valid(pt):
        return False
    px, py, pz, pt_coord = pt
    if px == 0:
        # Only (0, 1) and (0, -1) exist with x=0 and z!=0; both lie in 2E.
        return True
    rad = modp(MINUS_ONE_MINUS_TD * (px * px) * (px * px - pt_coord * pt_coord))
    _, is_sq = gf_isr(rad)
    return is_sq


def main() -> None:
    identity = (0, 1, 1, 0)
    two_torsion = (0, P - 1, 1, 0)

    # Confirm GOLDILOCKS_448_FACTOR^2 == 1 / (-EDWARDS_D) == -1 / (1 + TWISTED_D) or similar identity
    assert point_valid(identity) is True
    assert point_valid(two_torsion) is True

    # 1. Verify 2-torsion (0, -1, 1, 0) is accepted by design and works cleanly
    assert point_eq(two_torsion, identity) is True
    enc_2t, isr_2t = point_encode(two_torsion)
    assert enc_2t == b"\x00" * 56
    dec_2t_ok, _ = point_decode(enc_2t, allow_identity=True)
    assert dec_2t_ok is True
    assert is_in_decaf_2e_subgroup(identity) is True
    assert is_in_decaf_2e_subgroup(two_torsion) is True
    print(f"2-torsion (0,-1,1,0): valid={point_valid(two_torsion)}, eq_id={point_eq(two_torsion, identity)}, encode={enc_2t[:8].hex()}..., decode_ok={dec_2t_ok}")

    # 2. Verify no affine y=0 point exists on E_{-1, TWISTED_D} (-1 is non-square mod p)
    legendre_minus_1 = pow(P - 1, (P - 1) // 2, P)
    assert legendre_minus_1 == P - 1
    print(f"Legendre(-1 mod p) = p - 1 (non-square): no affine y=0 points exist")

    # 3. Concrete odd-subgroup point P = (5, y, 1, 5*y) on E_{-1, TWISTED_D}
    x = 5
    rhs_y2 = modp((1 + x * x) * pow(modp(1 - TWISTED_D * x * x), P - 2, P))
    y = pow(rhs_y2, (P + 1) // 4, P)
    assert modp(y * y) == rhs_y2
    P_odd = (x, y, 1, modp(x * y))
    assert point_valid(P_odd) is True

    # Double and cofactor-4 sanity
    P_4 = point_scalarmul(P_odd, 4)
    assert point_valid(P_4) is True
    assert is_in_decaf_2e_subgroup(P_4) is True
    assert is_in_decaf_2e_subgroup(P_odd) is False

    # (a) point_encode / point_decode mismatch
    enc_odd, isr_odd = point_encode(P_odd)
    dec_odd_ok, _ = point_decode(enc_odd, allow_identity=True)
    assert isr_odd is False, "gf_isr inside deisogenize must return FALSE for odd point"
    assert dec_odd_ok is False, "point_decode must reject undecodable odd-point encoding"

    # (b) point_add hits Z=0 pole when adding valid odd point P_odd and valid 2E point B_even = (L-1)*P_odd
    B_even = point_scalarmul(P_odd, L - 1)
    assert point_valid(B_even) is True
    assert is_in_decaf_2e_subgroup(B_even) is True  # L - 1 = 2 mod 4, so B_even lies in 2E
    S = point_add(P_odd, B_even)  # L * P_odd (order 4 point at infinity)
    assert S[0] == 0 and S[2] == 0 and S[1] != 0 and S[3] != 0
    assert modp(S[1] * S[1] - TWISTED_D * S[3] * S[3]) == 0
    assert point_valid(S) is False

    # (c) point_eq falsely returns True comparing degenerate S = L*P_odd against identity
    assert point_eq(S, identity) is True

    # Control: RFC 9496-style valid Decaf point from 4*P_odd round-trips cleanly
    enc_valid, isr_valid = point_encode(P_4)
    dec_valid_ok, dec_valid_pt = point_decode(enc_valid, allow_identity=True)
    assert isr_valid is True and dec_valid_ok is True and point_eq(P_4, dec_valid_pt)

    print(f"Odd point P = (5, y, 1, 5y):")
    print(f"  y_hex        : {y:0112x}")
    print(f"  point_valid  : {point_valid(P_odd)}")
    print(f"  is_2e(P_odd) : {is_in_decaf_2e_subgroup(P_odd)}")
    print(f"  deisog_isr   : {isr_odd}")
    print(f"  encode_hex   : {enc_odd.hex()}")
    print(f"  decode_ok    : {dec_odd_ok}")
    print(f"  B_even valid : {point_valid(B_even)}, is_2e: {is_in_decaf_2e_subgroup(B_even)}")
    print(f"  S = P + B    : X={S[0]}, Z={S[2]}, Y!=0={S[1]!=0}, T!=0={S[3]!=0}")
    print(f"  point_valid S: {point_valid(S)}")
    print(f"  point_eq(S,I): {point_eq(S, identity)}")
    print(f"  4P roundtrip : isr={isr_valid}, decode_ok={dec_valid_ok}, eq={point_eq(P_4, dec_valid_pt)}")
    print("ALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
