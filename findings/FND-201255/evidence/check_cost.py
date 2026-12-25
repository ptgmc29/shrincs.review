"""Confirms cris_cost.c (used by the model) equals the instruction-level interpreter cris_sim.py
running the preprocessed GCC 13.3.0 libgcc/config/cris/umulsidi3.S and mulsi3.S, v8 variant."""
import random, subprocess, ctypes
from cris_sim import load, umulsidi3, mul
subprocess.check_call(['gcc', '-O2', '-shared', '-fPIC', '-o', 'cris_cost.so', 'cris_cost.c'])
C = ctypes.CDLL('./cris_cost.so')
pu = load('umulsidi3_v8.s', '__umulsidi3'); pm = load('mulsi3_v8.s', '___Mul')
rnd = random.Random(5); bad = n = 0
for i in range(40000):
    u = rnd.getrandbits(rnd.choice([1, 15, 16, 17, 25, 30, 32])); v = rnd.getrandbits(rnd.choice([1, 15, 16, 17, 25, 30, 32]))
    if i % 5 == 0: u &= 0xffff0000
    if i % 9 == 0: v &= 0xffff0000
    if i % 13 == 0: u = (-rnd.getrandbits(30)) & 0xffffffff
    r, k, _ = umulsidi3(pu, u, v); bad += (k != C.cris_umulsidi3_cost(ctypes.c_uint(u), ctypes.c_uint(v), 1)) + (r != u * v)
    r, k, _ = mul(pm, u, v); bad += (k != C.cris_mul_cost(ctypes.c_uint(u), ctypes.c_uint(v))) + (r != (u * v) & 0xffffffff)
    n += 1
print(f'check_cost: {n} operand pairs, C cost vs interpreter mismatches (and wrong products) = {bad}')
