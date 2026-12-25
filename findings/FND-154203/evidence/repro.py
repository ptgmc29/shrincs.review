#!/usr/bin/env python3
"""Clean-room probe for FND-154203 (TASK-932401) against pinned libsecp521r1 reference.py.

Usage:
  python3 repro.py /path/to/reference.py /path/to/shake256_impl.h
"""
import hashlib
import importlib.util
import pathlib
import struct
import sys

EXPECTED_REF = "4dd44db5c391bfacae057644829274447fe477a5"
EXPECTED_SH = "c83552060c21676b6322ce9bc6d93e13d68b273c"


def git_blob_sha1(path: pathlib.Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def c_v4_model(outlen: int, tag_bytes: bytes, msg: bytes) -> bytes:
    def fr(b: bytes) -> bytes:
        return struct.pack(">Q", len(b)) + b
    h = hashlib.shake_256()
    h.update(fr(b"libp521/v4"))
    h.update(fr(b"SHAKE256"))
    h.update(fr(tag_bytes))
    h.update(struct.pack(">Q", outlen))
    h.update(fr(msg))
    return h.digest(outlen)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 repro.py reference.py shake256_impl.h")
    ref_p, sh_p = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    assert git_blob_sha1(ref_p) == EXPECTED_REF
    assert git_blob_sha1(sh_p) == EXPECTED_SH

    # Confirm C v4_init writes raw bytes without ASCII validation
    sh_src = sh_p.read_text(encoding="utf-8")
    assert "p521_shake256_v4_write_frame(st, (const unsigned char *)tag, tag_len);" in sh_src

    spec = importlib.util.spec_from_file_location("p521_ref", ref_p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    # ASCII matches C model
    assert mod.derive(32, "test", [b"msg"]) == c_v4_model(32, b"test", b"msg")

    # Non-ASCII str raises UnicodeEncodeError in reference.py
    try:
        mod.derive(32, chr(0x80), [b"msg"])
        raise SystemExit("UNEXPECTED SUCCESS on non-ASCII str")
    except UnicodeEncodeError as exc:
        print(f"CONFIRMED non-ASCII str -> UnicodeEncodeError: {exc}")

    # Raw bytes raises AttributeError in reference.py
    try:
        mod.derive(32, bytes([0x80]), [b"msg"])
        raise SystemExit("UNEXPECTED SUCCESS on raw bytes")
    except AttributeError as exc:
        print(f"CONFIRMED raw bytes -> AttributeError: {exc}")

    print(f"C raw-byte model digest(32, 0x80, b'msg'): {c_v4_model(32, bytes([0x80]), b'msg').hex()}")


if __name__ == "__main__":
    main()
