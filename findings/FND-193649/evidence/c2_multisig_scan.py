# For every script-path spend (success and failure) in the given vector files, take the leaf
# script (second-to-last witness item, after dropping an annex), decode its opcodes, and list
# every leaf that contains OP_CHECKMULTISIG (0xae) or OP_CHECKMULTISIGVERIFY (0xaf), noting
# whether the opcode sits inside an OP_IF/OP_NOTIF branch. Usage: python3 -I c2_multisig_scan.py FILE...
import json, sys

def ops(b):
    i, out = 0, []
    while i < len(b):
        o = b[i]; i += 1
        if 1 <= o <= 75: i += o
        elif o == 0x4c: i += 1 + b[i]
        elif o == 0x4d: i += 2 + int.from_bytes(b[i:i+2], 'little')
        elif o == 0x4e: i += 4 + int.from_bytes(b[i:i+4], 'little')
        if i > len(b): raise ValueError('truncated push')
        out.append(o)
    return out

for f in sys.argv[1:]:
    rows = json.load(open(f))
    leaves = bad = 0
    for ri, row in enumerate(rows):
        for side in ('success', 'failure'):
            s = row.get(side) if isinstance(row, dict) else None
            if not s: continue
            w = list(s.get('witness', []))
            if len(w) >= 2 and w[-1][:2] == '50': w = w[:-1]   # annex
            if len(w) < 2: continue                            # key-path spend
            leaf, lv = bytes.fromhex(w[-2]), w[-1][:2]
            leaves += 1
            try: o = ops(leaf)
            except ValueError:
                bad += 1
                if b'\xae' in leaf or b'\xaf' in leaf: print('UNPARSEABLE leaf with 0xae/0xaf', ri, side)
                continue
            if 0xae in o or 0xaf in o:
                depth, in_branch = 0, False
                for op in o:
                    if op in (0x63, 0x64): depth += 1
                    elif op == 0x68: depth -= 1
                    elif op in (0xae, 0xaf) and depth > 0: in_branch = True
                print(f.split('/')[-1], 'entry', ri, side, 'control', lv, 'leaf', leaf.hex(),
                      'IN-BRANCH' if in_branch else 'not in a branch', '|', row.get('comment', ''))
    print(f.split('/')[-1], 'script-path leaves:', leaves, 'unparseable:', bad)
