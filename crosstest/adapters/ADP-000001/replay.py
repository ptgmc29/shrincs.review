#!/usr/bin/env python3
"""Deterministic replay harness for ADP-000001 (PIN-R4-libshrincs-full).

Validates the adapter strictly against an explicit per-row manifest
(`manifest.json`):
  - SHA-256 integrity of all 10 R4 corpus JSONL files (7 primary + 3 sweeps)
  - --capabilities metadata and callable op smoke checks (one-shot + raw)
  - Per-row (status, category, detail) across all 390 primary rows in both
    fast mode and --slow mode
  - Exact 1,281 companion sweep rows (513 + 512 + 256) with unique IDs and
    pass/exact_match-only verdicts
  - shrincs_sf_leaf_select and shrincs_sf_consume boundaries (incl. u64_max)
  - Strict out_of_domain_bool_shape and u8 range ordering
  - Input-independence (mutating `expected` never alters `actual`)
  - keys map resolution and malformed keys rejection
  - 12+ negative input-validation tests (incl. pre-guard validation & strict bools)
  - 20-row raw-bytes determinism check across repeated runs
  - True end-to-end monotonic per-vector deadline with non-blocking pipes and
    continuous stderr draining
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import select
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

CORPORA = [
    "TVS-000049",
    "TVS-000050",
    "TVS-000054",
    "TVS-000055",
    "TVS-000059",
    "TVS-000060",
    "TVS-000062",
]

SWEEP_FILES = [
    ("TVS-000060", "vectors-sweep-thash.jsonl"),
    ("TVS-000060", "vectors-sweep-prf.jsonl"),
    ("TVS-000060", "vectors-sweep-f.jsonl"),
]

REQUIRED_DIRECT_OPS = [
    "base_2b", "adrs_pack", "sha256", "hmac_sha256", "thash",
    "f", "h", "t_sf", "t_sl", "t_k", "prf", "h_grind",
    "h_msg_sl", "h_msg_sf", "prf_msg_sl", "prf_msg_sf",
    "wots_c_grind_to_constant_sum", "wots_c_map_digest",
    "wots_c_pubkey_gen", "wots_c_sign", "wots_c_pubkey_from_sig",
    "fxmss_node", "fxmss_sign", "fxmss_pubkey_from_sig",
    "shrincs_sf_keygen", "shrincs_sf_leaf_select", "shrincs_sf_consume",
    "shrincs_sf_sign", "shrincs_sf_verify",
    "fors_sk_gen", "fors_node", "fors_sign", "fors_pubkey_from_sig",
    "xmss_node", "xmss_sign", "xmss_pubkey_from_sig",
    "hypertree_sign", "hypertree_verify",
    "slh_dsa_sign", "slh_dsa_verify",
    "shrincs_keygen", "shrincs_extract_pubkey", "shrincs_pubkey_from_seckey",
    "shrincs_sign", "shrincs_verify",
]

U64_MAX = (1 << 64) - 1
MAX_STDERR_BYTES = 65536


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def run_ndjson_raw(cmd: list[str], raw_lines: list[bytes], per_vector_timeout: float = 180.0) -> list[bytes]:
    """Send raw JSON lines over a persistent --ndjson process with a true
    end-to-end monotonic per-request deadline, non-blocking stdout/stderr,
    and continuous stderr draining to avoid pipe deadlocks."""
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        bufsize=0,
    )
    out: list[bytes] = []
    stdout_buf = bytearray()
    stderr_buf = bytearray()
    try:
        assert proc.stdin is not None and proc.stdout is not None and proc.stderr is not None
        in_fd = proc.stdin.fileno()
        out_fd = proc.stdout.fileno()
        err_fd = proc.stderr.fileno()
        os.set_blocking(in_fd, False)
        os.set_blocking(out_fd, False)
        os.set_blocking(err_fd, False)

        def drain_stderr() -> None:
            while True:
                try:
                    chunk = os.read(err_fd, 4096)
                except BlockingIOError:
                    break
                if not chunk:
                    break
                if len(stderr_buf) < MAX_STDERR_BYTES:
                    stderr_buf.extend(chunk[: MAX_STDERR_BYTES - len(stderr_buf)])

        for idx, line in enumerate(raw_lines):
            payload = line if line.endswith(b"\n") else line + b"\n"
            deadline = time.monotonic() + per_vector_timeout
            # Write request under the same end-to-end monotonic deadline while draining pipes.
            view = memoryview(payload)
            written = 0
            while written < len(payload):
                remaining = max(0.0, deadline - time.monotonic())
                if remaining <= 0.0:
                    drain_stderr()
                    raise TimeoutError(
                        f"request[{idx}] write exceeded monotonic deadline of {per_vector_timeout}s "
                        f"(stderr={stderr_buf.decode('utf-8', 'replace')!r})"
                    )
                rlist, wlist, _ = select.select([out_fd, err_fd], [in_fd], [], min(remaining, 1.0))
                if err_fd in rlist:
                    drain_stderr()
                if out_fd in rlist:
                    try:
                        chunk = os.read(out_fd, 65536)
                    except BlockingIOError:
                        chunk = b""
                    if chunk:
                        stdout_buf.extend(chunk)
                if in_fd in wlist:
                    try:
                        n = os.write(in_fd, view[written:])
                        written += n
                    except BlockingIOError:
                        pass
            # Read response under the same end-to-end monotonic deadline.
            while True:
                nl = stdout_buf.find(b"\n")
                if nl != -1:
                    resp_line = bytes(stdout_buf[:nl])
                    del stdout_buf[: nl + 1]
                    out.append(resp_line)
                    break
                remaining = max(0.0, deadline - time.monotonic())
                if remaining <= 0.0:
                    drain_stderr()
                    raise TimeoutError(
                        f"request[{idx}] exceeded monotonic deadline of {per_vector_timeout}s "
                        f"(stderr={stderr_buf.decode('utf-8', 'replace')!r})"
                    )
                rlist, _, _ = select.select([out_fd, err_fd], [], [], min(remaining, 1.0))
                if err_fd in rlist:
                    drain_stderr()
                if out_fd in rlist:
                    try:
                        chunk = os.read(out_fd, 65536)
                    except BlockingIOError:
                        chunk = b""
                    if not chunk:
                        drain_stderr()
                        raise RuntimeError(
                            f"adapter closed stdout early at request[{idx}] "
                            f"(stderr={stderr_buf.decode('utf-8', 'replace')!r})"
                        )
                    stdout_buf.extend(chunk)
        proc.stdin.close()
        rc = proc.wait(timeout=10)
        drain_stderr()
        if rc != 0:
            raise RuntimeError(f"adapter exited {rc}: {stderr_buf.decode('utf-8', 'replace')}")
        if stdout_buf.strip():
            raise RuntimeError(f"unexpected trailing stdout bytes: {bytes(stdout_buf)!r}")
    except BaseException:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        raise
    return out


def run_ndjson(cmd: list[str], requests: list[dict], per_vector_timeout: float = 180.0) -> list[dict]:
    raw = [json.dumps(r).encode("utf-8") for r in requests]
    resps = run_ndjson_raw(cmd, raw, per_vector_timeout=per_vector_timeout)
    return [json.loads(b.decode("utf-8")) for b in resps]


def run_one_shot(base_cmd: list[str], req: dict, timeout: float = 30.0) -> dict:
    proc = subprocess.run(
        base_cmd,
        input=(json.dumps(req) + "\n").encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"one-shot exit {proc.returncode}: {proc.stderr.decode('utf-8', 'replace')}")
    return json.loads(proc.stdout.decode("utf-8"))


def check_capabilities(base_cmd: list[str], ndjson_cmd: list[str], errors: list[str]) -> dict:
    proc = subprocess.run(
        [*base_cmd, "--capabilities"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=30,
        check=False,
    )
    if proc.returncode != 0:
        errors.append(f"--capabilities failed: exit {proc.returncode}")
        return {}
    caps = json.loads(proc.stdout.decode("utf-8"))
    required_keys = [
        "schema", "adapter", "pin", "repo", "branch", "commit", "bip_window",
        "extracted_module", "h_grind_pad_bytes", "wots_c_prf_shape_type",
        "execution_backend", "sha256_backend", "keys_map_supported",
        "operations", "one_shot_ops", "raw_ndjson_ops",
    ]
    missing = [k for k in required_keys if k not in caps]
    if missing:
        errors.append(f"--capabilities missing keys: {missing}")
    if caps.get("pin") != "PIN-R4-libshrincs-full":
        errors.append(f"--capabilities wrong pin: {caps.get('pin')}")
    if caps.get("commit") != "8d3798fe60f03e12ad71669e55e1e993d7737029":
        errors.append(f"--capabilities wrong commit: {caps.get('commit')}")
    if caps.get("keys_map_supported") is not True:
        errors.append("--capabilities keys_map_supported must be true")
    ops = caps.get("operations", [])
    os_ops = caps.get("one_shot_ops", [])
    raw_ops = caps.get("raw_ndjson_ops", [])
    if len(ops) != len(set(ops)):
        errors.append("--capabilities operations contains duplicates")
    if set(raw_ops) != set(REQUIRED_DIRECT_OPS):
        errors.append("--capabilities raw_ndjson_ops must match the 45 direct_spec_ops")
    if set(ops) != set(REQUIRED_DIRECT_OPS):
        errors.append("--capabilities operations must match the 45 direct_spec_ops")
    for op in REQUIRED_DIRECT_OPS:
        if op not in os_ops:
            errors.append(f"--capabilities one_shot_ops missing required op {op!r}")
    if len(os_ops) != len(set(os_ops)):
        errors.append("--capabilities one_shot_ops contains duplicates")
    if len(raw_ops) != len(set(raw_ops)):
        errors.append("--capabilities raw_ndjson_ops contains duplicates")

    # Callable smoke checks on both raw NDJSON and one-shot modes (incl. shrincs_sf_consume).
    smoke_raw = [
        {"op": "sha256", "input": {"message": "616263"}},
        {"op": "shrincs_sf_consume", "input": {"sf_structure": "0001", "state_ctr": 0}},
        {"op": "base_2b", "input": {"x": "a5f0", "b": 4, "outlen": 4}},
    ]
    smoke_resps = run_ndjson(ndjson_cmd, smoke_raw)
    if any(r.get("status") != "ok" for r in smoke_resps):
        errors.append(f"raw op smoke check failed: {smoke_resps}")
    abc_want = hashlib.sha256(b"abc").hexdigest()
    os_smoke = run_one_shot(base_cmd, {
        "format": "shrincs-vector/1",
        "vector": {"id": "smoke-sha256", "op": "sha256", "input": {"message": "616263"}, "expected": {"output": abc_want}},
        "keys": {},
    })
    if os_smoke.get("status") != "pass" or os_smoke.get("category") != "exact_match":
        errors.append(f"one-shot sha256 smoke failed: {os_smoke}")
    os_consume = run_one_shot(base_cmd, {
        "format": "shrincs-vector/1",
        "vector": {
            "id": "smoke-consume",
            "op": "shrincs_sf_consume",
            "input": {"sf_structure": "0001", "state_ctr": 0},
            "expected": {"value": {"next_state_ctr": "1", "leaf": {"leaf_index": "1", "leaf_height": 254}}},
        },
        "keys": {},
    })
    if os_consume.get("status") != "pass" or os_consume.get("category") != "exact_match":
        errors.append(f"one-shot shrincs_sf_consume smoke failed: {os_consume}")

    return {
        "pin": caps.get("pin"),
        "bip_window": caps.get("bip_window"),
        "h_grind_pad_bytes": caps.get("h_grind_pad_bytes"),
        "wots_c_prf_shape_type": caps.get("wots_c_prf_shape_type"),
        "execution_backend": caps.get("execution_backend"),
        "sha256_backend": caps.get("sha256_backend"),
        "extracted_module": caps.get("extracted_module"),
        "operations_count": len(ops),
        "one_shot_ops_count": len(os_ops),
        "raw_ndjson_ops_count": len(raw_ops),
    }


def check_negative_and_keys(base_cmd: list[str], ndjson_cmd: list[str], errors: list[str]) -> dict:
    """Test keys map resolution, malformed inputs, strict bools, and pre-guard validation."""
    tests: list[tuple[str, bool]] = []

    # 1. Valid keys map resolution in one-shot + raw mode (B03) + direct hmac_sha256 test
    import hmac as _hmac
    dummy_pk = "00" * 48
    dummy_sig = "ff" + ("00" * 10)
    kmap = {"k1": {"pubkey": dummy_pk, "sf_structure": "0001"}}
    r_ok = run_one_shot(base_cmd, {
        "format": "shrincs-vector/1",
        "keys": kmap,
        "vector": {
            "id": "keys-res-ok",
            "op": "shrincs_verify",
            "input": {"key": "k1", "message": "aa", "signature": dummy_sig, "ctx": ""},
            "expected": {"valid": False},
        },
    })
    ok_k1 = r_ok.get("status") == "pass"
    tests.append(("keys_map_one_shot_resolve", ok_k1))
    if not ok_k1:
        errors.append(f"positive test keys_map_one_shot_resolve failed: {r_ok}")

    r_raw = run_ndjson(ndjson_cmd, [
        {"op": "shrincs_sf_leaf_select", "keys": kmap, "input": {"key_id": "k1", "state_ctr": 0}},
    ])[0]
    ok_kraw = r_raw.get("status") == "ok" and r_raw["value"] == {"leaf_index": "1", "leaf_height": 254}
    tests.append(("keys_map_raw_resolve", ok_kraw))
    if not ok_kraw:
        errors.append(f"positive test keys_map_raw_resolve failed: {r_raw}")

    hmac_key = bytes.fromhex("0b" * 20)
    hmac_msg = b"Hi There"
    hmac_want = _hmac.new(hmac_key, hmac_msg, hashlib.sha256).hexdigest()
    r_hmac_raw = run_ndjson(ndjson_cmd, [
        {"op": "hmac_sha256", "keys": kmap, "input": {"key": hmac_key.hex(), "message": hmac_msg.hex()}},
    ])[0]
    ok_hmac_raw = r_hmac_raw.get("status") == "ok" and r_hmac_raw.get("value") == hmac_want
    tests.append(("hmac_literal_key_raw_with_keys_map", ok_hmac_raw))
    if not ok_hmac_raw:
        errors.append(f"positive test hmac_literal_key_raw_with_keys_map failed: {r_hmac_raw}")

    r_hmac_os = run_one_shot(base_cmd, {
        "format": "shrincs-vector/1",
        "keys": kmap,
        "vector": {
            "id": "hmac-kat-rfc4231",
            "op": "hmac_sha256",
            "input": {"key": hmac_key.hex(), "message": hmac_msg.hex()},
            "expected": {"output": hmac_want},
        },
    })
    ok_hmac_os = r_hmac_os.get("status") == "pass" and r_hmac_os.get("category") == "exact_match"
    tests.append(("hmac_literal_key_one_shot_with_keys_map", ok_hmac_os))
    if not ok_hmac_os:
        errors.append(f"positive test hmac_literal_key_one_shot_with_keys_map failed: {r_hmac_os}")

    # 2. Negative tests
    neg_raw_bytes = [
        b"{not valid json",
        json.dumps({"format": "wrong/0", "vector": {"id": "x", "op": "sha256", "input": {"message": ""}, "expected": {"output": ""}}}).encode(),
        json.dumps({"op": "NO_SUCH_OP", "input": {}}).encode(),
        json.dumps({"format": "shrincs-vector/1", "vector": {"id": "c", "op": "sha256", "function": "base_2b", "input": {}, "expected": {}}}).encode(),
        json.dumps({"op": "sha256", "input": {"message": "abc"}}).encode(),  # odd hex
        json.dumps({"op": "adrs_wots_c_prf", "input": {"node_height": 256, "node_index": 0, "tree_balanced": True, "tree_depth": 1, "chain_index": 0}}).encode(),
        json.dumps({"op": "shrincs_sf_leaf_select", "input": {"sf_structure": "0001", "state_ctr": -1}}).encode(),
        json.dumps({"format": "shrincs-vector/1", "keys": "not-an-object", "vector": {"id": "k", "op": "sha256", "input": {"message": ""}, "expected": {"output": ""}}}).encode(),
        json.dumps({"format": "shrincs-vector/1", "keys": {"": {"pubkey": dummy_pk}}, "vector": {"id": "k", "op": "sha256", "input": {"message": ""}, "expected": {"output": ""}}}).encode(),
        json.dumps({"format": "shrincs-vector/1", "keys": {"k1": {"pubkey": "zz"}}, "vector": {"id": "k", "op": "sha256", "input": {"message": ""}, "expected": {"output": ""}}}).encode(),
        json.dumps({"format": "shrincs-vector/1", "keys": {}, "vector": {"id": "k", "op": "shrincs_verify", "input": {"key": "missing", "message": "", "signature": "", "ctx": ""}, "expected": {"valid": False}}}).encode(),
        # B08: invalid inputs on balanced depth > 64 MUST fail validation before resource guard / deferral!
        json.dumps({"format": "shrincs-vector/1", "vector": {"id": "bad-guard-seed", "op": "shrincs_keygen", "input": {"seed": "aa", "sf_structure": "01ff"}, "expected": {"ok": False}}}).encode(),
        json.dumps({"format": "shrincs-vector/1", "vector": {"id": "bad-guard-sf", "op": "shrincs_keygen", "input": {"seed": "00" * 48, "sf_structure": "01ff00"}, "expected": {"ok": False}}}).encode(),
        json.dumps({"format": "shrincs-vector/1", "vector": {"id": "TVS-000055/e2e-keygen-bxmss-d12", "op": "shrincs_keygen", "input": {"seed": "zz", "sf_structure": "010c"}, "expected": {"ok": True}}}).encode(),
        # B06 / H04: malformed boolean expected MUST fail, NOT coerce to false!
        json.dumps({"format": "shrincs-vector/1", "vector": {"id": "bad-bool", "op": "shrincs_verify", "input": {"message": "", "signature": "", "ctx": "", "pubkey": dummy_pk}, "expected": {"valid": "false"}}}).encode(),
        json.dumps({"format": "shrincs-vector/1", "vector": {"id": "bad-rec-bool", "op": "wots_c_pubkey_from_sig", "input": {"digest": "00" * 32, "pk_seed": "00" * 16, "node_height": 0, "node_index": 0, "signature": "00" * 514}, "expected": {"accepted": "yes"}}}).encode(),
        # B06: matches_pk=false without expected_pk MUST fail, NOT pass vacuously!
        json.dumps({"format": "shrincs-vector/1", "vector": {"id": "vac-nomatch", "op": "wots_c_pubkey_from_sig", "input": {"digest": "00" * 32, "pk_seed": "00" * 16, "node_height": 0, "node_index": 0, "signature": "00" * 514}, "expected": {"matches_pk": False}}}).encode(),
        # tree_balanced vs tree_shape conflict
        json.dumps({"op": "adrs_wots_c_prf", "input": {"node_height": 0, "node_index": 0, "tree_balanced": True, "tree_shape": 0, "tree_depth": 1, "chain_index": 0}}).encode(),
    ]
    neg_names = [
        "invalid_json", "invalid_format", "invalid_op", "conflicting_op_function",
        "odd_hex", "u8_out_of_range", "negative_state_ctr", "keys_not_object",
        "keys_empty_name", "keys_bad_hex", "unknown_key_ref",
        "pre_guard_bad_seed", "pre_guard_bad_sf_width", "pre_defer_bad_seed",
        "malformed_expected_bool", "malformed_accepted_bool", "vacuous_matches_pk_false",
        "conflicting_shape",
    ]
    neg_resps = [json.loads(b.decode("utf-8")) for b in run_ndjson_raw(ndjson_cmd, neg_raw_bytes)]
    for name, resp in zip(neg_names, neg_resps):
        ok = resp.get("status") in ("error", "fail")
        if name == "pre_guard_bad_seed":
            ok = ok and "wrong_width" in resp.get("detail", "")
        elif name == "pre_guard_bad_sf_width":
            ok = ok and "wrong_width" in resp.get("detail", "")
        elif name == "pre_defer_bad_seed":
            ok = ok and "invalid_hex" in resp.get("detail", "")
        elif name == "u8_out_of_range":
            ok = ok and resp.get("code") == "out_of_range"
        elif name in ("malformed_expected_bool", "malformed_accepted_bool"):
            ok = ok and "invalid_expected" in resp.get("detail", "")
        elif name == "vacuous_matches_pk_false":
            ok = ok and "missing_field" in resp.get("detail", "")
        tests.append((name, ok))
        if not ok:
            errors.append(f"negative test {name!r} failed: {resp}")

    # Strict bool domain check (H04): 2 and 255 -> out_of_domain_bool_shape; 256 -> out_of_range
    ood_reqs = [
        {"op": "adrs_wots_c_prf", "input": {"node_height": 0, "node_index": 0, "tree_shape": 2, "tree_depth": 8, "chain_index": 0}},
        {"op": "adrs_wots_c_prf", "input": {"node_height": 0, "node_index": 0, "tree_shape": 255, "tree_depth": 255, "chain_index": 0}},
        {"op": "structure_shape_boundary", "input": {"tree_shape": 2, "tree_depth": 8}},
        {"op": "structure_shape_boundary", "input": {"tree_shape": 256, "tree_depth": 8}},
    ]
    ood_resps = run_ndjson(ndjson_cmd, ood_reqs)
    ood_ok = (
        ood_resps[0].get("code") == "out_of_domain_bool_shape"
        and ood_resps[1].get("code") == "out_of_domain_bool_shape"
        and ood_resps[2].get("code") == "out_of_domain_bool_shape"
        and ood_resps[3].get("code") == "out_of_range"
    )
    if not ood_ok:
        errors.append(f"out_of_domain_bool_shape / range ordering check failed: {ood_resps}")

    return {
        "total": len(tests),
        "passed": sum(1 for _, ok in tests if ok),
        "failed": [name for name, ok in tests if not ok],
        "out_of_domain_bool_shape_raw_ok": ood_ok,
    }


def check_input_independence(ndjson_cmd: list[str], vectors_root: Path, errors: list[str]) -> dict:
    """H01: Prove mutating `expected` never changes `actual`."""
    picks = [
        ("TVS-000049", 0),
        ("TVS-000050", 0),
        ("TVS-000054", 0),
        ("TVS-000060", 0),
    ]
    orig_reqs: list[dict] = []
    mut_reqs: list[dict] = []
    names: list[str] = []
    for tvs, idx in picks:
        row = load_jsonl(vectors_root / tvs / "vectors.jsonl")[idx]
        names.append(row["id"])
        orig_reqs.append({"format": "shrincs-vector/1", "vector": row, "keys": {}})
        m_row = copy.deepcopy(row)
        exp = m_row["expected"]
        if tvs == "TVS-000050":
            # Mutate the expected signature while keeping wots_pk fixed so we verify
            # pad4_counter is unchanged even as adjudication flips to unexpected_mismatch.
            for k in ("signature_8byte", "signature_8b", "signature_pad8", "signature"):
                if isinstance(exp.get(k), str) and len(exp[k]) >= 2:
                    v = exp[k]
                    exp[k] = ("ff" if v[:2].lower() != "ff" else "00") + v[2:]
        else:
            for k, v in list(exp.items()):
                if isinstance(v, bool):
                    exp[k] = not v
                elif isinstance(v, str) and len(v) >= 2 and all(c in "0123456789abcdefABCDEF" for c in v):
                    exp[k] = ("ff" if v[:2].lower() != "ff" else "00") + v[2:]
        mut_reqs.append({"format": "shrincs-vector/1", "vector": m_row, "keys": {}})

    orig_resps = run_ndjson(ndjson_cmd, orig_reqs)
    mut_resps = run_ndjson(ndjson_cmd, mut_reqs)
    same = []
    for name, o, m in zip(names, orig_resps, mut_resps):
        if name.startswith("TVS-000050/"):
            ok = (
                isinstance(o.get("actual"), dict)
                and isinstance(m.get("actual"), dict)
                and o["actual"].get("pad4_counter") == m["actual"].get("pad4_counter")
                and o.get("detail") == "h_grind_pad_4_vs_8"
                and m.get("detail") == "unexpected_mismatch"
            )
        else:
            ok = ("actual" in o) and (o["actual"] == m.get("actual"))
        same.append(ok)
        if not ok:
            errors.append(f"input independence failed for {name}: orig={o} mut={m}")
    return {"checked": len(names), "ok": all(same), "ids": names}


def check_composite_auth_tamper(ndjson_cmd: list[str], vectors_root: Path, errors: list[str]) -> dict:
    """B01 regression: flipping a trailing auth-path byte or appending bytes on a
    composite stateful sign_verify row MUST return unexpected_mismatch, NOT
    h_grind_pad_4_vs_8."""
    rows = load_jsonl(vectors_root / "TVS-000055" / "vectors.jsonl")
    target = next(r for r in rows if r["id"] == "TVS-000055/e2e-sign-bxmss-d8-ctr255")
    t_flip = copy.deepcopy(target)
    sig_hex = t_flip["expected"]["signature"]
    last_byte = int(sig_hex[-2:], 16) ^ 0x01
    t_flip["expected"]["signature"] = sig_hex[:-2] + f"{last_byte:02x}"
    t_ext = copy.deepcopy(target)
    t_ext["expected"]["signature"] = sig_hex + "00"
    resps = run_ndjson(ndjson_cmd, [
        {"format": "shrincs-vector/1", "vector": t_flip, "keys": {}},
        {"format": "shrincs-vector/1", "vector": t_ext, "keys": {}},
    ])
    ok_flip = resps[0].get("status") == "fail" and resps[0].get("detail") == "unexpected_mismatch"
    ok_ext = resps[1].get("status") == "fail" and resps[1].get("detail") == "unexpected_mismatch"
    if not ok_flip:
        errors.append(f"B01 auth-tail flip test failed: {resps[0]}")
    if not ok_ext:
        errors.append(f"B01 trailing-byte extension test failed: {resps[1]}")
    return {"auth_tail_flip_ok": ok_flip, "trailing_extension_ok": ok_ext, "ok": ok_flip and ok_ext}


def main() -> int:
    ap = argparse.ArgumentParser(description="Replay seven R4 corpora through ADP-000001.")
    ap.add_argument("--adapter", required=True, help="Command prefix to run adapter binary")
    ap.add_argument("--vectors-dir", default="crosstest/vectors", help="Path to crosstest/vectors")
    ap.add_argument("--manifest", default=None, help="Path to manifest.json (defaults to sibling of replay.py)")
    ap.add_argument("--slow", action="store_true", help="Include deferred balanced depth-12 keygen")
    ap.add_argument("--include-sweeps", action="store_true", help="Also replay 1,281 TVS-000060 companion sweep rows")
    ap.add_argument("--check-determinism", action="store_true", help="Replay 20 representative rows twice (raw bytes)")
    ap.add_argument("--per-vector-timeout", type=float, default=180.0, help="Monotonic per-vector deadline in seconds")
    ap.add_argument("--json-out", help="Optional path to write full JSON summary")
    args = ap.parse_args()

    manifest_path = Path(args.manifest) if args.manifest else Path(__file__).with_name("manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    base_cmd = args.adapter.split()
    ndjson_cmd = [*base_cmd, "--ndjson"] + (["--slow"] if args.slow else [])
    vectors_root = Path(args.vectors_dir)

    seen_ids: set[str] = set()
    summary: dict[str, object] = {
        "schema": "shrincs-adp-replay/2",
        "adapter": "ADP-000001",
        "pin": "PIN-R4-libshrincs-full",
        "manifest_schema": manifest.get("schema"),
        "slow": args.slow,
        "include_sweeps": args.include_sweeps,
        "corpora": {},
        "sweeps": {},
        "leaf_select_boundaries": {},
        "consume_boundaries": {},
        "errors": [],
    }
    errors: list[str] = summary["errors"]  # type: ignore[assignment]

    # 1. Capabilities + callable op smoke checks
    summary["capabilities"] = check_capabilities(base_cmd, ndjson_cmd, errors)

    # 2. Verify SHA-256 of ALL 10 corpus files (H07, B04)
    digest_mismatches = []
    for rel, want_sha in sorted(manifest["file_sha256"].items()):
        p = vectors_root / rel
        if not p.exists():
            digest_mismatches.append(f"missing:{rel}")
            continue
        got_sha = sha256_file(p)
        if got_sha != want_sha:
            digest_mismatches.append(f"sha_mismatch:{rel}:{got_sha}!={want_sha}")
    summary["corpus_integrity_ok"] = len(digest_mismatches) == 0
    if digest_mismatches:
        errors.extend(digest_mismatches)

    # 3. Primary 390 rows — strict per-row (status, category, detail) check (B04)
    manifest_rows = manifest["primary_rows"]
    manifest_ids = set(manifest_rows.keys())
    total_counts = Counter()
    det_candidates: list[dict] = []

    for tvs in CORPORA:
        rows = load_jsonl(vectors_root / tvs / "vectors.jsonl")
        if tvs != "TVS-000059":
            det_candidates.extend(rows[:3])
        else:
            # Include fast TVS-000059 rows? Skip heavy bxmss sign in 20-row determinism unless requested.
            pass
        for r in rows:
            vid = r["id"]
            if vid in seen_ids:
                errors.append(f"duplicate vector id: {vid}")
            seen_ids.add(vid)
        reqs = [{"format": "shrincs-vector/1", "vector": r, "keys": {}} for r in rows]
        resps = run_ndjson(ndjson_cmd, reqs, per_vector_timeout=args.per_vector_timeout)
        c = Counter(resp["status"] for resp in resps)
        cats = Counter(resp.get("category", "") for resp in resps)
        details = Counter(resp.get("detail", "") for resp in resps)
        row_mismatches = []
        for r, resp in zip(rows, resps):
            vid = r["id"]
            if vid not in manifest_rows:
                row_mismatches.append({"id": vid, "error": "not_in_manifest"})
                continue
            m = manifest_rows[vid]
            want = m["slow"] if (args.slow and "slow" in m) else m
            got_tuple = (resp.get("status"), resp.get("category", ""), resp.get("detail", ""))
            want_tuple = (want["status"], want["category"], want["detail"])
            if got_tuple != want_tuple:
                row_mismatches.append({"id": vid, "got": list(got_tuple), "want": list(want_tuple)})
        summary["corpora"][tvs] = {  # type: ignore[index]
            "total": len(rows),
            "pass": c["pass"],
            "fail": c["fail"],
            "skip": c["skip"],
            "categories": dict(sorted(cats.items())),
            "details": dict(sorted(details.items())),
        }
        if row_mismatches:
            summary["corpora"][tvs]["row_mismatches"] = row_mismatches[:20]  # type: ignore[index]
            errors.append(f"{tvs}: {len(row_mismatches)} per-row manifest mismatch(es): {row_mismatches[:5]}")
        total_counts.update(c)
        total_counts["total"] += len(rows)

    missing_manifest_ids = sorted(manifest_ids - seen_ids)
    if missing_manifest_ids:
        errors.append(f"manifest rows missing from corpora: {missing_manifest_ids[:10]}")

    summary["primary_totals"] = {
        "total": total_counts["total"],
        "pass": total_counts["pass"],
        "fail": total_counts["fail"],
        "skip": total_counts["skip"],
    }

    # 4. shrincs_sf_leaf_select and shrincs_sf_consume boundary checks (B02)
    ls_reqs = [
        {"op": "shrincs_sf_leaf_select", "input": {"sf_structure": "0000", "state_ctr": 0}},
        {"op": "shrincs_sf_leaf_select", "input": {"sf_structure": "0208", "state_ctr": 0}},
        {"op": "shrincs_sf_leaf_select", "input": {"sf_structure": "0001", "state_ctr": 0}},
        {"op": "shrincs_sf_leaf_select", "input": {"sf_structure": "0001", "state_ctr": 1}},
        {"op": "shrincs_sf_leaf_select", "input": {"sf_structure": "0101", "state_ctr": 1}},
        {"op": "shrincs_sf_leaf_select", "input": {"sf_structure": "0101", "state_ctr": 2}},
    ]
    ls_expected = [
        ("0000_ctr0", {"status": "none"}),
        ("0208_ctr0", {"status": "none"}),
        ("0001_ctr0", {"status": "ok", "value": {"leaf_index": "1", "leaf_height": 254}}),
        ("0001_ctr1", {"status": "ok", "value": {"leaf_index": "0", "leaf_height": 254}}),
        ("0101_ctr1", {"status": "ok", "value": {"leaf_index": "1", "leaf_height": 254}}),
        ("0101_ctr2", {"status": "none"}),
    ]
    for (name, want), got in zip(ls_expected, run_ndjson(ndjson_cmd, ls_reqs)):
        summary["leaf_select_boundaries"][name] = {"got": got, "ok": got == want}  # type: ignore[index]
        if got != want:
            errors.append(f"leaf_select {name}: expected {want}, got {got}")

    consume_reqs = [
        {"op": "shrincs_sf_consume", "input": {"sf_structure": "0001", "state_ctr": 0}},
        {"op": "shrincs_sf_consume", "input": {"sf_structure": "0001", "state_ctr": 1}},
        {"op": "shrincs_sf_consume", "input": {"sf_structure": "0001", "state_ctr": 2}},
        {"op": "shrincs_sf_consume", "input": {"sf_structure": "00ff", "state_ctr": str(U64_MAX)}},
    ]
    consume_expected = [
        ("0001_ctr0", {"status": "ok", "value": {"next_state_ctr": "1", "leaf": {"leaf_index": "1", "leaf_height": 254}}}),
        ("0001_ctr1", {"status": "ok", "value": {"next_state_ctr": None, "leaf": {"leaf_index": "0", "leaf_height": 254}}}),
        ("0001_ctr2", {"status": "ok", "value": {"next_state_ctr": None, "leaf": None}}),
        ("00ff_u64max", {"status": "ok", "value": {"next_state_ctr": None, "leaf": None}}),
    ]
    for (name, want), got in zip(consume_expected, run_ndjson(ndjson_cmd, consume_reqs)):
        summary["consume_boundaries"][name] = {"got": got, "ok": got == want}  # type: ignore[index]
        if got != want:
            errors.append(f"shrincs_sf_consume {name}: expected {want}, got {got}")

    # 5. Negative input-validation tests, keys map, and strict bool/range checks
    summary["validation_and_keys"] = check_negative_and_keys(base_cmd, ndjson_cmd, errors)

    # 6. Input independence (H01) and composite auth-path tamper regression (B01)
    summary["input_independence"] = check_input_independence(ndjson_cmd, vectors_root, errors)
    summary["composite_auth_tamper"] = check_composite_auth_tamper(ndjson_cmd, vectors_root, errors)

    # 7. Companion sweep rows (H07: exact shard counts, unique IDs, pass/exact_match only)
    if args.include_sweeps:
        sweep_total = Counter()
        expected_sweep_counts = manifest["sweep_counts"]
        for tvs, fname in SWEEP_FILES:
            rows = load_jsonl(vectors_root / tvs / fname)
            want_n = expected_sweep_counts[fname]
            if len(rows) != want_n:
                errors.append(f"{tvs}/{fname}: count {len(rows)} != expected {want_n}")
            for r in rows:
                vid = r["id"]
                if vid in seen_ids:
                    errors.append(f"duplicate sweep vector id: {vid}")
                seen_ids.add(vid)
            reqs = [{"format": "shrincs-vector/1", "vector": r, "keys": {}} for r in rows]
            resps = run_ndjson(ndjson_cmd, reqs, per_vector_timeout=args.per_vector_timeout)
            c = Counter(resp["status"] for resp in resps)
            bad = [
                {"id": r["id"], "resp": resp}
                for r, resp in zip(rows, resps)
                if resp.get("status") != "pass" or resp.get("category") != "exact_match"
            ]
            summary["sweeps"][fname] = {"total": len(rows), "pass": c["pass"], "fail": c["fail"], "skip": c["skip"]}  # type: ignore[index]
            sweep_total.update(c)
            sweep_total["total"] += len(rows)
            if bad:
                errors.append(f"{tvs}/{fname}: {len(bad)} non-exact-match sweep rows: {bad[:3]}")
        summary["sweep_totals"] = {
            "total": sweep_total["total"],
            "pass": sweep_total["pass"],
            "fail": sweep_total["fail"],
            "skip": sweep_total["skip"],
        }

    # 8. Raw-bytes determinism check on exactly 20 rows (H10)
    if args.check_determinism:
        extra = load_jsonl(vectors_root / "TVS-000054" / "vectors.jsonl")[3:5]
        det_rows = (det_candidates + extra)[:20]
        if len(det_rows) != 20:
            errors.append(f"determinism test expected 20 rows, got {len(det_rows)}")
        det_raw = [json.dumps({"format": "shrincs-vector/1", "vector": r, "keys": {}}).encode("utf-8") for r in det_rows]
        r1 = run_ndjson_raw(ndjson_cmd, det_raw, per_vector_timeout=args.per_vector_timeout)
        r2 = run_ndjson_raw(ndjson_cmd, det_raw, per_vector_timeout=args.per_vector_timeout)
        det_ok = r1 == r2
        summary["determinism_check_rows"] = len(det_rows)
        summary["determinism_ok"] = det_ok
        if not det_ok:
            errors.append("non-deterministic raw bytes detected across repeated runs")

    out_text = json.dumps(summary, indent=2, sort_keys=True)
    if args.json_out:
        Path(args.json_out).write_text(out_text + "\n", encoding="utf-8")
    print(out_text)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
