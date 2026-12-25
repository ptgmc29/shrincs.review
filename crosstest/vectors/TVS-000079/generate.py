#!/usr/bin/env python3
"""Clean-room MIT generator for TVS-000079 (TASK-045416).

Treats PIN-R4-net-node's functional-test SHRINCS signer
(`test/functional/test_framework/crypto/shrincs.py`, copied from
`SHRINCS/shrincs-bip@f6ec72b`, wrapped by `test_framework/p2mr.py` `ShrincsKey`
and exercised by `feature_p2mr.py`) as an implementation under test at R4,
comparing it byte-for-byte against PIN-R4-bip-impl (`impl/shrincs.py@aba7b30`)
and verifying every produced signature across all four R4 verifiers:
  1. `node_py`     : PIN-R4-net-node test_framework/crypto/shrincs.py (d8b78453)
  2. `bip_py`      : PIN-R4-bip-impl impl/shrincs.py (aba7b302)
  3. `node_cpp`    : PIN-R4-net-node src/crypto/shrincs.cpp (d8b78453)
  4. `wallet_rust` : PIN-R4-net-wallet crates/shrincs (88a2202a)

MIT License (original project vectors; zero upstream V-up rows).
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

TVS_ID = "TVS-000079"
FORMAT = "shrincs-vector/1"

COMMIT_D0_KEYGEN = "8bf70520c7bbcffe1d2389eea676dfe20eb0fa57"
COMMIT_D0_SIGN = "cd74f2443da9898f4af50b6cb130779c42cd5a08"
COMMIT_CTX_255 = "7d3a9fd9c1c52cf7f751fee13032491b8f95b427"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"failed to load module {name} from {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def seed48(label: str) -> bytes:
    """Deterministic 48-byte seed via SHA-384 (matching ShrincsKey's sha384 derivation)."""
    return hashlib.sha384(label.encode("ascii")).digest()


def seed48_raw(raw: bytes) -> bytes:
    """Exact ShrincsKey(seed) derivation from test_framework/p2mr.py:82."""
    return hashlib.sha384(raw).digest()


def msg32(label: str) -> bytes:
    return hashlib.sha256(f"{TVS_ID}/msg/{label}".encode("ascii")).digest()


def opt_rand16(label: str) -> bytes:
    return hashlib.sha256(f"{TVS_ID}/opt_rand/{label}".encode("ascii")).digest()[:16]


def ctx_bytes(length: int, tag: int = 0xA5) -> bytes:
    return bytes(((i * 31 + tag) & 0xFF) for i in range(length))


class ExternalVerifier:
    def __init__(self, binary: Path):
        self.binary = binary
        self.proc = subprocess.Popen(
            [str(binary)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def verify(self, msg: bytes, sig: bytes, ctx: bytes, pk: bytes) -> bool:
        assert self.proc.stdin is not None and self.proc.stdout is not None
        line = f"{msg.hex()}\t{sig.hex()}\t{ctx.hex()}\t{pk.hex()}\n"
        self.proc.stdin.write(line)
        self.proc.stdin.flush()
        resp = self.proc.stdout.readline().strip()
        if resp == "1":
            return True
        if resp == "0":
            return False
        raise RuntimeError(f"{self.binary} returned unexpected response: {resp!r}")

    def close(self) -> None:
        if self.proc.stdin:
            self.proc.stdin.close()
        self.proc.wait(timeout=10)


def run_py_keygen(mod: Any, seed: bytes, sf_structure: bytes) -> dict[str, Any]:
    try:
        res = mod.shrincs_keygen(seed, sf_structure)
    except Exception as exc:
        return {"ok": False, "exception": type(exc).__name__, "detail": str(exc)}
    if isinstance(res, mod.Err):
        return {"ok": False, "error": type(res.error).__name__}
    sk, pk = res
    return {"ok": True, "seckey": sk.hex(), "pubkey": pk.hex()}


def run_py_sign(
    mod: Any,
    message: bytes,
    ctx: bytes,
    seckey: bytes,
    state_ctr: int | None,
    opt_rand: bytes | None,
) -> dict[str, Any]:
    try:
        res = mod.shrincs_sign(message, ctx, seckey, state_ctr, opt_rand)
    except Exception as exc:
        return {"ok": False, "exception": type(exc).__name__, "detail": str(exc)}
    if isinstance(res, mod.Err):
        return {"ok": False, "error": type(res.error).__name__}
    return {
        "ok": True,
        "signature": res.hex(),
        "signature_sha256": hashlib.sha256(res).hexdigest(),
        "signature_len": len(res),
        "indicator": res[0],
    }


def run_py_verify(
    mod: Any, message: bytes, sig: bytes, ctx: bytes, pk: bytes
) -> bool | dict[str, str]:
    try:
        return bool(mod.shrincs_verify(message, sig, ctx, pk))
    except Exception as exc:
        return {"exception": type(exc).__name__, "detail": str(exc)}


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate and 4-way verify TVS-000079 vectors.")
    ap.add_argument(
        "--node-repo",
        type=Path,
        default=Path(os.environ.get("SHRINCS_NODE_REPO", "/tmp/src/bitcoin-dev")),
    )
    ap.add_argument(
        "--bip-repo",
        type=Path,
        default=Path(os.environ.get("SHRINCS_BIP_REPO", "/tmp/src/shrincs-bip")),
    )
    ap.add_argument(
        "--cpp-bin",
        type=Path,
        default=Path(os.environ.get("SHRINCS_CPP_BIN", "/tmp/tvs79_cpp/verify_cli")),
    )
    ap.add_argument(
        "--rust-bin",
        type=Path,
        default=Path(
            os.environ.get(
                "SHRINCS_RUST_BIN",
                "/tmp/tvs79_rust/target/release/tvs79_rust_verify",
            )
        ),
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=Path("/tmp/tvs79_vectors.jsonl"),
    )
    args = ap.parse_args()

    t0 = time.monotonic()
    node_py = load_module(
        "node_shrincs",
        args.node_repo / "test/functional/test_framework/crypto/shrincs.py",
    )
    bip_py = load_module(
        "bip_shrincs",
        args.bip_repo / "impl/shrincs.py",
    )
    cpp_ver = ExternalVerifier(args.cpp_bin)
    rust_ver = ExternalVerifier(args.rust_bin)

    rows: list[dict[str, Any]] = []
    keys: dict[str, dict[str, bytes]] = {}
    cached_sigs: dict[str, dict[str, Any]] = {}

    def verify_all(msg: bytes, sig: bytes, ctx: bytes, pk: bytes) -> dict[str, Any]:
        return {
            "node_py": run_py_verify(node_py, msg, sig, ctx, pk),
            "bip_py": run_py_verify(bip_py, msg, sig, ctx, pk),
            "node_cpp": cpp_ver.verify(msg, sig, ctx, pk),
            "wallet_rust": rust_ver.verify(msg, sig, ctx, pk),
        }

    def add_keygen_row(
        vid: str,
        category: str,
        seed: bytes,
        sf_structure: bytes,
        purpose: str,
        store_as: str | None = None,
        expected_diff_class: str = "equal",
        spec_commit: str | None = None,
        reason: str = "byte-identical across f6ec72b and aba7b30",
        negative: bool = False,
    ) -> None:
        r_node = run_py_keygen(node_py, seed, sf_structure)
        r_bip = run_py_keygen(bip_py, seed, sf_structure)

        if r_node["ok"] and r_bip["ok"]:
            byte_equal = (
                r_node["seckey"] == r_bip["seckey"]
                and r_node["pubkey"] == r_bip["pubkey"]
            )
        elif (not r_node["ok"]) and (not r_bip["ok"]):
            byte_equal = r_node == r_bip
        else:
            byte_equal = False

        if expected_diff_class == "equal":
            assert byte_equal, f"UNEXPECTED DIFF on {vid}: node={r_node} bip={r_bip}"
        else:
            assert not byte_equal, f"EXPECTED DIFF on {vid} did not occur!"

        if store_as is not None:
            src = r_bip if r_bip["ok"] else r_node
            assert src["ok"], f"Cannot store failed keygen {store_as}"
            keys[store_as] = {
                "seed": seed,
                "sf_structure": sf_structure,
                "seckey": bytes.fromhex(src["seckey"]),
                "pubkey": bytes.fromhex(src["pubkey"]),
            }

        row: dict[str, Any] = {
            "format": FORMAT,
            "id": f"{TVS_ID}/{vid}",
            "op": "shrincs_keygen",
            "category": category,
            "purpose": purpose,
            "input": {
                "seed": seed.hex(),
                "sf_structure": sf_structure.hex(),
            },
            "expected": r_bip,
            "observed": {
                "node_py_f6ec72b": r_node,
                "bip_py_aba7b30": r_bip,
                "byte_equal": byte_equal,
                "verifiers": {
                    "node_py": "n/a (keygen)",
                    "bip_py": "n/a (keygen)",
                    "node_cpp": "verify-only",
                    "wallet_rust": "verify-only",
                },
            },
            "diff": {
                "class": expected_diff_class,
                "spec_commit": spec_commit,
                "reason": reason,
            },
        }
        if negative:
            row["negative"] = True
        rows.append(row)

    def add_sign_verify_row(
        vid: str,
        category: str,
        key_name: str,
        state_ctr: int | None,
        ctx: bytes,
        opt_rand: bytes | None,
        purpose: str,
        store_sig_as: str | None = None,
        expected_diff_class: str = "equal",
        spec_commit: str | None = None,
        reason: str = "byte-identical across f6ec72b and aba7b30",
        negative: bool = False,
    ) -> None:
        k = keys[key_name]
        m = msg32(vid)
        r_node = run_py_sign(node_py, m, ctx, k["seckey"], state_ctr, opt_rand)
        r_bip = run_py_sign(bip_py, m, ctx, k["seckey"], state_ctr, opt_rand)

        if r_node["ok"] and r_bip["ok"]:
            byte_equal = r_node["signature"] == r_bip["signature"]
        elif (not r_node["ok"]) and (not r_bip["ok"]):
            byte_equal = r_node == r_bip
        else:
            byte_equal = False

        if expected_diff_class == "equal":
            assert byte_equal, f"UNEXPECTED DIFF on {vid}: node={r_node} bip={r_bip}"
            assert r_bip["ok"], f"UNEXPECTED SIGN ERROR on {vid}: {r_bip}"
            sig_bytes = bytes.fromhex(r_bip["signature"])
            verdicts = verify_all(m, sig_bytes, ctx, k["pubkey"])
            assert verdicts == {
                "node_py": True,
                "bip_py": True,
                "node_cpp": True,
                "wallet_rust": True,
            }, f"VERIFIER MISMATCH on {vid}: {verdicts}"
            if store_sig_as is not None:
                cached_sigs[store_sig_as] = {
                    "message": m,
                    "ctx": ctx,
                    "pubkey": k["pubkey"],
                    "signature": sig_bytes,
                }
            expected_obj: dict[str, Any] = {
                "ok": True,
                "indicator": r_bip["indicator"],
                "signature_len": r_bip["signature_len"],
                "signature_sha256": r_bip["signature_sha256"],
                "signature": r_bip["signature"],
                "valid": True,
            }
            obs_node: dict[str, Any] = {
                "ok": True,
                "indicator": r_node["indicator"],
                "signature_len": r_node["signature_len"],
                "signature_sha256": r_node["signature_sha256"],
                "matches_expected_bytes": True,
            }
            obs_bip: dict[str, Any] = {
                "ok": True,
                "indicator": r_bip["indicator"],
                "signature_len": r_bip["signature_len"],
                "signature_sha256": r_bip["signature_sha256"],
                "matches_expected_bytes": True,
            }
        else:
            assert not byte_equal, f"EXPECTED DIFF on {vid} did not occur!"
            if r_node["ok"]:
                # e.g., depth=0 where node_py produces a stateless sig and bip_py errors
                sig_bytes = bytes.fromhex(r_node["signature"])
                verdicts = verify_all(m, sig_bytes, ctx, k["pubkey"])
                assert verdicts == {
                    "node_py": True,
                    "bip_py": True,
                    "node_cpp": True,
                    "wallet_rust": True,
                }, f"UNEXPECTED VERIFIER RESULT on depth-0 stateless sig {vid}: {verdicts}"
            else:
                verdicts = {
                    "node_py": "n/a (sign failed)",
                    "bip_py": "n/a (sign failed)",
                    "node_cpp": "n/a (sign failed)",
                    "wallet_rust": "n/a (sign failed)",
                }
            expected_obj = dict(r_bip)
            obs_node = r_node
            obs_bip = r_bip

        row: dict[str, Any] = {
            "format": FORMAT,
            "id": f"{TVS_ID}/{vid}",
            "op": "shrincs_sign_verify",
            "category": category,
            "purpose": purpose,
            "input": {
                "key_ref": key_name,
                "sf_structure": k["sf_structure"].hex(),
                "seckey": k["seckey"].hex(),
                "pubkey": k["pubkey"].hex(),
                "message": m.hex(),
                "ctx": ctx.hex(),
                "state_ctr": state_ctr,
                "opt_rand": opt_rand.hex() if opt_rand is not None else None,
            },
            "expected": expected_obj,
            "observed": {
                "node_py_f6ec72b": obs_node,
                "bip_py_aba7b30": obs_bip,
                "byte_equal": byte_equal,
                "verifiers": verdicts,
            },
            "diff": {
                "class": expected_diff_class,
                "spec_commit": spec_commit,
                "reason": reason,
            },
        }
        if negative:
            row["negative"] = True
        rows.append(row)

    def add_verify_row(
        vid: str,
        category: str,
        base_sig_name: str,
        message: bytes,
        signature: bytes,
        ctx: bytes,
        pubkey: bytes,
        purpose: str,
        expected_valid: bool = False,
        expected_diff_class: str = "equal",
        spec_commit: str | None = None,
        reason: str = "all four verifiers agree (false)",
    ) -> None:
        verdicts = verify_all(message, signature, ctx, pubkey)
        if expected_diff_class == "equal":
            assert verdicts == {
                "node_py": expected_valid,
                "bip_py": expected_valid,
                "node_cpp": expected_valid,
                "wallet_rust": expected_valid,
            }, f"VERIFIER MISMATCH on {vid}: {verdicts}"
        else:
            # For ctx=256B: node_py raises OverflowError while bip_py/node_cpp/wallet_rust return False
            assert verdicts["bip_py"] is expected_valid
            assert verdicts["node_cpp"] is expected_valid
            assert verdicts["wallet_rust"] is expected_valid
            assert isinstance(verdicts["node_py"], dict) and verdicts["node_py"].get("exception") == "OverflowError"

        row: dict[str, Any] = {
            "format": FORMAT,
            "id": f"{TVS_ID}/{vid}",
            "op": "shrincs_verify",
            "category": category,
            "purpose": purpose,
            "negative": not expected_valid,
            "input": {
                "base_vector": base_sig_name,
                "message": message.hex(),
                "signature": signature.hex(),
                "ctx": ctx.hex(),
                "pubkey": pubkey.hex(),
            },
            "expected": {
                "valid": expected_valid,
            },
            "observed": {
                "node_py_f6ec72b": {"verify": verdicts["node_py"]},
                "bip_py_aba7b30": {"verify": verdicts["bip_py"]},
                "byte_equal": expected_diff_class == "equal",
                "verifiers": verdicts,
            },
            "diff": {
                "class": expected_diff_class,
                "spec_commit": spec_commit,
                "reason": reason,
            },
        }
        rows.append(row)

    # ------------------------------------------------------------------
    # 1. KEYGEN: feature_p2mr depths, ShrincsKey default, depth 1, and BXMSS<=12 / UXMSS=12
    # ------------------------------------------------------------------
    print("[1/6] Keygen rows...", flush=True)
    add_keygen_row(
        "keygen-uxmss-d1", "keygen",
        seed48("TVS-000079/uxmss-d1"), bytes([0, 1]),
        "Unbalanced depth=1 keygen (minimum valid depth)",
        store_as="uxmss_d1",
    )
    add_keygen_row(
        "keygen-bxmss-d1", "keygen",
        seed48("TVS-000079/bxmss-d1"), bytes([1, 1]),
        "Balanced depth=1 keygen (minimum valid depth)",
        store_as="bxmss_d1",
    )
    add_keygen_row(
        "keygen-uxmss-d8-default", "keygen",
        seed48("TVS-000079/uxmss-d8-default"), bytes([0, 8]),
        "Unbalanced depth=8 keygen (ShrincsKey default shape/depth in test_framework/p2mr.py:80)",
        store_as="uxmss_d8",
    )
    add_keygen_row(
        "keygen-bxmss-d5-p2mr", "keygen",
        seed48_raw(b"two"), bytes([1, 5]),
        "Balanced depth=5 keygen (exact feature_p2mr.py:204 ShrincsKey(b'two', balanced=True, depth=5))",
        store_as="bxmss_d5_p2mr",
    )
    add_keygen_row(
        "keygen-uxmss-d60-p2mr-1", "keygen",
        seed48_raw(b"one"), bytes([0, 60]),
        "Unbalanced depth=60 keygen (exact feature_p2mr.py:203 ShrincsKey(b'one', depth=60))",
        store_as="uxmss_d60_p2mr_1",
    )
    add_keygen_row(
        "keygen-uxmss-d60-p2mr-3", "keygen",
        seed48_raw(b"three"), bytes([0, 60]),
        "Unbalanced depth=60 keygen (exact feature_p2mr.py:207 ShrincsKey(b'three', depth=60))",
        store_as="uxmss_d60_p2mr_3",
    )
    add_keygen_row(
        "keygen-bxmss-d8", "keygen",
        seed48("TVS-000079/bxmss-d8"), bytes([1, 8]),
        "Balanced depth=8 keygen (max 1-byte leaf index width)",
        store_as="bxmss_d8",
    )
    add_keygen_row(
        "keygen-bxmss-d9", "keygen",
        seed48("TVS-000079/bxmss-d9"), bytes([1, 9]),
        "Balanced depth=9 keygen (1B->2B leaf index width transition)",
        store_as="bxmss_d9",
    )
    add_keygen_row(
        "keygen-bxmss-d12", "keygen",
        seed48("TVS-000079/bxmss-d12"), bytes([1, 12]),
        "Balanced depth=12 keygen (max in-scope BXMSS depth)",
        store_as="bxmss_d12",
    )
    add_keygen_row(
        "keygen-uxmss-d12", "keygen",
        seed48("TVS-000079/uxmss-d12"), bytes([0, 12]),
        "Unbalanced depth=12 keygen (1B->2B leaf index width transition at depth 9)",
        store_as="uxmss_d12",
    )
    # Invalid structures where both f6ec72b and aba7b30 already agree
    add_keygen_row(
        "keygen-invalid-bxmss-d65", "keygen-invalid",
        seed48("TVS-000079/invalid-bxmss-d65"), bytes([1, 65]),
        "Invalid Balanced depth=65 (> BXMSS_MAX_DEPTH=64): both reject with InvalidFxmssStructure",
        negative=True,
    )
    add_keygen_row(
        "keygen-invalid-shape-02", "keygen-invalid",
        seed48("TVS-000079/invalid-shape-02"), bytes([2, 5]),
        "Invalid shape byte 0x02: both reject with InvalidFxmssStructure",
        negative=True,
    )

    # ------------------------------------------------------------------
    # 2. STATEFUL BXMSS (depth <= 12): first counter & 1B->2B width transitions
    # ------------------------------------------------------------------
    print("[2/6] Stateful BXMSS rows...", flush=True)
    add_sign_verify_row(
        "sign-bxmss-d1-ctr0", "stateful-bxmss", "bxmss_d1", 0, b"", None,
        "BXMSS(1) ctr=0 (first counter, leaf_depth=1, 1B leaf_index=0x00, ind=254, len=548)",
    )
    add_sign_verify_row(
        "sign-bxmss-d1-ctr1", "stateful-bxmss", "bxmss_d1", 1, b"", None,
        "BXMSS(1) ctr=1 (last stateful leaf, leaf_depth=1, 1B leaf_index=0x01, ind=254, len=548)",
    )
    add_sign_verify_row(
        "sign-bxmss-d5-p2mr-ctr0", "stateful-bxmss", "bxmss_d5_p2mr", 0, b"", None,
        "feature_p2mr shrincs2 BXMSS(5) ctr=0 (ShrincsKey empty ctx, leaf_depth=5, 1B idx, ind=250, len=612)",
        store_sig_as="bxmss_d5_ctr0",
    )
    add_sign_verify_row(
        "sign-bxmss-d5-p2mr-ctr31", "stateful-bxmss", "bxmss_d5_p2mr", 31, b"p2mr-bxmss5", None,
        "feature_p2mr shrincs2 BXMSS(5) ctr=31 (last leaf, non-empty ctx, 1B idx=0x1f, ind=250, len=612)",
    )
    add_sign_verify_row(
        "sign-bxmss-d8-ctr0", "stateful-bxmss", "bxmss_d8", 0, b"", None,
        "BXMSS(8) ctr=0 (first counter, leaf_depth=8, 1B idx=0x00, ind=247, len=660)",
    )
    add_sign_verify_row(
        "sign-bxmss-d8-ctr255", "stateful-bxmss", "bxmss_d8", 255, b"", None,
        "BXMSS(8) ctr=255 (max 1-byte leaf index 0xff, leaf_depth=8, ind=247, len=660)",
    )
    add_sign_verify_row(
        "sign-bxmss-d9-ctr0", "stateful-bxmss", "bxmss_d9", 0, b"", None,
        "BXMSS(9) ctr=0 (1B->2B width change at leaf_depth=9, 2B idx=0x0000, ind=246, len=677)",
    )
    add_sign_verify_row(
        "sign-bxmss-d9-ctr256", "stateful-bxmss", "bxmss_d9", 256, b"bxmss9-2b", None,
        "BXMSS(9) ctr=256 (first 2-byte index with non-zero high byte 0x0100, ind=246, len=677)",
        store_sig_as="bxmss_d9_ctr256",
    )
    add_sign_verify_row(
        "sign-bxmss-d9-ctr511", "stateful-bxmss", "bxmss_d9", 511, b"", None,
        "BXMSS(9) ctr=511 (last leaf 0x01ff, 2B idx, ind=246, len=677)",
    )
    add_sign_verify_row(
        "sign-bxmss-d12-ctr0", "stateful-bxmss", "bxmss_d12", 0, b"", None,
        "BXMSS(12) ctr=0 (max in-scope BXMSS depth, leaf_depth=12, 2B idx=0x0000, ind=243, len=725)",
    )
    add_sign_verify_row(
        "sign-bxmss-d12-ctr4095", "stateful-bxmss", "bxmss_d12", 4095, ctx_bytes(255, 0x12), None,
        "BXMSS(12) ctr=4095 (last leaf 0x0fff, 255-byte ctx, ind=243, len=725)",
    )

    # ------------------------------------------------------------------
    # 3. STATEFUL UXMSS: depth 1, default depth 8, depth 12, and feature_p2mr depth 60 (all 1B..8B widths)
    # ------------------------------------------------------------------
    print("[3/6] Stateful UXMSS rows...", flush=True)
    add_sign_verify_row(
        "sign-uxmss-d1-ctr0", "stateful-uxmss", "uxmss_d1", 0, b"", None,
        "UXMSS(1) ctr=0 (first & only stateful leaf, leaf_depth=1, 1B idx=0x00, ind=254, len=548)",
        store_sig_as="uxmss_d1_ctr0",
    )
    add_sign_verify_row(
        "sign-uxmss-d8-default-ctr0", "stateful-uxmss", "uxmss_d8", 0, b"", None,
        "ShrincsKey default UXMSS(8) ctr=0 (leaf_depth=1, 1B idx=0x01, ind=254, len=548)",
    )
    add_sign_verify_row(
        "sign-uxmss-d8-default-ctr7", "stateful-uxmss", "uxmss_d8", 7, b"", None,
        "ShrincsKey default UXMSS(8) ctr=7 (last leaf at leaf_depth=8, 1B idx=0x00, ind=247, len=660)",
    )
    add_sign_verify_row(
        "sign-uxmss-d12-ctr0", "stateful-uxmss", "uxmss_d12", 0, b"", None,
        "UXMSS(12) ctr=0 (first counter, leaf_depth=1, 1B idx, ind=254, len=548)",
    )
    add_sign_verify_row(
        "sign-uxmss-d12-ctr7", "stateful-uxmss", "uxmss_d12", 7, b"", None,
        "UXMSS(12) ctr=7 (last 1-byte leaf_index width, leaf_depth=8, 1B idx=0x01, ind=247, len=660)",
    )
    add_sign_verify_row(
        "sign-uxmss-d12-ctr8", "stateful-uxmss", "uxmss_d12", 8, b"", None,
        "UXMSS(12) ctr=8 (1B->2B leaf_index width change at leaf_depth=9, 2B idx=0x0001, ind=246, len=677)",
        store_sig_as="uxmss_d12_ctr8",
    )
    add_sign_verify_row(
        "sign-uxmss-d12-ctr11", "stateful-uxmss", "uxmss_d12", 11, b"", None,
        "UXMSS(12) ctr=11 (last stateful leaf, leaf_depth=12, 2B idx=0x0000, ind=243, len=725)",
    )
    # feature_p2mr shrincs1 UXMSS(60): first counter + every leaf-index byte-width change 1B..8B + last leaf
    p2mr_uxmss_cases = [
        (0, 1, 1, "first counter, 1B idx"),
        (8, 9, 2, "1B->2B leaf_index width change"),
        (16, 17, 3, "2B->3B leaf_index width change"),
        (24, 25, 4, "3B->4B leaf_index width change"),
        (32, 33, 5, "4B->5B leaf_index width change"),
        (40, 41, 6, "5B->6B leaf_index width change"),
        (48, 49, 7, "6B->7B leaf_index width change"),
        (56, 57, 8, "7B->8B leaf_index width change"),
        (59, 60, 8, "last stateful leaf (spine bottom, 8B idx=0)"),
    ]
    for ctr, ldepth, idx_w, desc in p2mr_uxmss_cases:
        add_sign_verify_row(
            f"sign-uxmss-d60-p2mr-ctr{ctr}",
            "stateful-uxmss",
            "uxmss_d60_p2mr_1",
            ctr,
            b"",
            None,
            f"feature_p2mr shrincs1 UXMSS(60) ctr={ctr} (leaf_depth={ldepth}, {idx_w}B idx: {desc})",
            store_sig_as="uxmss_d60_ctr0" if ctr == 0 else None,
        )

    # ------------------------------------------------------------------
    # 4. STATELESS SIGNATURES: empty ctx (0B) & 255-byte ctx, det & hedged, plus exhaustion fallback
    # ------------------------------------------------------------------
    print("[4/6] Stateless SLH-DSA rows...", flush=True)
    add_sign_verify_row(
        "sign-stateless-uxmss-d60-ctx0-det", "stateless", "uxmss_d60_p2mr_1", None, b"", None,
        "feature_p2mr shrincs1 stateless (state_ctr=None, empty ctx 0B, deterministic opt_rand=None)",
    )
    add_sign_verify_row(
        "sign-stateless-uxmss-d60-ctx255-det", "stateless", "uxmss_d60_p2mr_1", None, ctx_bytes(255, 0x33), None,
        "feature_p2mr shrincs1 stateless (state_ctr=None, max 255-byte ctx, deterministic opt_rand=None)",
        store_sig_as="stateless_d60_ctx255",
    )
    add_sign_verify_row(
        "sign-stateless-bxmss-d5-ctx0-hedged", "stateless", "bxmss_d5_p2mr", None, b"", opt_rand16("bxmss-d5-ctx0"),
        "feature_p2mr shrincs2 stateless (state_ctr=None, empty ctx 0B, hedged 16B opt_rand)",
    )
    add_sign_verify_row(
        "sign-stateless-bxmss-d5-ctx255-hedged", "stateless", "bxmss_d5_p2mr", None, ctx_bytes(255, 0x55), opt_rand16("bxmss-d5-ctx255"),
        "feature_p2mr shrincs2 stateless (state_ctr=None, max 255-byte ctx, hedged 16B opt_rand)",
    )
    add_sign_verify_row(
        "sign-stateless-bxmss-d1-exhausted-ctx0", "stateless", "bxmss_d1", 2, b"", None,
        "BXMSS(1) state_ctr=2 exhausted counter fallback to stateless (empty ctx 0B)",
    )
    add_sign_verify_row(
        "sign-stateless-uxmss-d60-exhausted-ctx255", "stateless", "uxmss_d60_p2mr_3", 60, ctx_bytes(255, 0x77), None,
        "feature_p2mr shrincs3 UXMSS(60) state_ctr=60 exhausted fallback to stateless (255-byte ctx)",
    )

    # ------------------------------------------------------------------
    # 5. SPEC DELTAS BETWEEN f6ec72b (node_py) AND aba7b30 (bip_py)
    # ------------------------------------------------------------------
    print("[5/6] Spec-delta rows (f6ec72b vs aba7b30)...", flush=True)
    add_keygen_row(
        "delta-keygen-uxmss-d0", "spec-delta",
        seed48("TVS-000079/delta-uxmss-d0"), bytes([0, 0]),
        "Depth-0 Unbalanced (0x0000) keygen: f6ec72b returns Ok(sk,pk), aba7b30 rejects with InvalidFxmssStructure",
        store_as="uxmss_d0",
        expected_diff_class="spec-change",
        spec_commit=COMMIT_D0_KEYGEN,
        reason="Commit 8bf70520c7bbcffe1d2389eea676dfe20eb0fa57 ('return an error for depth zero BXMSS/UXMSS tree keygen') added `if tree_depth == 0: return Err(InvalidFxmssStructure())` in shrincs_keygen.",
        negative=True,
    )
    add_keygen_row(
        "delta-keygen-bxmss-d0", "spec-delta",
        seed48("TVS-000079/delta-bxmss-d0"), bytes([1, 0]),
        "Depth-0 Balanced (0x0100) keygen: f6ec72b returns Ok(sk,pk), aba7b30 rejects with InvalidFxmssStructure",
        store_as="bxmss_d0",
        expected_diff_class="spec-change",
        spec_commit=COMMIT_D0_KEYGEN,
        reason="Commit 8bf70520c7bbcffe1d2389eea676dfe20eb0fa57 ('return an error for depth zero BXMSS/UXMSS tree keygen') added `if tree_depth == 0: return Err(InvalidFxmssStructure())` in shrincs_keygen.",
        negative=True,
    )
    add_sign_verify_row(
        "delta-sign-uxmss-d0", "spec-delta", "uxmss_d0", 0, b"", None,
        "Depth-0 Unbalanced (0x0000) sign: f6ec72b falls back to 5777B stateless sig (verified true by all 4 verifiers), aba7b30 rejects with InvalidFxmssStructure",
        expected_diff_class="spec-change",
        spec_commit=COMMIT_D0_SIGN,
        reason="Commit cd74f2443da9898f4af50b6cb130779c42cd5a08 ('also ensure signing returns an error for depth-zero stateful trees') added `if tree_depth == 0: return Err(InvalidFxmssStructure())` in shrincs_sign.",
        negative=True,
    )
    add_sign_verify_row(
        "delta-sign-bxmss-d0", "spec-delta", "bxmss_d0", 0, b"", None,
        "Depth-0 Balanced (0x0100) sign: f6ec72b falls back to 5777B stateless sig (verified true by all 4 verifiers), aba7b30 rejects with InvalidFxmssStructure",
        expected_diff_class="spec-change",
        spec_commit=COMMIT_D0_SIGN,
        reason="Commit cd74f2443da9898f4af50b6cb130779c42cd5a08 ('also ensure signing returns an error for depth-zero stateful trees') added `if tree_depth == 0: return Err(InvalidFxmssStructure())` in shrincs_sign.",
        negative=True,
    )
    add_sign_verify_row(
        "delta-sign-stateful-ctx256", "spec-delta", "uxmss_d1", 0, ctx_bytes(256, 0xCC), None,
        "Stateful sign with 256-byte ctx: f6ec72b raises unhandled OverflowError in len(ctx).to_bytes(1), aba7b30 returns Err(ContextTooLong)",
        expected_diff_class="spec-change",
        spec_commit=COMMIT_CTX_255,
        reason="Commit 7d3a9fd9c1c52cf7f751fee13032491b8f95b427 ('shrincs_verify: state each input condition once. (#150)') added `if len(ctx) > 255: return Err(ContextTooLong())` to shrincs_sign.",
        negative=True,
    )
    add_sign_verify_row(
        "delta-sign-stateless-ctx256", "spec-delta", "uxmss_d1", None, ctx_bytes(256, 0xDD), None,
        "Stateless sign with 256-byte ctx: f6ec72b raises unhandled OverflowError in len(ctx).to_bytes(1), aba7b30 returns Err(ContextTooLong)",
        expected_diff_class="spec-change",
        spec_commit=COMMIT_CTX_255,
        reason="Commit 7d3a9fd9c1c52cf7f751fee13032491b8f95b427 ('shrincs_verify: state each input condition once. (#150)') added `if len(ctx) > 255: return Err(ContextTooLong())` to shrincs_sign.",
        negative=True,
    )
    base_u1 = cached_sigs["uxmss_d1_ctr0"]
    add_verify_row(
        "delta-verify-ctx256", "spec-delta",
        f"{TVS_ID}/sign-uxmss-d1-ctr0",
        base_u1["message"], base_u1["signature"], ctx_bytes(256, 0xEE), base_u1["pubkey"],
        "Verify with 256-byte ctx: f6ec72b raises unhandled OverflowError in len(ctx).to_bytes(1); bip_py, node_cpp, and wallet_rust all return false",
        expected_valid=False,
        expected_diff_class="spec-change",
        spec_commit=COMMIT_CTX_255,
        reason="Commit 7d3a9fd9c1c52cf7f751fee13032491b8f95b427 ('shrincs_verify: state each input condition once. (#150)') added `if len(ctx) > 255: return False` to shrincs_verify; node_cpp (shrincs.cpp:338) and wallet_rust already return false.",
    )

    # ------------------------------------------------------------------
    # 6. NEGATIVE VERIFICATION ROWS (V-neg, 4-way false agreement)
    # ------------------------------------------------------------------
    print("[6/6] V-neg 4-way verify rows...", flush=True)
    b_d60 = cached_sigs["uxmss_d60_ctr0"]
    m_flip = bytearray(b_d60["message"])
    m_flip[0] ^= 0x01
    add_verify_row(
        "vneg-stateful-msg-flip", "v-neg",
        f"{TVS_ID}/sign-uxmss-d60-p2mr-ctr0",
        bytes(m_flip), b_d60["signature"], b_d60["ctx"], b_d60["pubkey"],
        "Single-bit message flip on feature_p2mr shrincs1 UXMSS(60) ctr=0 signature -> all 4 verifiers return false",
    )

    b_d5 = cached_sigs["bxmss_d5_ctr0"]
    add_verify_row(
        "vneg-stateful-ctx-mismatch", "v-neg",
        f"{TVS_ID}/sign-bxmss-d5-p2mr-ctr0",
        b_d5["message"], b_d5["signature"], b"\x00", b_d5["pubkey"],
        "Context mismatch (0x00 vs empty ctx) on feature_p2mr shrincs2 BXMSS(5) ctr=0 signature -> all 4 verifiers return false",
    )

    b_d9 = cached_sigs["bxmss_d9_ctr256"]
    s_flip = bytearray(b_d9["signature"])
    s_flip[-1] ^= 0x80
    add_verify_row(
        "vneg-stateful-sig-flip", "v-neg",
        f"{TVS_ID}/sign-bxmss-d9-ctr256",
        b_d9["message"], bytes(s_flip), b_d9["ctx"], b_d9["pubkey"],
        "Single-bit flip in auth path of BXMSS(9) ctr=256 (2B index) signature -> all 4 verifiers return false",
    )

    b_u12 = cached_sigs["uxmss_d12_ctr8"]
    add_verify_row(
        "vneg-stateful-truncated", "v-neg",
        f"{TVS_ID}/sign-uxmss-d12-ctr8",
        b_u12["message"], b_u12["signature"][:-1], b_u12["ctx"], b_u12["pubkey"],
        "1-byte truncated UXMSS(12) ctr=8 (2B index) signature -> all 4 verifiers return false",
    )

    b_sl = cached_sigs["stateless_d60_ctx255"]
    sl_flip = bytearray(b_sl["signature"])
    sl_flip[100] ^= 0x01
    add_verify_row(
        "vneg-stateless-sig-flip", "v-neg",
        f"{TVS_ID}/sign-stateless-uxmss-d60-ctx255-det",
        b_sl["message"], bytes(sl_flip), b_sl["ctx"], b_sl["pubkey"],
        "Single-bit flip in 5777B stateless signature (255-byte ctx) -> all 4 verifiers return false",
    )

    add_verify_row(
        "vneg-wrong-pubkey", "v-neg",
        f"{TVS_ID}/sign-uxmss-d60-p2mr-ctr0",
        b_d60["message"], b_d60["signature"], b_d60["ctx"], keys["uxmss_d60_p2mr_3"]["pubkey"],
        "Valid feature_p2mr shrincs1 signature verified under shrincs3 pubkey -> all 4 verifiers return false",
    )

    cpp_ver.close()
    rust_ver.close()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")

    dt = time.monotonic() - t0
    by_cat: dict[str, int] = {}
    diffs = 0
    for r in rows:
        by_cat[r["category"]] = by_cat.get(r["category"], 0) + 1
        if r["diff"]["class"] != "equal":
            diffs += 1
    print(
        f"DONE: {len(rows)} vectors written to {args.out} in {dt:.2f}s "
        f"(equal={len(rows) - diffs}, spec-change={diffs}, defects=0)"
    )
    print("Categories:", json.dumps(by_cat, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
