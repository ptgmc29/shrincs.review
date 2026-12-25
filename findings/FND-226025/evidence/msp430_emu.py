#!/usr/bin/env python3
"""Minimal MSP430 interpreter for the GCC 14.2.0 msp430-unknown-elf output of
libsecp521r1 p521_fe_mul_inner / p521_fe_sqr_inner (standalone TU wrappers).

Parses the AT&T-style MSP430 assembly printed by GCC (including the '{' joined
instruction syntax) and executes it with stubs for the libgcc helpers
__mspabi_mpyll / __mspabi_sllll / __mspabi_srlll (ABI per gcc/config/msp430).
"""
import re, sys

M16 = 0xFFFF
M64 = (1 << 64) - 1

class CPU:
    def __init__(self, func_text, func_name):
        self.labels = {}
        self.instr = []
        self._parse(func_text, func_name)
        self.mem = bytearray(65536)
        self.reg = [0] * 16
        self.reg[1] = 0x8000  # SP
        self.pc = 0
        self.C = 0; self.Z = 0; self.N = 0; self.V = 0
        self.stats = {}
        self.helpers = 0
        self.helper_ops = 0

    # ---------- memory ----------
    def rd8(self, a):
        return self.mem[a & M16]
    def wr8(self, a, v):
        self.mem[a & M16] = v & 0xFF
    def rd16(self, a):
        a &= M16
        return self.mem[a] | (self.mem[(a + 1) & M16] << 8)
    def wr16(self, a, v):
        a &= M16
        self.mem[a] = v & 0xFF
        self.mem[(a + 1) & M16] = (v >> 8) & 0xFF
    def push(self, v):
        self.reg[1] = (self.reg[1] - 2) & M16
        self.wr16(self.reg[1], v & M16)
    def pop(self):
        v = self.rd16(self.reg[1])
        self.reg[1] = (self.reg[1] + 2) & M16
        return v

    # ---------- parsing ----------
    def _parse(self, text, func_name):
        labels = self.labels
        instr = self.instr
        started = False
        for raw in text.splitlines():
            line = raw.strip()
            if not line:
                continue
            if not started:
                if line == func_name + ':':
                    started = True
                continue
            if line.startswith(';'):
                continue
            if line.startswith('.size'):
                break
            # label(s) at line start
            while True:
                m = re.match(r'^([A-Za-z0-9_.$]+):\s*(.*)$', line)
                if not m:
                    break
                lbl, line = m.group(1), m.group(2).strip()
                labels[lbl] = len(instr)
                if not line:
                    break
            if not line:
                continue
            if line.startswith('.'):
                continue
            code = line.split(';')[0].strip()
            if not code:
                continue
            for seg in code.split('{'):
                seg = seg.strip()
                if not seg:
                    continue
                m = re.match(r'^([A-Z][A-Z0-9.]*)\s*(.*)$', seg)
                if not m:
                    raise ValueError('cannot parse: ' + repr(seg))
                mn = m.group(1)
                ostr = m.group(2).strip()
                ops = []
                if ostr:
                    ops = [p.strip() for p in re.split(r',(?![^()]*\))', ostr)]
                instr.append((mn, ops))

    def _operand(self, tok):
        t = tok.strip()
        m = re.match(r'^[rR](\d+)$', t)
        if m:
            return ('reg', int(m.group(1)))
        m = re.match(r'^@[rR](\d+)\+$', t)
        if m:
            return ('indinc', int(m.group(1)))
        m = re.match(r'^@[rR](\d+)$', t)
        if m:
            return ('ind', int(m.group(1)))
        m = re.match(r'^(-?(?:0x[0-9a-fA-F]+|\d+))\([rR](\d+)\)$', t)
        if m:
            off = int(m.group(1), 0) & 0xFFFF
            return ('idx', int(m.group(2)), off)
        if t.startswith('#'):
            v = t[1:].strip()
            if re.match(r'^-?(?:0x[0-9a-fA-F]+|\d+)$', v):
                return ('imm', int(v, 0) & 0xFFFF)
            return ('immsym', v)
        if t.startswith('&'):
            return ('abs', t[1:])
        return ('label', t)

    # ---------- addressing ----------
    def _read(self, op, bits):
        kind = op[0]
        if kind == 'reg':
            return self.reg[op[1]] & (0xFF if bits == 8 else 0xFFFF)
        if kind == 'imm':
            return op[1] & (0xFF if bits == 8 else 0xFFFF)
        if kind == 'ind':
            return self.rd8(self.reg[op[1]]) if bits == 8 else self.rd16(self.reg[op[1]])
        if kind == 'indinc':
            r = op[1]
            a = self.reg[r]
            v = self.rd8(a) if bits == 8 else self.rd16(a)
            self.reg[r] = (self.reg[r] + (1 if bits == 8 else 2)) & M16
            return v
        if kind == 'idx':
            a = (self.reg[op[1]] + op[2]) & M16
            return self.rd8(a) if bits == 8 else self.rd16(a)
        if kind == 'immsym':
            return self._sym_value(op[1])
        raise ValueError('bad src op ' + repr(op))

    def _write(self, op, val, bits):
        kind = op[0]
        if bits == 8:
            val &= 0xFF
        else:
            val &= 0xFFFF
        if kind == 'reg':
            self.reg[op[1]] = val & (0xFF if bits == 8 else 0xFFFF)
            return
        if kind == 'ind':
            if bits == 8: self.wr8(self.reg[op[1]], val)
            else: self.wr16(self.reg[op[1]], val)
            return
        if kind == 'indinc':
            r = op[1]; a = self.reg[r]
            if bits == 8: self.wr8(a, val)
            else: self.wr16(a, val)
            self.reg[r] = (self.reg[r] + (1 if bits == 8 else 2)) & M16
            return
        if kind == 'idx':
            a = (self.reg[op[1]] + op[2]) & M16
            if bits == 8: self.wr8(a, val)
            else: self.wr16(a, val)
            return
        raise ValueError('bad dst op ' + repr(op))

    def _sym_value(self, s):
        if s in self.labels:
            return self.labels[s]
        if s.startswith('__mspabi'):
            return s
        raise ValueError('unknown symbol ' + s)

    # ---------- flags ----------
    def _set_nz(self, res, bits):
        mask = 0xFF if bits == 8 else 0xFFFF
        res &= mask
        self.Z = 1 if res == 0 else 0
        self.N = 1 if (res >> (bits - 1)) & 1 else 0

    def _add(self, a, b, cin, bits):
        mask = 0xFF if bits == 8 else 0xFFFF
        full = (a & mask) + (b & mask) + cin
        res = full & mask
        self.C = 1 if full > mask else 0
        self.Z = 1 if res == 0 else 0
        self.N = 1 if (res >> (bits - 1)) & 1 else 0
        # overflow
        sign = 1 << (bits - 1)
        self.V = 1 if (~(a ^ b) & (a ^ res) & sign) else 0
        return res

    def _sub(self, a, b, bits):
        # flags for a - b (a = dst, b = src)
        mask = 0xFF if bits == 8 else 0xFFFF
        res = (a - b) & mask
        self.C = 1 if (a & mask) >= (b & mask) else 0
        self.Z = 1 if res == 0 else 0
        self.N = 1 if (res >> (bits - 1)) & 1 else 0
        sign = 1 << (bits - 1)
        self.V = 1 if ((a ^ b) & (a ^ res) & sign) else 0
        return res

    # ---------- helpers ----------
    def _call_helper(self, name):
        self.helpers += 1
        if name == '__mspabi_mpyll':
            a = self.reg[8] | (self.reg[9] << 16) | (self.reg[10] << 32) | (self.reg[11] << 48)
            b = self.reg[12] | (self.reg[13] << 16) | (self.reg[14] << 32) | (self.reg[15] << 48)
            r = (a * b) & M64
            self.helper_ops += 1
            self.reg[11] = 0
        elif name == '__mspabi_sllll':
            a = self.reg[8] | (self.reg[9] << 16) | (self.reg[10] << 32) | (self.reg[11] << 48)
            cnt = self.reg[12] & 0xFFFF
            r = (a << cnt) & M64 if cnt < 64 else 0
            self.helper_ops += 1
            self.reg[11] = 0
        elif name == '__mspabi_srlll':
            a = self.reg[8] | (self.reg[9] << 16) | (self.reg[10] << 32) | (self.reg[11] << 48)
            cnt = self.reg[12] & 0xFFFF
            r = (a >> cnt) if cnt < 64 else 0
            self.helper_ops += 1
            self.reg[11] = 0
        else:
            raise ValueError('unknown helper ' + name)
        for i in range(4):
            self.reg[12 + i] = (r >> (16 * i)) & 0xFFFF

    # ---------- execution ----------
    def run(self, max_steps=20000000):
        steps = 0
        n = len(self.instr)
        while 0 <= self.pc < n:
            steps += 1
            if steps > max_steps:
                raise RuntimeError('step limit')
            mn, ops = self.instr[self.pc]
            self.pc += 1
            if mn in ('MOV.W', 'MOV.B'):
                bits = 8 if mn.endswith('.B') else 16
                src, dst = self._operand(ops[0]), self._operand(ops[1])
                v = self._read(src, bits)
                self._write(dst, v, bits)
            elif mn in ('ADD.W', 'ADD'):
                src, dst = self._operand(ops[0]), self._operand(ops[1])
                a = self._read(dst, 16); b = self._read(src, 16)
                r = self._add(a, b, 0, 16)
                self._write(dst, r, 16)
            elif mn == 'ADDC':
                src, dst = self._operand(ops[0]), self._operand(ops[1])
                a = self._read(dst, 16); b = self._read(src, 16)
                r = self._add(a, b, self.C, 16)
                self._write(dst, r, 16)
            elif mn in ('SUB.W',):
                src, dst = self._operand(ops[0]), self._operand(ops[1])
                a = self._read(dst, 16); b = self._read(src, 16)
                r = self._sub(a, b, 16)
                self._write(dst, r, 16)
            elif mn in ('CMP.W',):
                src, dst = self._operand(ops[0]), self._operand(ops[1])
                a = self._read(dst, 16); b = self._read(src, 16)
                self._sub(a, b, 16)
            elif mn == 'BIT.W':
                src, dst = self._operand(ops[0]), self._operand(ops[1])
                a = self._read(dst, 16); b = self._read(src, 16)
                r = a & b
                self.Z = 1 if r == 0 else 0
                self.N = 1 if (r & 0x8000) else 0
                self.V = 0
            elif mn in ('BIS.W', 'BIS'):
                src, dst = self._operand(ops[0]), self._operand(ops[1])
                a = self._read(dst, 16); b = self._read(src, 16)
                r = a | b
                self._write(dst, r, 16)
                self._set_nz(r, 16)
            elif mn == 'AND.W':
                src, dst = self._operand(ops[0]), self._operand(ops[1])
                a = self._read(dst, 16); b = self._read(src, 16)
                r = a & b
                self._write(dst, r, 16)
                self._set_nz(r, 16)
            elif mn == 'AND.B':
                src, dst = self._operand(ops[0]), self._operand(ops[1])
                a = self._read(dst, 8); b = self._read(src, 8)
                r = (a & b) & 0xFF
                self._write(dst, r, 8)
                self.Z = 1 if r == 0 else 0
                self.N = 1 if (r & 0x80) else 0
            elif mn == 'BIC.W':
                src, dst = self._operand(ops[0]), self._operand(ops[1])
                a = self._read(dst, 16); b = self._read(src, 16)
                r = a & (~b & 0xFFFF)
                self._write(dst, r, 16)
                self._set_nz(r, 16)
            elif mn in ('RLAM.W', 'RLAM'):
                cnt = self._operand(ops[0])[1]
                dst = self._operand(ops[1])
                old = self._read(dst, 16)
                r = (old << cnt) & 0xFFFF
                self.C = ((old >> (16 - cnt)) & 1) if cnt else self.C
                self._write(dst, r, 16)
                self.Z = 1 if r == 0 else 0
                self.N = 1 if (r & 0x8000) else 0
                self.V = 0
            elif mn in ('RRAM.W', 'RRAM'):
                cnt = self._operand(ops[0])[1]
                dst = self._operand(ops[1])
                old = self._read(dst, 16)
                s = old - 0x10000 if (old & 0x8000) else old
                r = (s >> cnt) & 0xFFFF
                self.C = (old >> (cnt - 1)) & 1 if cnt else self.C
                self._write(dst, r, 16)
                self.Z = 1 if r == 0 else 0
                self.N = 1 if (r & 0x8000) else 0
                self.V = 0
            elif mn in ('PUSHM.W', 'PUSHM'):
                cnt = self._operand(ops[0])[1]
                rd = self._operand(ops[1])[1]
                for i in range(cnt):
                    self.push(self.reg[rd - i])
            elif mn in ('POPM.W', 'POPM'):
                cnt = self._operand(ops[0])[1]
                rd = self._operand(ops[1])[1]
                for i in range(cnt):
                    self.reg[rd - cnt + 1 + i] = self.pop()
            elif mn == 'CALL':
                tgt = ops[0].strip()
                if tgt.startswith('#'):
                    sym = tgt[1:].strip()
                else:
                    sym = tgt
                if sym.startswith('__mspabi'):
                    self._call_helper(sym)
                else:
                    if sym not in self.labels:
                        raise ValueError('unknown call target ' + sym)
                    self.push(self.pc & 0xFFFF)
                    self.pc = self.labels[sym]
            elif mn == 'RET':
                self.pc = self.pop()
                if self.pc >= 0x8000:  # sentinel
                    return steps
            elif mn == 'BR':
                tgt = ops[0].strip()
                if tgt.startswith('#'):
                    tgt = tgt[1:]
                lbl = tgt.strip()
                if lbl in self.labels:
                    self.pc = self.labels[lbl]
                else:
                    raise ValueError('unknown BR target ' + tgt)
            elif mn in ('JLO', 'JHS', 'JC', 'JNC', 'JEQ', 'JNE', 'JZ', 'JNZ', 'JN', 'JGE', 'JL', 'JMP'):
                self._count_branch(mn)
                tgt = ops[0].strip()
                if tgt.startswith('#'):
                    tgt = tgt[1:]
                take = False
                if mn in ('JLO', 'JNC'): take = (self.C == 0)
                elif mn in ('JHS', 'JC'): take = (self.C == 1)
                elif mn in ('JEQ', 'JZ'): take = (self.Z == 1)
                elif mn in ('JNE', 'JNZ'): take = (self.Z == 0)
                elif mn == 'JN': take = (self.N == 1)
                elif mn == 'JGE': take = (self.N == self.V)
                elif mn == 'JL': take = (self.N != self.V)
                elif mn == 'JMP': take = True
                if take:
                    self.stats['taken_' + mn] = self.stats.get('taken_' + mn, 0) + 1
                    self.pc = self.labels[tgt]
                else:
                    self.stats['nottaken_' + mn] = self.stats.get('nottaken_' + mn, 0) + 1
            else:
                raise ValueError('unhandled mnemonic ' + mn + ' at pc ' + str(self.pc - 1))
        return steps

    def _count_branch(self, mn):
        self.stats['br_' + mn] = self.stats.get('br_' + mn, 0) + 1

    # convenience memory helpers
    def write_limbs(self, addr, limbs):
        for i, v in enumerate(limbs):
            self.wr16(addr + 4 * i, v & 0xFFFF)
            self.wr16(addr + 4 * i + 2, (v >> 16) & 0xFFFF)
    def read_limbs(self, addr):
        out = []
        for i in range(21):
            lo = self.rd16(addr + 4 * i)
            hi = self.rd16(addr + 4 * i + 2)
            out.append(lo | (hi << 16))
        return out
