# Sign with the pinned BIP 363 reference (bip-0363/impl/shrincs.py, blob f689306a) until the
# WOTS+C grind counter needs its high byte. Writes lines in the same format as tovec.py.
import sys, hashlib
sys.path.insert(0, "/work/bip")
import shrincs as S
seed = hashlib.sha256(b"TASK-147706 test seed").digest() + bytes(16)
out = open(sys.argv[1], "w")
for shape, depth, ctrs in [(S.FXMSS_SHAPE_UNBALANCED, 1, [0, 1]), (S.FXMSS_SHAPE_BALANCED, 2, [3])]:
    sk, pk = S.shrincs_keygen(seed, bytes([shape, depth]))
    for state_ctr in ctrs:
        found = 0
        for i in range(2000):
            msg = hashlib.sha256(b"m%d" % i).digest()
            sig = S.shrincs_sign(msg, b"", sk, state_ctr, None)
            ind = sig[0]; d = 255 - ind; k = (min(d, 32) + 7) // 8
            ctr = int.from_bytes(sig[17 + k:19 + k], "big")
            if ctr >= 256:
                assert S.shrincs_verify(msg, sig, b"", pk) is True
                out.write(" ".join([pk.hex(), msg.hex(), "-", sig.hex(), "1",
                                    "bip_shape%d_depth%d_state%d_msg%d_counter%d" % (shape, depth, state_ctr, i, ctr)]) + "\n")
                found += 1
                if found == 3:
                    break
        print("shape", shape, "depth", depth, "state", state_ctr, "tried", i + 1, "found", found)
