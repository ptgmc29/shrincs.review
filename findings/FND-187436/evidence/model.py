#!/usr/bin/env python3
"""Byte-layout model for FND-187436 (libsecp521r1 partial_sig_agg session offset 0).

Models the 398-byte secp521r1_musig_session from p521_musig_session_save
(session_impl.h L179-189), applies memset(sig132, 0, 132) with sig132 at
session->data+0, then evaluates the p521_musig_session_load magic check
(session_impl.h L195). No upstream C is compiled or run.
"""


def be66(x):
    return x.to_bytes(66, "big")


def save_session(fin_x, fin_y, noncecoef, challenge, tweak_term):
    out = bytearray(bytes.fromhex("9deee953"))  # 4-byte session magic (session_impl.h L21)
    out += be66(fin_x) + be66(fin_y)
    out += be66(noncecoef) + be66(challenge) + be66(tweak_term)
    out += bytes(range(32)) + bytes(reversed(range(32)))
    assert len(out) == 398
    return out


def main():
    gx = 0x00c6858e06b70404
    s = save_session(gx, gx + 1, 7, 11, 13)
    magic_before = bytes(s[0:4])
    buf = bytearray(s)
    buf[0:132] = bytes(132)  # memset(sig132, 0, 132), sig132 = session->data + 0
    print("magic before:", magic_before.hex())
    print("magic after offset-0 clear:", bytes(buf[0:4]).hex())
    print("L195 magic memcmp passes:", bytes(buf[0:4]) == magic_before)
    print("bytes zeroed by the clear: 132 (covers magic 0..3 and fin_nonce 4..131)")
    # Offset 4 for comparison: magic survives, fin_nonce y becomes zero.
    buf4 = bytearray(s)
    buf4[4:136] = bytes(132)
    y4 = int.from_bytes(buf4[70:136], "big")
    print("offset 4: magic intact:", bytes(buf4[0:4]) == magic_before,
          "fin_nonce.y zero:", y4 == 0)


if __name__ == "__main__":
    main()
