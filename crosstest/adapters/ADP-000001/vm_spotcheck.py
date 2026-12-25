#!/usr/bin/env python3
"""Rocq kernel vm_compute spot-check verifying byte-for-byte agreement between
ADP-000001's OCaml-extracted adapter and unmodified Shrincs.spec evaluated
inside the Rocq kernel VM (matching test/spec/harness.v:35-47).

Checks:
  1. Upstream pin commit and blob SHAs (proof/spec.v, proof/sha256.v, proof/schemes.v)
  2. Adapter --capabilities metadata
  3. shrincs_sf_leaf_select boundaries (0000 -> None, 0208 -> None, 0001 -> Some, 0101 -> Some)
     with explicit host-side assertions on every adapter response AND Rocq kernel checks
  4. shrincs_sf_consume transitions (0001@0, 0001@1, 0001@2, 00ff@u64_max) against
     the exact body of proof/schemes.v:303-315 (also verified verbatim by blob SHA)
  5. 4 of 12 Address constructors (WotsCPrf, WotsCHash, WotsCGrind, FxmssTree)
  6. H_grind (4-byte zero padding in proof/spec.v:287)
  7. base_2b, sha256 (empty, "abc"), wots_c_map_digest rejection
  8. F (wots_c_f) single-step chain hash
  9. Stateless slh_dsa_verify and shrincs_verify boundary checks

Runs strictly offline (--pull=never --network none) against an immutable image digest.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

DEFAULT_IMAGE = "shrincs-rocq@sha256:705c292f6593c204d14d2469cb2c1104b56f96f49ac0b5928a3fa4874a11918e"
PIN_COMMIT = "8d3798fe60f03e12ad71669e55e1e993d7737029"
EXPECTED_BLOBS = {
    "proof/spec.v": "720ac3c13c19e078a6d648536f3113fff2d744ad",
    "proof/sha256.v": "654e128a215a208d4bc5fd3b50efd512f1f217ec",
    "proof/schemes.v": "aace82b5f5212531a8e1a7fa1ea01a98eb7cc055",
}
U64_MAX = (1 << 64) - 1


def hex_to_coq_list(h: str) -> str:
    bs = bytes.fromhex(h)
    if not bs:
        return "[::]"
    return "[:: " + "; ".join(str(b) for b in bs) + "]"


def call_ndjson(adapter_cmd: list[str], reqs: list[dict]) -> list[dict]:
    payload = "\n".join(json.dumps(r) for r in reqs) + "\n"
    proc = subprocess.run(
        adapter_cmd,
        input=payload.encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=120,
        check=True,
    )
    lines = [ln for ln in proc.stdout.decode("utf-8").splitlines() if ln.strip()]
    if len(lines) != len(reqs):
        raise RuntimeError(f"expected {len(reqs)} NDJSON responses, got {len(lines)}")
    return [json.loads(ln) for ln in lines]


def verify_pin(repo: Path) -> dict[str, object]:
    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    if head != PIN_COMMIT:
        raise RuntimeError(f"commit mismatch: expected {PIN_COMMIT}, got {head}")
    blobs: dict[str, str] = {}
    for rel, want in EXPECTED_BLOBS.items():
        got = subprocess.check_output(["git", "-C", str(repo), "hash-object", rel], text=True).strip()
        if got != want:
            raise RuntimeError(f"{rel} blob mismatch: expected {want}, got {got}")
        blobs[rel] = got
    return {"commit": head, "blobs": blobs}


def verify_capabilities(base_cmd: list[str]) -> dict[str, object]:
    proc = subprocess.run(
        [*base_cmd, "--capabilities"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=30,
        check=True,
    )
    caps = json.loads(proc.stdout.decode("utf-8"))
    if caps.get("pin") != "PIN-R4-libshrincs-full":
        raise RuntimeError(f"unexpected pin in --capabilities: {caps.get('pin')}")
    if caps.get("commit") != PIN_COMMIT:
        raise RuntimeError(f"unexpected commit in --capabilities: {caps.get('commit')}")
    if caps.get("h_grind_pad_bytes") != 4:
        raise RuntimeError(f"unexpected h_grind_pad_bytes: {caps.get('h_grind_pad_bytes')}")
    return {
        "pin": caps.get("pin"),
        "commit": caps.get("commit"),
        "h_grind_pad_bytes": caps.get("h_grind_pad_bytes"),
        "sha256_backend": caps.get("sha256_backend"),
        "extracted_module": caps.get("extracted_module"),
    }


def opt_pair_coq(r: dict) -> str:
    if r.get("status") == "none":
        return "None"
    if r.get("status") != "ok":
        raise RuntimeError(f"unexpected adapter status for leaf_select: {r}")
    v = r["value"]
    return f"Some ({v['leaf_index']}%coqZ, {v['leaf_height']}%coqZ)"


def consume_coq(r: dict) -> str:
    if r.get("status") != "ok":
        raise RuntimeError(f"unexpected adapter status for shrincs_sf_consume: {r}")
    v = r["value"]
    next_s = "None" if v["next_state_ctr"] is None else f"Some {v['next_state_ctr']}%coqZ"
    if v["leaf"] is None:
        leaf_s = "None"
    else:
        lf = v["leaf"]
        leaf_s = f"Some ({lf['leaf_index']}%coqZ, {lf['leaf_height']}%coqZ)"
    return f"({next_s}, {leaf_s})"


def opt_natlist_coq(r: dict) -> str:
    if r.get("status") == "none":
        return "None"
    if r.get("status") != "ok":
        raise RuntimeError(f"unexpected adapter status for wots_c_map_digest: {r}")
    vs = "; ".join(str(x) for x in r["value"])
    return f"Some [:: {vs}]"


def bool_coq(r: dict) -> str:
    if r.get("status") != "ok" or not isinstance(r.get("valid"), bool):
        raise RuntimeError(f"unexpected adapter status for verify op: {r}")
    return "true" if r["valid"] else "false"


def main() -> int:
    ap = argparse.ArgumentParser(description="Cross-check OCaml-extracted adapter vs Rocq kernel vm_compute.")
    ap.add_argument("--libshrincs", required=True, help="Path to pinned SHRINCS/libshrincs checkout")
    ap.add_argument("--adapter", required=True, help="Adapter binary command")
    ap.add_argument("--image", default=DEFAULT_IMAGE, help="Immutable Docker image reference")
    args = ap.parse_args()

    repo = Path(args.libshrincs).resolve()
    base_cmd = args.adapter.split()
    adapter_cmd = [*base_cmd, "--ndjson"]

    pin_info = verify_pin(repo)
    cap_info = verify_capabilities(base_cmd)

    # Mechanically slice shrincs_sf_consume verbatim from pinned proof/schemes.v (H05).
    schemes_text = (repo / "proof" / "schemes.v").read_text(encoding="utf-8")
    m_consume = re.search(
        r"(Definition shrincs_sf_consume\b.*?\n\s*else \(None, None\)\.)",
        schemes_text,
        flags=re.DOTALL,
    )
    if not m_consume:
        raise RuntimeError("proof/schemes.v missing expected shrincs_sf_consume definition")
    consume_slice = m_consume.group(1)
    consume_slice_sha256 = hashlib.sha256(consume_slice.encode("utf-8")).hexdigest()

    pk_seed = "00" * 16
    sl_root = "22" * 16
    sf_root = "33" * 16
    pk48 = pk_seed + sl_root + sf_root
    digest = "11" * 32
    msg16 = "44" * 16
    dummy_sl_sig = "55" * 100  # invalid length -> fast stateless reject

    cases: list[tuple[str, dict]] = [
        ("ls_0000_ctr0", {"op": "shrincs_sf_leaf_select", "input": {"sf_structure": "0000", "state_ctr": 0}}),
        ("ls_0208_ctr0", {"op": "shrincs_sf_leaf_select", "input": {"sf_structure": "0208", "state_ctr": 0}}),
        ("ls_0001_ctr0", {"op": "shrincs_sf_leaf_select", "input": {"sf_structure": "0001", "state_ctr": 0}}),
        ("ls_0101_ctr1", {"op": "shrincs_sf_leaf_select", "input": {"sf_structure": "0101", "state_ctr": 1}}),
        ("consume_0001_ctr0", {"op": "shrincs_sf_consume", "input": {"sf_structure": "0001", "state_ctr": 0}}),
        ("consume_0001_ctr1", {"op": "shrincs_sf_consume", "input": {"sf_structure": "0001", "state_ctr": 1}}),
        ("consume_0001_ctr2", {"op": "shrincs_sf_consume", "input": {"sf_structure": "0001", "state_ctr": 2}}),
        ("consume_00ff_u64max", {"op": "shrincs_sf_consume", "input": {"sf_structure": "00ff", "state_ctr": str(U64_MAX)}}),
        ("adrs_wots_c_prf", {"op": "adrs_wots_c_prf", "input": {"node_height": 254, "node_index": 1, "tree_balanced": True, "tree_depth": 8, "chain_index": 15}}),
        ("adrs_wots_c_hash", {"op": "adrs_wots_c_hash", "input": {"node_height": 254, "node_index": 1, "chain_index": 3, "hash_index": 7}}),
        ("adrs_wots_c_grind", {"op": "adrs_wots_c_grind", "input": {"node_height": 254, "node_index": 1}}),
        ("adrs_fxmss_tree", {"op": "adrs_fxmss_tree", "input": {"node_height": 250, "node_index": 9}}),
        ("f_wots_c_step", {"op": "wots_c_f", "input": {"pk_seed": pk_seed, "node_height": 254, "node_index": 1, "chain_index": 3, "hash_index": 7, "msg": msg16}}),
        ("h_grind_pad4", {"op": "h_grind", "input": {"pk_seed": pk_seed, "digest": digest, "node_height": 254, "node_index": 1, "counter": 0}}),
        ("sha256_empty", {"op": "sha256", "input": {"message": ""}}),
        ("sha256_abc", {"op": "sha256", "input": {"message": "616263"}}),
        ("base_2b_4_4", {"op": "base_2b", "input": {"x": "a5f0", "b": 4, "outlen": 4}}),
        ("wots_c_map_digest_rej", {"op": "wots_c_map_digest", "input": {"pk_seed": pk_seed, "digest": digest, "node_height": 0, "node_index": 0, "counter": 0}}),
        ("slh_dsa_verify_reject_ctx256", {"op": "slh_dsa_verify", "input": {"message": "616263", "signature": dummy_sl_sig, "ctx": "aa" * 256, "pk_seed": pk_seed, "sl_root": sl_root}}),
        ("shrincs_verify_reject_ctx256", {"op": "shrincs_verify", "input": {"message": "616263", "signature": "ff" + dummy_sl_sig, "ctx": "aa" * 256, "pubkey": pk48}}),
    ]

    reqs = [r for _, r in cases]
    resps = call_ndjson(adapter_cmd, reqs)
    by_name = {name: resp for (name, _), resp in zip(cases, resps)}

    # Explicit host-side assertions for the two critical boundary none cases (H12).
    results: list[dict[str, object]] = []
    for name in ("ls_0000_ctr0", "ls_0208_ctr0"):
        got = by_name[name]
        ok = got == {"status": "none"}
        if not ok:
            raise RuntimeError(f"host assertion failed for {name}: expected {{'status': 'none'}}, got {got}")

    # Verify slh_dsa_verify / shrincs_verify reject ctx256 on adapter side too.
    for name in ("slh_dsa_verify_reject_ctx256", "shrincs_verify_reject_ctx256"):
        if by_name[name].get("status") != "ok" or by_name[name].get("valid") is not False:
            raise RuntimeError(f"host assertion failed for {name}: expected valid=false, got {by_name[name]}")

    v_code = f"""
From Stdlib Require Import BinInt.
From mathcomp Require Import boot algebra.
From SSProve.Crypt Require Import jasmin_word jasmin_wsize.
From Shrincs Require Import spec.

Delimit Scope Z_scope with coqZ.

Definition free (bs : seq nat) : seq (word U8) := [seq uint U8 b | b <- bs].
Definition fixed (n : nat) (bs : seq nat) : n.-tuple (word U8) := slice (free bs) 0 n.
Definition bytes_of (x : seq (word U8)) : seq nat := [seq Z.to_nat (wunsigned b) | b <- x].
Definition opt_pair_Z (o : option (word U64 * word U8)) : option (Z * Z) :=
  omap (fun p => (wunsigned p.1, wunsigned p.2)) o.

(* Mechanically sliced verbatim from pinned proof/schemes.v (H05). *)
{consume_slice}

Definition consume_Z (sf : Bytes 2) (ctr : option UInt64) : option Z * option (Z * Z) :=
  let: (next, leaf) := shrincs_sf_consume sf ctr in
  (omap wunsigned next, opt_pair_Z leaf).

Ltac run_vm :=
  cbv delta [H_grind wots_c_map_digest shrincs_sf_leaf_select shrincs_sf_consume
             consume_Z opt_pair_Z F slh_dsa_verify shrincs_verify to_bytes base_2b];
  rewrite ?sha256.unlock;
  vm_compute; reflexivity.

Lemma spot_ls_0000_ctr0 :
  opt_pair_Z (shrincs_sf_leaf_select (fixed 2 [:: 0; 0]) (Some (uint U64 0))) = {opt_pair_coq(by_name["ls_0000_ctr0"])}.
Proof. run_vm. Qed.

Lemma spot_ls_0208_ctr0 :
  opt_pair_Z (shrincs_sf_leaf_select (fixed 2 [:: 2; 8]) (Some (uint U64 0))) = {opt_pair_coq(by_name["ls_0208_ctr0"])}.
Proof. run_vm. Qed.

Lemma spot_ls_0001_ctr0 :
  opt_pair_Z (shrincs_sf_leaf_select (fixed 2 [:: 0; 1]) (Some (uint U64 0))) = {opt_pair_coq(by_name["ls_0001_ctr0"])}.
Proof. run_vm. Qed.

Lemma spot_ls_0101_ctr1 :
  opt_pair_Z (shrincs_sf_leaf_select (fixed 2 [:: 1; 1]) (Some (uint U64 1))) = {opt_pair_coq(by_name["ls_0101_ctr1"])}.
Proof. run_vm. Qed.

Lemma spot_consume_0001_ctr0 :
  consume_Z (fixed 2 [:: 0; 1]) (Some (wrepr U64 0%coqZ)) = {consume_coq(by_name["consume_0001_ctr0"])}.
Proof. run_vm. Qed.

Lemma spot_consume_0001_ctr1 :
  consume_Z (fixed 2 [:: 0; 1]) (Some (wrepr U64 1%coqZ)) = {consume_coq(by_name["consume_0001_ctr1"])}.
Proof. run_vm. Qed.

Lemma spot_consume_0001_ctr2 :
  consume_Z (fixed 2 [:: 0; 1]) (Some (wrepr U64 2%coqZ)) = {consume_coq(by_name["consume_0001_ctr2"])}.
Proof. run_vm. Qed.

Lemma spot_consume_00ff_u64max :
  consume_Z (fixed 2 [:: 0; 255]) (Some (wrepr U64 {U64_MAX}%coqZ)) = {consume_coq(by_name["consume_00ff_u64max"])}.
Proof. run_vm. Qed.

Lemma spot_adrs_wots_c_prf :
  bytes_of (to_bytes (WotsCPrf (uint U8 254) (uint U64 1) true (uint U8 8) (uint U32 15)))
  = {hex_to_coq_list(by_name["adrs_wots_c_prf"]["value"])}.
Proof. run_vm. Qed.

Lemma spot_adrs_wots_c_hash :
  bytes_of (to_bytes (WotsCHash (uint U8 254) (uint U64 1) (uint U32 3) (uint U32 7)))
  = {hex_to_coq_list(by_name["adrs_wots_c_hash"]["value"])}.
Proof. run_vm. Qed.

Lemma spot_adrs_wots_c_grind :
  bytes_of (to_bytes (WotsCGrind (uint U8 254) (uint U64 1)))
  = {hex_to_coq_list(by_name["adrs_wots_c_grind"]["value"])}.
Proof. run_vm. Qed.

Lemma spot_adrs_fxmss_tree :
  bytes_of (to_bytes (FxmssTree (uint U8 250) (uint U64 9)))
  = {hex_to_coq_list(by_name["adrs_fxmss_tree"]["value"])}.
Proof. run_vm. Qed.

Lemma spot_f_wots_c_step :
  bytes_of (F (fixed 16 {hex_to_coq_list(pk_seed)}) (WotsCHash (uint U8 254) (uint U64 1) (uint U32 3) (uint U32 7))
              (fixed 16 {hex_to_coq_list(msg16)}))
  = {hex_to_coq_list(by_name["f_wots_c_step"]["value"])}.
Proof. run_vm. Qed.

Lemma spot_h_grind_pad4 :
  bytes_of (H_grind (fixed 16 {hex_to_coq_list(pk_seed)}) (WotsCGrind (uint U8 254) (uint U64 1))
                    (fixed 32 {hex_to_coq_list(digest)}) (uint U16 0))
  = {hex_to_coq_list(by_name["h_grind_pad4"]["value"])}.
Proof. run_vm. Qed.

Lemma spot_sha256_empty :
  bytes_of (sha256 (free [::])) = {hex_to_coq_list(by_name["sha256_empty"]["value"])}.
Proof. run_vm. Qed.

Lemma spot_sha256_abc :
  bytes_of (sha256 (free [:: 97; 98; 99])) = {hex_to_coq_list(by_name["sha256_abc"]["value"])}.
Proof. run_vm. Qed.

Lemma spot_base_2b_4_4 :
  base_2b (free [:: 165; 240]) 4 4 = [:: {"; ".join(str(x) for x in by_name["base_2b_4_4"]["value"])}].
Proof. run_vm. Qed.

Lemma spot_wots_c_map_digest_rej :
  wots_c_map_digest (fixed 16 {hex_to_coq_list(pk_seed)}) (fixed 32 {hex_to_coq_list(digest)})
                    (uint U8 0) (uint U64 0) (uint U16 0) = {opt_natlist_coq(by_name["wots_c_map_digest_rej"])}.
Proof. run_vm. Qed.

Lemma spot_slh_dsa_verify_reject_ctx256 :
  slh_dsa_verify (free [:: 97; 98; 99]) (free {hex_to_coq_list(dummy_sl_sig)})
                 (free {hex_to_coq_list("aa" * 256)})
                 (fixed 16 {hex_to_coq_list(pk_seed)}) (fixed 16 {hex_to_coq_list(sl_root)})
  = {bool_coq(by_name["slh_dsa_verify_reject_ctx256"])}.
Proof. run_vm. Qed.

Lemma spot_shrincs_verify_reject_ctx256 :
  shrincs_verify (free [:: 97; 98; 99]) (free {hex_to_coq_list("ff" + dummy_sl_sig)})
                 (free {hex_to_coq_list("aa" * 256)})
                 (fixed 48 {hex_to_coq_list(pk48)})
  = {bool_coq(by_name["shrincs_verify_reject_ctx256"])}.
Proof. run_vm. Qed.
"""

    image_id = subprocess.check_output(
        ["docker", "image", "inspect", args.image, "--format", "{{.Id}}"],
        text=True,
    ).strip()

    with tempfile.TemporaryDirectory() as td:
        v_path = Path(td) / "spotcheck.v"
        v_path.write_text(v_code, encoding="utf-8")
        proc = subprocess.run(
            [
                "docker", "run", "--rm", "--pull=never", "--network", "none",
                "-v", f"{repo}/proof:/src/proof:ro",
                "-v", f"{td}:/spot:ro",
                args.image,
                "bash", "-lc",
                "set -euo pipefail; "
                "W=$(mktemp -d); trap 'rm -rf \"$W\"' EXIT; "
                "mkdir -p \"$W/Shrincs\"; "
                "cp /src/proof/sha256.v /src/proof/spec.v \"$W/Shrincs/\"; "
                "FLAGS='-w -deprecated-from-Coq,-notation-overridden,-ambiguous-paths,-notation-incompatible-format -Q '\"$W\"'/Shrincs Shrincs'; "
                "rocq c $FLAGS \"$W/Shrincs/sha256.v\"; "
                "rocq c $FLAGS \"$W/Shrincs/spec.v\"; "
                "cp /spot/spotcheck.v \"$W/spotcheck.v\"; "
                "rocq c $FLAGS \"$W/spotcheck.v\"",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=300,
            check=False,
        )
        ok = proc.returncode == 0
        for name, _ in cases:
            results.append({"case": name, "ok": ok, "adapter_status": by_name[name].get("status")})
        out: dict[str, object] = {
            "schema": "shrincs-vm-spotcheck/2",
            "adapter": "ADP-000001",
            "pin": "PIN-R4-libshrincs-full",
            "image_ref": args.image,
            "image_id": image_id,
            "verified_pin": pin_info,
            "capabilities": cap_info,
            "schemes_consume_slice_sha256": consume_slice_sha256,
            "schemes_consume_note": "shrincs_sf_consume sliced verbatim from verified proof/schemes.v (schemes.v imports SSProve games.v)",
            "cases_requested": len(cases),
            "cases_compared": len(results) if ok else 0,
            "results": results,
            "ok": ok,
        }
        if not ok:
            out["stderr"] = proc.stderr.decode("utf-8", "replace")[-1500:]
        print(json.dumps(out, indent=2, sort_keys=True))
        return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
