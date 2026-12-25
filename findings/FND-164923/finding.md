---
id: "FND-164923"
type: "finding"
title: "bdk-hashcover FileStateStore keeps relative dir paths unresolved and strips 0600 file modes on rename"
summary: "In SatoshiPortal/bdk-hashcover (src/shrincs/state.rs), FileStateStore::open keeps relative paths unresolved so CWD changes split state and reissue counter 0, while write() inherits default umask and strips manual 0600 modes on rename. PublicKey filenames are safe."
authors: [81634424]
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
task: "TASK-046007"
lease: "LSE-187476"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low tier of policy/severity.yaml: concrete implementation defect in SatoshiPortal/bdk-hashcover's FileStateStore requiring either an in-process working-directory change (for relative-path drift / duplicate counter issuance) or a multi-user local environment / permissive umask (for default 0755/0644 or 0775/0664 modes and silent stripping of manual chmod 0600 on atomic rename). Consistent with accepted low-severity precedent on bdk-dev (FND-011887) and bdk-hashcover FileStateStore::open (FND-161962)."
claim: "In SatoshiPortal/bdk-hashcover at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c (PIN-EXT-ext-bdk-hashcover), FileStateStore has two concrete OS/filesystem defects in src/shrincs/state.rs while PublicKey filenames are safe: (1) FileStateStore::open (L314-320) creates dir with fs::create_dir_all(dir.as_ref())? and stores dir: dir.as_ref().to_path_buf() without canonicalizing or anchoring to a directory descriptor; FileStateStore::path (L322-324) re-joins self.dir on every lock, read, write, mark_exhausted, and Lock::drop call. If the process changes its current working directory after opening a relative path, the same FileStateStore handle silently reads/writes a different directory—treating registered keys as unknown (Ok(None)), allowing re-registration and duplicate counter 0 issuance if a matching relative directory exists, or (on an intra-reserve working-directory change between read() at L398 and write() at L406) returning Ok(Some(counter)) while leaving the original state file unincremented. (2) FileStateStore::open (L316), lock (L328), write (L366), and mark_exhausted (L418) apply no restrictive Unix permissions (0700/0600), inheriting default umask (0755/0644 under umask 0022; 0775/0664 under umask 0002); moreover, write() creates a fresh <key>.tmp via File::create (L366) and renames it over <key>.state (L370), silently stripping manual chmod 0600 on every reserve() or resume(). (3) Verified safe: bdk_shrincs::PublicKey::Display (crates/shrincs/src/lib.rs L330-335, L386-390) always formats 96 lowercase ASCII hex characters ([0-9a-f]), producing collision-free, case-insensitive-safe filenames up to 106 bytes (<key>.exhausted)."
targets: ["COD-bdk-hashcover-state", "IMP-bdk-hashcover"]
assumptions:
  - "Relative-path drift requires a caller to pass a relative Path to FileStateStore::open and change the process current working directory (e.g., via std::env::set_current_dir or an FFI library) while the FileStateStore handle remains live."
  - "Permission exposure requires a multi-user Unix host or shared group (e.g., umask 0022 for local read exposure or umask 0002 for group write exposure)."
evidence: "Static inspection of SatoshiPortal/bdk-hashcover@30a15c6995f0318682f0fbda78baf60ad2d5305c (PIN-EXT-ext-bdk-hashcover), src/shrincs/state.rs (blob 783e56d97bda13495722319a70db2b6bd71c3b44) L305-374, L380-444 and crates/shrincs/src/lib.rs (blob 1a254b48903249262a0626039f0dc5ef31979941) L330-335, L386-390, verified by compiling and executing a clean-room Rust harness (findings/FND-164923/evidence/repro_046007.rs) directly against the unmodified pinned bdk_wallet and bdk_shrincs crates under umask 0022 and umask 0002 (findings/FND-164923/evidence/repro_output.txt)."
evidence_receipts:
  - method: "source"
    claim: "FileStateStore::open stores dir.as_ref().to_path_buf() unresolved and open/lock/write/mark_exhausted omit Unix 0700/0600 modes while PublicKey::Display emits 96 lowercase hex chars."
    pin_index: 0
    result: "supports"
    limitations: "Static inspection confirms missing canonicalization and mode configuration on all platforms; runtime CWD drift and Linux umask behavior are verified by the runner receipt."
  - method: "runner"
    claim: "Clean-room Rust harness (findings/FND-164923/evidence/repro_046007.rs) executed against pinned bdk-hashcover@30a15c69 confirms CWD drift reissues counter 0 and write() strips chmod 0600 back to 0644/0664 (repro_output.txt)."
    pin_index: 0
    result: "supports"
    limitations: "Executed on Linux x86_64 under umask 0022 and umask 0002 with absolute-path control; Windows ACL inheritance and concurrent multi-thread intra-reserve timing were inspected statically."
finder_confidence: 0.96
prior_art: "Checked all merged findings, graveyard records, open PRs, and MCP duplicate_check (duplicate: false, max similarity 0.227). FND-011887 documented relative-path CWD drift on a different repository (shrincsnet/bdk-dev, PIN-R1-net-wallet), and FND-004107 documented default 0644 / chmod 0600 stripping on rue-shrincs; neither covers SatoshiPortal/bdk-hashcover (PIN-EXT-ext-bdk-hashcover). Consistent with accepted bdk-hashcover findings FND-050289, FND-050612, FND-046646, FND-130543, and FND-161962, defects present in SatoshiPortal/bdk-hashcover are tracked independently against PIN-EXT-ext-bdk-hashcover."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "314-324"
    symbol: "FileStateStore::open"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L314-L324"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "326-335"
    symbol: "FileStateStore::lock"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L326-L335"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "358-374"
    symbol: "FileStateStore::write"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L358-L374"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "392-424"
    symbol: "FileStateStore::reserve"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L392-L424"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "crates/shrincs/src/lib.rs"
    blob: "1a254b48903249262a0626039f0dc5ef31979941"
    lines: "330-335"
    symbol: "fmt_hex"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/crates/shrincs/src/lib.rs#L330-L335"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "crates/shrincs/src/lib.rs"
    blob: "1a254b48903249262a0626039f0dc5ef31979941"
    lines: "386-390"
    symbol: "PublicKey::fmt"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/crates/shrincs/src/lib.rs#L386-L390"
links:
  - type: "about"
    target: "COD-bdk-hashcover-state"
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "cites"
    target: "PIN-EXT-ext-bdk-hashcover"
  - type: "cites"
    target: "FND-011887"
    note: "Accepted low finding documenting relative-path CWD drift in shrincsnet/bdk-dev; this finding establishes both relative-path drift and default-umask / 0600 permission stripping in SatoshiPortal/bdk-hashcover."
  - type: "cites"
    target: "FND-004107"
    note: "Prior finding on rue-shrincs FileCounterStore creating 0644 files and stripping chmod 0600 on atomic rename."
  - type: "cites"
    target: "FND-161962"
    note: "Accepted low finding on SatoshiPortal/bdk-hashcover FileStateStore::open omitting parent-directory sync_all."
follow_ups:
  - title: "Does bdk-hashcover FileStateStore::read treat a directory or FIFO at <key>.exhausted as Exhausted via try_exists?"
    question: "In SatoshiPortal/bdk-hashcover src/shrincs/state.rs L338-340, FileStateStore::read checks self.path(key, \"exhausted\").try_exists()? and returns Ok(Some(KeyState::Exhausted)) without verifying that the entry is a regular file or reading its contents. If a directory, FIFO, or empty file exists at <key>.exhausted, does read() treat the key as exhausted while mark_exhausted() (L418, File::create) fails with EISDIR or blocks on a FIFO?"
    why: "Determines whether non-regular directory entries at <key>.exhausted cause asymmetric failure between read() and mark_exhausted()."
    targets: ["COD-bdk-hashcover-state", "IMP-bdk-hashcover"]
    severity_guess: "low"
  - title: "Does bdk-hashcover FileStateStore::open follow a directory symlink or accept a world-writable store directory?"
    question: "In SatoshiPortal/bdk-hashcover src/shrincs/state.rs L315-320, FileStateStore::open calls fs::create_dir_all(dir.as_ref())? and returns Ok without checking symlink_metadata or existing directory mode bits. If dir is already a symlink or an existing 0777/0775 directory on a shared filesystem, does open() silently accept it and allow local symlink or rename tampering?"
    why: "Even if newly created directories are tightened to 0700, failing to validate pre-existing directories or symlinks leaves existing deployments exposed."
    targets: ["COD-bdk-hashcover-state", "IMP-bdk-hashcover"]
    severity_guess: "low"
---

## What the text says

In `src/shrincs/state.rs` (lines 314–324, 326–335, 358–374, 414–424), `FileStateStore::open` creates `dir` with `fs::create_dir_all` and stores `dir.as_ref().to_path_buf()` unchanged. `FileStateStore::path` joins `self.dir` with `"{key}.{extension}"`, where `PublicKey`'s `Display` (`crates/shrincs/src/lib.rs`, lines 330–335, 386–390) prints 96 lowercase hex characters. `lock`, `write`, and `mark_exhausted` create files with default permissions.

## The issue

This is about the `bdk-hashcover` wallet's file-based state store, not the SHRINCS scheme. `FileStateStore::open` stores a relative path without resolving it, so changing the process working directory makes later calls target a different directory. Also, `open`, `lock`, `write`, and `mark_exhausted` inherit the default process umask, and `write` atomically renames a new `.tmp` file over `.state`, silently stripping any manual `0600` restriction. `PublicKey` filenames are safe across filesystems.

## Does it matter

After a working-directory change, a handle opened with a relative path treats registered keys as unknown (forcing stateless fallback) or lets the same handle re-register a key in a matching relative directory and reissue counter 0; an intra-`reserve` directory change leaves the original state file unincremented. Default permissions expose state files to local readers and, under `umask 0002`, group writers, while `write` undoes manual `chmod 0600`.

## What would fix it

Canonicalize `dir` in `FileStateStore::open` after creating it (or anchor operations to a directory file descriptor on Unix). On Unix, create `dir` with mode `0700` via `DirBuilderExt::mode` and create `.lock`, `.tmp`, and `.exhausted` files with mode `0600` via `OpenOptionsExt::mode`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Relative-Path Drift (`src/shrincs/state.rs`, lines 314–324, 358–374, 392–412)

`FileStateStore::open` stores the caller's path verbatim without canonicalization or directory-descriptor anchoring:

```rust
pub fn open(dir: impl AsRef<Path>) -> Result<Self, FileStateStoreError> {
    fs::create_dir_all(dir.as_ref())?;
    Ok(Self {
        dir: dir.as_ref().to_path_buf(),
    })
}

fn path(&self, key: &PublicKey, extension: &str) -> PathBuf {
    self.dir.join(format!("{key}.{extension}"))
}
```

Every subsequent store method (`lock`, `read`, `write`, `mark_exhausted`, and `Lock::drop` via the stored `PathBuf`) resolves `self.dir` relative to the process's current working directory at the time of each call:

1. **Between-call working-directory change:** If a caller opens `FileStateStore::open("state_dir")` in `cwd_a`, registers `key`, and reserves counters `0` and `1`, then the process changes working directory to `cwd_b` (where an empty `state_dir` exists), `rel_store.state(&key)` returns `Ok(None)` and `rel_store.reserve(&key, structure)` returns `Ok(None)` (forcing unexpected stateless fallback). Calling `rel_store.register(&key)` on the same handle succeeds in `cwd_b/state_dir` and `rel_store.reserve(&key, structure)` returns **`Ok(Some(0))`**—reissuing counter `0` while `cwd_a/state_dir/<key>.state` holds `state next 2`.
2. **Intra-`reserve` working-directory change:** Inside `FileStateStore::reserve` (L397–411), `lock()` (L397), `read()` (L398), `write()` (L406), and `Lock::drop` (L309) each independently resolve `self.dir`. If another thread changes the process working directory from `cwd_a` to `cwd_b` (which contains a same-named directory) between `read()` and `write()`, `write()` writes `state next N+1` into `cwd_b/<rel>/<key>.state` and fsyncs `cwd_b/<rel>`, while `cwd_a/<rel>/<key>.state` remains at `state next N`, yet `reserve()` returns `Ok(Some(N))`.

### 2. Default Umask Permissions & Silent `chmod 0600` Stripping (`src/shrincs/state.rs`, lines 316, 328, 366–370, 418)

None of the directory or file creation sites in `FileStateStore` set restrictive Unix modes (`DirBuilderExt::mode(0o700)` / `OpenOptionsExt::mode(0o600)`):

- `FileStateStore::open` (`L316`): `fs::create_dir_all(dir.as_ref())?` creates the directory with `0o777 & !umask` (`0755` under `umask 0022`, `0775` under `umask 0002`).
- `FileStateStore::lock` (`L328`): `OpenOptions::new().write(true).create_new(true).open(&path)` creates `<key>.lock` with `0o666 & !umask` (`0644` / `0664`).
- `FileStateStore::write` (`L366–370`): `File::create(&tmp)?` creates `<key>.tmp` with `0o666 & !umask` (`0644` / `0664`) and calls `fs::rename(&tmp, &path)?` over `<key>.state`. Because atomic rename replaces the destination inode, any manual `chmod 0600 <key>.state` applied by an operator is **silently reverted to `0644` (or `0664` under `umask 0002`) on the very next `reserve()` or `resume()`**.
- `FileStateStore::mark_exhausted` (`L418`): `File::create(&marker)?` creates `<key>.exhausted` with `0o666 & !umask` (`0644` / `0664`).

Under `umask 0022`, any local user who can traverse the parent path can read every public key's exact stateful counter and remaining budget. Under `umask 0002` (standard on shared-group Linux accounts), group members receive write permission on both the store directory (`0775`) and state/lock/exhausted files (`0664`), permitting local lock DoS or state tampering.

### 3. `PublicKey::Display` Filename Safety (Verified Safe)

In `crates/shrincs/src/lib.rs` (lines 330–335, 386–390), `PublicKey([u8; 48])` implements `fmt::Display` by calling `fmt_hex(&self.0, f)`, which formats each of the 48 bytes via `write!(f, "{:02x}", b)`. The output is always:

- Exactly **96 lowercase ASCII hexadecimal characters** (`'0'..='9' | 'a'..='f'`).
- **Bijective** on the 48-byte key (zero collisions, including on case-insensitive APFS/HFS+/NTFS/FAT32 filesystems because no uppercase characters are ever emitted).
- **Filesystem-safe**: contains no path separators (`/`, `\`), NUL bytes, whitespace, colons, trailing dots, or Windows reserved device names (`CON`, `NUL`, etc.), and the longest generated filename (`<96 hex>.exhausted`) is **106 ASCII bytes**, well below the 255-byte component limit on POSIX and Windows.

No defect exists in the `PublicKey` filename encoding axis.

---

## Executed Clean-Room Verification & Controls

A clean-room Rust harness (`findings/FND-164923/evidence/repro_046007.rs`) was compiled and executed directly against the unmodified pinned `SatoshiPortal/bdk-hashcover` commit `30a15c6995f0318682f0fbda78baf60ad2d5305c` under both `umask 0022` and `umask 0002` (`findings/FND-164923/evidence/repro_output.txt`):

| Axis | Pinned Input | Expected Safe Behavior | Observed Result | Control |
|---|---|---|---|---|
| `PublicKey::Display` filenames | `[0x00; 48]`, `[0xff; 48]`, `[0xab; 48]`, `0x00..0x2f` | 96 lowercase ASCII hex chars, `<= 106` bytes with `.exhausted` | `[PASS-SAFE]` exact 96 lowercase `[0-9a-f]` chars | Safe across case-insensitive and POSIX/Windows FS |
| Relative-path CWD drift | `FileStateStore::open("state_dir")` in `cwd_a`, reserve `0, 1`, then `set_current_dir(cwd_b)` | Handle remains anchored to `cwd_a/state_dir`, `state() == Next(2)`, `reserve() == Some(2)` | `state() == None`, `reserve() == None`; `register(&key)` succeeds again and `reserve()` returns duplicate `Some(0)` while `cwd_a` still holds `state next 2` | `[CONTROL-OK]` Absolute path `cwd_ctrl/abs_store` returns `Next(1)` and `Some(1)` after `set_current_dir(cwd_b)` |
| Default umask & `0600` stripping (`umask 0022`) | `FileStateStore::open`, `register`, manual `chmod 0600 <key>.state`, `reserve`, `mark_exhausted` | Dir `0700`, files `0600`, manual `0600` preserved across `reserve` | Dir `0755`, `.state` `0644`; after `chmod 0600` + `reserve()`, `.state` reverted to `0644`; `.exhausted` `0644` | Verified `chmod 0600` took effect before `reserve()` |
| Default umask & `0600` stripping (`umask 0002`) | Same sequence under `umask 0002` | Dir `0700`, files `0600`, manual `0600` preserved | Dir `0775`, `.state` `0664`; after `chmod 0600` + `reserve()`, `.state` reverted to `0664`; `.exhausted` `0664` | Verified `chmod 0600` took effect before `reserve()` |

*Omitted checks:* Windows ACL inheritance (`CreateDirectoryW` / `CreateFileW`) and concurrent multi-threaded intra-`reserve` timing races were analyzed statically from `src/shrincs/state.rs` rather than executed on Windows.
