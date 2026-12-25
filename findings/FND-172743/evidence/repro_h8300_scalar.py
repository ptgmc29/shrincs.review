#!/usr/bin/env python3
"""Clean-room H8/300H/H8S assembly reproducer for H8/300 GCC scalar_impl.h carry/borrow branches.

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
with Debian h8300-hms-gcc (-mh -mint32 at -O1/-O2/-O3/-Os and -ms -mint32 -O2) and directly
executes the emitted assembly of p521_scalar_add, p521_scalar_half, p521_scalar_negate, and
matched negative control p521_fe_cmov (0 multiplies in all scalar functions).

Usage:
  python3 repro_h8300_scalar.py --repo /path/to/libsecp521r1
"""
import argparse
import hashlib
import os
import re
import struct
import subprocess
import tempfile

P_MOD = (1 << 521) - 1
N_MOD = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409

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

DRV = r'''
#include <stdint.h>
#include <stddef.h>
#include "include/secp521r1.h"
#include "src/secp521r1.c"
int e_add(p521_scalar *r, const p521_scalar *a, const p521_scalar *b) { return p521_scalar_add(r, a, b); }
void e_hlf(p521_scalar *r, const p521_scalar *a) { p521_scalar_half(r, a); }
void e_neg(p521_scalar *r, const p521_scalar *a) { p521_scalar_negate(r, a); }
void e_fecmov(p521_fe *r, const p521_fe *a, int flag) { p521_fe_cmov(r, a, flag); }
'''


def infer_sz(op, target):
    if op.endswith(".l"):
        return 4
    if op.endswith(".w"):
        return 2
    if op.endswith(".b"):
        return 1
    if target.startswith("er"):
        return 4
    if re.match(r"^[re][0-7]$", target):
        return 2
    return 1


class H8ScalarSim:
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

    def call(self, fn_name, regs):
        insns, lbls = self.funcs[fn_name]
        pc = 0
        C = Z = N = V = 0
        steps = 0
        while pc < len(insns):
            op, args = insns[pc]
            steps += 1
            pc += 1
            if op in ("mov.l", "mov.w", "mov.b"):
                sz = 4 if op == "mov.l" else (2 if op == "mov.w" else 1)
                v = self._read(regs, args[0], sz)
                self._write(regs, args[1], sz, v)
                Z, N, V = int(v == 0), int((v >> (8 * sz - 1)) & 1), 0
            elif op in ("add.l", "add.w", "add.b", "add"):
                sz = infer_sz(op, args[1])
                mask, sign = (1 << (8 * sz)) - 1, 1 << (8 * sz - 1)
                a, b = self._read(regs, args[0], sz), self._read(regs, args[1], sz)
                s = a + b
                r = s & mask
                self._write(regs, args[1], sz, r)
                C, Z, N = int(s > mask), int(r == 0), int((r & sign) != 0)
                V = int(((~(a ^ b)) & (a ^ r) & sign) != 0)
            elif op in ("addx", "addx.b", "subx", "subx.b"):
                src, dst = self._read(regs, args[0], 1), self._read(regs, args[1], 1)
                if op.startswith("addx"):
                    s = dst + src + C
                    r = s & 0xFF
                    C = int(s > 0xFF)
                    V = int(((~(dst ^ src)) & (dst ^ r) & 0x80) != 0)
                else:
                    s = dst - src - C
                    r = s & 0xFF
                    C = int(s < 0)
                    V = int((((dst ^ src) & (dst ^ r)) & 0x80) != 0)
                self._write(regs, args[1], 1, r)
                N = int((r & 0x80) != 0)
                if r != 0:
                    Z = 0
            elif op in ("bld", "bild", "bor", "bior", "band", "biand", "bxor", "bixor", "bst", "bist", "btst", "bset", "bclr"):
                bit = self._eval(args[0][1:]) if args[0].startswith("#") else (self._r_reg(regs, args[0]) & 7)
                v = self._read(regs, args[1], 1)
                bval = (v >> bit) & 1
                if op == "bld": C = bval
                elif op == "bild": C = bval ^ 1
                elif op == "bor": C = C | bval
                elif op == "bior": C = C | (bval ^ 1)
                elif op == "band": C = C & bval
                elif op == "biand": C = C & (bval ^ 1)
                elif op == "bxor": C = C ^ bval
                elif op == "bixor": C = C ^ (bval ^ 1)
                elif op == "bst": self._write(regs, args[1], 1, (v & ~(1 << bit)) | (C << bit))
                elif op == "bist": self._write(regs, args[1], 1, (v & ~(1 << bit)) | ((C ^ 1) << bit))
                elif op == "btst": Z = int(bval == 0)
                elif op == "bset": self._write(regs, args[1], 1, v | (1 << bit))
                elif op == "bclr": self._write(regs, args[1], 1, v & ~(1 << bit))
            elif op == "adds":
                self._w_reg(regs, args[1], (self._r_reg(regs, args[1]) + self._eval(args[0][1:])) & 0xFFFFFFFF)
            elif op == "subs":
                self._w_reg(regs, args[1], (self._r_reg(regs, args[1]) - self._eval(args[0][1:])) & 0xFFFFFFFF)
            elif op in ("sub.l", "sub.w", "sub.b", "sub", "cmp.l", "cmp.w", "cmp.b", "cmp"):
                sz = infer_sz(op, args[1])
                mask, sign = (1 << (8 * sz)) - 1, 1 << (8 * sz - 1)
                src, dst = self._read(regs, args[0], sz), self._read(regs, args[1], sz)
                r = (dst - src) & mask
                if op.startswith("sub"):
                    self._write(regs, args[1], sz, r)
                C, Z, N = int(dst < src), int(r == 0), int((r & sign) != 0)
                V = int((((dst ^ src) & (dst ^ r)) & sign) != 0)
            elif op in ("neg.l", "neg.w", "neg.b", "neg"):
                sz = infer_sz(op, args[0])
                mask, sign = (1 << (8 * sz)) - 1, 1 << (8 * sz - 1)
                v = self._read(regs, args[0], sz)
                r = (-v) & mask
                self._write(regs, args[0], sz, r)
                C, Z, N, V = int(v != 0), int(r == 0), int((r & sign) != 0), int(v == sign)
            elif op in ("or.l", "or.w", "or.b", "or", "xor.l", "xor.w", "xor.b", "xor", "and.l", "and.w", "and.b", "and"):
                sz = infer_sz(op, args[1])
                a, b = self._read(regs, args[0], sz), self._read(regs, args[1], sz)
                r = (a | b) if op.startswith("or") else ((a ^ b) if op.startswith("xor") else (a & b))
                self._write(regs, args[1], sz, r)
                Z, N, V = int(r == 0), int((r >> (8 * sz - 1)) & 1), 0
            elif op in ("not.l", "not.w", "not.b", "not"):
                sz = infer_sz(op, args[0])
                v = (~self._read(regs, args[0], sz)) & ((1 << (8 * sz)) - 1)
                self._write(regs, args[0], sz, v)
                Z, N, V = int(v == 0), int((v >> (8 * sz - 1)) & 1), 0
            elif op in ("shll.l", "shll.w", "shll.b", "shll", "shlr.l", "shlr.w", "shlr.b", "shlr", "shar.l", "shar.w", "shar.b"):
                target = args[-1]
                sz = infer_sz(op, target)
                mask, sign = (1 << (8 * sz)) - 1, 1 << (8 * sz - 1)
                cnt = self._eval(args[0][1:]) if len(args) == 2 else 1
                v = self._read(regs, target, sz)
                if op.startswith("shll"):
                    C, r = (v >> (8 * sz - cnt)) & 1, (v << cnt) & mask
                elif op.startswith("shlr"):
                    C, r = (v >> (cnt - 1)) & 1, (v >> cnt) & mask
                else:
                    C = (v >> (cnt - 1)) & 1
                    sv = v - (mask + 1) if (v & sign) else v
                    r = (sv >> cnt) & mask
                self._write(regs, target, sz, r)
                Z, N, V = int(r == 0), int((r >> (8 * sz - 1)) & 1), 0
            elif op in ("rotxr.l", "rotxl.l", "rotr.l", "rotl.l"):
                v = self._r_reg(regs, args[-1])
                if op == "rotxr.l": nc, r = v & 1, ((v >> 1) | (C << 31)) & 0xFFFFFFFF; C = nc
                elif op == "rotxl.l": nc, r = (v >> 31) & 1, ((v << 1) | C) & 0xFFFFFFFF; C = nc
                elif op == "rotr.l": C, r = v & 1, ((v >> 1) | (C << 31)) & 0xFFFFFFFF
                else: C, r = (v >> 31) & 1, ((v << 1) | C) & 0xFFFFFFFF
                self._w_reg(regs, args[-1], r)
                Z, N, V = int(r == 0), int((r >> 31) & 1), 0
            elif op == "extu.w":
                v = self._r_reg(regs, args[0]) & 0xFF
                self._w_reg(regs, args[0], v); Z, N, V = int(v == 0), 0, 0
            elif op == "extu.l":
                v = self._r_reg(regs, args[0]) & 0xFFFF
                self._w_reg(regs, args[0], v); Z, N, V = int(v == 0), 0, 0
            elif op == "exts.w":
                v = self._r_reg(regs, args[0]) & 0xFF
                if v & 0x80: v |= 0xFF00
                self._w_reg(regs, args[0], v); Z, N, V = int(v == 0), int((v >> 15) & 1), 0
            elif op == "exts.l":
                v = self._r_reg(regs, args[0]) & 0xFFFF
                if v & 0x8000: v |= 0xFFFF0000
                self._w_reg(regs, args[0], v); Z, N, V = int(v == 0), int((v >> 31) & 1), 0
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
                if take:
                    pc = lbls[args[0].split(":")[0]]
            elif op == "jsr":
                tgt = args[0].lstrip("@")
                if tgt == "___negdi2":
                    res = (-((regs[0] << 32) | regs[1])) & 0xFFFFFFFFFFFFFFFF
                    regs[0], regs[1] = (res >> 32) & 0xFFFFFFFF, res & 0xFFFFFFFF
                elif tgt == "_memset":
                    self.mem[regs[0]:regs[0] + regs[2]] = bytes([regs[1] & 0xFF]) * regs[2]
                elif tgt in self.funcs:
                    regs[7] = (regs[7] - 4) & 0xFFFFFFFF
                    steps += self.call(tgt, regs)
                    regs[7] = (regs[7] + 4) & 0xFFFFFFFF
                else:
                    raise ValueError(f"Unhandled jsr {tgt}")
            elif op == "jmp":
                tgt = args[0].lstrip("@")
                if tgt in self.funcs:
                    return steps + self.call(tgt, regs)
                raise ValueError(f"Unhandled jmp {tgt}")
            elif op == "rts":
                return steps
            else:
                raise ValueError(f"Unhandled op {op} {args}")
        return steps

    def put_sc(self, addr, val):
        for i in range(9):
            self.mem[addr + i * 8:addr + (i + 1) * 8] = struct.pack(">Q", (val >> (64 * i)) & 0xFFFFFFFFFFFFFFFF)

    def get_sc(self, addr):
        v = 0
        for i in range(9):
            v |= struct.unpack(">Q", self.mem[addr + i * 8:addr + (i + 1) * 8])[0] << (64 * i)
        return v

    def put_fe(self, addr, val):
        for i in range(21):
            w = (val >> (25 * i)) & (0x1FFFFFF if i < 20 else 0x1FFFFF)
            self.mem[addr + i * 4:addr + (i + 1) * 4] = struct.pack(">I", w)

    def get_fe(self, addr):
        v = 0
        for i in range(21):
            v += struct.unpack(">I", self.mem[addr + i * 4:addr + (i + 1) * 4])[0] << (25 * i)
        return v % P_MOD


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    args = ap.parse_args()
    p521 = os.path.join(args.repo, "p521")

    sc_a, sc_b = [], []
    for i in range(40):
        ha = hashlib.sha512(f"h8_sc_a_{i}".encode()).digest() + hashlib.sha512(f"h8_sc_a2_{i}".encode()).digest()[:2]
        hb = hashlib.sha512(f"h8_sc_b_{i}".encode()).digest() + hashlib.sha512(f"h8_sc_b2_{i}".encode()).digest()[:2]
        va = (int.from_bytes(ha, "big") % (N_MOD - 2)) + 1
        if (i % 2 == 0) != (va % 2 == 0):
            va ^= 1
        vb = (int.from_bytes(hb, "big") % (N_MOD - 2)) + 1
        sc_a.append(va)
        sc_b.append(vb)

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
            subprocess.run(["h8300-hms-gcc", "-DSECP256K1_WIDEMUL_INT64", "-ffreestanding", "-nostdinc", f"-I{inc}", "-S", f"-I{p521}", f"-I{p521}/src", f"-I{args.repo}/src", cf, "-o", sf] + flags, check=True)
            sim = H8ScalarSim(open(sf).read())
            add_s, hlf_e, hlf_o, neg_s, cmov_s = [], [], [], [], []
            r_a, a_a, b_a = 0x20000, 0x20100, 0x20200
            for i in range(40):
                sim.put_sc(a_a, sc_a[i]); sim.put_sc(b_a, sc_b[i])
                st = sim.call("_e_add", [r_a, a_a, b_a, 0, 0, 0, 0, 0x38000])
                assert sim.get_sc(r_a) == (sc_a[i] + sc_b[i]) % N_MOD
                add_s.append(st)

                sim.put_sc(a_a, sc_a[i])
                st = sim.call("_e_hlf", [r_a, a_a, 0, 0, 0, 0, 0, 0x38000])
                exp = (sc_a[i] // 2) if (sc_a[i] % 2 == 0) else ((sc_a[i] + N_MOD) // 2)
                assert sim.get_sc(r_a) == exp
                (hlf_e if sc_a[i] % 2 == 0 else hlf_o).append(st)

                sim.put_sc(a_a, sc_a[i])
                st = sim.call("_e_neg", [r_a, a_a, 0, 0, 0, 0, 0, 0x38000])
                assert sim.get_sc(r_a) == (N_MOD - sc_a[i]) % N_MOD
                neg_s.append(st)

                sim.put_fe(r_a, sc_a[i] % P_MOD); sim.put_fe(a_a, sc_b[i] % P_MOD)
                st = sim.call("_e_fecmov", [r_a, a_a, i & 1, 0, 0, 0, 0, 0x38000])
                assert sim.get_fe(r_a) == ((sc_b[i] if (i & 1) else sc_a[i]) % P_MOD)
                cmov_s.append(st)

            sim.put_sc(a_a, 0)
            neg_zero = sim.call("_e_neg", [r_a, a_a, 0, 0, 0, 0, 0, 0x38000])
            assert sim.get_sc(r_a) == 0
            # Repeat jitter check
            sim.put_sc(a_a, sc_a[0]); sim.put_sc(b_a, sc_b[0])
            assert sim.call("_e_add", [r_a, a_a, b_a, 0, 0, 0, 0, 0x38000]) == add_s[0]
            print(f"H8 {' '.join(flags):18s}: ADD={min(add_s)}..{max(add_s)} (sp={max(add_s)-min(add_s)}, u={len(set(add_s))}/40) | HALF even={min(hlf_e)}..{max(hlf_e)} odd={min(hlf_o)}..{max(hlf_o)} (gap={min(hlf_e)-max(hlf_o):+d}..{max(hlf_e)-min(hlf_o):+d}) | NEG={min(neg_s)}..{max(neg_s)} (sp={max(neg_s)-min(neg_s)}, z={neg_zero}) | FE_CMOV={min(cmov_s)}..{max(cmov_s)} (sp={max(cmov_s)-min(cmov_s)})")


if __name__ == "__main__":
    main()
