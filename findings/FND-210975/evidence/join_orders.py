#!/usr/bin/env python3
"""Toy model of three ways to join an EC part and a stateful hash-based part.

Written from scratch for this check. Nothing here is taken from the pinned note.

EC part:  Schnorr signatures in the prime-order subgroup of the RFC 3526
          2048-bit MODP group (q = (p-1)/2, g = 4). The signer draws a fresh
          nonce on every call, as a BIP 340 signer with randomness does.
          Encoding: (R, s) as fixed-length big-endian, so the part has one size.
HB part:  a stateful scheme standing in for SHRINCS: a Merkle tree of 8
          Lamport one-time keys over SHA-256. Signing at a given state is
          deterministic. A signature is index | auth path | Lamport signature.
          A second message signed at one index is what "reused state" means.

Orders:
  concat   : EC signs m, HB signs m.
  ec_first : EC signs m, HB signs m || EC signature  (the note's sequential).
  hb_first : HB signs m, EC signs m || HB signature  (the order in question).
"""
import hashlib, secrets, sys

H = lambda *a: hashlib.sha256(b"".join(a)).digest()

# ---- EC part: Schnorr in a prime-order group ------------------------------
P = int("FFFFFFFFFFFFFFFFC90FDAA22168C234C4C6628B80DC1CD129024E088A67CC74"
        "020BBEA63B139B22514A08798E3404DDEF9519B3CD3A431B302B0A6DF25F1437"
        "4FE1356D6D51C245E485B576625E7EC6F44C42E9A637ED6B0BFF5CB6F406B7ED"
        "EE386BFB5A899FA5AE9F24117C4B1FE649286651ECE45B3DC2007CB8A163BF05"
        "98DA48361C55D39A69163FA8FD24CF5F83655D23DCA3AD961C62F356208552BB"
        "9ED529077096966D670C354E4ABC9804F1746C08CA18217C32905E462E36CE3B"
        "E39E772C180E86039B2783A2EC07A28FB5C55DF06F4C52C9DE2BCBF695581718"
        "3995497CEA956AE515D2261898FA051015728E5A8AACAA68FFFFFFFFFFFFFFFF", 16)
Q = (P - 1) // 2
G = 4
LP = (P.bit_length() + 7) // 8
LQ = (Q.bit_length() + 7) // 8

def ec_keygen():
    d = secrets.randbelow(Q - 1) + 1
    return d, pow(G, d, P)

def ec_chal(Rb, X, msg):
    return int.from_bytes(H(b"chal", Rb, X.to_bytes(LP, "big"), msg), "big") % Q

def ec_sign(d, X, msg):
    k = secrets.randbelow(Q - 1) + 1          # fresh nonce every call
    Rb = pow(G, k, P).to_bytes(LP, "big")
    s = (k + ec_chal(Rb, X, msg) * d) % Q
    return Rb + s.to_bytes(LQ, "big")

def ec_verify(X, msg, sig):
    if len(sig) != LP + LQ:
        return False
    Rb, s = sig[:LP], int.from_bytes(sig[LP:], "big")
    R = int.from_bytes(Rb, "big")
    if not (0 < R < P) or s >= Q:
        return False
    return pow(G, s, P) == R * pow(X, ec_chal(Rb, X, msg), P) % P

# ---- HB part: Merkle tree of Lamport keys, stateful and deterministic -----
NLEAF = 8
class HB:
    def __init__(self, seed):
        self.seed = seed
        self.leaves = [self._pk(i) for i in range(NLEAF)]
        lvl, self.tree = self.leaves, [self.leaves]
        while len(lvl) > 1:
            lvl = [H(b"node", lvl[j], lvl[j + 1]) for j in range(0, len(lvl), 2)]
            self.tree.append(lvl)
        self.root = lvl[0]
        self.used = {}                      # index -> set of messages signed

    def _sk(self, i, j, b):
        return H(b"sk", self.seed, bytes([i, j, b]))

    def _pk(self, i):
        return H(b"leaf", *[H(self._sk(i, j, b)) for j in range(256) for b in (0, 1)])

    def sign(self, msg, i):
        self.used.setdefault(i, set()).add(H(msg))
        d = H(b"msg", msg)
        bits = [(d[j // 8] >> (7 - j % 8)) & 1 for j in range(256)]
        lam = b"".join(self._sk(i, j, bits[j]) for j in range(256))
        other = b"".join(H(self._sk(i, j, 1 - bits[j])) for j in range(256))
        path, k = b"", i
        for lvl in self.tree[:-1]:
            path += lvl[k ^ 1]
            k >>= 1
        return bytes([i]) + path + lam + other

    def reused(self):
        return sorted(i for i, ms in self.used.items() if len(ms) > 1)

def hb_verify(root, msg, sig):
    if len(sig) != 1 + 32 * 3 + 32 * 512:
        return False
    i, path, lam, other = sig[0], sig[1:97], sig[97:97 + 8192], sig[97 + 8192:]
    if i >= NLEAF:
        return False
    d = H(b"msg", msg)
    bits = [(d[j // 8] >> (7 - j % 8)) & 1 for j in range(256)]
    parts = []
    for j in range(256):
        a = H(lam[32 * j:32 * j + 32]); b = other[32 * j:32 * j + 32]
        parts += [a, b] if bits[j] == 0 else [b, a]
    node, k = H(b"leaf", *parts), i
    for t in range(3):
        sib = path[32 * t:32 * t + 32]
        node = H(b"node", node, sib) if k % 2 == 0 else H(b"node", sib, node)
        k >>= 1
    return node == root

# ---- joining ---------------------------------------------------------------
def sign(order, m, ec, hb, state):
    d, X = ec
    if order == "concat":
        return ec_sign(d, X, m), hb.sign(m, state)
    if order == "ec_first":
        e = ec_sign(d, X, m)
        return e, hb.sign(m + e, state)
    if order == "hb_first":
        h = hb.sign(m, state)
        return ec_sign(d, X, m + h), h

def verify(order, m, X, root, sig):
    e, h = sig
    if order == "concat":
        return ec_verify(X, m, e) and hb_verify(root, m, h)
    if order == "ec_first":
        return ec_verify(X, m, e) and hb_verify(root, m + e, h)
    if order == "hb_first":
        return hb_verify(root, m, h) and ec_verify(X, m + h, e)

def run():
    out = []
    m = H(b"sighash of one input")
    for order in ("concat", "ec_first", "hb_first"):
        ec = ec_keygen(); hb = HB(secrets.token_bytes(32)); X = ec[1]
        sig = sign(order, m, ec, hb, 0)
        ok = verify(order, m, X, hb.root, sig)
        # (a) holder of the EC key alone re-signs its part with a fresh nonce
        e, h = sig
        if order == "concat":
            e2 = ec_sign(ec[0], X, m)
        elif order == "ec_first":
            e2 = ec_sign(ec[0], X, m)
        else:
            e2 = ec_sign(ec[0], X, m + h)
        a = verify(order, m, X, hb.root, (e2, h))
        # (b) holder of the HB key alone puts in a different valid HB part
        #     (another leaf; on SHRINCS this could be a larger stateless one)
        msg_hb = m if order in ("concat", "hb_first") else m + e
        h2 = hb.sign(msg_hb, 5)
        b = verify(order, m, X, hb.root, (e, h2))
        # (c) interrupted signer retries the same sighash from the same state
        hb_r = HB(secrets.token_bytes(32))
        s1 = sign(order, m, ec, hb_r, 1)
        s2 = sign(order, m, ec, hb_r, 1)
        retry_reuse = hb_r.reused()
        same_hb = s1[1] == s2[1]
        # (d) two hybrids (different EC keys) with one HB key in one script:
        #     can one HB signature serve both without reusing a state?
        ec2 = ec_keygen(); hb_s = HB(secrets.token_bytes(32))
        if order == "ec_first":
            share = "no: the HB part signs each EC signature"
        else:
            hsig = hb_s.sign(m, 2)
            if order == "concat":
                pair = (ec_sign(ec[0], ec[1], m), hsig), (ec_sign(ec2[0], ec2[1], m), hsig)
            else:
                pair = (ec_sign(ec[0], ec[1], m + hsig), hsig), (ec_sign(ec2[0], ec2[1], m + hsig), hsig)
            both = verify(order, m, ec[1], hb_s.root, pair[0]) and verify(order, m, ec2[1], hb_s.root, pair[1])
            share = f"yes (both verify: {both}; states reused: {hb_s.reused()})"
        # (e) can the HB part be made before the EC part is final (adaptor)?
        adaptor = "yes" if order in ("concat", "hb_first") else "no: HB needs the final EC signature"
        out.append((order, ok, a, b, same_hb, retry_reuse, share, adaptor, len(e), len(e2)))
    return out

if __name__ == "__main__":
    for (order, ok, a, b, same_hb, rr, share, adaptor, le, le2) in run():
        print(f"== {order}")
        print(f"  honest hybrid verifies:                       {ok}")
        print(f"  EC key alone, fresh EC part accepted:         {a}  (EC part {le} -> {le2} bytes)")
        print(f"  HB key alone, other HB part accepted:         {b}")
        print(f"  retry from same state: HB part identical:     {same_hb}; reused states: {rr}")
        print(f"  one HB signature shared by two hybrids:       {share}")
        print(f"  HB part can be made before EC part is final:  {adaptor}")
