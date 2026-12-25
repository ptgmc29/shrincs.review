#!/usr/bin/env python3
"""Independent byte-range model for secp521r1_musig_partial_sig_serialize overlap.

No upstream C code or contributor harness is compiled or run.  The model follows
p521/src/modules/musig/session_impl.h at commit 5576d1da62415864b2046e0e208ad63f89d95258:
  L315-327 secp521r1_musig_partial_sig_serialize
  L219-225 p521_musig_partial_sig_load
  L214-217 p521_musig_partial_sig_save
and the scalar helpers in p521/src/scalar_impl.h (L176-207, L209-224, L242-250).
"""
N = int('01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409', 16)
MAGIC = bytes([0xeb, 0xfb, 0x1a, 0x52])

def b66(v):
    return v.to_bytes(66, 'big')

def load_scalar(sig):
    """p521_musig_partial_sig_load: magic at data[0:4], b66 at data[4:70]."""
    if sig[0:4] != MAGIC:
        return None  # ARG_CHECK(memcmp(...) == 0) fails closed
    old = int.from_bytes(sig[4:70], 'big')
    # p521_scalar_set_b66: overflow = (top 7 bits != 0) | (value >= n)
    overflow = (old >> 521) != 0 or old >= N
    if overflow:
        return None  # ARG_CHECK(!overflow) fails closed
    return old

def serialize(sig, out_off):
    """secp521r1_musig_partial_sig_serialize in a shared buffer: sig at 0, out66 at out_off."""
    buf = bytearray(sig)
    if out_off + 66 > len(buf):
        buf.extend(bytes(out_off + 66 - len(buf)))
    # L319 memset(out66, 0, 66)
    buf[out_off:out_off + 66] = bytes(66)
    loaded = load_scalar(bytes(buf[0:70]))
    if loaded is None:
        return False, None
    # L325 p521_scalar_get_b66(out66, &s) writes BE66(loaded) at out_off
    buf[out_off:out_off + 66] = b66(loaded)
    return True, bytes(buf[out_off:out_off + 66])

def main():
    s0 = int('01' + '00' * 64 + '2a', 16)  # canonical scalar 2^520 + 42 (< n)
    sig0 = MAGIC + b66(s0)
    print('order n bits:', N.bit_length(), ' s0 < n:', s0 < N, ' s0 != 0:', s0 != 0)
    print('== 70-byte workspace: sig at offset 0, out66 at offset 4 (k=4)')
    ok, out = serialize(sig0, 4)
    print('returns 1:', ok, ' out66 == 0x00^66:', out == bytes(66), ' differs from b66(s0):', out != b66(s0))
    print('== sweep out66 start k in a 140-byte workspace, sig at offset 0')
    fail = []
    succ = []
    for k in range(0, 70):
        ok, out = serialize(sig0, k)
        if ok:
            succ.append(k)
        else:
            fail.append(k)
        if k in (0, 3, 4, 5, 34, 69):
            print(f'k={k}: returns 1={ok} out_prefix={out[:4].hex() if out else None} changed={out != b66(s0) if out else None}')
    print('fails closed (return 0) for k:', (fail[0], fail[-1]) if fail else None, 'count', len(fail))
    print('returns 1 for k range:', (succ[0], succ[-1]) if succ else None, 'count', len(succ))
    print('all k in 4..69 preserve magic and return 1:', all(k in succ for k in range(4, 70)))
    # Nonzero-prefix outputs: for k=5..69 the returned scalar is the surviving prefix
    diffs = 0
    for k in range(4, 70):
        ok, out = serialize(sig0, k)
        assert ok
        v = int.from_bytes(out, 'big')
        assert v < N
        if out != b66(s0):
            diffs += 1
    print('k in 4..69 with output != b66(s0):', diffs, 'of 66')

if __name__ == '__main__':
    main()
