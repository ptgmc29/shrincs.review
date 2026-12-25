#!/usr/bin/env python3
"""Clean-room model of the BIP 360 reference p2mr.py address codec.

Written from the pinned source's control flow (decode L250-269, encode
L272-278) and the BIP 173/350 Bech32/Bech32m rules.  No upstream code is
imported or executed.
"""
BECH32_CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
BECH32M_CONST = 0x2BC830A3
GEN = [0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3]


def polymod(values):
    chk = 1
    for v in values:
        b = chk >> 25
        chk = ((chk & 0x1FFFFFF) << 5) ^ v
        for i in range(5):
            chk ^= GEN[i] if ((b >> i) & 1) else 0
    return chk


def hrp_expand(hrp):
    return [ord(x) >> 5 for x in hrp] + [0] + [ord(x) & 31 for x in hrp]


def verify_checksum(hrp, data):
    const = polymod(hrp_expand(hrp) + data)
    if const == 1:
        return "bech32"
    if const == BECH32M_CONST:
        return "bech32m"
    return None


def create_checksum(hrp, data, const):
    values = hrp_expand(hrp) + data + [0] * 6
    pm = polymod(values) ^ const
    return [(pm >> 5 * (5 - i)) & 31 for i in range(6)]


def convertbits(data, frombits, tobits, pad=True):
    acc = 0
    bits = 0
    ret = []
    maxv = (1 << tobits) - 1
    max_acc = (1 << (frombits + tobits - 1)) - 1
    for value in data:
        if value < 0 or (value >> frombits):
            return None
        acc = ((acc << frombits) | value) & max_acc
        bits += frombits
        while bits >= tobits:
            bits -= tobits
            ret.append((acc >> bits) & maxv)
    if pad:
        if bits:
            ret.append((acc << (tobits - bits)) & maxv)
    elif bits >= frombits or ((acc << (tobits - bits)) & maxv):
        return None
    return ret


def bech32_encode(hrp, data, spec):
    const = 1 if spec == "bech32" else BECH32M_CONST
    combined = data + create_checksum(hrp, data, const)
    return hrp + "1" + "".join(BECH32_CHARSET[c] for c in combined)


def bech32_decode(bech):
    if any(ord(x) < 33 or ord(x) > 126 for x in bech) or (
        bech.lower() != bech and bech.upper() != bech
    ):
        return (None, None, None)
    bech = bech.lower()
    pos = bech.rfind("1")
    if pos < 1 or pos + 7 > len(bech) or len(bech) > 90:
        return (None, None, None)
    if not all(c in BECH32_CHARSET for c in bech[pos + 1:]):
        return (None, None, None)
    hrp = bech[:pos]
    data = [BECH32_CHARSET.find(c) for c in bech[pos + 1:]]
    spec = verify_checksum(hrp, data)
    if not spec:
        return (None, None, None)
    return (hrp, data[:-6], spec)


# p2mr.py L250-269 logic
def decode(hrp, addr):
    hrpgot, data, spec = bech32_decode(addr)
    if hrpgot != hrp:
        return (None, None)
    decoded = convertbits(data[1:], 5, 8, False)
    if decoded is None or len(decoded) < 2 or len(decoded) > 40:
        return (None, None)
    if data[0] > 16:
        return (None, None)
    if data[0] == 0 and len(decoded) != 20 and len(decoded) != 32:
        return (None, None)
    if (data[0] == 0 and spec != "bech32") or (data[0] != 0 and spec != "bech32m"):
        return (None, None)
    return (data[0], decoded)


# p2mr.py L272-278 logic
def encode(hrp, witver, witprog):
    spec = "bech32" if witver == 0 else "bech32m"
    ret = bech32_encode(hrp, [witver] + convertbits(list(witprog), 8, 5), spec)
    if decode(hrp, ret) == (None, None):
        return None
    return ret


if __name__ == "__main__":
    vec = "bc1zc5jhzjnlf8pg4mdmhfuvqpvnr2quyd9j7mye5uly6psg9twghu4ssr0v9k"
    print("vector row decode:", decode("bc", vec)[0], len(decode("bc", vec)[1]),
          bytes(decode("bc", vec)[1]).hex())
    for n in (2, 20, 30, 31, 32, 40, 41):
        prog = bytes([0x11]) * n
        addr = encode("bc", 2, prog)
        dec = decode("bc", addr) if addr else None
        print("encode v2 len", n, "=>", (addr[:20] + "..." if addr else None),
              "addr_len", len(addr) if addr else None,
              "decode", (dec[0], len(dec[1])) if dec and dec[0] is not None else dec)
    # version 0 controls unchanged
    print("v0 len 20 bech32:", decode("bc", encode("bc", 0, bytes([0x22]) * 20))[0])
    print("v0 len 21:", encode("bc", 0, bytes([0x22]) * 21))
    print("v2 len 2 addr:", encode("bc", 2, b"\x01\x02"))
    print("v2 len 40 addr:", encode("bc", 2, bytes([0x33]) * 40))
