#!/usr/bin/env python3
"""TASK-965898: run the pinned check.fuzz("proposed", 20000) (1,000,000 mutants, as check.py does) on the pinned model and
on the mutant without model.py L324, and count accepted mutants that spend one outpoint twice, with what the fuzzer
counted for them. Run from a copy of scripts/sharing:  python3 /work/repro/fuzz_dups.py pin|mutant
"""
import sys
from pathlib import Path
from types import ModuleType
sys.path.insert(0, ".")
OLD = "need(self.tx.ins and len({x.outpoint for x in self.tx.ins}) == len(self.tx.ins))"
text = Path("model.py").read_text()
assert text.count(OLD) == 1
if sys.argv[1] == "mutant":
    text = text.replace(OLD, "need(self.tx.ins)")
model = sys.modules["model"] = ModuleType("model")
exec(text, model.__dict__)
import check

dups, kinds = [], {}
valid = model.Validator.valid
def spy(self, only=None):
    ok = valid(self, only)
    if ok and only is None and len({x.outpoint for x in self.tx.ins}) < len(self.tx.ins):
        dups.append(self)
    return ok
model.Validator.valid = spy
seen = check.fuzz("proposed", int(sys.argv[2]) if len(sys.argv) > 2 else 20000)
print(sys.argv[1], dict(seen))
# The fuzzer validates each accepted mutant once overall (v) and once per input; keep one per transaction.
uniq = {id(v.tx): v for v in dups}
print(f"accepted validations with a repeated outpoint: {len(dups)}, transactions: {len(uniq)}")
for v in list(uniq.values())[:5]:
    tx = v.tx
    rep = [i for i, x in enumerate(tx.ins) if [y.outpoint for y in tx.ins].count(x.outpoint) > 1]
    print(f"  inputs {len(tx.ins)}, repeated at {rep}, checks passed (key prefix, input, type, codesep): "
          f"{[(k[:2].hex(), i, hex(t), c) for k, i, t, c in v.passed]}")
