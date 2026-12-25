"""Byte-layout model for FND-185695 (static inspection only; no upstream C compiled)."""
SECRET = 66
PUB = 132
KEYPAIR = SECRET + PUB
PARTIAL_SIG = 70
X_OFF = SECRET
Y_OFF = SECRET + 66


def make_keypair():
    # Nonzero secret half and nonzero x/y coordinates; values are placeholders.
    return bytearray(bytes([0x11]) * SECRET + bytes([0x22]) * 66 + bytes([0x33]) * 66)


def clear_partial_sig(buf, offset):
    b = bytearray(buf)
    end = min(len(b), offset + PARTIAL_SIG)
    if offset >= 0:
        b[offset:end] = b'\x00' * (end - offset)
    return b


def report(label, offset):
    kp = make_keypair()
    after = clear_partial_sig(kp, offset)
    y_zero = all(v == 0 for v in after[Y_OFF:Y_OFF + 66])
    secret_zero = all(v == 0 for v in after[0:SECRET])
    x_zero_bytes = sum(1 for v in after[X_OFF:X_OFF + 66] if v == 0)
    print(f'{label}: partial_sig at keypair offset {offset}, clears bytes {offset}..{offset + PARTIAL_SIG - 1}')
    print(f'  y all zero: {y_zero}; secret half all zero: {secret_zero}; x zero bytes: {x_zero_bytes}')


kp = make_keypair()
print('control (disjoint): y all zero:', all(v == 0 for v in kp[Y_OFF:Y_OFF + 66]),
      'secret all zero:', all(v == 0 for v in kp[0:SECRET]))
report('alias A', 128)
report('alias B', 0)
print('sizes: keypair', KEYPAIR, 'partial_sig', PARTIAL_SIG, '; alias A end', 128 + PARTIAL_SIG)
print('alias A zeroes the full y coordinate; pubkey_load y==0 test (p521_impl.h:266) is true, ARG_CHECK(0) at :267')
