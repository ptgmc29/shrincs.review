---
id: "FND-141119"
type: "finding"
title: "Stale-lock null result certifies mark_exhausted safe despite live-reserve race"
summary: "Confirms MIS-002865 on GRV-090166: L22, L30, L42-43, L47, L92, and L96 conclude no defect and certify mark_exhausted as safe recovery under live-signer ambiguity, even while citing FND-001208, which proves concurrent reserve() can overwrite exhausted with next=N+1."
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-937895"
lease: "LSE-160996"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Fits the informational row of policy/severity.yaml: confirms MIS-002865 by documenting a direct catalog discrepancy in merged null-result record GRV-090166, which concludes 'No defect; the design is fail-closed by construction' and certifies mark_exhausted as safe recovery under live-signer ambiguity despite citing FND-001208, which establishes the concurrent reserve vs mark_exhausted race in src/shrincs/state.rs. This finding corrects GRV-090166's disposition and recovery claim rather than re-filing FND-001208's underlying implementation bug."
claim: "GRV-090166 (L22 reason_code claim-survived; L30 'No defect; the design is fail-closed by construction'; L42-43 'Safe recovery when ambiguity exists is therefore mark_exhausted'; L47 'making mark_exhausted the safe recovery path'; L92 unqualified 'mark_exhausted (L348-351): SUCCEEDS'; L96 'When a caller cannot externally prove no live signer holds the lock, the safe recovery path is mark_exhausted') certifies calling FileStateStore::mark_exhausted as safe recovery precisely when a live signer may hold <key>.lock, even though GRV-090166 itself cites FND-001208 at L77-79. At PIN-R4-net-wallet (shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab, src/shrincs/state.rs blob f9e0144abb497ceb82b04d9596745247731502e6), StateStore::mark_exhausted promises to permanently disable the stateful path (L78-80), yet FileStateStore::mark_exhausted ignores <key>.lock (L348-351) and calls write() (L293-308) using the same fixed <key>.tmp path and O_TRUNC File::create (L294, L300) as reserve() (L326-346), which computes next from its earlier read (L332-339) and renames without rechecking state (L340) before dropping <key>.lock (L245-249). Exhaustive enumeration of all 35 step interleavings from next=99 confirms 15/35 return mark_exhausted Ok(()) while FileStateStore::read (trim_end at L283) parses Next(100) — including 3/35 where both calls return Ok, <key>.lock is removed, and a subsequent reserve() returns Some(100) — and 14/35 fail mark_exhausted with ENOENT. Calling mark_exhausted under live-signer ambiguity therefore neither reliably succeeds nor guarantees permanent exhaustion; safe recovery requires excluding concurrent reservers first."
targets:
  - "GRV-090166"
  - "COD-net-wallet-state"
assumptions:
  - "Verified read-only against merged graveyard/GRV-090166.md and findings/FND-001208/finding.md on upstream/main and pinned shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet) via two independent clean-room stdlib python3 -I scripts; no Rust code was compiled or executed."
  - "The underlying FileStateStore::reserve vs mark_exhausted race is already documented by FND-001208; this informational discrepancy concerns GRV-090166's false 'No defect; fail-closed' and 'mark_exhausted is safe recovery' claims under live-signer ambiguity."
evidence: "Two independent clean-room stdlib python3 -I scripts agree completely: (1) check_m1.py exhaustively enumerates all 35 step interleavings of reserve (read, create tmp, write next=100, rename) against lock-ignoring mark_exhausted (create tmp, write exhausted, rename) under POSIX O_TRUNC inode semantics and FileStateStore::read's trim_end() parser (L283), confirming 15/35 end with mark_exhausted Ok(()) and parsed Next(100) (9 exact 'next=100\\n', 6 shared-inode 'next=100\\n\\n'), of which 3/35 return both Ok(Some(99)) and Ok(()) with <key>.lock unlinked so a later reserve returns Some(100), 14/35 return mark_exhausted Err(ENOENT), and only 6/35 finish Exhausted with Ok(()), while verifying blob f9e0144abb497ceb82b04d9596745247731502e6. (2) check_m2.py reproduces both the disjoint-tmp both-Ok lost-exhaustion schedule (with follow-up reserve issuing 100) and the shared-tmp O_TRUNC overwrite schedule (mark_exhausted Ok renaming reserve's next=100 while reserve hits ENOENT) directly on a real Linux directory via Python os.open/write/rename/unlink, and verifies 13/13 exact line assertions in src/shrincs/state.rs (L78-80, L247, L266, L294-304, L331-350) and 7/7 exact line assertions in GRV-090166.md (L22, L30, L42, L47, L78, L92, L96)."
finder_confidence: 0.99
prior_art: "Confirms MIS-002865 challenging GRV-090166 (which answered TASK-936944). Checked upstream/main findings/ via git grep for GRV-090166 and MIS-002865 and via MCP duplicate_check: 0 prior findings target GRV-090166. Cites FND-001208, which already establishes the underlying reserve vs mark_exhausted race that GRV-090166 contradicts."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "78-80"
    symbol: "StateStore::mark_exhausted contract: permanently disables stateful path"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L78-L80"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "245-308"
    symbol: "Lock::drop, FileStateStore::lock, read (trim_end), and fixed-tmp write"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L245-L308"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "326-351"
    symbol: "FileStateStore::reserve (locked read-then-write) and lock-ignoring mark_exhausted"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L326-L351"
links:
  - type: "about"
    target: "COD-net-wallet-state"
  - type: "cites"
    target: "GRV-090166"
    note: "Subject archived null-result record that certifies mark_exhausted as fail-closed safe recovery under live-signer ambiguity despite citing FND-001208."
  - type: "cites"
    target: "FND-001208"
    note: "Prior finding establishing the concurrent reserve vs mark_exhausted race contradicted by GRV-090166's recovery conclusion."
  - type: "cites"
    target: "GRV-088477"
    note: "Parent record of TASK-936944 on FileStateStore persistence and state-reuse protection."
---

## What the text says

An archived null-result record on `src/shrincs/state.rs` (lines 22, 30, 42-43, 47, 92, and 96) accurately maps per-method lock checks and confirms that the empty lock file cannot distinguish a crashed signer from a live one. However, it concludes there is no defect, calls the design fail-closed by construction, states unconditionally that `mark_exhausted` succeeds while locked, and certifies `mark_exhausted` as safe recovery under live-signer ambiguity.

## The issue

Calling `mark_exhausted` while a live signer may hold the lock is not safe recovery. In `src/shrincs/state.rs`, `mark_exhausted` (lines 348-351) ignores the lock and shares the same fixed temporary file and truncate-on-open write path (lines 293-308) as `reserve` (lines 326-346). An in-flight `reserve` that already read `next=99` can overwrite `exhausted` with `next=100`, release the lock on drop, and return success after `mark_exhausted` returned success. Across 35 step interleavings, 15 leave the key stateful at `next=100` after `mark_exhausted` succeeds (3 with both calls succeeding and the lock removed), and 14 fail `mark_exhausted` with a missing-file error.

## Does it matter

Following the record's recovery advice under live-signer ambiguity can report success from `mark_exhausted` while the key remains stateful and issues further counters, breaking the trait's permanent-disable guarantee (lines 78-80).

## What would fix it

Withdraw the no-defect and safe-recovery claims, note the established concurrent `reserve` race, and state that concurrent reservers must be excluded before calling `mark_exhausted`.

## Words I introduce

None.

---

## Detailed Verification

1. **Contradiction inside `GRV-090166.md` (confirming `MIS-002865`):**
   - `GRV-090166` correctly establishes at L31-41 and L88-96 that `FileStateStore::lock` (`src/shrincs/state.rs:264-273`) writes a 0-byte `O_CREAT|O_EXCL` `<key>.lock` file with no PID or OS advisory lock, so recovery cannot distinguish a crashed reservation from a live signer.
   - Even though `GRV-090166` lists `FND-001208` in its own front-matter `links` (L77-79), it still records `reason_code: "claim-survived"` (L22), asserts *"No defect; the design is fail-closed by construction"* (L30), asserts unqualified `mark_exhausted (L348-351): SUCCEEDS` (L92), and certifies `mark_exhausted` as *"the safe recovery path"* whenever live-signer ambiguity exists (L42-43, L47, L96).
   - That certification directly contradicts `src/shrincs/state.rs` (blob `f9e0144abb497ceb82b04d9596745247731502e6`) and accepted `FND-001208`:
     - `StateStore::mark_exhausted` (`L78-80`) promises: *"Permanently disables the stateful path of a key, for example when its state can no longer be trusted."*
     - `FileStateStore::write` (`L293-308`) always opens the fixed shared temp path `<key>.tmp` (`L294`) with `File::create(&tmp)?` (`O_WRONLY|O_CREAT|O_TRUNC`, `L300`) and renames it over `<key>.state` (`L304`).
     - `FileStateStore::reserve` (`L326-346`) acquires `<key>.lock` (`L331`), reads `<key>.state` (`L332`), computes `(next, counter)` from that read (`L335-339`), writes `next` (`L340`) without rechecking `<key>.state`, and unlinks `<key>.lock` via `Lock::drop` (`L245-249`) on return.
     - `FileStateStore::mark_exhausted` (`L348-351`) ignores `<key>.lock` and calls the same `self.write(key, KeyState::Exhausted)`.

2. **Independent Method 1 (`check_m1.py`, exhaustive 35-interleaving POSIX inode state-machine model):**
   - Models process A (`reserve`, already holding `<key>.lock`, 4 steps: `A0` read `next=99`, `A1` `O_TRUNC` open `<key>.tmp`, `A2` write `b"next=100\n"`, `A3` rename `<key>.tmp -> <key>.state` + drop lock or `mem::forget(lock)` on `ENOENT`) interleaved with process B (`mark_exhausted`, 3 steps: `B0` `O_TRUNC` open `<key>.tmp`, `B1` write `b"exhausted\n"`, `B2` rename `<key>.tmp -> <key>.state`), with exact `FileStateStore::read` (`content.trim_end()`, `L283`) parsing:
     - **15/35** return `mark_exhausted -> Ok(())` while `<key>.state` parses as `KeyState::Next(100)` (9 exact `b"next=100\n"`, plus 6 shared-inode `b"next=100\n\n"` where 9-byte `"next=100\n"` overwrites the prefix of 10-byte `"exhausted\n"` and `trim_end()` strips both trailing newlines).
     - Of those 15, **3/35** (`A0->B0->B1->B2->A1->A2->A3`, `B0->A0->B1->B2->A1->A2->A3`, `B0->B1->A0->B2->A1->A2->A3`) return **both** `reserve -> Ok(Some(99))` and `mark_exhausted -> Ok(())`, remove `<key>.lock`, and leave `<key>.state == "next=100\n"` so a subsequent `reserve()` returns `Ok(Some(100))`.
     - **14/35** return `mark_exhausted -> Err(ENOENT)` because `reserve` renames `<key>.tmp` first (directly refuting L92's unqualified `SUCCEEDS`).
     - Only **6/35** end with `mark_exhausted -> Ok(())` and `<key>.state` parsed as `KeyState::Exhausted`.

3. **Independent Method 2 (`check_m2.py`, real-OS Linux POSIX directory reproduction + line assertions):**
   - Executes both the disjoint-tmp both-`Ok` lost-exhaustion schedule (confirming `<key>.lock` is removed, `<key>.state` holds `next=100`, and a follow-up `reserve()` issues counter `100`) and the shared-tmp `O_TRUNC` schedule (confirming `mark_exhausted` returns `Ok(())` after renaming `reserve`'s `next=100` onto `<key>.state` while `reserve` hits `FileNotFoundError`) directly via Python `os.open`/`os.write`/`os.rename`/`os.unlink` on a private temporary directory.
   - Verifies all 13/13 pinned `src/shrincs/state.rs` line assertions (`blob f9e0144abb497ceb82b04d9596745247731502e6`) and all 7/7 `GRV-090166.md` line assertions.
