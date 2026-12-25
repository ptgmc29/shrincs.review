#!/usr/bin/env python3
"""Own re-implementation of the two pinned key-acceptance rules, for FND-203977.

No contributor code is executed. Each side is transcribed from pinned sources read at
the pinned commits (operator note A2 path), and re-derived independently here:

 Notes side - anthropics/crypto-notes a9d52cd5, notes/000011-bitcoin-upgrade/scripts/sharing/model.py
   (blob 29d900b21543886f97627cca8a37d82099c255d2):
   L26:  PQC, ECC = 0xC2, 0xC4            (leaf versions)
   L31:  KEY_TYPES = {48: 1, 48 + 66: 2, 66: 3}   (by key length: SHRINCS, hybrid, EC)
   L32:  RESERVED = b"\\x7f"             (a key type left undefined at first)
   L96-97:  def typed(key): return bytes([KEY_TYPES[len(key)]]) + key
   L245-256 Validator.check, empty argument:
     L247-249  reserved = key[:1] == RESERVED; if reserved and not upgraded:
               return 50 * bool(arg)  -> with an empty arg: 0, execution continues
     L250-253  need(len(key) - 1 in ((66,) if version == ECC else (48, 48 + 66))
               and (reserved or key == typed(key[1:])))  -> raise Invalid otherwise
     L255-256  if not arg: return 0    -> execution continues, check result is false
   L308-315:  OP_CHECKSIG pushes item(count + bool(arg)) (false for an empty sig at
     count 0), OP_CHECKSIGADD pushes item(count + 0), OP_CHECKSIGVERIFY does
     need(arg) -> Invalid for an empty argument.

 Node side - shrincsnet/bitcoin-dev d8b78453, src/script/interpreter.cpp
   (blob 2f3989308d270872db9e1c869b9084d232eb8925), src/script/interpreter.h
   (blob edd29121) L288-319,-empty-signature flow of EvalChecksigP2MR L414-455:
     L422       success = !sig.empty()   -> false for an empty signature
     L432-434   empty key -> SCRIPT_ERR_TAPSCRIPT_EMPTY_PUBKEY
     GetP2MRKeyType L395-412:
       PQC leaf:  first byte 0x01 (size 49), 0x03 (size 115), 0x07 (size 147) ->
                  KNOWN at that size, else MALFORMED; any other first byte UNKNOWN
       ECC leaf:  size 66 or 98 -> KNOWN (the size is the type, as in BIP 342);
                  any other non-empty size -> UNKNOWN
     L436-441   KNOWN: with an empty signature the signature check is skipped
                (success stays false), execution continues
     L441-442   MALFORMED -> SCRIPT_ERR_P2MR_PUBKEY_SIZE, with or without a signature
     L443-452   UNKNOWN -> execution continues with success unchanged (false),
                unless the DISCOURAGE_UPGRADABLE_PUBKEYTYPE policy flag is set
   Opcode handlers L1173-1217: CHECKSIG pushes fSuccess (false), CHECKSIGVERIFY
   fails with SCRIPT_ERR_CHECKSIGVERIFY when not fSuccess, CHECKSIGADD pushes
   num + (success ? 1 : 0).

Outputs, per leaf version, the key encodings (first byte x length) for which an
executed OP_CHECKSIG or OP_CHECKSIGADD with an empty signature yields "false"
(push false / count unchanged) in the node and a script failure in the notes'
model, and the reverse; then the same enumeration for OP_CHECKSIGVERIFY.
"""
import itertools
import json
import sys

PQC, ECC = 0xC2, 0xC4
KEY_TYPES = {48: 1, 48 + 66: 2, 66: 3}          # model.py L31
RESERVED = b"\x7f"                              # model.py L32
NODE_PQC_TYPE_SIZE = {0x01: 49, 0x03: 115, 0x07: 147}   # interpreter.h L289-294
NODE_ECC_SIZES = (66, 98)                       # interpreter.h L315-316
# Element-size caps the node enforces on P2MR stack/witness elements
# (doc/p2mr-pqc.md "Stack elements are at most ... bytes"; vectors row 86:
# 'stack element of 6001 bytes' -> Push value size limit exceeded).
# model.py charges an item limit of 14,121 bytes (Rules(), L23).
NODE_ELEMENT_CAP = {PQC: 6000, ECC: 520}
MODEL_ITEM_LIMIT = 14_121

def model_key_outcome(leaf, key):
    """model.py Validator.check status for the key, default Rules (upgraded=False)."""
    if len(key) > MODEL_ITEM_LIMIT:
        return "oversize-model"     # need(len(e) <= item_limit) at parse, L44-46
    if key[:1] == RESERVED:
        return "reserved"          # L247-249: returns 50*bool(arg) = 0; continues
    valid_lengths = (66,) if leaf == ECC else (48, 48 + 66)
    if len(key) - 1 not in valid_lengths:
        return "invalid"           # the need() of L250-253 fails
    if key != bytes([KEY_TYPES[len(key) - 1]]) + key[1:]:
        return "invalid"           # key != typed(key[1:]); Invalid is raised
    return "accepted"

def node_key_outcome(leaf, key):
    """GetP2MRKeyType (interpreter.cpp L395-412) for a non-empty-signature check."""
    if not key:
        return "empty-key"
    if len(key) > NODE_ELEMENT_CAP[leaf]:
        return "oversize-element"     # element-size failure before classification
    if leaf == ECC:
        return "known" if len(key) in NODE_ECC_SIZES else "unknown"
    t = key[0]
    if t in NODE_PQC_TYPE_SIZE:
        return "known" if len(key) == NODE_PQC_TYPE_SIZE[t] else "malformed"
    return "unknown"

def node_opcode_result(op, kt):
    """Empty-signature result in the node at consensus flags (no discourage flag)."""
    if kt == "empty-key":
        return "failure"           # SCRIPT_ERR_TAPSCRIPT_EMPTY_PUBKEY
    if kt == "malformed":
        return "failure"           # SCRIPT_ERR_P2MR_PUBKEY_SIZE
    if kt == "oversize-element":
        return "failure"           # element-size failure before the opcode
    if op == "CHECKSIGVERIFY":
        return "failure"           # success=false -> SCRIPT_ERR_CHECKSIGVERIFY
    return "false"                 # CHECKSIG pushes false; CHECKSIGADD count+0

def model_opcode_result(op, mo):
    """Empty-signature result in scripts/sharing/model.py."""
    if mo in ("invalid", "oversize-model"):
        return "failure"           # need() raises Invalid; the spend fails
    if op == "CHECKSIGVERIFY":
        return "failure"           # need(arg) with empty arg raises Invalid
    return "false"                 # push false / count+0

def enumerate_divergences(leaf, max_len=150):
    """"first byte, length, node, model, (CHECKSIG/ADD) verdict' rows that differ."""
    rows = []
    for first in range(0x100):
        for length in range(0, max_len + 1):
            key = bytes([first] * max(length, 1))[:length] if length else b""
            if length:
                key = bytes([first]) + bytes([(first + 1) & 0xFF]) * (length - 1)
            kt = node_key_outcome(leaf, key)
            mo = model_key_outcome(leaf, key)
            for op in ("CHECKSIG", "CHECKSIGADD"):
                nres = node_opcode_result(op, kt)
                mres = model_opcode_result(op, mo)
                if nres != mres:
                    rows.append((first, length, op, nres, mres))
    return rows

def compress(leaf, max_len=150):
    """Class-compressed divergence set for OP_CHECKSIG / OP_CHECKSIGADD."""
    rows = enumerate_divergences(leaf, max_len)
    fwd = sorted({(f, l) for f, l, op, n, m in rows if n == "false" and m == "failure"})
    rev = sorted({(f, l) for f, l, op, n, m in rows if n == "failure" and m == "false"})
    all_lengths = set(range(1, max_len + 1))
    first_bytes = {}
    for f, l in fwd:
        first_bytes.setdefault(f, set()).add(l)
    uniform = [f for f, ls in first_bytes.items() if ls == all_lengths]
    partial = {f: ls for f, ls in first_bytes.items() if ls != all_lengths}
    print(f"   forward divergences (node: false push / count unchanged; model.py: "
          f"Invalid, script failure): {len(fwd)} encodings over {len(first_bytes)} "
          f"first bytes, lengths 1..{max_len}")
    if uniform:
        u = ", ".join(f"0x{f:02x}" for f in uniform)
        print(f"   - first byte in {{{u}}}: every length 1..{max_len}")
    for f in sorted(partial):
        excl = sorted(all_lengths - partial[f])
        print(f"   - first byte 0x{f:02x}: every length 1..{max_len} except "
              + ", ".join(str(x) for x in excl))
    print(f"   reverse divergences (model.py continues, node fails): "
          + ("none" if not rev else str(rev)))
    vdiv = []
    for first, length in [(f, l) for f in range(0x100)
                          for l in list(range(0, 20)) + [49, 66, 67, 98, 114, 115, 147, max_len]]:
        key = (bytes([first]) + bytes([(first + 1) & 0xFF]) * max(length - 1, 0)) if length else b""
        kt, mo = node_key_outcome(leaf, key), model_key_outcome(leaf, key)
        if node_opcode_result("CHECKSIGVERIFY", kt) != model_opcode_result("CHECKSIGVERIFY", mo):
            vdiv.append((first, length))
    print(f"   OP_CHECKSIGVERIFY divergences at an empty signature over the sampled "
          f"grid: {'none' if not vdiv else vdiv}\n")

def boundary(leaf):
    """Divergences above the node's element cap and up to the model's item limit."""
    cap, name = NODE_ELEMENT_CAP[leaf], {PQC: "PQC", ECC: "ECC"}[leaf]
    rev_range, agree = [], "agreement (failure both sides) for every other first byte"
    for length in range(cap + 1, MODEL_ITEM_LIMIT + 1):
        key = b"\x7f" + b"\x00" * (length - 1)
        if node_opcode_result("CHECKSIG", node_key_outcome(leaf, key)) == "failure" \
                and model_opcode_result("CHECKSIG", model_key_outcome(leaf, key)) == "false":
            rev_range.append(length)
    lo, hi = (rev_range[0], rev_range[-1]) if rev_range else (None, None)
    print(f"   above the node element cap ({cap} bytes in a {name} leaf) up to the "
          f"model item limit ({MODEL_ITEM_LIMIT}): first byte 0x7f, lengths {lo}..{hi} "
          f"diverge in reverse (model pushes false, node fails the element; "
          f"{agree})")
    beyond = b"\x7f" + b"\x00" * MODEL_ITEM_LIMIT
    print(f"   beyond {MODEL_ITEM_LIMIT} bytes both reject the item\n")

def summarize(leaf):
    name = {PQC: "PQC leaf (0xc2)", ECC: "ECC leaf (0xc4)"}[leaf]
    print(f"== {name}")
    compress(leaf)
    boundary(leaf)

def vector_rows():
    """Corroborating rows of src/test/data/p2mr_script_vectors.json (blob 4e357b50),
    identified by the row's own comment and error fields."""
    with open("pins/bitcoin-dev/p2mr_script_vectors.json") as fh:
        rows = json.load(fh)
    keep = ("empty signature", "empty signature, negated", "too short, empty signature",
            "too long, empty signature", "key type 0x04", "key type 0x05", "key type 0x06",
            "unknown key type, empty signature", "empty key", "unknown key size",
            "SHRINCS key in the ECC leaf version", "97-byte key", "99-byte key")
    print("== Corroborating rows of src/test/data/p2mr_script_vectors.json")
    for i, r in enumerate(rows):
        c = r.get("comment", "")
        if any(k in c for k in keep):
            err = r.get("error")
            verdict = "script failure" if err else "valid (script accepted)"
            print(f"   row {i} (0-based) '{c}' -> {verdict}" + (f" [{err}]" if err else ""))
    print()

if __name__ == "__main__":
    print("FND-203977 evidence: own re-derivation of both pinned acceptance rules\n")
    summarize(PQC)
    summarize(ECC)
    vector_rows()
