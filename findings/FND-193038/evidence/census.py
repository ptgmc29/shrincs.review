#!/usr/bin/env python3
"""Census of IsStandardTx / Solver coverage in the pinned hashstone-rest test files.
Reads the copies in this directory (fetched verbatim from bitcoin-hashstone/bitcoin
at b469e9c9409301429f46a1fbeda005df702e7ca0, blob hashes in census-output.txt).
Usage: python3 census.py <dir-with-pinned-copies>"""
import glob, sys
d = sys.argv[1] if len(sys.argv) > 1 else "."
for p in sorted(glob.glob(d + "/src_*") + glob.glob(d + "/feature_*")):
    t = open(p, errors="replace").read()
    print(f"{p.split('/')[-1]}: bytes={len(t)} IsStandardTx={t.count('IsStandardTx')} "
          f"IsStandard(={t.count('IsStandard(')} Solver(={t.count('Solver(')} "
          f"P2MR={t.count('P2MR')} WITNESS_V2_P2MR={t.count('WITNESS_V2_P2MR')}")
