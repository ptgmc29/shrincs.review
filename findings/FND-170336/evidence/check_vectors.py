#!/usr/bin/env python3
import json, hashlib
P = (1 << 521) - 1
N = int('01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409', 16)
B = int('0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef1' '09e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b50' '3f00', 16)
GX = int('00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d' '3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5' 'bd66', 16)
GY = int('011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e' '662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd1' '6650', 16)
G = (GX, GY)

def add(P1, P2):
    if P1 is None: return P2
    if P2 is None: return P1
    x1,y1 = P1; x2,y2 = P2
    if x1 == x2 and (y1 + y2) % P == 0: return None
    if P1 == P2:
        lam = (3*x1*x1 - 3) * pow(2*y1 % P, P-2, P) % P
    else:
        lam = (y2-y1) * pow((x2-x1) % P, P-2, P) % P
    x3 = (lam*lam - x1 - x2) % P
    y3 = (lam*(x1-x3) - y1) % P
    return (x3, y3)

def mul(k, Pt):
    R = None
    while k:
        if k & 1: R = add(R, Pt)
        Pt = add(Pt, Pt)
        k >>= 1
    return R

def neg(Pt): return None if Pt is None else (Pt[0], (-Pt[1]) % P)

def lift_x(x, reduce_first=False):
    if reduce_first: x %= P
    if not (0 <= x < P): return None
    rhs = (x*x*x - 3*x + B) % P
    y = pow(rhs, (P+1)//4, P)
    if (y*y - rhs) % P: return None
    if y & 1: y = P - y
    return (x, y)

def challenge(r_bytes, pk_bytes, msg):
    th = hashlib.sha512(b'P521Schnorr/challenge').digest()
    return int.from_bytes(hashlib.sha512(th + th + r_bytes + pk_bytes + msg).digest(), 'big')

def verify(msg, sig, pk_bytes, mode='node'):
    if len(pk_bytes) != 66 or len(sig) != 132: return False
    if mode == 'reduce_key':
        Ppt = lift_x(int.from_bytes(pk_bytes, 'big'), reduce_first=True)
    else:
        if pk_bytes[0] > 1 or pk_bytes == b'\x01' + b'\xff'*65: return False
        Ppt = lift_x(int.from_bytes(pk_bytes, 'big'))
    if Ppt is None: return False
    r_bytes = sig[:66]; s_bytes = sig[66:]
    if int.from_bytes(r_bytes, 'big') == P:  # node: all ones rejected; reducers accept as 0
        pass
    s = int.from_bytes(s_bytes, 'big')
    if s >= N: return False
    if mode in ('node', 'reduce_key'):
        r = int.from_bytes(r_bytes, 'big')
        if r >= P: return False
    elif mode == 'reduce_r_raw':
        r = int.from_bytes(r_bytes, 'big') % P
    elif mode == 'reduce_r_canon_hash':
        r = int.from_bytes(r_bytes, 'big') % P
        # challenge over canonical r bytes if this mode
    elif mode == 'reduce_r_rehash':
        r = int.from_bytes(r_bytes, 'big') % P
    e = challenge(r_bytes if mode != 'reduce_r_canon_hash' else r.to_bytes(66, 'big'), pk_bytes, msg)
    R = add(mul(s, G), mul(e, neg(Ppt)))
    if R is None or R[1] & 1: return False
    if mode in ('node', 'reduce_key'):
        return R[0] == r
    if mode == 'reduce_r_raw':
        return R[0] == r
    if mode == 'reduce_r_canon_hash':
        return R[0] == r
    if mode == 'reduce_r_rehash':
        return R[0] == r

if __name__ == '__main__':
    import sys, json
    vec_path = sys.argv[1] if len(sys.argv) > 1 else 'src/test/data/p521_schnorr_vectors.json'
    vecs = json.load(open(vec_path))
    valid = sum(1 for v in vecs if v['valid'])
    mism = sum(1 for v in vecs if verify(bytes.fromhex(v['msg']), bytes.fromhex(v['sig']), bytes.fromhex(v['pubkey']), 'node') != v['valid'])
    print('rows', len(vecs), 'valid', valid, 'mismatches', mism)
    for mode in ('reduce_r_raw', 'reduce_r_canon_hash', 'reduce_key'):
        hits = [i for i, v in enumerate(vecs) if not v['valid'] and verify(bytes.fromhex(v['msg']), bytes.fromhex(v['sig']), bytes.fromhex(v['pubkey']), mode)]
        print(mode, 'accepts invalid rows:', hits)
