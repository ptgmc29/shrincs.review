#!/usr/bin/env python3
"""Byte-layout model for secp521r1_musig_nonce_gen output-clear aliasing of pubkey.

Pinned source (static reading, commit 5576d1da62415864b2046e0e208ad63f89d95258):
- p521/src/modules/musig/session_impl.h L341: memset(secnonce, 0, 317).
- session_impl.h L343: memset(pubnonce, 0, 268).
- session_impl.h L360: secp521r1_pubkey_load(ctx, &pk, pubkey).
- p521/src/p521_impl.h L262-272: pubkey_load parses x and y, then ARG_CHECK(0)
  when either parse fails or p521_fe_is_zero(&y) is true.

This script models only the byte layouts and the clear; it does not run C.
"""
SECNONCE_LEN = 317
PUBNONCE_LEN = 268
PUBKEY_LEN = 132


def show(name, clear_len):
    buf = bytearray(PUBKEY_LEN)
    buf[0:66] = b'\x01' + b'\x00' * 65
    buf[66:132] = b'\x02' + b'\x00' * 65
    print('%s output placed at the pubkey address:' % name)
    print('  before: x[0]=%02x y[0]=%02x' % (buf[0], buf[66]))
    buf[0:min(clear_len, PUBKEY_LEN)] = b'\x00' * min(clear_len, PUBKEY_LEN)
    y_zero = all(b == 0 for b in buf[66:132])
    print('  after %d-byte output clear: x all zero=%s y all zero=%s -> p521_impl.h L266 fe_is_zero(y)=%s -> L267 ARG_CHECK(0) fails'
          % (clear_len, all(b == 0 for b in buf[0:66]), y_zero, y_zero))


show('secnonce', SECNONCE_LEN)
show('pubnonce', PUBNONCE_LEN)
print('sizeof secnonce = %d and pubnonce = %d both cover the %d-byte pubkey at offset 0'
      % (SECNONCE_LEN, PUBNONCE_LEN, PUBKEY_LEN))
