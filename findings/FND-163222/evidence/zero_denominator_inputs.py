import sys
sys.path.insert(0, '.')
import decaf448_model as M
P, D = M.P, M.D
def sqrt(x):
    x %= P
    r = pow(x, (P + 1) // 4, P)
    return r if r * r % P == x else None
cases = []
# u1 = (u0 + 1)(u0 - r) with u0 = D (r - 1), r = -t^2
r_a = (1 - pow(D, -1, P)) % P          # u0 = -1
r_b = D * pow(D - 1, -1, P) % P        # u0 = r
r_c = P - 1                            # r + 1 = 0 (the other zero of the denominator)
for name, r in (("u0=-1", r_a), ("u0=r", r_b), ("r+1=0", r_c)):
    t = sqrt(-r)
    print(f"{name}: r = {r:#x}"[:60], "... -r is square:", t is not None)
    if t is None: continue
    for tt in (t, P - t):
        cases.append((name, tt))
        if tt + P < 2**448: cases.append((name + " noncanonical", tt + P))
print("inputs with zero denominator:", len(cases))
ID = (0, 1, 1, 0)
for name, tval in cases:
    b = tval.to_bytes(56, "little")
    M.MUTANT["on"] = False; ref = M.map_(b)
    M.MUTANT["on"] = True; mut = M.map_(b)
    enc_ref = M.encode(ref); enc_mut = M.encode(mut)
    M.MUTANT["on"] = False
    dec_mut = M.decode(enc_mut)
    # also the full derivation with a benign second half (zero bytes) under the mutant
    M.MUTANT["on"] = True; der = M.derive(b + bytes(56)); enc_der = M.encode(der); M.MUTANT["on"] = False
    dec_der = M.decode(enc_der)
    print(f"{name:22s} t=...{tval % 2**32:08x} | ref: on_curve={M.on_curve(ref)} identity={M.equals(ref, ID)} enc=identity:{enc_ref == bytes(56)} | mutant: on_curve={M.on_curve(mut)} identity={M.equals(mut, ID)} enc=identity:{enc_mut == bytes(56)} enc_decodes={dec_mut is not None} | derive(b||0): on_curve={M.on_curve(der)} enc_decodes={dec_der is not None}")
