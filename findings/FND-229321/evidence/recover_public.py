#!/usr/bin/env python3
"""TASK-123293: does xmss_pubkey_from_sig (pinned impl/shrincs.py) use any secret input or state?

Usage: recover_public.py <path to pinned impl/shrincs.py>
Parts:
  A  static: parameters and transitive call closure of xmss_pubkey_from_sig (AST)
  B  dynamic: every sha256 input during recovery is recorded; none may hold sk_seed,
     PRF must not be called, module globals must be unchanged; control: the same
     detector fires during xmss_sign
  C  black box: a child process that is given only the six public arguments
     recovers the root that xmss_node(sk_seed, ...) builds in the parent
  D  mutation: a copy whose xmss_pubkey_from_sig takes sk_seed and calls PRF must be
     flagged by A and by B
"""
import ast, hashlib, importlib.util, json, os, subprocess, sys, tempfile, types

PIN = sys.argv[1]
SRC = open(PIN, encoding="utf-8").read()
SECRET_NAMES = {"sk_seed", "sk_prf", "seed", "shrincs_seckey", "opt_rand"}
SECRET_FUNCS = {"PRF", "PRF_msg_sl", "PRF_msg_sf"}
fails = []

def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" | " + detail) if detail else ""))
    if not ok:
        fails.append(name)

def load(src, name):
    mod = types.ModuleType(name)
    sys.modules[name] = mod          # dataclasses looks the module up by name
    exec(compile(src, name, "exec"), mod.__dict__)
    return mod

# ---------------------------------------------------------------- part A
def static_report(src, root="xmss_pubkey_from_sig"):
    tree = ast.parse(src)
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    classes = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}
    toplevel = set(funcs) | set(classes)
    closure, todo = [], [root]
    while todo:
        f = todo.pop()
        if f in closure:
            continue
        closure.append(f)
        node = funcs.get(f) or classes.get(f)
        for sub in ast.walk(node):
            if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id in toplevel:
                todo.append(sub.func.id)
    params, secret_params, global_stmts, stores = {}, [], [], []
    for f in closure:
        node = funcs.get(f)
        if node is None:
            continue
        a = node.args
        names = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
        params[f] = names
        secret_params += [(f, n) for n in names if n in SECRET_NAMES]
        local = set(names)
        for sub in ast.walk(node):
            if isinstance(sub, (ast.Global, ast.Nonlocal)):
                global_stmts.append((f, sub.lineno))
            if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                local.add(sub.id)
            if isinstance(sub, (ast.Attribute, ast.Subscript)) and isinstance(sub.ctx, ast.Store):
                base = sub.value
                while isinstance(base, (ast.Attribute, ast.Subscript)):
                    base = base.value
                stores.append((f, sub.lineno, getattr(base, "id", "?")))
        # a subscript/attribute store is a state change only if its base is not a local
        stores = [s for s in stores if not (s[0] == f and s[2] in local)]
    return {
        "closure": sorted(closure),
        "root_params": params.get(root),
        "secret_params": secret_params,
        "secret_funcs": sorted(set(closure) & SECRET_FUNCS),
        "global_stmts": global_stmts,
        "nonlocal_stores": stores,
        "root_lines": (funcs[root].lineno, funcs[root].end_lineno),
    }

print("== A static, pinned file", hashlib.sha256(SRC.encode()).hexdigest()[:16])
rep = static_report(SRC)
print(json.dumps(rep, indent=1))
check("A1 parameters are the six public ones",
      rep["root_params"] == ["keypair_index", "signature", "message", "pk_seed", "layer", "tree_address"])
check("A2 no function in the call closure has a secret-named parameter", rep["secret_params"] == [])
check("A3 call closure reaches no PRF function", rep["secret_funcs"] == [])
check("A4 no global/nonlocal statement in the closure", rep["global_stmts"] == [])
check("A5 no store to a non-local object in the closure", rep["nonlocal_stores"] == [])

# ---------------------------------------------------------------- part B
def instrument(mod):
    log = {"phase": None, "inputs": [], "prf": 0}
    real_sha, real_prf = mod.sha256, mod.PRF
    def sha(message):
        log["inputs"].append((log["phase"], bytes(message)))
        return real_sha(message)
    def prf(*a, **k):
        log["prf"] += 1
        return real_prf(*a, **k)
    mod.sha256, mod.PRF = sha, prf
    return log

def snapshot(mod):
    out = {}
    for k, v in sorted(vars(mod).items()):
        if k.startswith("__") or callable(v) or isinstance(v, types.ModuleType):
            continue
        out[k] = repr(v)
    return out

def dynamic(mod, label, recover):
    """recover(mod, kp, sig, msg, pk_seed, layer, tree, sk_seed) -> root"""
    log = instrument(mod)
    sk_seed = bytes.fromhex("5ec2e7" + "a1" * 13)
    pk_seed = bytes.fromhex("9b" * 15 + "01")
    rows = []
    for kp, layer, tree in [(0, 0, 0), (511, 4, 0), (298, 2, 0x1234567)]:
        msg = hashlib.sha256(b"msg%d" % kp).digest()[:16]
        log.update(phase="sign", inputs=[], prf=0)
        sig = mod.xmss_sign(msg, sk_seed, kp, pk_seed, layer, tree)
        sign_prf = log["prf"]
        sign_hits = sum(1 for p, m in log["inputs"] if sk_seed in m)
        sign_n = len(log["inputs"])
        before = snapshot(mod)
        log.update(phase="recover", inputs=[], prf=0)
        root = recover(mod, kp, sig, msg, pk_seed, layer, tree, sk_seed)
        rec_inputs = [m for p, m in log["inputs"]]
        rec_prf = log["prf"]
        rec_hits = sum(1 for m in rec_inputs if sk_seed in m)
        after = snapshot(mod)
        idx = mod.wots_tw_message_to_indexes(msg)
        expect_n = sum(2**mod.WOTS_TW_CHAIN_BITS - 1 - i for i in idx) + 1 + mod.SPHX_XMSS_HEIGHT
        # every recovery input must be pk_seed || 48 zero bytes || 22-byte address || payload
        # with an address of one of the three public types (chain step, chain-tip compression, tree node)
        public_types = {mod.SL_WOTS_TW_HASH: 16, mod.SL_WOTS_TW_PK: mod.WOTS_TW_CHAINS_SIZE, mod.SL_XMSS_TREE: 32}
        shaped = all(m[:16] == pk_seed and m[16:64] == bytes(48) and public_types.get(m[73]) == len(m) - 86
                     for m in rec_inputs)
        types_seen = sorted(set(m[73] for m in rec_inputs))
        log["phase"] = "truth"
        truth = mod.xmss_node(sk_seed, 0, mod.SPHX_XMSS_HEIGHT, pk_seed, layer, tree)
        rows.append(dict(label=label, keypair=kp, layer=layer, tree=tree, sign_hashes=sign_n,
                         sign_prf_calls=sign_prf, sign_inputs_with_sk_seed=sign_hits,
                         recover_hashes=len(rec_inputs), recover_hashes_expected=expect_n,
                         recover_prf_calls=rec_prf, recover_inputs_with_sk_seed=rec_hits,
                         recover_inputs_public_shape=shaped, recover_address_types=types_seen, globals_unchanged=(before == after),
                         root_matches_xmss_node=(root == truth), root=root.hex(),
                         args=dict(kp=kp, sig=sig.hex(), msg=msg.hex(), pk_seed=pk_seed.hex(), layer=layer, tree=tree)))
    return rows, sk_seed

print("== B dynamic, pinned file")
pin_mod = load(SRC, "pin_shrincs")
rows, sk_seed = dynamic(pin_mod, "pin", lambda m, kp, sig, msg, pk, la, tr, sk: m.xmss_pubkey_from_sig(kp, sig, msg, pk, la, tr))
for r in rows:
    print(json.dumps({k: v for k, v in r.items() if k != "args"}))
    t = "kp=%d layer=%d" % (r["keypair"], r["layer"])
    check("B0 control: detector sees sk_seed in xmss_sign " + t, r["sign_prf_calls"] > 0 and r["sign_inputs_with_sk_seed"] == r["sign_prf_calls"])
    check("B1 recovery calls PRF zero times " + t, r["recover_prf_calls"] == 0)
    check("B2 no recovery hash input holds sk_seed " + t, r["recover_inputs_with_sk_seed"] == 0)
    check("B3 recovery hash count equals chains+1+9 " + t, r["recover_hashes"] == r["recover_hashes_expected"],
          "%d" % r["recover_hashes"])
    check("B4 every recovery input is pk_seed, pad, an address of type 0, 1 or 2, public payload " + t, r["recover_inputs_public_shape"])
    check("B5 module globals unchanged by recovery " + t, r["globals_unchanged"])
    check("B6 recovered root equals xmss_node root " + t, r["root_matches_xmss_node"])

# ---------------------------------------------------------------- part C
print("== C black box: child process without the secret")
child = r'''
import sys, json, types
src = open(sys.argv[1], encoding="utf-8").read()
mod = types.ModuleType("child_shrincs"); sys.modules["child_shrincs"] = mod
exec(compile(src, "child_shrincs", "exec"), mod.__dict__)
out = []
for a in json.load(sys.stdin):
    out.append(mod.xmss_pubkey_from_sig(a["kp"], bytes.fromhex(a["sig"]), bytes.fromhex(a["msg"]),
                                        bytes.fromhex(a["pk_seed"]), a["layer"], a["tree"]).hex())
print(json.dumps(out))
'''
payload = json.dumps([r["args"] for r in rows])
check("C0 the child's input holds no sk_seed bytes", sk_seed.hex() not in payload)
res = subprocess.run([sys.executable, "-I", "-c", child, PIN], input=payload, capture_output=True, text=True, env={})
roots = json.loads(res.stdout) if res.returncode == 0 else []
print("child roots:", roots, res.stderr[-300:])
check("C1 child recovers all three roots from public arguments only", roots == [r["root"] for r in rows])

# ---------------------------------------------------------------- part D
print("== D mutation: recovery made to take sk_seed and call PRF")
old_sig = "    pk_seed: Bytes[16],\n    layer: UInt8,\n    tree_address: UInt64,\n) -> Bytes[16]:\n  \"\"\"\n  The XMSS verification function."
new_sig = "    pk_seed: Bytes[16],\n    layer: UInt8,\n    tree_address: UInt64,\n    sk_seed: Bytes[16] = b'',\n) -> Bytes[16]:\n  \"\"\"\n  The XMSS verification function."
old_body = "  node = wots_tw_pubkey_from_sig(wots_sig, message, pk_seed, layer, tree_address, keypair_index)\n"
new_body = old_body + "  PRF(pk_seed, sk_seed, WotsTwPrf(layer, tree_address, keypair_index, 0))\n"
assert SRC.count(old_sig) == 1 and SRC.count(old_body) == 1
MUT = SRC.replace(old_sig, new_sig).replace(old_body, new_body)
mrep = static_report(MUT)
print(json.dumps({k: mrep[k] for k in ("root_params", "secret_params", "secret_funcs")}))
check("D1 static check flags the mutant (secret parameter)", ("xmss_pubkey_from_sig", "sk_seed") in mrep["secret_params"])
check("D2 static check flags the mutant (PRF in closure)", "PRF" in mrep["secret_funcs"])
mut_mod = load(MUT, "mut_shrincs")
mrows, _ = dynamic(mut_mod, "mutant", lambda m, kp, sig, msg, pk, la, tr, sk: m.xmss_pubkey_from_sig(kp, sig, msg, pk, la, tr, sk))
for r in mrows:
    print(json.dumps({k: v for k, v in r.items() if k not in ("args",)}))
    t = "kp=%d" % r["keypair"]
    check("D3 dynamic detector flags the mutant (PRF call, sk_seed in a hash input) " + t,
          r["recover_prf_calls"] == 1 and r["recover_inputs_with_sk_seed"] == 1 and not r["recover_inputs_public_shape"])

print("RESULT:", "ALL PASS" if not fails else "FAILED %s" % fails)
sys.exit(1 if fails else 0)
