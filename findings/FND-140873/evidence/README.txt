Evidence for FND-140873. Clean-room: no Rust was compiled or executed.

Layout
-----
- fiat521.py         Python transcription of the fiat-crypto generated code in
                     p521 0.14.1 src/arithmetic/field/p521_64.rs (9x58
                     unsaturated limbs). It parses the generated Rust
                     (straight-line code, addcarryx/subborrowx/cmovznz helpers,
                     IndexConst accessors, out-params) and executes it with
                     exact wrapping semantics, reproducing the raw unreduced
                     limb values the crate produces. Optional argv[1]: path of
                     the generated p521_64.rs to transcribe.
- experiment.py      Experiment suite: finds the x of the small-y points,
                     models decompress(x, even) and to_affine on the 0.14.1
                     chains, and runs the sign/verify parity matrix (baseline
                     0.13.3, full patch, narrow patch, 0.14.1 upgrade).
- experiments-output.txt   Final clean-run output (fresh environment).
- probe_threshold.py Threshold probe: for which canonical result sizes the
                     chain output equals canonical + p.
- probe-output.txt   Its clean-run output.

Inputs to fetch (upstream RustCrypto sources; not copied here)
---------------------------------------------------------------
The generated field file the interpreter transcribes (both versions have
arithmetically identical carry chains; only codegen style differs):
  https://raw.githubusercontent.com/RustCrypto/elliptic-curves/42d76c29f2663c334b344ed75310259d09223a96/p521/src/arithmetic/field/p521_64.rs   (p521 v0.14.1)
  https://raw.githubusercontent.com/RustCrypto/elliptic-curves/24e3306c1aea26ab1b1a565efca066574059ca18/p521/src/arithmetic/field/p521_64.rs   (p521 v0.13.3)
Save one of them and run:
  python3 fiat521.py <path-to-p521_64.rs>
  python3 experiment.py
  python3 probe_threshold.py

Reproduction summary (see experiments-output.txt)
-------------------------------------------------
- sqrt via the exact 519-square chain, from the x of each small-y point:
  raw output = p + y for y in {5, 7, 9, 10, 14}; raw limb-0 LSB is the
  complement of the canonical parity in every case (is_odd() reads it raw).
- decompress(x, even) on those chains selects the odd-canonical root for all
  five points (the requested even root is the other one).
- Modeled to_affine (y = Y * Z^-1, Z^-1 canonical as p521 0.14.1 invert()
  produces it): raw = p + y on 24/24 Z samples per point, is_odd() wrong
  24/24; random-y control points: raw < p and is_odd() correct 0/144.
- Scheme matrix: only the full patch (three y_is_odd call sites plus lift_x
  root selection) restores node/wallet agreement on all five points; the
  narrow patch leaves the wallet's own verify rejecting node-valid
  signatures on small-y keys; the 0.14.1 upgrade behaves as 0.13.3.
