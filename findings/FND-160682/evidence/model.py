#!/usr/bin/env python3
"""Independent byte-range model for secp521r1_musig_nonce_process overlap.

No upstream C code or contributor harness is compiled or run.  Follows
p521/src/modules/musig/session_impl.h at commit
5576d1da62415864b2046e0e208ad63f89d95258:
  L518-580 secp521r1_musig_nonce_process
  L528 memset(session, 0, sizeof(*session)) (398 bytes)
  L553 binding hash write_frame(msg, msglen)
  L573 p521_schnorr_challenge(..., msg, msglen)
  L576 p521_musig_ctx_hash(..., msg, msglen, 1)
and p521_shake256_v4 framing in p521/src/shake256_impl.h L122-147.
"""
import hashlib, struct

SESSION_BYTES = 398

def be64(n):
    return struct.pack('>Q', n)

def frame(data):
    return be64(len(data)) + data

def binding_bytes(u, v, q, msg):
    # p521_shake256_v4_init("musig/binding", 13, 66) then write_frame u, v, q, msg
    out = b''
    out += frame(b'libp521/v4')
    out += frame(b'SHAKE256')
    out += frame(b'musig/binding')
    out += be64(66)
    out += frame(u) + frame(v) + frame(q) + frame(msg)
    return out

def binding_coef(u, v, q, msg):
    return hashlib.shake_256(binding_bytes(u, v, q, msg)).digest(66)

def main():
    msg0 = b'0123456789abcdef0123456789abcdef'  # 32-byte message
    buf = bytearray(SESSION_BYTES + 32)
    buf[0:32] = msg0  # msg at offset 0 inside the session object
    print('== session at offset 0 (398 bytes); msg at offset 0, msglen 32')
    print('message before clear:', bytes(buf[0:32]) == msg0)
    buf[0:SESSION_BYTES] = bytes(SESSION_BYTES)  # L528 memset(session, 0, 398)
    msg_after = bytes(buf[0:32])
    print('message after clear == 0x00^32:', msg_after == bytes(32))
    print('message changed:', msg_after != msg0)
    u = bytes([0x11]) * 66
    v = bytes([0x22]) * 66
    q = bytes([0x33]) * 66
    b0 = binding_coef(u, v, q, msg0)
    b1 = binding_coef(u, v, q, msg_after)
    print('binding coefficient changed:', b0 != b1)
    print('b0:', b0.hex()[:32], '...')
    print('b1:', b1.hex()[:32], '...')
    # any msg start k in 0..397 with msglen>0 has at least one byte cleared
    for k in (0, 100, 397):
        b = bytearray(SESSION_BYTES + 64)
        b[k:k+32] = msg0
        b[0:SESSION_BYTES] = bytes(SESSION_BYTES)
        changed = bytes(b[k:k+32]) != msg0
        print(f'msg start k={k}: changed={changed} surviving_bytes={sum(1 for x in b[k:k+32] if x)}')

if __name__ == '__main__':
    main()
