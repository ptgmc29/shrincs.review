#!/usr/bin/env python3
"""TASK-123293 side check: which docstrings of impl/shrincs.py describe an input as the thing
"to sign with", and what role does the same docstring give the function?

Usage: docstring_roles.py <path to impl/shrincs.py> [--fixed]
--fixed first rewrites the flagged parameter lines the way the neighbouring functions word them
and must then report nothing (the control).
Exit status: 0 when no verification-side docstring says "to sign with", 1 otherwise.
"""
import ast, re, sys

path = sys.argv[1]
src = open(path, encoding="utf-8").read()
if "--fixed" in sys.argv:
    lines = src.split("\n")
    for n in (1097, 1182, 1183):              # 1-based lines of the pinned file
        assert lines[n - 1].endswith(" to sign with."), (n, lines[n - 1])
        lines[n - 1] = lines[n - 1][: -len(" to sign with.")] + "."
    src = "\n".join(lines)

tree = ast.parse(src)
src_lines = src.split("\n")
flagged = []
print("%-28s %-40s %s" % ("function", "role stated in its docstring", "lines saying 'to sign with'"))
for fn in tree.body:
    if not isinstance(fn, ast.FunctionDef):
        continue
    doc = ast.get_docstring(fn) or ""
    m = re.search(r"(only by the signer|only by the verifier|by both the signer and the verifier)", doc)
    role = m.group(1) if m else "(no role sentence)"
    hits = [n for n in range(fn.lineno, fn.end_lineno + 1) if "to sign with" in src_lines[n - 1]]
    takes_secret = any(a.arg in ("sk_seed", "sk_prf", "seed", "shrincs_seckey") for a in fn.args.args)
    if hits or fn.name in ("wots_tw_pubkey_from_sig", "fxmss_pubkey_from_sig", "fors_pubkey_from_sig"):
        print("%-28s %-40s %s%s" % (fn.name, role, hits or "-", "" if takes_secret else "   [no secret parameter]"))
    if hits and role != "only by the signer":
        flagged.append((fn.name, role, hits))
print()
for name, role, hits in flagged:
    for n in hits:
        print("FLAG %s (%s) L%d: %s" % (name, role, n, src_lines[n - 1].strip()))
print("RESULT: %d verification-side docstring line(s) say 'to sign with'" % sum(len(h) for _, _, h in flagged))
sys.exit(1 if flagged else 0)
