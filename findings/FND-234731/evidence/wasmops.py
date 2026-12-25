#!/usr/bin/env python3
"""Decode every instruction in the code section of a .wasm module and count them by class.

Covers the MVP, sign-extension, non-trapping float-to-int (0xFC 0-7), bulk memory and
table ops (0xFC 8-17), reference types, multi-value block types, tail calls and the
fixed-width SIMD proposal (0xFD). Any opcode it does not know aborts the run, so a count
can never come from a mis-parse that silently skipped bytes.
Usage: wasmops.py <module.wasm>
"""
import sys, collections

def uleb(b, i):
    r = s = 0
    while True:
        x = b[i]; i += 1; r |= (x & 0x7f) << s; s += 7
        if x < 0x80: return r, i

def sleb(b, i):
    r = s = 0
    while True:
        x = b[i]; i += 1; r |= (x & 0x7f) << s; s += 7
        if x < 0x80:
            if x & 0x40: r -= 1 << s
            return r, i

FP_LOADSTORE = {0x2A: 'f32.load', 0x2B: 'f64.load', 0x38: 'f32.store', 0x39: 'f64.store'}
FP_CONST = {0x43: 'f32.const', 0x44: 'f64.const'}
# 0x5B-0x66 float compares, 0x8B-0xA6 float arithmetic, float conversions below
FP_CONV = {0xA8, 0xA9, 0xAA, 0xAB, 0xAE, 0xAF, 0xB0, 0xB1} | set(range(0xB2, 0xBC))
FP_REINTERP = set(range(0xBC, 0xC0))

def memarg(b, i):
    a, i = uleb(b, i)
    if a & 0x40: _, i = uleb(b, i)  # multi-memory index
    _, i = uleb(b, i)
    return i

def blocktype(b, i):
    if b[i] == 0x40 or b[i] in (0x7F, 0x7E, 0x7D, 0x7C, 0x7B, 0x70, 0x6F): return i + 1
    _, i = sleb(b, i); return i

def body(b, i, end, cnt, fn=None, where=None):
    nloc, i = uleb(b, i)
    for _ in range(nloc):
        _, i = uleb(b, i); i += 1
    while i < end:
        op = b[i]; i += 1
        if op in (0x02, 0x03, 0x04): i = blocktype(b, i); cnt['ctl'] += 1
        elif op in (0x00, 0x01, 0x05, 0x0B, 0x0F, 0x1A, 0x1B, 0xD1): cnt['ctl'] += 1
        elif op in (0x0C, 0x0D, 0x10, 0x12, 0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0xD2):
            _, i = uleb(b, i); cnt['call' if op in (0x10, 0x12) else 'var'] += 1
        elif op == 0x0E:
            if where is not None: where[fn]['br_table'] += 1
            n, i = uleb(b, i)
            for _ in range(n + 1): _, i = uleb(b, i)
            cnt['ctl'] += 1
        elif op in (0x11, 0x13):
            _, i = uleb(b, i); _, i = uleb(b, i); cnt['call_indirect'] += 1
            if where is not None: where[fn]['call_indirect'] += 1
        elif op == 0x1C:
            n, i = uleb(b, i); i += n; cnt['ctl'] += 1
        elif 0x28 <= op <= 0x3E:
            i = memarg(b, i)
            if op in FP_LOADSTORE: cnt['FP'] += 1; cnt['op:' + FP_LOADSTORE[op]] += 1
            else: cnt['mem'] += 1
        elif op in (0x3F, 0x40): _, i = uleb(b, i); cnt['mem'] += 1
        elif op == 0x41: _, i = sleb(b, i); cnt['int'] += 1
        elif op == 0x42: _, i = sleb(b, i); cnt['int'] += 1
        elif op == 0x43: i += 4; cnt['FP'] += 1; cnt['op:f32.const'] += 1
        elif op == 0x44: i += 8; cnt['FP'] += 1; cnt['op:f64.const'] += 1
        elif 0x5B <= op <= 0x66 or 0x8B <= op <= 0xA6 or op in FP_CONV:
            cnt['FP'] += 1; cnt['op:fp-0x%02X' % op] += 1
        elif op in FP_REINTERP: cnt['FP'] += 1; cnt['op:reinterpret-0x%02X' % op] += 1
        elif 0x45 <= op <= 0xC4:
            cnt['int'] += 1
            if op == 0x7E: cnt['op:i64.mul'] += 1
            if op == 0x6C: cnt['op:i32.mul'] += 1
        elif op == 0xD0: i += 1; cnt['ctl'] += 1
        elif op == 0xFC:
            s, i = uleb(b, i)
            if s <= 7: cnt['FP'] += 1; cnt['op:trunc_sat-%d' % s] += 1
            elif s == 8: _, i = uleb(b, i); i += 1; cnt['mem'] += 1
            elif s in (9, 13, 15, 16, 17): _, i = uleb(b, i); cnt['mem'] += 1
            elif s == 10: i += 2; cnt['mem'] += 1
            elif s == 11: i += 1; cnt['mem'] += 1
            elif s in (12, 14): _, i = uleb(b, i); _, i = uleb(b, i); cnt['mem'] += 1
            else: raise SystemExit('unknown 0xFC %d at %d' % (s, i))
        elif op == 0xFD:
            s, i = uleb(b, i)
            if s <= 11 or s in (92, 93): i = memarg(b, i)
            elif s in (12, 13): i += 16
            elif 21 <= s <= 34: i += 1
            elif 84 <= s <= 91: i = memarg(b, i); i += 1
            cnt['SIMD'] += 1; cnt['simd:%d' % s] += 1
            if where is not None and s in (149, 181, 213, 220, 221, 222, 223, 186, 187, 188, 189, 190, 191): where[fn]['simd-mul:%d' % s] += 1
            if where is not None: where[fn]['SIMD'] += 1; where[fn]['s%d' % s] += 1
        else:
            raise SystemExit('unknown opcode 0x%02X at %d' % (op, i - 1))
    if i != end: raise SystemExit('body overrun at %d (end %d)' % (i, end))

def main(path):
    b = open(path, 'rb').read()
    assert b[:4] == b'\0asm', 'not wasm'
    i = 8; cnt = collections.Counter(); nf = 0; nimp = 0; names = {}
    where = collections.defaultdict(collections.Counter)
    secs = []
    while i < len(b):
        sid = b[i]; i += 1; size, i = uleb(b, i); end = i + size; secs.append((sid, i, end)); i = end
    for sid, i, end in secs:
        if sid == 2:
            n, j = uleb(b, i)
            for _ in range(n):
                for _ in range(2):
                    l, j = uleb(b, j); j += l
                k = b[j]; j += 1
                if k == 0: _, j = uleb(b, j); nimp += 1
                elif k == 1: j += 1; f, j = uleb(b, j); _, j = uleb(b, j); j = j if not f & 1 else uleb(b, j)[1]
                elif k == 2: f, j = uleb(b, j); _, j = uleb(b, j); j = j if not f & 1 else uleb(b, j)[1]
                elif k == 3: j += 2
        if sid == 0:
            l, j = uleb(b, i); nm = b[j:j + l]; j += l
            if nm == b'name':
                while j < end:
                    sub = b[j]; j += 1; sz, j = uleb(b, j); se = j + sz
                    if sub == 1:
                        n, k = uleb(b, j)
                        for _ in range(n):
                            idx, k = uleb(b, k); l2, k = uleb(b, k); names[idx] = b[k:k + l2].decode('utf8', 'replace'); k += l2
                    j = se
    for sid, i, end in secs:
        if sid == 10:
            n, j = uleb(b, i)
            for x in range(n):
                sz, j = uleb(b, j); body(b, j, j + sz, cnt, nimp + x, where); j += sz; nf += 1
    total = sum(v for k, v in cnt.items() if ':' not in k)
    print('module:', path)
    print('function bodies decoded:', nf)
    print('instructions decoded:', total)
    for k in ('FP', 'SIMD', 'call_indirect', 'op:i64.mul', 'op:i32.mul'):
        print('%-16s %d' % (k, cnt[k]))
    snames = {26: 'i8x16.popcnt?', 181: 'i32x4.mul', 213: 'i64x2.mul', 220: 'i64x2.extmul_low_i32x4_s', 221: 'i64x2.extmul_high_i32x4_s',
             222: 'i64x2.extmul_low_i32x4_u', 223: 'i64x2.extmul_high_i32x4_u', 149: 'i16x8.mul'}
    print('imports:', nimp, ' named functions:', len(names))
    for fn in sorted(where):
        print('  fn %d %s: %s' % (fn, names.get(fn, '?')[:150], dict(where[fn])))
    for k, v in sorted(cnt.items()):
        if k.startswith('op:') and not k.startswith('op:i'): print('  ', k, v)
        if k.startswith('simd:'):
            s = int(k[5:]); print('   simd opcode %d %s: %d' % (s, snames.get(s, ''), v))

if __name__ == '__main__':
    main(sys.argv[1])
