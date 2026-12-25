#!/usr/bin/env python3
"""Clean-room reproduction of FND-108449:
secp521r1_adaptor_extract (p521/src/modules/schnorrsig/main_impl.h:276-338)
executes memset(adaptor_secret66, 0, 66) at line 286 before reading sig132
and presig132 at lines 298 and 305-306.

Static analysis + clean-room pure-Python simulation only (no upstream C compiled).
Uses NIST P-521 parameters and the Roasbeef libp521/v4 adaptor test vector
(d = 3, t = 5, msg = b"libp521", aux32 = 0x00*31 + 0x04).
"""

import hashlib
import struct

P = (1 << 521) - 1
B = 0x0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00
N = 0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
GX = 0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66
GY = 0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650
G = (GX, GY)
SIZE = 66


def point_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % P == 0:
            return None
        lam = (3 * x1 * x1 - 3) * pow(2 * y1, P - 2, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, P - 2, P) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def point_mul(pt, k):
    k %= N
    r = None
    for i in reversed(range(k.bit_length())):
        r = point_add(r, r)
        if (k >> i) & 1:
            r = point_add(r, pt)
    return r


def be66(x: int) -> bytes:
    return x.to_bytes(SIZE, "big")


def encode_packed(pt) -> bytes:
    x, y = pt
    return be66(x | ((y & 1) << 527))


def _frame(data: bytes) -> bytes:
    return struct.pack(">Q", len(data)) + data


def derive(size: int, tag: str, parts) -> bytes:
    h = hashlib.shake_256()
    h.update(_frame(b"libp521/v4"))
    h.update(_frame(b"SHAKE256"))
    h.update(_frame(tag.encode("ascii")))
    h.update(struct.pack(">Q", size))
    for part in parts:
        h.update(_frame(part))
    return h.digest(size)


def hash_to_scalar(tag: str, parts) -> int:
    return int.from_bytes(derive(SIZE, tag, parts), "big") % N


def adaptor_presign(d: int, T_pt, msg: bytes, aux32: bytes) -> bytes:
    pk_enc = encode_packed(point_mul(G, d))
    t_enc = encode_packed(T_pt)
    mask = derive(SIZE, "schnorr/aux", [aux32])
    w = bytes(a ^ b for a, b in zip(be66(d), mask))
    k = hash_to_scalar("schnorr/adaptor/nonce", [w, pk_enc, t_enc, msg])
    assert k != 0
    R_pt = point_add(point_mul(G, k), T_pt)
    r_enc = encode_packed(R_pt)
    e = hash_to_scalar("schnorr/challenge", [r_enc, pk_enc, msg])
    z = (k + e * d) % N
    return r_enc + be66(z)


def scalar_set_b66(raw: bytes):
    v = int.from_bytes(raw, "big")
    ov = 1 if v >= N else 0
    return v % N, ov


def simulate_c_adaptor_extract(mem: bytearray, out_off: int, sig_off: int, presig_off: int, adaptor_point=None, defer_zero: bool = False):
    """Exact line-for-line model of secp521r1_adaptor_extract (main_impl.h:276-338)
    over a shared byte-addressable buffer `mem` so pointer aliasing is faithfully reproduced."""
    if not defer_zero:
        # Line 286: memset(adaptor_secret66, 0, 66) BEFORE reading sig132 / presig132
        mem[out_off:out_off + 66] = b"\x00" * 66

    # Lines 297-304: compare R bytes [0..65]
    diff = 0
    for i in range(66):
        diff |= mem[sig_off + i] ^ mem[presig_off + i]
    if diff != 0:
        if defer_zero:
            mem[out_off:out_off + 66] = b"\x00" * 66
        return 0

    # Lines 305-309: parse s, z; compute t = (s - z) mod n; check !ov1 & !ov2 & !(t == 0)
    s, ov1 = scalar_set_b66(bytes(mem[sig_off + 66:sig_off + 132]))
    z, ov2 = scalar_set_b66(bytes(mem[presig_off + 66:presig_off + 132]))
    t = (s - z) % N
    ok = (1 - ov1) & (1 - ov2) & (1 if t != 0 else 0)

    # Lines 311-328: optional adaptor_point verification
    if adaptor_point is not None:
        t_eff = t if ok else 1
        check_T = point_mul(G, t_eff)
        ok &= 1 if check_T == adaptor_point else 0

    # Lines 330-331: write t and constant-time memczero on !ok
    mem[out_off:out_off + 66] = be66(t) if ok else (b"\x00" * 66)
    return ok


def main():
    d = 3
    t_true = 5
    T_pt = point_mul(G, t_true)
    msg = b"libp521"
    aux32 = b"\x00" * 31 + b"\x04"

    presig = adaptor_presign(d, T_pt, msg, aux32)
    z_true = int.from_bytes(presig[66:], "big")
    s_true = (z_true + t_true) % N
    sig = presig[:66] + be66(s_true)

    print(f"Vector: d={d}, t_true={t_true}")
    print(f"  z_true  = {be66(z_true).hex()[:32]}...{be66(z_true).hex()[-16:]}")
    print(f"  s_true  = {be66(s_true).hex()[:32]}...{be66(s_true).hex()[-16:]}")

    # 0. Disjoint baseline
    mem0 = bytearray(sig + presig + b"\xaa" * 66)
    ret0 = simulate_c_adaptor_extract(mem0, 264, 0, 132, adaptor_point=None)
    got0 = int.from_bytes(mem0[264:330], "big")
    assert ret0 == 1 and got0 == t_true
    print(f"[Baseline disjoint] ret={ret0}, extracted={got0} (EXACT MATCH)")

    # 1. Alias adaptor_secret66 == sig132 + 66, adaptor_point == NULL -> FAIL OPEN with -z mod n!
    mem1 = bytearray(sig + presig)
    ret1 = simulate_c_adaptor_extract(mem1, 66, 0, 132, adaptor_point=None)
    got1 = int.from_bytes(mem1[66:132], "big")
    expected_corrupt1 = (-z_true) % N
    assert ret1 == 1 and got1 == expected_corrupt1 and got1 != t_true
    print(f"[Case 1: out == sig+66, T==NULL] ret={ret1} (FAIL-OPEN!), extracted=-z mod n ({be66(got1).hex()[:24]}... != {t_true})")

    # 2. Alias adaptor_secret66 == presig132 + 66, adaptor_point == NULL -> FAIL OPEN with s_true!
    mem2 = bytearray(sig + presig)
    ret2 = simulate_c_adaptor_extract(mem2, 132 + 66, 0, 132, adaptor_point=None)
    got2 = int.from_bytes(mem2[198:264], "big")
    assert ret2 == 1 and got2 == s_true and got2 != t_true
    print(f"[Case 2: out == presig+66, T==NULL] ret={ret2} (FAIL-OPEN!), extracted=s_true ({be66(got2).hex()[:24]}... != {t_true})")

    # 3. Overflow bypass: sig has invalid s = 0xff^66 >= N!
    bad_sig = presig[:66] + b"\xff" * 66
    mem3_disjoint = bytearray(bad_sig + presig + b"\xaa" * 66)
    ret3_disjoint = simulate_c_adaptor_extract(mem3_disjoint, 264, 0, 132, adaptor_point=None)
    assert ret3_disjoint == 0
    mem3_alias = bytearray(bad_sig + presig)
    ret3_alias = simulate_c_adaptor_extract(mem3_alias, 66, 0, 132, adaptor_point=None)
    got3_alias = int.from_bytes(mem3_alias[66:132], "big")
    assert ret3_alias == 1 and got3_alias == (-z_true) % N
    print(f"[Case 3: s=0xff^66 >= N overflow bypass] disjoint ret={ret3_disjoint}, aliased ret={ret3_alias} (FAIL-OPEN! ov1 bypassed!)")

    # 4. Alias adaptor_secret66 == sig132 + 66 with valid adaptor_point = 5*G -> false rejection + input destruction
    mem4 = bytearray(sig + presig)
    ret4 = simulate_c_adaptor_extract(mem4, 66, 0, 132, adaptor_point=T_pt)
    assert ret4 == 0 and mem4[66:132] == b"\x00" * 66
    print(f"[Case 4: out == sig+66, T=5*G] ret={ret4} (valid triple rejected & sig+66 wiped to 0x00^66)")

    # 5. Patched (defer zeroing to memczero at L331 / early error exits)
    for label, off in [("out == sig+66", 66), ("out == presig+66", 198)]:
        m_ok = bytearray(sig + presig)
        r_ok = simulate_c_adaptor_extract(m_ok, off, 0, 132, adaptor_point=None, defer_zero=True)
        assert r_ok == 1 and int.from_bytes(m_ok[off:off + 66], "big") == t_true
        m_t = bytearray(sig + presig)
        r_t = simulate_c_adaptor_extract(m_t, off, 0, 132, adaptor_point=T_pt, defer_zero=True)
        assert r_t == 1 and int.from_bytes(m_t[off:off + 66], "big") == t_true
    m_ov = bytearray(bad_sig + presig)
    r_ov = simulate_c_adaptor_extract(m_ov, 66, 0, 132, adaptor_point=None, defer_zero=True)
    assert r_ov == 0 and m_ov[66:132] == b"\x00" * 66
    print("[Case 5: Patched (deferred zeroing)] ALL aliased valid extractions succeed with t=5 AND overflow s>=N rejected!")


if __name__ == "__main__":
    main()
