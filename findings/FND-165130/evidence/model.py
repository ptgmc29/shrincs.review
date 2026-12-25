"""Clean-room NIST P-521 + libp521/v4 SHAKE256 byte-level model of
secp521r1_silentpayments_recipient_scan_outputs when n_found_outputs overlaps
found_outputs[0] in dynamically allocated storage (PIN-EXT-ext-libsecp521r1,
commit 5576d1da62415864b2046e0e208ad63f89d95258).
"""
import hashlib
import struct

P = (1 << 521) - 1
A = P - 3
B = int.from_bytes(bytes.fromhex(
    "0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef1"
    "09e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00"
), "big")
N = int.from_bytes(bytes.fromhex(
    "01ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
    "fffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409"
), "big")
GX = int.from_bytes(bytes.fromhex(
    "00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d"
    "3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66"
), "big")
GY = int.from_bytes(bytes.fromhex(
    "011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e"
    "662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650"
), "big")
G = (GX, GY)

assert (GY * GY - (GX * GX * GX + A * GX + B)) % P == 0
n_bytes = N.to_bytes(66, "big")
assert n_bytes[0] == 0x01 and n_bytes[1:33] == b"\xff" * 32 and n_bytes[33] == 0xfa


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
        lam = ((3 * x1 * x1 + A) * pow(2 * y1, P - 2, P)) % P
    else:
        lam = ((y2 - y1) * pow(x2 - x1, P - 2, P)) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def point_mul(k, pt):
    k %= N
    res = None
    addend = pt
    while k:
        if k & 1:
            res = point_add(res, addend)
        addend = point_add(addend, addend)
        k >>= 1
    return res


def packed66(pt):
    x, y = pt
    out = bytearray(x.to_bytes(66, "big"))
    assert (out[0] & 0xfe) == 0
    if y & 1:
        out[0] |= 0x80
    return bytes(out)


def ge_to_bytes(pt):
    x, y = pt
    return x.to_bytes(66, "big") + y.to_bytes(66, "big")


def shake256_v4(tag: bytes, out_len: int, frames: list) -> bytes:
    h = hashlib.shake_256()
    for part in [b"libp521/v4", b"SHAKE256", tag]:
        h.update(struct.pack(">Q", len(part)))
        h.update(part)
    h.update(struct.pack(">Q", out_len))
    for fr in frames:
        h.update(struct.pack(">Q", len(fr)))
        h.update(fr)
    return h.digest(out_len)


def sp_input_hash(outpoint36: bytes, pubkey_sum):
    raw = bytearray(shake256_v4(b"sp/inputs", 66, [outpoint36, packed66(pubkey_sum)]))
    raw[0] &= 0x01
    val = int.from_bytes(raw, "big")
    assert 1 <= val < N
    return val, bytes(raw)


def sp_output_tweak(shared_secret66: bytes, k: int):
    raw = bytearray(shake256_v4(b"sp/sharedsecret", 66, [shared_secret66, struct.pack(">I", k)]))
    raw[0] &= 0x01
    val = int.from_bytes(raw, "big")
    assert 1 <= val < N
    return val, bytes(raw)


def main():
    # Deterministic Silent Payments keys & single-input transaction
    a_sender = 7
    b_scan = 11
    b_spend = 13
    outpoint36 = bytes([0x33] * 36)

    A_pt = point_mul(a_sender, G)
    B_scan = point_mul(b_scan, G)
    B_spend = point_mul(b_spend, G)

    input_hash, _ = sp_input_hash(outpoint36, A_pt)
    ss_sender = packed66(point_mul((a_sender * input_hash) % N, B_scan))
    ss_recip = packed66(point_mul((b_scan * input_hash) % N, A_pt))
    assert ss_sender == ss_recip

    t0, t0_bytes = sp_output_tweak(ss_recip, 0)
    P_out = point_add(B_spend, point_mul(t0, G))
    P_out_132 = ge_to_bytes(P_out)

    clean_spend_sk = (b_spend + t0) % N
    assert point_mul(clean_spend_sk, G) == P_out

    print(f"clean_tweak_hex = {t0_bytes.hex()}")
    print(f"clean_output_packed66 = {packed66(P_out).hex()}")
    print(f"clean_spend_matches_output = {point_mul(clean_spend_sk, G) == P_out}")

    # Struct secp521r1_silentpayments_found_output layout (4-byte-int ABI):
    #   offset 0..131:   secp521r1_pubkey output (132 bytes)
    #   offset 132..197: unsigned char tweak[66] (66 bytes)
    #   offset 198..199: 2 bytes struct padding
    #   offset 200..203: int found_with_label (4 bytes)
    #   offset 204..339: secp521r1_silentpayments_label label (136 bytes)
    FO_SIZE = 340
    OFF_OUTPUT = 0
    OFF_TWEAK = 132
    OFF_FOUND_WITH_LABEL = 200

    for label, off, endian in [
        ("tweak[0..3] (offset 132, 4B-aligned) LE", OFF_TWEAK, "<"),
        ("tweak[0..3] (offset 132, 4B-aligned) BE", OFF_TWEAK, ">"),
        ("tweak[4..7] (offset 136, 8B-aligned) LE", OFF_TWEAK + 4, "<"),
        ("tweak[4..7] (offset 136, 8B-aligned) BE", OFF_TWEAK + 4, ">"),
    ]:
        ws = bytearray(512)
        ws[off:off+4] = struct.pack(endian + "I", 0)         # L542: *n_found_outputs = 0
        ws[0:FO_SIZE] = bytes(FO_SIZE)                        # L548: memset(found_outputs[0], 0, ...)
        ws[OFF_OUTPUT:OFF_OUTPUT+132] = P_out_132             # L679: found_outputs[0]->output = *tx_outputs[0]
        ws[OFF_TWEAK:OFF_TWEAK+66] = t0_bytes                 # L698: p521_scalar_get_b66(tweak, &t_k_scalar)
        ws[OFF_FOUND_WITH_LABEL:OFF_FOUND_WITH_LABEL+4] = struct.pack(endian + "i", 0)  # L699
        ws[off:off+4] = struct.pack(endian + "I", 1)          # L711: *n_found_outputs = k (k == 1)

        nf_read = struct.unpack(endian + "I", ws[off:off+4])[0]
        corrupted_tweak_bytes = bytes(ws[OFF_TWEAK:OFF_TWEAK+66])
        corrupted_tweak = int.from_bytes(corrupted_tweak_bytes, "big")
        valid_scalar = (1 <= corrupted_tweak < N)
        changed = (corrupted_tweak_bytes != t0_bytes)
        bad_spend_sk = (b_spend + corrupted_tweak) % N
        bad_spend_valid = (1 <= bad_spend_sk < N)
        derived_matches = (point_mul(bad_spend_sk, G) == P_out)
        print(f"\n--- {label} ---")
        print(f"ret = 1, *n_found_outputs = {nf_read}")
        print(f"corrupted_tweak_prefix8 = {corrupted_tweak_bytes[:8].hex()} (clean: {t0_bytes[:8].hex()})")
        print(f"tweak_changed = {changed}, seckey_verify(corrupted_tweak) = {valid_scalar}")
        print(f"seckey_tweak_add_ret = {bad_spend_valid}, derived_pub_matches_output = {derived_matches}")
        assert nf_read == 1 and changed and valid_scalar and bad_spend_valid and not derived_matches

    # Universal valid-scalar property at offset 136 for ALL k in 1..2323 (LE and BE),
    # checked on BOTH the concrete witness (tweak[0]==0x00) AND the worst-case upper bound
    # tweak_max = 0x01 || 0xff^65 (tweak[0]==0x01, all other bytes 0xff).
    tw_max_base = b"\x01" + b"\xff" * 65
    for name, base in [("witness_t0", t0_bytes), ("worst_case_01_ff65", tw_max_base)]:
        all_valid = True
        for k in range(1, 2324):
            for endian in ("<", ">"):
                tw = bytearray(base)
                tw[4:8] = struct.pack(endian + "I", k)
                v = int.from_bytes(tw, "big")
                if not (1 <= v < N):
                    all_valid = False
        print(f"\noffset_136_all_k_1_to_2323_valid ({name}) = {all_valid}")
        assert all_valid

    # Secondary offsets (see ISO C object-model qualifications in finding.md)
    ws = bytearray(512)
    ws[OFF_OUTPUT:OFF_OUTPUT+132] = P_out_132
    ws[OFF_TWEAK:OFF_TWEAK+66] = t0_bytes
    ws[OFF_FOUND_WITH_LABEL:OFF_FOUND_WITH_LABEL+4] = struct.pack("<i", 0)
    ws[OFF_FOUND_WITH_LABEL:OFF_FOUND_WITH_LABEL+4] = struct.pack("<I", 1)
    fwl = struct.unpack("<i", ws[OFF_FOUND_WITH_LABEL:OFF_FOUND_WITH_LABEL+4])[0]
    print(f"offset_200_unlabeled_found_with_label_after_L711 = {fwl} (expected 0, label all-zero)")
    assert fwl == 1

    ws = bytearray(512)
    ws[OFF_OUTPUT:OFF_OUTPUT+132] = P_out_132
    ws[0:4] = struct.pack("<I", 1)
    x_corrupt = int.from_bytes(ws[0:66], "big")
    y_orig = int.from_bytes(ws[66:132], "big")
    on_curve = ((y_orig * y_orig - (x_corrupt**3 + A * x_corrupt + B)) % P == 0)
    print(f"offset_0_output_x_prefix4 = {ws[0:4].hex()} (clean: {P_out_132[0:4].hex()}), still_on_curve = {on_curve}")
    assert ws[0:4] != P_out_132[0:4] and not on_curve


if __name__ == "__main__":
    main()
