#!/usr/bin/env python3
"""Byte-layout model for FND-187520 (libsecp521r1 partial_sig_agg session offset 136).

Models the 398-byte secp521r1_musig_session from p521_musig_session_save
(session_impl.h L179-189), applies memset(sig132, 0, 132) with sig132 at
session->data+136, then models the writes at L745-746. No upstream C is
compiled or run.
"""


def be66(x):
    return x.to_bytes(66, "big")


def save_session(fin_x, fin_y, noncecoef, challenge, tweak_term):
    out = bytearray(bytes.fromhex("9deee953"))
    out += be66(fin_x) + be66(fin_y)
    out += be66(noncecoef) + be66(challenge) + be66(tweak_term)
    out += bytes(range(32)) + bytes(reversed(range(32)))
    assert len(out) == 398
    return out


def main():
    gx = 0x00c6858e06b70404
    gy = 0x011839296a789a3b
    s = save_session(gx, gy, 7, 11, 13)
    buf = bytearray(s)
    buf[136:268] = bytes(132)  # memset(sig132, 0, 132), sig132 = session->data + 136
    print("magic intact:", bytes(buf[0:4]) == bytes.fromhex("9deee953"))
    print("fin_nonce (4..135) intact:", bytes(buf[4:136]) == bytes(s[4:136]))
    print("noncecoef (136..201) after clear:", int.from_bytes(buf[136:202], "big"))
    print("challenge (202..267) after clear:", int.from_bytes(buf[202:268], "big"))
    print("tweak_term (268..333) intact:", int.from_bytes(buf[268:334], "big"))
    # L745-746 serialize fin_nonce and s (= tweak_term + partial sums) into 136..267
    s_val = 13  # tweak_term + no partial sums for this layout check
    buf[136:202] = be66(gx)
    buf[202:268] = be66(s_val)
    print("after L745-746: noncecoef field =", int.from_bytes(buf[136:202], "big"), "(not original 7)")
    print("after L745-746: challenge field =", int.from_bytes(buf[202:268], "big"), "(not original 11)")
    print("return 1 with const session bytes 136..267 replaced by packed66(fin_nonce)||BE66(s)")


if __name__ == "__main__":
    main()
