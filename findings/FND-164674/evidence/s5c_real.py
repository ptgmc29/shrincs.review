#!/usr/bin/env python3
"""
s5c_real.py: run the rational small-torsion screen on E(+/-b_632) over
F_p, p = 2^521-1, for every prime l <= 47, and write JSON results.

Consistency: E(-b_632) is the quadratic twist of E(+b_632), so the screen
run on E(+b) reports (l|N_+, l|N_-) and the screen run on E(-b) reports
(l|N_-, l|N_+); the two independent computations must agree exactly.
"""
import json
import sys
import time

sys.path.insert(0, ".")
import s5_divpoly as sd

P = (1 << 521) - 1
B632 = 0x35c435ac393bb2da2e4e3677d842a9c64db5994fa9c10d852c98bccc8d5735a1b27755f6c08947bc5b7e31405967ab5629f456f9f6aedc7940031c04fc37cbe5ce
ODD_PRIMES = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]


def run(which):
    b = B632 if which == "plus" else (-B632) % P
    a = -3
    out = []
    t0 = time.time()
    r2 = sd.screen_two_torsion(a, b, P, exp_bits=521)
    print(f"[{which}] l=2: deg_g={r2['deg_g']} 2|N:{r2['divides_N']} "
          f"[{time.time()-t0:.0f}s]", flush=True)
    out.append(r2)
    for l in ODD_PRIMES:
        tl = time.time()
        res = sd.screen_odd_prime(l, a, b, P, exp_bits=521)
        out.append(res)
        print(f"[{which}] l={l}: deg psi={res['deg_psi']} deg g={res['deg_g']} "
              f"l|N:{res['divides_N']} l|Ntw:{res['divides_Ntwist']} "
              f"nplus={res['nplus']} nminus={res['nminus']} "
              f"[{time.time()-tl:.0f}s]", flush=True)
    with open(f"screen_{which}.json", "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"[{which}] wrote screen_{which}.json; total {time.time()-t0:.0f}s",
          flush=True)


if __name__ == "__main__":
    run(sys.argv[1])
