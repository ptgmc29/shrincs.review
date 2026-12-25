#!/usr/bin/env python3
"""Census for FND-172004: witness-stack shape of the checked-in P2MR unit vectors.

Stdlib-only. Given the SHRINCSNET node source tree (default: ../../ as checked
out at PIN-R4-net-node, commit d8b78453361927175ce9c3c4465bd9294659f26a), it:

  1. decodes every transaction in src/test/data/p2mr_script_vectors.json and
     src/test/data/p2mr_hybrid_secp256k1_vectors.json and prints the
     input-0 witness item-count distribution (and the smallest item);
  2. counts rows whose witness has fewer than two items (the shapes that
     reach the interpreter's zero-item and one-item P2MR guards);
  3. lists every distinct recorded error / standard_error string and checks
     it appears verbatim in src/script/script_error.cpp (drift check);
  4. counts expectations of the empty-witness error and of P2MR-style
     witness v2 scriptPubKeys ("52 20" prefix) in src/test/data/script_tests.json.

No node code is built or run; nothing is mutated.
"""
import json
import re
import sys
from collections import Counter

NODE = sys.argv[1] if len(sys.argv) > 1 else "."


def witness_items(tx_hex):
    """Decode input-0 witness item lengths of a serialized segwit tx."""
    b = bytes.fromhex(tx_hex)
    pos = 4
    if b[pos] != 0 or b[pos + 1] != 1:
        raise ValueError("not a segwit transaction")
    pos += 2
    n_vin = b[pos]
    pos += 1
    for _ in range(n_vin):
        pos += 36
        script_len = b[pos]
        pos += 1 + script_len + 4
    n_vout = b[pos]
    pos += 1
    for _ in range(n_vout):
        pos += 8
        script_len = b[pos]
        pos += 1 + script_len
    n_items = b[pos]
    pos += 1
    items = []
    for _ in range(n_items):
        length = int.from_bytes(b[pos:pos + 2], "little")
        pos += 2
        items.append(length)
        pos += length
    return items


def census(path):
    with open(path) as f:
        doc = json.load(f)
    rows = doc if isinstance(doc, list) else doc["vectors"]
    counts = Counter(len(witness_items(row["tx"])) for row in rows)
    few = sum(1 for row in rows if len(witness_items(row["tx"])) < 2)
    smallest = min((min(witness_items(row["tx"])) for row in rows if witness_items(row["tx"])), default=0)
    print(f"{path}")
    print(f"  rows: {len(rows)}  witness item-count distribution: {dict(sorted(counts.items()))}")
    print(f"  rows with fewer than two witness items: {few}  smallest single item: {smallest} bytes")
    return rows


print(f"node tree: {NODE} (expected commit d8b78453361927175ce9c3c4465bd9294659f26a)")
rows_a = census(f"{NODE}/src/test/data/p2mr_script_vectors.json")
rows_b = census(f"{NODE}/src/test/data/p2mr_hybrid_secp256k1_vectors.json")

print("\nrecorded error strings vs src/script/script_error.cpp:")
strings = set()
for rows in (rows_a, rows_b):
    for row in rows:
        for key in ("error", "standard_error"):
            value = row.get(key)
            if value is not None:
                strings.add(value)
table = open(f"{NODE}/src/script/script_error.cpp").read()
missing = sorted(s for s in strings if f'"{s}"' not in table)
print(f"  distinct recorded strings: {len(strings)}  verbatim in script_error.cpp: {len(strings) - len(missing)}")
print(f"  missing (drift): {missing if missing else 'none'}")

with open(f"{NODE}/src/test/data/script_tests.json") as f:
    data = f.read()
print("\nwitness v0 expectations and v2 programs in script_tests.json:")
print(f"  WITNESS_PROGRAM_WITNESS_EMPTY rows: {data.count('WITNESS_PROGRAM_WITNESS_EMPTY')}")
print(f"  P2WSH empty-witness row: {data.count('P2WSH with empty witness')}")
print(f"  witness v2 outputs (52 20 script-pub-key prefix): {data.count('5220')}")
