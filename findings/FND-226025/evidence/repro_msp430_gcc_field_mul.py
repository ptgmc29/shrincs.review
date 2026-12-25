#!/usr/bin/env python3
"""Reproduce FND-226025: dynamic evidence for msp430-unknown-elf-gcc 14.2.0
lowering 64-bit carries in p521_fe_mul_inner / p521_fe_sqr_inner.

Executes the GCC 14.2.0 -O2 output in evidence/gcc142_O2_field_mul.s with the
minimal MSP430 interpreter in msp430_emu.py (libgcc helpers __mspabi_mpyll /
__mspabi_sllll / __mspabi_srlll stubbed atomically per MSPABI conventions),
on 20 deterministic random canonical field elements, compares the 21 output
limbs against Python big-int arithmetic mod 2^521-1, and prints the dynamic
instruction and taken-carry-branch counts.

Run:  python3 repro_msp430_gcc_field_mul.py
"""
import pathlib, re, random, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from msp430_emu import CPU

P = (1 << 521) - 1

def get_func(txt, name):
    m = re.search(r'^%s:\n' % name, txt, re.M)
    start = m.start()
    m2 = re.search(r'\.size\s+%s,' % name, txt[start:])
    return txt[start:start + m2.end()]

def limbs_to_int(limbs):
    return sum((v & 0xFFFFFFFF) << (25 * i) for i, v in enumerate(limbs))

def int_to_limbs(v):
    return [(v >> (25 * i)) & ((1 << 25) - 1) for i in range(20)] + [(v >> 500) & ((1 << 21) - 1)]

def rand_fe(rng):
    limbs = [rng.getrandbits(25) for _ in range(20)] + [rng.getrandbits(21)]
    v = limbs_to_int(limbs)
    return limbs if v < P else int_to_limbs(v - P)

def run(asm_text, fn, args):
    cpu = CPU(get_func(asm_text, fn), fn)
    r = 0x2200
    for i in range(21):
        cpu.wr16(r + 4 * i, 0); cpu.wr16(r + 4 * i + 2, 0)
    if fn == "call_fe_mul":
        cpu.write_limbs(0x2000, args[0]); cpu.write_limbs(0x2100, args[1])
        cpu.reg[12] = r; cpu.reg[13] = 0x2000; cpu.reg[14] = 0x2100
    else:
        cpu.write_limbs(0x2000, args[0])
        cpu.reg[12] = r; cpu.reg[13] = 0x2000
    cpu.reg[1] = 0x8000
    cpu.push(0x8001)
    steps = cpu.run()
    taken = {k[6:]: v for k, v in cpu.stats.items() if k.startswith('taken_')}
    return steps, taken, limbs_to_int(cpu.read_limbs(r)) % P

def main():
    asm = (HERE / 'gcc142_O2_field_mul.s').read_text()
    rng = random.Random(20261224)
    vecs = [(rand_fe(rng), rand_fe(rng)) for _ in range(20)]
    print("GCC 14.2.0 -O2 standalone TU; 20 random canonical inputs; all outputs checked mod 2^521-1")
    ok_all = True
    for fn, kind in [("call_fe_mul", "mul"), ("call_fe_sqr", "sqr")]:
        steps_l, carry_l = [], []
        for la, lb in vecs:
            A, B = limbs_to_int(la) % P, limbs_to_int(lb) % P
            args = (la, lb) if kind == "mul" else (la,)
            steps, taken, outv = run(asm, fn, args)
            expect = (A * B) % P if kind == "mul" else (A * A) % P
            ok_all &= (outv == expect)
            steps_l.append(steps)
            carry_l.append(taken.get('JLO', 0) + taken.get('JHS', 0))
        print(f"{kind}: steps {min(steps_l)}..{max(steps_l)} (spread {max(steps_l)-min(steps_l)}, "
              f"{len(set(steps_l))}/20 unique), taken carry branches {min(carry_l)}..{max(carry_l)}")
    for name, la in [("zero", [0] * 21), ("one", [1] + [0] * 20), ("p-1", int_to_limbs(P - 1))]:
        for fn, kind in [("call_fe_mul", "mul"), ("call_fe_sqr", "sqr")]:
            args = (la, la) if kind == "mul" else (la,)
            steps, taken, outv = run(asm, fn, args)
            A = limbs_to_int(la) % P
            ok_all &= (outv == ((A * A) % P if kind == "mul" else (A * A) % P))
            print(f"edge {kind} a={name}: steps {steps}, taken carry branches {taken.get('JLO',0)+taken.get('JHS',0)}")
    print("ALL OUTPUTS MATCH:", ok_all)

if __name__ == '__main__':
    main()
