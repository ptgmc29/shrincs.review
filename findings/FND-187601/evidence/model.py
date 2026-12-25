#!/usr/bin/env python3
"""Byte-layout model for FND-187601 (musig_nonce_gen session_secrand32/msg overlap).

Models the pinned C control flow and SHAKE256 v4 frames without running upstream code.
Layouts from session_impl.h and secp521r1_musig.h at 5576d1da62415864b2046e0e208ad63f89d95258.
"""
import hashlib
import struct


def u64be(n):
    return struct.pack(">Q", n)


def frame(b):
    return u64be(len(b)) + b


def v4_prefix(tag, outlen):
    return frame(b"libp521/v4") + frame(b"SHAKE256") + frame(tag) + u64be(outlen)


def bound_nonce(tag, rand32, seckey66, pk_enc66, pks_hash64, q_enc66, msg):
    st = (v4_prefix(tag, 66) + frame(rand32) + frame(seckey66) + frame(pk_enc66)
          + frame(pks_hash64) + frame(q_enc66) + frame(msg))
    return hashlib.shake_256(st).digest(66)


def main():
    msg = bytearray(b"\x55" * 32)
    print("initial msg[0:32] all 0x55:", all(b == 0x55 for b in msg))
    # session_secrand32 = msg; L352 is_zero_array(session_secrand32, 32)
    print("L352 is_zero_array(msg,32) ->", not any(msg))
    print("L355 does not return 0; derivation proceeds in bound mode")
    seckey = b"\x00" * 65 + b"\x01"
    pk_enc = b"\x02" + b"\x11" * 65
    pks_hash = b"\x33" * 64
    q_enc = b"\x02" + b"\x22" * 65
    k1 = bound_nonce(b"musig/nonce1", bytes(msg), seckey, pk_enc, pks_hash, q_enc, bytes(msg))
    k2 = bound_nonce(b"musig/nonce2", bytes(msg), seckey, pk_enc, pks_hash, q_enc, bytes(msg))
    print("derived k1 nonzero:", any(k1), "k2 nonzero:", any(k2))
    print("bound_ctx_hash reads original msg bytes 0x55 before L426")
    # L426 secp256k1_memclear_explicit(session_secrand32, 32) == msg
    msg[:] = b"\x00" * 32
    print("after L426 msg[0:32] all zero:", all(b == 0 for b in msg))
    print("L440 returns 1 with the caller's 32-byte message buffer zeroed")


if __name__ == "__main__":
    main()
