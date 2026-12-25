# Evidence for FND-164674

Standard-library Python 3 only; nothing to install. Every script was written
for this lease, and every algorithm is validated against brute-force ground
truth on small fields before it is trusted at full size. Run times on one
core: seconds for the controls and screens, about 7 minutes per point for
the 2^48 order bound, about 6 minutes per curve for the l <= 47 census.

## What each file is

| file | what it does |
|---|---|
| `ec.py` | elliptic-curve arithmetic (affine reference and Jacobian fast path, batch inversion) used by everything else |
| `s1_derive.py` | re-derives everything from the pinned source and the srand48 stream: stream anchors, FIPS expansion, calibration S_1135 -> CURVE_B, Euler gate, b_632, both lift points, residuals, twist relation, Hasse interval |
| `s2_ec_controls.py` | controls for the arithmetic: brute-forced group orders on five small fields, Lagrange, additivity, Jacobian == affine, and [n]G = O on the pinned curve |
| `s3_point_screens.py` | point-level screens: [l]P != O for every prime l <= 47 on both lift points; [n]P != O on both |
| `s4_bsgs.py` | baby-step giant-step order finder with self-tests against brute-force ground truth; `run plus 24` / `run minus 24` are the 2^48 runs |
| `s5_divpoly.py` | division polynomials, fast reduction, x^p mod psi_l, the psi-gcd screen and the trace-based classification of rational l-torsion |
| `s5b_controls.py` | controls for the polynomial machinery and the full screen: closed forms, root sets vs brute-forced torsion on Mersenne toy fields, 37-curve ground-truth comparison including full-rational-torsion cases |
| `s5c_real.py` | the real census run (one per curve); writes `screen_plus.json` / `screen_minus.json` |
| `s6_cm.py` | j-invariant vs the thirteen class-number-one CM values; Cornacchia census of |D| <= 500 with toy controls |
| `s7_summary.py` | cross-run mirror consistency, census shape checks, twist-sum checks mod l, trace constraints, CRT |
| `s8_roots.py` | extracts the actual rational torsion x-coordinates (order-3 on E(+b_632), order-7 on E(-b_632)) and verifies [l]P = O directly; cross-check against the earlier lane record's truncated witnesses |
| `rerun.sh` | the clean-state reproduction driver |
| `reproduction-run.txt` | full output of the clean-state reproduction run (all of the above in one fresh shell) |
| `bsgs_plus.log`, `bsgs_minus.log` | results of the two 2^48 order-bound runs (progress lines condensed) |
| `screen_plus.json`, `screen_minus.json` | raw census outputs (l <= 47, both curves) |

## Reproduce

```
python3 s1_derive.py
python3 s2_ec_controls.py
python3 s3_point_screens.py
python3 s4_bsgs.py selftest
python3 s5b_controls.py
python3 s6_cm.py
python3 s5c_real.py plus      # ~6 min
python3 s5c_real.py minus     # ~6 min
python3 s4_bsgs.py run plus 24   # ~7 min
python3 s4_bsgs.py run minus 24  # ~7 min
python3 s7_summary.py
python3 s8_roots.py
```

`s1_derive.py` carries the pinned constants inline; they were copied from the
pinned file at blob `bb13073c6608fbb56b3ed24eea569e7374ad8bae` (commit
`d8b78453361927175ce9c3c4465bd9294659f26a`) and the blob was verified by
`git hash-object` against the pin before use.
All other scripts hardcode the constants that `s1_derive.py` derives and
verifies, so they can be run independently. No file here executes anything
from the pinned repositories; no network access is used.
