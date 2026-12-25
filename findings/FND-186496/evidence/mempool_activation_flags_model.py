#!/usr/bin/env python3
"""Model of the Hashstone mempool/consensus script-flag selection around the activation height.

Written from a source reading of bitcoin-hashstone/bitcoin at b469e9c9409301429f46a1fbeda005df702e7ca0
(PR 7, hashstone-rest), with its diff base 99618baa373ec6071356d464ae70a91950b965db as a reference
point. It does not run or import any upstream code; it re-implements only the flag selection and the
witness-program dispatch outcome that the cited lines determine:

  src/validation.cpp:1128  require_standard ? STANDARD_SCRIPT_VERIFY_FLAGS : m_all_consensus_script_flags
  src/validation.cpp:1136  (pin only) drop P2MR|TAPSCRIPT_C2 unless DeploymentActiveAfter(tip)
  src/validation.cpp:1175  ConsensusScriptChecks uses GetBlockScriptFlags(tip)
  src/validation.cpp:2316-2327 m_all_consensus_script_flags = P2SH|WITNESS|TAPROOT|... |P2MR|TAPSCRIPT_C2 (no DISCOURAGE_*)
  src/validation.cpp:2370-2371 GetBlockScriptFlags(block at h) adds P2MR|TAPSCRIPT_C2 iff h >= H
  src/script/interpreter.cpp:2222,2254-2259 v2/32-byte program: P2MR rules only with SCRIPT_VERIFY_P2MR;
      otherwise error with DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM, else success
  src/script/interpreter.cpp:2138-2143 leaf 0xc2: rules only with SCRIPT_VERIFY_TAPSCRIPT_C2;
      otherwise error with DISCOURAGE_UPGRADABLE_TAPROOT_VERSION, else success
  src/validation.cpp:3179 ConnectTip: removeForBlock only (no script re-check of other entries)
  src/node/miner.cpp:231-233 CreateNewBlock throws when TestBlockValidity fails
  src/deploymentstatus.h:17,30 DeploymentActiveAfter(tip) = tip+1 >= H; DeploymentActiveAt(b) = b >= H

Three configurations are modelled:
  pin            the flag sets above, with the line-1136 mask.
  counterfactual the pin's flag sets without the line-1136 mask (shows what the mask changes).
  real base      99618baa: no SCRIPT_VERIFY_P2MR, SCRIPT_VERIFY_TAPSCRIPT_C2 or DEPLOYMENT_HASHSTONE
                 exist anywhere (src/script/interpreter.h, src/validation.cpp, src/policy/policy.h,
                 src/consensus/params.h), so no set and no block ever carries the two rule flags and
                 the spends are unknown programs / leaf versions at every height.
"""

H = 10  # activation height set with -testactivationheight=hashstone@H (any H > 1 behaves the same)

ALL_CONSENSUS = {"P2SH", "WITNESS", "TAPROOT", "DERSIG", "CLTV", "CSV", "NULLDUMMY", "P2MR", "TAPSCRIPT_C2"}
STANDARD = ALL_CONSENSUS | {"DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM", "DISCOURAGE_UPGRADABLE_TAPROOT_VERSION"}


def active_after(tip):
    return tip + 1 >= H


RULE_FLAGS = {"P2MR", "TAPSCRIPT_C2"}


def block_flags(height, base=False):
    f = ALL_CONSENSUS - RULE_FLAGS
    if height >= H and not base:
        f |= RULE_FLAGS
    return f


def policy_flags(tip, require_standard, masked, base=False):
    f = set(STANDARD if require_standard else ALL_CONSENSUS)
    if base:
        f -= RULE_FLAGS                  # the base has no such flags at all
    elif masked and not active_after(tip):
        f -= RULE_FLAGS
    return f


# Spends whose script FAILS under the new rules (e.g. an invalid Schnorr signature in the leaf).
SPENDS = {
    "P2MR spend, leaf script fails": ("P2MR", "DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM"),
    "Taproot leaf 0xc2 spend, leaf script fails": ("TAPSCRIPT_C2", "DISCOURAGE_UPGRADABLE_TAPROOT_VERSION"),
}


def passes(flags, rule_flag, discourage_flag):
    if rule_flag in flags:
        return False                 # rules run, script fails
    if discourage_flag in flags:
        return False                 # non-standard: unknown version discouraged
    return True                      # unknown program / leaf version: success


def run(label, require_standard, masked, base=False):
    print(f"\n== {label}: require_standard={require_standard} ==")
    bad = []
    for name, (rule, disc) in SPENDS.items():
        for tip in range(H - 3, H + 1):
            pol = passes(policy_flags(tip, require_standard, masked, base), rule, disc)
            cons = passes(block_flags(tip, base), rule, disc)  # ConsensusScriptChecks at tip
            admitted = pol and cons
            # Entry is never re-checked while the tip advances (ConnectTip -> removeForBlock only).
            later_invalid = [h for h in range(tip + 1, H + 2) if not passes(block_flags(h, base), rule, disc)]
            state = "admitted" if admitted else "rejected"
            note = ""
            if admitted and later_invalid:
                note = f"  <-- stays in mempool; invalid in blocks at heights >= {later_invalid[0]}"
                bad.append((name, tip))
            print(f"  {name:45s} tip={tip:2d}: {state}{note}")
    verdict = "HOLDS" if not bad else f"DOES NOT HOLD ({len(bad)} tip/spend cases)"
    print(f"  invariant 'every admitted entry is valid in every later block': {verdict}")
    return bad


if __name__ == "__main__":
    print(f"Activation height H = {H}")
    results = {
        ("pin b469e9c9", True): run("pin b469e9c9 (masked, :1136)", True, True),
        ("pin b469e9c9", False): run("pin b469e9c9 (masked, :1136)", False, True),
        ("counterfactual (pin flags, no :1136 mask)", True): run("counterfactual: pin flag set without the line-1136 mask", True, False),
        ("counterfactual (pin flags, no :1136 mask)", False): run("counterfactual: pin flag set without the line-1136 mask", False, False),
        ("real base 99618baa (no P2MR/0xc2 rules)", True): run("real base 99618baa (no P2MR/0xc2 rules exist)", True, False, base=True),
        ("real base 99618baa (no P2MR/0xc2 rules)", False): run("real base 99618baa (no P2MR/0xc2 rules exist)", False, False, base=True),
    }
    print("\nSummary:")
    for (ver, rs), bad in results.items():
        print(f"  {ver} require_standard={rs}: {'invariant holds' if not bad else 'invariant fails at tips ' + str(sorted({t for _, t in bad}))}")
