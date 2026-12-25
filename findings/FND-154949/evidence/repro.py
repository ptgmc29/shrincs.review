import ctypes, pathlib, sys, types

pkg_src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else './ext-schnorr448/python/src')

fake_ffi = types.ModuleType('schnorr448._ffi')
class _Buf56(ctypes.Structure):
    _fields_ = [("bytes", ctypes.c_ubyte * 56)]
for k in ['decaf448_seckey_t', 'decaf448_pubkey_t', 'decaf448_tweak_t', 'decaf448_scalar_t', 'decaf448_element_t']:
    setattr(fake_ffi, k, _Buf56)
for k, v in {
    'DECAF448_OK': 0, 'DECAF448_SCALAR_LEN': 56, 'DECAF448_WIDE_SCALAR_LEN': 112,
    'DECAF448_ELEMENT_LEN': 56, 'DECAF448_PUBKEY_LEN': 56,
    'SCHNORR448_OK': 0, 'SCHNORR448_SIG_LEN': 112, 'SCHNORR448_DIGEST_LEN': 32,
    'SCHNORR448_AUX_RAND_LEN': 32, 'SCHNORR448_ERR_INVALID_KEY': -4,
    'SCHNORR448_ERR_INVALID_TWEAK': -5, 'DECAF448_ERR_INVALID_SCALAR': -2,
    'DECAF448_ERR_INVALID_ELEMENT': -3, 'SCHNORR448_ERR_NULL_PTR': -1,
    'SCHNORR448_ERR_INVALID_SIG': -100, 'SCHNORR448_ERR_VERIFY_FAILED': -101,
    'SCHNORR448_ERR_INVALID_SEED': -102, 'SCHNORR448_ERR_HARDENED_PUB': -103,
    'SCHNORR448_ERR_DERIVATION': -104, 'SCHNORR448_ERR_INVALID_SIGNER_COUNT': -105,
    'SCHNORR448_ERR_INVALID_NONCE': -106, 'SCHNORR448_ERR_INVALID_CONTEXT': -107,
    'SCHNORR448_ERR_INVALID_PARTIAL_SIG': -108, 'SCHNORR448_ERR_INVALID_EXTRA_IN': -109,
}.items():
    setattr(fake_ffi, k, v)
fake_ffi.decaf448_seckey_validate = lambda p: 0
fake_ffi.decaf448_pubkey_validate = lambda p: 0
fake_ffi.decaf448_pubkey_from_seckey = lambda out, sk: (ctypes.memset(out, 0xAA, 56), 0)[1]
fake_ffi.decaf448_zeroize = lambda p, n: ctypes.memset(p, 0, n)

pkg = types.ModuleType('schnorr448')
pkg.__path__ = [str(pkg_src / 'schnorr448')]
sys.modules['schnorr448'] = pkg
sys.modules['schnorr448._ffi'] = fake_ffi

from schnorr448.keys import SecretKey, PublicKey, Keypair

sk = SecretKey.from_bytes(b'\x11' * 56)
real_pk = sk.public_key()
wrong_pk = PublicKey.from_bytes(b'\xBB' * 56)

# Control: from_secret_key derives paired public key and clones secret
kp_ok = Keypair.from_secret_key(sk)
assert kp_ok.public_key() == real_pk and kp_ok._secret is not sk

# Bug: direct Keypair(sk, wrong_pk) accepts mismatched pair AND aliases sk
kp_bad = Keypair(sk, wrong_pk)
assert kp_bad.public_key() != kp_bad.secret_key().public_key()
assert kp_bad._secret is sk
print("MISMATCH_ACCEPTED:", kp_bad.secret_key().public_key().to_hex()[:16], "!=", kp_bad.public_key().to_hex()[:16])
sk.zeroize()
assert kp_bad.secret_key().to_bytes() == b'\x00' * 56
assert kp_ok.secret_key().to_bytes() == b'\x11' * 56
print("ALIASING_CONFIRMED: sk.zeroize() wiped kp_bad._secret while kp_ok._secret stayed intact.")
print("OK: Python Keypair.__init__ mismatch and aliasing reproduced.")
