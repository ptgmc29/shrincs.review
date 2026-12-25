#!/usr/bin/env python3
"""Own minimal tx-witness extractor for pinned p2mr_script_vectors.json rows (FND-203977).

Parses the raw segwit transaction of a chosen row and prints the witness stack of
its last input (the P2MR spend): lengths, and the leaf script + control block
decoded by hand (OP_* names from the pinned interpreter's opcode list).
Written by the finding's author; runs on pinned data only, no contributor code.
"""
import json
import sys

VECTORS = "pins/bitcoin-dev/p2mr_script_vectors.json"

OPNAMES = {0x00:"OP_0",0x51:"OP_1",0x52:"OP_2",0x60:"OP_16",0x6e:"OP_2DUP",0x75:"OP_DROP",
           0x76:"OP_DUP",0x7f:"OP_RESERVED",0x88:"OP_EQUALVERIFY",0x91:"OP_EQUAL",
           0x93:"OP_NOT",0x9c:"OP_NUMEQUAL",0xa8:"OP_SHA256",0xab:"OP_CODESEPARATOR",
           0xac:"OP_CHECKSIG",0xad:"OP_CHECKSIGVERIFY",0xba:"OP_CHECKSIGADD"}

def read_varint(b, i):
    n = b[i]; i += 1
    if n < 0xfd:
        return n, i
    width = {0xfd: 2, 0xfe: 4, 0xff: 8}[n]
    return int.from_bytes(b[i:i+width], "little"), i + width

def decode_script(s):
    out, i = [], 0
    while i < len(s):
        op = s[i]; i += 1
        if 1 <= op <= 75:
            out.append(f"PUSHDATA({op})[{s[i:i+op].hex()[:96]}{'...' if op>48 else ''}]"); i += op
        elif op == 0x4c:
            n, i = read_varint(s, i); out.append(f"PUSHDATA1({n})"); i += n
        else:
            out.append(OPNAMES.get(op, f"OP_{op:02x}"))
    return " ".join(out)

def witness_of_last_input(txhex):
    b = bytes.fromhex(txhex); i = 4
    segwit = b[i] == 0 and b[i+1] == 1
    if segwit:
        i += 2
    nin, i = read_varint(b, i)
    for _ in range(nin):
        i += 36
        sl, i = read_varint(b, i); i += sl + 4
    nout, i = read_varint(b, i)
    for _ in range(nout):
        i += 8
        sl, i = read_varint(b, i); i += sl
    inputs = []
    for _ in range(nin):
        cnt, i = read_varint(b, i)
        items = []
        for _ in range(cnt):
            l, i = read_varint(b, i)
            items.append(b[i:i+l]); i += l
        inputs.append(items)
    return inputs

if __name__ == "__main__":
    rows = json.load(open(VECTORS))
    for want in [int(x) for x in sys.argv[1:]] or [19, 20, 64, 79, 133]:
        r = rows[want]
        print(f"row {want} (0-based): {r.get('comment')}")
        wit = witness_of_last_input(r["tx"])
        for idx, items in enumerate(wit):
            if not items:
                continue
            print(f"  input {idx}: {len(items)} witness items")
            for j, it in enumerate(items):
                tag = "script" if j == len(items) - 2 else ("control" if j == len(items) - 1 else "arg")
                print(f"    [{tag}] {len(it)} bytes: {it.hex()[:128]}{'...' if len(it)>64 else ''}")
        script = wit[-1][-2] if wit and wit[-1] else b""
        ctrl = wit[-1][-1] if wit and wit[-1] else b""
        print(f"  leaf script decoded: {decode_script(script)}")
        if ctrl:
            print(f"  control block: version byte 0x{ctrl[0]:02x}, m={(len(ctrl)-1)//32} depths")
        print()
