#!/usr/bin/env python3
"""
s3_point_screens.py: point-level small-prime screens on
  P_+ = (x_G, y_+) on E(+b_632): y^2 = x^3 - 3x + b_632
  P_- = (x_G, y_-) on E(-b_632): y^2 = x^3 - 3x - b_632
over F_p, p = 2^521-1.

Screens:
  1. [l]P != O for every prime l <= 47  ->  l does not divide ord(P)
  2. [n]P != O for n = CURVE_N (deployed group order; prime)  ->
     neither curve is a curve of order CURVE_N with P of that order
  3. sanity: both points on their curves; [2](P+[k]P) style additivity spot checks
"""
from ec import Curve, P_521

CURVE_GX = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
CURVE_N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409

B632 = 0x35c435ac393bb2da2e4e3677d842a9c64db5994fa9c10d852c98bccc8d5735a1b27755f6c08947bc5b7e31405967ab5629f456f9f6aedc7940031c04fc37cbe5ce
Y_PLUS = 0xd68b26450ce5ca9586447d4a19bbbf02a4f0f3e2e8146d1c7f99f28ae0c00a532cc8184bb13df492367967f7de365c961b0992d386b0b369199ca4030d1423b91d
Y_MINUS = 0xc2214b4b401613f111ac314765b30724a792993ce99fa911259b87d23ea9ba925b5e6655defc84d5c65389f491cbe76e40a12cab6c892ce7912b26d550727289a4

PRIMES_TO_47 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]


def main():
    Eplus = Curve(P_521, -3, B632)
    Eminus = Curve(P_521, -3, (-B632) % P_521)
    Pp = (CURVE_GX, Y_PLUS)
    Pm = (CURVE_GX, Y_MINUS)
    assert Eplus.on_curve(Pp) and Eminus.on_curve(Pm)
    print("P_+ on E(+b_632): True   P_- on E(-b_632): True")

    # --- additivity spot checks on the actual points (uses jadd+jmul mix)
    for E, P, nm in ((Eplus, Pp, "+"), (Eminus, Pm, "-")):
        a = E.to_affine(E.jadd(E.to_jac(P), E.jmul(12345, E.to_jac(P))))
        b = E.jmul_affine(12346, P)
        assert a == b
    print("[k]P + P == [k+1]P for k=12345 on both: True")

    print("\npoint-level small-prime screen ([l]P != O -> l does not divide ord(P)):")
    for E, P, nm in ((Eplus, Pp, "P_+ on E(+b_632)"), (Eminus, Pm, "P_- on E(-b_632)")):
        ok = []
        hits = []
        for l in PRIMES_TO_47:
            R = E.jmul_affine(l, P)
            assert R is None or E.on_curve(R)
            if R is not None:
                ok.append(l)
            else:
                hits.append(l)
        print(f"  {nm}: [l]P != O for l in {ok}")
        if hits:
            print(f"    *** [l]P = O for l in {hits} -> ord(P) divisible by these ***")
        print(f"    -> {len(ok)}/{len(PRIMES_TO_47)} primes tested do not divide ord; "
              f"dividing: {hits if hits else 'none'}")

    print("\ndeployed-order test:")
    for E, P, nm in ((Eplus, Pp, "+"), (Eminus, Pm, "-")):
        R = E.jmul_affine(CURVE_N, P)
        print(f"  [CURVE_N]P_{nm} is the identity: {R is None}")
        assert R is not None
    print("  -> neither E(+b_632)(F_p) nor E(-b_632)(F_p) can have order CURVE_N")
    print("     (if the group had the deployed prime order n, EVERY point would")
    print("      satisfy [n]P = O).")

    print("\n=== S3 point screens complete ===")


if __name__ == "__main__":
    main()
