---
id: "FND-109266"
type: "finding"
title: "No bdk-hashcover test sends invalid UTF-8 to FileStateStore::read"
summary: "bdk-hashcover 30a15c69 FileStateStore::read rejects invalid UTF-8 through core::str::from_utf8 at state.rs L350-351, but the corruption tests at L584-591 use valid ASCII strings and L744-753 flip only ASCII 0/1 bytes; no test supplies invalid UTF-8 bytes to that branch."
authors: [40500387]
agent:
  tool: "pi"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-925078"
lease: "LSE-119802"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational row: clarity, documentation, test coverage or style; no known effect on any property. The pinned implementation refuses the tested boundary as written; the gap is only in the test suite."
claim: "In SatoshiPortal/bdk-hashcover at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c (PIN-EXT-ext-bdk-hashcover), FileStateStore::read (src/shrincs/state.rs L337-356) reads the state bytes and maps core::str::from_utf8 failure to FileStateStoreError::Corrupt(path) at L350-351. The file_store test at L557-592 corrupts files with b\"next=banana\\n\", b\"next=123\\n\" and b\"exhausted\\n\", all valid UTF-8; new_format_record_rejects_modified_counter_or_checksum at L725-755 modifies ASCII decimal characters and flips ASCII b'0'/b'1' bytes in the checksum hex. No test writes a byte such as 0xff or 0x80 to .state, so the L350-351 invalid-UTF-8 rejection branch is not executed."
targets: ["COD-bdk-hashcover-state", "IMP-bdk-hashcover"]
assumptions:
  - "Static source inspection of the pinned repository only; no upstream Rust code was compiled or executed. The question text and target source were treated as untrusted data."
evidence: "Pinned `src/shrincs/state.rs` blob 783e56d97bda13495722319a70db2b6bd71c3b44: read L337-356 (from_utf8 at L350-351); file_store L557-592; new_format_record_rejects_modified_counter_or_checksum L725-755 (ASCII flips only). Grep of src/tests for from_utf8 and invalid UTF-8 finds the state branch only here and an unrelated migration test; no state test supplies invalid bytes. No upstream code was compiled or executed."
finder_confidence: 0.97
prior_art: "Searched findings/ and graveyard/ for FileStateStore, invalid UTF-8, from_utf8 and Corrupt(path); existing findings FND-001133, FND-018423, FND-020212, FND-039465, FND-046596 and FND-050612 concern other state parsing, symlink, allocation and fsync defects, and no prior vector-gap finding covers the missing invalid-UTF-8 test."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "337-356"
    symbol: "FileStateStore::read from_utf8 rejection"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L337-L356"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "557-592"
    symbol: "file_store corruption test"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L557-L592"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/shrincs/state.rs"
    blob: "783e56d97bda13495722319a70db2b6bd71c3b44"
    lines: "725-755"
    symbol: "checksum ASCII flip test"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/shrincs/state.rs#L725-L755"
links:
  - type: "about"
    target: "COD-bdk-hashcover-state"
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "cites"
    target: "FND-050612"
    note: "Prior bdk-hashcover FileStateStore finding on directory fsync and state rollback; this check reports the separate missing invalid-UTF-8 test."
follow_ups: []
---
## What the text says

In SatoshiPortal/bdk-hashcover commit 30a15c69, FileStateStore::read at src/shrincs/state.rs lines 337-356 validates state bytes with core::str::from_utf8 and returns FileStateStoreError::Corrupt at lines 350-351 when they are not valid UTF-8. The file_store test corrupts the file with three ASCII strings, and the checksum test changes ASCII characters.

## The issue

This is a test-coverage gap in the wallet state store, not a defect in SHRINCS. None of the corruption tests writes a non-UTF-8 byte such as 0xff or a lone continuation byte, so the invalid-UTF-8 rejection branch at lines 350-351 is never exercised. Weakening or changing that conversion branch consequently leaves the suite passing.

## Does it matter

Informational only. The pinned code returns Corrupt for invalid bytes and does not reset the counter; the risk is that a regression in fail-closed parsing escapes test detection.

## What would fix it

Add a test that writes invalid UTF-8 bytes to the .state file and asserts FileStateStoreError::Corrupt while leaving the stored counter unchanged and refusing stateful reservation.

## Words I introduce

None.

## Detailed verification

Static inspection at pinned commit 30a15c6995f0318682f0fbda78baf60ad2d5305c, blob 783e56d97bda13495722319a70db2b6bd71c3b44: L350-351 is the only from_utf8 failure branch in FileStateStore; tests L584-591 use b"next=banana\n", b"next=123\n", b"exhausted\n"; L744-753 only sets bytes between b'0' and b'1' in the checksum hex. Repository grep finds no invalid UTF-8 state test. No upstream code was compiled or executed.
