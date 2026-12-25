#!/usr/bin/env python3
"""Clean-room model of split-G and P521_DEFINE_ECMULT_WNAF host-width behaviour.

Written for FND-125990. Does not import or execute libsecp521r1 C code.
"""
from __future__ import annotations

import random


def split_g(w: int) -> tuple[int, int]:
    mask261 = (1 << 261) - 1
    return w & mask261, w >> 261


def get_bits(s: int, offset: int, count: int, uint_bits: int) -> int:
    val = (s >> offset) & ((1 << count) - 1)
    return val & ((1 << uint_bits) - 1)


def wnaf(s: int, length: int, w: int, uint_bits: int, int_bits: int) -> dict:
    digits = [0] * length
    bit = 0
    carry = 0
    last = -1
    ub_shifts: list[tuple[str, int, int]] = []
    while bit < length:
        if get_bits(s, bit, 1, uint_bits) == (carry & ((1 << uint_bits) - 1)):
            bit += 1
            continue
        now = w if w <= length - bit else length - bit
        raw = get_bits(s, bit, now, uint_bits)
        word = raw + carry
        if (w - 1) >= int_bits:
            ub_shifts.append((">>", w - 1, bit))
        if w >= int_bits:
            ub_shifts.append(("<<", w, bit))
        carry_next = (word >> (w - 1)) & 1
        word = word - (carry_next << w)
        digits[bit] = word
        last = bit
        carry = carry_next
        bit += now
    recon = sum(d << i for i, d in enumerate(digits))
    return {
        "digits": [(i, d) for i, d in enumerate(digits) if d],
        "len": last + 1,
        "carry": carry,
        "recon": recon,
        "ub_shifts": ub_shifts,
    }


def main() -> None:
    ng = 0x10001
    w0, w1 = split_g(ng)
    assert (w0, w1) == (0x10001, 0)
    assert w0 + (w1 << 261) == ng

    wide = wnaf(w0, 265, 17, 32, 32)
    narrow = wnaf(w0, 265, 17, 16, 16)
    assert wide["digits"] == [(0, -65535), (17, 1)]
    assert wide["recon"] == 65537 and wide["carry"] == 0
    assert get_bits(0x10001, 0, 17, 32) == 65537
    assert get_bits(0x10001, 0, 17, 16) == 1
    assert narrow["digits"] == [(0, 1)]
    assert narrow["recon"] == 1 and narrow["carry"] == 0
    assert (">>", 16, 0) in narrow["ub_shifts"]
    assert ("<<", 17, 0) in narrow["ub_shifts"]

    w16_16 = wnaf(w0, 265, 16, 16, 16)
    w16_32 = wnaf(w0, 265, 16, 32, 32)
    assert w16_16["recon"] == 65537 and w16_32["recon"] == 65537
    assert any(count >= 16 for _, count, _ in w16_16["ub_shifts"])

    rng = random.Random(20261219)
    for w in (13, 16, 17, 18, 24):
        fail16 = fail32 = 0
        n = 2000
        for _ in range(n):
            s = rng.randrange(1, 1 << 261)
            a = wnaf(s, 265, w, 32, 32)
            b = wnaf(s, 265, w, 16, 16)
            if a["recon"] != s or a["carry"] != 0:
                fail32 += 1
            if b["recon"] != s or b["carry"] != 0:
                fail16 += 1
        if w <= 16:
            assert fail32 == 0 and fail16 == 0, (w, fail32, fail16)
        else:
            assert fail32 == 0 and fail16 == n, (w, fail32, fail16)
        print(f"w={w}: 32-bit fail {fail32}/{n}; 16-bit fail {fail16}/{n}")

    silent = 0
    for k in range(1, 65536, 2):
        s = (1 << 16) + k
        b = wnaf(s, 265, 17, 16, 16)
        if b["carry"] == 0 and b["recon"] != s:
            silent += 1
    assert silent == 32768
    print("odd family silent fails", silent, "/ 32768")
    print("witness 32-bit", wide["digits"], "recon", wide["recon"])
    print("witness 16-bit", narrow["digits"], "recon", narrow["recon"])
    print("ok")


if __name__ == "__main__":
    main()
