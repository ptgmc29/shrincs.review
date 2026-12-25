"""Clean-room NIST P-521 + SHAKE256 libp521/v4 witness model for FND-166813.

Computes exact output bytes written to generated_outputs[k] when overlapping
recipients[0]->index at byte offset 264 in secp521r1_silentpayments_sender_create_outputs
(rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258).
Pure Python stdlib only; executes no upstream code.
"""

import hashlib
import struct

P = (1 << 521) - 1
A = P - 3
B = int(
    "0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef1"
    "09e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00",
    16,
)
N = int(
    "01ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
    "fffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409",
    16,
)
GX = int(
    "00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d"
    "3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66",
    16,
)
GY = int(
    "011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e"
    "662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650",
    16,
)


def ec_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % P == 0:
            return None
        lam = ((3 * x1 * x1 + A) * pow(2 * y1, P - 2, P)) % P
    else:
        lam = ((y2 - y1) * pow(x2 - x1, P - 2, P)) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def ec_mul(k, pt=(GX, GY)):
    k %= N
    r = None
    a = pt
    while k:
        if k & 1:
            r = ec_add(r, a)
        a = ec_add(a, a)
        k >>= 1
    return r


def packed66(pt):
    x, y = pt
    buf = bytearray(x.to_bytes(66, "big"))
    if y & 1:
        buf[0] |= 0x80
    return bytes(buf)


def pubkey_bytes132(pt):
    x, y = pt
    return x.to_bytes(66, "big") + y.to_bytes(66, "big")


def shake256_v4(tag: bytes, out_len: int, frames: list[bytes]) -> bytes:
    h = hashlib.shake_256()

    def write_frame(data: bytes) -> None:
        h.update(struct.pack(">Q", len(data)))
        h.update(data)

    write_frame(b"libp521/v4")
    write_frame(b"SHAKE256")
    write_frame(tag)
    h.update(struct.pack(">Q", out_len))
    for fr in frames:
        write_frame(fr)
    return h.digest(out_len)


def sp_sender_output(sk_sum: int, outpoint36: bytes, scan_pt, spend_pt, k: int = 0) -> bytes:
    a_sum = ec_mul(sk_sum)
    ih_bytes = bytearray(shake256_v4(b"sp/inputs", 66, [outpoint36, packed66(a_sum)]))
    ih_bytes[0] &= 0x01
    ih = int.from_bytes(ih_bytes, "big")
    assert 0 < ih < N
    eff_sk = (sk_sum * ih) % N
    ss66 = packed66(ec_mul(eff_sk, scan_pt))
    tk_bytes = bytearray(shake256_v4(b"sp/sharedsecret", 66, [ss66, struct.pack(">I", k)]))
    tk_bytes[0] &= 0x01
    tk = int.from_bytes(tk_bytes, "big")
    assert 0 < tk < N
    out_pt = ec_add(spend_pt, ec_mul(tk))
    return pubkey_bytes132(out_pt)


def main() -> None:
    assert (GY * GY - (GX * GX * GX + A * GX + B)) % P == 0
    outpoint = b"\x11" * 36
    sk = 1
    scan0 = ec_mul(2)
    spend0 = ec_mul(3)

    # Case A: n_recipients = 1, generated_outputs[0] overlaps recipients[0]->index at +264
    out0 = sp_sender_output(sk, outpoint, scan0, spend0, 0)
    idx_a = out0[:8]
    assert out0[:16].hex() == "00bb02d4458497abafac5ec520d754a6"
    assert int.from_bytes(idx_a, "little") == 0xAB978445D402BB00
    assert int.from_bytes(idx_a, "big") == 0x00BB02D4458497AB
    assert int.from_bytes(idx_a[:4], "little") == 0xD402BB00
    assert int.from_bytes(idx_a[:4], "big") == 0x00BB02D4

    # Case B: n_recipients = 2, scan1 = 8*G sorts before scan0 = 2*G; generated_outputs[1] overlaps orig_r0.index
    scan1 = ec_mul(8)
    spend1 = ec_mul(5)
    assert packed66(scan1)[:4].hex() == "000822c4"
    assert packed66(scan0)[:4].hex() == "00433c21"
    assert packed66(scan1) < packed66(scan0)
    out1 = sp_sender_output(sk, outpoint, scan1, spend1, 0)
    idx_b = out1[:8]
    assert out1[:16].hex() == "017ff06583a7e8211c47875f2e7cd41d"
    assert int.from_bytes(idx_b, "little") == 0x21E8A78365F07F01
    assert int.from_bytes(idx_b, "big") == 0x017FF06583A7E821
    assert int.from_bytes(idx_b[:4], "little") == 0x65F07F01
    assert int.from_bytes(idx_b[:4], "big") == 0x017FF065

    print("PASS: Case A and Case B witnesses verified.")


if __name__ == "__main__":
    main()
