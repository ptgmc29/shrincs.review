#!/usr/bin/env python3
"""Count public-key byte lengths in the pinned hashstone shrincs_vectors.json."""
import json
import sys
from collections import Counter

path = sys.argv[1] if len(sys.argv) > 1 else "shrincs_vectors.json"
with open(path) as f:
    rows = json.load(f)
lengths = Counter(len(row["pubkey"]) // 2 for row in rows)
print(f"rows: {len(rows)}")
print(f"pubkey lengths (bytes): {dict(sorted(lengths.items()))}")
print(f"valid: {Counter(row['valid'] for row in rows)}")
assert len(rows) == 44 and lengths == {48: 44}
