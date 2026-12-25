#!/usr/bin/env python3
"""Independent byte-layout model for secp521r1_musig_partial_sign aliasing.

Models p521/src/modules/musig/session_impl.h at pinned commit
5576d1da62415864b2046e0e208ad63f89d95258:
- session layout from p521_musig_session_save (L179-189):
  magic 0..3, fin_nonce 4..135, noncecoef 136..201, challenge 202..267,
  tweak_term 268..333, pre_ctx_hash 334..365, bound_ctx_hash 366..397
- L604 memset(partial_sig, 0, sizeof(*partial_sig)) (70 bytes)
- L627 secnonce_load, L633-636 keypair/cache/session load and pk check
- L645-650 cache-hash and bound-hash checks
- L659-663 s = k1 + noncecoef*k2 + challenge*mu*sk
- L664 p521_musig_partial_sig_save(partial_sig, &s); return 1
Places partial_sig at session->data + 136 in one 398-byte allocation, applies
the 70-byte clear, and checks the session_load predicates and computed s.
Pure standard-library Python; no upstream C code was compiled or executed.
"""

N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
MAGIC = bytes([0x9d, 0xed, 0xe9, 0x53])


def set_b66(b):
    v = int.from_bytes(b, "big")
    return v, int((v >> 512) != 0 or v >= N)


def main():
    # Build a 398-byte session with the expected layout and canonical fields.
    sess = bytearray(398)
    sess[0:4] = MAGIC
    sess[4:136] = bytes([0x11]) * 132          # fin_nonce x||y (y nonzero)
    sess[136:202] = (0x123456789abcdef123456789abcdef123456789abcdef).to_bytes(66, "big")  # noncecoef
    sess[202:268] = (0x1abcdef123456789abcdef123456789abcdef123456789abcdef).to_bytes(66, "big")  # challenge
    sess[268:334] = (0x7fedcba9876543210fedcba9876543210fedcba9876543).to_bytes(66, "big")  # tweak_term
    sess[334:366] = bytes([0x22]) * 32         # pre_ctx_hash
    sess[366:398] = bytes([0x33]) * 32         # bound_ctx_hash
    b_orig, ov_b = set_b66(bytes(sess[136:202]))
    e_orig, ov_e = set_b66(bytes(sess[202:268]))
    t_orig, ov_t = set_b66(bytes(sess[268:334]))
    print("original session scalars canonical (overflow 0):", ov_b == ov_e == ov_t == 0)
    print("original noncecoef nonzero:", b_orig != 0, " challenge nonzero:", e_orig != 0)

    # L604: memset(partial_sig, 0, 70) with partial_sig = session->data + 136.
    pub_off = 136
    sess[pub_off:pub_off + 70] = bytes(70)
    b2, ov_b2 = set_b66(bytes(sess[136:202]))
    e2, ov_e2 = set_b66(bytes(sess[202:268]))
    t2, ov_t2 = set_b66(bytes(sess[268:334]))
    y_nonzero = any(sess[70:136])
    print("after L604 clear at session+136:")
    print("  magic preserved:", bytes(sess[0:4]) == MAGIC,
          " fin_nonce y nonzero:", y_nonzero)
    print("  noncecoef after:", b2, "overflow:", ov_b2)
    print("  challenge after: top 4 bytes zero ->", bytes(sess[202:206]) == bytes(4),
          "overflow:", ov_e2, " nonzero:", e2 != 0)
    print("  tweak_term unchanged:", t2 == t_orig, " overflow:", ov_t2)
    print("  session pre/bound hashes untouched:",
          bytes(sess[334:366]) == bytes([0x22]) * 32 and bytes(sess[366:398]) == bytes([0x33]) * 32)
    print("  p521_musig_session_load would return 1:",
          bytes(sess[0:4]) == MAGIC and y_nonzero and ov_b2 == 0 and ov_e2 == 0 and ov_t2 == 0)

    # L658-663: s = k1 + noncecoef*k2 + challenge*mu*sk mod n.
    k1, k2, mu, sk = 0x333, 0x444, 0x111, 0x222
    s_orig = (k1 + b_orig * k2 + e_orig * mu * sk) % N
    s_after = (k1 + b2 * k2 + e2 * mu * sk) % N
    print("original s == after s:", s_orig == s_after)
    print("after clear s is k1 + challenge'*mu*sk, missing noncecoef*k2:", s_after == (k1 + e2 * mu * sk) % N)

    # L664 partial_sig_save writes 4-byte magic and BE66(s) into 136..205.
    out = bytearray(70)
    out[0:4] = bytes([0xeb, 0xfb, 0x1a, 0x52])
    out[4:70] = s_after.to_bytes(66, "big")
    sess[136:206] = out
    print("L664 writes partial_sig magic+s into session bytes 136..205 and returns 1;")
    print("  partial_sig reports success but does not match the caller's original session.")


if __name__ == "__main__":
    main()
