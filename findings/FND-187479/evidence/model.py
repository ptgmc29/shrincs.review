#!/usr/bin/env python3
"""Byte-layout model for FND-187479 (musig_nonce_gen session_secrand32/pubnonce overlap).

Purely a model of the pinned C control flow and byte offsets; no upstream code is run.
Layouts taken from p521/include/secp521r1_musig.h and p521/src/modules/musig/session_impl.h
at commit 5576d1da62415864b2046e0e208ad63f89d95258.
"""
import hashlib
import struct

SECNONCE_BYTES = 317
PUBNONCE_BYTES = 268
POINT_BYTES = 132  # BE66(x) || BE66(y), p521_ge_to_bytes


def u64be(n):
    return struct.pack(">Q", n)


def frame(b):
    return u64be(len(b)) + b


def v4_prefix(tag, outlen):
    return (frame(b"libp521/v4") + frame(b"SHAKE256") + frame(tag) + u64be(outlen))


def early_nonce(tag, rand32, seckey66, pk_enc66):
    st = v4_prefix(tag, 66) + frame(rand32) + frame(seckey66) + frame(pk_enc66)
    return hashlib.shake_256(st).digest(66)


def main():
    # One 282-byte caller allocation: pubnonce at offset 0 (268 bytes) and the
    # last 14 bytes of the 32-byte session_secrand32 buffer beyond its end.
    buf = bytearray(282)
    pubnonce = memoryview(buf)[0:PUBNONCE_BYTES]
    rand_off = 250
    buf[rand_off:rand_off + 32] = b"\x42" * 32

    print("entry: pubnonce @0..267, session_secrand32 = buf+250 (250..281)")
    print("initial session_secrand32 all nonzero:", all(buf[rand_off:rand_off + 32]))
    print("initial pubnonce magic bytes 0..3:", bytes(pubnonce[0:4]).hex())

    # session_impl.h L342-343: memset(pubnonce, 0, sizeof(*pubnonce))
    pubnonce[:] = b"\x00" * PUBNONCE_BYTES
    rand_after_entry = bytes(buf[rand_off:rand_off + 32])
    print("after L343 memset(pubnonce,0,268):")
    print("  zeroed bytes inside pubnonce 250..267:", all(b == 0 for b in rand_after_entry[:18]))
    print("  surviving bytes 268..281 nonzero:", all(b != 0 for b in rand_after_entry[18:]))
    print("  L352 is_zero_array(session_secrand32,32) ->", not any(rand_after_entry))
    print("  L355 returns 0 only if zero_array is true; nonzero tail => proceeds")

    # L375-404: early-mode derivation (keyagg_cache == NULL, msg == NULL) with
    # placeholder canonical seckey=1 and a fixed 66-byte pk_enc for layout check.
    seckey = b"\x00" * 65 + b"\x01"
    pk_enc = b"\x02" + b"\x11" * 65
    k1 = early_nonce(b"musig/early/nonce1", rand_after_entry, seckey, pk_enc)
    k2 = early_nonce(b"musig/early/nonce2", rand_after_entry, seckey, pk_enc)
    print("  derived k1 nonzero:", any(k1), " k2 nonzero:", any(k2))

    # L424 p521_musig_pubnonce_save: magic at 0..3 and two 132-byte points.
    # Use 0xAA filler for point bytes to model a saved non-degenerate nonce.
    pubnonce[0:4] = bytes.fromhex("f57a3d52")
    pubnonce[4:PUBNONCE_BYTES] = b"\xaa" * (PUBNONCE_BYTES - 4)
    y2_tail_before = bytes(pubnonce[250:268])
    print("after L424 save: pubnonce[250:268] before L426:", y2_tail_before.hex()[:16] + "...")

    # L426 secp256k1_memclear_explicit(session_secrand32, 32)
    buf[rand_off:rand_off + 32] = b"\x00" * 32
    print("after L426 memclear(buf+250,32):")
    print("  pubnonce[250:268] all zero:", all(b == 0 for b in pubnonce[250:268]))
    print("  pubnonce[268:282] all zero:", all(b == 0 for b in buf[268:282]))
    # Layout: magic 0..3, R1 4..135 (x 4..69, y 70..135), R2 136..267 (x 136..201, y 202..267).
    print("  zeroed range 250..267 is R2.y bytes 48..65 (last 18 of 66):",
          all(b == 0 for b in pubnonce[250:268]) and all(b == 0 for b in buf[250:268]))
    print("  first point and R2.x unchanged:", all(b == 0xaa for b in pubnonce[4:202]))
    print("  return value ok=1 if both k nonzero; L440 returns 1")
    print("  session_secrand32 bytes 250..281 all zero:", all(b == 0 for b in buf[250:282]))


if __name__ == "__main__":
    main()
