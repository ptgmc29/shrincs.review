#!/usr/bin/env python3
"""Independent model for secp521r1_musig_nonce_gen_counter clear-before-read.

Uses only Python stdlib (hashlib). Reproduces the libp521/v4 SHAKE256 frame
shape from p521/src/shake256_impl.h and the early-reserved MuSig2 nonce path
from p521/src/modules/musig/session_impl.h, then compares the result when a
32-byte extra_input32 sits inside the 317-byte secnonce object that line 454
clears with memset.
"""
import hashlib

P = (1 << 521) - 1
# Little-endian 64-bit limbs from p521/src/curves/secp521r1.h:62.
_N_LIMBS = [0xbb6fb71e91386409, 0x3bb5c9b8899c47ae, 0x7fcc0148f709a5d0,
            0x51868783bf2f966b, 0xfffffffffffffffa, 0xffffffffffffffff,
            0xffffffffffffffff, 0xffffffffffffffff, 0x00000000000001ff]
N = sum(limb << (64 * i) for i, limb in enumerate(_N_LIMBS))
GX = int('00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66', 16)
GY = int('011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650', 16)
B = int('0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00', 16)


def on_curve(x, y):
    return (y * y - (x * x * x - 3 * x + B)) % P == 0


assert on_curve(GX, GY)


def pt_add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    x1, y1 = a
    x2, y2 = b
    if x1 == x2:
        if (y1 + y2) % P == 0:
            return None
        lam = (3 * x1 * x1 - 3) * pow(2 * y1, P - 2, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, P - 2, P) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def pt_mul(k, a):
    r = None
    q = a
    while k:
        if k & 1:
            r = pt_add(r, q)
        q = pt_add(q, q)
        k >>= 1
    return r


def be64(v):
    return v.to_bytes(8, 'big')


def frame(data):
    return be64(len(data)) + data


def v4_hash(tag, out_len, frames):
    buf = frame(b'libp521/v4') + frame(b'SHAKE256') + frame(tag) + be64(out_len)
    for f in frames:
        buf += frame(f)
    return hashlib.shake_256(buf).digest(out_len)


def b66(v):
    return int(v).to_bytes(66, 'big')


def packed66(pt):
    x, y = pt
    out = bytearray(b66(x))
    if y & 1:
        out[0] |= 0x80
    return bytes(out)


def counter_rand(sk_bytes, cnt, extra):
    return v4_hash(b'musig/counter/rand', 32, [be64(cnt), sk_bytes, extra])


def early_nonce_k(rand32, sk_bytes, pk_enc):
    k = []
    for i in (0, 1):
        tag = b'musig/early/nonce1' if i == 0 else b'musig/early/nonce2'
        buf = v4_hash(tag, 66, [rand32, sk_bytes, pk_enc])
        k.append(int.from_bytes(buf, 'big') % N)
    return k


def secnonce_mac(prefix301):
    return v4_hash(b'musig/secnonce-mac', 16, [prefix301])


def build_outputs(rand32, sk_bytes, pk_pt):
    k = early_nonce_k(rand32, sk_bytes, packed66(pk_pt))
    assert all(kv != 0 for kv in k)
    pk_bytes = b66(pk_pt[0]) + b66(pk_pt[1])
    prefix = b'\x22\x0e\xdc\x53' + b66(k[0]) + b66(k[1]) + pk_bytes + b'\x00' + b'\x00' * 32
    assert len(prefix) == 301
    secnonce = prefix + secnonce_mac(prefix)
    assert len(secnonce) == 317
    r1 = pt_mul(k[0], (GX, GY))
    r2 = pt_mul(k[1], (GX, GY))
    assert r1 is not None and r2 is not None
    pubnonce = (b'\xf5\x7a\x3d\x52' + b66(r1[0]) + b66(r1[1]) +
                b66(r2[0]) + b66(r2[1]))
    assert len(pubnonce) == 268
    return k, secnonce, pubnonce, (r1, r2)


def main():
    d = 1
    sk_bytes = b66(d)
    pk_pt = (GX, GY)
    assert pt_mul(d, (GX, GY)) == pk_pt
    cnt = 7
    aux = bytes.fromhex('42' * 32)

    # 317-byte secnonce workspace with extra_input32 at offset 280..311.
    buf = bytearray(317)
    off = 280
    buf[off:off + 32] = aux
    extra_before = bytes(buf[off:off + 32])
    buf[:317] = b'\x00' * 317  # session_impl.h:454 memset(secnonce, 0, 317)
    extra_after = bytes(buf[off:off + 32])
    assert extra_before == aux and extra_after == b'\x00' * 32

    rand_intended = counter_rand(sk_bytes, cnt, aux)
    rand_actual = counter_rand(sk_bytes, cnt, extra_after)
    assert rand_intended != rand_actual

    k_int, sec_int, pub_int, r_int = build_outputs(rand_intended, sk_bytes, pk_pt)
    k_act, sec_act, pub_act, r_act = build_outputs(rand_actual, sk_bytes, pk_pt)
    assert k_int != k_act and sec_int != sec_act and pub_int != pub_act

    print('P=2^521-1 on_curve(G)=', on_curve(*pk_pt))
    print('n=', hex(N))
    print('workspace_len=317 extra_offset=%d' % off)
    print('extra_before=', extra_before.hex())
    print('extra_after =', extra_after.hex())
    print('rand_intended=', rand_intended.hex())
    print('rand_actual  =', rand_actual.hex())
    print('rand_differs=', rand_intended != rand_actual)
    print('k1_intended=', hex(k_int[0]))
    print('k1_actual  =', hex(k_act[0]))
    print('k2_intended=', hex(k_int[1]))
    print('k2_actual  =', hex(k_act[1]))
    print('secnonce_bytes_differ=', sec_int != sec_act)
    print('pubnonce_bytes_differ=', pub_int != pub_act)
    print('secnonce_sha256_intended=', hashlib.sha256(sec_int).hexdigest())
    print('secnonce_sha256_actual  =', hashlib.sha256(sec_act).hexdigest())
    print('pubnonce_sha256_intended=', hashlib.sha256(pub_int).hexdigest())
    print('pubnonce_sha256_actual  =', hashlib.sha256(pub_act).hexdigest())
    print('return_1_conditions: keypair d=1 valid, pubkey=G valid, k1/k2 nonzero ->',
          all(kv != 0 for kv in k_act))


if __name__ == '__main__':
    main()
