#!/usr/bin/env python3
"""Independent, stdlib-only census and signature checks for TASK-131183.

This script reads pinned public data. It does not import or execute upstream code.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
from pathlib import Path

NOTES = Path(os.environ.get(
    "SHRINCS_NOTES_DIR",
    "/work/scratch/crypto-notes/notes/000011-bitcoin-upgrade",
))
NODE = Path(os.environ.get("SHRINCS_NODE_DIR", "/work/scratch/bitcoin-dev"))


def sha(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def tagged(tag: bytes, *parts: bytes) -> bytes:
    prefix = sha(tag) * 2
    return sha(prefix + b"".join(parts))


class Cursor:
    def __init__(self, data: bytes):
        self.data = data
        self.pos = 0

    def read(self, size: int) -> bytes:
        assert size >= 0 and self.pos + size <= len(self.data), (self.pos, size, len(self.data))
        result = self.data[self.pos:self.pos + size]
        self.pos += size
        return result

    def byte(self) -> int:
        return self.read(1)[0]

    def varint(self) -> int:
        first = self.byte()
        if first < 253:
            return first
        size = {253: 2, 254: 4, 255: 8}[first]
        return int.from_bytes(self.read(size), "little")

    def varbytes(self) -> bytes:
        return self.read(self.varint())


def parse_tx(raw: bytes) -> dict:
    c = Cursor(raw)
    version = c.read(4)
    segwit = c.data[c.pos:c.pos + 2] == b"\x00\x01"
    if segwit:
        c.read(2)
    inputs = []
    for _ in range(c.varint()):
        inputs.append({
            "outpoint": c.read(36),
            "script": c.varbytes(),
            "sequence": c.read(4),
            "witness": [],
        })
    outputs = []
    for _ in range(c.varint()):
        amount = c.read(8)
        spk = c.varbytes()
        outputs.append({"amount": amount, "spk": spk, "raw": amount + compact(len(spk)) + spk})
    if segwit:
        for txin in inputs:
            txin["witness"] = [c.varbytes() for _ in range(c.varint())]
    locktime = c.read(4)
    assert c.pos == len(raw), (c.pos, len(raw))
    return {"version": version, "inputs": inputs, "outputs": outputs, "locktime": locktime}


def compact(number: int) -> bytes:
    if number < 253:
        return bytes([number])
    if number <= 0xFFFF:
        return b"\xfd" + number.to_bytes(2, "little")
    if number <= 0xFFFFFFFF:
        return b"\xfe" + number.to_bytes(4, "little")
    return b"\xff" + number.to_bytes(8, "little")


def instructions(script: bytes):
    c = Cursor(script)
    result = []
    while c.pos < len(script):
        op = c.byte()
        data = None
        if op <= 75:
            data = c.read(op)
        elif op == 76:
            data = c.read(c.byte())
        elif op == 77:
            data = c.read(int.from_bytes(c.read(2), "little"))
        elif op == 78:
            data = c.read(int.from_bytes(c.read(4), "little"))
        result.append((op, data))
    return result


def leaf_parts(items: list[bytes]):
    """Return arguments, script, control, annex using the source-independent witness layout."""
    if len(items) < 2:
        raise ValueError("short witness")
    items = list(items)
    annex = items.pop() if len(items) >= 3 and items[-1][:1] == b"\x50" else None
    if len(items) < 2:
        raise ValueError("short witness after annex")
    return items[:-2], items[-2], items[-1], annex


def census_p2mr():
    path = NODE / "src/test/data/p2mr_script_vectors.json"
    rows = json.loads(path.read_text())
    versions = {}
    with_separator = []
    raw_ab = 0
    malformed = 0
    for index, row in enumerate(rows):
        tx = parse_tx(bytes.fromhex(row["tx"]))
        try:
            _, script, control, _ = leaf_parts(tx["inputs"][0]["witness"])
            ops = instructions(script)
        except (ValueError, AssertionError):
            malformed += 1
            continue
        version = control[0] & 0xFE if control else None
        versions[version] = versions.get(version, 0) + 1
        raw_ab += 0xAB in script
        if any(op == 0xAB for op, _ in ops):
            with_separator.append(index)
    hybrid_path = NODE / "src/test/data/p2mr_hybrid_secp256k1_vectors.json"
    hybrid = json.loads(hybrid_path.read_text())["vectors"]
    hybrid_separator = [i for i, row in enumerate(hybrid)
                        if any(op == 0xAB for op, _ in instructions(bytes.fromhex(row["leaf_script"])))]
    return {
        "script_vectors": len(rows),
        "versions": {("none" if k is None else hex(k)): v for k, v in sorted(versions.items(), key=lambda x: str(x[0]))},
        "separator_opcode_rows": with_separator,
        "malformed_or_short": malformed,
        "raw_0xab_rows_including_push_payloads": raw_ab,
        "hybrid_vectors": len(hybrid),
        "hybrid_separator_opcode_rows": hybrid_separator,
    }


def census_core():
    rows = [json.loads(line) for line in (NOTES / "scripts/bips/core.jsonl").read_text().splitlines()]
    spends = 0
    separator_spends = []
    before_signature = []
    branch_spends = []
    for line_number, row in enumerate(rows, 1):
        tx = parse_tx(bytes.fromhex(row["tx"]))
        for result in ("success", "failure"):
            if result not in row:
                continue
            spends += 1
            try:
                _, script, _, _ = leaf_parts([bytes.fromhex(x) for x in row[result]])
                ops = instructions(script)
            except (ValueError, AssertionError):
                continue
            opcodes = [op for op, _ in ops]
            if any(op in (0x63, 0x64, 0x67, 0x68) for op in opcodes):
                branch_spends.append((line_number, result))
            if 0xAB not in opcodes:
                continue
            separator_spends.append((line_number, result, row["comment"]))
            first_separator = opcodes.index(0xAB)
            signature_positions = [i for i, op in enumerate(opcodes) if op in (0xAC, 0xAD, 0xBA)]
            if any(first_separator < i for i in signature_positions):
                before_signature.append((line_number, result, row["comment"], first_separator, signature_positions))
    return {
        "rows": len(rows),
        "spends": spends,
        "separator_spends": len(separator_spends),
        "separator_rows": sorted({line for line, _, _ in separator_spends}),
        "separator_before_signature": before_signature,
        "conditional_opcode_spends": branch_spends,
    }


# Independent BIP 340 implementation, used only to check the public vectors.
P = 2**256 - 2**32 - 977
N = 2**256 - 0x14551231950B75FC4402DA1732FC9BEBF
G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)


def point_add(left, right):
    if left is None:
        return right
    if right is None:
        return left
    x1, y1 = left
    x2, y2 = right
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if left == right:
        slope = 3 * x1 * x1 * pow(2 * y1, -1, P) % P
    else:
        slope = (y2 - y1) * pow((x2 - x1) % P, -1, P) % P
    x3 = (slope * slope - x1 - x2) % P
    return x3, (slope * (x1 - x3) - y1) % P


def point_mul(scalar, point):
    result = None
    while scalar:
        if scalar & 1:
            result = point_add(result, point)
        point = point_add(point, point)
        scalar >>= 1
    return result


def lift_x(data: bytes):
    if len(data) != 32:
        return None
    x = int.from_bytes(data, "big")
    if x >= P:
        return None
    y = pow((pow(x, 3, P) + 7) % P, (P + 1) // 4, P)
    if y * y % P != (pow(x, 3, P) + 7) % P:
        return None
    if y % 2:
        y = P - y
    return x, y


def verify_bip340(pubkey: bytes, message: bytes, signature: bytes) -> bool:
    if len(signature) != 64:
        return False
    key = lift_x(pubkey)
    if key is None:
        return False
    r = int.from_bytes(signature[:32], "big")
    s = int.from_bytes(signature[32:], "big")
    if r >= P or s >= N:
        return False
    challenge = int.from_bytes(tagged(b"BIP0340/challenge", signature[:32] + pubkey + message), "big") % N
    point = point_add(point_mul(s, G), point_mul(N - challenge, key))
    return point is not None and point[1] % 2 == 0 and point[0] == r


def check_bip340_csv():
    results = []
    with (NOTES / "scripts/bips/bip340.csv").open() as handle:
        for row in csv.DictReader(handle):
            actual = verify_bip340(bytes.fromhex(row["public key"]), bytes.fromhex(row["message"]), bytes.fromhex(row["signature"]))
            expected = row["verification result"] == "TRUE"
            results.append((int(row["index"]), expected, actual))
    assert all(expected == actual for _, expected, actual in results), results
    return {"rows": len(results), "accepted": sum(actual for _, _, actual in results), "rejected": sum(not actual for _, _, actual in results)}


def sighash_bip342(tx: dict, prevouts: list[dict], input_index: int, hash_type: int,
                   script: bytes, leaf_version: int, codesep: int, annex: bytes | None) -> bytes:
    parts = [b"\x00", bytes([hash_type]), tx["version"], tx["locktime"]]
    output_type = 1 if hash_type == 0 else hash_type & 3
    if not hash_type & 0x80:
        parts.append(sha(b"".join(x["outpoint"] for x in tx["inputs"])))
        parts.append(sha(b"".join(x["amount"] for x in prevouts)))
        parts.append(sha(b"".join(compact(len(x["spk"])) + x["spk"] for x in prevouts)))
        parts.append(sha(b"".join(x["sequence"] for x in tx["inputs"])))
    if output_type not in (2, 3):
        parts.append(sha(b"".join(x["raw"] for x in tx["outputs"])))
    parts.append(bytes([2 + (annex is not None)]))
    if hash_type & 0x80:
        txin = tx["inputs"][input_index]
        spent = prevouts[input_index]
        parts.append(txin["outpoint"] + spent["amount"] + compact(len(spent["spk"])) + spent["spk"] + txin["sequence"])
    else:
        parts.append(input_index.to_bytes(4, "little"))
    if annex is not None:
        parts.append(sha(compact(len(annex)) + annex))
    if output_type == 3:
        parts.append(sha(tx["outputs"][input_index]["raw"]))
    leaf_hash = tagged(b"TapLeaf", bytes([leaf_version]), compact(len(script)) + script)
    parts.extend([leaf_hash, b"\x00", codesep.to_bytes(4, "little")])
    return tagged(b"TapSighash", *parts)


def check_core_separator_signature():
    rows = [json.loads(line) for line in (NOTES / "scripts/bips/core.jsonl").read_text().splitlines()]
    row = rows[105]
    assert row["comment"] == "sighash/codesep_pk"
    tx = parse_tx(bytes.fromhex(row["tx"]))
    prevouts = []
    for raw in row["prevouts"]:
        c = Cursor(bytes.fromhex(raw))
        amount = c.read(8)
        spk = c.varbytes()
        assert c.pos == len(c.data)
        prevouts.append({"amount": amount, "spk": spk})
    index = row["index"]
    results = {}
    for outcome in ("success", "failure"):
        _, script, control, annex = leaf_parts([bytes.fromhex(x) for x in row[outcome]])
        signature = bytes.fromhex(row[outcome][0])
        ops = instructions(script)
        pushed_keys = [data for _, data in ops if data is not None and len(data) == 32]
        assert len(pushed_keys) == 1
        hash_type = signature[64] if len(signature) == 65 else 0
        valid_positions = []
        for codesep in (0, 1, 2, 3, 6, 0xFFFFFFFE, 0xFFFFFFFF):
            message = sighash_bip342(tx, prevouts, index, hash_type, script, control[0] & 0xFE, codesep, annex)
            if verify_bip340(pushed_keys[0], message, signature[:64]):
                valid_positions.append(codesep)
        results[outcome] = {
            "signature_bytes": len(signature),
            "annex": annex is not None,
            "script_hex": script.hex(),
            "valid_codesep_candidates": valid_positions,
        }
    return results


def main():
    report = {
        "bip340_self_check": check_bip340_csv(),
        "core_census": census_core(),
        "core_codesep_pk_independent_verification": check_core_separator_signature(),
        "p2mr_census": census_p2mr(),
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
