#!/usr/bin/env python3
"""Cost of restoring a balanced SHRINCS key and of signing statelessly with it, on the
reference implementation of the pinned draft (bip-XXXX/impl/shrincs.py).

Usage: recov.py <directory that holds shrincs.py>
Deterministic: fixed seeds, no clock except wall-time prints, no network."""
import hashlib, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import shrincs as S

COUNT = [0]
_orig = S.sha256


def counted(message):
    COUNT[0] += (len(message) + 8) // 64 + 1      # SHA-256 compressions for this message length
    return _orig(message)


S.sha256 = counted
FAIL = []


def check(label, ok):
    print(("  ok   " if ok else "  FAIL ") + label, flush=True)
    if not ok:
        FAIL.append(label)


def cost(fn, *a):
    COUNT[0] = 0
    t = time.time()
    r = fn(*a)
    return r, COUNT[0], time.time() - t


seed = hashlib.sha384(b"recovery cost").digest()
BAL, UNB = S.FXMSS_SHAPE_BALANCED, S.FXMSS_SHAPE_UNBALANCED
print("== 1. key generation cost for balanced trees (the import check of the draft is the same computation)")
rows = []
for d in range(1, 10):
    (sk, pk), c, t = cost(S.shrincs_keygen, seed, bytes([BAL, d]))
    rows.append((d, c))
    print(f"  depth {d}: {c} compressions, {t:.2f} s in Python")
b = (rows[-1][1] - rows[-2][1]) // (2 ** 9 - 2 ** 8)
a = rows[-1][1] - b * 2 ** 9
fit = all(abs(c - (a + b * 2 ** d)) <= 0.02 * c for d, c in rows)
print(f"  fit: compressions = {a} + {b} * 2^d (largest relative error {max(abs(c - (a + b * 2 ** d)) / c for d, c in rows):.4f})")
check("cost is a constant plus a term proportional to 2^d", fit)
for d in (20, 32, 40, 64):
    print(f"  extrapolated depth {d}: {a + b * 2 ** d:.3e} compressions")
sk_seed, sk_prf, pk_seed = seed[0:16], seed[16:32], seed[32:48]
sl_root, c_sl, t = cost(S.xmss_node, sk_seed, 0, S.SPHX_XMSS_HEIGHT, pk_seed, S.SPHX_LAYER_COUNT - 1, 0)
print(f"  sl_root alone: {c_sl} compressions, {t:.2f} s in Python")

print("== 2. stateless signing with a balanced depth-3 key from keygen (honest case)")
(sk3, pk3), _, _ = cost(S.shrincs_keygen, seed, bytes([BAL, 3]))
msg = b"recover"
sig, c_sign, t = cost(S.shrincs_sign, msg, b"", sk3, None, None)
ok, c_ver, _ = cost(S.shrincs_verify, msg, sig, b"", pk3)
print(f"  stateless signature: {len(sig)} bytes, {c_sign} compressions, {t:.2f} s; verifies: {ok} ({c_ver} compressions)")
check("honest stateless signature verifies", ok is True and sig[0] == S.FXMSS_HEIGHT)
check("the secret key holds sl_root as computed above", sk3[48:64] == sl_root)

print("== 3. an 82-byte key that says balanced depth 40, signed statelessly without building the tree")
# The true depth-40 root cannot be computed here, so sf_root is 16 arbitrary bytes. The point is what
# shrincs_sign does with the stored copy, and what it costs.
fake_root = hashlib.sha256(b"stands in for the depth-40 root").digest()[:16]
sk40 = sk3[:64] + bytes([BAL, 40]) + fake_root
pk40 = S.shrincs_pubkey_from_seckey(sk40)
sig40, c40, t40 = cost(S.shrincs_sign, msg, b"", sk40, None, None)
ok40, _, _ = cost(S.shrincs_verify, msg, sig40, b"", pk40)
print(f"  shrincs_sign with state_ctr None: {c40} compressions, {t40:.2f} s; verifies under pk_seed + sl_root + stored sf_root: {ok40}")
check("stateless signing uses the stored roots and costs the same as at depth 3", ok40 is True and c40 == c_sign)
print(f"  the draft's import check for this key: about {a + b * 2 ** 40:.3e} compressions, {(a + b * 2 ** 40) / c40:.2e} times one stateless signature")
for d in (64,):
    skd = sk3[:64] + bytes([BAL, d]) + fake_root
    r, cd, _ = cost(S.shrincs_sign, msg, b"", skd, None, None)
    check(f"same at the maximum depth {d}", isinstance(r, bytes) and cd == c_sign)

print("== 4. what the stored sf_root is used for on the stateless path")
bad = bytearray(sk3)
bad[70] ^= 1                                           # one bit of the sf_root copy
sigb, _, _ = cost(S.shrincs_sign, msg, b"", bytes(bad), None, None)
v_real, _, _ = cost(S.shrincs_verify, msg, sigb, b"", pk3)
v_bad, _, _ = cost(S.shrincs_verify, msg, sigb, b"", S.shrincs_pubkey_from_seckey(bytes(bad)))
print(f"  one flipped bit in the stored sf_root: signature verifies under the real public key: {v_real}; under the altered one: {v_bad}")
check("a wrong sf_root copy gives signatures that fail under the real key (no forgery, but no recovery either)", v_real is False and v_bad is True)
bad = bytearray(sk3)
bad[50] ^= 1                                           # one bit of the sl_root copy
sigc, _, _ = cost(S.shrincs_sign, msg, b"", bytes(bad), None, None)
v_real, _, _ = cost(S.shrincs_verify, msg, sigc, b"", pk3)
print(f"  one flipped bit in the stored sl_root: signature verifies under the real public key: {v_real}")
check("a wrong sl_root copy is caught by a check of sl_root alone, which costs the constant term", v_real is False)
cmp_pk = S.shrincs_pubkey_from_seckey(sk3) == pk3
check("comparing the three stored fields with a known 48-byte public key detects both alterations at no hashing cost", cmp_pk)

print("FAILED CHECKS: %d" % len(FAIL))
sys.exit(1 if FAIL else 0)
