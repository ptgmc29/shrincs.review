#!/usr/bin/env python3
"""Clean-room H8/300H/H8S assembly reproducer for FND-172730.

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
with Debian h8300-hms-gcc (-mh -mint32 at -O1/-O2/-O3/-Os and -ms -mint32 -O2) and directly
executes the emitted assembly of _p521_sha512_transform and _p521_keccak_f1600, verifying
50/50 exact SHA-512 digests, 50/50 exact RFC 6979 HMAC-SHA-512 nonces, 50/50 exact SHAKE256
digests, and 0 repeat jitter.

Usage:
  python3 repro_h8300_sha512.py --repo /path/to/libsecp521r1
"""
import argparse
import hashlib
import hmac
import os
import re
import struct
import subprocess
import tempfile

FAKE_HEADERS = {
    "stdint.h": """#ifndef _S
#define _S
typedef signed char int8_t; typedef unsigned char uint8_t;
typedef short int16_t; typedef unsigned short uint16_t;
typedef long int32_t; typedef unsigned long uint32_t;
typedef long long int64_t; typedef unsigned long long uint64_t;
typedef long intptr_t; typedef unsigned long uintptr_t;
#define INT32_MIN (-2147483647L-1)
#define INT32_MAX 2147483647L
#define UINT32_MAX 4294967295UL
#define INT64_MIN (-9223372036854775807LL-1)
#define INT64_MAX 9223372036854775807LL
#define UINT64_MAX 18446744073709551615ULL
#define INT64_C(x) x##LL
#define UINT64_C(x) x##ULL
#define UINT32_C(x) x##UL
#endif
""",
    "stddef.h": "#ifndef _D\n#define _D\ntypedef __SIZE_TYPE__ size_t;\ntypedef __PTRDIFF_TYPE__ ptrdiff_t;\n#define NULL ((void*)0)\n#endif\n",
    "stdlib.h": "#include <stddef.h>\nvoid *malloc(size_t); void free(void *); void abort(void);\n",
    "string.h": "#include <stddef.h>\nvoid *memcpy(void*,const void*,size_t); void *memmove(void*,const void*,size_t); void *memset(void*,int,size_t); int memcmp(const void*,const void*,size_t);\n",
    "limits.h": "#define CHAR_BIT 8\n#define UCHAR_MAX 255\n#define INT_MIN (-2147483647-1)\n#define INT_MAX 2147483647\n#define UINT_MAX 4294967295U\n#define SIZE_MAX ((size_t)-1)\n",
    "stdio.h": "#include <stddef.h>\ntypedef void FILE; extern FILE *stderr; int fprintf(FILE*,const char*,...); int printf(const char*,...);\n",
}

DRV = (
    '#include <stdint.h>\n#include <stddef.h>\n'
    '#include "include/secp521r1.h"\n#include "src/secp521r1.c"\n'
    'void e_sha(uint64_t s[8], const unsigned char *b){p521_sha512_transform(s,b);}\n'
    'void e_k(uint64_t s[25]){p521_keccak_f1600(s);}\n'
)

SHA512_IV = [
    0x6a09e667f3bcc908, 0xbb67ae8584caa73b, 0x3c6ef372fe94f82b, 0xa54ff53a5f1d36f1,
    0x510e527fade682d1, 0x9b05688c2b3e6c1f, 0x1f83d9abfb41bd6b, 0x5be0cd19137e2179,
]


class H8Sim:
    def __init__(self, asm_text):
        self.mem = bytearray(256 * 1024)
        self.syms = {}
        self.funcs = {}
        sec = ".text"
        data_ptr = 0x10000
        cur_ins = None
        cur_lbls = None
        for raw in asm_text.splitlines():
            line = raw.split(";")[0].strip()
            if not line:
                continue
            if line.startswith(".section"):
                sec = ".rodata" if ".rodata" in line else (".data" if ".data" in line else ".text")
                continue
            if line in (".text", ".data", ".bss"):
                sec = line
                continue
            if line.startswith(".align"):
                al = 1 << int(line.split()[1])
                if sec != ".text":
                    data_ptr = (data_ptr + al - 1) & ~(al - 1)
                continue
            if sec != ".text":
                if line.endswith(":"):
                    self.syms[line[:-1]] = data_ptr
                    continue
                if line.startswith(".long"):
                    for v in line[5:].split(","):
                        try:
                            val = int(v.strip(), 0) & 0xFFFFFFFF
                        except ValueError:
                            val = 0
                        self.mem[data_ptr:data_ptr + 4] = struct.pack(">I", val)
                        data_ptr += 4
                elif line.startswith(".word") or line.startswith(".short"):
                    for v in line.split(None, 1)[1].split(","):
                        try:
                            val = int(v.strip(), 0) & 0xFFFF
                        except ValueError:
                            val = 0
                        self.mem[data_ptr:data_ptr + 2] = struct.pack(">H", val)
                        data_ptr += 2
                elif line.startswith(".byte"):
                    for v in line[5:].split(","):
                        try:
                            val = int(v.strip(), 0) & 0xFF
                        except ValueError:
                            val = 0
                        self.mem[data_ptr] = val
                        data_ptr += 1
                elif line.startswith(".space") or line.startswith(".zero"):
                    data_ptr += int(line.split()[1].split(",")[0], 0)
                continue
            if line.startswith("."):
                if line.endswith(":") and cur_lbls is not None:
                    cur_lbls[line[:-1]] = len(cur_ins)
                continue
            if line.endswith(":"):
                lbl = line[:-1]
                if lbl.startswith("_"):
                    cur_ins, cur_lbls = [], {}
                    self.funcs[lbl] = (cur_ins, cur_lbls)
                elif cur_lbls is not None:
                    cur_lbls[lbl] = len(cur_ins)
                continue
            if cur_ins is not None:
                parts = line.split(None, 1)
                op = parts[0].lower()
                args = [a.strip() for a in parts[1].split(",")] if len(parts) > 1 else []
                merged, i = [], 0
                while i < len(args):
                    if "(" in args[i] and ")" not in args[i]:
                        merged.append(args[i] + "," + args[i + 1])
                        i += 2
                    else:
                        merged.append(args[i])
                        i += 1
                cur_ins.append((op, merged))

    def _r_reg(self, regs, name):
        if name.startswith("er"):
            return regs[int(name[2])] & 0xFFFFFFFF
        if name.endswith("l"):
            return regs[int(name[1])] & 0xFF
        if name.endswith("h"):
            return (regs[int(name[1])] >> 8) & 0xFF
        if name.startswith("e"):
            return (regs[int(name[1])] >> 16) & 0xFFFF
        return regs[int(name[1])] & 0xFFFF

    def _w_reg(self, regs, name, val):
        if name.startswith("er"):
            regs[int(name[2])] = val & 0xFFFFFFFF
            return
        i = int(name[1])
        if name.endswith("l"):
            regs[i] = (regs[i] & 0xFFFFFF00) | (val & 0xFF)
        elif name.endswith("h"):
            regs[i] = (regs[i] & 0xFFFF00FF) | ((val & 0xFF) << 8)
        elif name.startswith("e"):
            regs[i] = (regs[i] & 0x0000FFFF) | ((val & 0xFFFF) << 16)
        else:
            regs[i] = (regs[i] & 0xFFFF0000) | (val & 0xFFFF)

    def _eval(self, s):
        s = s.strip()
        if s in self.syms:
            return self.syms[s]
        if "+" in s:
            a, b = s.split("+", 1)
            return self._eval(a) + self._eval(b)
        if "-" in s and not s.startswith("-"):
            a, b = s.split("-", 1)
            return self._eval(a) - self._eval(b)
        return int(s, 0)

    def _ea(self, regs, opnd, sz):
        if opnd.startswith("@-er"):
            i = int(opnd[4])
            regs[i] = (regs[i] - sz) & 0xFFFFFFFF
            return regs[i]
        if opnd.startswith("@er") and opnd.endswith("+"):
            i = int(opnd[3])
            a = regs[i]
            regs[i] = (regs[i] + sz) & 0xFFFFFFFF
            return a
        if opnd.startswith("@er"):
            return regs[int(opnd[3])]
        m = re.match(r"^@\(([^,]+),er([0-7])\)$", opnd)
        if m:
            return (regs[int(m.group(2))] + self._eval(m.group(1))) & 0xFFFFFFFF
        return self._eval(opnd[1:])

    def _read(self, regs, opnd, sz):
        if opnd.startswith("#"):
            return self._eval(opnd[1:]) & ((1 << (8 * sz)) - 1)
        if opnd.startswith("@"):
            a = self._ea(regs, opnd, sz)
            if sz == 4:
                return struct.unpack(">I", self.mem[a:a + 4])[0]
            if sz == 2:
                return struct.unpack(">H", self.mem[a:a + 2])[0]
            return self.mem[a]
        return self._r_reg(regs, opnd)

    def _write(self, regs, opnd, sz, val):
        if opnd.startswith("@"):
            a = self._ea(regs, opnd, sz)
            if sz == 4:
                self.mem[a:a + 4] = struct.pack(">I", val & 0xFFFFFFFF)
            elif sz == 2:
                self.mem[a:a + 2] = struct.pack(">H", val & 0xFFFF)
            else:
                self.mem[a] = val & 0xFF
            return
        self._w_reg(regs, opnd, val)

    def run_fn(self, fn_name, arg0, arg1=0):
        insns, lbls = self.funcs[fn_name]
        regs = [arg0, arg1, 0, 0, 0, 0, 0, 0x38000]
        pc = 0
        C = Z = N = V = 0
        steps = 0
        blo_t = 0
        while pc < len(insns):
            op, args = insns[pc]
            steps += 1
            pc += 1
            if op in ("mov.l", "mov.w", "mov.b"):
                sz = 4 if op == "mov.l" else (2 if op == "mov.w" else 1)
                v = self._read(regs, args[0], sz)
                self._write(regs, args[1], sz, v)
                Z = int(v == 0)
                N = int((v >> (8 * sz - 1)) & 1)
                V = 0
            elif op in ("add.l", "add.w", "add.b", "add"):
                sz = 4 if op.endswith(".l") else (2 if op.endswith(".w") else 1)
                mask = (1 << (8 * sz)) - 1
                sign = 1 << (8 * sz - 1)
                a = self._read(regs, args[0], sz)
                b = self._read(regs, args[1], sz)
                s = a + b
                r = s & mask
                self._write(regs, args[1], sz, r)
                C = int(s > mask)
                Z = int(r == 0)
                N = int((r & sign) != 0)
                V = int(((~(a ^ b)) & (a ^ r) & sign) != 0)
            elif op == "adds":
                self._w_reg(regs, args[1], (self._r_reg(regs, args[1]) + self._eval(args[0][1:])) & 0xFFFFFFFF)
            elif op == "subs":
                self._w_reg(regs, args[1], (self._r_reg(regs, args[1]) - self._eval(args[0][1:])) & 0xFFFFFFFF)
            elif op in ("sub.l", "sub.w", "sub.b", "sub", "cmp.l", "cmp.w", "cmp.b", "cmp"):
                sz = 4 if op.endswith(".l") else (2 if op.endswith(".w") else 1)
                mask = (1 << (8 * sz)) - 1
                sign = 1 << (8 * sz - 1)
                src = self._read(regs, args[0], sz)
                dst = self._read(regs, args[1], sz)
                r = (dst - src) & mask
                if op.startswith("sub"):
                    self._write(regs, args[1], sz, r)
                C = int(dst < src)
                Z = int(r == 0)
                N = int((r & sign) != 0)
                V = int((((dst ^ src) & (dst ^ r)) & sign) != 0)
            elif op in ("or.l", "or.w", "or.b", "or", "xor.l", "xor.w", "xor.b", "xor", "and.l", "and.w", "and.b", "and"):
                sz = 4 if op.endswith(".l") else (2 if op.endswith(".w") else 1)
                a = self._read(regs, args[0], sz)
                b = self._read(regs, args[1], sz)
                r = (a | b) if op.startswith("or") else ((a ^ b) if op.startswith("xor") else (a & b))
                self._write(regs, args[1], sz, r)
                Z = int(r == 0)
                N = int((r >> (8 * sz - 1)) & 1)
                V = 0
            elif op in ("not.l", "not.w", "not.b", "not"):
                sz = 4 if (op.endswith(".l") or (op == "not" and args[0].startswith("er"))) else (
                    2 if (op.endswith(".w") or (op == "not" and re.match(r"^[re][0-7]$", args[0]))) else 1
                )
                v = (~self._read(regs, args[0], sz)) & ((1 << (8 * sz)) - 1)
                self._write(regs, args[0], sz, v)
                Z = int(v == 0)
                N = int((v >> (8 * sz - 1)) & 1)
                V = 0
            elif op in ("shll.l", "shll.w", "shll.b", "shll", "shlr.l", "shlr.w", "shlr.b", "shlr"):
                sz = 4 if op.endswith(".l") else (2 if op.endswith(".w") else 1)
                mask = (1 << (8 * sz)) - 1
                cnt = self._eval(args[0][1:]) if len(args) == 2 else 1
                v = self._read(regs, args[-1], sz)
                if op.startswith("shll"):
                    C = (v >> (8 * sz - cnt)) & 1
                    r = (v << cnt) & mask
                else:
                    C = (v >> (cnt - 1)) & 1
                    r = (v >> cnt) & mask
                self._write(regs, args[-1], sz, r)
                Z = int(r == 0)
                N = int((r >> (8 * sz - 1)) & 1)
                V = 0
            elif op == "extu.w":
                v = self._r_reg(regs, args[0]) & 0xFF
                self._w_reg(regs, args[0], v)
                Z, N, V = int(v == 0), 0, 0
            elif op == "extu.l":
                v = self._r_reg(regs, args[0]) & 0xFFFF
                self._w_reg(regs, args[0], v)
                Z, N, V = int(v == 0), 0, 0
            elif op == "stm.l":
                m = re.match(r"^er([0-7])-er([0-7])$", args[0])
                for ridx in range(int(m.group(1)), int(m.group(2)) + 1):
                    regs[7] = (regs[7] - 4) & 0xFFFFFFFF
                    self.mem[regs[7]:regs[7] + 4] = struct.pack(">I", regs[ridx] & 0xFFFFFFFF)
            elif op == "ldm.l":
                m = re.match(r"^er([0-7])-er([0-7])$", args[1])
                for ridx in range(int(m.group(2)), int(m.group(1)) - 1, -1):
                    regs[ridx] = struct.unpack(">I", self.mem[regs[7]:regs[7] + 4])[0]
                    regs[7] = (regs[7] + 4) & 0xFFFFFFFF
            elif op in ("blo", "bcs", "bhi", "bls", "bhs", "bcc", "beq", "bne", "blt", "ble", "bgt", "bge", "bra"):
                take = {
                    "blo": C == 1, "bcs": C == 1, "bhs": C == 0, "bcc": C == 0,
                    "bhi": C == 0 and Z == 0, "bls": C == 1 or Z == 1,
                    "beq": Z == 1, "bne": Z == 0, "blt": (N ^ V) == 1,
                    "ble": Z == 1 or (N ^ V) == 1, "bgt": Z == 0 and (N ^ V) == 0,
                    "bge": (N ^ V) == 0, "bra": True,
                }[op]
                if op == "blo" and take:
                    blo_t += 1
                if take:
                    pc = lbls[args[0].split(":")[0]]
            elif op == "jsr":
                tgt = args[0].lstrip("@")
                if tgt == "___ashldi3":
                    res = (((regs[0] << 32) | regs[1]) << (regs[2] & 63)) & 0xFFFFFFFFFFFFFFFF
                    regs[0], regs[1] = (res >> 32) & 0xFFFFFFFF, res & 0xFFFFFFFF
                elif tgt == "___lshrdi3":
                    res = (((regs[0] << 32) | regs[1]) >> (regs[2] & 63)) & 0xFFFFFFFFFFFFFFFF
                    regs[0], regs[1] = (res >> 32) & 0xFFFFFFFF, res & 0xFFFFFFFF
                elif tgt == "___modsi3":
                    a = regs[0] if regs[0] < 0x80000000 else regs[0] - 0x100000000
                    b = regs[1] if regs[1] < 0x80000000 else regs[1] - 0x100000000
                    regs[0] = int(a - int(a / b) * b) & 0xFFFFFFFF
                elif tgt == "_memset":
                    self.mem[regs[0]:regs[0] + regs[2]] = bytes([regs[1] & 0xFF]) * regs[2]
                else:
                    raise ValueError(f"Unhandled jsr {tgt}")
            elif op == "rts":
                return steps, blo_t
            else:
                raise ValueError(f"Unhandled op {op} {args}")
        return steps, blo_t

    def sha512(self, data):
        st = list(SHA512_IV)
        bitlen = len(data) * 8
        padded = data + b"\x80" + b"\x00" * ((112 - (len(data) + 1) % 128) % 128) + struct.pack(">QQ", 0, bitlen)
        tot_s = tot_b = 0
        for off in range(0, len(padded), 128):
            s_addr, b_addr = 0x20000, 0x20100
            for j, w in enumerate(st):
                self.mem[s_addr + j * 8:s_addr + (j + 1) * 8] = struct.pack(">Q", w)
            self.mem[b_addr:b_addr + 128] = padded[off:off + 128]
            s, b = self.run_fn("_p521_sha512_transform", s_addr, b_addr)
            st = [struct.unpack(">Q", self.mem[s_addr + j * 8:s_addr + (j + 1) * 8])[0] for j in range(8)]
            tot_s += s
            tot_b += b
        digest = b"".join(struct.pack(">Q", w) for w in st)
        assert digest == hashlib.sha512(data).digest()
        return digest, tot_s, tot_b

    def hmac_sha512(self, key, msg):
        k = (key if len(key) <= 128 else self.sha512(key)[0]).ljust(128, b"\x00")
        h1, s1, b1 = self.sha512(bytes(x ^ 0x36 for x in k) + msg)
        h2, s2, b2 = self.sha512(bytes(x ^ 0x5c for x in k) + h1)
        assert h2 == hmac.new(key, msg, hashlib.sha512).digest()
        return h2, s1 + s2, b1 + b2

    def rfc6979_p521(self, seckey66, h1_66):
        keydata = seckey66 + h1_66
        v, k = b"\x01" * 64, b"\x00" * 64
        tot_s = tot_b = 0
        for inp in [v + b"\x00" + keydata, None, v + b"\x01" + keydata, None]:
            if inp is not None:
                k, s, b = self.hmac_sha512(k, inp)
            else:
                v, s, b = self.hmac_sha512(k, v)
            tot_s += s
            tot_b += b
        v, s1, b1 = self.hmac_sha512(k, v)
        out = v
        v, s2, b2 = self.hmac_sha512(k, v)
        return out + v[:2], tot_s + s1 + s2, tot_b + b1 + b2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="Path to unmodified libsecp521r1 checkout at 5576d1da")
    ap.add_argument("--n", type=int, default=50)
    args = ap.parse_args()
    p521 = os.path.join(args.repo, "p521")
    msg_h = hashlib.sha512(b"rfc6979_fixed_msg").digest() + b"\x00\x01"

    with tempfile.TemporaryDirectory() as td:
        inc = os.path.join(td, "inc")
        os.makedirs(inc)
        for k, v in FAKE_HEADERS.items():
            with open(os.path.join(inc, k), "w") as f:
                f.write(v)
        cf = os.path.join(td, "d.c")
        with open(cf, "w") as f:
            f.write(DRV)

        for flags in [["-mh", "-mint32", "-O1"], ["-mh", "-mint32", "-O2"], ["-mh", "-mint32", "-O3"], ["-mh", "-mint32", "-Os"], ["-ms", "-mint32", "-O2"]]:
            sf = os.path.join(td, "h8.s")
            subprocess.run(
                ["h8300-hms-gcc", "-DSECP256K1_WIDEMUL_INT64", "-ffreestanding", "-nostdinc", f"-I{inc}", "-S", f"-I{p521}", f"-I{p521}/src", f"-I{args.repo}/src", cf, "-o", sf] + flags,
                check=True,
            )
            sim = H8Sim(open(sf).read())
            sha_s, sha_b, rfc_s, rfc_b, k_s = [], [], [], [], []
            for i in range(args.n):
                msg = hashlib.sha512(f"h8_sha512_msg_{i}".encode()).digest() + hashlib.sha512(f"h8_sha512_msg2_{i}".encode()).digest()[:47]
                _, s, b = sim.sha512(msg)
                sha_s.append(s)
                sha_b.append(b)
                sk = hashlib.sha512(f"p521_seckey_{i}".encode()).digest() + bytes([0x01, i])
                _, rs, rb = sim.rfc6979_p521(sk, msg_h)
                rfc_s.append(rs)
                rfc_b.append(rb)
                kmsg = hashlib.sha512(f"h8_keccak_{i}".encode()).digest()[:64]
                buf = bytearray(200)
                buf[:64] = kmsg
                buf[64] = 0x1F
                buf[135] |= 0x80
                for j in range(25):
                    sim.mem[0x21000 + j * 8:0x21000 + (j + 1) * 8] = struct.pack(">Q", struct.unpack("<Q", buf[j * 8:(j + 1) * 8])[0])
                ks, kb = sim.run_fn("_p521_keccak_f1600", 0x21000)
                assert kb == 0
                out = b"".join(struct.pack("<Q", struct.unpack(">Q", sim.mem[0x21000 + j * 8:0x21000 + (j + 1) * 8])[0]) for j in range(8))
                assert out == hashlib.shake_256(kmsg).digest(64)
                k_s.append(ks)
            # Repeat jitter check
            msg0 = hashlib.sha512(b"h8_sha512_msg_0").digest() + hashlib.sha512(b"h8_sha512_msg2_0").digest()[:47]
            assert sim.sha512(msg0)[1] == sha_s[0]
            print(f"H8 {' '.join(flags):18s}: sha512={min(sha_s)}..{max(sha_s)} (spread={max(sha_s)-min(sha_s)}, uniq={len(set(sha_s))}/{args.n}) | rfc6979={min(rfc_s)}..{max(rfc_s)} (spread={max(rfc_s)-min(rfc_s)}, uniq={len(set(rfc_s))}/{args.n}) | keccak={min(k_s)}..{max(k_s)} (spread={max(k_s)-min(k_s)})")


if __name__ == "__main__":
    main()
