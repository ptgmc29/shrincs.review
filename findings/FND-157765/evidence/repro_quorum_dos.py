#!/usr/bin/env python3
"""Reproduce FND-157765 against SHRINCS/shrincs-bip@aba7b302fbd97059a52f06c3feb2acde9d3f56e0.

Verifies:
  1. docs/state.md (blob c3dc47f54d33ac5168f6d693508d196ef92861b4) L47 ("all configured
     storage media", changed from "available" in commit 9a04e76) and L161 ("*all* storage
     media") enforce an all-of-n write quorum before stateful signing.
  2. Even with per-key-bound AEAD (HMAC-SHA256 over key_id || counter) and local-first
     commit ordering (defeating FND-005956 and FND-010854), a single hostile or offline
     remote replica (1 of n) forces 100% 5,777-byte stateless fallback (10.54x inflation
     over 548-byte depth-1 UXMSS) across every wallet key simply by refusing writes—without
     forging any AEAD tag—defeating the AEAD DoS mitigation claimed at L167-171 and
     collapsing stateful liveness from 1 local TPM to 0-fault tolerance.
  3. L175 ("The signer authorizes a new counter only if the previous counter was authentic")
     has two diverging readings on a single corrupted remote read and omits a bootstrap rule
     for fresh keys (counter = 0 with no prior authenticated record on remote media).
"""

import hashlib
import hmac
import os
import sys
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

REPO_DIR = os.environ.get("SHRINCS_BIP_DIR", "/tmp/src/shrincs-bip")
sys.path.insert(0, REPO_DIR)
import impl.shrincs as S  # noqa: E402


def seal(aead_key: bytes, key_id: bytes, counter: int) -> Tuple[int, bytes]:
    msg = key_id + counter.to_bytes(8, "big")
    tag = hmac.new(aead_key, msg, hashlib.sha256).digest()
    return (counter, tag)


def verify_seal(aead_key: bytes, key_id: bytes, record: Optional[Tuple[int, bytes]]) -> Optional[int]:
    if record is None:
        return None
    counter, tag = record
    expected = hmac.new(aead_key, key_id + counter.to_bytes(8, "big"), hashlib.sha256).digest()
    return counter if hmac.compare_digest(tag, expected) else None


@dataclass
class Replica:
    name: str
    is_local_tpm: bool = False
    refuse_writes: bool = False
    corrupt_read: bool = False
    store: Dict[bytes, Tuple[int, bytes]] = field(default_factory=dict)

    def read(self, key_id: bytes) -> Optional[Tuple[int, bytes]]:
        rec = self.store.get(key_id)
        if rec is None:
            return None
        if self.corrupt_read:
            return (rec[0], bytes([rec[1][0] ^ 0xFF]) + rec[1][1:])
        return rec

    def write(self, key_id: bytes, record: Tuple[int, bytes]) -> bool:
        if self.refuse_writes:
            return False
        self.store[key_id] = record
        return True


def sign_with_all_configured_barrier(
    aead_key: bytes,
    replicas: List[Replica],
    key_id: bytes,
    l175_strict_all_authentic: bool = False,
    allow_fresh_bootstrap: bool = True,
) -> Tuple[str, int, str]:
    """Simulate Store-then-Sign (L47) + Redundancy (L161) + Remote Media (L175)."""
    authentic_vals: List[int] = []
    any_present_unauthentic = False
    any_missing = False
    for r in replicas:
        raw = r.read(key_id)
        if raw is None:
            any_missing = True
            continue
        v = verify_seal(aead_key, key_id, raw)
        if v is None:
            any_present_unauthentic = True
        else:
            authentic_vals.append(v)

    if not authentic_vals:
        if allow_fresh_bootstrap and not any_present_unauthentic:
            prev_ctr = 0
        else:
            return ("stateless-fallback", S.SHRINCS_SL_SIGNATURE_SIZE, "no-authentic-previous-counter")
    else:
        if l175_strict_all_authentic and (any_present_unauthentic or any_missing):
            return ("stateless-fallback", S.SHRINCS_SL_SIGNATURE_SIZE, "unauthentic-replica-blocked-L175")
        prev_ctr = max(authentic_vals)

    new_rec = seal(aead_key, key_id, prev_ctr + 1)

    # Local-first commit order (closes FND-005956 remote-first counter burn),
    # then commit to all configured remote media per L47 + L161.
    ordered = sorted(replicas, key=lambda r: (0 if r.is_local_tpm else 1))
    for r in ordered:
        if not r.write(key_id, new_rec):
            # L47 + L161: wallet MUST commit to ALL configured media before creating stateful sig;
            # on any failure, SHRINCS.md L2998 requires refusing stateful signing -> stateless fallback.
            return ("stateless-fallback", S.SHRINCS_SL_SIGNATURE_SIZE, f"write-refused-by-{r.name}")

    return ("stateful-uxmss-d1", S.SHRINCS_SF_SIGNATURE_SIZE_MIN, f"committed-ctr-{prev_ctr + 1}")


def main() -> None:
    state_lines = open(os.path.join(REPO_DIR, "docs", "state.md"), encoding="utf-8").read().splitlines()
    assert "all configured storage media" in state_lines[46], f"Unexpected L47: {state_lines[46]}"
    assert "*all* storage media" in state_lines[160], f"Unexpected L161: {state_lines[160]}"
    assert "only if the previous counter was authentic" in state_lines[174], f"Unexpected L175: {state_lines[174]}"
    print("[0] Verified pinned docs/state.md lines:")
    print(f"    L47 : {state_lines[46]}")
    print(f"    L161: {state_lines[160]}")
    print(f"    L175: {state_lines[174]}")
    ratio = S.SHRINCS_SL_SIGNATURE_SIZE / S.SHRINCS_SF_SIGNATURE_SIZE_MIN
    print(f"[1] Reference signature sizes: stateful_min={S.SHRINCS_SF_SIGNATURE_SIZE_MIN} B, "
          f"stateless={S.SHRINCS_SL_SIGNATURE_SIZE} B (inflation={ratio:.2f}x)")

    aead_key = hashlib.sha256(b"wallet-aead-master-key").digest()
    keys = [hashlib.sha256(f"utxo-key-{i}".encode()).digest() for i in range(5)]

    print("\n[2] Write-refusal DoS by 1 of n replicas (intact local TPM + per-key AEAD + local-first order):")
    for n in (2, 3, 5):
        replicas = [Replica("local-tpm", is_local_tpm=True)] + [
            Replica(f"remote-{j}") for j in range(1, n)
        ]
        # Baseline: all replicas honest -> 100% stateful
        ok_modes = [sign_with_all_configured_barrier(aead_key, replicas, k)[0] for k in keys]
        assert all(m == "stateful-uxmss-d1" for m in ok_modes)

        # Attack: ONLY remote-1 refuses writes (0 forged tags, n-1 honest replicas incl. local TPM!)
        replicas[1].refuse_writes = True
        attack_results = [sign_with_all_configured_barrier(aead_key, replicas, k) for k in keys]
        stateless_count = sum(1 for m, _, _ in attack_results if m == "stateless-fallback")
        assert stateless_count == len(keys)
        print(f"    n={n} (1 hostile remote, {n-1} honest incl. local TPM): "
              f"stateless_forced={stateless_count}/{len(keys)} (100%), "
              f"sig_size={attack_results[0][1]} B ({ratio:.2f}x), reason={attack_results[0][2]}")

    print("\n[3] L175 authorization and bootstrap ambiguity:")
    # Case 3a: Single corrupted remote blob while local TPM holds authentic counter=1
    r_tpm = Replica("local-tpm", is_local_tpm=True)
    r_rem = Replica("remote-1", corrupt_read=True)
    k0 = keys[0]
    r_tpm.store[k0] = seal(aead_key, k0, 1)
    r_rem.store[k0] = seal(aead_key, k0, 1)
    res_per_media = sign_with_all_configured_barrier(aead_key, [r_tpm, r_rem], k0, l175_strict_all_authentic=True)
    res_max_auth = sign_with_all_configured_barrier(aead_key, [r_tpm, r_rem], k0, l175_strict_all_authentic=False)
    print(f"    3a) 1 corrupted remote read (local TPM authentic ctr=1):")
    print(f"        per-medium authentic reading -> {res_per_media}")
    print(f"        across-media max-authentic   -> {res_max_auth}")
    assert res_per_media[0] != res_max_auth[0]

    # Case 3b: Fresh key with no prior written record on any medium
    r_fresh_tpm = Replica("local-tpm", is_local_tpm=True)
    r_fresh_rem = Replica("remote-1")
    k_fresh = hashlib.sha256(b"brand-new-key").digest()
    res_literal_l175 = sign_with_all_configured_barrier(
        aead_key, [r_fresh_tpm, r_fresh_rem], k_fresh, allow_fresh_bootstrap=False
    )
    print(f"    3b) Fresh key (no prior counter record on remote media):")
    print(f"        literal L175 ('only if previous counter was authentic') -> {res_literal_l175}")
    assert res_literal_l175[0] == "stateless-fallback"


if __name__ == "__main__":
    main()
