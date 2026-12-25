#!/usr/bin/env python3
"""Static byte-offset model for secp521r1_musig_nonce_gen_counter
(session_impl.h L443-484 at 5576d1da62415864b2046e0e208ad63f89d95258).

Pinned-source inspection only; nothing upstream was compiled or run.
"""
SECNONCE_SIZE = 317
PUBNONCE_SIZE = 268
# secp521r1_musig_secnonce layout written by p521_musig_secnonce_save (L50-59):
SECNONCE_LAYOUT = {
    "magic": (0, 4),
    "k1": (4, 70),
    "k2": (70, 136),
    "pk": (136, 268),
    "bound_mode": (268, 269),
    "bound_ctx_hash": (269, 301),
    "mac": (301, 317),
}
assert sum(b - a for a, b in SECNONCE_LAYOUT.values()) == SECNONCE_SIZE
assert SECNONCE_SIZE == 4 + 66 + 66 + 132 + 1 + 32 + 16

# L454: memset(secnonce, 0, 317); L456: memset(pubnonce, 0, 268).
msg_len = 32
msg_offset = 285  # inside secnonce (tail), leaves 285+32 = 317
assert msg_offset + msg_len == SECNONCE_SIZE
clear = (0, SECNONCE_SIZE)
assert set(range(msg_offset, msg_offset + msg_len)).issubset(range(*clear))

msg = bytes(range(1, 33))
buf = bytearray(SECNONCE_SIZE)
buf[msg_offset:msg_offset + msg_len] = msg
view_before = bytes(buf[msg_offset:msg_offset + msg_len])

# L454 clears the whole secnonce object, including the caller's msg bytes.
buf[0:SECNONCE_SIZE] = bytes(SECNONCE_SIZE)
view_after = bytes(buf[msg_offset:msg_offset + msg_len])
assert view_after == bytes(32)
assert view_after != view_before
assert msg == bytes(range(1, 33))  # caller's original buffer content before the call

# L458-459 accept msg != NULL with keyagg_cache != NULL (bound mode).
msg_nonnull = True
cache_nonnull = True
bound_mode = cache_nonnull and msg_nonnull
assert bound_mode

# L477 passes the now-zeroed msg bytes (32 zero bytes) to nonce_gen; the
# transcript frames differ from the frame of the original msg bytes.
frame_orig = msg_len.to_bytes(8, "little") + msg
frame_zero = msg_len.to_bytes(8, "little") + bytes(32)
assert frame_orig != frame_zero
import hashlib
d_orig = hashlib.shake_256(b"musig/nonce1" + frame_orig).digest(66)
d_zero = hashlib.shake_256(b"musig/nonce1" + frame_zero).digest(66)
assert d_orig != d_zero

# p521_musig_secnonce_save later writes all 317 bytes, so offsets 285..316
# (16 bytes of bound_ctx_hash and the 16-byte MAC) overwrite the msg region.
save = bytes([0x5A]) * SECNONCE_SIZE
saved_tail = save[msg_offset:SECNONCE_SIZE]
assert len(saved_tail) == 32

print("secnonce_size", SECNONCE_SIZE, "pubnonce_size", PUBNONCE_SIZE)
print("secnonce_layout", SECNONCE_LAYOUT)
print("clear_range", list(clear), "msg_range", [msg_offset, msg_offset + msg_len])
print("msg_inside_cleared_range", True, "msg_bytes_after_clear", view_after.hex())
print("msg_changed", view_after != view_before, "bound_mode_selected", bound_mode)
print("illustrative_shake256_frame_differs", d_orig != d_zero)
print("caller_msg_region_overwritten_by_secnonce_save", len(saved_tail) == 32)
print("model_ok")
