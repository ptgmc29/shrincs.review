#!/usr/bin/env python3
"""Clean-room H8/300H/H8S assembly reproducer for H8/300 GCC 21x25 field mul/sqr carry branches.

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
with Debian h8300-hms-gcc (-mh -mint32 at -O1/-O2/-O3/-Os and -ms -mint32 -O2) and directly
executes the emitted assembly of p521_fe_impl_mul, p521_fe_impl_sqr, and matched negative
control p521_fe_cmov while supplying a strictly 0-variance ___muldi3 stub so ALL observed
instruction variance originates strictly from the inline cmp.l + blo 64-bit carry branches in
p521/src/curves/secp521r1_field_mul.h (independent of libgcc ___muldi3 in FND-171361).

Usage:
  python3 repro_h8300_field_mul.py --repo /path/to/libsecp521r1
"""
import argparse
import hashlib
import os
import re
import struct
import subprocess
import tempfile

P_MOD = (1 << 521) - 1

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
void e_mul(p521_fe *r, const p521_fe *a, const p521_fe *b) { p521_fe_impl_mul(r, a, b); }
void e_sqr(p521_fe *r, const p521_fe *a) { p521_fe_impl_sqr(r, a); }
void e_cmov(p521_fe *r, const p521_fe *a, int flag) { p521_fe_cmov(r, a, flag); }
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


class H8FieldMulSim:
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
        blo_taken = 0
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
            elif op == "mulxu.w":
                src = self._r_reg(regs, args[0]) & 0xFFFF
                dst = self._r_reg(regs, args[1]) & 0xFFFF
                self._w_reg(regs, args[1], (src * dst) & 0xFFFFFFFF)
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
                    if op in ("blo", "bcs"):
                        blo_taken += 1
                    pc = lbls[args[0].split(":")[0]]
            elif op == "jsr":
                tgt = args[0].lstrip("@")
                if tgt == "___muldi3":
                    # Strictly 0-variance constant-time 64x64->64 multiply stub (isolates inline blo branches!)
                    a = (regs[0] << 32) | regs[1]
                    sp = regs[7]
                    b = (struct.unpack(">I", self.mem[sp:sp + 4])[0] << 32) | struct.unpack(">I", self.mem[sp + 4:sp + 8])[0]
                    res = (a * b) & 0xFFFFFFFFFFFFFFFF
                    regs[0], regs[1] = (res >> 32) & 0xFFFFFFFF, res & 0xFFFFFFFF
                elif tgt == "___mulsi3":
                    regs[0] = (regs[0] * regs[1]) & 0xFFFFFFFF
                elif tgt == "___lshrdi3":
                    v = (regs[0] << 32) | regs[1]
                    res = (v >> (regs[2] & 63)) & 0xFFFFFFFFFFFFFFFF
                    regs[0], regs[1] = (res >> 32) & 0xFFFFFFFF, res & 0xFFFFFFFF
                elif tgt == "___ashldi3":
                    v = (regs[0] << 32) | regs[1]
                    res = (v << (regs[2] & 63)) & 0xFFFFFFFFFFFFFFFF
                    regs[0], regs[1] = (res >> 32) & 0xFFFFFFFF, res & 0xFFFFFFFF
                elif tgt in self.funcs:
                    regs[7] = (regs[7] - 4) & 0xFFFFFFFF
                    s2, b2 = self.call(tgt, regs)
                    steps += s2
                    blo_taken += b2
                    regs[7] = (regs[7] + 4) & 0xFFFFFFFF
                else:
                    raise ValueError(f"Unhandled jsr {tgt}")
            elif op == "jmp":
                tgt = args[0].lstrip("@")
                if tgt in self.funcs:
                    s2, b2 = self.call(tgt, regs)
                    return steps + s2, blo_taken + b2
                raise ValueError(f"Unhandled jmp {tgt}")
            elif op == "rts":
                return steps, blo_taken
            else:
                raise ValueError(f"Unhandled op {op} {args}")
        return steps, blo_taken

    def put_fe(self, addr, val):
        for i in range(21):
            w = (val >> (25 * i)) & (0x1FFFFFF if i < 20 else 0x1FFFFF)
            self.mem[addr + i * 4:addr + (i + 1) * 4] = struct.pack(">I", w)

    def get_fe(self, addr):
        v = 0
        for i in range(21):
            v += struct.unpack(">I", self.mem[addr + i * 4:addr + (i + 1) * 4])[0] << (25 * i)
        return v % P_MOD


def count_blo(asm_text, fn_name):
    in_fn = False
    cnt = 0
    for line in asm_text.splitlines():
        if line == f"{fn_name}:":
            in_fn = True
            continue
        if in_fn and re.match(r"^_[A-Za-z0-9_]+:$", line):
            break
        if in_fn and re.search(r"\bblo\b", line):
            cnt += 1
    return cnt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    args = ap.parse_args()
    p521 = os.path.join(args.repo, "p521")

    fe_a, fe_b = [], []
    for i in range(25):
        ha = hashlib.sha512(f"h8_fe_a_{i}".encode()).digest() + hashlib.sha512(f"h8_fe_a2_{i}".encode()).digest()[:2]
        hb = hashlib.sha512(f"h8_fe_b_{i}".encode()).digest() + hashlib.sha512(f"h8_fe_b2_{i}".encode()).digest()[:2]
        fe_a.append((int.from_bytes(ha, "big") % (P_MOD - 1)) + 1)
        fe_b.append((int.from_bytes(hb, "big") % (P_MOD - 1)) + 1)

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
            subprocess.run(["h8300-hms-gcc", "-DSECP256K1_WIDEMUL_INT64", "-ffreestanding", "-nostdinc", f"-I{inc}", "-S", f"-I{p521}", f"-I{p521}/src", f"-I{args.repo}/src", cf, "-o", sf] + flags, check=True, stderr=subprocess.DEVNULL)
            asm_text = open(sf).read()
            blo_mul = count_blo(asm_text, "_p521_fe_mul_inner") or count_blo(asm_text, "_e_mul")
            blo_sqr = count_blo(asm_text, "_p521_fe_sqr_inner") or count_blo(asm_text, "_e_sqr")
            blo_cmov = count_blo(asm_text, "_e_cmov")
            sim = H8FieldMulSim(asm_text)

            mul_s, mul_b, sqr_s, sqr_b, cmov_s = [], [], [], [], []
            r_a, a_a, b_a = 0x20000, 0x20100, 0x20200
            for i in range(25):
                sim.put_fe(a_a, fe_a[i]); sim.put_fe(b_a, fe_b[i])
                st, bt = sim.call("_e_mul", [r_a, a_a, b_a, 0, 0, 0, 0, 0x38000])
                assert sim.get_fe(r_a) == (fe_a[i] * fe_b[i]) % P_MOD
                mul_s.append(st); mul_b.append(bt)

                sim.put_fe(a_a, fe_a[i])
                st, bt = sim.call("_e_sqr", [r_a, a_a, 0, 0, 0, 0, 0, 0x38000])
                assert sim.get_fe(r_a) == (fe_a[i] * fe_a[i]) % P_MOD
                sqr_s.append(st); sqr_b.append(bt)

                sim.put_fe(r_a, fe_a[i]); sim.put_fe(a_a, fe_b[i])
                st, bt = sim.call("_e_cmov", [r_a, a_a, i & 1, 0, 0, 0, 0, 0x38000])
                assert sim.get_fe(r_a) == (fe_b[i] if (i & 1) else fe_a[i])
                assert bt == 0
                cmov_s.append(st)

            sim.put_fe(a_a, 0)
            sqr_z, sqr_zb = sim.call("_e_sqr", [r_a, a_a, 0, 0, 0, 0, 0, 0x38000])
            assert sim.get_fe(r_a) == 0

            # Repeat jitter check
            sim.put_fe(a_a, fe_a[0]); sim.put_fe(b_a, fe_b[0])
            assert sim.call("_e_mul", [r_a, a_a, b_a, 0, 0, 0, 0, 0x38000]) == (mul_s[0], mul_b[0])

            print(f"H8 {' '.join(flags):18s} blo(m/s/c)={blo_mul}/{blo_sqr}/{blo_cmov} | MUL={min(mul_s)}..{max(mul_s)} (sp={max(mul_s)-min(mul_s)}, u={len(set(mul_s))}/25, blo={min(mul_b)}..{max(mul_b)}) | SQR={min(sqr_s)}..{max(sqr_s)} (sp={max(sqr_s)-min(sqr_s)}, u={len(set(sqr_s))}/25, blo={min(sqr_b)}..{max(sqr_b)}, z={sqr_z}, z_blo={sqr_zb}) | CMOV={min(cmov_s)}..{max(cmov_s)} (sp={max(cmov_s)-min(cmov_s)})")


if __name__ == "__main__":
    main()
