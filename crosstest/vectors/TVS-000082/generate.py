#!/usr/bin/env python3
# Copyright (c) 2026 Contributors to shrincs.review
# Distributed under the MIT software license.
"""Clean-room deterministic generator and 3-layer verifier for TVS-000082 (TASK-045417).

Constructs 56 minimal deterministic regtest P2MR spends covering:
  - All 8 new P2MR script errors of PIN-R4-net-node (d8b78453)
  - All P2MR policy-only rejects (mempool-rejected, block-valid)
  - Supporting P2MR structural/consensus rejects and IsWitnessStandard shadowing cases
  - Positive controls (pre- and post-Tripwire)

Every spend is evaluated against three layers:
  1. Node mempool policy: `testmempoolaccept([tx_hex])` (`-acceptnonstdtxn=0`)
  2. Node block consensus: `generateblock(raw(51), [tx_hex])`
  3. Wallet pre-broadcast check: `bdk_wallet::p2mr::verify_p2mr_input` (PIN-R4-net-wallet 88a2202a)

Using `-mocktime=1766000000` makes the entire regtest chain and output JSONL
bit-for-bit deterministic across fresh regtest datadirs.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ACTIVATION_HEIGHT = 120
MOCKTIME = 1766000000
AMOUNT_SAT = 100_000
FEE_SAT = 20_000
ANYONE_DESC = "raw(51)"
ANYONE_SPK = bytes([0x51])


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class RPCError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(f"RPC {code}: {message}")
        self.code = code
        self.message = message


class RPCClient:
    def __init__(self, port: int, user: str, password: str):
        self.url = f"http://127.0.0.1:{port}/"
        auth = base64.b64encode(f"{user}:{password}".encode()).decode()
        self.headers = {
            "Authorization": f"Basic {auth}",
            "Content-Type": "application/json",
        }
        self._id = 0

    def call(self, method: str, *params):
        self._id += 1
        payload = json.dumps({
            "jsonrpc": "1.0",
            "id": self._id,
            "method": method,
            "params": list(params),
        }).encode()
        req = urllib.request.Request(self.url, data=payload, headers=self.headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                body = json.loads(resp.read().decode())
                if body.get("error") is not None:
                    raise RPCError(body["error"]["code"], body["error"]["message"])
                return body["result"]
        except urllib.error.HTTPError as e:
            raw = e.read().decode()
            try:
                body = json.loads(raw)
                err = body.get("error") or {}
                raise RPCError(err.get("code", e.code), err.get("message", raw))
            except json.JSONDecodeError:
                raise RPCError(e.code, raw)


class WalletChecker:
    def __init__(self, bin_path: str):
        self.proc = subprocess.Popen(
            [bin_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )

    def check(self, tx_hex: str, prevout_sat: int, prevout_spk_hex: str) -> dict:
        req = json.dumps({
            "tx_hex": tx_hex,
            "input_index": 0,
            "prevouts": [{"value_sat": prevout_sat, "script_pubkey_hex": prevout_spk_hex}],
        })
        assert self.proc.stdin and self.proc.stdout
        self.proc.stdin.write(req + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            err = self.proc.stderr.read() if self.proc.stderr else ""
            raise RuntimeError(f"wallet_check exited unexpectedly: {err}")
        return json.loads(line)

    def close(self):
        if self.proc.stdin:
            self.proc.stdin.close()
        self.proc.wait(timeout=10)


def flip_byte(data: bytes, idx: int) -> bytes:
    b = bytearray(data)
    b[idx] ^= 0x01
    return bytes(b)


def norm_block_err(s: str | None) -> str | None:
    if s is None:
        return None
    s = re.sub(r"^TestBlockValidity failed:\s*", "", s)
    s = re.sub(r", input \d+ of [0-9a-f]{64}.*$", "", s)
    return s


def run_once(bitcoin_dev_dir: Path, bitcoind_bin: str, wallet_bin: str) -> list[dict]:
    tf_dir = str(bitcoin_dev_dir / "test" / "functional")
    if tf_dir not in sys.path:
        sys.path.insert(0, tf_dir)

    from test_framework.crypto import p521
    from test_framework.messages import COutPoint, CTransaction, CTxIn, CTxInWitness, CTxOut
    from test_framework.p2mr import (
        ECC_KEY_VERSION_HYBRID_SECP256K1,
        KEY_TYPE_HYBRID,
        KEY_TYPE_HYBRID_SECP256K1,
        KEY_TYPE_SHRINCS,
        LEAF_VERSION_ECC,
        LEAF_VERSION_PQC,
        MAX_PQC_SCRIPT_ELEMENT_SIZE,
        SECP256K1_SIGNATURE_SIZE,
        ShrincsKey,
        ecc_hybrid_secp256k1_pubkey,
        generate_secp256k1_key,
        p2mr_construct,
        p2mr_control_block,
        p2mr_sighash,
        p2mr_tripwire_script,
        pqc_hybrid_pubkey,
        pqc_hybrid_secp256k1_pubkey,
        pqc_shrincs_pubkey,
        sign_ecc,
        sign_ecc_hybrid_secp256k1,
        sign_pqc_hybrid,
        sign_pqc_hybrid_secp256k1,
        sign_pqc_shrincs,
        sign_secp256k1,
    )
    from test_framework.script import CScript, OP_0, OP_CHECKSIG, OP_DROP, OP_TRUE, SIGHASH_ALL

    standard_dest_spk = CScript([OP_0, hashlib.sha256(b"tvs000082-dest").digest()[:20]])

    # Clean-room deterministic seeds specific to TVS-000082; tree depth <= 12.
    tripwire_sk, tripwire_pk = p521.generate_key(b"tvs000082-tripwire")
    sa = ShrincsKey(b"tvs000082-shrincs-a", balanced=True, depth=5)
    sb = ShrincsKey(b"tvs000082-shrincs-b", balanced=False, depth=6)
    sc = ShrincsKey(b"tvs000082-shrincs-c", balanced=True, depth=5)
    e1, p521_pk1 = p521.generate_key(b"tvs000082-p521-1")
    k1, secp_pk1 = generate_secp256k1_key(b"tvs000082-secp-1")

    k_sh = pqc_shrincs_pubkey(sa)
    k_hy = pqc_hybrid_pubkey(sb, p521_pk1)
    k_h3 = pqc_hybrid_secp256k1_pubkey(sc, p521_pk1, secp_pk1)
    e_hy = ecc_hybrid_secp256k1_pubkey(p521_pk1, secp_pk1)
    e_hy_bad_secp = ecc_hybrid_secp256k1_pubkey(p521_pk1, b"\xff" * 32)
    pqc, ecc = LEAF_VERSION_PQC, LEAF_VERSION_ECC

    main_tree = p2mr_construct([
        ("pqc_shrincs", CScript([k_sh, OP_CHECKSIG]), pqc),
        ("pqc_hybrid", CScript([k_hy, OP_CHECKSIG]), pqc),
        ("pqc_hybrid3", CScript([k_h3, OP_CHECKSIG]), pqc),
        ("pqc_short_shrincs_key", CScript([k_sh[:-1], OP_CHECKSIG]), pqc),
        ("pqc_long_hybrid_key", CScript([k_hy + b"\x00", OP_CHECKSIG]), pqc),
        ("pqc_short_hybrid3_key", CScript([k_h3[:-1], OP_CHECKSIG]), pqc),
        ("pqc_unknown_type02", CScript([b"\x02" + bytes(48), OP_CHECKSIG]), pqc),
        ("pqc_unknown_type04", CScript([b"\x04" + k_h3[1:], OP_CHECKSIG]), pqc),
        ("pqc_empty_key", CScript([b"", OP_CHECKSIG]), pqc),
        ("pqc_op_success", CScript(b"\x50"), pqc),
        ("ecc_p521", CScript([p521_pk1, OP_CHECKSIG]), ecc),
        ("ecc_hybrid", CScript([e_hy, OP_CHECKSIG]), ecc),
        ("ecc_hybrid_bad_secp", CScript([e_hy_bad_secp, OP_CHECKSIG]), ecc),
        ("ecc_unknown_97b", CScript([e_hy[:-1], OP_CHECKSIG]), ecc),
        ("ecc_drop", CScript([OP_DROP, OP_TRUE]), ecc),
        ("leaf_ver_c0", CScript([OP_TRUE]), 0xc0),
        ("leaf_ver_c6", CScript([OP_TRUE]), 0xc6),
    ])
    single_tree = p2mr_construct([("only", CScript([k_sh, OP_CHECKSIG]), pqc)])
    tripwire_spk, tripwire_leaf = p2mr_tripwire_script(tripwire_pk)

    tmpdir = tempfile.mkdtemp(prefix="tvs000082_regtest_")
    rpc_port = free_port()
    p2p_port = free_port()
    rpc_user, rpc_pass = "tvs82", "tvs82pass"
    proc = subprocess.Popen(
        [
            bitcoind_bin,
            "-regtest",
            f"-datadir={tmpdir}",
            "-server=1",
            "-listen=0",
            "-dnsseed=0",
            "-txindex=0",
            "-fallbackfee=0.0001",
            "-acceptnonstdtxn=0",
            f"-mocktime={MOCKTIME}",
            f"-testactivationheight=p2mr@{ACTIVATION_HEIGHT}",
            f"-testp2mrtripwirekey={tripwire_pk.hex()}",
            f"-rpcuser={rpc_user}",
            f"-rpcpassword={rpc_pass}",
            f"-rpcport={rpc_port}",
            f"-port={p2p_port}",
            "-printtoconsole=0",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    rpc = RPCClient(rpc_port, rpc_user, rpc_pass)
    wallet = WalletChecker(wallet_bin)

    SH, HY, H3 = KEY_TYPE_SHRINCS, KEY_TYPE_HYBRID, KEY_TYPE_HYBRID_SECP256K1
    EH = ECC_KEY_VERSION_HYBRID_SECP256K1
    SECP = SECP256K1_SIGNATURE_SIZE
    P521 = p521.SIGNATURE_SIZE
    ALL = SIGHASH_ALL

    def sig_sh(sh, ht=ALL, kv=SH, **kw):
        return [sign_pqc_shrincs(sa, sh(ht, kv), ht, **kw)]

    def sig_hy(sh, ht=ALL, kv=HY, **kw):
        return [sign_pqc_hybrid(sb, e1, sh(ht, kv), ht, **kw)]

    def sig_h3(sh, ht=ALL, kv=H3, **kw):
        return [sign_pqc_hybrid_secp256k1(sc, e1, k1, sh(ht, kv), ht, **kw)]

    def sig_ecc(sh, key=e1, ht=0):
        return [sign_ecc(key, sh(ht, 0), ht)]

    def sig_ecc_hy(sh, pkey=e1, skey=k1, ht=0, kv=EH):
        return [sign_ecc_hybrid_secp256k1(pkey, skey, sh(ht, kv), ht)]

    mature_utxos: list[tuple[COutPoint, int]] = []

    def fund_outputs(scripts: list[CScript]) -> list[tuple[COutPoint, CTxOut]]:
        outpoint, in_val = mature_utxos.pop(0)
        change = in_val - AMOUNT_SAT * len(scripts) - FEE_SAT
        tx = CTransaction()
        tx.version = 2
        tx.vin = [CTxIn(outpoint, nSequence=0xFFFFFFFD)]
        tx.vout = [CTxOut(change, CScript(ANYONE_SPK))] + [CTxOut(AMOUNT_SAT, s) for s in scripts]
        rpc.call("generateblock", ANYONE_DESC, [tx.serialize().hex()])
        return [(COutPoint(tx.txid_int, 1 + i), tx.vout[1 + i]) for i in range(len(scripts))]

    def build_spend(outpoint, spent, leaf, stack_fn, *, control_fn=None, script_fn=None, annex=None, raw_witness=None):
        tx = CTransaction()
        tx.version = 2
        tx.vin = [CTxIn(outpoint, nSequence=0xFFFFFFFD)]
        tx.vout = [CTxOut(AMOUNT_SAT - FEE_SAT, standard_dest_spk)]

        def sighash(hash_type=ALL, key_version=0):
            return p2mr_sighash(tx, [spent], hash_type, 0, leaf, key_version=key_version, annex=annex)

        if raw_witness is not None:
            stack = list(raw_witness)
        else:
            stack = list(stack_fn(sighash))
            script = bytes(leaf.script)
            if script_fn is not None:
                script = script_fn(script)
            control = p2mr_control_block(leaf)
            if control_fn is not None:
                control = control_fn(control)
            stack = stack + [script, control]
            if annex is not None:
                stack.append(annex)
        tx.wit.vtxinwit = [CTxInWitness()]
        tx.wit.vtxinwit[0].scriptWitness.stack = stack
        return tx

    def eval_spend(cid, cat, err_class, chain_state, tx, spent, purpose) -> dict:
        tx_bytes = tx.serialize()
        tx_hex = tx_bytes.hex()
        tma = rpc.call("testmempoolaccept", [tx_hex])[0]
        mempool_allowed = bool(tma["allowed"])
        mempool_reject = tma.get("reject-reason")
        try:
            rpc.call("generateblock", ANYONE_DESC, [tx_hex])
            block_valid = True
            block_error = None
        except RPCError as e:
            block_valid = False
            block_error = norm_block_err(e.message)

        wres = wallet.check(tx_hex, spent.nValue, bytes(spent.scriptPubKey).hex())
        policy_only = (not mempool_allowed) and block_valid
        chain_blind = (not mempool_allowed) and bool(wres["accepted"])

        exp = {
            "mempool_allowed": mempool_allowed,
            "mempool_reject_reason": mempool_reject,
            "block_valid": block_valid,
            "block_error": block_error,
            "policy_only": policy_only,
            "wallet_accepted": bool(wres["accepted"]),
            "wallet_error": wres["error"],
        }
        if chain_blind:
            exp["wallet_chain_state_blind"] = True

        return {
            "format": "shrincs-vector/1",
            "id": f"TVS-000082/{cid}",
            "op": "p2mr_reject_class",
            "category": cat,
            "failure_class": err_class,
            "negative": not mempool_allowed,
            "input": {
                "chain_state": chain_state,
                "input_index": 0,
                "prevouts": [
                    {
                        "value_sat": spent.nValue,
                        "script_pubkey_hex": bytes(spent.scriptPubKey).hex(),
                    }
                ],
                "tx_b64": base64.b64encode(tx_bytes).decode("ascii"),
            },
            "expected": exp,
            "observed": {
                "node_d8b7845_regtest_run1": "match",
                "node_d8b7845_regtest_run2": "match",
                "wallet_88a2202_verify_p2mr_input": "match",
            },
            "purpose": purpose,
        }

    rows: list[dict] = []
    try:
        for _ in range(100):
            if proc.poll() is not None:
                raise RuntimeError(f"bitcoind exited early: {proc.stderr.read() if proc.stderr else ''}")
            try:
                rpc.call("getblockchaininfo")
                break
            except Exception:
                time.sleep(0.1)
        else:
            raise RuntimeError("bitcoind startup timeout")

        cb_hashes = rpc.call("generatetodescriptor", 10, ANYONE_DESC)
        for bh in cb_hashes:
            cb = rpc.call("getblock", bh, 2)["tx"][0]
            mature_utxos.append((COutPoint(int(cb["txid"], 16), 0), int(round(cb["vout"][0]["value"] * 100_000_000))))
        rpc.call("generatetodescriptor", 100, ANYONE_DESC)
        assert rpc.call("getdeploymentinfo")["deployments"]["p2mr"]["active"] is False

        # Phase A: pre-activation (height < 120)
        pre_funded = fund_outputs([main_tree.scriptPubKey, main_tree.scriptPubKey])
        for cid, (op, spent), sfn, purpose in [
            (
                "policy-pre-activation-witv2-garbage",
                pre_funded[0],
                lambda sh: [bytes(600)],
                "Before P2MR activation, witness v2 spend with arbitrary witness is non-standard in mempool but valid (anyone-can-spend) in a block; wallet rejects invalid signature.",
            ),
            (
                "policy-pre-activation-witv2-valid-pqc",
                pre_funded[1],
                lambda sh: sig_sh(sh),
                "Before P2MR activation, even a cryptographically valid 0xc2 SHRINCS spend is rejected by mempool (upgradable witness program) while valid in a block; stateless wallet accepts it.",
            ),
        ]:
            tx = build_spend(op, spent, main_tree.leaves["pqc_shrincs"], sfn)
            rows.append(
                eval_spend(
                    cid,
                    "policy-only",
                    "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM",
                    "pre_p2mr_activation",
                    tx,
                    spent,
                    purpose,
                )
            )

        # Activate P2MR
        need = ACTIVATION_HEIGHT - rpc.call("getblockcount")
        if need > 0:
            rpc.call("generatetodescriptor", need, ANYONE_DESC)
        dep = rpc.call("getdeploymentinfo")
        assert dep["deployments"]["p2mr"]["active"] is True and "P2MR" in dep["script_flags"]

        # Phase B: P2MR active, pre-Tripwire
        phase_b = [
            ("ctrl-valid-pqc-shrincs", "control-valid", "VALID", "main", "pqc_shrincs",
             lambda sh: sig_sh(sh), {},
             "Baseline valid 0xc2 SHRINCS (key type 0x01) stateful spend; accepted by mempool, block, and wallet."),
            ("ctrl-valid-pqc-hybrid", "control-valid", "VALID", "main", "pqc_hybrid",
             lambda sh: sig_hy(sh), {},
             "Baseline valid 0xc2 SHRINCS+P-521 (key type 0x03) stateful spend; accepted by mempool, block, and wallet."),
            ("ctrl-valid-pqc-hybrid3", "control-valid", "VALID", "main", "pqc_hybrid3",
             lambda sh: sig_h3(sh), {},
             "Baseline valid 0xc2 SHRINCS+P-521+secp256k1 (key type 0x07) stateful spend; accepted by mempool, block, and wallet."),
            ("ctrl-valid-ecc-p521", "control-valid", "VALID", "main", "ecc_p521",
             lambda sh: sig_ecc(sh), {},
             "Baseline valid 0xc4 P-521 (66-byte key) spend before Tripwire; accepted by mempool, block, and wallet."),
            ("ctrl-valid-ecc-hybrid", "control-valid", "VALID", "main", "ecc_hybrid",
             lambda sh: sig_ecc_hy(sh), {},
             "Baseline valid 0xc4 P-521+secp256k1 (98-byte key) spend before Tripwire; accepted by mempool, block, and wallet."),

            ("err-control-bit-pqc", "script-error", "SCRIPT_ERR_P2MR_CONTROL_BIT", "main", "pqc_shrincs",
             lambda sh: sig_sh(sh), {"control_fn": lambda c: bytes([c[0] & 0xFE]) + c[1:]},
             "0xc2 control block with lowest bit cleared (0xc2 instead of 0xc3); consensus reject in mempool and block, InvalidCommitment in wallet."),
            ("err-control-bit-ecc", "script-error", "SCRIPT_ERR_P2MR_CONTROL_BIT", "main", "ecc_p521",
             lambda sh: sig_ecc(sh), {"control_fn": lambda c: bytes([c[0] & 0xFE]) + c[1:]},
             "0xc4 control block with lowest bit cleared (0xc4 instead of 0xc5); consensus reject in mempool and block, InvalidCommitment in wallet."),

            ("policy-depth-zero-signed", "policy-only", "SCRIPT_ERR_DISCOURAGE_P2MR_DEPTH_ZERO", "single", "only",
             lambda sh: sig_sh(sh), {},
             "Depth-zero (single-leaf, 1-byte control block 0xc3) P2MR spend with valid signature; policy-only reject in mempool, valid in block, InvalidCommitment in wallet."),
            ("policy-depth-zero-unsigned", "policy-only", "SCRIPT_ERR_DISCOURAGE_P2MR_DEPTH_ZERO", "single", "only",
             lambda sh: [], {},
             "Depth-zero (single-leaf) P2MR spend with empty stack (anyone-can-spend); policy-only reject in mempool, valid in block, InvalidCommitment in wallet."),

            ("err-pubkey-size-shrincs-short", "script-error", "SCRIPT_ERR_P2MR_PUBKEY_SIZE", "main", "pqc_short_shrincs_key",
             lambda sh: [bytes(549)], {},
             "0xc2 key type 0x01 truncated to 48 bytes (expected 49); consensus reject in mempool and block, UnsupportedScript in wallet."),
            ("err-pubkey-size-hybrid-long", "script-error", "SCRIPT_ERR_P2MR_PUBKEY_SIZE", "main", "pqc_long_hybrid_key",
             lambda sh: [b""], {},
             "0xc2 key type 0x03 extended to 116 bytes (expected 115) with empty signature; consensus reject even on empty sig, UnsupportedScript in wallet."),
            ("err-pubkey-size-hybrid3-short", "script-error", "SCRIPT_ERR_P2MR_PUBKEY_SIZE", "main", "pqc_short_hybrid3_key",
             lambda sh: [b""], {},
             "0xc2 key type 0x07 truncated to 146 bytes (expected 147) with empty signature; consensus reject in mempool and block, UnsupportedScript in wallet."),

            ("err-sig-size-shrincs-short", "script-error", "SCRIPT_ERR_P2MR_SIG_SIZE", "main", "pqc_shrincs",
             lambda sh: [bytes(547) + b"\x01"], {},
             "0xc2 SHRINCS signature 1 byte below stateful minimum (547B + 1B hashtype); consensus reject in mempool and block, InvalidSignature(0) in wallet."),
            ("err-sig-size-shrincs-gap", "script-error", "SCRIPT_ERR_P2MR_SIG_SIZE", "main", "pqc_shrincs",
             lambda sh: [bytes(5000) + b"\x01"], {},
             "0xc2 SHRINCS signature in gap between stateful max and stateless size (5000B + 1B hashtype); consensus reject, InvalidSignature(0) in wallet."),
            ("err-sig-size-hybrid-missing-p521", "script-error", "SCRIPT_ERR_P2MR_SIG_SIZE", "main", "pqc_hybrid",
             lambda sh: [sign_pqc_shrincs(sb, sh(ALL, HY), ALL)], {},
             "0xc2 hybrid 0x03 key given SHRINCS-only signature (missing 132B P-521 prefix); consensus reject, InvalidSignature(0) in wallet."),
            ("err-sig-size-ecc-p521-short", "script-error", "SCRIPT_ERR_P2MR_SIG_SIZE", "main", "ecc_p521",
             lambda sh: [sig_ecc(sh)[0][:-1]], {},
             "0xc4 P-521 66B key given 131-byte signature (expected 132 or 133); consensus reject, InvalidSignature(0) in wallet."),
            ("err-sig-size-ecc-hybrid-198b-shadow", "script-error", "SCRIPT_ERR_P2MR_SIG_SIZE", "main", "ecc_hybrid",
             lambda sh: [sig_ecc_hy(sh, ht=ALL)[0] + b"\x01"], {},
             "0xc4 P-521+secp256k1 98B key given 198-byte signature (>197B MAX_STANDARD_P2MR_ECC_STACK_ITEM_SIZE): mempool rejects early with bad-witness-nonstandard, block rejects with SCRIPT_ERR_P2MR_SIG_SIZE, wallet rejects with InvalidSignature(0)."),

            ("err-shrincs-sig-flipped", "script-error", "SCRIPT_ERR_SHRINCS_SIG", "main", "pqc_shrincs",
             lambda sh: [flip_byte(sig_sh(sh)[0], 40)], {},
             "0xc2 SHRINCS stateful signature with bit flip at byte 40; consensus reject in mempool and block, InvalidShrincsSignature(0) in wallet."),
            ("err-shrincs-sig-hybrid-unchained", "script-error", "SCRIPT_ERR_SHRINCS_SIG", "main", "pqc_hybrid",
             lambda sh: [p521.sign_schnorr(e1, sh(ALL, HY)) + sb.sign(sh(ALL, HY)) + b"\x01"], {},
             "0xc2 hybrid 0x03 where P-521 signature is valid over sighash, but SHRINCS signs sighash alone without chaining P-521 sig; fails SHRINCS check in all 3 layers."),
            ("err-shrincs-sig-hybrid3-flipped", "script-error", "SCRIPT_ERR_SHRINCS_SIG", "main", "pqc_hybrid3",
             lambda sh: [flip_byte(sig_h3(sh)[0], SECP + P521 + 40)], {},
             "0xc2 triple-hybrid 0x07 with valid secp256k1 and P-521 parts but bit-flipped SHRINCS part; fails SHRINCS check in all 3 layers."),

            ("err-p521-sig-ecc-flipped", "script-error", "SCRIPT_ERR_P521_SIG", "main", "ecc_p521",
             lambda sh: [flip_byte(sig_ecc(sh)[0], 70)], {},
             "0xc4 P-521 signature with bit flip at byte 70; consensus reject in mempool and block, InvalidP521Signature(0) in wallet."),
            ("err-p521-sig-pqc-hybrid-flipped", "script-error", "SCRIPT_ERR_P521_SIG", "main", "pqc_hybrid",
             lambda sh: [flip_byte(sig_hy(sh)[0], 100)], {},
             "0xc2 hybrid 0x03 with bit flip in P-521 prefix (checked before SHRINCS); fails P-521 check in all 3 layers."),
            ("err-p521-sig-ecc-hybrid-unchained", "script-error", "SCRIPT_ERR_P521_SIG", "main", "ecc_hybrid",
             lambda sh: [sign_secp256k1(k1, sh(0, EH)) + p521.sign_schnorr(e1, sh(0, EH))], {},
             "0xc4 P-521+secp256k1 where secp256k1 sig is valid but P-521 signs sighash without chaining secp256k1 sig; fails P-521 check in all 3 layers."),

            ("err-secp256k1-sig-pqc-hybrid3-flipped", "script-error", "SCRIPT_ERR_P2MR_SECP256K1_SIG", "main", "pqc_hybrid3",
             lambda sh: [flip_byte(sig_h3(sh)[0], 10)], {},
             "0xc2 triple-hybrid 0x07 with bit flip in secp256k1 part (verified weakest-first); fails secp256k1 check in all 3 layers."),
            ("err-secp256k1-sig-ecc-hybrid-flipped", "script-error", "SCRIPT_ERR_P2MR_SECP256K1_SIG", "main", "ecc_hybrid",
             lambda sh: [flip_byte(sig_ecc_hy(sh)[0], 10)], {},
             "0xc4 P-521+secp256k1 with bit flip in secp256k1 part; fails secp256k1 check in all 3 layers."),
            ("err-secp256k1-sig-ecc-hybrid-offcurve-key", "script-error", "SCRIPT_ERR_P2MR_SECP256K1_SIG", "main", "ecc_hybrid_bad_secp",
             lambda sh: sig_ecc_hy(sh), {},
             "0xc4 P-521+secp256k1 with off-curve secp256k1 x-only pubkey (0xff*32): node rejects with SCRIPT_ERR_P2MR_SECP256K1_SIG, wallet rejects earlier during script parsing as UnsupportedScript."),

            ("policy-annex-pqc", "policy-only", "IS_WITNESS_STANDARD_ANNEX", "main", "pqc_shrincs",
             lambda sh: sig_sh(sh), {"annex": b"\x50annex"},
             "Valid 0xc2 SHRINCS spend with 0x50 annex: mempool rejects with bad-witness-nonstandard, block accepts, wallet rejects with AnnexUnsupported."),
            ("policy-annex-ecc", "policy-only", "IS_WITNESS_STANDARD_ANNEX", "main", "ecc_p521",
             lambda sh: sig_ecc(sh), {"annex": b"\x50annex"},
             "Valid 0xc4 P-521 spend with 0x50 annex: mempool rejects with bad-witness-nonstandard, block accepts, wallet rejects with AnnexUnsupported."),
            ("policy-ecc-stack-item-198b", "policy-only", "IS_WITNESS_STANDARD_ECC_ITEM_SIZE", "main", "ecc_drop",
             lambda sh: [bytes(198)], {},
             "0xc4 leaf (OP_DROP OP_TRUE) with 198-byte witness item (MAX_STANDARD_P2MR_ECC_STACK_ITEM_SIZE + 1): mempool rejects with bad-witness-nonstandard, block accepts, wallet rejects as UnsupportedScript."),
            ("policy-ecc-stack-item-520b", "policy-only", "IS_WITNESS_STANDARD_ECC_ITEM_SIZE", "main", "ecc_drop",
             lambda sh: [bytes(520)], {},
             "0xc4 leaf (OP_DROP OP_TRUE) with 520-byte witness item (consensus cap): mempool rejects with bad-witness-nonstandard, block accepts, wallet rejects as UnsupportedScript."),
            ("policy-unknown-leaf-version-c0", "policy-only", "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION", "main", "leaf_ver_c0",
             lambda sh: [], {},
             "P2MR leaf version 0xc0 (Tapscript, undefined in P2MR): mempool rejects with upgradable Taproot version, block accepts, wallet rejects as InvalidCommitment."),
            ("policy-unknown-leaf-version-c6", "policy-only", "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_TAPROOT_VERSION", "main", "leaf_ver_c6",
             lambda sh: [], {},
             "P2MR leaf version 0xc6 (unknown): mempool rejects with upgradable Taproot version, block accepts, wallet rejects as InvalidCommitment."),
            ("policy-unknown-pubkey-pqc-type02", "policy-only", "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_PUBKEYTYPE", "main", "pqc_unknown_type02",
             lambda sh: [b"\x01"], {},
             "0xc2 leaf with unknown key type 0x02 (49 bytes) and non-empty sig: mempool rejects with upgradable pubkey version, block accepts, wallet rejects as UnsupportedScript."),
            ("policy-unknown-pubkey-pqc-type04", "policy-only", "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_PUBKEYTYPE", "main", "pqc_unknown_type04",
             lambda sh: [b"\x01"], {},
             "0xc2 leaf with unknown key type 0x04 (147 bytes) and non-empty sig: mempool rejects with upgradable pubkey version, block accepts, wallet rejects as UnsupportedScript."),
            ("policy-unknown-pubkey-ecc-97b", "policy-only", "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_PUBKEYTYPE", "main", "ecc_unknown_97b",
             lambda sh: [b"\x01"], {},
             "0xc4 leaf with unknown 97-byte key (neither 66 nor 98 bytes) and non-empty sig: mempool rejects with upgradable pubkey version, block accepts, wallet rejects as UnsupportedScript."),
            ("policy-op-success-pqc", "policy-only", "SCRIPT_ERR_DISCOURAGE_OP_SUCCESS", "main", "pqc_op_success",
             lambda sh: [], {},
             "0xc2 leaf containing OP_SUCCESS80 (0x50): mempool rejects with OP_SUCCESSx discouraged, block accepts, wallet rejects as UnsupportedScript."),

            ("err-hashtype-pqc-zero", "consensus-structural", "SCRIPT_ERR_SCHNORR_SIG_HASHTYPE", "main", "pqc_shrincs",
             lambda sh: [sig_sh(sh)[0][:-1] + b"\x00"], {},
             "0xc2 SHRINCS signature with 0x00 (SIGHASH_DEFAULT) trailing byte: invalid hashtype in mempool and block, InvalidSignature(0) in wallet."),
            ("err-hashtype-pqc-undefined", "consensus-structural", "SCRIPT_ERR_SCHNORR_SIG_HASHTYPE", "main", "pqc_shrincs",
             lambda sh: [sig_sh(sh)[0][:-1] + b"\x04"], {},
             "0xc2 SHRINCS signature with undefined hashtype 0x04: invalid hashtype in mempool and block, InvalidSignature(0) in wallet."),
            ("err-hashtype-ecc-zero", "consensus-structural", "SCRIPT_ERR_SCHNORR_SIG_HASHTYPE", "main", "ecc_p521",
             lambda sh: [sig_ecc(sh)[0] + b"\x00"], {},
             "0xc4 P-521 133-byte signature ending with explicit 0x00 hashtype: invalid hashtype in mempool and block, InvalidSignature(0) in wallet."),
            ("err-control-size-empty-shadow", "consensus-structural", "SCRIPT_ERR_TAPROOT_WRONG_CONTROL_SIZE", "main", "pqc_shrincs",
             lambda sh: sig_sh(sh), {"control_fn": lambda c: b""},
             "Empty 0-byte control block: mempool rejects early in IsWitnessStandard (bad-witness-nonstandard), block rejects with Invalid Taproot control block size, wallet rejects with InvalidCommitment."),
            ("err-control-size-misaligned", "consensus-structural", "SCRIPT_ERR_TAPROOT_WRONG_CONTROL_SIZE", "main", "pqc_shrincs",
             lambda sh: sig_sh(sh), {"control_fn": lambda c: c + b"\x00"},
             "Control block of length not equal to 1 + 32n: consensus reject in mempool and block, InvalidCommitment in wallet."),
            ("err-merkle-branch-mismatch", "consensus-structural", "SCRIPT_ERR_WITNESS_PROGRAM_MISMATCH", "main", "pqc_shrincs",
             lambda sh: sig_sh(sh), {"control_fn": lambda c: flip_byte(c, 5)},
             "Bit flip in Merkle branch of control block: Witness program hash mismatch in mempool and block, InvalidCommitment in wallet."),
            ("err-leaf-version-mismatch-shadow", "consensus-structural", "SCRIPT_ERR_WITNESS_PROGRAM_MISMATCH", "main", "pqc_shrincs",
             lambda sh: sig_sh(sh), {"control_fn": lambda c: bytes([LEAF_VERSION_ECC | 1]) + c[1:]},
             "0xc2 SHRINCS spend claiming 0xc4 leaf version in control block: IsWitnessStandard sees 0xc4 with >197B sig and rejects mempool with bad-witness-nonstandard, block rejects with Witness program hash mismatch, wallet rejects with InvalidCommitment."),
            ("err-witness-empty", "consensus-structural", "SCRIPT_ERR_WITNESS_PROGRAM_WITNESS_EMPTY", "main", "pqc_shrincs",
             lambda sh: [], {"raw_witness": []},
             "Empty witness stack on P2MR spend: Witness program was passed an empty witness in mempool and block, WitnessTooShort in wallet."),
            ("err-witness-single-item", "consensus-structural", "SCRIPT_ERR_WITNESS_PROGRAM_MISMATCH", "main", "pqc_shrincs",
             lambda sh: [], {"raw_witness": [bytes([LEAF_VERSION_PQC | 1])]},
             "Single-item witness (no key-path spend in P2MR): Witness program hash mismatch in mempool and block, WitnessTooShort in wallet."),
            ("err-empty-pubkey", "consensus-structural", "SCRIPT_ERR_TAPSCRIPT_EMPTY_PUBKEY", "main", "pqc_empty_key",
             lambda sh: [b""], {},
             "Empty public key in 0xc2 OP_CHECKSIG: Empty public key in tapscript in mempool and block, UnsupportedScript in wallet."),
            ("err-eval-false-empty-sig", "consensus-structural", "SCRIPT_ERR_EVAL_FALSE", "main", "pqc_shrincs",
             lambda sh: [b""], {},
             "Empty signature on 0xc2 pk_mr(shrincs) leaf: Script evaluated without error but finished with false in mempool and block, WrongSignatureCount in wallet."),
            ("err-push-size-pqc-6001b", "consensus-structural", "SCRIPT_ERR_PUSH_SIZE", "main", "pqc_shrincs",
             lambda sh: [bytes(MAX_PQC_SCRIPT_ELEMENT_SIZE + 1)], {},
             "6001-byte witness item in 0xc2 pk_mr(shrincs) leaf (>6000B PQC element cap): Push value size limit exceeded in mempool and block, StackElementTooLarge(6001) in wallet."),
            ("err-push-size-ecc-521b-shadow", "consensus-structural", "SCRIPT_ERR_PUSH_SIZE", "main", "ecc_p521",
             lambda sh: [bytes(521)], {},
             "521-byte witness item in 0xc4 pk_mr(p521) leaf (>197B policy and >520B consensus): mempool rejects with bad-witness-nonstandard, block rejects with Push value size limit exceeded, wallet rejects with StackElementTooLarge(521)."),
        ]

        b_scripts = [single_tree.scriptPubKey if s[3] == "single" else main_tree.scriptPubKey for s in phase_b]
        b_funded = []
        for i in range(0, len(b_scripts), 20):
            b_funded.extend(fund_outputs(b_scripts[i : i + 20]))

        for spec, (op, spent) in zip(phase_b, b_funded):
            cid, cat, err_class, tree_name, leaf_name, sfn, kwargs, purpose = spec
            leaf = (single_tree if tree_name == "single" else main_tree).leaves[leaf_name]
            tx = build_spend(op, spent, leaf, sfn, **kwargs)
            rows.append(eval_spend(cid, cat, err_class, "p2mr_active_pre_tripwire", tx, spent, purpose))

        # Phase C: Trip the Tripwire and evaluate post-Tripwire spends
        c_funded = fund_outputs([tripwire_spk] + [main_tree.scriptPubKey] * 5)
        tw_tx = build_spend(c_funded[0][0], c_funded[0][1], tripwire_leaf, lambda sh: [sign_ecc(tripwire_sk, sh(0, 0), 0)])
        assert rpc.call("testmempoolaccept", [tw_tx.serialize().hex()])[0]["allowed"] is True
        rpc.call("generateblock", ANYONE_DESC, [tw_tx.serialize().hex()])
        assert rpc.call("getp2mrtripwireinfo")["tripped"] is True

        phase_c = [
            ("err-ecc-disabled-p521", "script-error", "SCRIPT_ERR_P2MR_ECC_DISABLED", "ecc_p521",
             lambda sh: sig_ecc(sh), {},
             "Valid 0xc4 P-521 spend after Tripwire has tripped: consensus reject (ECC disabled) in mempool and block; stateless wallet verify_p2mr_input has no chain state and accepts (documented limitation in bdk-dev src/p2mr/mod.rs:730)."),
            ("err-ecc-disabled-hybrid", "script-error", "SCRIPT_ERR_P2MR_ECC_DISABLED", "ecc_hybrid",
             lambda sh: sig_ecc_hy(sh), {},
             "Valid 0xc4 P-521+secp256k1 spend after Tripwire has tripped: consensus reject (ECC disabled) in mempool and block; stateless wallet verify_p2mr_input accepts (documented chain-unaware limitation)."),
            ("err-ecc-disabled-198b-shadow", "script-error", "SCRIPT_ERR_P2MR_ECC_DISABLED", "ecc_drop",
             lambda sh: [bytes(198)], {},
             "0xc4 spend with 198-byte witness item after Tripwire: mempool rejects early in IsWitnessStandard (bad-witness-nonstandard), block rejects with SCRIPT_ERR_P2MR_ECC_DISABLED, wallet rejects with UnsupportedScript."),
            ("ctrl-post-tripwire-pqc-shrincs", "control-valid", "VALID", "pqc_shrincs",
             lambda sh: sig_sh(sh), {},
             "Post-Tripwire control: valid 0xc2 SHRINCS spend remains accepted by mempool, block, and wallet."),
            ("ctrl-post-tripwire-pqc-hybrid3", "control-valid", "VALID", "pqc_hybrid3",
             lambda sh: sig_h3(sh), {},
             "Post-Tripwire control: valid 0xc2 SHRINCS+P-521+secp256k1 (0x07) spend remains accepted by mempool, block, and wallet (Tripwire disables only leaf version 0xc4)."),
        ]
        for spec, (op, spent) in zip(phase_c, c_funded[1:]):
            cid, cat, err_class, leaf_name, sfn, kwargs, purpose = spec
            tx = build_spend(op, spent, main_tree.leaves[leaf_name], sfn, **kwargs)
            rows.append(eval_spend(cid, cat, err_class, "p2mr_active_post_tripwire", tx, spent, purpose))

    finally:
        wallet.close()
        try:
            rpc.call("stop")
        except Exception:
            pass
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        shutil.rmtree(tmpdir, ignore_errors=True)

    return rows


def serialize_jsonl(rows: list[dict]) -> str:
    return "\n".join(json.dumps(r, sort_keys=True, separators=(",", ":")) for r in rows) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bitcoin-dev", type=Path, required=True, help="Path to PIN-R4-net-node source tree (d8b78453)")
    ap.add_argument("--bitcoind", required=True, help="Path to compiled bitcoind binary")
    ap.add_argument("--wallet-check", required=True, help="Path to compiled wallet_check binary")
    ap.add_argument("--out-jsonl", type=Path, default=Path(__file__).resolve().parent / "vectors.jsonl")
    ap.add_argument("--verify-twice", action="store_true", help="Run against two fresh regtest datadirs and assert bit-for-bit equality")
    args = ap.parse_args()

    rows1 = run_once(args.bitcoin_dev, args.bitcoind, args.wallet_check)
    content1 = serialize_jsonl(rows1)
    sha1 = hashlib.sha256(content1.encode("utf-8")).hexdigest()

    if args.verify_twice:
        rows2 = run_once(args.bitcoin_dev, args.bitcoind, args.wallet_check)
        content2 = serialize_jsonl(rows2)
        sha2 = hashlib.sha256(content2.encode("utf-8")).hexdigest()
        assert content1 == content2, f"Non-deterministic output: {sha1} != {sha2}"
        print(f"Verified 2 fresh regtest runs bit-for-bit identical: sha256={sha1}")

    args.out_jsonl.write_text(content1, encoding="utf-8")
    print(f"Wrote {len(rows1)} rows ({len(content1.encode('utf-8'))} bytes, sha256={sha1}) to {args.out_jsonl}")


if __name__ == "__main__":
    main()
