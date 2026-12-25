#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""3-lane cross-verifier and independent mutation-range checker for TVS-000073 (TASK-116137).

Distinct observation lanes:
  1. Independent checker (stdlib Python):
     - Recomputes H_msg_sl, fors_digest, all 10 13-bit FORS indices, tree_index,
       and leaf_index from first principles on all 22 valid rows.
     - Verifies exact changed byte ranges and every unaffected byte on all 30
       single-byte mutations (1 changed / 5776 unchanged) and both 208-byte FORS
       auth-path swaps (two transposed 208-byte slices / 5361 unchanged).
  2. PIN-R4-bip-impl (impl/shrincs.py @ aba7b302, Python 3): SIGNER + VERIFIER.
  3. PIN-R4-net-wallet (bdk_shrincs @ 88a2202a, Rust cargo --release --offline): SIGNER + VERIFIER.
  4. PIN-R4-net-node (src/crypto/shrincs.cpp @ d8b78453, C++20 g++ -O2): VERIFY-ONLY.

Zero upstream source is copied or embedded; pinned checkouts are passed via CLI flags.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

N = 16
FORS_DIGEST_SIZE = 17
FORS_HEIGHT = 13
FORS_COUNT = 10
FORS_AUTH_PATH_SIZE = N * FORS_HEIGHT  # 208
STATELESS_SIG_SIZE = 5777

RUST_HARNESS_MAIN = r"""
// SPDX-License-Identifier: MIT
use std::io::{self, BufRead, Write};
use bdk_shrincs::{PublicKey, Structure, keygen, sign, verify};

fn hex_dec(s: &str) -> Vec<u8> {
    if s == "-" { return Vec::new(); }
    assert!(s.len() % 2 == 0);
    (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i+2], 16).unwrap()).collect()
}

fn hex_enc(bytes: &[u8]) -> String {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut out = String::with_capacity(bytes.len() * 2);
    for &b in bytes {
        out.push(HEX[(b >> 4) as usize] as char);
        out.push(HEX[(b & 0x0f) as usize] as char);
    }
    out
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut sk_opt = None;
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() { continue; }
        match parts[0] {
            "KEYGEN" => {
                let seed_v = hex_dec(parts[1]);
                let sf_v = hex_dec(parts[2]);
                let seed: [u8; 48] = seed_v.try_into().unwrap();
                let st = Structure::from_bytes([sf_v[0], sf_v[1]]).unwrap();
                let (sk, pk) = keygen(&seed, st).unwrap();
                writeln!(out, "PUBKEY {}", hex_enc(pk.as_bytes())).unwrap();
                sk_opt = Some(sk);
            }
            "SIGN_STATELESS" => {
                let id = parts[1];
                let msg = hex_dec(parts[2]);
                let ctx = hex_dec(parts[3]);
                let sk = sk_opt.as_ref().expect("KEYGEN must precede SIGN_STATELESS");
                let sig = sign(&msg, &ctx, sk, None, None).unwrap();
                writeln!(out, "SIG {} {}", id, hex_enc(&sig)).unwrap();
            }
            "VERIFY" => {
                let id = parts[1];
                let msg = hex_dec(parts[2]);
                let sig = hex_dec(parts[3]);
                let ctx = hex_dec(parts[4]);
                let pk_v = hex_dec(parts[5]);
                let pk = PublicKey::from_slice(&pk_v).unwrap();
                let ok = verify(&msg, &sig, &ctx, &pk);
                writeln!(out, "VER {} {}", id, if ok { "VALID" } else { "INVALID" }).unwrap();
            }
            other => panic!("unknown cmd {}", other),
        }
    }
    out.flush().unwrap();
}
"""

CPP_HARNESS_SRC = r"""
// SPDX-License-Identifier: MIT
#include <crypto/shrincs.h>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

static std::vector<unsigned char> hex_dec(const std::string& h) {
    if (h == "-") return {};
    std::vector<unsigned char> out;
    out.reserve(h.size() / 2);
    for (size_t i = 0; i + 1 < h.size(); i += 2) {
        out.push_back(static_cast<unsigned char>(std::stoul(h.substr(i, 2), nullptr, 16)));
    }
    return out;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        std::istringstream iss(line);
        std::string cmd, id, msg_h, sig_h, ctx_h, pk_h;
        iss >> cmd >> id >> msg_h >> sig_h >> ctx_h >> pk_h;
        if (cmd == "VERIFY") {
            auto msg = hex_dec(msg_h);
            auto sig = hex_dec(sig_h);
            auto ctx = hex_dec(ctx_h);
            auto pk = hex_dec(pk_h);
            bool ok = shrincs::Verify(msg, sig, ctx, pk);
            std::cout << "VER " << id << " " << (ok ? "VALID" : "INVALID") << "\n";
        }
    }
    return 0;
}
"""


def base_2b_independent(data: bytes, b: int, out_len: int) -> list[int]:
    bitstr = "".join(f"{byte:08b}" for byte in data)
    return [int(bitstr[i * b : (i + 1) * b], 2) for i in range(out_len)]


def independent_check(key_row: dict[str, Any], vectors: list[dict[str, Any]]) -> dict[str, Any]:
    pubkey = bytes.fromhex(key_row["pubkey"])
    pk_seed, sl_root, sf_root = pubkey[:N], pubkey[N : 2 * N], pubkey[2 * N : 3 * N]

    by_id = {v["id"]: v for v in vectors}
    boundary_seen: dict[int, set[int]] = {t: set() for t in range(FORS_COUNT)}
    valid_checked = 0
    mut1_checked = 0
    swap208_checked = 0

    for v in vectors:
        inp = v["input"]
        exp = v["expected"]
        cls = v["class"]
        sig = bytes.fromhex(inp["signature"])
        msg = bytes.fromhex(inp["message"])
        ctx = bytes.fromhex(inp["ctx"])
        assert len(sig) == STATELESS_SIG_SIZE
        assert inp["pubkey"] == key_row["pubkey"]

        if exp["valid"]:
            valid_checked += 1
            assert sig[0] == 255
            r = sig[1 : 1 + N]
            bound = b"\x00" + bytes([len(ctx)]) + ctx + sf_root + msg
            inner = hashlib.sha256(r + pk_seed + sl_root + bound).digest()
            full_digest = hashlib.sha256(r + pk_seed + inner + bytes(4)).digest()
            fors_digest = full_digest[:FORS_DIGEST_SIZE]
            fors_indices = base_2b_independent(fors_digest, FORS_HEIGHT, FORS_COUNT)
            tree_index = int.from_bytes(full_digest[17:22], "big") % (1 << 36)
            leaf_index = int.from_bytes(full_digest[22:24], "big") % 512
            assert r.hex() == exp["r"]
            assert full_digest.hex() == exp["h_msg_sl"]
            assert fors_digest.hex() == exp["fors_digest"]
            assert fors_indices == exp["fors_indices"]
            assert tree_index == exp["tree_index"]
            assert leaf_index == exp["leaf_index"]
            if cls == "fors-boundary":
                t = exp["target_tree"]
                ti = exp["target_index"]
                assert fors_indices[t] == ti
                boundary_seen[t].add(ti)
        else:
            base = by_id[v["base_vector_id"]]
            base_sig = bytes.fromhex(base["input"]["signature"])
            mut = v["mutation"]
            ranges = mut["changed_ranges"]
            if mut["kind"] == "single_byte_xor":
                mut1_checked += 1
                diffs = [i for i in range(STATELESS_SIG_SIZE) if base_sig[i] != sig[i]]
                assert diffs == [mut["offset"]], f"Single-byte diff mismatch on {v['id']}: {diffs}"
                assert (base_sig[mut["offset"]] ^ sig[mut["offset"]]) == mut["xor_mask"]
                assert ranges == [[mut["offset"], mut["offset"] + 1]]
                assert mut["changed_byte_count"] == 1
                assert mut["unchanged_byte_count"] == STATELESS_SIG_SIZE - 1
            elif mut["kind"] == "swap_fors_auth_paths":
                swap208_checked += 1
                assert len(ranges) == 2
                (a0, a1), (b0, b1) = ranges
                assert (a1 - a0) == FORS_AUTH_PATH_SIZE and (b1 - b0) == FORS_AUTH_PATH_SIZE
                assert sig[a0:a1] == base_sig[b0:b1], f"Range A not swapped from B on {v['id']}"
                assert sig[b0:b1] == base_sig[a0:a1], f"Range B not swapped from A on {v['id']}"
                assert sig[a0:a1] != base_sig[a0:a1], f"Trivial identical swap on {v['id']}"
                in_swap = set(range(a0, a1)) | set(range(b0, b1))
                unchanged = 0
                for i in range(STATELESS_SIG_SIZE):
                    if i not in in_swap:
                        assert sig[i] == base_sig[i], f"Unexpected byte change at unaffected offset {i}"
                        unchanged += 1
                assert unchanged == STATELESS_SIG_SIZE - 2 * FORS_AUTH_PATH_SIZE
                assert unchanged == mut["unchanged_byte_count"]
            else:
                raise ValueError(f"Unknown mutation kind {mut['kind']}")

    for t in range(FORS_COUNT):
        assert boundary_seen[t] == {0, 8191}, f"Missing boundary on tree {t}: {boundary_seen[t]}"

    return {
        "valid_digest_index_checked": valid_checked,
        "all_10_trees_0_and_8191_covered": True,
        "single_byte_mutations_verified": mut1_checked,
        "swap_208byte_mutations_verified": swap208_checked,
        "swap_unchanged_bytes_verified_each": STATELESS_SIG_SIZE - 2 * FORS_AUTH_PATH_SIZE,
    }


def run_python_lane(bip_impl_path: Path, key_row: dict[str, Any], vectors: list[dict[str, Any]]) -> dict[str, Any]:
    spec = importlib.util.spec_from_file_location("shrincs_bip_ref", bip_impl_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    seed = bytes.fromhex(key_row["seed"])
    sf_struct = bytes.fromhex(key_row["sf_structure"])
    sk, pk = mod.shrincs_keygen(seed, sf_struct)
    assert pk.hex() == key_row["pubkey"]

    log_lines = [f"PUBKEY {pk.hex()}"]
    signed_exact = 0
    ver_valid = 0
    ver_invalid = 0
    for v in vectors:
        inp = v["input"]
        exp = v["expected"]
        msg = bytes.fromhex(inp["message"])
        ctx = bytes.fromhex(inp["ctx"])
        sig = bytes.fromhex(inp["signature"])
        if exp["valid"]:
            ref_sig = mod.shrincs_sign(msg, ctx, sk, None, None)
            assert ref_sig == sig, f"Python reference signature mismatch on {v['id']}"
            signed_exact += 1
            log_lines.append(f"SIG {v['id']} {hashlib.sha256(ref_sig).hexdigest()}")
        ok = mod.shrincs_verify(msg, sig, ctx, pk)
        assert bool(ok) == bool(exp["valid"]), f"Python verify mismatch on {v['id']}"
        if ok:
            ver_valid += 1
        else:
            ver_invalid += 1
        log_lines.append(f"VER {v['id']} {'VALID' if ok else 'INVALID'}")

    raw_log = ("\n".join(log_lines) + "\n").encode("utf-8")
    return {
        "role": "signer+verifier",
        "pubkey_match": True,
        "signed_byte_equal": signed_exact,
        "verified_valid": ver_valid,
        "verified_invalid": ver_invalid,
        "raw_log_sha256": hashlib.sha256(raw_log).hexdigest(),
        "raw_log_lines": len(log_lines),
    }


def run_rust_wallet_lane(bdk_shrincs_dir: Path, key_row: dict[str, Any], vectors: list[dict[str, Any]], work: Path) -> dict[str, Any]:
    crate_dir = work / "rust_harness"
    (crate_dir / "src").mkdir(parents=True, exist_ok=True)
    cargo_toml = f"""[package]
name = "tvs73_wallet_harness"
version = "0.1.0"
edition = "2021"

[dependencies]
bdk_shrincs = {{ path = "{bdk_shrincs_dir.resolve()}" }}
"""
    (crate_dir / "Cargo.toml").write_text(cargo_toml, encoding="utf-8")
    (crate_dir / "src" / "main.rs").write_text(RUST_HARNESS_MAIN, encoding="utf-8")
    # Reuse pinned Cargo.lock from bdk-dev workspace if present, and build strictly --offline!
    bdk_lock = bdk_shrincs_dir.parent.parent / "Cargo.lock"
    if bdk_lock.is_file():
        (crate_dir / "Cargo.lock").write_bytes(bdk_lock.read_bytes())

    build = subprocess.run(
        ["cargo", "build", "--release", "--offline"],
        cwd=str(crate_dir),
        capture_output=True,
        text=True,
    )
    assert build.returncode == 0, f"Rust offline build failed:\n{build.stderr}"
    exe = crate_dir / "target" / "release" / "tvs73_wallet_harness"

    cmds = [f"KEYGEN {key_row['seed']} {key_row['sf_structure']}"]
    expected_sigs: dict[str, str] = {}
    expected_vers: dict[str, bool] = {}
    for v in vectors:
        inp = v["input"]
        exp = v["expected"]
        mh = inp["message"] or "-"
        ch = inp["ctx"] or "-"
        if exp["valid"]:
            cmds.append(f"SIGN_STATELESS {v['id']} {mh} {ch}")
            expected_sigs[v["id"]] = inp["signature"]
        cmds.append(f"VERIFY {v['id']} {mh} {inp['signature']} {ch} {inp['pubkey']}")
        expected_vers[v["id"]] = bool(exp["valid"])

    run = subprocess.run([str(exe)], input="\n".join(cmds) + "\n", capture_output=True, text=True)
    assert run.returncode == 0, f"Rust harness failed: {run.stderr}"

    signed_exact = 0
    ver_valid = 0
    ver_invalid = 0
    pk_ok = False
    for line in run.stdout.splitlines():
        parts = line.split()
        if parts[0] == "PUBKEY":
            assert parts[1] == key_row["pubkey"], "Wallet pubkey mismatch!"
            pk_ok = True
        elif parts[0] == "SIG":
            vid, sig_h = parts[1], parts[2]
            assert sig_h == expected_sigs[vid], f"Wallet signature mismatch on {vid}!"
            signed_exact += 1
        elif parts[0] == "VER":
            vid, st = parts[1], parts[2]
            want = "VALID" if expected_vers[vid] else "INVALID"
            assert st == want, f"Wallet verify mismatch on {vid}: got {st}, want {want}"
            if st == "VALID":
                ver_valid += 1
            else:
                ver_invalid += 1
    assert pk_ok and signed_exact == len(expected_sigs) and (ver_valid + ver_invalid) == len(vectors)

    raw_bytes = run.stdout.encode("utf-8")
    return {
        "role": "signer+verifier",
        "build_mode": "cargo build --release --offline",
        "pubkey_match": True,
        "signed_byte_equal": signed_exact,
        "verified_valid": ver_valid,
        "verified_invalid": ver_invalid,
        "raw_stdout_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "raw_stdout_bytes": len(raw_bytes),
    }


def run_cpp_node_lane(bdev_dir: Path, vectors: list[dict[str, Any]], work: Path) -> dict[str, Any]:
    cpp_file = work / "node_harness.cpp"
    cpp_file.write_text(CPP_HARNESS_SRC, encoding="utf-8")
    exe = work / "node_harness"
    cmd = [
        "g++", "-std=c++20", "-O2",
        f"-I{bdev_dir}/src",
        str(cpp_file),
        str(bdev_dir / "src" / "crypto" / "shrincs.cpp"),
        str(bdev_dir / "src" / "crypto" / "sha256.cpp"),
        str(bdev_dir / "src" / "crypto" / "sha256_sse4.cpp"),
        "-o", str(exe),
    ]
    b = subprocess.run(cmd, capture_output=True, text=True)
    assert b.returncode == 0, f"C++20 node build failed: {b.stderr}"

    cmds = []
    expected_vers: dict[str, bool] = {}
    for v in vectors:
        inp = v["input"]
        mh = inp["message"] or "-"
        ch = inp["ctx"] or "-"
        cmds.append(f"VERIFY {v['id']} {mh} {inp['signature']} {ch} {inp['pubkey']}")
        expected_vers[v["id"]] = bool(v["expected"]["valid"])

    run = subprocess.run([str(exe)], input="\n".join(cmds) + "\n", capture_output=True, text=True)
    assert run.returncode == 0, f"C++20 node harness failed: {run.stderr}"

    ver_valid = 0
    ver_invalid = 0
    for line in run.stdout.splitlines():
        _, vid, st = line.split()
        want = "VALID" if expected_vers[vid] else "INVALID"
        assert st == want, f"Node verify mismatch on {vid}: got {st}, want {want}"
        if st == "VALID":
            ver_valid += 1
        else:
            ver_invalid += 1
    assert (ver_valid + ver_invalid) == len(vectors)

    raw_bytes = run.stdout.encode("utf-8")
    return {
        "role": "verify-only",
        "build_mode": "g++ -std=c++20 -O2",
        "verified_valid": ver_valid,
        "verified_invalid": ver_invalid,
        "raw_stdout_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "raw_stdout_bytes": len(raw_bytes),
    }


def tool_version(cmd: list[str]) -> str:
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.splitlines()[0].strip()


def main() -> int:
    ap = argparse.ArgumentParser(description="3-lane cross-verifier for TVS-000073 (TASK-116137).")
    ap.add_argument("--vectors", required=True)
    ap.add_argument("--bip-impl", required=True)
    ap.add_argument("--bdk-shrincs", required=True)
    ap.add_argument("--bitcoin-dev", required=True)
    ap.add_argument("--report", required=True)
    args = ap.parse_args()

    vp = Path(args.vectors)
    vfiles = ([vp / "vectors.jsonl"] + sorted(vp.glob("vectors-*.jsonl"))) if vp.is_dir() else [vp]
    raw_lines = [
        json.loads(l)
        for vf in vfiles
        for l in vf.read_text(encoding="utf-8").splitlines()
        if l.strip()
    ]
    key_rows = [r for r in raw_lines if r.get("kind") == "key"]
    vectors = [r for r in raw_lines if r.get("kind") != "key"]
    assert len(key_rows) == 1 and len(vectors) == 54
    key_row = key_rows[0]

    ind = independent_check(key_row, vectors)
    print("INDEPENDENT CHECK:", json.dumps(ind))

    py_res = run_python_lane(Path(args.bip_impl), key_row, vectors)
    print("PYTHON PIN-R4-bip-impl:", json.dumps(py_res))

    with tempfile.TemporaryDirectory(prefix="tvs73_") as tmp:
        work = Path(tmp)
        rs_res = run_rust_wallet_lane(Path(args.bdk_shrincs), key_row, vectors, work)
        print("RUST PIN-R4-net-wallet:", json.dumps(rs_res))

        cpp_res = run_cpp_node_lane(Path(args.bitcoin_dev), vectors, work)
        print("C++20 PIN-R4-net-node:", json.dumps(cpp_res))

    report = {
        "tvs_id": "TVS-000073",
        "task_id": "TASK-116137",
        "shard_sha256": {vf.name: hashlib.sha256(vf.read_bytes()).hexdigest() for vf in vfiles},
        "vector_count": len(vectors),
        "key_count": len(key_rows),
        "toolchains": {
            "python3": tool_version(["python3", "--version"]),
            "rustc": tool_version(["rustc", "--version"]),
            "cargo": tool_version(["cargo", "--version"]),
            "g++": tool_version(["g++", "--version"]),
        },
        "lanes": {
            "independent_checker": ind,
            "PIN-R4-bip-impl@aba7b302": py_res,
            "PIN-R4-net-wallet@88a2202a": rs_res,
            "PIN-R4-net-node@d8b78453": cpp_res,
        },
    }
    out_p = Path(args.report)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"\nALL 3 LANES + INDEPENDENT CHECK PASSED! Provenance: {out_p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
