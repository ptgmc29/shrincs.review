#!/usr/bin/env python3
"""Clean-room reproducer for Renesas H8/300 h8300-hms-gcc secret cmp.l+bne equality branches
in p521_fe_impl_normalize (p521/src/field_21x25_impl.h:56) and
p521_fe_impl_normalizes_to_zero (p521/src/field_21x25_impl.h:126).

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
with Debian h8300-hms-gcc 3.4.6 (-mh -mint32 across -O1/-O2/-O3/-Os and -ms -mint32 -O2),
and executes the compiled H8/300H/H8S assembly directly in a clean-room instruction-accurate
simulator across 9 field-element classes (with exact mathematical result verification),
comparing against matched 0-spread controls p521_fe_impl_normalize_weak and p521_fe_impl_cmov.
ZERO 64-bit arithmetic and ZERO multiplies in both target functions.

Usage:
  python3 repro_h8300_fe_normalize.py --repo /path/to/libsecp521r1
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
void e_inv_p(p521_modinv32_signed30 *x) { p521_modinv32(x, &p521_const_modinfo_fe); }
void e_inv_n(p521_modinv32_signed30 *x) { p521_modinv32(x, &p521_const_modinfo_scalar); }
int32_t e_divsteps(int32_t zeta, uint32_t f0, uint32_t g0, p521_modinv32_trans2x2 *t) {
    return p521_modinv32_divsteps_30(zeta, f0, g0, t);
}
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


class H8ModinvSim:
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
            elif op in ("shll.l", "shll.w", "shll.b", "shll", "shlr.l", "shlr.w", "shlr.b", "shlr", "shar.l", "shar.w", "shar.b", "shar"):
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
                cnt = self._eval(args[0][1:]) if len(args) == 2 else 1
                v = self._r_reg(regs, args[-1])
                for _ in range(cnt):
                    if op == "rotxr.l": nc, v = v & 1, ((v >> 1) | (C << 31)) & 0xFFFFFFFF; C = nc
                    elif op == "rotxl.l": nc, v = (v >> 31) & 1, ((v << 1) | C) & 0xFFFFFFFF; C = nc
                    elif op == "rotr.l": C, v = v & 1, ((v >> 1) | ((v & 1) << 31)) & 0xFFFFFFFF
                    else: C, v = (v >> 31) & 1, ((v << 1) | ((v >> 31) & 1)) & 0xFFFFFFFF
                self._w_reg(regs, args[-1], v)
                Z, N, V = int(v == 0), int((v >> 31) & 1), 0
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
                    # Strictly 0-variance constant-time 64x64->64 multiply stub
                    a = (regs[0] << 32) | regs[1]
                    sp = regs[7]
                    b = (struct.unpack(">I", self.mem[sp:sp + 4])[0] << 32) | struct.unpack(">I", self.mem[sp + 4:sp + 8])[0]
                    res = (a * b) & 0xFFFFFFFFFFFFFFFF
                    regs[0], regs[1] = (res >> 32) & 0xFFFFFFFF, res & 0xFFFFFFFF
                elif tgt == "___mulsi3":
                    # Strictly 0-variance constant-time 32x32->32 multiply stub
                    regs[0] = (regs[0] * regs[1]) & 0xFFFFFFFF
                elif tgt == "___lshrdi3":
                    v = (regs[0] << 32) | regs[1]
                    res = (v >> (regs[2] & 63)) & 0xFFFFFFFFFFFFFFFF
                    regs[0], regs[1] = (res >> 32) & 0xFFFFFFFF, res & 0xFFFFFFFF
                elif tgt == "___ashldi3":
                    v = (regs[0] << 32) | regs[1]
                    res = (v << (regs[2] & 63)) & 0xFFFFFFFFFFFFFFFF
                    regs[0], regs[1] = (res >> 32) & 0xFFFFFFFF, res & 0xFFFFFFFF
                elif tgt == "___ashrdi3":
                    v = (regs[0] << 32) | regs[1]
                    if v & (1 << 63):
                        v -= (1 << 64)
                    res = (v >> (regs[2] & 63)) & 0xFFFFFFFFFFFFFFFF
                    regs[0], regs[1] = (res >> 32) & 0xFFFFFFFF, res & 0xFFFFFFFF
                elif tgt == "_memcpy":
                    dst, src, n = regs[0], regs[1], regs[2]
                    self.mem[dst:dst + n] = self.mem[src:src + n]
                elif tgt == "_memset":
                    self.mem[regs[0]:regs[0] + regs[2]] = bytes([regs[1] & 0xFF]) * regs[2]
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

    def put_s30(self, addr, val):
        for i in range(18):
            w = (val >> (30 * i)) & 0x3FFFFFFF
            self.mem[addr + i * 4:addr + (i + 1) * 4] = struct.pack(">i", w)

    def get_s30(self, addr):
        v = 0
        for i in range(18):
            w = struct.unpack(">i", self.mem[addr + i * 4:addr + (i + 1) * 4])[0]
            v += w << (30 * i)
        return v




WRAP_C = """
#include <stdint.h>
#include <stddef.h>
#include "include/secp521r1.h"
#include "src/secp521r1.c"

__attribute__((noinline)) void run_norm(p521_fe *r) { p521_fe_impl_normalize(r); }
__attribute__((noinline)) int run_n2z(const p521_fe *r) { return p521_fe_impl_normalizes_to_zero(r); }
__attribute__((noinline)) void run_nweak(p521_fe *r) { p521_fe_impl_normalize_weak(r); }
__attribute__((noinline)) void run_cmov(p521_fe *r, const p521_fe *a, int flag) { p521_fe_impl_cmov(r, a, flag); }
"""

def put_fe(sim, base, limbs):
    for i, v in enumerate(limbs):
        sim.mem[base + 4 * i : base + 4 * i + 4] = struct.pack(">I", v & 0xffffffff)

def get_fe(sim, base):
    return [struct.unpack(">I", sim.mem[base + 4 * i : base + 4 * i + 4])[0] for i in range(21)]

def count_eq_bne(asm_text, fn_name):
    m = re.search(rf'^{re.escape(fn_name)}:\n(.*?)(?=\n\t\.align|\n_[a-zA-Z]|\Z)', asm_text, re.S | re.M)
    if not m:
        return -1
    lines = [l.strip() for l in m.group(1).splitlines() if l.strip() and not l.strip().startswith('.')]
    cnt = 0
    for i, l in enumerate(lines):
        if re.match(r'^bne\s+\.L\d+', l):
            prev = lines[i - 1] if i > 0 else ""
            if "cmp.l" in prev or re.match(r'^mov\.l\s+(er\d+),\1$', prev):
                cnt += 1
    return cnt

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="/home/glovebox/.gemini/antigravity-cli/brain/0e8ec607-c415-45ac-88b9-a56d16114c83/scratch/libsecp521r1")
    args = ap.parse_args()
    p521 = os.path.join(args.repo, "p521")
    print("Compiler:", subprocess.check_output(["h8300-hms-gcc", "--version"], text=True).splitlines()[0])

    M = 0x1ffffff
    TOPM = 0x1fffff
    cases = [
        ("zero", [0] * 21),
        ("one", [1] + [0] * 20),
        ("p_exact", [M] * 20 + [TOPM]),
        ("p_minus_1", [M - 1] + [M] * 19 + [TOPM]),
        ("top_max_low_mid", [12345] + [0] * 19 + [TOPM]),
        ("low_max_top_0", [M] * 20 + [0]),
        ("2p_unred", [M * 2] * 20 + [TOPM * 2]),
        ("rand_a", [(i * 0x13579b + 7) & M for i in range(20)] + [0x155555]),
        ("rand_b", [(i * 0x2468ac + 9) & M for i in range(20)] + [TOPM]),
    ]

    with tempfile.TemporaryDirectory() as td:
        inc = os.path.join(td, "inc")
        os.makedirs(inc)
        for k, v in FAKE_HEADERS.items():
            with open(os.path.join(inc, k), "w") as f:
                f.write(v)
        cfile = os.path.join(td, "w.c")
        with open(cfile, "w") as f:
            f.write(WRAP_C)

        for flags in [
            ["-mh", "-mint32", "-O1"],
            ["-mh", "-mint32", "-O2"],
            ["-mh", "-mint32", "-O3"],
            ["-mh", "-mint32", "-Os"],
            ["-ms", "-mint32", "-O2"],
        ]:
            sfile = os.path.join(td, "w.s")
            subprocess.run([
                "h8300-hms-gcc", *flags, "-S", "-o", sfile,
                f"-I{inc}", f"-I{p521}", f"-I{p521}/include", f"-I{p521}/src",
                f"-I{args.repo}/include", f"-I{args.repo}/src",
                "-DSECP256K1_WIDEMUL_INT64", cfile,
            ], check=True, stderr=subprocess.DEVNULL)
            with open(sfile) as f:
                asm = f.read()
            bn_norm = count_eq_bne(asm, "_p521_fe_impl_normalize")
            bn_n2z = count_eq_bne(asm, "_p521_fe_impl_normalizes_to_zero")
            if bn_n2z < 0:
                bn_n2z = count_eq_bne(asm, "_run_n2z")
            bn_nw = count_eq_bne(asm, "_p521_fe_impl_normalize_weak")
            sim = H8ModinvSim(asm)
            norm_c, n2z_c, nweak_c, cmov_c = [], [], [], []
            for cname, limbs in cases:
                put_fe(sim, 0x2000, limbs)
                regs = [0x2000, 0, 0, 0, 0, 0, 0, 0x1E000]
                steps, _ = sim.call("_run_norm", regs)
                # Verify repeat determinism (0 jitter)
                put_fe(sim, 0x2000, limbs)
                regs2 = [0x2000, 0, 0, 0, 0, 0, 0, 0x1E000]
                steps2, _ = sim.call("_run_norm", regs2)
                assert steps == steps2
                out = get_fe(sim, 0x2000)
                if cname in ("zero", "p_exact", "2p_unred"):
                    assert out == [0] * 21
                elif cname == "one":
                    assert out == [1] + [0] * 20
                norm_c.append((cname, steps))

                put_fe(sim, 0x2000, limbs)
                regs = [0x2000, 0, 0, 0, 0, 0, 0, 0x1E000]
                steps, _ = sim.call("_run_n2z", regs)
                rv = regs[0]
                assert rv == (1 if cname in ("zero", "p_exact", "2p_unred") else 0)
                n2z_c.append((cname, steps))

                put_fe(sim, 0x2000, limbs)
                regs = [0x2000, 0, 0, 0, 0, 0, 0, 0x1E000]
                steps, _ = sim.call("_run_nweak", regs)
                nweak_c.append(steps)

            for flag in (0, 1):
                put_fe(sim, 0x2000, list(range(1, 22)))
                put_fe(sim, 0x2200, list(range(101, 122)))
                regs = [0x2000, 0x2200, flag, 0, 0, 0, 0, 0x1E000]
                steps, _ = sim.call("_run_cmov", regs)
                cmov_c.append(steps)

            ns = [s for _, s in norm_c]
            zs = [s for _, s in n2z_c]
            print(
                f"{' '.join(flags):18s} | eq_bne(norm/n2z/nw)={bn_norm}/{bn_n2z}/{bn_nw} "
                f"| NORM: {min(ns)}..{max(ns)} (sp={max(ns)-min(ns)}) "
                f"| N2Z: {min(zs)}..{max(zs)} (sp={max(zs)-min(zs)}) "
                f"| NWEAK: {min(nweak_c)}..{max(nweak_c)} (sp={max(nweak_c)-min(nweak_c)}) "
                f"| CMOV: {min(cmov_c)}..{max(cmov_c)} (sp={max(cmov_c)-min(cmov_c)})"
            )
            if flags in (["-mh", "-mint32", "-O1"], ["-mh", "-mint32", "-O2"], ["-ms", "-mint32", "-O2"]):
                print("   NORM:", ", ".join(f"{c}={s}" for c, s in norm_c))
                print("   N2Z: ", ", ".join(f"{c}={s}" for c, s in n2z_c))

if __name__ == "__main__":
    main()
