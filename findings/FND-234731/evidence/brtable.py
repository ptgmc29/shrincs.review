#!/usr/bin/env python3
"""For each br_table in the named functions of a .wasm module, print its target count and
the 12 instructions that compute its index. Reuses the decoder of wasmops.py."""
import sys, importlib.util
spec = importlib.util.spec_from_file_location('w', '/work/repro/wasmops.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
NAMES = {0x20: 'local.get', 0x21: 'local.set', 0x22: 'local.tee', 0x41: 'i32.const', 0x42: 'i64.const', 0x28: 'i32.load', 0x29: 'i64.load',
         0x6A: 'i32.add', 0x6B: 'i32.sub', 0x71: 'i32.and', 0x76: 'i32.shr_u', 0x7C: 'i64.add', 0x7D: 'i64.sub', 0x7E: 'i64.mul', 0x83: 'i64.and',
         0x88: 'i64.shr_u', 0xA7: 'i32.wrap_i64', 0x6C: 'i32.mul', 0x0D: 'br_if', 0x46: 'i32.eq', 0x51: 'i64.eq', 0x10: 'call', 0x02: 'block', 0x03: 'loop', 0x0B: 'end',
         0x74: 'i32.shl', 0x86: 'i64.shl', 0x47: 'i32.ne', 0x4D: 'i32.le_u', 0x49: 'i32.lt_u', 0x1B: 'select', 0x45: 'i32.eqz', 0x50: 'i64.eqz', 0x54: 'i64.lt_u', 0x56: 'i64.gt_u'}
def main(path, pattern):
    b = open(path, 'rb').read(); i = 8; secs = []
    while i < len(b):
        sid = b[i]; i += 1; size, i = w.uleb(b, i); secs.append((sid, i, i + size)); i += size
    names = {}
    for sid, i, end in secs:
        if sid == 0:
            l, j = w.uleb(b, i)
            if b[j:j + l] == b'name':
                j += l
                while j < end:
                    sub = b[j]; j += 1; sz, j = w.uleb(b, j); se = j + sz
                    if sub == 1:
                        n, k = w.uleb(b, j)
                        for _ in range(n):
                            idx, k = w.uleb(b, k); l2, k = w.uleb(b, k); names[idx] = b[k:k + l2].decode(); k += l2
                    j = se
    for sid, i, end in secs:
        if sid != 10: continue
        n, j = w.uleb(b, i)
        for x in range(n):
            sz, j = w.uleb(b, j); start, stop = j, j + sz; j = stop
            if pattern not in names.get(x, ''): continue
            k = start; nl, k = w.uleb(b, k)
            for _ in range(nl): _, k = w.uleb(b, k); k += 1
            hist = []
            # reuse a tiny walker: record (opcode, immediate) for MVP opcodes, abort on prefixes we do not print
            while k < stop:
                op = b[k]; at = k; k += 1; imm = ''
                if op in (0x02, 0x03, 0x04): k = w.blocktype(b, k)
                elif op in (0x0C, 0x0D, 0x10, 0x12, 0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0xD2): v, k = w.uleb(b, k); imm = v
                elif op == 0x0E:
                    cnt, k = w.uleb(b, k); tg = []
                    for _ in range(cnt + 1): v, k = w.uleb(b, k); tg.append(v)
                    print('%s: br_table at byte %d, %d targets + default; distinct targets %d' % (names[x][:90], at, cnt, len(set(tg))))
                    print('   index computed by:', ' ; '.join('%s %s' % (NAMES.get(o, '0x%02X' % o), m) for o, m in hist[-12:]))
                elif op in (0x11, 0x13): _, k = w.uleb(b, k); _, k = w.uleb(b, k)
                elif op == 0x1C: c, k = w.uleb(b, k); k += c
                elif 0x28 <= op <= 0x3E: a, k = w.uleb(b, k); o, k = w.uleb(b, k); imm = 'off=%d' % o
                elif op in (0x3F, 0x40): _, k = w.uleb(b, k)
                elif op in (0x41, 0x42): v, k = w.sleb(b, k); imm = v
                elif op == 0x43: k += 4
                elif op == 0x44: k += 8
                elif op == 0xD0: k += 1
                elif op == 0xFC:
                    s, k = w.uleb(b, k)
                    if s == 8: _, k = w.uleb(b, k); k += 1
                    elif s in (9, 13, 15, 16, 17): _, k = w.uleb(b, k)
                    elif s == 10: k += 2
                    elif s == 11: k += 1
                    elif s in (12, 14): _, k = w.uleb(b, k); _, k = w.uleb(b, k)
                elif op == 0xFD:
                    s, k = w.uleb(b, k)
                    if s <= 11 or s in (92, 93): k = w.memarg(b, k)
                    elif s in (12, 13): k += 16
                    elif 21 <= s <= 34: k += 1
                    elif 84 <= s <= 91: k = w.memarg(b, k); k += 1
                hist.append((op, imm))
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
