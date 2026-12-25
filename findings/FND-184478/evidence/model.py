#!/usr/bin/env python3
"""Byte-layout model for secp521r1_musig_partial_sign secnonce scrub aliasing.

Pinned source (static reading, commit 5576d1da62415864b2046e0e208ad63f89d95258):
- p521/src/modules/musig/session_impl.h L599-601: copy secnonce, memclear
  sizeof(*secnonce) = 317 bytes, CHECKMEM_DEFINE.
- L633-636: keypair_load || keyagg_cache_load || session_load || ge_eq.
- p521/src/modules/musig/keyagg_impl.h L33: ARG_CHECK(magic memcmp == 0).
- session_impl.h L195: ARG_CHECK(session magic memcmp == 0).
- p521/src/p521_impl.h L262-273: pubkey_load ARG_CHECK(0) when y parsed fails
  or fe_is_zero(y).

This script models only the byte layouts and the clear; it does not run C.
"""
SECNONCE_LEN = 317
CACHE_LEN = 398
SESSION_LEN = 398
KEYPAIR_LEN = 198
CACHE_MAGIC = bytes([0xf4, 0xad, 0xbb, 0x52])
SESSION_MAGIC = bytes([0x9d, 0xed, 0xe9, 0x53])

def show(name, clear_len=SECNONCE_LEN):
    if name == 'keyagg_cache':
        buf = bytearray(CACHE_LEN)
        buf[0:4] = CACHE_MAGIC
        buf[4] = 0   # pk.x non-zero marker not needed for magic check
        buf[100] = 7  # some pk.y byte, below 2^521 in top byte
        print('cache placed at secnonce address:')
        print('  before: magic', buf[0:4].hex())
        buf[0:clear_len] = b'\x00' * clear_len
        print('  after %d-byte clear: magic %s -> magic match %s -> keyagg_impl.h L33 ARG_CHECK(0) fails'
              % (clear_len, buf[0:4].hex(), bytes(buf[0:4]) == CACHE_MAGIC))
    elif name == 'session':
        buf = bytearray(SESSION_LEN)
        buf[0:4] = SESSION_MAGIC
        print('session placed at secnonce address:')
        print('  before: magic', buf[0:4].hex())
        buf[0:clear_len] = b'\x00' * clear_len
        print('  after %d-byte clear: magic %s -> magic match %s -> session_impl.h L195 ARG_CHECK(0) fails'
              % (clear_len, buf[0:4].hex(), bytes(buf[0:4]) == SESSION_MAGIC))
    elif name == 'keypair':
        buf = bytearray(KEYPAIR_LEN)
        # secret half bytes 0..65, public half bytes 66..197
        buf[66:198] = b'\x11' * 132
        buf[66 + 66 + 65] = 0  # top byte of y below 2^521
        print('keypair placed at secnonce address:')
        print('  before: public half y bytes nonzero, sample y[0]=%02x' % buf[66 + 66])
        buf[0:clear_len] = b'\x00' * clear_len
        y_zero = all(b == 0 for b in buf[66 + 66:66 + 132])
        print('  after %d-byte clear: secret half all zero, public half all zero=%s -> pubkey_load fe_is_zero(y) true -> p521_impl.h L268 ARG_CHECK(0) fails'
              % (clear_len, y_zero))

for n in ('keyagg_cache', 'session', 'keypair'):
    show(n)
print('sizeof secnonce = 317 >= max(398? no), clears bytes 0..316 of the shared allocation:')
print('  cache magic 0..3 zeroed, session magic 0..3 zeroed, keypair 0..197 zeroed')
