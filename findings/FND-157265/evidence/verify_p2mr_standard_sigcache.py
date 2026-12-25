#!/usr/bin/env python3
"""Clean-room verification of standard P2MR mempool check bounds and ConnectBlock sigcache reuse.

Models exact Bitcoin transaction serialization, weight, P2MR validation-weight budget,
IsStandardTx / IsWitnessStandard policy predicates, and the two-level ValidationCache
(m_script_execution_cache + m_signature_cache with store/erase semantics) at
shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a.
"""

from __future__ import annotations

WITNESS_SCALE_FACTOR = 4
MAX_STANDARD_TX_WEIGHT = 400_000
MIN_STANDARD_TX_NONWITNESS_SIZE = 65
MAX_BLOCK_WEIGHT = 4_000_000
MAX_STANDARD_P2MR_ECC_STACK_ITEM_SIZE = 197
MAX_SCRIPT_ELEMENT_SIZE = 520
MAX_P2MR_PQC_SCRIPT_ELEMENT_SIZE = 6000
MAX_STACK_SIZE = 1000
VALIDATION_WEIGHT_OFFSET = 50
VALIDATION_WEIGHT_PER_SIGOP_PASSED = 50
P2MR_CONTROL_DEPTH1_SIZE = 33  # 1-byte leaf_version|1 + 32-byte sibling hash

# Reference timings from doc/p2mr-pqc.md L309-313 (ms per verification, 1 core)
MS_SECP256K1 = 0.03
MS_P521 = 0.90
MS_SHRINCS_STATELESS = 0.60
MS_HYBRID_0X07_STATELESS = MS_SECP256K1 + MS_P521 + MS_SHRINCS_STATELESS  # 1.53 ms

# Flags (symbolic bitmasks)
FLAG_P2MR = 1 << 0
FLAG_P2MR_ECC_DISABLED = 1 << 1
FLAG_STANDARD_EXTRA = 1 << 2


def compact_size_len(n: int) -> int:
    if n < 0xFD:
        return 1
    if n <= 0xFFFF:
        return 3
    if n <= 0xFFFFFFFF:
        return 5
    return 9


def witness_stack_serialized_size(items: list[int]) -> int:
    """Exact ::GetSerializeSize(witness.stack) for item byte lengths."""
    total = compact_size_len(len(items))
    for item_len in items:
        total += compact_size_len(item_len) + item_len
    return total


def max_standard_tx_checks(
    leaf_version: int,
    sig_len: int,
    pk_len: int,
    output_spk_len: int,
) -> dict[str, int | bool]:
    """Compute exact maximum repeated OP_2DUP OP_CHECKSIGVERIFY checks in a standard tx."""
    # Non-witness tx: version(4) + vin_cnt(1) + txin(32+4+1+4=41) + vout_cnt(1)
    #                 + txout(8 + cs(spk) + spk) + locktime(4)
    base_size = 4 + 1 + 41 + 1 + 8 + compact_size_len(output_spk_len) + output_spk_len + 4
    assert base_size >= MIN_STANDARD_TX_NONWITNESS_SIZE, f"base_size {base_size} < 65"

    # Segwit weight = base_size * 4 + 2 (marker+flag) + witness_size
    max_witness_size = MAX_STANDARD_TX_WEIGHT - (base_size * WITNESS_SCALE_FACTOR + 2)

    # Check witness-stack item policy limits (src/policy/policy.cpp:290-308)
    if leaf_version == 0xC4:
        assert sig_len <= MAX_STANDARD_P2MR_ECC_STACK_ITEM_SIZE
        assert pk_len <= MAX_STANDARD_P2MR_ECC_STACK_ITEM_SIZE
        assert sig_len <= MAX_SCRIPT_ELEMENT_SIZE and pk_len <= MAX_SCRIPT_ELEMENT_SIZE
    elif leaf_version == 0xC2:
        assert sig_len <= MAX_P2MR_PQC_SCRIPT_ELEMENT_SIZE
        assert pk_len <= MAX_P2MR_PQC_SCRIPT_ELEMENT_SIZE
    else:
        raise ValueError(f"Unsupported leaf_version {leaf_version:#x}")

    # Witness stack: [sig, pk, script, control_block(33B)]
    # Overhead excluding script length + script CompactSize:
    # count(1) + (cs(sig)+sig) + (cs(pk)+pk) + (cs(33)+33)
    fixed_overhead = (
        compact_size_len(4)
        + compact_size_len(sig_len) + sig_len
        + compact_size_len(pk_len) + pk_len
        + compact_size_len(P2MR_CONTROL_DEPTH1_SIZE) + P2MR_CONTROL_DEPTH1_SIZE
    )

    # Script length chosen so witness_stack_serialized_size == max_witness_size exactly.
    # For max_witness_size ~ 399KB, script_len > 65535 => compact_size_len(script_len) == 5.
    script_len = max_witness_size - fixed_overhead - 5
    assert compact_size_len(script_len) == 5
    actual_witness_size = witness_stack_serialized_size(
        [sig_len, pk_len, script_len, P2MR_CONTROL_DEPTH1_SIZE]
    )
    assert actual_witness_size == max_witness_size

    tx_weight = base_size * WITNESS_SCALE_FACTOR + 2 + actual_witness_size
    assert tx_weight == MAX_STANDARD_TX_WEIGHT

    # Validation weight budget (src/script/interpreter.cpp:2281, 2289)
    budget = actual_witness_size + VALIDATION_WEIGHT_OFFSET
    max_checks = budget // VALIDATION_WEIGHT_PER_SIGOP_PASSED
    rem_budget = budget - max_checks * VALIDATION_WEIGHT_PER_SIGOP_PASSED
    assert 0 <= rem_budget < VALIDATION_WEIGHT_PER_SIGOP_PASSED

    # Script layout: (max_checks - 1) * (OP_2DUP OP_CHECKSIGVERIFY) + OP_CHECKSIG + pad * OP_NOP
    core_script_len = 2 * (max_checks - 1) + 1
    assert core_script_len <= script_len
    nop_pad = script_len - core_script_len

    # Stack depth during execution: starts [sig, pk] (2), OP_2DUP -> 4, OP_CHECKSIGVERIFY -> 2,
    # final OP_CHECKSIG -> 1 ([0x01], CLEANSTACK satisfied).
    max_stack_depth = 4
    assert max_stack_depth <= MAX_STACK_SIZE

    return {
        "base_size": base_size,
        "witness_size": actual_witness_size,
        "tx_weight": tx_weight,
        "script_len": script_len,
        "core_script_len": core_script_len,
        "nop_pad": nop_pad,
        "max_checks": max_checks,
        "rem_budget": rem_budget,
        "standard": True,
    }


class ValidationCacheSim:
    """Exact model of src/validation.cpp:2087-2141 and src/script/sigcache.cpp:74-130."""

    def __init__(self) -> None:
        self.script_cache: set[tuple[str, int]] = set()
        self.sig_cache: set[tuple[str, str]] = set()

    def sig_get(self, entry: tuple[str, str], erase: bool) -> bool:
        if entry in self.sig_cache:
            if erase:
                self.sig_cache.remove(entry)
            return True
        return False

    def sig_set(self, entry: tuple[str, str]) -> None:
        self.sig_cache.add(entry)

    def check_input_scripts(
        self,
        wtxid: str,
        flags: int,
        cache_sig_store: bool,
        cache_full_script_store: bool,
        checks: int,
        schemes: tuple[str, ...],
    ) -> dict[str, int | bool]:
        """Simulate CheckInputScripts for a 1-input repeated-check P2MR transaction."""
        script_key = (wtxid, flags)
        if script_key in self.script_cache:
            if not cache_full_script_store:
                self.script_cache.remove(script_key)
            return {"script_cache_hit": True, "sig_hits": 0, "crypto_verifications": 0}

        sig_hits = 0
        crypto_verifications = 0
        erase = not cache_sig_store  # sigcache.cpp:105, 114, 123: Get(entry, !store)
        for _ in range(checks):
            # CheckP2MRSignature runs each scheme in sequence; each hits/updates SignatureCache.
            all_hit = True
            for tag in schemes:
                entry = (tag, f"{wtxid}:sig0")
                if self.sig_get(entry, erase=erase):
                    continue
                all_hit = False
                # Full cryptographic verification runs here.
                if cache_sig_store:
                    self.sig_set(entry)
            if all_hit:
                sig_hits += 1
            else:
                crypto_verifications += 1

        if cache_full_script_store:
            self.script_cache.add(script_key)
        return {
            "script_cache_hit": False,
            "sig_hits": sig_hits,
            "crypto_verifications": crypto_verifications,
        }


def main() -> None:
    cases = [
        # (label, leaf_version, sig_len, pk_len, out_spk_len, ms_per_check, schemes)
        ("0xc4 P-521 (65B OP_RETURN base)", 0xC4, 132, 66, 5, MS_P521, ("P",)),
        ("0xc4 P-521 (94B P2MR out base)", 0xC4, 132, 66, 34, MS_P521, ("P",)),
        ("0xc2 0x07 hybrid stateless (65B OP_RETURN base)", 0xC2, 64 + 132 + 2792 + 1, 1 + 32 + 66 + 32, 5, MS_HYBRID_0X07_STATELESS, ("S", "P", "Q")),
        ("0xc2 0x07 hybrid stateless (94B P2MR out base)", 0xC2, 64 + 132 + 2792 + 1, 1 + 32 + 66 + 32, 34, MS_HYBRID_0X07_STATELESS, ("S", "P", "Q")),
    ]

    print("=== STANDARD P2MR TRANSACTION CHECK CAPS (MAX_STANDARD_TX_WEIGHT = 400,000) ===")
    results = {}
    for label, lv, slen, pklen, olen, ms, schemes in cases:
        r = max_standard_tx_checks(lv, slen, pklen, olen)
        results[label] = (r, ms, schemes)
        k = r["max_checks"]
        print(
            f"{label}: base={r['base_size']}B, wit={r['witness_size']}B, "
            f"weight={r['tx_weight']}WU, max_checks={k} (rem={r['rem_budget']}), "
            f"uncached_1tx={k * ms / 1000:.2f}s, uncached_10tx_block={10 * k * ms / 1000:.2f}s"
        )

    # Verify exact tight bounds
    assert results["0xc4 P-521 (65B OP_RETURN base)"][0]["max_checks"] == 7995
    assert results["0xc4 P-521 (94B P2MR out base)"][0]["max_checks"] == 7993
    assert results["0xc2 0x07 hybrid stateless (65B OP_RETURN base)"][0]["max_checks"] == 7995
    assert results["0xc2 0x07 hybrid stateless (94B P2MR out base)"][0]["max_checks"] == 7993

    # Verify 10 standard 400,000-WU txs fit in a 4,000,000-WU block (with coinbase headroom for 9 txs + 1 slightly smaller)
    # With 10 txs: 10 * 400,000 = 4,000,000 WU; reserving 600 WU for block header (320 WU) + coinbase (~280 WU)
    # reduces tx #10 by 600 WU (12 checks): 9 * 7995 + (7995 - 12) = 79,938 checks!
    block_10tx_checks_minbase = 9 * 7995 + (7995 - 12)
    block_10tx_checks_p2mr = 9 * 7993 + (7993 - 12)
    print(f"\n10-standard-tx block (600 WU header+coinbase): {block_10tx_checks_minbase} checks (65B base) / {block_10tx_checks_p2mr} checks (94B P2MR base)")

    print("\n=== TWO-LEVEL CACHE SIMULATION (0xc2 0x07 HYBRID, k = 7,995) ===")
    k = 7995
    schemes = ("S", "P", "Q")
    flags_pre = FLAG_P2MR
    flags_policy_pre = FLAG_P2MR | FLAG_STANDARD_EXTRA
    flags_post_tripwire = FLAG_P2MR | FLAG_P2MR_ECC_DISABLED

    # Scenario A: Steady-state ConnectBlock with matching flags and intact m_script_execution_cache
    sim_a = ValidationCacheSim()
    r1 = sim_a.check_input_scripts("tx1", flags_policy_pre, cache_sig_store=True, cache_full_script_store=False, checks=k, schemes=schemes)
    r2 = sim_a.check_input_scripts("tx1", flags_pre, cache_sig_store=True, cache_full_script_store=True, checks=k, schemes=schemes)
    r3 = sim_a.check_input_scripts("tx1", flags_pre, cache_sig_store=False, cache_full_script_store=False, checks=k, schemes=schemes)
    print(f"Scenario A (steady-state): Policy={r1}, Consensus={r2}, ConnectBlock={r3}")
    assert r1["crypto_verifications"] == 1 and r1["sig_hits"] == k - 1
    assert r2["crypto_verifications"] == 0 and r2["sig_hits"] == k
    assert r3["script_cache_hit"] is True and r3["crypto_verifications"] == 0

    # Scenario B: Post-Tripwire ConnectBlock (block B+1) on pre-Tripwire mempool-accepted 0xc2 tx
    # MaySpendP2MREccLeaf retains 0xc2 in mempool; flags gains SCRIPT_VERIFY_P2MR_ECC_DISABLED.
    sim_b = ValidationCacheSim()
    b1 = sim_b.check_input_scripts("tx1", flags_policy_pre, cache_sig_store=True, cache_full_script_store=False, checks=k, schemes=schemes)
    b2 = sim_b.check_input_scripts("tx1", flags_pre, cache_sig_store=True, cache_full_script_store=True, checks=k, schemes=schemes)
    # SignatureCache STILL holds all 3 entries ('S', 'P', 'Q') prior to ConnectBlock
    assert len(sim_b.sig_cache) == 3
    b3 = sim_b.check_input_scripts("tx1", flags_post_tripwire, cache_sig_store=False, cache_full_script_store=False, checks=k, schemes=schemes)
    print(f"Scenario B (post-Tripwire B+1): Policy={b1}, Consensus={b2}, ConnectBlock={b3}")
    assert b3["script_cache_hit"] is False
    assert b3["sig_hits"] == 1, "Only check #1 hits SignatureCache before erase=true removes ('S','P','Q')"
    assert b3["crypto_verifications"] == k - 1, f"Expected {k-1} uncached verifications, got {b3['crypto_verifications']}"
    assert len(sim_b.sig_cache) == 0, "SignatureCache entries erased on check #1 and never re-inserted with store=false"

    # Scenario C: Script-execution-cache eviction (non-Tripwire) while SignatureCache retains entries
    sim_c = ValidationCacheSim()
    sim_c.check_input_scripts("tx1", flags_policy_pre, cache_sig_store=True, cache_full_script_store=False, checks=k, schemes=schemes)
    sim_c.check_input_scripts("tx1", flags_pre, cache_sig_store=True, cache_full_script_store=True, checks=k, schemes=schemes)
    sim_c.script_cache.clear()  # e.g. CuckooCache eviction or flag change
    c3 = sim_c.check_input_scripts("tx1", flags_pre, cache_sig_store=False, cache_full_script_store=False, checks=k, schemes=schemes)
    print(f"Scenario C (script-cache evicted, sigcache intact): ConnectBlock={c3}")
    assert c3["script_cache_hit"] is False and c3["sig_hits"] == 1 and c3["crypto_verifications"] == k - 1

    amp = (k - 1) / 1
    cpu_1tx_s = (k - 1) * MS_HYBRID_0X07_STATELESS / 1000.0
    cpu_10tx_s = (block_10tx_checks_minbase - 10) * MS_HYBRID_0X07_STATELESS / 1000.0
    cpu_1tx_p521_s = (k - 1) * MS_P521 / 1000.0
    print(
        f"\nAmplification (MemPoolAccept -> ConnectBlock on script-cache miss): "
        f"{amp:.0f}x (1 check -> {k-1} uncached checks)"
    )
    print(f"1 standard 0xc2 0x07 tx: {cpu_1tx_s:.2f} s; 10-tx block (79,928 uncached): {cpu_10tx_s:.2f} s")
    print(f"1 standard 0xc4 P-521 tx: {cpu_1tx_p521_s:.2f} s")
    print("\nALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
