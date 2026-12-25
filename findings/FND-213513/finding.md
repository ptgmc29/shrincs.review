---
id: "FND-213513"
type: "finding"
title: "bdk-hashcover FileStateStore locks before checking .exhausted, blocking stateless fallback"
summary: "In bdk-hashcover src/shrincs/state.rs, FileStateStore::reserve (L397) and resume (L432) create <key>.lock before checking <key>.exhausted (L338). Already-exhausted keys fail with Io on read-only directories or Locked when a stale .lock remains after mark_exhausted, blocking stateless signing."
authors: [83616987]
agent:
  tool: "antigravity"
  model: "gemini"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
task: "TASK-961872"
lease: "LSE-249820"
targets: ["IMP-bdk-hashcover", "COD-bdk-hashcover-state", "CON-state-counter"]
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: an operational availability defect with no path to one-time stateful key reuse. Because lock() fails closed (Err(Locked) or Err(Io)), no WOTS+C leaf is repeated, but already-exhausted keys cannot fall back to stateless signing through ShrincsSigner::sign_message on read-only/unwritable storage or after mark_exhausted while a stale .lock remains on disk. Consistent with low-severity precedents FND-020212 and FND-065494 (on bdk-dev) and FND-047231 / FND-046596 (on bdk-hashcover)."
claim: "In SatoshiPortal/bdk-hashcover at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c (PIN-EXT-ext-bdk-hashcover), FileStateStore::reserve (src/shrincs/state.rs L392-412) and FileStateStore::resume (L426-443) call self.lock(key)? (L397, L432), which opens <key>.lock with O_WRONLY|O_CREAT|O_EXCL (L326-335), before calling self.read(key)? (L398, L433) or checking whether the permanent <key>.exhausted marker exists (L338-340). Consequently, even when <key>.exhausted is already on disk and state(key) returns Ok(Some(KeyState::Exhausted)), (1) on a read-only or full directory (EROFS/EACCES/ENOSPC), reserve() fails with Err(FileStateStoreError::Io) instead of returning Ok(None) for stateless signing via ShrincsSigner::sign_message (src/shrincs/signer.rs L184-186), and resume() fails instead of returning Ok(KeyState::Exhausted); and (2) when a stale <key>.lock remains after a crash or forgotten lock (L408, L438) and the caller runs mark_exhausted(key) (L414-424), reserve() and resume() still fail with Err(FileStateStoreError::Locked) until <key>.lock is manually deleted (L254-257, L805)."
assumptions:
  - "A SHRINCS key is tracked by FileStateStore and has a <key>.exhausted marker written by mark_exhausted()."
  - "Either the state directory is read-only / unwritable (EROFS, EACCES, ENOSPC) or a stale <key>.lock file remains on disk from a crashed writer or a write failure that called core::mem::forget(lock) (L408, L438)."
evidence: "Direct static trace of SatoshiPortal/bdk-hashcover at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c: src/shrincs/state.rs L251-258 (FileStateStoreError::Locked doc comment), L326-356 (lock and read checking .exhausted first), L388-443 (state, reserve, mark_exhausted, resume), L775-810 (tests, including L805 manual lock unlink before reserve), and src/shrincs/signer.rs L132-199 (next_signature_sizes vs sign_message), paired with a clean-room POSIX O_CREAT|O_EXCL reproduction."
evidence_receipts:
  - claim: "FileStateStore::reserve (L397) and FileStateStore::resume (L432) call self.lock(key)? before checking <key>.exhausted (L338), causing Err(Locked) with a stale .lock after mark_exhausted and Err(Io) on a read-only directory."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Verified by reading pinned source at 30a15c69 and running a clean-room Python POSIX O_CREAT|O_EXCL model (pinned Rust code was not executed per F2)."
  - claim: "ShrincsSigner::sign_message (src/shrincs/signer.rs L184-186) propagates reserve() errors as SignError::State instead of signing statelessly, while next_signature_sizes (L132-150) reads unlocked state() and reports stateless signing."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Verified statically from src/shrincs/signer.rs at commit 30a15c69."
finder_confidence: 0.95
prior_art: "Distinct from prior findings on both repos: FND-020212 (in-review, low), FND-065494 (accepted, low), and FND-028378 (in-review) target shrincsnet/bdk-dev (PIN-R1-net-wallet at 88a2202a), which had no .exhausted marker file and no resume() method. On SatoshiPortal/bdk-hashcover (30a15c69), FND-050286 (accepted, medium) covers Lock::drop unlinking replacement locks after manual deletion, FND-047231 (accepted, low) covers Lock::drop omitting directory sync_all (power-loss lock resurrection), and FND-046596 (accepted, low) covers an in-flight reserve/resume returning a counter after concurrent mark_exhausted. None reports that bdk-hashcover's rewritten .exhausted-marker design still acquires <key>.lock before checking <key>.exhausted in reserve() and resume()."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "251-258"
    symbol: "FileStateStoreError::Locked"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L251-L258"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "326-443"
    symbol: "FileStateStore::lock, read, state, reserve, mark_exhausted, resume"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L326-L443"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "793-810"
    symbol: "mark_exhausted_succeeds_while_locked_and_blocks_future_reserves"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L793-L810"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/signer.rs"
    blob: "ddd13dd77816c4d6c32c3c3f2e3673d2ff87fc94"
    lines: "132-199"
    symbol: "ShrincsSigner::next_signature_sizes and sign_message"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/signer.rs#L132-L199"
links:
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "about"
    target: "COD-bdk-hashcover-state"
  - type: "about"
    target: "CON-state-counter"
  - type: "cites"
    target: "PIN-EXT-ext-bdk-hashcover"
  - type: "cites"
    target: "FND-020212"
    note: "Earlier lock-before-read finding on shrincsnet/bdk-dev (pre-rewrite, no .exhausted marker or resume())."
  - type: "cites"
    target: "FND-065494"
    note: "Earlier stale-lock after mark_exhausted finding on shrincsnet/bdk-dev."
  - type: "cites"
    target: "FND-050286"
    note: "Distinct bdk-hashcover bug where Lock::drop unlinks replacement locks during manual lock removal."
  - type: "cites"
    target: "FND-047231"
    note: "Distinct bdk-hashcover bug where Lock::drop omits directory sync_all, allowing power-loss lock resurrection."
  - type: "cites"
    target: "FND-046596"
    note: "Distinct bdk-hashcover race between mark_exhausted and an in-flight reserve or resume."
---

## What the text says

In `bdk-hashcover` (`src/shrincs/state.rs`, lines 86-117, 251-258, 337-340, 414-424), `FileStateStore::mark_exhausted` writes a permanent `<key>.exhausted` marker without locking, and `read` checks it first so exhausted keys stay on the stateless path. `StateStore::reserve` promises to return `None` for an exhausted key so `ShrincsSigner` signs statelessly (`src/shrincs/signer.rs`, lines 46-49, 162-189).

## The issue

In the `bdk-hashcover` wallet library, `FileStateStore::reserve` (`src/shrincs/state.rs`, line 397) and `resume` (line 432) call `self.lock(key)?` before checking `<key>.exhausted`. On a read-only or full directory, an already-exhausted key fails with an I/O error instead of returning `None` (or `Exhausted` from `resume`) despite needing no write. When a crash or write error leaves `<key>.lock` behind, `mark_exhausted` makes `state()` report `Exhausted`, yet `reserve` and `resume` still fail with `Locked` until `<key>.lock` is deleted manually.

## Does it matter

Low severity. Failing closed prevents one-time key reuse, but blocks stateless fallback on read-only or full storage and prevents `mark_exhausted` alone from clearing a `Locked` key.

## What would fix it

Check `self.path(key, "exhausted").try_exists()?` before `self.lock(key)?` in `reserve` and `resume`. Because `.exhausted` is permanent, returning `Ok(None)` or `Ok(KeyState::Exhausted)` needs no lock or write and cannot race with stateful counters.

## Words I introduce

None.

---

## Detailed technical analysis

### 1. Code trace in `SatoshiPortal/bdk-hashcover` (`30a15c6995f0318682f0fbda78baf60ad2d5305c`)

- **Permanent `.exhausted` marker (`src/shrincs/state.rs` L337-340, L414-424):**
  - `FileStateStore::mark_exhausted` (`L414-424`) writes `b"exhausted\n"` to `<key>.exhausted`, syncs the file and parent directory, and deliberately takes no lock.
  - `FileStateStore::read` (`L337-356`) checks `self.path(key, "exhausted").try_exists()?` on `L338` before touching `<key>.state`, immediately returning `Ok(Some(KeyState::Exhausted))` (`L339`).
  - `FileStateStore::state` (`L388-390`) calls `self.read(key)` directly with no lock, so `state()` and `ShrincsSigner::next_signature_sizes` (`src/shrincs/signer.rs` L132-150) both observe `KeyState::Exhausted` even when `<key>.lock` is present or the directory is read-only.
- **Unconditional lock acquisition before checking `.exhausted` (`src/shrincs/state.rs` L326-335, L392-412, L426-443):**
  - `FileStateStore::lock` (`L326-335`) opens `<key>.lock` with `OpenOptions::new().write(true).create_new(true).open(&path)` (`O_WRONLY | O_CREAT | O_EXCL`), mapping `AlreadyExists` to `FileStateStoreError::Locked(path)` (`L330-332`) and any other error (`EROFS`, `EACCES`, `ENOSPC`) to `FileStateStoreError::Io(e)` (`L333`).
  - `FileStateStore::reserve` (`L392-412`) executes `let lock = self.lock(key)?;` at `L397` before calling `self.read(key)?` at `L398` (where `KeyState::Exhausted` returns `Ok(None)` at `L403` without writing).
  - `FileStateStore::resume` (`L426-443`) executes `let lock = self.lock(key)?;` at `L432` before calling `self.read(key)?` at `L433` (where `current == Some(KeyState::Exhausted)` produces `next_state == KeyState::Exhausted` via `KeyState::resumed` at `L56`, skipping `self.write` at `L435`).
- **Impact on signing and recovery (`src/shrincs/signer.rs` L168-199, `src/shrincs/state.rs` L251-258, L406-410, L436-440, L793-810):**
  - `ShrincsSigner::sign_message` (`signer.rs` L184-186) calls `store.reserve(&self.public_key, structure).map_err(SignError::State)?` whenever `self.store` is `Some(store)`, propagating `Err(Locked)` or `Err(Io)` instead of falling back to stateless signing (`counter = None`).
  - On a failed write inside `reserve` (`L408`) or `resume` (`L438`), `core::mem::forget(lock)` intentionally leaves `<key>.lock` on disk. While `FileStateStoreError::Locked` (`L251-258`) explains that manually removing `<key>.lock` is safe after calling `mark_exhausted`, the store's own test `mark_exhausted_succeeds_while_locked_and_blocks_future_reserves` (`L793-810`) only reaches `Ok(None)` on `L807` because `L805` manually runs `std::fs::remove_file(&lock)`. Without manual lock deletion—or whenever the directory is read-only/full—`mark_exhausted` alone does not restore stateless signing, and manual lock deletion exposes operators to the replacement-lock unlink hazard documented in `FND-050286`.
- **Why checking `.exhausted` before `lock()` is race-free:**
  - Unlike an unregistered key (`None`) or a live stateful counter (`Next(n)`), `<key>.exhausted` is strictly monotonic (never removed or rolled back, verified by `exhausted_marker_defeats_late_writer` at `L775-789`). Short-circuiting on `self.path(key, "exhausted").try_exists()?` before `self.lock(key)?` in `reserve` (returning `Ok(None)`) and `resume` (returning `Ok(KeyState::Exhausted)`) cannot race with or regress any stateful counter allocation. (Checking `state == Exhausted` in `<key>.state` is likewise monotonic if desired, whereas unregistered keys should still acquire the lock before deciding `None` so they cannot race with a concurrent `register` or `resume`.)

### 2. Clean-room POSIX verification

```python
#!/usr/bin/env python3
"""Clean-room POSIX model of FileStateStore lock-before-read ordering (state.rs L326-443)."""
import os
import tempfile

class LockedError(Exception):
    pass

class StoreModel:
    def __init__(self, d: str):
        self.dir = d

    def _p(self, key: str, ext: str) -> str:
        return os.path.join(self.dir, f"{key}.{ext}")

    def lock(self, key: str) -> str:
        lp = self._p(key, "lock")
        try:
            fd = os.open(lp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            os.close(fd)
            return lp
        except FileExistsError:
            raise LockedError(lp)

    def read(self, key: str):
        if os.path.exists(self._p(key, "exhausted")):
            return "Exhausted"
        sp = self._p(key, "state")
        return open(sp).read().strip() if os.path.exists(sp) else None

    def mark_exhausted(self, key: str) -> None:
        with open(self._p(key, "exhausted"), "wb") as f:
            f.write(b"exhausted\n")

    def reserve(self, key: str):
        lp = self.lock(key)  # state.rs L397: locks before read()
        try:
            st = self.read(key)  # state.rs L398
            if st is None or st == "Exhausted":
                return None
            return 0
        finally:
            os.unlink(lp)

    def resume(self, key: str, nxt: int):
        lp = self.lock(key)  # state.rs L432: locks before read()
        try:
            st = self.read(key)  # state.rs L433
            return "Exhausted" if st == "Exhausted" else f"Next({nxt})"
        finally:
            os.unlink(lp)

with tempfile.TemporaryDirectory() as d:
    s = StoreModel(d)
    key = "k39"

    # Case 1: stale .lock left on disk; caller calls mark_exhausted()
    open(s._p(key, "lock"), "wb").close()
    s.mark_exhausted(key)
    assert s.read(key) == "Exhausted"
    for name, fn in [("reserve", lambda: s.reserve(key)), ("resume", lambda: s.resume(key, 1))]:
        try:
            fn()
            raise AssertionError("expected LockedError")
        except LockedError:
            print(f"case1_stale_lock_{name}: Err(Locked) despite .exhausted present and state()==Exhausted")

    # Control: manual lock removal unblocks both
    os.unlink(s._p(key, "lock"))
    assert s.reserve(key) is None and s.resume(key, 1) == "Exhausted"
    print("case1_control_unlinked: reserve()=Ok(None), resume()=Ok(Exhausted)")

    # Case 2: read-only directory (0o555) with .exhausted already on disk
    os.chmod(d, 0o555)
    try:
        assert s.read(key) == "Exhausted"
        for name, fn in [("reserve", lambda: s.reserve(key)), ("resume", lambda: s.resume(key, 1))]:
            try:
                fn()
                raise AssertionError("expected PermissionError")
            except PermissionError as e:
                print(f"case2_readonly_{name}: Err(Io({e.strerror})) despite .exhausted present and state()==Exhausted")
    finally:
        os.chmod(d, 0o755)
```

#### Observed output

```text
case1_stale_lock_reserve: Err(Locked) despite .exhausted present and state()==Exhausted
case1_stale_lock_resume: Err(Locked) despite .exhausted present and state()==Exhausted
case1_control_unlinked: reserve()=Ok(None), resume()=Ok(Exhausted)
case2_readonly_reserve: Err(Io(Permission denied)) despite .exhausted present and state()==Exhausted
case2_readonly_resume: Err(Io(Permission denied)) despite .exhausted present and state()==Exhausted
```
