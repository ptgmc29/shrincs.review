#!/usr/bin/env python3
"""TASK-965898: the pinned mutants.run() on one more mutant, "outpoints may repeat" (the distinct-outpoint rule of
model.py L324 removed), next to the pinned "nothing" row and one pinned mutant as controls.
Run from scripts/sharing:  python3 /work/repro/mutant.py
"""
import sys
sys.path.insert(0, ".")
import mutants

OLD = "need(self.tx.ins and len({x.outpoint for x in self.tx.ins}) == len(self.tx.ins))"
rows = [
    ("nothing", "", ""),
    ("outpoints may repeat", OLD, "need(self.tx.ins)"),
    ("... the outpoint of ANYONECANPAY", "m.append(x.outpoint + ", "m.append("),
]
for name, old, new in rows:
    sys.modules.pop("check", None)  # mutants.run() expects a fresh process per mutant (Pool, maxtasksperchild=1)
    print(mutants.run(name, old, new), flush=True)
