#!/usr/bin/env python3
"""Clean-room POSIX/logic witness for FND-162669 (SatoshiPortal/bdk-hashcover 30a15c69).

Models FileStateStore::{open, lock, read, state, reserve, mark_exhausted} from
src/shrincs/state.rs (L315-424) and ShrincsSigner::{next_signature_sizes,
max_next_signature_size, sign_message} from src/shrincs/signer.rs (L132-199),
using the exact POSIX syscalls corresponding to Rust std::fs primitives:
  - Path::try_exists() -> os.stat() treating ENOENT as False
  - File::open()       -> open(O_RDONLY) mapping ENOENT to Ok(None)
  - OpenOptions::create_new(true).write(true).open() -> os.open(O_WRONLY|O_CREAT|O_EXCL)
"""

import errno
import os
import shutil
import tempfile

STATELESS_SIGNATURE_SIZE = 5777  # crates/shrincs/src/lib.rs:65,88
STATEFUL_DEPTH1_SIG_SIZE = 548   # crates/shrincs/src/lib.rs:67,89


class FileStateStoreModel:
    def __init__(self, store_dir: str):
        os.makedirs(store_dir, exist_ok=True)
        self.dir = store_dir

    def _path(self, key_hex: str, ext: str) -> str:
        return os.path.join(self.dir, f"{key_hex}.{ext}")

    def _try_exists(self, path: str) -> bool:
        # Rust std::path::Path::try_exists returns Ok(false) on ENOENT,
        # including when an ancestor directory does not exist.
        try:
            os.stat(path)
            return True
        except OSError as exc:
            if exc.errno == errno.ENOENT:
                return False
            raise

    def _lock(self, key_hex: str) -> str:
        path = self._path(key_hex, "lock")
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.close(fd)
        return path

    def state(self, key_hex: str):
        # src/shrincs/state.rs:337-356, 388-390
        if self._try_exists(self._path(key_hex, "exhausted")):
            return ("Exhausted", None)
        try:
            with open(self._path(key_hex, "state"), "r", encoding="utf-8") as fh:
                return ("Next", int(fh.read().strip()))
        except OSError as exc:
            if exc.errno == errno.ENOENT:
                return None  # Bug: masks missing self.dir as unknown key
            raise

    def register(self, key_hex: str) -> None:
        lock = self._lock(key_hex)
        try:
            if self.state(key_hex) is not None:
                raise RuntimeError("AlreadyRegistered")
            with open(self._path(key_hex, "state"), "w", encoding="utf-8") as fh:
                fh.write("0\n")
        finally:
            if os.path.exists(lock):
                os.unlink(lock)

    def reserve(self, key_hex: str):
        # src/shrincs/state.rs:392-412
        lock = self._lock(key_hex)  # Fails with ENOENT if self.dir is missing
        try:
            cur = self.state(key_hex)
            if cur is None:
                return None
            kind, counter = cur
            if kind == "Exhausted":
                return None
            with open(self._path(key_hex, "state"), "w", encoding="utf-8") as fh:
                fh.write(f"{counter + 1}\n")
            return counter
        finally:
            if os.path.exists(lock):
                os.unlink(lock)


def next_signature_sizes(store: FileStateStoreModel, key_hex: str, n: int):
    # src/shrincs/signer.rs:132-150 (unbalanced depth=1: counter 0 -> 548, else 5777)
    st = store.state(key_hex)
    sizes = []
    cur = st[1] if (st is not None and st[0] == "Next" and st[1] <= 1) else None
    for _ in range(n):
        if cur is not None and cur <= 1:
            sizes.append(STATEFUL_DEPTH1_SIG_SIZE)
            cur += 1
        else:
            sizes.append(STATELESS_SIGNATURE_SIZE)
            cur = None
    return sizes


def check_scenario(label: str, mutate_dir) -> None:
    key_hex = "00" * 48
    with tempfile.TemporaryDirectory() as root:
        store_dir = os.path.join(root, "shrincs-state")
        store = FileStateStoreModel(store_dir)
        store.register(key_hex)

        # Control before directory removal/rename:
        assert store.state(key_hex) == ("Next", 0)
        assert next_signature_sizes(store, key_hex, 2) == [548, 548]

        # Remove or rename the state directory after open:
        mutate_dir(store_dir, root)

        # 1. FileStateStore::state silently returns Ok(None):
        st_after = store.state(key_hex)
        assert st_after is None, f"{label}: expected None from state(), got {st_after}"

        # 2. ShrincsSigner::next_signature_sizes succeeds with stateless size 5777
        #    (and max_next_signature_size returns 5778):
        sizes_after = next_signature_sizes(store, key_hex, 2)
        max_size_after = max(sizes_after) + 1
        assert sizes_after == [STATELESS_SIGNATURE_SIZE, STATELESS_SIGNATURE_SIZE]
        assert max_size_after == STATELESS_SIGNATURE_SIZE + 1 == 5778

        # 3. FileStateStore::reserve (called by sign_message) fails with Io(NotFound):
        try:
            store.reserve(key_hex)
            raise AssertionError(f"{label}: reserve unexpectedly succeeded")
        except OSError as exc:
            assert exc.errno == errno.ENOENT, f"{label}: expected ENOENT, got {exc}"

        print(
            f"[{label}] state() -> Ok(None), next_signature_sizes(2) -> {sizes_after}, "
            f"max_next_signature_size(2) -> {max_size_after}, reserve() -> Err(Io(ENOENT))"
        )


def main() -> None:
    # Control: intact directory, unregistered key -> both state() and reserve() return None
    with tempfile.TemporaryDirectory() as root:
        store = FileStateStoreModel(os.path.join(root, "intact"))
        unknown = "11" * 48
        assert store.state(unknown) is None
        assert store.reserve(unknown) is None
        print("[control:intact-unregistered] state() -> Ok(None), reserve() -> Ok(None)")

    check_scenario("removed-dir", lambda d, _r: shutil.rmtree(d))
    check_scenario("renamed-dir", lambda d, r: os.rename(d, os.path.join(r, "moved")))


if __name__ == "__main__":
    main()
