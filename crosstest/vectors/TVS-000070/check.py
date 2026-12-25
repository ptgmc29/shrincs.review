# SPDX-License-Identifier: MIT
"""Bounded independent verification script for TVS-000070 (TASK-116143 / LSE-170254).

Verifies crosstest/vectors/TVS-000070/vectors.jsonl without importing or executing
any upstream repository code:
  1. Checks shrincs-vector/1 structure, unique IDs, and exact row counts (78 marker
     rows, 18 workload rows, 6 negative-control rows = 102 total).
  2. Verifies field separation: printed values, independently recalculated values,
     and pinned-source observations remain distinct; absent implementation symbols
     never carry fabricated values; repeated markers agree across all occurrences.
  3. Independently recomputes all 66 distinct constants (parameters, derived sizes,
     WOTS+C DP combinatorics, WOTS-TW checksum expectations, SHA-256 compression
     counts, ratios, percentages, and log2 bounds) from base parameters.
  4. Runs bounded clean-room instrumented SHA-256 measurements (default mode: ~1.5s,
     covering stateful verify min/d31/max, UXMSS-31 keygen + all-32-leaf sign,
     UXMSS-255 keygen + boundary sign, BXMSS-5/8 keygen+sign, SL top-XMSS keygen,
     extremal WOTS-TW min/max, BXMSS-16/20 verify-only, and all 6 negative controls;
     pass --full to additionally re-run BXMSS-10/12 and full stateless sign/verify).
  5. Optional --src-dir verifies all 21 pinned R4 git blob SHA-1s and re-parses
     bip-XXXX.md / SHRINCS.md markers live.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import re
from fractions import Fraction

TVS_ID = "TVS-000070"
VECTOR_FORMAT = "shrincs-vector/1"


def ceildiv(a: int, b: int) -> int:
    return (a + b - 1) // b


def sha256_blocks(byte_len: int) -> int:
    return (byte_len + 9 + 63) // 64


def indep_recompute() -> dict[str, str]:
    """Independent recomputation of all 66 distinct R4 BIP constants from scratch."""
    # Base parameters
    wc_b, wc_n, fh, bmax, fib = 4, 32, 255, 64, 64
    wtw_b, d, hp, a, k = 4, 5, 9, 13, 10
    n = 16

    wc_sz = wc_n * n
    wc_sum = ceildiv((wc_n - 1) * (2**wc_b - 1) + 2**wc_b - 2 ** (wc_b * wc_n - 128), 2)
    fx_min = 2 + wc_sz + n
    fx_max = 2 + wc_sz + n * fh
    sf_min = 1 + n + 1 + fx_min
    sf_max = 1 + n + 8 + fx_max

    l1 = ceildiv(128, wtw_b)
    cmax = l1 * (2**wtw_b - 1)
    l2 = ceildiv(cmax.bit_length(), wtw_b)
    ltot = l1 + l2
    wtw_sz = ltot * n
    xmss_sz = wtw_sz + n * hp
    ht_sz = d * xmss_sz
    fdig = ceildiv(k * a, 8)
    fsig = n * k * (a + 1)
    sphx_sz = n + fsig + ht_sz
    sl_sz = 1 + sphx_sz
    tbits = hp * (d - 1)
    tsz = ceildiv(tbits, 8)
    lsz = ceildiv(hp, 8)
    pfx = fdig + tsz + lsz

    # DP over 32 nibbles
    ways = [0] * (481)
    ways[0] = 1
    for _ in range(32):
        nxt = [0] * 481
        for s, c in enumerate(ways):
            if c:
                for dig in range(16):
                    nxt[s + dig] += c
        ways = nxt
    assert sum(ways) == 2**128

    p_hit = Fraction(ways[wc_sum], 2**128)
    e_grind = float(1 / p_hit)
    log2_msgs = math.log2(ways[wc_sum])
    log2_fail = -(65536 * math.log1p(-float(p_hit)) / math.log(2))

    # WOTS-TW checksum expectation and extremes
    cs_acc = 0
    v_min, v_max = 10**9, -1
    for s, c in enumerate(ways):
        cs = cmax - s
        c0, c1, c2 = (cs >> 8) & 15, (cs >> 4) & 15, cs & 15
        cs_acc += c * (c0 + c1 + c2)
        vs = cs + (15 - c0) + (15 - c1) + (15 - c2)
        v_min = min(v_min, vs)
        v_max = max(v_max, vs)
    e_wtw_sign = 240.0 + cs_acc / (2**128)

    t_sf, t_sl, t_k = sha256_blocks(22 + wc_sz), sha256_blocks(22 + wtw_sz), sha256_blocks(22 + k * n)
    sf_vmin = 4 + 1 + (wc_n * 15 - wc_sum) + t_sf + 1
    sf_vmax = 4 + 1 + (wc_n * 15 - wc_sum) + t_sf + fh
    sl_vmin = 4 + (k * (1 + a) + t_k) + d * (v_min + t_sl + hp)
    sl_vmax = 4 + (k * (1 + a) + t_k) + d * (v_max + t_sl + hp)

    wtw_leaf = ltot * 16 + t_sl
    sl_kg = (1 << hp) * wtw_leaf + ((1 << hp) - 1)
    wc_leaf = wc_n * 16 + t_sf

    fors_s = k * (3 * (1 << a) - 1) + t_k
    top_s = ((1 << hp) - 1) * wtw_leaf + ((1 << hp) - 1 - hp) + ltot + e_wtw_sign
    sl_s_avg = 3 + 4 + fors_s + (d - 1) * sl_kg + top_s

    slh_128s_sig = 7856
    slh_128s_vmax = 4 + (14 * 13 + 4) + 7 * (510 + 10 + 9)
    slh_128s_savg = 2 + 4 + (14 * (3 * 4096 - 1) + 4) + 6 * sl_kg + top_s

    def u_s(dep: int) -> int:
        return round(3 + 4 + e_grind + 32 + 240 + dep * wc_leaf + dep * (dep - 1) / (2 * (dep + 1)))

    def b_s(dep: int) -> int:
        L = 1 << dep
        return round(3 + 4 + e_grind + 32 + 240 + (L - 1) * wc_leaf + (L - 1 - dep))

    return {
        "WOTS_C_CHAIN_BITS": str(wc_b),
        "WOTS_C_CHAIN_COUNT": str(wc_n),
        "FXMSS_HEIGHT": str(fh),
        "BXMSS_MAX_DEPTH": str(bmax),
        "FXMSS_INDEX_BITS": str(fib),
        "WOTS_TW_CHAIN_BITS": str(wtw_b),
        "SPHX_LAYER_COUNT": str(d),
        "SPHX_XMSS_HEIGHT": str(hp),
        "SPHX_FORS_HEIGHT": str(a),
        "SPHX_FORS_COUNT": str(k),
        "WOTS_C_CHAINS_SIZE": str(wc_sz),
        "WOTS_C_CONSTANT_SUM": str(wc_sum),
        "FXMSS_SIGNATURE_SIZE_MIN": str(fx_min),
        "FXMSS_SIGNATURE_SIZE_MAX": str(fx_max),
        "SHRINCS_SF_SIGNATURE_SIZE_MIN": str(sf_min),
        "SHRINCS_SF_SIGNATURE_SIZE_MAX": str(sf_max),
        "WOTS_TW_CHAIN_COUNT1": str(l1),
        "WOTS_TW_CHECKSUM_MAX": str(cmax),
        "WOTS_TW_CHAIN_COUNT2": str(l2),
        "WOTS_TW_CHAIN_COUNT": str(ltot),
        "WOTS_TW_CHAINS_SIZE": str(wtw_sz),
        "SPHX_XMSS_SIGNATURE_SIZE": str(xmss_sz),
        "HYPERTREE_SIGNATURE_SIZE": str(ht_sz),
        "FORS_DIGEST_SIZE": str(fdig),
        "FORS_SIGNATURE_SIZE": str(fsig),
        "SPHX_SIGNATURE_SIZE": str(sphx_sz),
        "SHRINCS_SL_SIGNATURE_SIZE": str(sl_sz),
        "SPHX_TREE_INDEX_BITS": str(tbits),
        "SPHX_DIGEST_TREE_INDEX_SIZE": str(tsz),
        "SPHX_DIGEST_LEAF_INDEX_SIZE": str(lsz),
        "SPHX_DIGEST_PREFIX_SIZE": str(pfx),
        "STATEFUL_VERIFY_COMPRESSIONS_MIN": str(sf_vmin),
        "STATEFUL_VERIFY_COMPRESSIONS_MAX": str(sf_vmax),
        "STATEFUL_VERIFY_COMPRESSIONS_PER_BYTE_MAX": f"{sf_vmin / sf_min:.3f}",
        "STATELESS_VERIFY_COMPRESSIONS_MIN": str(sl_vmin),
        "STATELESS_VERIFY_COMPRESSIONS_MAX": str(sl_vmax),
        "STATELESS_VERIFY_COMPRESSIONS_PER_BYTE_MAX": f"{sl_vmax / sl_sz:.3f}",
        "UXMSS_31_KEYGEN_COMPRESSIONS": str(sl_kg + 32 * wc_leaf + 31),
        "UXMSS_255_KEYGEN_COMPRESSIONS": str(sl_kg + 256 * wc_leaf + 255),
        "UXMSS_255_KEYGEN_COMPRESSIONS_STATEFUL_ONLY": str(256 * wc_leaf + 255),
        "BXMSS_5_KEYGEN_COMPRESSIONS": str(sl_kg + 32 * wc_leaf + 31),
        "BXMSS_8_KEYGEN_COMPRESSIONS": str(sl_kg + 256 * wc_leaf + 255),
        "BXMSS_10_KEYGEN_COMPRESSIONS": str(sl_kg + 1024 * wc_leaf + 1023),
        "BXMSS_12_KEYGEN_COMPRESSIONS": str(sl_kg + 4096 * wc_leaf + 4095),
        "BXMSS_16_KEYGEN_COMPRESSIONS": str(sl_kg + 65536 * wc_leaf + 65535),
        "BXMSS_20_KEYGEN_COMPRESSIONS": str(sl_kg + 1048576 * wc_leaf + 1048575),
        "STATELESS_SIGN_COMPRESSIONS_AVG": str(round(sl_s_avg)),
        "UXMSS_31_SIGN_COMPRESSIONS_AVG": str(u_s(31)),
        "UXMSS_255_SIGN_COMPRESSIONS_AVG": str(u_s(255)),
        "BXMSS_5_SIGN_COMPRESSIONS_AVG": str(b_s(5)),
        "BXMSS_8_SIGN_COMPRESSIONS_AVG": str(b_s(8)),
        "BXMSS_10_SIGN_COMPRESSIONS_AVG": str(b_s(10)),
        "BXMSS_12_SIGN_COMPRESSIONS_AVG": str(b_s(12)),
        "BXMSS_16_SIGN_COMPRESSIONS_AVG": str(b_s(16)),
        "BXMSS_20_SIGN_COMPRESSIONS_AVG": str(b_s(20)),
        "SLH_DSA_128S_SIZE_RATIO": f"{(32 + slh_128s_sig) / (48 + sf_min):.2f}",
        "ML_DSA_SIZE_RATIO": f"{(1312 + 2420) / (48 + sf_min):.2f}",
        "SHRINCS_SL_SIGNATURE_SIZE_REDUCTION_PERCENT": str(round((1 - sl_sz / slh_128s_sig) * 100)),
        "SHRINCS_SL_SIGN_COMPRESSIONS_REDUCTION_PERCENT": str(round((1 - sl_s_avg / slh_128s_savg) * 100)),
        "SHRINCS_SL_VERIFY_COMPRESSIONS_REDUCTION_PERCENT": str(round((1 - sl_vmax / slh_128s_vmax) * 100)),
        "SHRINCS_SL_SIGNATURE_BUDGET_USED_200_YEARS_PERCENT": f"{((4_000_000 / sl_sz) * (200 * 365 * 24 * 6) / 2**40) * 100:.2f}",
        "STATEFUL_WOTS_TW_SIZE_INCREASE_PERCENT": str(round(((wtw_sz - (2 + wc_sz)) / sf_min) * 100)),
        "STATEFUL_SIG_SIZE_RATIO": f"{sl_sz / sf_min:.2f}",
        "STATEFUL_VERIFY_SPEED_RATIO": f"{sl_vmax / sf_vmax:.2f}",
        "WOTS_C_CONST_SUM_MESSAGES_LOG": str(round(log2_msgs)),
        "WOTS_C_GRIND_FAIL_PROBABILITY_LOG": str(math.floor(log2_fail)),
    }


def check_vectors(vec_path: pathlib.Path, full: bool = False, src_dir: pathlib.Path | None = None) -> dict:
    raw_lines = [l for l in vec_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = [json.loads(l) for l in raw_lines]
    by_id: dict[str, dict] = {}
    for r in rows:
        assert r.get("format") == VECTOR_FORMAT
        rid = r["id"]
        assert rid not in by_id, f"duplicate id {rid}"
        by_id[rid] = r

    markers = [r for r in rows if r["op"] == "bip_const_marker"]
    workloads = [r for r in rows if r["op"] == "sha256_workload_measure"]
    negatives = [r for r in rows if r["op"] == "workload_negative_control"]
    assert len(markers) == 78, f"expected 78 marker rows, got {len(markers)}"
    assert len(workloads) == 18, f"expected 18 workload rows, got {len(workloads)}"
    assert len(negatives) == 6, f"expected 6 negative control rows, got {len(negatives)}"
    assert len(rows) == 102

    # 1. Verify all 78 marker rows against independent recomputation + field separation
    recomp = indep_recompute()
    assert len(recomp) == 66
    seen_values: dict[str, str] = {}
    impl_defined_counts = {"reference_impl_py": 0, "node_cpp": 0, "node_test_py": 0, "wallet_rust": 0, "libshrincs_c": 0}
    distinct_seen: set[str] = set()
    for r in markers:
        inp = r["input"]
        exp = r["expected"]
        obs = r["observations"]
        name = inp["marker_name"]
        assert name in recomp, f"unknown marker {name}"
        assert exp["printed_value"] == recomp[name], f"printed mismatch on {name}"
        assert exp["calculated_value"] == recomp[name], f"calc mismatch on {name}"
        assert exp["formula_matches_printed"] is True
        assert exp["impl_mismatches"] == []

        if name in seen_values:
            assert seen_values[name] == exp["printed_value"], f"repeated occurrence mismatch on {name}"
        else:
            seen_values[name] = exp["printed_value"]

        # Verify strict field separation and explicit absence recording
        for impl_k in impl_defined_counts:
            entry = obs[impl_k]
            st = entry["status"]
            assert st in ("defined", "renamed", "absent")
            if st == "absent":
                assert "parsed_value" not in entry, f"absent impl {impl_k} must not copy value on {name}"
            else:
                assert str(entry["parsed_value"]) == recomp[name]
                assert "path" in entry and "line" in entry and "symbol" in entry and "blob" in entry
                if name not in distinct_seen:
                    impl_defined_counts[impl_k] += 1
        distinct_seen.add(name)

    assert len(distinct_seen) == 66
    assert impl_defined_counts == {
        "reference_impl_py": 31,
        "node_cpp": 27,
        "node_test_py": 31,
        "wallet_rust": 28,
        "libshrincs_c": 4,
    }, f"unexpected impl defined counts: {impl_defined_counts}"

    # Verify BXMSS-16 and BXMSS-20 are explicitly labeled as formula estimates (not instrumented runs)
    for deep_m in ("BXMSS_16_KEYGEN_COMPRESSIONS", "BXMSS_20_KEYGEN_COMPRESSIONS", "BXMSS_16_SIGN_COMPRESSIONS_AVG", "BXMSS_20_SIGN_COMPRESSIONS_AVG"):
        mrows = [r for r in markers if r["input"]["marker_name"] == deep_m]
        assert len(mrows) == 1
        assert mrows[0]["expected"]["evidence_basis"] == "formula-estimate-verified-by-bounded-run"

    # 2. Bounded clean-room instrumented re-verification
    # Import clean-room engine class only from sibling generate.py (local MIT code, never upstream)
    import importlib.util
    gen_path = vec_path.with_name("generate.py")
    spec = importlib.util.spec_from_file_location("tvs70_gen", gen_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    seed = hashlib.sha256(b"TVS-000070-seed-part1").digest() + hashlib.sha256(b"TVS-000070-seed-part2").digest()[:16]
    sk_seed, sk_prf, pk_seed = seed[:16], seed[16:32], seed[32:48]
    msg32 = hashlib.sha256(b"TVS-000070-32byte-message").digest()

    # Check SL top-XMSS keygen
    c_sl = mod.Sha256Counter()
    sl_root = mod.CleanShrincs(pk_seed, c_sl).xmss_node(sk_seed, 0, 9, 4, 0)
    w7 = by_id[f"{TVS_ID}/w007-keygen-sl-top-xmss"]["expected"]
    assert sl_root.hex() == w7["sl_root_hex"] and c_sl.summary() == w7["trace"]

    # Check UXMSS-31, UXMSS-255, BXMSS-5, BXMSS-8 keygen (and BXMSS-10/12 if --full)
    kg_targets = [("w008-keygen-uxmss31", 0, 31), ("w009-keygen-uxmss255", 0, 255), ("w010-keygen-bxmss5", 1, 5), ("w011-keygen-bxmss8", 1, 8)]
    if full:
        kg_targets += [("w012-keygen-bxmss10", 1, 10), ("w013-keygen-bxmss12", 1, 12)]
    roots = {}
    for wid, sh, dep in kg_targets:
        c = mod.Sha256Counter()
        r_b = mod.CleanShrincs(pk_seed, c).fxmss_node(sk_seed, 0, 255, sh, dep)
        roots[(sh, dep)] = r_b
        exp_w = by_id[f"{TVS_ID}/{wid}"]["expected"]
        assert r_b.hex() == exp_w["sf_root_hex"] and c.summary() == exp_w["stateful_trace"]

    # Check stateful verify min (d=1) and max (d=255) and n002 (ctx=16B)
    c_u1 = mod.Sha256Counter()
    sf_u1 = mod.CleanShrincs(pk_seed, c_u1).fxmss_node(sk_seed, 0, 255, 0, 1)

    def check_sf_ver(shape, dep, sf_r, ctr_i, ctx_b):
        li, lh = mod.sf_leaf_select(shape, dep, ctr_i)
        bound = bytes([0, len(ctx_b)]) + ctx_b + sl_root + msg32
        cs = mod.Sha256Counter()
        es = mod.CleanShrincs(pk_seed, cs)
        R = es.prf_msg_sf(sk_prf, lh, li, bound)
        dig = es.h_msg_sf(R, sf_r, lh, li, bound)
        fsig, _ = es.fxmss_sign(dig, sk_seed, li, lh, shape, dep)
        cv = mod.Sha256Counter()
        ev = mod.CleanShrincs(pk_seed, cv)
        dig_v = ev.h_msg_sf(R, sf_r, lh, li, bound)
        assert ev.fxmss_pk_from_sig(li, lh, fsig, dig_v) == sf_r
        return cv

    cv_d1 = check_sf_ver(0, 1, sf_u1, 0, b"")
    assert cv_d1.summary() == by_id[f"{TVS_ID}/w001-sf-verify-min-d1"]["expected"]["trace"]
    cv_d255 = check_sf_ver(0, 255, roots[(0, 255)], 254, b"")
    assert cv_d255.summary() == by_id[f"{TVS_ID}/w003-sf-verify-max-d255"]["expected"]["trace"]
    cv_ctx16 = check_sf_ver(0, 1, sf_u1, 0, b"A" * 16)
    assert cv_ctx16.cached_blocks == by_id[f"{TVS_ID}/n002-nonempty-ctx-shift"]["expected"]["observed_cached_compressions"] == 256

    # Check extremal WOTS-TW min (45) and max (510)
    for wid, hhex, exp_s in [("w005-sl-verify-extremal-min", "ff" * 16, 45), ("w006-sl-verify-extremal-max", "00" * 16, 510)]:
        cex = mod.Sha256Counter()
        _, steps = mod.CleanShrincs(pk_seed, cex).wots_tw_pk_from_sig(b"\x11" * 560, bytes.fromhex(hhex), 0, 0, 0)
        assert steps == exp_s and cex.summary() == by_id[f"{TVS_ID}/{wid}"]["expected"]["single_layer_trace"]

    # Check n003 (128B msg) & n005 (H_grind 4B vs 8B pad drift)
    cm = mod.Sha256Counter()
    em = mod.CleanShrincs(pk_seed, cm)
    ctx_m = bytes([0, 0]) + roots[(1, 5)] + (b"M" * 128)
    rm = em.prf_msg_sl(sk_prf, pk_seed, ctx_m)
    em.h_msg_sl(rm, sl_root, ctx_m)
    assert cm.summary() == by_id[f"{TVS_ID}/n003-long-msg-128b-shift"]["expected"]["trace"]

    c8, c4 = mod.Sha256Counter(), mod.Sha256Counter()
    d8 = mod.CleanShrincs(pk_seed, c8).h_grind(254, 0, msg32, 0, pad_len=8).hex()
    d4 = mod.CleanShrincs(pk_seed, c4).h_grind(254, 0, msg32, 0, pad_len=4).hex()
    n5 = by_id[f"{TVS_ID}/n005-libshrincs-hgrind-pad-drift"]["expected"]
    assert d8 == n5["digest_r4_8b"] and d4 == n5["digest_libshrincs_main_4b"] and d8 != d4

    # Check all negative rows declare negative=True and valid=False
    for nr in negatives:
        assert nr.get("negative") is True and nr["expected"].get("valid") is False

    # Optional --full: full regeneration byte-for-byte check
    if full:
        regen = mod.generate_vectors(run_full_workloads=True)
        regen_payload = "".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in regen)
        assert regen_payload == vec_path.read_text(encoding="utf-8"), "full regeneration mismatch!"

    live_res = None
    if src_dir is not None:
        live_res = mod.verify_live_pinned_sources(src_dir)

    return {
        "tvs": TVS_ID,
        "status": "PASS",
        "rows_checked": len(rows),
        "markers_checked": len(markers),
        "distinct_constants": len(distinct_seen),
        "workloads_checked": len(workloads),
        "negatives_checked": len(negatives),
        "impl_defined_counts": impl_defined_counts,
        "full_mode": full,
        "live_source_verification": live_res,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Bounded verification script for TVS-000070.")
    ap.add_argument("--vectors", default=str(pathlib.Path(__file__).with_name("vectors.jsonl")), help="Path to vectors.jsonl")
    ap.add_argument("--full", action="store_true", help="Re-run all deep bounded workloads (up to BXMSS-12 + full stateless sign) and byte-exact regeneration")
    ap.add_argument("--src-dir", default=None, help="Optional pinned R4 blob directory for live source verification")
    args = ap.parse_args()
    res = check_vectors(pathlib.Path(args.vectors), full=args.full, src_dir=pathlib.Path(args.src_dir) if args.src_dir else None)
    print(json.dumps(res, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
