#!/usr/bin/env python3
"""Clean-room coverage probe for FND-154124 (TASK-933765) against pinned libsecp521r1.

Usage:
  python3 repro.py /path/to/p521_reference_py /path/to/shake256.txt /path/to/hd.txt
"""
import ast
import hashlib
import pathlib
import sys

EXPECTED_REF = "4dd44db5c391bfacae057644829274447fe477a5"
EXPECTED_SHAKE = "e2954f4cab491e652c163ffa320dffd8bae28287"
EXPECTED_HD = "a11f6ae2cb50981605747073b1fbf6f55261cdb7"


def git_blob_sha1(path: pathlib.Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def parse_keys(path: pathlib.Path) -> list[str]:
    return [l.split()[0] for l in path.read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith("#")]


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit("Usage: python3 repro.py reference.py shake256.txt hd.txt")
    ref_p, shake_p, hd_p = map(pathlib.Path, sys.argv[1:4])
    assert git_blob_sha1(ref_p) == EXPECTED_REF
    assert git_blob_sha1(shake_p) == EXPECTED_SHAKE
    assert git_blob_sha1(hd_p) == EXPECTED_HD

    shake_keys = parse_keys(shake_p)
    hd_keys = parse_keys(hd_p)
    assert len(shake_keys) == 12
    assert len(hd_keys) == 18

    src = ref_p.read_text(encoding="utf-8")
    tree = ast.parse(src)
    check_all_fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "check_all")

    loaded_files = []
    v_subscripts = []
    for node in ast.walk(check_all_fn):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "load_kv":
            if node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                loaded_files.append(node.args[0].value)
        if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == "v":
            if isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
                v_subscripts.append(node.slice.value)

    missing_shake = [k for k in shake_keys if k not in v_subscripts]
    assert "hd.txt" not in src
    assert len(v_subscripts) == 6 and len(missing_shake) == 6
    print(f"Loaded vector files (literal): {loaded_files}")
    print(f"shake256.txt checked ({len(v_subscripts)}/12): {v_subscripts}")
    print(f"shake256.txt OMITTED ({len(missing_shake)}/12): {missing_shake}")
    print(f"hd.txt       OMITTED (18/18): hd.txt is never referenced in reference.py")


if __name__ == "__main__":
    main()
