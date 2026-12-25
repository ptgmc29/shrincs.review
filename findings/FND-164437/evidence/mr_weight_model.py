#!/usr/bin/env python3
"""Evidence for FND-164437: Mr::weight_to_satisfy_with_keys sizes the selected leaf by
the k largest signatures of ALL keys, regardless of the caller's can_sign closure, so
mixed leaves are priced above the signer's actual spend.

Model of the pinned Rust (PIN-R4-net-miniscript, shrincsnet/rust-miniscript-dev commit
5365f5e14b8cd98ed564e226441faf93ed03565c). Own Python model - protocol F2, no corpus
code executed, stdlib only. Constants read from the pinned source (blob-verified):
  SECP256K1_SIGNATURE_SIZE = 64  (src/descriptor/mr.rs L117)
  P521_SIGNATURE_SIZE      = 132 (src/descriptor/mr.rs L123)
  MrKey::max_sig_size(S)   (mr.rs L432-442):
      Shrincs         -> S + 1
      Hybrid          -> 132 + S + 1
      HybridSecp256k1 -> 64 + 132 + S + 1
      P521            -> 132 + 1
      P521Secp256k1   -> 64 + 132 + 1
  MrLeaf::max_satisfaction_size(S) (mr.rs L584-597): varint-prefixed item sizes of ALL
      keys, sorted descending; sum of the k largest; plus one 1-byte empty item per key
      not selected. can_sign is never consulted.
  MrLeaf::satisfy (mr.rs L624-656): the signer provides signatures for the keys it
      holds; satisfy keeps the k SMALLEST provided items; every key that does not sign
      takes a one-byte empty item. One witness item per leaf key.
  Mr::weight_to_satisfy_with_keys (mr.rs L1011-1027): filter = leaves where the count
      of can_sign-true keys is >= k; sizing = leaf_witness_size (L1029-1040) = witness
      element-count term + max_satisfaction_size + script term + control-block term;
      min over qualifying leaves.
Witness bytes cost 1 weight unit each (witness discount), so byte sums are WU sums.

Run: python3 mr_weight_model.py   (all checks are assertions; a pass prints the report)
"""
import random

SECP_SIG = 64
P521_SIG = 132


def varint_len(n):
    # Bitcoin CompactSize encoding length.
    if n < 0xFD:
        return 1
    if n <= 0xFFFF:
        return 3
    if n <= 0xFFFFFFFF:
        return 5
    return 9


def max_sig_size(kind, S):
    if kind == "shrincs":
        return S + 1
    if kind == "hybrid":
        return P521_SIG + S + 1
    if kind == "hybrid_secp":
        return SECP_SIG + P521_SIG + S + 1
    if kind == "p521":
        return P521_SIG + 1
    if kind == "p521_secp":
        return SECP_SIG + P521_SIG + 1
    raise ValueError(kind)


def item_size(kind, S):
    """Serialized witness item for a signature by this key: varint prefix + payload."""
    return varint_len(max_sig_size(kind, S)) + max_sig_size(kind, S)


def computed_witness(keys, k, S):
    """MrLeaf::max_satisfaction_size over ALL keys (mr.rs L584-597)."""
    sizes = sorted((item_size(kd, S) for kd in keys), reverse=True)
    assert len(sizes) >= k
    return sum(sizes[:k]) + (len(sizes) - k) * 1


def actual_witness(keys, held, k, S):
    """MrLeaf::satisfy semantics (mr.rs L624-656) for a signer holding exactly `held`."""
    provided = sorted(item_size(kd, S) for kd in held)
    assert len(provided) >= k, "leaf not satisfiable by the signer"
    return sum(provided[:k]) + (len(keys) - k) * 1


def leaf_witness_total(keys, k, S, script_len, cb_len, held):
    """Mr::leaf_witness_size (mr.rs L1029-1040) for one leaf, computed vs actual."""
    elems_term = varint_len(len(keys) + 2) - varint_len(0)
    script_term = varint_len(script_len) + script_len
    cb_term = varint_len(cb_len) + cb_len
    computed = elems_term + computed_witness(keys, k, S) + script_term + cb_term
    actual = elems_term + actual_witness(keys, held, k, S) + script_term + cb_term
    return computed, actual


report = []

# ---------------------------------------------------------------------------
# (1) The question's scenario: a 1-of-2 PQC leaf mixing a large HybridSecp256k1 key
# (can_sign=false, max_sig_size = S+197) with a Shrincs key (can_sign=true,
# max_sig_size = S+1), k=1. Filter passes (1 >= 1). Sizing charges the S+197 item +
# one empty; the signer's actual spend produces the S+1 item + one empty.
# ---------------------------------------------------------------------------
report.append("(1) question scenario: 1-of-2 PQC leaf, hybrid_secp un-signable, shrincs signable, k=1")
for S in (50, 110, 548, 5777):
    keys = ["hybrid_secp", "shrincs"]
    held = ["shrincs"]
    k = 1
    comp = computed_witness(keys, k, S)
    act = actual_witness(keys, held, k, S)
    over = comp - act
    pc, pa = varint_len(max_sig_size("hybrid_secp", S)), varint_len(max_sig_size("shrincs", S))
    # The payload term of the overestimate is exactly 196 = (S+197) - (S+1), for every S;
    # the prefix difference adds 0 or 2 (monotone varint, never negative here).
    assert over == 196 + (pc - pa), (S, over, pc, pa)
    report.append(f"    S={S}: computed={comp} actual={act} overestimate={over} WU "
                  f"(item prefixes {pc}/{pa}; payload term 196 independent of S)")

# ---------------------------------------------------------------------------
# (2) Reproduction of the crate's own test secp256k1_hybrid_descriptor_and_weights
# (mr.rs L1628-1690): ECC leaf multi_mr(1, p521(4), p521(5,SECP_3)), k=1; the test
# calls weight_to_satisfy_with_keys with can_sign = the single p521(4) key and asserts
#   multi == (1 + 197) + 1 + (1 + multi_script) + (1 + 65),  multi_script = 171.
# ---------------------------------------------------------------------------
multi_script = 1 + 66 + 1 + 2 + 98 + 1 + 1 + 1  # the test's own expression
assert multi_script == 171
keys_B = ["p521_secp", "p521"]   # the two leaf keys (p521_secp is the larger item)
held_B = ["p521"]                # can_sign admits only the 133-byte p521 key
comp_B, act_B = leaf_witness_total(keys_B, 1, 548, multi_script, 65, held=held_B)
test_assertion = (1 + 197) + 1 + (1 + multi_script) + (1 + 65)
assert comp_B == test_assertion == 437, (comp_B, test_assertion)
assert act_B == 373 and comp_B - act_B == 64  # = SECP256K1_SIGNATURE_SIZE
report.append("(2) repo-test reproduction: computed 437 == the merged test's asserted value "
              "(1 + 197) + 1 + (1 + 171) + (1 + 65)")
report.append(f"    the admitted signer's actual spend: {act_B} -> overestimate {comp_B - act_B} WU "
              "= SECP256K1_SIGNATURE_SIZE (the charged 197-byte item is the key can_sign excludes)")

# ---------------------------------------------------------------------------
# (3) Selection inversion: leaf X = 1-of-2 [hybrid_secp (can_sign=false), p521
# (can_sign=true)]; leaf Z = pk_mr(p521_secp) (can_sign=true); both k=1, S=548.
# Computed ranks Z (198) below X (749) so a min-based wallet picks Z; X's actual spend
# (135) is cheaper than Z's (198) - the estimate hides the cheaper leaf.
# ---------------------------------------------------------------------------
S_C = 548
keys_X = ["hybrid_secp", "p521"]
held_X = ["p521"]
comp_X = computed_witness(keys_X, 1, S_C)
comp_Z = computed_witness(["p521_secp"], 1, S_C)
act_X = actual_witness(keys_X, held_X, 1, S_C)
act_Z = actual_witness(["p521_secp"], ["p521_secp"], 1, S_C)
assert comp_Z < comp_X and act_X < act_Z
report.append("(3) selection inversion at S=548: computed X=749 vs Z=198 -> a min-based wallet picks Z")
report.append(f"    actual X={act_X} vs Z={act_Z} -> X is {act_Z - act_X} WU cheaper per witness item "
              "(script/control-block differences not modeled)")

# ---------------------------------------------------------------------------
# (4) General inequality: computed (k largest over all keys) >= actual (k smallest over
# any held subset of size >= k), for every leaf/threshold/subset. Exhaustive over small
# n with random sizes; the monotone varint prefix cannot reverse the inequality.
# ---------------------------------------------------------------------------
rng = random.Random(20261221)
cases = 0
violations = 0
for n in range(2, 9):
    for k in range(1, n):
        for _ in range(300):
            sizes = [rng.randint(1, 4000) for _ in range(n)]
            b_idx = rng.sample(range(n), rng.randint(k, n))
            cases += 1
            comp = sum(sorted(sizes, reverse=True)[:k]) + (n - k)
            act = sum(sorted(sizes[i] for i in b_idx)[:k]) + (n - k)
            if comp < act:
                violations += 1
assert violations == 0
report.append(f"(4) general inequality computed >= actual: {violations} violations in {cases} cases "
              "(n=2..8, all k, 300 random size-vectors per (n,k); fee-safe direction holds)")

print("FND-164437 evidence: mr_weight_model.py - all assertions passed")
for line in report:
    print(line)
