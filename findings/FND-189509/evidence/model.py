"""Independent SHRINCS stateless verification, bottom-up valid grind model, and 0xc2 block budget check.

Implements shrincs::Verify directly from bitcoin-hashstone/bitcoin src/crypto/shrincs.cpp
at commit b469e9c9409301429f46a1fbeda005df702e7ca0. Does not import or execute contributor code.
"""

import hashlib
import json
import math
import os
import struct
import sys

N = 16
WOTS_CHAIN_MAX = 15
SPHX_LAYER_COUNT = 5
SPHX_XMSS_HEIGHT = 9
SPHX_FORS_HEIGHT = 13
SPHX_FORS_COUNT = 10
WOTS_TW_CHAIN_COUNT1 = 32
WOTS_TW_CHAIN_COUNT2 = 3
WOTS_TW_CHAIN_COUNT = 35
WOTS_TW_CHECKSUM_MAX = 480
FIXED_COMPRESSIONS = 243

SL_WOTS_TW_HASH = 0
SL_WOTS_TW_PK = 1
SL_XMSS_TREE = 2
SL_FORS_TREE = 3
SL_FORS_ROOTS = 4


def pack_adrs(height, index, typ, w1=0, w2=0, w3=0):
    return struct.pack(">BQBIII", height, index, typ, w1, w2, w3)


class Hasher:
    def __init__(self, pk_seed):
        assert len(pk_seed) == N
        self.seeded = hashlib.sha256(pk_seed + b"\x00" * (64 - N))

    def tweaked(self, adrs_bytes, inp):
        h = self.seeded.copy()
        h.update(adrs_bytes)
        h.update(inp)
        return h.digest()[:N]

    def parent(self, adrs_bytes, node, sibling, node_is_right):
        both = (sibling + node) if node_is_right else (node + sibling)
        return self.tweaked(adrs_bytes, both)


def nibbles32(x):
    out = []
    for b in x:
        out.append(b >> 4)
        out.append(b & 0x0F)
    return out


def wots_indexes(msg):
    idx = nibbles32(msg)
    s = sum(idx)
    csum = WOTS_TW_CHECKSUM_MAX - s
    return idx + [(csum >> 8) & 0xF, (csum >> 4) & 0xF, csum & 0xF]


def steps_for_S(S):
    c = 480 - S
    return 525 - S - ((c >> 8) & 0xF) - ((c >> 4) & 0xF) - (c & 0xF)


def wots_tw_pubkey_from_sig(hasher, sig, msg, layer, tree_addr, kp_idx, step_counter=None):
    indexes = wots_indexes(msg)
    wots_pk = bytearray()
    for i in range(WOTS_TW_CHAIN_COUNT):
        node = sig[i * N : (i + 1) * N]
        for j in range(indexes[i], WOTS_CHAIN_MAX):
            if step_counter is not None:
                step_counter[0] += 1
            node = hasher.tweaked(pack_adrs(layer, tree_addr, SL_WOTS_TW_HASH, kp_idx, i, j), node)
        wots_pk.extend(node)
    return hasher.tweaked(pack_adrs(layer, tree_addr, SL_WOTS_TW_PK, kp_idx, 0, 0), bytes(wots_pk))


def xmss_pubkey_from_sig(hasher, kp_idx, sig, msg, layer, tree_addr, xmss_h=SPHX_XMSS_HEIGHT, step_counter=None):
    wots_len = WOTS_TW_CHAIN_COUNT * N
    node = wots_tw_pubkey_from_sig(hasher, sig[:wots_len], msg, layer, tree_addr, kp_idx, step_counter)
    auth = sig[wots_len:]
    for k in range(xmss_h):
        sib = auth[k * N : (k + 1) * N]
        node = hasher.parent(
            pack_adrs(layer, tree_addr, SL_XMSS_TREE, 0, k + 1, kp_idx >> (k + 1)),
            node,
            sib,
            bool((kp_idx >> k) & 1),
        )
    return node


def hypertree_verify(hasher, msg, sig, tree_idx, leaf_idx, sl_root, xmss_h=SPHX_XMSS_HEIGHT, step_counter=None):
    xmss_sz = WOTS_TW_CHAIN_COUNT * N + xmss_h * N
    for j in range(SPHX_LAYER_COUNT):
        msg = xmss_pubkey_from_sig(
            hasher, leaf_idx, sig[j * xmss_sz : (j + 1) * xmss_sz], msg, j, tree_idx, xmss_h, step_counter
        )
        leaf_idx = tree_idx & ((1 << xmss_h) - 1)
        tree_idx >>= xmss_h
    return msg == sl_root


def fors_pubkey_from_sig(hasher, sig, msg_digest, tree_addr, kp_idx):
    roots = bytearray()
    byte_pos = bits = total = 0
    tree_sig_sz = N * (SPHX_FORS_HEIGHT + 1)
    for i in range(SPHX_FORS_COUNT):
        while bits < SPHX_FORS_HEIGHT:
            total = (total << 8) | msg_digest[byte_pos]
            byte_pos += 1
            bits += 8
        bits -= SPHX_FORS_HEIGHT
        idx = total >> bits
        total &= (1 << bits) - 1
        tsig = sig[i * tree_sig_sz : (i + 1) * tree_sig_sz]
        tidx = (i << SPHX_FORS_HEIGHT) + idx
        node = hasher.tweaked(pack_adrs(0, tree_addr, SL_FORS_TREE, kp_idx, 0, tidx), tsig[:N])
        for j in range(SPHX_FORS_HEIGHT):
            sib = tsig[N * (j + 1) : N * (j + 2)]
            node = hasher.parent(
                pack_adrs(0, tree_addr, SL_FORS_TREE, kp_idx, j + 1, tidx >> (j + 1)),
                node,
                sib,
                bool((tidx >> j) & 1),
            )
        roots.extend(node)
    return hasher.tweaked(pack_adrs(0, tree_addr, SL_FORS_ROOTS, kp_idx, 0, 0), bytes(roots))


def h_msg_sl(R, pk_seed, sl_root, ctx, sf_root, message):
    inner = hashlib.sha256(R + pk_seed + sl_root + bytes([0, len(ctx)]) + ctx + sf_root + message).digest()
    return hashlib.sha256(R + pk_seed + inner + b"\x00\x00\x00\x00").digest()


def slh_dsa_verify(message, sig, ctx, pk, xmss_h=SPHX_XMSS_HEIGHT, step_counter=None):
    pk_seed, sl_root, sf_root = pk[:16], pk[16:32], pk[32:48]
    if len(sig) == 0 or sig[0] != 255:
        return False
    s = sig[1:]
    fors_sz = N * SPHX_FORS_COUNT * (SPHX_FORS_HEIGHT + 1)
    ht_sz = SPHX_LAYER_COUNT * (WOTS_TW_CHAIN_COUNT * N + xmss_h * N)
    if len(s) != N + fors_sz + ht_sz:
        return False
    R = s[:16]
    fors_sig = s[16 : 16 + fors_sz]
    ht_sig = s[16 + fors_sz :]
    digest = h_msg_sl(R, pk_seed, sl_root, ctx, sf_root, message)
    fors_dig_sz = (SPHX_FORS_COUNT * SPHX_FORS_HEIGHT + 7) // 8
    tree_bits = xmss_h * (SPHX_LAYER_COUNT - 1)
    tree_sz = (tree_bits + 7) // 8
    leaf_sz = (xmss_h + 7) // 8
    tree_idx = int.from_bytes(digest[fors_dig_sz : fors_dig_sz + tree_sz], "big") & ((1 << tree_bits) - 1)
    leaf_idx = int.from_bytes(digest[fors_dig_sz + tree_sz : fors_dig_sz + tree_sz + leaf_sz], "big") & (
        (1 << xmss_h) - 1
    )
    hasher = Hasher(pk_seed)
    fors_pk = fors_pubkey_from_sig(hasher, fors_sig, digest[:fors_dig_sz], tree_idx, leaf_idx)
    return hypertree_verify(hasher, fors_pk, ht_sig, tree_idx, leaf_idx, sl_root, xmss_h, step_counter)


def wots_gen_and_pk(hasher, seed_tag, layer, tree_addr, kp_idx):
    sk = [hashlib.sha256(seed_tag + struct.pack(">I", i)).digest()[:N] for i in range(WOTS_TW_CHAIN_COUNT)]
    wots_pk = bytearray()
    for i in range(WOTS_TW_CHAIN_COUNT):
        node = sk[i]
        for j in range(WOTS_CHAIN_MAX):
            node = hasher.tweaked(pack_adrs(layer, tree_addr, SL_WOTS_TW_HASH, kp_idx, i, j), node)
        wots_pk.extend(node)
    return sk, hasher.tweaked(pack_adrs(layer, tree_addr, SL_WOTS_TW_PK, kp_idx, 0, 0), bytes(wots_pk))


def wots_sign_with_sk(hasher, sk, msg, layer, tree_addr, kp_idx):
    indexes = wots_indexes(msg)
    sig = bytearray()
    for i in range(WOTS_TW_CHAIN_COUNT):
        node = sk[i]
        for j in range(indexes[i]):
            node = hasher.tweaked(pack_adrs(layer, tree_addr, SL_WOTS_TW_HASH, kp_idx, i, j), node)
        sig.extend(node)
    return bytes(sig)


def grind_top_sibling(hasher, layer, tree_addr, left_root, height, min_steps):
    adrs = pack_adrs(layer, tree_addr, SL_XMSS_TREE, 0, height, 0)
    ctr = 0
    while True:
        sib = struct.pack(">QQ", layer, ctr)
        root = hasher.parent(adrs, left_root, sib, False)
        st = steps_for_S(sum(nibbles32(root)))
        if st >= min_steps:
            return sib, root, ctr + 1, st
        ctr += 1


def build_fors_ground(hasher, fors_dig, lidx, min_steps, tag):
    byte_pos = bits = total = 0
    fidx_list = []
    for _ in range(SPHX_FORS_COUNT):
        while bits < SPHX_FORS_HEIGHT:
            total = (total << 8) | fors_dig[byte_pos]
            byte_pos += 1
            bits += 8
        bits -= SPHX_FORS_HEIGHT
        fidx_list.append(total >> bits)
        total &= (1 << bits) - 1
    parts = []
    roots_prefix = bytearray()
    for i in range(SPHX_FORS_COUNT):
        tsig = b"".join(hashlib.sha256(f"{tag}_{i}_{k}".encode()).digest()[:N] for k in range(SPHX_FORS_HEIGHT + 1))
        parts.append(tsig)
        if i < SPHX_FORS_COUNT - 1:
            fidx = (i << SPHX_FORS_HEIGHT) + fidx_list[i]
            node = hasher.tweaked(pack_adrs(0, 0, SL_FORS_TREE, lidx, 0, fidx), tsig[:N])
            for j in range(SPHX_FORS_HEIGHT):
                sib = tsig[N * (j + 1) : N * (j + 2)]
                node = hasher.parent(
                    pack_adrs(0, 0, SL_FORS_TREE, lidx, j + 1, fidx >> (j + 1)), node, sib, bool((fidx >> j) & 1)
                )
            roots_prefix.extend(node)
    i9 = SPHX_FORS_COUNT - 1
    tsig9 = bytearray(parts[i9])
    fidx9 = (i9 << SPHX_FORS_HEIGHT) + fidx_list[i9]
    node9 = hasher.tweaked(pack_adrs(0, 0, SL_FORS_TREE, lidx, 0, fidx9), bytes(tsig9[:N]))
    for j in range(SPHX_FORS_HEIGHT - 1):
        sib = bytes(tsig9[N * (j + 1) : N * (j + 2)])
        node9 = hasher.parent(
            pack_adrs(0, 0, SL_FORS_TREE, lidx, j + 1, fidx9 >> (j + 1)), node9, sib, bool((fidx9 >> j) & 1)
        )
    adrs9_top = pack_adrs(0, 0, SL_FORS_TREE, lidx, SPHX_FORS_HEIGHT, fidx9 >> SPHX_FORS_HEIGHT)
    adrs_roots = pack_adrs(0, 0, SL_FORS_ROOTS, lidx, 0, 0)
    right9 = bool((fidx9 >> (SPHX_FORS_HEIGHT - 1)) & 1)
    ctr = 0
    while True:
        sib9 = struct.pack(">QQ", 0x464F5253, ctr)
        r9 = hasher.parent(adrs9_top, node9, sib9, right9)
        fpk = hasher.tweaked(adrs_roots, bytes(roots_prefix) + r9)
        st0 = steps_for_S(sum(nibbles32(fpk)))
        if st0 >= min_steps:
            tsig9[N * SPHX_FORS_HEIGHT : N * (SPHX_FORS_HEIGHT + 1)] = sib9
            parts[i9] = bytes(tsig9)
            return b"".join(parts), fpk, ctr + 1, st0
        ctr += 1


def run_all(vectors_path=None):
    # 1. Exact nibble-sum DP & grind cost model
    dp = {0: 1}
    for _ in range(32):
        ndp = {}
        for k, cnt in dp.items():
            for d in range(16):
                ndp[k + d] = ndp.get(k + d, 0) + cnt
        dp = ndp
    total_space = 16**32
    by_steps = {}
    for S, cnt in dp.items():
        st = steps_for_S(S)
        by_steps[st] = by_steps.get(st, 0) + cnt
    exp_layer = sum(st * cnt for st, cnt in by_steps.items()) / total_space
    mean_steps = 5 * exp_layer
    mean_comp = mean_steps + FIXED_COMPRESSIONS
    max_comp = 2550 + FIXED_COMPRESSIONS

    def trials_ge(T):
        return total_space / sum(cnt for st, cnt in by_steps.items() if st >= T)

    t435, t450, t465 = trials_ge(435), trials_ge(450), trials_ge(465)
    hmsg_trials = 2**37
    # Unconditional path (varying R: 4 compressions/trial; layer-0 FORS: 2 compressions/trial; XMSS sibling: 1/trial)
    c2190_R = t450 + 3 * t435 + 2 * t435 + 4 * hmsg_trials
    c2190_sf = t450 + 3 * t435 + 2 * t435 + 3 * hmsg_trials
    c2250_R = 4 * t450 + 2 * t450 + 4 * hmsg_trials
    c2325_R = 4 * t465 + 2 * t465 + 4 * hmsg_trials

    print("=== 1. Exact nibble-sum DP and valid-signature grind compressions ===")
    print(f"E[steps/layer] = {exp_layer:.6f}, 5-layer mean = {mean_steps:.4f}, mean comp = {mean_comp:.4f}, max comp = {max_comp} (ratio {max_comp/mean_comp:.4f})")
    print(f"Per-layer expected trials: >=435 -> {t435:.3e} (2^{math.log2(t435):.2f}); >=450 -> {t450:.3e} (2^{math.log2(t450):.2f}); >=465 -> {t465:.3e} (2^{math.log2(t465):.2f})")
    print(f"Valid 2,190 steps (435+450+435+435+435): {c2190_R:.3e} comp (2^{math.log2(c2190_R):.2f}) varying R; {c2190_sf:.3e} (2^{math.log2(c2190_sf):.2f}) varying sf_root (stack-supplied pk)")
    print(f"Valid 2,250 steps (450x5): {c2250_R:.3e} comp (2^{math.log2(c2250_R):.2f}) varying R")
    print(f"Valid 2,325 steps (465x5): {c2325_R:.3e} comp (2^{math.log2(c2325_R):.2f}) varying R")

    # 2. Official vector parity check (if path provided)
    if vectors_path and os.path.exists(vectors_path):
        vecs = json.load(open(vectors_path))
        sl_v = sl_inv = 0
        for v in vecs:
            sig = bytes.fromhex(v["sig"])
            if sig and sig[0] == 255:
                ok = slh_dsa_verify(bytes.fromhex(v["msg"]), sig, bytes.fromhex(v["ctx"]), bytes.fromhex(v["pubkey"]))
                assert ok == v["valid"]
                sl_v += int(v["valid"])
                sl_inv += int(not v["valid"])
        print(f"\n=== 2. Official shrincs_vectors.json stateless parity ===")
        print(f"Checked {sl_v} valid + {sl_inv} invalid = {sl_v + sl_inv} stateless vectors: ALL EXACT MATCH")

    # 3. End-to-end valid bottom-up grind demo (xmss_h=3 with live H_msg_sl match)
    pk_seed = b"PKSEED_DEMO_0001"
    sf_root = b"SFROOT_DEMO_0001"
    msg = hashlib.sha256(b"bitcoin-hashstone-valid-block-sighash").digest()
    ctx = b"bitcoin/tapscript"
    hasher = Hasher(pk_seed)
    fors_dig_sz = (SPHX_FORS_COUNT * SPHX_FORS_HEIGHT + 7) // 8

    def build_hypertree_demo(H, target_steps, prefix):
        half = 1 << (H - 1)
        l0_sks, level = [], []
        for li in range(half):
            sk, pk_leaf = wots_gen_and_pk(hasher, f"{prefix}_L0_{li}".encode(), 0, 0, li)
            l0_sks.append(sk)
            level.append(pk_leaf)
        l0_tree = [level]
        for lv in range(H - 1):
            level = [
                hasher.parent(pack_adrs(0, 0, SL_XMSS_TREE, 0, lv + 1, idx >> 1), level[idx], level[idx + 1], False)
                for idx in range(0, len(level), 2)
            ]
            l0_tree.append(level)
        sib0, root0, t0, st1 = grind_top_sibling(hasher, 0, 0, level[0], H, target_steps)
        lsigs = [None] * 5
        prev = root0
        trials = [0, t0, 0, 0, 0]
        steps = [0, st1, 0, 0, 0]
        for layer in range(1, 5):
            sk, wpk = wots_gen_and_pk(hasher, f"{prefix}_L{layer}_0".encode(), layer, 0, 0)
            wsig = wots_sign_with_sk(hasher, sk, prev, layer, 0, 0)
            node = wpk
            auth = bytearray()
            for k in range(H - 1):
                sib = hashlib.sha256(f"{prefix}_auth_{layer}_{k}".encode()).digest()[:N]
                auth.extend(sib)
                node = hasher.parent(pack_adrs(layer, 0, SL_XMSS_TREE, 0, k + 1, 0), node, sib, False)
            if layer < 4:
                sib_top, next_root, tr, st = grind_top_sibling(hasher, layer, 0, node, H, target_steps)
                auth.extend(sib_top)
                trials[layer + 1], steps[layer + 1] = tr, st
                prev = next_root
            else:
                sib_top = hashlib.sha256(f"{prefix}_auth_4_top".encode()).digest()[:N]
                auth.extend(sib_top)
                sl_root = hasher.parent(pack_adrs(4, 0, SL_XMSS_TREE, 0, H, 0), node, sib_top, False)
            lsigs[layer] = wsig + bytes(auth)
        return l0_sks, l0_tree, sib0, lsigs, sl_root, trials, steps

    H_TOY = 3
    l0_sks, l0_tree, sib0, lsigs, sl_root, trials, steps = build_hypertree_demo(H_TOY, 375, "TOY")
    tree_bits = H_TOY * (SPHX_LAYER_COUNT - 1)
    tree_sz, leaf_sz = (tree_bits + 7) // 8, (H_TOY + 7) // 8
    r_ctr = 0
    while True:
        R = struct.pack(">QQ", 0x52525252, r_ctr)
        dig = h_msg_sl(R, pk_seed, sl_root, ctx, sf_root, msg)
        tidx = int.from_bytes(dig[fors_dig_sz : fors_dig_sz + tree_sz], "big") & ((1 << tree_bits) - 1)
        lidx = int.from_bytes(dig[fors_dig_sz + tree_sz : fors_dig_sz + tree_sz + leaf_sz], "big") & ((1 << H_TOY) - 1)
        if tidx == 0 and lidx < (1 << (H_TOY - 1)):
            break
        r_ctr += 1
    fors_bytes, fpk, trials[0], steps[0] = build_fors_ground(hasher, dig[:fors_dig_sz], lidx, 375, "toy_fors")
    wsig0 = wots_sign_with_sk(hasher, l0_sks[lidx], fpk, 0, 0, lidx)
    auth0 = bytearray()
    cur = lidx
    for lv in range(H_TOY - 1):
        auth0.extend(l0_tree[lv][cur ^ 1])
        cur >>= 1
    auth0.extend(sib0)
    lsigs[0] = wsig0 + bytes(auth0)
    full_sig = bytes([255]) + R + fors_bytes + b"".join(lsigs)
    sc = [0]
    ok = slh_dsa_verify(msg, full_sig, ctx, pk_seed + sl_root + sf_root, xmss_h=H_TOY, step_counter=sc)
    assert ok and sc[0] == sum(steps)
    print("\n=== 3. Live bottom-up valid grind demonstrations ===")
    print(f"H={H_TOY} full slh_dsa_verify (incl. H_msg_sl): verify={ok}, leaf_idx={lidx}, R_trials={r_ctr+1}, layer_steps={steps}, total_steps={sc[0]}")

    # 4. Full BIP 363 parameter H=9 demo (256-leaf L0 left subtree, 5,777-byte signature)
    l0_sks_f, l0_tree_f, sib0_f, lsigs_f, sl_root_f, trials_f, steps_f = build_hypertree_demo(9, 375, "FULL")
    test_lidx = 173
    test_fdig = hashlib.sha256(b"sample-fors-digest").digest()[:fors_dig_sz]
    fors_f, fpk_f, trials_f[0], steps_f[0] = build_fors_ground(hasher, test_fdig, test_lidx, 375, "full_fors")
    wsig0_f = wots_sign_with_sk(hasher, l0_sks_f[test_lidx], fpk_f, 0, 0, test_lidx)
    auth0_f = bytearray()
    cur = test_lidx
    for lv in range(8):
        auth0_f.extend(l0_tree_f[lv][cur ^ 1])
        cur >>= 1
    auth0_f.extend(sib0_f)
    lsigs_f[0] = wsig0_f + bytes(auth0_f)
    ht_f = b"".join(lsigs_f)
    sig_len_f = 1 + 16 + len(fors_f) + len(ht_f)
    assert sig_len_f == 5777
    sc_f = [0]
    ok_f = hypertree_verify(
        hasher, fors_pubkey_from_sig(hasher, fors_f, test_fdig, 0, test_lidx), ht_f, 0, test_lidx, sl_root_f, 9, sc_f
    )
    assert ok_f and sc_f[0] == sum(steps_f)
    print(f"H=9 full BIP 363 params (256-leaf L0, sig_len={sig_len_f}): hypertree_verify={ok_f}, leaf_idx={test_lidx}, layer_steps={steps_f}, total_steps={sc_f[0]}")

    # 5. Minimal single-sig witness repeats & 4M-WU SegWit block bounds (>= 1,002 WU overhead)
    print("\n=== 4. Minimal witness repeats and 4M-WU SegWit block bounds (overhead >= 1,002 WU) ===")
    for label, ctrl_len in [("P2MR depth 0", 1), ("P2TR depth 0", 33)]:
        for charge in (750, 870):
            max_k = 0
            for k in range(1, 20):
                slen = 49 + 2 * (k - 1) + 1
                wit_bytes = 1 + 5780 + (1 + slen) + (1 + ctrl_len)
                if k * charge <= 50 + wit_bytes:
                    max_k = k
            slen = 49 + 2 * (max_k - 1) + 1
            budget = 50 + 1 + 5780 + (1 + slen) + (1 + ctrl_len)
            print(f"{label}, charge={charge}: max repeats = {max_k} (budget={budget}, used={max_k*charge}, next={((max_k+1)*charge)} > {budget+2})")

    # Minimum SegWit block overhead: header (320) + tx count (4) + coinbase (>=436) + spending tx non-witness (>=242) = 1,002 WU
    max_wit = 4_000_000 - 1002
    budget_block = max_wit + 50
    bip340_checks = budget_block // 50
    invalid_inputs = (4_000_000 - 760) // (41 * 4 + 5780 + 53 + 2 + 1)
    for charge in (750, 870):
        checks = budget_block // charge
        for name, st in [("mean (1335.6)", mean_steps), ("2190 (~2^43.5)", 2190), ("2250 (~2^46.0)", 2250), ("2325 (~2^56.4)", 2325), ("max (2550)", 2550)]:
            sse4_x = 9.79 * (st + FIXED_COMPRESSIONS) / mean_comp
            ratio = (checks * sse4_x) / bip340_checks
            print(f"4M-WU valid block, charge={charge}, {name}: {checks} checks * {sse4_x:.2f}x = {checks*sse4_x:.0f} BIP340-eq ({ratio:.3f}x of {bip340_checks})")
    print(f"4M-WU invalid block (distinct inputs, 1 check/input): max ~{invalid_inputs} checks * 17.32x = {invalid_inputs*17.32:.0f} BIP340-eq ({invalid_inputs*17.32/bip340_checks:.3f}x of {bip340_checks})")


if __name__ == "__main__":
    vpath = sys.argv[1] if len(sys.argv) > 1 else None
    run_all(vpath)
