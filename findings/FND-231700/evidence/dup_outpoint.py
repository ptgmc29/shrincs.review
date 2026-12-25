#!/usr/bin/env python3
"""TASK-965898: one coin spent twice under the single-input (ANYONECANPAY) types, in the pinned scripts/sharing/model.py.

Run from scripts/sharing:  python3 /work/repro/dup_outpoint.py
1. Two inputs with the same outpoint, amount, script tree, sequence and witness: compare sighashes per type.
2. One ordinary 0x81 signature, made for input 0, placed on both inputs: does each input's script pass (run),
   and is the transaction valid (valid, which holds the distinct-outpoint rule at model.py L324)?
3. The same with a record (0x91) that lists the one 0x81 sighash, on both inputs.
4. Control: the same two inputs with distinct outpoints.
"""
import sys
sys.path.insert(0, ".")
import model
from model import ALL, NONE, SINGLE, ANYONECANPAY, RECORD, CHECKSIG, PQC, Input, Tx, Validator, sighash, sign, typed

KEY = bytes(range(48))
SCRIPT = model.script(typed(KEY), CHECKSIG) if hasattr(model, "script") else None


def leaf_root(code):
    return model.leaf_hash(PQC, code)


def make(outpoints, arg, outs=(b"\x01" * 9, b"\x02" * 9)):
    code = bytes([1 + 48]) + typed(KEY) + bytes([CHECKSIG]) if SCRIPT is None else SCRIPT
    root = leaf_root(code)
    ins = [Input(o, root, [arg, code, bytes([PQC])]) for o in outpoints]
    return Tx(ins, list(outs)), code


def check_row(label, tx):
    v = Validator(tx)
    runs = []
    for i in range(len(tx.ins)):
        try:
            v.run(i)
            runs.append("pass")
        except model.Invalid:
            runs.append("fail")
    print(f"{label}: run(0)={runs[0]} run(1)={runs[1]} valid()={Validator(tx).valid()} "
          f"valid(only=1)={Validator(tx).valid(only=1)}")


same = [b"\xaa" * 36, b"\xaa" * 36]
distinct = [b"\xaa" * 36, b"\xbb" * 36]

print("== 1. sighash of input 0 vs input 1, same outpoint, amount, tree, sequence and witness")
tx, _ = make(same, b"\x00")
for kind in model.TYPES:
    for flag in (0, RECORD):
        k = kind | flag
        eq = sighash(tx, 0, k) == sighash(tx, 1, k)
        print(f"  type 0x{k:02x}: {'equal' if eq else 'differ'}")
tx_same_outs, _ = make(same, b"\x00", outs=(b"\x01" * 9, b"\x01" * 9))
print(f"  type 0x83 with outs[0] == outs[1]: {'equal' if sighash(tx_same_outs, 0, 0x83) == sighash(tx_same_outs, 1, 0x83) else 'differ'}")

print("\n== 2. one ordinary signature for input 0 on both inputs")
for kind in (0x81, 0x82, 0x83, 0x01):
    tx, _ = make(same, b"\x00")
    m = sighash(tx, 0, kind)
    arg = bytes([kind]) + sign(KEY, m)
    for x in tx.ins:
        x.witness[0] = arg
    check_row(f"  same outpoint, type 0x{kind:02x}", tx)

print("\n== 3. one record (0x91) listing input 0's 0x81 sighash, on both inputs")
tx, _ = make(same, b"\x00")
m = sighash(tx, 0, 0x91)
rec = bytes([0x91]) + KEY + bytes([1]) + m
sig = sign(KEY, model.list_hash(KEY, [m]))
rec += len(sig).to_bytes(2, "little") + sig
for x in tx.ins:
    x.witness[0] = rec
check_row("  same outpoint, record 0x91", tx)

print("\n== 4. control: distinct outpoints")
for kind in (0x81, 0x82):
    tx, _ = make(distinct, b"\x00")
    m = sighash(tx, 0, kind)
    arg = bytes([kind]) + sign(KEY, m)
    for x in tx.ins:
        x.witness[0] = arg
    print(f"  type 0x{kind:02x}: sighash(0) == sighash(1): {sighash(tx, 0, kind) == sighash(tx, 1, kind)}")
    check_row(f"  distinct outpoints, input 0's signature on both, type 0x{kind:02x}", tx)
    tx.ins[1].witness[0] = bytes([kind]) + sign(KEY, sighash(tx, 1, kind))
    check_row(f"  distinct outpoints, each its own signature, type 0x{kind:02x}", tx)
