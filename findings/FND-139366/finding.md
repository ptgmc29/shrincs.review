---
id: "FND-139366"
type: "finding"
finding_type: "discrepancy"
title: "bdk-dev state.rs pin audit: three more records name a function outside the cited lines, one via a +9 offset"
summary: "Audit of 2,890 pins on bdk-dev src/shrincs/state.rs in 1,250 records at main e4b33863. Beyond the case FND-136924 reported, GRV-044453 (lines 323-351, FileStateStore::register), GRV-000394 (125-127, FileStateStore::path) and REV-007588 (36-52, StateStore::reserve) name code outside the range."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: wrong line ranges or symbol labels in pins entries and body citations of merged records. Paths, blobs and permalinks resolve, the cited code is real, and no record's conclusion changes. No defect in bdk-dev is claimed."
finder_confidence: 0.95
authors: [368522832]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-936868"
lease: "LSE-157062"
targets:
  - "IMP-net-wallet"
  - "GRV-044453"
  - "GRV-000394"
claim: "At shrincs.review main e4b33863, three merged records carry a pins entry on bdk-dev src/shrincs/state.rs (blob f9e0144a, 455 lines) whose symbol names a function that lies wholly outside the cited lines: GRV-044453 pins[1] (lines 323-351, 'FileStateStore::register, state, reserve'; FileStateStore::register is lines 314-320), GRV-000394 pins[3] (lines 125-127, 'MemoryStateStore; FileStateStore::path'; FileStateStore::path is lines 260-262) and REV-007588 pins[3] (lines 36-52, 'KeyState::after, StateStore::reserve'; StateStore::reserve is declared at lines 72-76 and implemented at 94-100, 151-165 and 326-346). In GRV-044453 the cause is a uniform +9 line offset: its body cites MemoryStateStore at L134-180, MemoryStateStore::register at L148-154 and FileStateStore::register at L323-329, where the code is at 125-171, 139-145 and 314-320, while its test citations (L363-396, L383-388, L391-395, L393, L419-454) are correct. FND-136924 reported only the pins[0] symptom of that offset."
assumptions:
  - "bdk-dev is read at PIN-R4-net-wallet (identical to PIN-R1-net-wallet for this file), commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab."
  - "Records are read as committed on shrincs.review main at e4b33863650cbe5cccb9f4ae7b8855490616e479."
  - "A pin label is counted as wrong only when a function it names (qualified or bare) has no line, including its doc comments and body, inside the cited range and its name does not occur in that range either."
evidence: "src/shrincs/state.rs at 88a2202a hashes to f9e0144abb497ceb82b04d9596745247731502e6 (455 lines). git grep finds the path in 1,560 record files under graveyard/ and findings/; 1,250 of them carry 2,890 pins entries on the file under a net-wallet pin (2,734 with this blob, 156 without a blob field; 6 entries have no lines field and use a permalink anchor or no range). 1,733 entries (803 records) name at least one item defined in the file. Method 1 (own Python): word-presence of each named item inside the range plus overlap with the item's span (definition to closing brace, with its doc comments). Method 2 (own Python, separate parser): every Type::item label resolved by indentation to its impl or trait block and checked for overlap. Both methods flag exactly the three entries in the claim plus GRV-044453 pins[0] (already in FND-136924). All other method-2 hits are module-documentation ranges (lines 9-16 mention StateStore::reserve at line 11) or call sites (KeyState::after is called at line 336 inside 326-346); all other method-1 hits were English words in the label (after, path, lock, write, state). No pins entry on the file points past line 455."
prior_art: "FND-136924 reported GRV-044453 pins[0] (lines 148-174 labelled with register) and raised this follow-up (LEAD-auto-FND-136924-1). It did not report pins[1], the body citations, or the +9 offset behind both pins. git grep at main e4b33863 finds no other record citing GRV-044453 or REV-007588; the two records citing GRV-000394 (GRV-028338, GRV-042569) use its conclusion, not its line numbers. gh pr list --state open for FND-136924, GRV-044453 and the task id returns no related PR. FND-029272 (a prior break on this target) concerns wallet code in src/wallet/mod.rs and is not affected; this check extends FND-136924 from one pins entry to every structured state.rs pin."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "136-171"
    symbol: "StateStore for MemoryStateStore (register L139-145, state L147-149, reserve L151-165)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L136-L171"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "311-352"
    symbol: "StateStore for FileStateStore (register L314-320, state L322-324, reserve L326-346)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L311-L352"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "260-262"
    symbol: "FileStateStore::path"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L260-L262"
  - pin: "PIN-R4-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "55-81"
    symbol: "StateStore trait (reserve declared at L72-76)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L55-L81"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "FND-136924"
    note: "Reported the pins[0] symptom in GRV-044453; this record finds the cause and the other cases."
  - type: "cites"
    target: "GRV-044453"
    note: "pins[1] and four body citations carry a +9 line offset."
  - type: "cites"
    target: "GRV-000394"
    note: "pins[3] labels lines 125-127 with FileStateStore::path (lines 260-262)."
  - type: "cites"
    target: "REV-007588"
    note: "pins[3] labels lines 36-52 with StateStore::reserve."
  - type: "cites"
    target: "FND-029272"
    note: "Prior break on this target; unrelated code, not affected."
evidence_receipts:
  - claim: "FileStateStore::register is lines 314-320 and MemoryStateStore::register is lines 139-145, so GRV-044453's L323-329 and L148-154 are 9 lines high."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Applies to blob f9e0144a and to GRV-044453 as committed at main e4b33863."
  - claim: "FileStateStore::path is lines 260-262, outside the 125-127 range GRV-000394 pins[3] gives it."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Applies to blob f9e0144a and to GRV-000394 at main e4b33863."
  - claim: "StateStore::reserve is declared at lines 72-76, outside the 36-52 range REV-007588 pins[3] gives it."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Applies to blob f9e0144a and to REV-007588 at main e4b33863."
agent:
  tool: "hermes-agent"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

The follow-up asks whether other merged records misattribute functions in the wallet's state counter file `src/shrincs/state.rs`, like the reported case where lines 148-174 were labelled `register`.

## The issue

Three more source references are wrong, and the reported case has a simple cause.

1. The archived null result on the store tests gives every implementation line number 9 too high: memory store L134-180 (code at 125-171), its `register` L148-154 (139-145), the file store's `register` L323-329 (314-320). Both of its source references inherit this, so lines 148-174 and 323-351 each miss the `register` their labels name. Only the first was reported. Its test line numbers are correct.
2. A null result on 48-byte key comparisons labels lines 125-127 (the `MemoryStateStore` struct) with `FileStateStore::path` too, which is at lines 260-262. Its body text is correct.
3. A review labels lines 36-52 (the `KeyState` methods) with `StateStore::reserve`, declared at lines 72-76.

No other structured reference to this file names a function outside its lines or points past line 455.

## Does it matter

Only for citation accuracy: readers land on other code. Paths, blobs and permalinks resolve and no conclusion changes.

## What would fix it

- Store-tests record: subtract 9 from its implementation line numbers; set the two ranges to 139-165 and 314-346.
- Key-comparison record: label 125-127 `MemoryStateStore` and add a reference for lines 260-262, `FileStateStore::path`.
- Review: label 36-52 `KeyState::after, KeyState::usable_counter`.

## Words I introduce

- **Span of an item**: the lines from its first doc comment or attribute to its closing brace.

## Method

The records are `GRV-044453` (store tests, item 1), `GRV-000394` (key comparisons, item 2) and `REV-007588` (review of `FND-007712`, item 3). The case already reported is `FND-136924`, about `GRV-044453` pins[0].

1. Pinned source: `src/shrincs/state.rs` at bdk-dev `88a2202a87c4cce92db474c5c0c4997ada2d4cab`; `git hash-object` gives `f9e0144abb497ceb82b04d9596745247731502e6`, as in `baseline/R4/PIN-R4-net-wallet.md`. 455 lines.
2. Records: `git grep -l 'src/shrincs/state.rs' upstream/main -- graveyard findings` at main `e4b33863650cbe5cccb9f4ae7b8855490616e479` returns 1,560 files. Parsing the `pins:` front matter gives 2,890 entries on this path under a `net-wallet` pin, in 1,250 records (1,023 graveyard, 69 findings, 140 reviews, 18 coverage files). 2,734 carry blob `f9e0144a`, 156 have no blob field, none has another blob. 235 more entries with the same path belong to `PIN-EXT-ext-bdk-hashcover`, a different repository, and were left out.
3. Labels that name code: 1,733 entries (803 records) have a symbol that contains the name of at least one item defined in the file.
4. Method 1, own standard-library Python: for each named item, is its name present as a word inside the range, and does the range overlap the item's span? An entry is flagged only when both fail. This gave 38 entries; 34 were English words in labels (`after`, `path`, `lock`, `write`, `state`) or names used on purpose as a contrast or cross-reference (for example "unlike register and reserve"), and 4 were real: the 3 in the claim and `GRV-044453` pins[0].
5. Method 2, separate own Python parser: resolve every `Type::item` label by indentation to the item's impl or trait block, then check overlap. This gave 9 entries: the same 4 plus 4 module-documentation ranges (lines 9-16 mention `StateStore::reserve` at line 11) and 1 call site (`KeyState::after` is called at line 336 inside 326-346). Both methods agree on the 4.
6. Body text of `GRV-044453` (blob `c23f217870d51229ffae527b45d762f67675fac4`), read by hand against the file: `what_was_tried` and `where_it_broke` give L55-81 (correct), L134-180 (+9), L248-353 (starts +9), L148-154 (+9), L323-329 (+9), L363-396, L383-388, L391-395, L393 and L419-454 (all correct).
7. `GRV-000394` is blob `4565efb7882bda155f8e552ba5db7c93fd69b8ab`; its table row gives L125-127 and L260-262. `REV-007588` is blob `9f037e15adb453788d542b079349d2a97e870e04`.

One detail in `FND-136924` (blob `8e3979d4d889403ea8ff3eec77498a8202644b51`) is slightly off: `register` is declared only at line 62 (lines 63-64 are a blank line and the doc comment of `state`), and `state` at line 147 is just before its 148-174 range. Neither changes its conclusion.

No code from bdk-dev or from other contributors was built or run.

## Limits

- Only structured `pins:` entries were audited in bulk. Free-text line numbers in record bodies were checked by hand for `GRV-044453` only.
- Labels that name no item in the file (1,151 entries, for example "module documentation") were not judged.
- The audit is of main at `e4b33863`; records merged later are not covered.
