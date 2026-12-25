#!/usr/bin/env python3
"""Static byte-offset model for secp521r1_musig_pubkey_ec_tweak_add
(keyagg_impl.h L179-205 at 5576d1da62415864b2046e0e208ad63f89d95258).

Pinned-source inspection only; nothing upstream was compiled or run.
"""
P = 2 ** 521 - 1
# P521_SC_N limbs (curves/secp521r1.h L62), little-endian 64-bit words.
N_LIMBS = [0xbb6fb71e91386409, 0x3bb5c9b8899c47ae, 0x7fcc0148f709a5d0,
           0x51868783bf2f966b, 0xfffffffffffffffa, 0xffffffffffffffff,
           0xffffffffffffffff, 0xffffffffffffffff, 0x00000000000001ff]
N = sum(w << (64 * i) for i, w in enumerate(N_LIMBS))
assert N < P and P - N < (1 << 521)

# P521_GX_LIMBS / P521_GY_LIMBS (9x58 branch, curves/secp521r1.h L41-42).
GX_LIMBS = [0x017e7e31c2e5bd66, 0x022cf0615a90a6fe, 0x00127a2ffa8de334,
            0x01dfbf9d64a3f877, 0x006b4d3dbaa14b5e, 0x014fed487e0a2bd8,
            0x015b4429c6481390, 0x03a73678fb2d988e, 0x00c6858e06b70404]
GY_LIMBS = [0x00be94769fd16650, 0x031c21a89cb09022, 0x039013fad0761353,
            0x02657bd099031542, 0x03273e662c97ee72, 0x01e6d11a05ebef45,
            0x03d1bd998f544495, 0x03001172297ed0b1, 0x011839296a789a3b]
GX = sum(v << (58 * i) for i, v in enumerate(GX_LIMBS))
GY = sum(v << (58 * i) for i, v in enumerate(GY_LIMBS))
assert 0 < GX < P and 0 < GY < P
assert (GY * GY - (GX ** 3 - 3 * GX + 0x051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00)) % P == 0

CACHE_SIZE = 398
PUBNONCE = 132
LAYOUT = {
    "magic": (0, 4),
    "pk": (4, 136),
    "second_pk": (136, 268),
    "pks_hash": (268, 332),
    "tweak": (332, 398),
}
assert sum(b - a for a, b in LAYOUT.values()) == CACHE_SIZE
assert LAYOUT["pks_hash"] == (268, 332) and LAYOUT["tweak"] == (332, 398)

# L185: memset(output_pubkey, 0, 132) with output_pubkey = cache->data + 268.
out = 268
clear = range(out, out + PUBNONCE)
assert clear.start == 268 and clear.stop == 400
assert set(range(*LAYOUT["pks_hash"])).issubset(set(clear))
assert set(range(*LAYOUT["tweak"])).issubset(set(clear))
assert out + PUBNONCE - CACHE_SIZE == 2  # bytes 398,399 past data[398]
assert set(range(*LAYOUT["pk"])).isdisjoint(set(clear))
assert set(range(*LAYOUT["second_pk"])).isdisjoint(set(clear))

# L189: cache_load accepts a zero pks_hash and a zero tweak.
def b66_overflow(b):
    assert len(b) == 66
    hi = ((b[0] << 8) | b[1]) >> 9
    val = int.from_bytes(b, "big")
    return int(hi != 0 or val >= N)

assert b66_overflow(bytes(66)) == 0       # zero tweak reloads without overflow
assert b66_overflow((2).to_bytes(66, "big")) == 0

# L199: tweak accumulator is 0 + t; L200 cache_save writes all 398 bytes.
tweak_word = (2).to_bytes(66, "big")
cache = bytearray(CACHE_SIZE)
cache[LAYOUT["magic"][0]:LAYOUT["magic"][1]] = bytes([0xf4, 0xad, 0xbb, 0x52])
cache[LAYOUT["pk"][0]:LAYOUT["pk"][1]] = GX.to_bytes(66, "big") + GY.to_bytes(66, "big")
cache[LAYOUT["second_pk"][0]:LAYOUT["second_pk"][1]] = bytes([1]) + bytes(131)
cache[LAYOUT["pks_hash"][0]:LAYOUT["pks_hash"][1]] = bytes([0xAA]) * 64
cache[LAYOUT["tweak"][0]:LAYOUT["tweak"][1]] = bytes([0]) * 66

# extra 2-byte tail models bytes at offsets 398,399 of a caller allocation.
buf = bytearray(cache) + bytearray(2)
buf[out:out + PUBNONCE] = bytes(PUBNONCE)
assert buf[LAYOUT["pks_hash"][0]:LAYOUT["pks_hash"][1]] == bytes(64)
assert buf[LAYOUT["tweak"][0]:LAYOUT["tweak"][1]] == bytes(66)
assert buf[398:400] == bytes(2)
assert buf[LAYOUT["pk"][0]:LAYOUT["pk"][1]] == GX.to_bytes(66, "big") + GY.to_bytes(66, "big")
assert buf[LAYOUT["second_pk"][0]:LAYOUT["second_pk"][1]] == bytes([1]) + bytes(131)

# L200 save after the load: magic, pk unchanged, pks_hash zero, tweak = 2.
cache2 = bytearray(CACHE_SIZE)
cache2[LAYOUT["magic"][0]:LAYOUT["magic"][1]] = bytes([0xf4, 0xad, 0xbb, 0x52])
cache2[LAYOUT["pk"][0]:LAYOUT["pk"][1]] = GX.to_bytes(66, "big") + GY.to_bytes(66, "big")
cache2[LAYOUT["second_pk"][0]:LAYOUT["second_pk"][1]] = bytes([1]) + bytes(131)
cache2[LAYOUT["pks_hash"][0]:LAYOUT["pks_hash"][1]] = bytes(64)
cache2[LAYOUT["tweak"][0]:LAYOUT["tweak"][1]] = tweak_word
assert len(cache2) == CACHE_SIZE

# L202 secp521r1_pubkey_save(output_pubkey, &cache_i.pk): x || y at offset 268.
x = GX.to_bytes(66, "big")
y = GY.to_bytes(66, "big")
outbuf = bytearray(cache2) + bytearray(2)
outbuf[268:268 + 132] = x + y
assert outbuf[268:332] == x[:64]                       # pks_hash = x[0:64]
assert outbuf[332:398] == x[64:66] + y[:64]            # tweak = x[64:66] || y[0:64]
assert outbuf[398:400] == y[64:66]                     # 2 bytes past data[398]
assert outbuf[4:268] == cache2[4:268]

# Later cache_load: tweak overflow depends on x[64:66].
tweak_after = bytes(outbuf[332:398])
ov_after = b66_overflow(tweak_after)
# Count first-byte values with hi == 0 (top 2 bytes < 0x0200).
hi_zero = sum(1 for b0 in range(256) if ((b0 << 8) | 0xFF) >> 9 == 0)
assert hi_zero == 2
print("cache_size", CACHE_SIZE, "pubkey_bytes", PUBNONCE)
print("layout", LAYOUT)
print("memset_range", [268, 400], "covers_pks_hash", True, "covers_tweak", True)
print("oob_bytes", [398, 399], "count", 2)
print("zero_tweak_overflow", b66_overflow(bytes(66)), "tweak2_overflow", b66_overflow(tweak_word))
print("save_bytes", 4 + 132 + 132 + 64 + 66)
print("gx_bytes_64_65", x[64], x[65], "gy_bytes_64_65", y[64], y[65])
print("post_save_pks_hash_eq_x0_64", outbuf[268:332] == x[:64])
print("post_save_tweak_eq_x64_66_y0_64", outbuf[332:398] == x[64:66] + y[:64])
print("post_save_oob_eq_y64_66", outbuf[398:400] == y[64:66])
print("post_save_tweak_overflow_hi_gx", ov_after)
print("hi_zero_first_bytes_of_256", hi_zero)
print("post_save_tweak_int_lt_N", int.from_bytes(tweak_after, "big") < N)
print("model_ok")
