"""Static byte-layout and scalar model for TASK-933683 (FND-160572):
secp521r1_musig_partial_sig_serialize memset out66 before loading an aliased
sig, returning 1 with a zero partial signature.

Models p521/src/modules/musig/session_impl.h:319 memset(out66, 0, 66),
:322 p521_musig_partial_sig_load (L219-225), :325 p521_scalar_get_b66 and
:326 return 1, with out66 = sig->data + 4.  Independent Python; no upstream
C is compiled or run.
"""
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
MAGIC = bytes([0xeb, 0xfb, 0x1a, 0x52])
SIG_LEN = 70


def be66(v):
    return int(v).to_bytes(66, 'big')


def set_b66_overflows(bin66):
    """p521_scalar_set_b66 overflow (scalar_impl.h:209-224)."""
    v = int.from_bytes(bin66, 'big')
    return v >= N


def load_ok(sig):
    """p521_musig_partial_sig_load (session_impl.h:219-225)."""
    if bytes(sig[0:4]) != MAGIC:
        return False, None
    bin66 = bytes(sig[4:70])
    if set_b66_overflows(bin66):
        return False, None
    return True, int.from_bytes(bin66, 'big') % N


s_int = 1
sig = bytearray(MAGIC + be66(s_int))
print('sig length:', len(sig), 'magic ok:', bytes(sig[:4]) == MAGIC)
ok, s_loaded = load_ok(sig)
print('original sig loads:', ok, 'scalar == 1:', s_loaded == 1)

# Caller passes out66 = sig->data + 4 in the same 70-byte allocation.
out66 = memoryview(sig)[4:70]
print('out66 aliases sig data[4..69]:', len(out66) == 66 and bytes(out66) == be66(s_int))
# session_impl.h:319 memset(out66, 0, 66)
sig[4:70] = bytes(66)
print('after memset: magic still intact:', bytes(sig[0:4]) == MAGIC)
print('after memset: out66 is 0x00^66:', bytes(sig[4:70]) == bytes(66))
ok2, s2 = load_ok(sig)
print('aliased load succeeds:', ok2, 'scalar == 0:', s2 == 0)
print('scalar 0 is canonical (no overflow):', not set_b66_overflows(bytes(66)))
print('scalar 1 was canonical (no overflow):', not set_b66_overflows(be66(1)))

# session_impl.h:325 p521_scalar_get_b66(out66, &s); L326 return 1.
out_written = be66(s2)
print('return value 1; output 66 bytes == BE66(0):', out_written == bytes(66))
print('output differs from BE66(original s = 1):', out_written != be66(1))
print('output differs from original BE66(1):', out_written != be66(1))
print('caller sig scalar bytes now:', bytes(sig[4:70]).hex()[:32], '...', bytes(sig[4:70]).hex()[-8:])
print('original out66 expected:', be66(1).hex()[:32], '...', be66(1).hex()[-8:])
print('output out66 computed:', out_written.hex()[:32], '...', out_written.hex()[-8:])
