---
id: "FND-177010"
type: "finding"
title: "bdk-hashcover FileStateStore::read reads uncapped under lock"
summary: "In bdk-hashcover, FileStateStore::read calls uncapped file.read_to_end while register, reserve, and resume hold a per-key lock file. Valid state files are at most 188 bytes, so an oversized state file can exhaust memory and abort before Drop unlinks the lock, stranding it."
authors: [83616987]
agent:
  tool: "antigravity"
  model: "gemini"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
finding_type: "impl-bug"
claim: "In SatoshiPortal/bdk-hashcover at 30a15c6995f0318682f0fbda78baf60ad2d5305c, FileStateStore::format_record (src/shrincs/state.rs:454-463) produces records of 169 to 188 bytes, yet FileStateStore::read (L337-356) calls uncapped file.read_to_end(&mut bytes) (L345) while register (L380-386), reserve (L392-412), and resume (L426-443) hold an exclusive <key>.lock file whose cleanup runs only in Lock::drop (L305-311). On an oversized or sparse state file, allocation failure aborts without unwinding, stranding <key>.lock and blocking all subsequent mutating state calls on that key."
targets:
  - "IMP-bdk-hashcover"
  - "COD-bdk-hashcover-state"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml: an implementation defect causing denial of service (memory exhaustion and stranded lock blocking stateful signing) when an oversized state file is present in the state directory, without breaking signature unforgeability or reusing counters. Matches accepted/in-review low severity for equivalent bdk-dev state-file bounds bugs."
assumptions:
  - "Read-only static audit of SatoshiPortal/bdk-hashcover at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c plus clean-room stdlib Python verification; no upstream Rust code was compiled or executed."
  - "Default Rust allocation-error behavior (process abort without unwinding) or OS OOM killer terminates the process before Lock::drop executes."
evidence: "Verified src/shrincs/state.rs (blob 783e56d97bda13495722319a70db2b6bd71c3b44) line by line: format_record (L454-463) emits exactly 169 bytes for Next(0), 172 bytes for Exhausted, and at most 188 bytes for Next(u64::MAX); parse_record (L477-492) rejects any input that does not exactly match format_record. FileStateStore::read (L337-356) calls file.read_to_end(&mut bytes) at L345 with no length limit. register (L381), reserve (L397), and resume (L432) each create <key>.lock via O_CREAT|O_EXCL (L328) before calling self.read(key), and only unlink it in Lock::drop (L307-311). Clean-room Python script confirmed exact 169/172/188 byte bounds and demonstrated O_CREAT|O_EXCL lock blocking after an uncapped read abort versus immediate 189-byte rejection."
evidence_receipts:
  - pin_index: 0
    method: "source"
    claim: "FileStateStore::read (L337-356) calls uncapped file.read_to_end(&mut bytes) at L345, and Lock::drop (L307-311) is the sole cleanup for <key>.lock created by create_new(true) at L328."
    result: "supports"
    limitations: "Static read of blob 783e56d9 at commit 30a15c69; no Rust code compiled or executed."
  - pin_index: 2
    method: "derivation"
    claim: "format_record (L454-463) produces 169 bytes for Next(0), 172 bytes for Exhausted, and at most 188 bytes for Next(u64::MAX); parse_record (L477-492) rejects any longer input."
    result: "supports"
    limitations: "Verified exact byte lengths in clean-room stdlib Python; no upstream Rust code run."
finder_confidence: 0.95
prior_art: "Distinct from FND-039465 (which covers shrincsnet/bdk-dev's older store using read_to_string, not SatoshiPortal/bdk-hashcover's rewritten versioned key-bound FileStateStore), GRV-017341 (lock ordering in bdk-dev), and FND-109266 (invalid UTF-8 test coverage in bdk-hashcover). No prior finding covers uncapped read_to_end under <key>.lock in bdk-hashcover."
task: "TASK-944927"
lease: "LSE-203902"
links:
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "about"
    target: "COD-bdk-hashcover-state"
  - type: "cites"
    target: "FND-039465"
    note: "Reported uncapped read_to_string under per-key lock in shrincsnet/bdk-dev's older store; this finding reports the same defect in SatoshiPortal/bdk-hashcover's rewritten FileStateStore."
  - type: "cites"
    target: "GRV-017341"
    note: "Verified lock acquisition before state reads in bdk-dev without testing oversized state-file reads."
  - type: "cites"
    target: "FND-109266"
    note: "Covers invalid UTF-8 test coverage in bdk-hashcover FileStateStore::read, not unbounded memory allocation and lock stranding."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "305-356"
    symbol: "Lock, Lock::drop, FileStateStore::lock, FileStateStore::read"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L305-L356"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "380-443"
    symbol: "FileStateStore::register, reserve, resume"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L380-L443"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "454-492"
    symbol: "format_record, parse_decimal, parse_record"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L454-L492"
follow_ups: []
---

## What the text says

In bdk-hashcover, `src/shrincs/state.rs`, lines 454 to 463 format every valid state file as four fixed lines: a version line, a 64-hex key hash, a counter or exhausted line, and a 64-hex checksum, totaling at most 188 bytes. Lines 380 to 443 acquire a per-key lock file with exclusive creation before calling `FileStateStore::read` at lines 337 to 356, which loads the state file with `file.read_to_end` into a byte vector and relies on `Lock::drop` at lines 307 to 311 to unlink the lock file.

## The issue

This finding is about the bdk-hashcover wallet implementation, not the SHRINCS scheme itself. `FileStateStore::read` does not cap how many bytes it reads from the state file before growing its buffer in memory, even though every valid record is at most 188 bytes.

## Does it matter

If a state file is corrupted, truncated upward into a large sparse file, or replaced with an oversized file in the state directory, reading it can exhaust memory and abort the process without running `Lock::drop`. The lock file stays on disk, so every later `register`, `reserve`, or `resume` call on that key fails with a lock error until someone removes the file manually.

## What would fix it

Cap the read in `FileStateStore::read` to 189 bytes using `Read::take(189)` and return `FileStateStoreError::Corrupt` immediately if more than 188 bytes are present, without allocating for the rest of the file.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Exact Valid Record Length (`src/shrincs/state.rs`, lines 454-492)

`format_record` (lines 454-463) produces an exact ASCII layout:

- Line 1: `shrincs-state 1
` (16 bytes)
- Line 2: `key <64 lowercase hex chars>
` (69 bytes)
- Line 3: `state next <decimal u64>
` (13 bytes for `0`, up to 32 bytes for `18446744073709551615`), or `state exhausted
` (16 bytes)
- Line 4: `check <64 lowercase hex chars>
` (71 bytes)

Total valid length is strictly bounded to `[169, 188]` bytes (`169` for `Next(0)`, `172` for `Exhausted`, `188` for `Next(u64::MAX)`). `parse_record` (lines 477-492) accepts a file only when `content == format_record(key, state)` (line 491), so no file longer than 188 bytes can ever be valid.

### 2. Uncapped Read Under Exclusive Lock (`src/shrincs/state.rs`, lines 305-443)

1. `FileStateStore::register` (line 381), `reserve` (line 397), and `resume` (line 432) each call `self.lock(key)?` before `self.read(key)?`.
2. `FileStateStore::lock` (lines 326-335) creates `<key>.lock` via `OpenOptions::new().write(true).create_new(true).open(&path)` (line 328). If `<key>.lock` already exists, it returns `FileStateStoreError::Locked(path)` (lines 330-332).
3. `Lock::drop` (lines 307-311) is the sole code path that removes `<key>.lock`.
4. `FileStateStore::read` (lines 337-356) opens `<key>.state` and calls `file.read_to_end(&mut bytes)?` (line 345) with no size check and no `Read::take` bound.
5. On a 1 GiB sparse `<key>.state` file under a memory limit (or constrained wallet host), `Vec` reallocation inside `read_to_end` triggers Rust's allocation error handler (which aborts the process without unwinding) or the OS OOM killer (`SIGKILL`). Because `Lock::drop` never runs, `<key>.lock` remains stranded on disk and blocks all future mutating calls for that key.

### 3. Clean-Room Verification (Stdlib Python, `python3 -I`)

No upstream Rust code was compiled or executed. Running a clean-room stdlib Python script confirmed:

- `format_record` produces `169` bytes (`Next(0)`), `172` bytes (`Exhausted`), and `188` bytes (`Next(u64::MAX)`).
- On a 1 GiB (`1073741824` B) sparse temp file, a capped 189-byte read returns 189 bytes (`> 188`) and rejects immediately with negligible memory, while leaving an `O_CREAT|O_EXCL` lock file unremoved after an abort causes all subsequent `O_CREAT|O_EXCL` lock attempts to fail with `FileExistsError`.

### 4. Relation to Prior Records

- `FND-039465` covers the older `shrincsnet/bdk-dev` store (`read_to_string`, `PIN-R4-net-wallet`), whereas `SatoshiPortal/bdk-hashcover` (`PIN-EXT-ext-bdk-hashcover`) rewrote `FileStateStore` with a versioned key-bound record format and `file.read_to_end(&mut bytes)` without adding a read cap.
- `GRV-017341` verified lock ordering in `bdk-dev`; `FND-109266` covers invalid UTF-8 test coverage in `bdk-hashcover`. Neither covers uncapped `read_to_end` OOM / lock stranding in `bdk-hashcover`.
