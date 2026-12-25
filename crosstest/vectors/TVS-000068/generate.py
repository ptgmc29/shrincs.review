# Copyright (c) 2026 SHRINCS Review Contributors
# SPDX-License-Identifier: MIT
"""
Deterministic clean-room generator and 4-lane model verifier for TVS-000068
(TASK-038009: P-521 Schnorr consensus edge-case differential test suite).

Uses Python 3 standard library only (no upstream code imported or executed;
Protocol F2 compliant). Reproduces crosstest/vectors/TVS-000068/vectors.jsonl
byte-for-byte.

Four independent clean-room verification models cross-checked per row:
  1. python_p521_ref:
       Pure big-integer affine P-521 verifier from doc/p2mr-pqc.md:167-178 and
       test/functional/test_framework/crypto/p521.py:32-109.
  2. cpp_int128_model:
       Bit-exact 9x58-bit unsaturated Mersenne limb + Jacobian/AddAffine model
       of src/crypto/p521.cpp:70-495 (#ifdef __SIZEOF_INT128__), checking limb
       bounds (< 2^59), Reduce column bounds (< 2^125), and AddAffine branch
       transitions (L397 equal-point doubling, L398 opposite-point cancel).
  3. cpp_portable_uint128_model:
       Bit-exact portable class uint128_t (m_lo/m_hi 32-bit split multiply,
       carry addition, 0 < n < 64 right shift) from src/crypto/p521.cpp:30-67,
       wired into the 9x58-bit Reduce/Mul/Sqr pipeline and asserted bit-equal
       against native 128-bit arithmetic on every call.
  4. rust_bdk_p521_profile2_model:
       Clean-room model of Profile II patched bdk-dev/crates/p521
       (crates/p521/src/lib.rs:92-101, 248-271) with entry (byte[0] & 0xfe)==0
       and < p guards on pk and r, canonical [0, p-1] byte parity check in
       lift_x and verify, and Renes-Costello-Batina (2015) complete projective
       addition formulas for a = -3 (matching primeorder 0.13.6).
"""

import hashlib
import json
import os
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# SEC 2 secp521r1 constants (verified against PIN-R4-net-node src/crypto/p521.cpp:97-112)
# ---------------------------------------------------------------------------
P = (1 << 521) - 1
B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
GX = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
GY = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409

ELEMENT_SIZE = 66
PUBKEY_SIZE = 66
SIGNATURE_SIZE = 132
G = (GX, GY)
CURVE_N_BYTES = N.to_bytes(ELEMENT_SIZE, "big")
TAG_CHAL_HASH = hashlib.sha512(b"P521Schnorr/challenge").digest()
TAG_AUX_HASH = hashlib.sha512(b"P521Schnorr/aux").digest()
TAG_NONCE_HASH = hashlib.sha512(b"P521Schnorr/nonce").digest()


def tagged_hash(tag_hash: bytes, data: bytes) -> bytes:
    return hashlib.sha512(tag_hash + tag_hash + data).digest()


def challenge_bytes(r_bytes: bytes, pk_bytes: bytes, msg: bytes) -> bytes:
    return b"\x00\x00" + tagged_hash(TAG_CHAL_HASH, r_bytes + pk_bytes + msg)


def challenge_int(r_bytes: bytes, pk_bytes: bytes, msg: bytes) -> int:
    return int.from_bytes(tagged_hash(TAG_CHAL_HASH, r_bytes + pk_bytes + msg), "big")


# ---------------------------------------------------------------------------
# Model 1: Pure affine big-integer reference (doc/p2mr-pqc.md & p521.py)
# ---------------------------------------------------------------------------
def ref_point_add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    if a[0] == b[0]:
        if (a[1] + b[1]) % P == 0:
            return None
        lam = (3 * a[0] * a[0] - 3) * pow(2 * a[1], -1, P) % P
    else:
        lam = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (lam * lam - a[0] - b[0]) % P
    return (x, (lam * (a[0] - x) - a[1]) % P)


def ref_point_mul(k: int, a):
    r = None
    for i in range(k.bit_length() - 1, -1, -1):
        r = ref_point_add(r, r)
        if (k >> i) & 1:
            r = ref_point_add(r, a)
    return r


def ref_lift_x_bytes(pk_bytes: bytes):
    if len(pk_bytes) != PUBKEY_SIZE:
        return None
    x = int.from_bytes(pk_bytes, "big")
    if x >= P:
        return None
    rhs = (pow(x, 3, P) - 3 * x + B) % P
    y = pow(rhs, (P + 1) // 4, P)
    if (y * y) % P != rhs:
        return None
    return (x, y if (y & 1) == 0 else P - y)


def ref_verify(pk_bytes: bytes, sig_bytes: bytes, msg: bytes) -> dict:
    pt = ref_lift_x_bytes(pk_bytes)
    pk_valid = pt is not None
    if not pk_valid or len(sig_bytes) != SIGNATURE_SIZE:
        return {"pubkey_valid": pk_valid, "valid": False}
    r = int.from_bytes(sig_bytes[:ELEMENT_SIZE], "big")
    s = int.from_bytes(sig_bytes[ELEMENT_SIZE:], "big")
    if r >= P or s >= N:
        return {"pubkey_valid": True, "valid": False}
    e = challenge_int(sig_bytes[:ELEMENT_SIZE], pk_bytes, msg)
    R = ref_point_add(ref_point_mul(s, G), ref_point_mul(N - e, pt))
    ok = (R is not None) and ((R[1] & 1) == 0) and (R[0] == r)
    return {"pubkey_valid": True, "valid": ok}


def ref_sign(sk: int, msg: bytes, aux: bytes = bytes(32), flip_p: bool = False, flip_r: bool = False):
    assert 0 < sk < N
    pt = ref_point_mul(sk, G)
    d = sk
    if ((pt[1] & 1) == 1) != flip_p:
        d = N - d
    pk_bytes = pt[0].to_bytes(ELEMENT_SIZE, "big")
    t = tagged_hash(TAG_AUX_HASH, d.to_bytes(ELEMENT_SIZE, "big") + aux)
    wide = tagged_hash(TAG_NONCE_HASH, b"\x00" + t + pk_bytes + msg) + tagged_hash(
        TAG_NONCE_HASH, b"\x01" + t + pk_bytes + msg
    )
    k = int.from_bytes(wide, "big") % N
    assert k != 0
    R = ref_point_mul(k, G)
    if ((R[1] & 1) == 1) != flip_r:
        k = N - k
        R = (R[0], P - R[1])
    r_bytes = R[0].to_bytes(ELEMENT_SIZE, "big")
    e = challenge_int(r_bytes, pk_bytes, msg)
    s = (k + e * d) % N
    return pk_bytes, r_bytes + s.to_bytes(ELEMENT_SIZE, "big"), k


# ---------------------------------------------------------------------------
# Models 2 & 3: Bit-exact C++ p521.cpp 9x58-bit Fe (__int128 and portable uint128_t)
# ---------------------------------------------------------------------------
BITS = 521
LIMBS = 9
LIMB_BITS = 58
LIMB_MASK = (1 << LIMB_BITS) - 1
TOP_BITS = BITS - (LIMBS - 1) * LIMB_BITS  # 57
TOP_MASK = (1 << TOP_BITS) - 1
U64_MASK = (1 << 64) - 1
U32_MASK = (1 << 32) - 1
LIMB_BOUND = 1 << 59
COL_BOUND = 1 << 125


class PortableU128:
    """Bit-exact model of src/crypto/p521.cpp:30-67 portable class uint128_t."""
    __slots__ = ("m_lo", "m_hi")

    def __init__(self, lo: int = 0, hi: int = 0):
        assert 0 <= lo <= U64_MASK and 0 <= hi <= U64_MASK
        self.m_lo = lo
        self.m_hi = hi

    def to_int(self) -> int:
        return (self.m_hi << 64) | self.m_lo

    def to_u64(self) -> int:
        return self.m_lo

    def mul_u64(self, b: int) -> "PortableU128":
        assert self.m_hi == 0, "p521.cpp:43 precondition violated: high half must be zero"
        assert 0 <= b <= U64_MASK
        a0 = self.m_lo & U32_MASK
        a1 = self.m_lo >> 32
        b0 = b & U32_MASK
        b1 = b >> 32
        p00 = a0 * b0
        p01 = a0 * b1
        p10 = a1 * b0
        p11 = a1 * b1
        mid = (p00 >> 32) + (p01 & U32_MASK) + (p10 & U32_MASK)
        assert mid < 3 * (1 << 32), "p521.cpp:49 bound violated"
        lo = ((mid << 32) | (p00 & U32_MASK)) & U64_MASK
        hi = (p11 + (p01 >> 32) + (p10 >> 32) + (mid >> 32)) & U64_MASK
        res = PortableU128(lo, hi)
        assert res.to_int() == self.m_lo * b
        return res

    def add(self, other: "PortableU128") -> "PortableU128":
        lo = (self.m_lo + other.m_lo) & U64_MASK
        carry = 1 if lo < self.m_lo else 0
        hi = self.m_hi + other.m_hi + carry
        assert hi <= U64_MASK, "uint128_t addition overflow"
        res = PortableU128(lo, hi)
        assert res.to_int() == self.to_int() + other.to_int()
        return res

    def rshift(self, n: int) -> "PortableU128":
        assert 0 < n < 64, "p521.cpp:62 shift precondition violated"
        lo = ((self.m_lo >> n) | (self.m_hi << (64 - n))) & U64_MASK
        hi = self.m_hi >> n
        res = PortableU128(lo, hi)
        assert res.to_int() == (self.to_int() >> n)
        return res


class CppP521Model:
    """Bit-exact model of src/crypto/p521.cpp with selectable native/portable 128-bit backend."""

    def __init__(self, portable: bool = False):
        self.portable = portable
        self.max_limb_seen = 0
        self.max_col_seen = 0
        self.B_FE = self.fe_from_bytes(B.to_bytes(ELEMENT_SIZE, "big"))
        self.GX_FE = self.fe_from_bytes(GX.to_bytes(ELEMENT_SIZE, "big"))
        self.GY_FE = self.fe_from_bytes(GY.to_bytes(ELEMENT_SIZE, "big"))
        self.G_AFF = (self.GX_FE, self.GY_FE)
        self.FE_ZERO = [0] * LIMBS
        self.FE_ONE = [1] + [0] * (LIMBS - 1)

    def _check_limbs(self, a):
        for v in a:
            assert 0 <= v < LIMB_BOUND, f"limb {v} exceeded 2^59"
            if v > self.max_limb_seen:
                self.max_limb_seen = v

    @staticmethod
    def get_bit(be: bytes, i: int) -> int:
        byte = i // 8
        if byte >= len(be):
            return 0
        return (be[len(be) - 1 - byte] >> (i % 8)) & 1

    def carry(self, a):
        c = 0
        for i in range(LIMBS - 1):
            t = a[i] + c
            c = t >> LIMB_BITS
            a[i] = t & LIMB_MASK
        t = a[LIMBS - 1] + c
        c = t >> TOP_BITS
        a[LIMBS - 1] = t & TOP_MASK
        a[0] += c
        self._check_limbs(a)

    def normalize(self, a):
        a = list(a)
        self.carry(a)
        self.carry(a)
        is_p = a[LIMBS - 1] == TOP_MASK
        for i in range(LIMBS - 1):
            is_p = is_p and (a[i] == LIMB_MASK)
        if is_p:
            return [0] * LIMBS
        return a

    def add(self, a, b):
        self._check_limbs(a)
        self._check_limbs(b)
        r = [a[i] + b[i] for i in range(LIMBS)]
        self.carry(r)
        return r

    def sub(self, a, b):
        self._check_limbs(a)
        self._check_limbs(b)
        r = [a[i] + 4 * LIMB_MASK - b[i] for i in range(LIMBS - 1)]
        r.append(a[LIMBS - 1] + 4 * TOP_MASK - b[LIMBS - 1])
        self.carry(r)
        return r

    def _reduce_native(self, cols):
        for c in cols:
            assert 0 <= c < COL_BOUND
            if c > self.max_col_seen:
                self.max_col_seen = c
        c = list(cols)
        r = [0] * LIMBS
        for i in range(LIMBS - 1):
            r[i] = c[i] & LIMB_MASK
            c[i + 1] += c[i] >> LIMB_BITS
        r[8] = c[8] & LIMB_MASK
        top = c[8] >> LIMB_BITS
        carry = top + top + r[0]
        r[0] = carry & LIMB_MASK
        r[1] += carry >> LIMB_BITS
        self._check_limbs(r)
        return r

    def _reduce_portable(self, cols_p, cols_n):
        c = list(cols_p)
        for cp, cn in zip(c, cols_n):
            val = cp.to_int()
            assert val == cn and val < COL_BOUND
            if val > self.max_col_seen:
                self.max_col_seen = val
        r = [0] * LIMBS
        for i in range(LIMBS - 1):
            r[i] = c[i].to_u64() & LIMB_MASK
            c[i + 1] = c[i + 1].add(c[i].rshift(LIMB_BITS))
        r[8] = c[8].to_u64() & LIMB_MASK
        top = c[8].rshift(LIMB_BITS)
        carry = top.add(top).add(PortableU128(r[0], 0))
        r[0] = carry.to_u64() & LIMB_MASK
        r[1] += carry.rshift(LIMB_BITS).to_u64()
        self._check_limbs(r)
        r_native = self._reduce_native(cols_n)
        assert r == r_native, "portable uint128_t diverged from native __int128"
        return r

    def mul(self, a, b):
        self._check_limbs(a)
        self._check_limbs(b)
        y2 = [2 * b[i] for i in range(LIMBS)]
        cols_n = [0] * LIMBS
        for k in range(LIMBS):
            s = 0
            for i in range(LIMBS):
                j = k - i
                if j >= 0:
                    s += a[i] * b[j]
                else:
                    s += a[i] * y2[j + LIMBS]
            cols_n[k] = s
        if not self.portable:
            return self._reduce_native(cols_n)
        cols_p = []
        for k in range(LIMBS):
            acc = PortableU128(0, 0)
            for i in range(LIMBS):
                j = k - i
                rhs = b[j] if j >= 0 else y2[j + LIMBS]
                acc = acc.add(PortableU128(a[i], 0).mul_u64(rhs))
            cols_p.append(acc)
        return self._reduce_portable(cols_p, cols_n)

    def sqr(self, a):
        self._check_limbs(a)
        x = a
        x2 = [2 * v for v in x]
        x4 = [4 * v for v in x]
        # Exact column schedule from p521.cpp:243-251
        terms = [
            [(x[0], x[0]), (x[1], x4[8]), (x[2], x4[7]), (x[3], x4[6]), (x[4], x4[5])],
            [(x[0], x2[1]), (x[2], x4[8]), (x[3], x4[7]), (x[4], x4[6]), (x[5], x2[5])],
            [(x[0], x2[2]), (x[1], x[1]), (x[3], x4[8]), (x[4], x4[7]), (x[5], x4[6])],
            [(x[0], x2[3]), (x[1], x2[2]), (x[4], x4[8]), (x[5], x4[7]), (x[6], x2[6])],
            [(x[0], x2[4]), (x[1], x2[3]), (x[2], x[2]), (x[5], x4[8]), (x[6], x4[7])],
            [(x[0], x2[5]), (x[1], x2[4]), (x[2], x2[3]), (x[6], x4[8]), (x[7], x2[7])],
            [(x[0], x2[6]), (x[1], x2[5]), (x[2], x2[4]), (x[3], x[3]), (x[7], x4[8])],
            [(x[0], x2[7]), (x[1], x2[6]), (x[2], x2[5]), (x[3], x2[4]), (x[8], x2[8])],
            [(x[0], x2[8]), (x[1], x2[7]), (x[2], x2[6]), (x[3], x2[5]), (x[4], x[4])],
        ]
        cols_n = [sum(u * v for u, v in t) for t in terms]
        if not self.portable:
            return self._reduce_native(cols_n)
        cols_p = []
        for t in terms:
            acc = PortableU128(0, 0)
            for u, v in t:
                acc = acc.add(PortableU128(u, 0).mul_u64(v))
            cols_p.append(acc)
        return self._reduce_portable(cols_p, cols_n)

    def mul_pow2(self, a, k):
        for _ in range(k):
            a = self.add(a, a)
        return a

    def is_zero(self, a) -> bool:
        n = self.normalize(a)
        acc = 0
        for limb in n:
            acc |= limb
        return acc == 0

    def is_odd(self, a) -> bool:
        n = self.normalize(a)
        return bool(n[0] & 1)

    def negate(self, a):
        return self.sub(self.FE_ZERO, a)

    def sqr_n(self, a, n):
        for _ in range(n):
            a = self.sqr(a)
        return a

    def pow2_519m1(self, a):
        x1 = a
        x2 = self.mul(self.sqr_n(x1, 1), x1)
        x3 = self.mul(self.sqr_n(x2, 1), x1)
        x4 = self.mul(self.sqr_n(x2, 2), x2)
        x7 = self.mul(self.sqr_n(x4, 3), x3)
        x8 = self.mul(self.sqr_n(x4, 4), x4)
        x16 = self.mul(self.sqr_n(x8, 8), x8)
        x32 = self.mul(self.sqr_n(x16, 16), x16)
        x64 = self.mul(self.sqr_n(x32, 32), x32)
        x128 = self.mul(self.sqr_n(x64, 64), x64)
        x256 = self.mul(self.sqr_n(x128, 128), x128)
        x512 = self.mul(self.sqr_n(x256, 256), x256)
        return self.mul(self.sqr_n(x512, 7), x7)

    def inverse(self, a):
        return self.mul(self.sqr_n(self.pow2_519m1(a), 2), a)

    def sqrt(self, a):
        root = self.sqr_n(a, 519)
        if not self.is_zero(self.sub(self.sqr(root), a)):
            return None
        return root

    def fe_from_bytes(self, be: bytes):
        assert len(be) == ELEMENT_SIZE
        if be[0] > 1:
            return None
        r = [0] * LIMBS
        all_ones = True
        for i in range(BITS):
            bit = self.get_bit(be, i)
            all_ones = all_ones and bool(bit)
            r[i // LIMB_BITS] |= bit << (i % LIMB_BITS)
        if all_ones:
            return None
        return r

    def fe_to_bytes(self, a) -> bytes:
        n = self.normalize(a)
        out = bytearray(ELEMENT_SIZE)
        for i in range(BITS):
            if (n[i // LIMB_BITS] >> (i % LIMB_BITS)) & 1:
                out[ELEMENT_SIZE - 1 - i // 8] |= 1 << (i % 8)
        return bytes(out)

    def jac_from_affine(self, aff):
        return (aff[0], aff[1], list(self.FE_ONE), False)

    def jac_double(self, a):
        if a[3]:
            return (self.FE_ZERO, self.FE_ZERO, self.FE_ZERO, True)
        ax, ay, az, _ = a
        delta = self.sqr(az)
        gamma = self.sqr(ay)
        beta = self.mul(ax, gamma)
        t = self.mul(self.sub(ax, delta), self.add(ax, delta))
        alpha = self.add(self.mul_pow2(t, 1), t)
        rx = self.sub(self.sqr(alpha), self.mul_pow2(beta, 3))
        rz = self.sub(self.sub(self.sqr(self.add(ay, az)), gamma), delta)
        ry = self.sub(self.mul(alpha, self.sub(self.mul_pow2(beta, 2), rx)), self.mul_pow2(self.sqr(gamma), 3))
        return (rx, ry, rz, False)

    def jac_add_affine(self, a, b, trace=None, bit_idx=None, addend_name=None):
        if a[3]:
            if trace is not None:
                trace["from_inf"] += 1
            return self.jac_from_affine(b)
        ax, ay, az, _ = a
        bx, by = b
        z1z1 = self.sqr(az)
        u2 = self.mul(bx, z1z1)
        s2 = self.mul(by, self.mul(az, z1z1))
        h = self.sub(u2, ax)
        r = self.sub(s2, ay)
        if self.is_zero(h):
            if self.is_zero(r):
                if trace is not None:
                    trace["equal_double"] += 1
                    trace["events"].append({"branch": "L397_double", "bit": bit_idx, "addend": addend_name})
                return self.jac_double(a)
            if trace is not None:
                trace["opposite_cancel"] += 1
                trace["events"].append({"branch": "L398_cancel", "bit": bit_idx, "addend": addend_name})
            return (self.FE_ZERO, self.FE_ZERO, self.FE_ZERO, True)
        if trace is not None:
            trace["general_add"] += 1
        hh = self.sqr(h)
        hhh = self.mul(h, hh)
        v = self.mul(ax, hh)
        ox = self.sub(self.sub(self.sqr(r), hhh), self.mul_pow2(v, 1))
        oy = self.sub(self.mul(r, self.sub(v, ox)), self.mul(ay, hhh))
        oz = self.mul(az, h)
        return (ox, oy, oz, False)

    def jac_to_affine(self, a):
        if a[3]:
            return None
        zinv = self.inverse(a[2])
        zinv2 = self.sqr(zinv)
        return (self.mul(a[0], zinv2), self.mul(a[1], self.mul(zinv, zinv2)))

    def lift_x(self, pk_bytes: bytes):
        if len(pk_bytes) != PUBKEY_SIZE:
            return None
        x = self.fe_from_bytes(pk_bytes)
        if x is None:
            return None
        three = self.add(self.FE_ONE, self.add(self.FE_ONE, self.FE_ONE))
        rhs = self.add(self.mul(self.sub(self.sqr(x), three), x), self.B_FE)
        y = self.sqrt(rhs)
        if y is None:
            return None
        if self.is_odd(y):
            y = self.negate(y)
        return (x, y)

    def verify(self, pk_bytes: bytes, sig_bytes: bytes, msg: bytes, capture_trace: bool = False):
        P_aff = self.lift_x(pk_bytes)
        pk_valid = P_aff is not None
        trace = {"from_inf": 0, "equal_double": 0, "opposite_cancel": 0, "general_add": 0, "g_minus_p_inf": False, "events": []}
        if not pk_valid or len(sig_bytes) != SIGNATURE_SIZE:
            return ({"pubkey_valid": pk_valid, "valid": False}, trace) if capture_trace else {"pubkey_valid": pk_valid, "valid": False}
        r_bytes = sig_bytes[:ELEMENT_SIZE]
        s_bytes = sig_bytes[ELEMENT_SIZE:]
        if self.fe_from_bytes(r_bytes) is None:
            return ({"pubkey_valid": True, "valid": False}, trace) if capture_trace else {"pubkey_valid": True, "valid": False}
        if not (s_bytes < CURVE_N_BYTES):
            return ({"pubkey_valid": True, "valid": False}, trace) if capture_trace else {"pubkey_valid": True, "valid": False}
        e_bytes = challenge_bytes(r_bytes, pk_bytes, msg)
        neg_p = (P_aff[0], self.negate(P_aff[1]))
        g_minus_p = self.jac_to_affine(self.jac_add_affine(self.jac_from_affine(self.G_AFF), neg_p))
        trace["g_minus_p_inf"] = g_minus_p is None
        acc = (self.FE_ZERO, self.FE_ZERO, self.FE_ZERO, True)
        for i in range(BITS - 1, -1, -1):
            acc = self.jac_double(acc)
            sb = self.get_bit(s_bytes, i)
            eb = self.get_bit(e_bytes, i)
            if sb and eb:
                if g_minus_p is not None:
                    acc = self.jac_add_affine(acc, g_minus_p, trace, i, "G-P")
            elif sb:
                acc = self.jac_add_affine(acc, self.G_AFF, trace, i, "G")
            elif eb:
                acc = self.jac_add_affine(acc, neg_p, trace, i, "-P")
        R_aff = self.jac_to_affine(acc)
        if R_aff is None:
            ok = False
        elif self.is_odd(R_aff[1]):
            ok = False
        else:
            ok = self.fe_to_bytes(R_aff[0]) == r_bytes
        res = {"pubkey_valid": True, "valid": ok}
        return (res, trace) if capture_trace else res


# ---------------------------------------------------------------------------
# Model 4: Profile II patched Rust bdk_p521 (complete projective RCB 2015 Alg. 4)
# ---------------------------------------------------------------------------
def rcb_add(p1, p2):
    """Renes-Costello-Batina (2015) Alg. 4 complete projective addition for a = -3."""
    X1, Y1, Z1 = p1
    X2, Y2, Z2 = p2
    t0 = (X1 * X2) % P
    t1 = (Y1 * Y2) % P
    t2 = (Z1 * Z2) % P
    t3 = ((X1 + Y1) * (X2 + Y2) - (t0 + t1)) % P
    t4 = ((Y1 + Z1) * (Y2 + Z2) - (t1 + t2)) % P
    Y3 = ((X1 + Z1) * (X2 + Z2) - (t0 + t2)) % P
    Z3 = (B * t2) % P
    X3 = (Y3 - Z3) % P
    X3 = (3 * X3) % P
    Z3 = (t1 - X3) % P
    X3 = (t1 + X3) % P
    Y3 = (B * Y3 - 3 * t2 - t0) % P
    Y3 = (3 * Y3) % P
    t0 = (3 * t0 - 3 * t2) % P
    t1_new = (t4 * Y3) % P
    t2_new = (t0 * Y3) % P
    Y3_out = (X3 * Z3 + t2_new) % P
    X3_out = (t3 * X3 - t1_new) % P
    Z3_out = (t4 * Z3 + t3 * t0) % P
    return (X3_out, Y3_out, Z3_out)


def rcb_mul(k: int, pt):
    acc = (0, 1, 0)  # projective identity
    for i in range(k.bit_length() - 1, -1, -1):
        acc = rcb_add(acc, acc)
        if (k >> i) & 1:
            acc = rcb_add(acc, pt)
    return acc


def rust_profile2_lift_x(pk_bytes: bytes):
    """Profile II patched bdk_p521::lift_x: entry high-bit + < p guard, canonical mod-p parity."""
    if len(pk_bytes) != PUBKEY_SIZE:
        return None
    if (pk_bytes[0] & 0xFE) != 0:
        return None
    x = int.from_bytes(pk_bytes, "big")
    if x >= P:
        return None
    rhs = (pow(x, 3, P) - 3 * x + B) % P
    y = pow(rhs, (P + 1) // 4, P)
    if (y * y) % P != rhs:
        return None
    # Canonical [0, p-1] byte serialization prior to parity check (Profile II Hunk 1.9)
    y_bytes = (y % P).to_bytes(ELEMENT_SIZE, "big")
    if (y_bytes[ELEMENT_SIZE - 1] & 1) == 1:
        y = (P - y) % P
    return (x, y)


def rust_profile2_verify(pk_bytes: bytes, sig_bytes: bytes, msg: bytes) -> dict:
    pt = rust_profile2_lift_x(pk_bytes)
    pk_valid = pt is not None
    if not pk_valid or len(sig_bytes) != SIGNATURE_SIZE:
        return {"pubkey_valid": pk_valid, "valid": False}
    r_bytes = sig_bytes[:ELEMENT_SIZE]
    s_bytes = sig_bytes[ELEMENT_SIZE:]
    # Profile II entry guards: (byte[0] & 0xfe) == 0 and r < p, s < n
    if (r_bytes[0] & 0xFE) != 0 or int.from_bytes(r_bytes, "big") >= P:
        return {"pubkey_valid": True, "valid": False}
    if (s_bytes[0] & 0xFE) != 0 or int.from_bytes(s_bytes, "big") >= N:
        return {"pubkey_valid": True, "valid": False}
    s = int.from_bytes(s_bytes, "big")
    e = challenge_int(r_bytes, pk_bytes, msg)
    # ProjectivePoint::generator() * s - ProjectivePoint::from(point) * e
    sG = rcb_mul(s, (GX, GY, 1))
    neg_eP = rcb_mul(e, (pt[0], (P - pt[1]) % P, 1))
    R_proj = rcb_add(sG, neg_eP)
    if R_proj[2] == 0:
        return {"pubkey_valid": True, "valid": False}
    z_inv = pow(R_proj[2], -1, P)
    rx = (R_proj[0] * z_inv) % P
    ry = (R_proj[1] * z_inv) % P
    # Canonical [0, p-1] byte parity check (Profile II Hunk 1.9)
    ry_bytes = ry.to_bytes(ELEMENT_SIZE, "big")
    rx_bytes = rx.to_bytes(ELEMENT_SIZE, "big")
    ok = ((ry_bytes[ELEMENT_SIZE - 1] & 1) == 0) and (rx_bytes == r_bytes)
    return {"pubkey_valid": True, "valid": ok}


# ---------------------------------------------------------------------------
# Polynomial root-finder for Class 8 small-y keys (x^3 - 3x + (B - y^2) = 0 mod P)
# ---------------------------------------------------------------------------
def _poly_trim(a):
    while a and a[-1] == 0:
        a.pop()
    return a


def _poly_mod(a, b):
    a = list(a)
    inv_lc = pow(b[-1], -1, P)
    db = len(b) - 1
    while len(a) - 1 >= db:
        coeff = (a[-1] * inv_lc) % P
        sh = len(a) - 1 - db
        for i in range(db + 1):
            a[sh + i] = (a[sh + i] - coeff * b[i]) % P
        _poly_trim(a)
    return a


def _poly_mul_mod(a, b, m):
    res = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                res[i + j] = (res[i + j] + ai * bj) % P
    return _poly_mod(_poly_trim(res), m)


def _poly_pow_mod(base, exp, m):
    res = [1]
    cur = _poly_mod(base, m)
    while exp > 0:
        if exp & 1:
            res = _poly_mul_mod(res, cur, m)
        cur = _poly_mul_mod(cur, cur, m)
        exp >>= 1
    return res


def _poly_gcd(a, b):
    while b:
        a, b = b, _poly_mod(a, b)
    if a:
        inv = pow(a[-1], -1, P)
        a = [(c * inv) % P for c in a]
    return a


def smallest_x_for_y(y: int) -> int:
    c0 = (B - y * y) % P
    f = [c0, (-3) % P, 0, 1]
    xp = _poly_pow_mod([0, 1], P, f)
    while len(xp) < 2:
        xp.append(0)
    xp[1] = (xp[1] - 1) % P
    _poly_trim(xp)
    g = _poly_gcd(f, xp)
    assert len(g) >= 2, f"no root for y={y}"
    roots = []
    stack = [g]
    seed = 100 + y * 17
    while stack:
        h = stack.pop()
        if len(h) == 2:
            roots.append((-h[0]) % P)
            continue
        while True:
            seed += 1
            a = int.from_bytes(hashlib.sha256(f"TVS-000068/cz/{seed}".encode()).digest(), "big") % P
            t = _poly_pow_mod([a, 1], (P - 1) // 2, h)
            if not t:
                t = [P - 1]
            else:
                t[0] = (t[0] - 1) % P
            _poly_trim(t)
            d = _poly_gcd(h, t)
            if 1 < len(d) < len(h):
                q = [0] * (len(h) - len(d) + 1)
                rem = list(h)
                inv_lc = pow(d[-1], -1, P)
                dd = len(d) - 1
                while len(rem) - 1 >= dd:
                    coeff = (rem[-1] * inv_lc) % P
                    sh = len(rem) - 1 - dd
                    q[sh] = coeff
                    for i in range(dd + 1):
                        rem[sh + i] = (rem[sh + i] - coeff * d[i]) % P
                    _poly_trim(rem)
                stack.append(d)
                stack.append(_poly_trim(q))
                break
    x = min(roots)
    assert (pow(x, 3, P) - 3 * x + B - y * y) % P == 0
    return x


def flip_bit0(buf: bytes) -> bytes:
    b = bytearray(buf)
    b[-1] ^= 1
    return bytes(b)


def set_high_byte(buf: bytes, mask: int) -> bytes:
    b = bytearray(buf)
    b[0] |= mask
    return bytes(b)


def build_vectors():
    cpp_native = CppP521Model(portable=False)
    cpp_portable = CppP521Model(portable=True)

    rows = []

    def add_row(slug, cls, pk_bytes, sig_bytes, msg, reason, notes=None, expect_valid=None, expect_pk_valid=None, record_trace=False):
        r1 = ref_verify(pk_bytes, sig_bytes, msg)
        r2, trace = cpp_native.verify(pk_bytes, sig_bytes, msg, capture_trace=True)
        r3 = cpp_portable.verify(pk_bytes, sig_bytes, msg, capture_trace=False)
        r4 = rust_profile2_verify(pk_bytes, sig_bytes, msg)
        assert r1 == r2 == r3 == r4, f"4-way disagreement on {slug}: {r1} {r2} {r3} {r4}"
        if expect_valid is not None:
            assert r1["valid"] is expect_valid, f"{slug}: expected valid={expect_valid}, got {r1}"
        if expect_pk_valid is not None:
            assert r1["pubkey_valid"] is expect_pk_valid, f"{slug}: expected pk_valid={expect_pk_valid}, got {r1}"
        row = {
            "format": "shrincs-vector/1",
            "id": f"TVS-000068/{slug}",
            "class": cls,
            "op": "p521_verify_schnorr",
            "input": {
                "pubkey": pk_bytes.hex(),
                "sig": sig_bytes.hex(),
                "msg": msg.hex(),
            },
            "expected": r1,
            "lane_models": {
                "cpp_int128_model": r2,
                "cpp_portable_uint128_model": r3,
                "rust_bdk_p521_profile2_model": r4,
                "python_p521_ref": r1,
            },
            "reason": reason,
        }
        if notes is None:
            notes = {}
        else:
            notes = dict(notes)
        if record_trace:
            notes["addaffine_trace"] = trace
        if notes:
            row["notes"] = notes
        rows.append(row)

    # -----------------------------------------------------------------------
    # Class 1: sk = 1 (P = G, G - P = O infinity precomputation)
    # -----------------------------------------------------------------------
    m1 = b"TVS-000068/c1-sk1/v1"
    pk1, sig1, k1 = ref_sign(1, m1)
    add_row(
        "c1-sk1-valid", "1-sk1", pk1, sig1, m1,
        "Valid signature for sk=1 (P=G): p521.cpp g_minus_p is infinity and every (s_bit && e_bit) step skips AddAffine.",
        notes={"sk": 1, "nonce_k_hex": f"{k1:0132x}"},
        expect_valid=True, expect_pk_valid=True, record_trace=True,
    )
    pk1_e, sig1_e, k1_e = ref_sign(1, b"")
    add_row(
        "c1-sk1-empty-msg-valid", "1-sk1", pk1_e, sig1_e, b"",
        "Valid signature for sk=1 (P=G) over empty 0-byte message.",
        notes={"sk": 1, "nonce_k_hex": f"{k1_e:0132x}"},
        expect_valid=True, expect_pk_valid=True, record_trace=True,
    )
    add_row(
        "c1-sk1-s-bit0", "1-sk1", pk1, sig1[:66] + flip_bit0(sig1[66:]), m1,
        "Mutation of c1-sk1-valid with bit 0 of s flipped.",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c1-sk1-r-bit0", "1-sk1", pk1, flip_bit0(sig1[:66]) + sig1[66:], m1,
        "Mutation of c1-sk1-valid with bit 0 of r flipped (alters challenge and R.x check).",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c1-sk1-msg-append", "1-sk1", pk1, sig1, m1 + b"\x00",
        "Mutation of c1-sk1-valid with one zero byte appended to message.",
        expect_valid=False, expect_pk_valid=True,
    )
    _, sig1_fp, _ = ref_sign(1, m1, flip_p=True)
    add_row(
        "c1-sk1-flip-p", "1-sk1", pk1, sig1_fp, m1,
        "Signed with negated secret key d = n - 1 under sk=1 x-only pubkey G: must reject.",
        expect_valid=False, expect_pk_valid=True,
    )
    _, sig1_fr, _ = ref_sign(1, m1, flip_r=True)
    add_row(
        "c1-sk1-flip-r", "1-sk1", pk1, sig1_fr, m1,
        "Signed with odd-y nonce point R under sk=1: must reject on even-y R check.",
        expect_valid=False, expect_pk_valid=True,
    )

    # -----------------------------------------------------------------------
    # Class 2: Valid curve point x = 0 (y_even = 0x012df136...0b078)
    # -----------------------------------------------------------------------
    zero66 = bytes(66)
    y0_even = ref_lift_x_bytes(zero66)[1]
    assert y0_even == 0x012df13601594a883ef2d935e44bb90bf4d6619b74e52af7552f97769011c0719eb439cfab2a88d40fe59a2bed1f43557169a2d0a2ccd280c607b92bbf51ffe0b078
    add_row(
        "c2-x0-pk-zero-sig", "2-x0", zero66, bytes(132), b"",
        "Valid curve point x=0 as pubkey with all-zero signature (r=0, s=0): pubkey valid, verify rejects.",
        notes={"y_even_hex": f"{y0_even:0132x}"},
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c2-x0-pk-r-gx-s-1", "2-x0", zero66, GX.to_bytes(66, "big") + (1).to_bytes(66, "big"), b"TVS-000068/c2",
        "Valid curve point x=0 as pubkey with in-range (r=x(G), s=1): pubkey valid, equation fails.",
        notes={"y_even_hex": f"{y0_even:0132x}"},
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c2-x0-pk-s-n-minus-1", "2-x0", zero66, zero66 + (N - 1).to_bytes(66, "big"), b"TVS-000068/c2-n1",
        "Valid curve point x=0 as pubkey with r=0 and maximum valid scalar s=n-1: equation fails.",
        notes={"y_even_hex": f"{y0_even:0132x}"},
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c2-r-zero-valid-pk", "2-x0", pk1, zero66 + sig1[66:], m1,
        "Valid pubkey (sk=1) with r replaced by valid curve coordinate 0: passes r<p, equation fails.",
        expect_valid=False, expect_pk_valid=True,
    )

    # -----------------------------------------------------------------------
    # Class 3: Invalid all-ones Mersenne zero x = p = 2^521 - 1 (FND-025472)
    # -----------------------------------------------------------------------
    p_bytes = P.to_bytes(66, "big")
    p_minus_1_bytes = (P - 1).to_bytes(66, "big")
    add_row(
        "c3-pk-eq-p-zero-sig", "3-x-eq-p", p_bytes, bytes(132), b"",
        "Pubkey x=p=2^521-1 (0x01ff..ff, non-canonical encoding of 0): pubkey invalid, verify rejects (FND-025472).",
        expect_valid=False, expect_pk_valid=False,
    )
    add_row(
        "c3-pk-eq-p-valid-sig", "3-x-eq-p", p_bytes, sig1, m1,
        "Pubkey x=p=0x01ff..ff paired with a valid-format signature: isolates key rejection from sig parsing (FND-025472).",
        expect_valid=False, expect_pk_valid=False,
    )
    add_row(
        "c3-r-eq-p", "3-x-eq-p", pk1, p_bytes + sig1[66:], m1,
        "Signature r=p=0x01ff..ff under valid pubkey: rejected at entry in C++/Python/Profile-II Rust (and at byte compare in pinned Rust).",
        expect_valid=False, expect_pk_valid=True,
    )
    y_pm1_even = ref_lift_x_bytes(p_minus_1_bytes)[1]
    add_row(
        "c3-pk-p-minus-1", "3-x-eq-p", p_minus_1_bytes, zero66 + (1).to_bytes(66, "big"), b"TVS-000068/c3-pm1",
        "Largest canonical field element x=p-1 (0x01ff..fe) is on P-521 (b+2 is QR mod p): pubkey valid, equation fails.",
        notes={"y_even_hex": f"{y_pm1_even:0132x}"},
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c3-r-p-minus-1", "3-x-eq-p", pk1, p_minus_1_bytes + sig1[66:], m1,
        "Signature r=p-1 (0x01ff..fe) passes r<p range check under valid pubkey, fails Schnorr equation.",
        expect_valid=False, expect_pk_valid=True,
    )

    # -----------------------------------------------------------------------
    # Class 4: Non-zero top-7-bit high byte (byte[0] & 0xfe) != 0 in pk, r, s
    # -----------------------------------------------------------------------
    m5 = b"TVS-000068/c5-base"
    pk5, sig5, k5 = ref_sign(7, m5)
    for mask in (0x02, 0x04, 0x10, 0x80, 0xFE):
        add_row(
            f"c4-pk-hi{mask:02x}", "4-high-bits", set_high_byte(pk5, mask), sig5, m5,
            f"Pubkey with high byte OR 0x{mask:02x} ((byte[0]&0xfe)!=0): pubkey invalid, verify rejects.",
            expect_valid=False, expect_pk_valid=False,
        )
        add_row(
            f"c4-r-hi{mask:02x}", "4-high-bits", pk5, set_high_byte(sig5[:66], mask) + sig5[66:], m5,
            f"Signature r with high byte OR 0x{mask:02x} ((byte[0]&0xfe)!=0): r>=2^521 rejected.",
            expect_valid=False, expect_pk_valid=True,
        )
        add_row(
            f"c4-s-hi{mask:02x}", "4-high-bits", pk5, sig5[:66] + set_high_byte(sig5[66:], mask), m5,
            f"Signature s with high byte OR 0x{mask:02x} ((byte[0]&0xfe)!=0): s>=2^521>n rejected.",
            expect_valid=False, expect_pk_valid=True,
        )
    # Remaining 3 single-bit masks (0x08, 0x20, 0x40) so all 7 high bits are individually exercised
    add_row(
        "c4-pk-hi08", "4-high-bits", set_high_byte(pk5, 0x08), sig5, m5,
        "Pubkey with high byte OR 0x08 (bit 3 of byte 0 set): pubkey invalid, verify rejects.",
        expect_valid=False, expect_pk_valid=False,
    )
    add_row(
        "c4-r-hi20", "4-high-bits", pk5, set_high_byte(sig5[:66], 0x20) + sig5[66:], m5,
        "Signature r with high byte OR 0x20 (bit 5 of byte 0 set): r>=2^521 rejected.",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c4-s-hi40", "4-high-bits", pk5, sig5[:66] + set_high_byte(sig5[66:], 0x40), m5,
        "Signature s with high byte OR 0x40 (bit 6 of byte 0 set): s>=2^521>n rejected.",
        expect_valid=False, expect_pk_valid=True,
    )
    # Exact mod-p wrap values (pk + p, r + p, p + 1)
    pk5_plus_p = (int.from_bytes(pk5, "big") + P).to_bytes(66, "big")
    r5_plus_p = (int.from_bytes(sig5[:66], "big") + P).to_bytes(66, "big")
    p_plus_1 = (P + 1).to_bytes(66, "big")
    add_row(
        "c4-pk-plus-p", "4-high-bits", pk5_plus_p, sig5, m5,
        "Non-canonical pubkey pk + p (same residue mod p as valid pk5, byte[0]>=0x02): must reject.",
        expect_valid=False, expect_pk_valid=False,
    )
    add_row(
        "c4-r-plus-p", "4-high-bits", pk5, r5_plus_p + sig5[66:], m5,
        "Non-canonical signature r + p (same residue mod p as valid r5, byte[0]>=0x02): must reject.",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c4-pk-p-plus-1", "4-high-bits", p_plus_1, bytes(132), b"",
        "Pubkey p + 1 = 2^521 (0x0200..00, congruent to valid curve x=1 mod p): must reject.",
        expect_valid=False, expect_pk_valid=False,
    )

    # -----------------------------------------------------------------------
    # Class 5: Scalar boundary s = n, n+1, s+n, p vs in-range s = 0, 1, n-1
    # -----------------------------------------------------------------------
    add_row(
        "c5-valid-base", "5-s-bounds", pk5, sig5, m5,
        "Valid base signature (sk=7, odd y(7G) -> d_even=n-7) used for Class 4 and Class 5 scalar mutations.",
        notes={"sk": 7, "d_even_negated": True, "nonce_k_hex": f"{k5:0132x}"},
        expect_valid=True, expect_pk_valid=True,
    )
    add_row(
        "c5-s-eq-n", "5-s-bounds", pk5, sig5[:66] + CURVE_N_BYTES, m5,
        "Scalar s = n (exact curve order): rejected by s < n range gate.",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c5-s-eq-n-plus-1", "5-s-bounds", pk5, sig5[:66] + (N + 1).to_bytes(66, "big"), m5,
        "Scalar s = n + 1 (congruent to 1 mod n, byte[0]=0x01): rejected by s < n range gate.",
        expect_valid=False, expect_pk_valid=True,
    )
    s5_int = int.from_bytes(sig5[66:], "big")
    add_row(
        "c5-s-plus-n", "5-s-bounds", pk5, sig5[:66] + (s5_int + N).to_bytes(66, "big"), m5,
        "Scalar s_valid + n (same scalar mod n as c5-valid-base): rejected by s < n range gate.",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c5-s-eq-p", "5-s-bounds", pk5, sig5[:66] + p_bytes, m5,
        "Scalar s = p = 2^521 - 1 (0x01ff..ff; top 7 bits zero yet s > n): rejected by s < n range gate.",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c5-s-zero", "5-s-bounds", pk5, sig5[:66] + zero66, m5,
        "Scalar s = 0 (valid lower scalar boundary; passes s < n gate, fails Schnorr equation).",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c5-s-one", "5-s-bounds", pk5, sig5[:66] + (1).to_bytes(66, "big"), m5,
        "Scalar s = 1 (passes s < n gate, fails Schnorr equation).",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c5-s-n-minus-1", "5-s-bounds", pk5, sig5[:66] + (N - 1).to_bytes(66, "big"), m5,
        "Scalar s = n - 1 (valid upper scalar boundary; passes s < n gate, fails Schnorr equation).",
        expect_valid=False, expect_pk_valid=True,
    )

    # -----------------------------------------------------------------------
    # Class 6: Mid-loop AddAffine equal-point doubling (L397) & cancel (L398)
    # -----------------------------------------------------------------------
    # 6a: sk = 4 (P = -4G, -P = +4G), AddAffine(4G, 4G) equal-point doubling at bit 509
    p4 = ref_point_mul(4, G)
    pk4 = p4[0].to_bytes(66, "big")
    d4_even = N - 4
    k4 = (3 << 511) + int.from_bytes(hashlib.sha256(b"TVS-000068/c6-sk4").digest(), "big")
    R4 = ref_point_mul(k4, G)
    while R4[1] & 1:
        k4 += 1
        R4 = ref_point_add(R4, G)
    r4_bytes = R4[0].to_bytes(66, "big")
    m6_dbl = b"TVS-000068/c6-sk4-dbl/" + (21).to_bytes(4, "big")
    e6_dbl = challenge_int(r4_bytes, pk4, m6_dbl)
    s6_dbl = (k4 + e6_dbl * d4_even) % N
    sig6_dbl = r4_bytes + s6_dbl.to_bytes(66, "big")
    add_row(
        "c6-sk4-double-valid", "6-addaffine", pk4, sig6_dbl, m6_dbl,
        "Valid sk=4 signature reaching AddAffine(4G, 4G) equal-point doubling (p521.cpp:397) at bit 509 followed by 392 loop additions (FND-000669).",
        notes={"sk": 4, "d_even": "n-4", "nonce_k_hex": f"{k4:0132x}"},
        expect_valid=True, expect_pk_valid=True, record_trace=True,
    )
    assert rows[-1]["notes"]["addaffine_trace"]["equal_double"] >= 1
    add_row(
        "c6-sk4-double-s-bit0", "6-addaffine", pk4, sig6_dbl[:66] + flip_bit0(sig6_dbl[66:]), m6_dbl,
        "Mutation of c6-sk4-double-valid with bit 0 of s flipped.",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c6-sk4-double-r-bit0", "6-addaffine", pk4, flip_bit0(sig6_dbl[:66]) + sig6_dbl[66:], m6_dbl,
        "Mutation of c6-sk4-double-valid with bit 0 of r flipped.",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c6-sk4-double-msg-ext", "6-addaffine", pk4, sig6_dbl, m6_dbl + b"\x00",
        "Mutation of c6-sk4-double-valid with one byte appended to message.",
        expect_valid=False, expect_pk_valid=True,
    )

    # 6b: sk = 2 (P = 2G, -P = -2G), repeated AddAffine(2G, -2G) = O cancellation (L398)
    p2 = ref_point_mul(2, G)
    pk2 = p2[0].to_bytes(66, "big")
    d2_even = 2
    k2_c = int.from_bytes(hashlib.sha256(b"TVS-000068/c6-sk2").digest(), "big")
    R2_c = ref_point_mul(k2_c, G)
    while R2_c[1] & 1:
        k2_c += 1
        R2_c = ref_point_add(R2_c, G)
    r2_c_bytes = R2_c[0].to_bytes(66, "big")
    m6_can = b"TVS-000068/c6-sk2/" + (0).to_bytes(4, "big")
    e6_can = challenge_int(r2_c_bytes, pk2, m6_can)
    s6_can = (k2_c + e6_can * d2_even) % N
    sig6_can = r2_c_bytes + s6_can.to_bytes(66, "big")
    add_row(
        "c6-sk2-cancel-valid", "6-addaffine", pk2, sig6_can, m6_can,
        "Valid sk=2 signature reaching AddAffine(2G, -2G)=O opposite-point cancellation (p521.cpp:398) 67 times (bits 509..254) followed by non-zero additions (FND-000669).",
        notes={"sk": 2, "nonce_k_hex": f"{k2_c:0132x}"},
        expect_valid=True, expect_pk_valid=True, record_trace=True,
    )
    assert rows[-1]["notes"]["addaffine_trace"]["opposite_cancel"] >= 1
    add_row(
        "c6-sk2-cancel-s-bit0", "6-addaffine", pk2, sig6_can[:66] + flip_bit0(sig6_can[66:]), m6_can,
        "Mutation of c6-sk2-cancel-valid with bit 0 of s flipped.",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c6-sk2-cancel-r-bit0", "6-addaffine", pk2, flip_bit0(sig6_can[:66]) + sig6_can[66:], m6_can,
        "Mutation of c6-sk2-cancel-valid with bit 0 of r flipped.",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c6-sk2-cancel-msg-ext", "6-addaffine", pk2, sig6_can, m6_can + b"\x00",
        "Mutation of c6-sk2-cancel-valid with one byte appended to message.",
        expect_valid=False, expect_pk_valid=True,
    )

    # 6c: sk = 2 single signature hitting BOTH L398 cancel (bit 510) AND L397 double (bit 507)
    k2_b = N - ((1 << 509) + int.from_bytes(hashlib.sha256(b"TVS-000068/c6-sk2-both").digest(), "big"))
    R2_b = ref_point_mul(k2_b, G)
    while R2_b[1] & 1:
        k2_b -= 1
        R2_b = ref_point_add(R2_b, (GX, P - GY))
    r2_b_bytes = R2_b[0].to_bytes(66, "big")
    m6_both = b"TVS-000068/c6-sk2-both/" + (1).to_bytes(4, "big")
    e6_both = challenge_int(r2_b_bytes, pk2, m6_both)
    s6_both = (k2_b + e6_both * d2_even) % N
    sig6_both = r2_b_bytes + s6_both.to_bytes(66, "big")
    add_row(
        "c6-sk2-both-valid", "6-addaffine", pk2, sig6_both, m6_both,
        "Valid sk=2 signature hitting BOTH AddAffine(2G,-2G)=O cancel (L398, bit 510) and AddAffine(-2G,-2G) doubling (L397, bit 507) in one verification.",
        notes={"sk": 2, "nonce_k_hex": f"{k2_b:0132x}"},
        expect_valid=True, expect_pk_valid=True, record_trace=True,
    )
    assert rows[-1]["notes"]["addaffine_trace"]["opposite_cancel"] >= 1
    assert rows[-1]["notes"]["addaffine_trace"]["equal_double"] >= 1
    add_row(
        "c6-sk2-both-s-bit0", "6-addaffine", pk2, sig6_both[:66] + flip_bit0(sig6_both[66:]), m6_both,
        "Mutation of c6-sk2-both-valid with bit 0 of s flipped.",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c6-sk2-both-r-bit0", "6-addaffine", pk2, flip_bit0(sig6_both[:66]) + sig6_both[66:], m6_both,
        "Mutation of c6-sk2-both-valid with bit 0 of r flipped.",
        expect_valid=False, expect_pk_valid=True,
    )

    # -----------------------------------------------------------------------
    # Class 7: Signature where R = s*G - e*P = O (point at infinity rejected)
    # -----------------------------------------------------------------------
    m7_1 = b"TVS-000068/c7-r-inf-sk1"
    r7_1 = GX.to_bytes(66, "big")
    e7_1 = challenge_int(r7_1, pk1, m7_1)
    s7_1 = e7_1 % N
    add_row(
        "c7-r-inf-sk1", "7-r-infinity", pk1, r7_1 + s7_1.to_bytes(66, "big"), m7_1,
        "sk=1 (P=G) with s=e: s*G - e*P = O (acc stays at infinity throughout loop); must reject.",
        expect_valid=False, expect_pk_valid=True, record_trace=True,
    )
    m7_2 = b"TVS-000068/c7-r-inf-sk2"
    r7_2 = zero66
    e7_2 = challenge_int(r7_2, pk2, m7_2)
    s7_2 = (2 * e7_2) % N
    add_row(
        "c7-r-inf-sk2", "7-r-infinity", pk2, r7_2 + s7_2.to_bytes(66, "big"), m7_2,
        "sk=2 (P=2G) with r=0 and s=2*e mod n: s*G - e*P cancels to O at loop end; must reject.",
        expect_valid=False, expect_pk_valid=True, record_trace=True,
    )
    m7_3 = b"TVS-000068/c7-r-inf-odd-y"
    r7_3 = pk5
    e7_3 = challenge_int(r7_3, pk5, m7_3)
    s7_3 = ((N - 7) * e7_3) % N  # sk=7 has odd y(7G), so P = (N-7)*G
    add_row(
        "c7-r-inf-odd-y-key", "7-r-infinity", pk5, r7_3 + s7_3.to_bytes(66, "big"), m7_3,
        "sk=7 (odd y(7G), P=(n-7)*G) with s=(n-7)*e mod n: s*G - e*P = O; must reject.",
        expect_valid=False, expect_pk_valid=True,
    )

    # -----------------------------------------------------------------------
    # Class 8: Small-y curve points (FND-001080 canonical parity window < 2^64)
    # -----------------------------------------------------------------------
    for y_small in (4, 5, 7, 9, 10, 14):
        x_small = smallest_x_for_y(y_small)
        pk_sy = x_small.to_bytes(66, "big")
        y_even = y_small if (y_small & 1) == 0 else (P - y_small)
        assert ref_lift_x_bytes(pk_sy)[1] == y_even
        msg_sy = f"TVS-000068/c8-y{y_small}".encode()
        parity_note = {
            "small_y_root": y_small,
            "canonical_y_even_hex": f"{y_even:0132x}",
            "fnd_001080_note": (
                "Small y < 2^64 where unpatched p521 0.13.3 FieldElement::is_odd() can read non-canonical y+p limbs "
                "(reproduced for y=5,7,9,10,14 in FND-001080); Profile II canonical mod-p byte parity lifts y_even."
            ),
        }
        add_row(
            f"c8-small-y-{y_small}-sig", "8-small-y", pk_sy, sig1, msg_sy,
            f"Small-y curve key (y={y_small}, canonical even lift {'y' if y_small%2==0 else 'p-y'}) with mismatched valid-format signature.",
            notes=parity_note,
            expect_valid=False, expect_pk_valid=True,
        )
        add_row(
            f"c8-small-y-{y_small}-zero-sig", "8-small-y", pk_sy, bytes(132), b"",
            f"Small-y curve key (y={y_small}) with all-zero signature: pubkey valid, verify rejects.",
            notes=parity_note,
            expect_valid=False, expect_pk_valid=True,
        )

    # -----------------------------------------------------------------------
    # Class 9: Off-curve keys, malformed lengths, SHA-512 block boundaries, random controls
    # -----------------------------------------------------------------------
    for x_off in (3, 5):
        pk_off = x_off.to_bytes(66, "big")
        add_row(
            f"c9-offcurve-x{x_off}", "9-controls", pk_off, sig1, m1,
            f"Off-curve x={x_off} (x^3-3x+b is quadratic non-residue mod p): pubkey invalid, verify rejects.",
            expect_valid=False, expect_pk_valid=False,
        )
    # Malformed buffer lengths
    add_row(
        "c9-len-pk-65", "9-controls", pk1[:65], sig1, m1,
        "Truncated 65-byte pubkey: pubkey invalid, verify rejects.",
        expect_valid=False, expect_pk_valid=False,
    )
    add_row(
        "c9-len-pk-67", "9-controls", pk1 + b"\x00", sig1, m1,
        "Oversized 67-byte pubkey: pubkey invalid, verify rejects.",
        expect_valid=False, expect_pk_valid=False,
    )
    add_row(
        "c9-len-sig-131", "9-controls", pk1, sig1[:131], m1,
        "Truncated 131-byte signature under valid pubkey: verify rejects.",
        expect_valid=False, expect_pk_valid=True,
    )
    add_row(
        "c9-len-sig-133", "9-controls", pk1, sig1 + b"\x00", m1,
        "Oversized 133-byte signature under valid pubkey: verify rejects.",
        expect_valid=False, expect_pk_valid=True,
    )
    # SHA-512 block-boundary messages (128B tag + 66B r + 66B pk = 260B = 2*128 + 4 -> 107B fits 3 blocks, 108B spills to 4)
    for mlen, label in ((107, "sha512-3blk-max"), (108, "sha512-4blk-spill"), (128, "sha512-128b")):
        m_blk = bytes((i * 37 + mlen) & 0xFF for i in range(mlen))
        pk_b, sig_b, k_b = ref_sign(3, m_blk)
        add_row(
            f"c9-{label}-valid", "9-controls", pk_b, sig_b, m_blk,
            f"Valid signature (sk=3) at SHA-512 block boundary (msg len {mlen}B, total challenge input {260+mlen}B).",
            notes={"sk": 3, "msg_len": mlen, "challenge_input_bytes": 260 + mlen, "nonce_k_hex": f"{k_b:0132x}"},
            expect_valid=True, expect_pk_valid=True,
        )
    # 8 deterministic random keys (4 with even y(dG), 4 with odd y(dG)) x (1 valid + 1 flip_p/flip_r)
    even_keys = []
    odd_keys = []
    seed_i = 0
    while len(even_keys) < 4 or len(odd_keys) < 4:
        seed_i += 1
        tag = f"TVS-000068/rand-key/{seed_i}".encode()
        wide = hashlib.sha512(b"\x00" + tag).digest() + hashlib.sha512(b"\x01" + tag).digest()
        sk_r = (int.from_bytes(wide, "big") % (N - 1)) + 1
        pt_r = ref_point_mul(sk_r, G)
        if (pt_r[1] & 1) == 0 and len(even_keys) < 4:
            even_keys.append((seed_i, sk_r, "even"))
        elif (pt_r[1] & 1) == 1 and len(odd_keys) < 4:
            odd_keys.append((seed_i, sk_r, "odd"))

    for idx, (si, sk_r, ypar) in enumerate(even_keys + odd_keys):
        msg_r = f"TVS-000068/rand-msg/{idx:02d}".encode()
        pk_r, sig_r, k_r = ref_sign(sk_r, msg_r)
        add_row(
            f"c9-rand-{idx:02d}-valid", "9-controls", pk_r, sig_r, msg_r,
            f"Deterministic random key #{idx:02d} (raw y(sk*G) {ypar}), valid signature.",
            notes={"seed_index": si, "raw_y_parity": ypar, "sk_hex": f"{sk_r:0132x}", "nonce_k_hex": f"{k_r:0132x}"},
            expect_valid=True, expect_pk_valid=True,
        )
        if idx % 2 == 0:
            _, sig_bad, _ = ref_sign(sk_r, msg_r, flip_p=True)
            add_row(
                f"c9-rand-{idx:02d}-flip-p", "9-controls", pk_r, sig_bad, msg_r,
                f"Deterministic random key #{idx:02d} signed with negated secret key (flip_p): must reject.",
                expect_valid=False, expect_pk_valid=True,
            )
        else:
            _, sig_bad, _ = ref_sign(sk_r, msg_r, flip_r=True)
            add_row(
                f"c9-rand-{idx:02d}-flip-r", "9-controls", pk_r, sig_bad, msg_r,
                f"Deterministic random key #{idx:02d} signed with odd-y nonce point (flip_r): must reject.",
                expect_valid=False, expect_pk_valid=True,
            )

    stats = {
        "total": len(rows),
        "valid": sum(1 for r in rows if r["expected"]["valid"]),
        "invalid": sum(1 for r in rows if not r["expected"]["valid"]),
        "pubkey_valid": sum(1 for r in rows if r["expected"]["pubkey_valid"]),
        "pubkey_invalid": sum(1 for r in rows if not r["expected"]["pubkey_valid"]),
        "cpp_native_max_limb_bits": cpp_native.max_limb_seen.bit_length(),
        "cpp_native_max_col_bits": cpp_native.max_col_seen.bit_length(),
        "cpp_portable_max_limb_bits": cpp_portable.max_limb_seen.bit_length(),
        "cpp_portable_max_col_bits": cpp_portable.max_col_seen.bit_length(),
    }
    return rows, stats


def main():
    out_path = Path(__file__).resolve().parent / "vectors.jsonl"
    rows, stats = build_vectors()
    lines = [json.dumps(r, sort_keys=True, separators=(",", ":")) for r in rows]
    payload = ("\n".join(lines) + "\n").encode("utf-8")
    out_path.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    print(json.dumps({"out": str(out_path), "bytes": len(payload), "sha256": digest, "stats": stats}, indent=2))


if __name__ == "__main__":
    main()
