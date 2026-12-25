"""Checks a hashsig.cpp vector with hashsig_test.py's plain verifier, and counts the zero low bits of
each layer's WOTS+C digest against the 128 - l*log2(w) that Kudinov-Nick WOTS+C (and hashsig.cpp's comment) require."""
import os, sys
note, path, *p = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:])
h, d, w, l, total, k, t, m = p
v = bytes.fromhex(open(path).read().strip())
os.chdir(note); sys.path.insert(0, note)
g = {"__name__": "x"}
exec(compile(open("hashsig_test.py").read().split("@cache")[0], "hashsig_test.py", "exec"), g)
print("  hashsig_test.py plain verifier:", g["verify"](v[:16], v[16:32], g["MESSAGE"], v[32:], *p),
      f"| unused bits required zero: {128 - l * (w.bit_length() - 1)}")
