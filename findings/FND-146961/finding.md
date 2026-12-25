---
id: "FND-146961"
type: "finding"
title: "FileStateStore Lock::drop ignores remove_file errors and omits directory sync_all, wedging keys"
summary: "In shrincsnet/bdk-dev (src/shrincs/state.rs L243-249, L304-346), Lock::drop discards fs::remove_file errors and omits a parent-directory sync_all after write() synced self.dir with <key>.lock present. Unlink errors or power loss wedge future reserve() calls, including stateless fallback."
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
task: "TASK-111607"
lease: "LSE-167311"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low tier of policy/severity.yaml: operational availability defect and incomplete recovery guidance with no path to one-time key reuse. Because FileStateStore::write durably syncs the incremented state file and parent directory before reserve() returns, a lingering or resurrected <key>.lock fails closed with FileStateStoreError::Locked. However, it permanently wedges subsequent reserve() calls after a successful reservation—even blocking automatic stateless fallback when the final stateful leaf wrote exhausted—and the Locked documentation steers operators who already released a signature toward calling mark_exhausted() and forfeiting remaining compact stateful leaves."
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet), FileStateStore::reserve (src/shrincs/state.rs L326-346) creates <key>.lock via lock() (L264-273, OpenOptions::create_new), calls write() (L293-308) which renames <key>.tmp over <key>.state (L304) and executes File::open(&self.dir)?.sync_all()? (L306) while <key>.lock exists in self.dir, and then drops Lock on return. Lock::drop (L245-249) executes let _ = fs::remove_file(&self.0); silently discarding any unlink I/O error (such as a read-only remount, directory permission change, or transient Windows handle lock) and omitting a follow-up parent-directory sync_all() after unlinking. Consequently, either a failed unlink or sudden power loss before the OS flushes the unsynced directory removal leaves <key>.lock present alongside the already-committed incremented or exhausted <key>.state. Because every subsequent FileStateStore::reserve() calls self.lock(key)? (L331) before reading state (L332), every later stateful signing attempt and even automatic stateless fallback after exhaustion fails with Err(FileStateStoreError::Locked(path)). Furthermore, the FileStateStoreError::Locked docstring (L190-196) states manual removal is safe only after mark_exhausted() or confirming no signature was released, omitting this post-reservation case."
targets: ["COD-net-wallet-file-state", "IMP-net-wallet"]
assumptions:
  - "Caller uses FileStateStore on a POSIX filesystem where unlink requires a parent-directory fsync to be power-loss durable, or encounters an I/O error (e.g., EROFS/EACCES/transient handle lock) when Lock::drop calls fs::remove_file."
  - "Deterministic verification reproduced the exact POSIX create_new/write/rename/dir-fsync/unlink-EACCES sequence locally in Python without executing untrusted upstream binaries (protocol F2)."
evidence: "Static inspection of shrincsnet/bdk-dev@88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet), src/shrincs/state.rs (blob f9e0144abb497ceb82b04d9596745247731502e6): L190-196 (FileStateStoreError::Locked docstring omitting post-reservation lock failures), L243-249 (Lock::drop executing let _ = fs::remove_file(&self.0) with no error propagation and no parent-directory sync_all), L264-273 (FileStateStore::lock returning Locked on AlreadyExists), L293-308 (FileStateStore::write calling File::open(&self.dir)?.sync_all()? at L306 while <key>.lock is present), and L326-346 (FileStateStore::reserve acquiring self.lock(key)? at L331 before self.read(key)? at L332, returning Ok(counter) at L345 before dropping lock). Reproduced the exact POSIX operation sequence locally: after atomic rename and dir fsync of next=1, chmod 0555 caused os.unlink to raise PermissionError(errno=13) which Lock::drop discards, leaving key.lock intact so the subsequent O_CREAT|O_EXCL lock attempt failed with FileExistsError (Locked)."
finder_confidence: 0.95
prior_art: "Checked all merged findings, graveyard records, and open PRs on PIN-R4-net-wallet (shrincsnet/bdk-dev) via git grep and MCP duplicate_check (duplicate: false). FND-047231 reported the same Lock::drop omission on a different repository (SatoshiPortal/bdk-hashcover, PIN-EXT-ext-bdk-hashcover), never on shrincsnet/bdk-dev. GRV-012294 on bdk-dev tested APFS state rollback and confirmed <key>.lock resurrects fail-closed without filing a finding on the silent unlink failure and availability/doc defect. FND-030570 covers Lock::drop unlinking a replacement lock by pathname after manual deletion; FND-028378 covers mark_exhausted leaving a stale lock."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "243-249"
    symbol: "Lock::drop"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L243-L249"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "293-308"
    symbol: "FileStateStore::write"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L293-L308"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "326-346"
    symbol: "FileStateStore::reserve"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L326-L346"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "190-196"
    symbol: "FileStateStoreError::Locked"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L190-L196"
links:
  - type: "about"
    target: "COD-net-wallet-file-state"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "PIN-R4-net-wallet"
  - type: "cites"
    target: "FND-047231"
    note: "Accepted low finding documenting the same Lock::drop directory-sync omission in SatoshiPortal/bdk-hashcover; this finding establishes the defect in shrincsnet/bdk-dev including silent fs::remove_file error discarding."
  - type: "cites"
    target: "GRV-012294"
    note: "Prior null result on bdk-dev confirming APFS power loss after Lock::drop does not roll back next=N+1 but leaves a resurrected lock file."
  - type: "cites"
    target: "FND-030570"
    note: "Prior finding on Lock::drop pathname unlink race after manual lock deletion; distinct from silent unlink failure and missing dir sync_all."
follow_ups:
  - title: "Should FileStateStore::reserve check KeyState::Exhausted before acquiring the lock file to preserve stateless fallback?"
    question: "In shrincsnet/bdk-dev src/shrincs/state.rs L326-346, FileStateStore::reserve calls self.lock(key)? at L331 before calling self.read(key)? at L332. Once a key's state file durably holds exhausted, does acquiring the lock first serve any safety purpose, or should reserve() check for KeyState::Exhausted (or allow mark_exhausted() to remove the lock) so stale locks cannot block stateless fallback?"
    why: "Prevents stale lock files from halting stateless fallback signing on keys that are already durably exhausted."
    targets: ["COD-net-wallet-file-state", "IMP-net-wallet"]
    severity_guess: "low"
---

## What the text says

In `src/shrincs/state.rs` (lines 243–249, 293–346), `FileStateStore::reserve` creates a `.lock` file, renames `.tmp` over `.state`, syncs the state directory, and returns the counter; `Lock::drop` runs `let _ = fs::remove_file(&self.0);`. `FileStateStoreError::Locked` (lines 190–196) says manual removal is safe only after `mark_exhausted` or confirming no signature was released.

## The issue

This is about the SHRINCSNET BDK wallet file state store, not the SHRINCS scheme. `Lock::drop` discards `remove_file` errors and omits a directory `sync_all` after removing `.lock`, even though `write` synced the directory while `.lock` existed. An unlink error or power loss leaves `.lock` behind after `reserve` already succeeded.

## Does it matter

No counter is reused because the new state is durable. However, every subsequent `reserve` tries to acquire `.lock` before reading `.state` and fails with `Locked`, halting stateful signing and even automatic stateless fallback after writing `exhausted`. Following the `Locked` guidance drives operators who released the signature to permanently exhaust remaining stateful leaves.

## What would fix it

Explicitly unlock before returning from `reserve` and `register`, report or handle unlink errors, sync the parent directory after unlinking, update the `Locked` guidance, and permit stateless fallback when `.state` is already `exhausted`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Exact Code Path (`shrincsnet/bdk-dev`, `src/shrincs/state.rs`)

1. **Lock creation (`L264-273`):** `FileStateStore::lock` creates `<key>.lock` with `OpenOptions::new().write(true).create_new(true).open(&path)` and returns `Err(FileStateStoreError::Locked(path))` on `io::ErrorKind::AlreadyExists`.
2. **State commit with lock present (`L293-308`):** `FileStateStore::write` writes `<key>.tmp`, calls `file.sync_all()?` (`L302`), renames `<key>.tmp` → `<key>.state` (`L304`), and calls `File::open(&self.dir)?.sync_all()?` (`L306`). At `L306`, `<key>.lock` is still a directory entry in `self.dir`, so the directory fsync commits **both** the updated `<key>.state` and `<key>.lock` to durable storage.
3. **Silent unlock without error handling or directory sync (`L243-249`, `L345`):** `reserve` returns `Ok(counter)` at `L345`, triggering `Lock::drop`:
   ```rust
   impl Drop for Lock {
       fn drop(&mut self) {
           let _ = fs::remove_file(&self.0);
       }
   }
   ```
   - Any `io::Error` from `fs::remove_file(&self.0)` (read-only filesystem remount `EROFS`, directory permission error `EACCES`, immutable attribute `EPERM`, or transient handle lock on Windows) is silently discarded via `let _ = ...`, while `reserve()` still returns `Ok(Some(counter))` to `ShrincsSigner::sign_message` (`src/shrincs/signer.rs`), which signs and releases the signature.
   - Even when `fs::remove_file` succeeds in the kernel page cache, `Lock::drop` performs no `File::open(&self.dir)?.sync_all()?`, so sudden power loss before OS metadata writeback replays the journaled directory state from `L306`, resurrecting `<key>.lock` alongside the incremented (or `exhausted`) `<key>.state`.
4. **Permanent wedge including stateless fallback (`L331-337`):** Every subsequent `reserve()` acquires `self.lock(key)?` at `L331` **before** calling `self.read(key)?` at `L332`. Thus even when the final stateful reservation wrote `exhausted
` to `<key>.state`, subsequent signing attempts fail with `Err(FileStateStoreError::Locked(path))` instead of observing `KeyState::Exhausted` (`L337`) and falling back to stateless signatures.
5. **Misleading recovery guidance (`L190-196`):** The `FileStateStoreError::Locked` docstring explains only crashes *during* reservation and states that manual lock removal is safe only after `mark_exhausted()` or confirming no signature was released, guiding operators who already broadcast a valid signature to permanently exhaust the key.

### 2. Deterministic Verification (Local POSIX Sequence)

Executing the exact `lock()` → `write()` (`fsync` + `rename` + `dir fsync`) → `Lock::drop` (`unlink` under `EACCES`) → next `lock()` sequence in Python on Linux confirmed:
- After `os.replace(tmp, state)` and `os.fsync(dir_fd)` committed `next=1`, setting directory permissions `0o555` caused `os.unlink(lock_p)` to raise `PermissionError(errno=13)`.
- Discarding the error (matching `let _ = fs::remove_file(&self.0)`) left `key.lock` on disk alongside `state='next=1'`.
- After restoring permissions (`0o755`), the next `O_CREAT | O_EXCL` open failed with `FileExistsError`, matching `FileStateStoreError::Locked(path)`.
