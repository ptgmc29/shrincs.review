#!/usr/bin/env python3
"""Verify exact GEN-time eager work across the 18 stateless WOTS+TW reductions
in PIN-R4-libshrincs-full (commit 8d3798fe60f03e12ad71669e55e1e993d7737029).
"""
import math

slh_xmss_height = 9
slh_chain_count = 35
slh_chain_base = 16
slh_fors_count = 10
slh_fors_height = 13
ud_fpos = 15

# Virtual hypertree WOTS+TW instance counts (proof/schemes.v:664)
layers = [2**45, 2**36, 2**27, 2**18, 2**9]
slh_wots_count = sum(layers)
assert slh_wots_count == 2**45 + 2**36 + 2**27 + 2**18 + 2**9

# FORS instance & secret counts (proof/schemes.v:668)
fors_instances = 2**45
slh_fors_secret_count = fors_instances * slh_fors_count * (2**slh_fors_height)

# UD schedule sizes (slh/ud/games.v:29-38, slh/ud/final.v:70,175)
ud_chains = slh_wots_count * slh_chain_count
ud_fcap = ud_chains * ud_fpos
slh_secret_schedule = ud_chains + slh_fors_secret_count

# 15 shrincs_R_sl_ud legs (s = 0..14)
ud_legs_queries = 15 * ud_chains
ud_legs_extra_samples = sum(s * ud_chains for s in range(15))
assert sum(range(15)) == 105

# 3 final-world reductions (shrincs_R_sl_ud_final, shrincs_R_sl_chain_pre, shrincs_R_sl_chain_tcr)
# R_slh_final and R_slh_pre execute batch_gen of exact size ud_fcap;
# R_slh_ptcr executes puniv with <= ud_fcap TQUERY targets (pfresh.v:579).
final_3_queries_cap = 3 * ud_fcap
combined_18_queries_cap = ud_legs_queries + final_3_queries_cap
assert combined_18_queries_cap == 60 * ud_chains

# Lower bound on Th calls from FORS alone inside one unmemoized ud_root call
# (slh/ud/model.v:96-107, slh/model/fors.v:57-59):
# Each shrincs_slh_fors_public computes 10 trees * (2^13 leaves + 2^13-1 inner nodes) + 1 root hash.
fors_th_per_inst = slh_fors_count * (2**slh_fors_height + (2**slh_fors_height - 1)) + 1
fors_th_per_ud_root = fors_instances * fors_th_per_inst

# Number of syntactic ud_root calls in GEN across the 18 reductions:
# 15 x slh_ud_red_gen (1 each) + 3 x ud_fk (2 each: final.v:206-207) = 21
ud_root_calls = 15 * 1 + 3 * 2
assert ud_root_calls == 21
fors_th_total_21 = ud_root_calls * fors_th_per_ud_root

print("=== Stateless WOTS+TW GEN-time eager work (q_s = 0) ===")
print(f"slh_wots_count:          {slh_wots_count:,} (2^{math.log2(slh_wots_count):.4f})")
print(f"slh_fors_secret_count:   {slh_fors_secret_count:,} (2^{math.log2(slh_fors_secret_count):.4f})")
print(f"ud_chains (per leg):     {ud_chains:,} (2^{math.log2(ud_chains):.4f})")
print(f"slh_secret_schedule:     {slh_secret_schedule:,} (2^{math.log2(slh_secret_schedule):.4f})")
print(f"15 legs UQUERY total:    {ud_legs_queries:,} (2^{math.log2(ud_legs_queries):.4f})")
print(f"s=14 extra key samples:  {14 * ud_chains:,} (2^{math.log2(14 * ud_chains):.4f})")
print(f"15 legs extra samples:   {ud_legs_extra_samples:,} (105 * ud_chains, 2^{math.log2(ud_legs_extra_samples):.4f})")
print(f"ud_fcap (per final red): {ud_fcap:,} (2^{math.log2(ud_fcap):.4f})")
print(f"3 final reds cap:        {final_3_queries_cap:,} (2^{math.log2(final_3_queries_cap):.4f})")
print(f"18 reds combined cap:    {combined_18_queries_cap:,} (60 * ud_chains, 2^{math.log2(combined_18_queries_cap):.4f})")
print(f"FORS Th per instance:    {fors_th_per_inst:,}")
print(f"1x ud_root (FORS only):  {fors_th_per_ud_root:,} (2^{math.log2(fors_th_per_ud_root):.4f})")
print(f"2x ud_root in ud_fk:     {2 * fors_th_per_ud_root:,} (2^{math.log2(2 * fors_th_per_ud_root):.4f})")
print(f"21x ud_root (FORS only): {fors_th_total_21:,} (2^{math.log2(fors_th_total_21):.4f})")
