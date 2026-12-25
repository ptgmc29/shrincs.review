#!/usr/bin/env python3
"""Byte-layout model for secp521r1_musig_nonce_gen_counter output-clear aliasing of keypair.

Pinned source (static reading, commit 5576d1da62415864b2046e0e208ad63f89d95258):
- p521/src/modules/musig/session_impl.h L454: memset(secnonce, 0, 317).
- session_impl.h L456: memset(pubnonce, 0, 268).
- session_impl.h L461: secp521r1_keypair_load(ctx, &sk, &pk, keypair).
- p521/src/modules/extrakeys/main_impl.h L19: copies keypair->data[66..197]
  into pub, then L22 calls secp521r1_pubkey_load.
- p521/src/p521_impl.h L262-272: pubkey_load ARG_CHECK(0) when y is zero.

This script models only the byte layouts and the clear; it does not run C.
"""
SECNONCE_LEN = 317
PUBNONCE_LEN = 268
KEYPAIR_LEN = 198


def show(name, clear_len):
    buf = bytearray(KEYPAIR_LEN)
    buf[0:66] = b'\x01' + b'\x00' * 65          # secret half
    buf[66:132] = b'\x02' + b'\x00' * 65        # public x
    buf[132:198] = b'\x03' + b'\x00' * 65       # public y
    print('%s output placed at the keypair address:' % name)
    print('  before: secret[0]=%02x x[0]=%02x y[0]=%02x'
          % (buf[0], buf[66], buf[132]))
    buf[0:min(clear_len, KEYPAIR_LEN)] = b'\x00' * min(clear_len, KEYPAIR_LEN)
    y_zero = all(b == 0 for b in buf[132:198])
    print('  after %d-byte output clear: keypair all zero=%s y all zero=%s -> p521_impl.h L266 fe_is_zero(y)=%s -> L267 ARG_CHECK(0) fails'
          % (clear_len, all(b == 0 for b in buf), y_zero, y_zero))


show('secnonce', SECNONCE_LEN)
show('pubnonce', PUBNONCE_LEN)
print('sizeof secnonce = %d and pubnonce = %d both cover the %d-byte keypair at offset 0'
      % (SECNONCE_LEN, PUBNONCE_LEN, KEYPAIR_LEN))
