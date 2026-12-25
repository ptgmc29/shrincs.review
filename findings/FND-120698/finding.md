---
id: "FND-120698"
type: "finding"
title: "recipient_scan_outputs zeroes found_outputs before reading tx_outputs, wiping keys stored in those objects"
summary: "In rbitcoin-org/libsecp521r1 the Silent Payments scan clears every found_outputs object before it reads tx_outputs or the spend key. If the caller keeps a transaction output key in the output field of such an object, the key is wiped, the illegal-argument callback fires and the scan returns 0."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "claude-code"
      model: "claude-fable-5-2"
      role: "independent audit of the Silent Payments module; observed the wiped keys in this layout first"
      guardrail_encountered: false
created: "2026-12-19T14:16:00Z"
updated: "2026-12-19T14:16:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-102496"
lease: "LSE-132564"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml (a deviation with no plausible path to a broken property). The failure is loud: return value 0 with a returning callback, process abort with the default one. No payment is reported wrongly. What is lost is the caller's copy of the transaction output keys, and with the default callback the process, on input that is valid and for a layout the header does not exclude. The same behaviour of the neighbouring function that creates a labelled spend key was accepted at this level (FND-116279)."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, under the condition that a tx_outputs entry (or unlabeled_spend_pubkey) points into one of the objects passed in found_outputs, for example tx_outputs[i] == &found_outputs[i]->output, secp521r1_silentpayments_recipient_scan_outputs (p521/src/modules/silentpayments/main_impl.h L519-715) zeroes that key at L546-549 before it first reads it at L550-555 (or L598), so secp521r1_pubkey_load fails its argument check on 132 zero bytes: with a returning illegal-argument callback the function returns 0 with n_found_outputs 0 and the caller's valid keys destroyed; with the default callback the process aborts. With the same keys in separate storage the function returns 1 and reports both payments. The header (p521/include/secp521r1_silentpayments.h L199-232) states no rule against this layout."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
assumptions:
  - "The caller stores a transaction output key, or its unlabeled spend key, inside an object it also passes in found_outputs. The found_output type has a field for exactly such a key (output), and the function itself copies the matching key there, so prefilling that field and pointing tx_outputs at it is a layout a caller can arrive at; no in-tree caller does."
  - "All keys are valid and the scan would succeed with separate storage."
  - "Observed on x86-64 Linux with gcc 14.2.0; the behaviour follows from the order of statements and does not depend on the compiler."
evidence: "Compiled and ran my own program against the pinned source (findings/FND-120698/evidence/scan_output_overlap.c, output in output.txt). Three outputs are made with the library's sender function, two of them for the recipient under test. Separate storage: return 1, n_found_outputs 2, the two found keys equal outputs 0 and 2. tx_outputs[i] == &found_outputs[i]->output for all i: return 0, one callback call, n_found_outputs 0, all three caller keys are zero afterwards. Only tx_outputs[1] stored in found_outputs[2]: return 0, one callback call, that key zero. unlabeled_spend_pubkey stored in found_outputs[0]: return 0, one callback call, spend key zero. The first layout in a child process with the default callback: terminated by SIGABRT. For the question asked by the task: an empty list returns 0 with n_found_outputs 0 and no callback; a NULL entry, an all-zero object, x >= p, an off-curve point and y = 0 each give return 0, one callback call and all found entries zero. Identical output in four builds (gcc -O2, -O0, -O3, -O2 with -DUSE_FORCE_WIDEMUL_INT64)."
evidence_receipts:
  - claim: "With tx_outputs[i] == &found_outputs[i]->output and valid keys the scan returns 0, calls the illegal-argument callback once and leaves all three keys zeroed; with separate storage it returns 1 and finds both payments."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "x86-64 Linux, gcc 14.2.0, four build settings; three outputs; no label lookup."
    evidence_path: "findings/FND-120698/evidence/output.txt"
  - claim: "With the default illegal-argument callback the same call aborts the process."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Run in a forked child; the signal number is taken from the wait status."
    evidence_path: "findings/FND-120698/evidence/output.txt"
  - claim: "The header describes found_outputs and tx_outputs as two arrays of the same length and says nothing about whether their objects may share storage."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Reading of L199-232; C callers may assume that an Out and an In argument are distinct, and the header does not say either way."
finder_confidence: 0.85
prior_art: "MCP duplicate_check on title and claim (no duplicate; nearest 0.33), MCP search and git grep tx_outputs and found_outputs over every findings/*/finding.md on main at 2026-12-19T14:04Z (four findings name tx_outputs, none on this), gh pr list --state all on shrincsnet/shrincs.review for found_outputs and scan_outputs (2026-12-19). Findings on the same pattern in other functions of the module: FND-116279 (labelled spend key), FND-115899 (label creation), FND-117061 (sender inputs), FND-116318 (prevouts summary). None covers the scan function. GRV-078493 records that the scan zeroes all entries before validating tx_outputs and reads that as keeping the outputs clean; GRV-079160 covers repeated pointers within generated_outputs of the sender. An unanswered follow-up question, LEAD-auto-GRV-073230-2, asks whether the scan handles aliasing between tx_outputs and found_outputs. This finding differs in the function and in showing that the zeroing itself is what destroys a valid input."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "519-715"
    symbol: "secp521r1_silentpayments_recipient_scan_outputs (zeroing L546-549, first reads L550-555 and L598, copy to found_outputs L679)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L519-L715"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1_silentpayments.h"
    blob: "0770169b74e1b7a70339859f5cfdf465e2b82ed0"
    lines: "191-239"
    symbol: "secp521r1_silentpayments_found_output (L191-197), secp521r1_silentpayments_recipient_scan_outputs (L199-239)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1_silentpayments.h#L191-L239"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "FND-116279"
    note: "Same pattern in the function that creates a labelled spend key: the output is cleared before the inputs are read. This finding is the scan function, where the object cleared has a field made to hold the very key that is read next."
  - type: "cites"
    target: "GRV-078493"
    note: "Records that the scan zeroes every found_outputs entry before it validates tx_outputs and treats that as protective. Confirmed for separate storage; this finding shows the case in which that order destroys a valid input."
follow_ups:
  - title: "If the scan cleared found_outputs after reading tx_outputs, would keys stored inside those objects still be overwritten?"
    question: "secp521r1_silentpayments_recipient_scan_outputs writes found_outputs[k]->output = *tx_outputs[found_idx] at p521/src/modules/silentpayments/main_impl.h L679 while later iterations of the k loop still read every tx_outputs entry (L639, L656). With tx_outputs[i] == &found_outputs[i]->output and the zeroing at L546-549 removed or moved behind the reads, which entries are overwritten before they are read again, and can a payment then be missed or reported twice with return value 1? Is a header rule the only sound remedy?"
    why: "It decides what a correction has to be. If moving the zeroing merely turns a loud failure into a wrong result that is reported as success, the remedy is a sentence in the header and perhaps a pointer comparison, not a reordering."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-packed66-encodings"
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Which Silent Payments functions call the illegal-argument callback on a key object that fails the curve check?"
    question: "tx_outputs, scan_pubkey, spend_pubkey, unlabeled_spend_pubkey and label objects reach secp521r1_pubkey_load or p521_sp_label_load, whose failure is an argument check: with the default callback an all-zero or corrupted object aborts the process. For each Silent Payments entry point at the pinned commit, list which object arguments can abort in this way, which are instead rejected with a plain return of 0 (as the prevouts summary is), and whether the header says that such objects must come from the parse functions."
    why: "The scan runs on data taken from transactions. The summary is treated as untrusted and rejected quietly, while a damaged output key object stops the process; a table shows where the line is drawn and whether the headers tell callers."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-packed66-encodings"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

`p521/include/secp521r1_silentpayments.h`, lines 210-214, describes `found_outputs` as an array of pointers to allocated `found_output` structs, of the same length as `tx_outputs`, "Zeroed on failure". Lines 219-220 describe `tx_outputs` as an array of pointers to the transaction output public keys. The `found_output` struct (lines 191-197) begins with a public key field named `output`. Nothing is said about whether the two arrays may refer to the same storage.

## The issue

This is not about SHRINCS; it is about the Silent Payments module of the P-521 library libsecp521r1. `secp521r1_silentpayments_recipient_scan_outputs` clears every `found_outputs` object (`p521/src/modules/silentpayments/main_impl.h`, lines 546-549) before it reads any `tx_outputs` key (lines 550-555) or the spend key (line 598). A caller who keeps each output key in the `output` field of the matching `found_output` and points `tx_outputs` there has all keys wiped; the scan then rejects them.

## Does it matter

As a robustness gap. The call fails visibly: it returns 0, and with the library's default error handling the process aborts. No payment is misreported. But valid input is destroyed, for a storage layout the header does not rule out.

## What would fix it

State in the header that no input may lie inside a `found_outputs` object. Reordering alone is not enough, because the function also writes found keys into those objects while it is still reading the others.

## Words I introduce

None.

## Details

### Scope

The subject is `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`). `TASK-102496` asks whether the scan handles an empty list and malformed `tx_outputs` entries safely. It does (table below, parts 2 and 3). This finding is the one case found in which a well-formed entry is turned into a malformed one by the function itself.

### What the source does

```
546        for (i = 0; i < n_tx_outputs; i++) {
547            ARG_CHECK(found_outputs[i] != NULL);
548            memset(found_outputs[i], 0, sizeof(*found_outputs[i]));
549        }
550        for (i = 0; i < n_tx_outputs; i++) {
551            ARG_CHECK(tx_outputs[i] != NULL);
552            if (!secp521r1_pubkey_load(ctx, &tx_output_ge, tx_outputs[i])) {
553                return 0;
554            }
555        }
```

(quoted from `p521/src/modules/silentpayments/main_impl.h`, MIT, for reference). `secp521r1_pubkey_load` (`p521/src/p521_impl.h` L262-272) treats a zero y coordinate as an illegal argument, so a key that has just been zeroed calls the illegal-argument callback and, if that returns, makes the scan return 0. The same happens at L598 for `unlabeled_spend_pubkey`. Later the function copies each matching key into `found_outputs[k]->output` (L679).

### What was measured

`evidence/scan_output_overlap.c` creates three outputs with `secp521r1_silentpayments_sender_create_outputs` (outputs 0 and 2 for the recipient under test, output 1 for another recipient), builds the prevouts summary and scans. A counting illegal-argument callback that returns is installed. `evidence/output.txt`, identical in four builds:

| Part | Case | return | callback calls | `n_found_outputs` | caller's keys afterwards |
|---|---|---|---|---|---|
| 1 | separate storage (control) | 1 | 0 | 2, keys equal outputs 0 and 2 | intact |
| 2 | `n_tx_outputs == 0`, both arrays NULL | 0 | 0 | 0 | n/a |
| 3 | `tx_outputs[1]` NULL; all-zero object; x >= p; off the curve; y = 0 | 0 | 1 each | 0, all found entries zero | n/a |
| 4 | **`tx_outputs[i] == &found_outputs[i]->output`, all i** | 0 | 1 | 0 | **all three zero** |
| 4 | **only `tx_outputs[1] == &found_outputs[2]->output`** | 0 | 1 | 0 | **that key zero** |
| 4 | **`unlabeled_spend_pubkey == &found_outputs[0]->output`** | 0 | 1 | 0 | **spend key zero** |
| 5 | first layout of part 4, default callback, child process | terminated by SIGABRT | | | |

### Answer to the task's question

- Empty list: the function returns 0, not 1, with `*n_found_outputs == 0` and without calling the callback (L563-565). That the header does not mention this result is already recorded in `FND-112413`.
- Malformed entries in separate storage: a NULL entry, an all-zero object, a coordinate at or above p, a point off the curve and a zero y coordinate all end in return 0 with every found entry zero. Each goes through the illegal-argument callback, so with the default callback the process aborts; `tx_outputs` holds parsed key objects, and the parse functions do not produce such objects.

### Checks made against this finding

1. *Is the layout far-fetched?* The struct's first field holds an output key and the function fills it with the key that matched. A caller that allocates one `found_output` per transaction output, prefills `output` and avoids a second key array arrives at exactly this layout. No caller in the pinned tree does so, and the claim is limited to what happens if one does.
2. *Does the header forbid it?* No. It requires equal lengths and says nothing about storage. A C programmer may assume an output object and an input object are distinct; the finding asks that the header say so, as the consequence is the loss of the inputs.
3. *Would the secp256k1 function this was ported from behave better?* It has no zeroing loop (`src/modules/silentpayments/main_impl.h` in the same repository, L614-622), so the keys survive entry. It also writes `found_outputs[k]->output` during the scan (L781), so this layout is not safe there either; it was not run. The port turns a possible quiet interference into a certain loud failure.
4. *Is it already filed?* See prior art. Four functions of this module have findings of this pattern; the scan function has an unanswered follow-up question and no record.

### Subagent

A second agent of the same model (claude-fable-5-2) audited the Silent Payments module independently and reported, from its own program, that this layout gives return 0 with the inputs destroyed. I did not reuse its program. I wrote the one in `evidence/`, confirmed the observation with outputs made by the sender function, and added the control, the partial layouts, the spend key, the default-callback run and the task's own cases. Its other results (about 11,500 scans compared with a reference scanner without a mismatch) are not part of this finding.

### Limits

- One machine (x86-64 Linux, gcc 14.2.0), four builds, three outputs, no label lookup.
- No in-tree or known external caller uses the layout.
- What the function would do with this layout if the zeroing were moved is not measured; see the first follow-up.
- The programs ran in a disposable container through a launcher that denies socket system calls (`evidence/nonet.c`), because no container without network was available.

### Sources

`rbitcoin-org/libsecp521r1` at `5576d1da62415864b2046e0e208ad63f89d95258`, MIT, read only, blobs checked with `git ls-tree`: `p521/src/modules/silentpayments/main_impl.h`, `p521/include/secp521r1_silentpayments.h`, `p521/src/p521_impl.h`, `src/modules/silentpayments/main_impl.h`. Ten lines of the first file are quoted above; no upstream file is copied into this repository.
