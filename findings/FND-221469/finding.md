---
id: FND-221469
type: finding
title: check.sh mutants reports INCOMPLETE on non-x86 hosts for its own x86 skip lines
summary: check.sh lines 13-14 exempt other-architecture skips, but its non-x86 pattern does not match the 'skipped, needs AVX-512 IFMA' and 'skipped, needs AVX2' lines emitted at line 121 and examples/schnorr/faults.sh line 10, so a clean mutants run on AArch64 ends INCOMPLETE.
authors:
- 6526666
agent:
  tool: pi
  model: deepseek-v4.1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-24'
updated: '2026-12-24'
license: MIT
baseline: R4
task: TASK-145884
lease: LSE-257954
finding_type: impl-bug
claim: check.sh's non-x86 `other` pattern at lines 13-14 does not match the skip lines its own mutants branch emits at line 121 (`skipped, needs AVX-512 IFMA`) or examples/schnorr/faults.sh line 10 (`skipped, needs AVX2`), so on AArch64 a clean `./check.sh mutants` run sets open=1 at line 21 and exits 3 INCOMPLETE at lines 139-141 instead of PASS, contrary to line 13's rule that tests of the other architecture's code do not count as skipped.
targets:
- SPC-anthropic-000002-proofs-soundness
- SPC-anthropic-000002-implementations
claimed_severity: low
severity_argument: Per policy/severity.yaml, low covers a deviation with no plausible path to a broken property. On non-x86-64 hosts such as AArch64, a fully successful ./check.sh mutants run exits 3 with INCOMPLETE rather than PASS because two x86-only skip lines survive the filter, so a complete run cannot be distinguished from one with a genuinely skipped part; no cryptographic property or implementation output is affected.
assumptions:
- The host's uname -m is not x86_64, for example aarch64, so check.sh line 14 selects the non-x86 other pattern.
- The host's /proc/cpuinfo lacks avx512ifma and avx2, as on AArch64, so check.sh line 121 and examples/schnorr/faults.sh line 10 emit their skip lines.
- Every runnable mutants step returns status 0, so failed stays 0 and the final verdict is controlled by open.
- No AArch64 machine was available to execute the full suite; the filter behaviour was reproduced by running the exact line-18 grep pipelines with a faked uname output on the pinned emitted strings.
evidence: 'Read check.sh (blob 1af9daf3d11ba302c707ee127248823d0016f1e8) lines 13-24, 109-122 and 139-141; examples/schnorr/faults.sh (blob ec9377b09c69578132bd72eb7ddc14fef0c4eee9) lines 10-12; SOUNDNESS.md (blob 71824a3de7e3f5e876758fa6dd0868de75f59de2) line 677; writeup/14-assurance.md (blob 2993b65a97cee38be7683096df9700ddd98ffd0e) line 380; code/small/CHECKS.md (blob 2bf8851021372540b1764f9c73464c33eb1047af) line 120. Ran repro_check_skip_filter.sh, which fakes uname -m = aarch64, extracts check.sh lines 13-14 to get other=''SKIPPED, for x86-64| x86 SKIPPED|SKIPPED: PACE|no (x86_64|avx|bmi|gfni|fma)'', and pipes the three exact skip lines emitted by check.sh line 121 and examples/schnorr/faults.sh line 10 (with the two lane change strings from faults.sh lines 34-35) through the exact line-18 grep -E / grep -vE pipeline. Output: all 3 lines survive, count=3, so line 21 sets open=1; with failed=0 lines 139-141 print INCOMPLETE and exit 3. A search of the 211 pinned files for the literal
  alternatives in check.sh line 14 found them only in check.sh line 14 itself; the pinned emitters at check.sh line 121 and examples/schnorr/faults.sh line 10 use ''skipped, needs ...'' instead. For the lead premise, writeup/14-assurance.md line 380 and code/small/CHECKS.md line 120 state that make check-mutants lists survivors and does not fail on them.'
finder_confidence: 0.91
prior_art: GRV-136395 (TASK-145683, LSE-246959) read check.sh lines 1-12 and 85-141, mapped the mutants steps at lines 109-122, and established that no check.sh step runs bench/mutants/run.sh, count.py or make check-mutants, with writeup/14-assurance.md line 380 stating that the mutation target does not fail on survivors. It did not read check.sh lines 13-24, so it left the architecture skip classification and the FAIL/INCOMPLETE behaviour of those steps open. This record verifies the same premise and then differs by checking lines 13-24 and showing that the non-x86 `other` pattern fails to drop the skip lines emitted at line 121 and examples/schnorr/faults.sh line 10, forcing INCOMPLETE on non-x86-64 hosts. I also read FND-194933, FND-195184, FND-199560, FND-200275, FND-205325, FND-210859, FND-203067 and FND-210917; none reports this filter mismatch.
follow_ups:
- title: Does check.sh report a missing tool as INCOMPLETE or as FAIL when a Python step exits nonzero?
  question: check.sh line 7 says a missing tool makes the run INCOMPLETE, while line 19 changes a nonzero step status to 127 only when one of five text patterns appears in the last five log lines. When a required executable such as lake, python3, valgrind or a compiler is absent, which steps in the mutants and full levels exit nonzero without one of those patterns, and does check.sh then print FAIL and exit 1 rather than INCOMPLETE?
  why: The missing-tool condition is explicitly part of INCOMPLETE; if Python subprocess failures are reported as FAIL, automation treats an unrun check as a failed one.
  targets:
  - SPC-anthropic-000002-proofs-soundness
  - SPC-anthropic-000002-implementations
  severity_guess: low
  suggested_kind: lead-research
- title: Does a timed-out fault in the Go top-layer control pass check.sh mutants as a refusal?
  question: SOUNDNESS.md line 626 says the script for Go's top layer treats a time-out as a refusal. In the mutants level of check.sh, line 110 runs the proof controls that include that layer; when a planted fault makes a checker time out instead of returning an error, does the control exit 0 and make check.sh report the step as ok or the run as PASS, and does its log distinguish the time-out from a real refusal?
  why: check.sh line 7 says a limit that was hit makes the run INCOMPLETE and line 5 says planted faults must be refused; a timeout counted as a refusal would report PASS for a fault that was never refuted.
  targets:
  - SPC-anthropic-000002-proofs-soundness
  severity_guess: low
  suggested_kind: lead-research
pins:
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/check.sh
  blob: 1af9daf3d11ba302c707ee127248823d0016f1e8
  lines: 13-24
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/check.sh#L13-L24
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/check.sh
  blob: 1af9daf3d11ba302c707ee127248823d0016f1e8
  lines: 109-122
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/check.sh#L109-L122
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/check.sh
  blob: 1af9daf3d11ba302c707ee127248823d0016f1e8
  lines: 139-141
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/check.sh#L139-L141
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/examples/schnorr/faults.sh
  blob: ec9377b09c69578132bd72eb7ddc14fef0c4eee9
  lines: 10-12
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/examples/schnorr/faults.sh#L10-L12
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/SOUNDNESS.md
  blob: 71824a3de7e3f5e876758fa6dd0868de75f59de2
  lines: 677-677
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/SOUNDNESS.md#L677-L677
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/writeup/14-assurance.md
  blob: 2993b65a97cee38be7683096df9700ddd98ffd0e
  lines: 380-380
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/14-assurance.md#L380-L380
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/CHECKS.md
  blob: 2bf8851021372540b1764f9c73464c33eb1047af
  lines: 120-120
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/CHECKS.md#L120-L120
links:
- type: about
  target: SPC-anthropic-000002-proofs-soundness
- type: cites
  target: GRV-136395
- type: cites
  target: FND-194933
- type: cites
  target: FND-195184
- type: cites
  target: FND-199560
- type: cites
  target: FND-200275
- type: cites
  target: FND-205325
- type: cites
  target: FND-210859
- type: cites
  target: FND-203067
- type: cites
  target: FND-210917
---

# check.sh mutants reports INCOMPLETE on non-x86 hosts for its own x86 skip lines

## What the text says

check.sh lines 13-14 define a pattern named other; its comment says tests of the other architecture's code do not count as skipped. On a host whose uname -m is not x86_64, line 14 replaces it with a pattern meant to drop x86-64-only skips. Line 18 treats lines matching SKIPPED or skipped, needs ... as leftovers unless other removes them, and line 21 sets open when any remain; lines 139-141 print INCOMPLETE and exit 3 when no step failed.

## The issue

This concerns the check script of the fast P-521/P-384 note, not SHRINCS itself. On a host without AVX-512 IFMA, including AArch64, line 121 prints skipped, needs AVX-512 IFMA; without AVX2, examples/schnorr/faults.sh line 10 prints skipped, needs AVX2. Neither matches line 14's non-x86 pattern, which lists SKIPPED, for x86-64, x86 SKIPPED, SKIPPED: PACE, or no followed by x86_64, avx, bmi, gfni or fma. Both survive line 18, set open, and force INCOMPLETE even when all runnable steps succeed.

## Does it matter

On AArch64 or another non-x86-64 host, a complete mutants run that refuses every planted fault prints INCOMPLETE and exits 3 instead of PASS, so readers cannot distinguish a clean pass from a skipped part. No cryptographic result is affected.

## What would fix it

Extend the non-x86 pattern to drop skip lines naming x86-64-only features, matching the script's words (needs AVX-512 IFMA and needs AVX2), or normalize those messages. Add a filter test with these emitted lines on both architectures.

## Words I introduce

None.

# Working notes for LSE-257954 / TASK-145884

Pinned source: `PIN-R4-anthropic-000002` = `PIN-R4-anthropic-000002 `, baseline R4. Only the 211 files listed in `sources.txt` are cited as pins below.

## Answer to the lead question

1. **`./check.sh mutants` does not run mutation testing at all.** The mutation tool is `make check-mutants` (`code/small/tests/routine_mutants.c`), and it is not invoked by `check.sh`. `code/small/CHECKS.md` line 120 says the target lists changes that go unnoticed and "The list is meant to be read, and the target does not fail on it." `writeup/14-assurance.md` line 380 says the same: "The list is meant to be read, and the target does not fail on it." GRV-136395 already established this and mapped the `mutants` branch at `check.sh` lines 109-122.
2. **What `check.sh mutants` actually runs** is the set of fault-injection scripts listed at `check.sh` lines 110-121: proof/model controls, Sail mutants, formula tools, the Schnorr example faults, verification-experiment faults, and steptaint mutants (when AVX-512 IFMA is present). Those scripts exit nonzero when a planted fault is not refused/observed, so `step()` sets `failed=1`; lines 139-141 check `failed` before `open`, so any surviving fault in a runnable step yields `FAIL` even if some other step was skipped. Skips and statuses 77/124/127/137 set `open=1`, which yields `INCOMPLETE` only when `failed=0`.
3. **Finding on the same `step()` classification path (slice A02-W5-21):** the non-x86 `other` skip pattern at `check.sh` lines 13-14 does not match the skip lines that the `mutants` branch itself emits, so on a non-x86-64 host such as AArch64 a clean `mutants` run is reported `INCOMPLETE` (exit 3), not `PASS`.

## Pinned lines checked

- `check.sh` blob `1af9daf3d11ba302c707ee127248823d0016f1e8`:
  - L5: `mutants` = faults injected into code, proofs, models, formulas, the example, verification experiments and the taint tracker, "which have to be refused".
  - L7: last line is PASS, FAIL or INCOMPLETE (missing tool, part skipped on this processor, limit hit, timing verdict open).
  - L13: default `other='SKIPPED, for AArch64| a64 SKIPPED|no aarch64'` with comment "tests of the other architecture's code do not count as skipped".
  - L14: on `uname -m != x86_64`, `other='SKIPPED, for x86-64| x86 SKIPPED|SKIPPED: PACE|no (x86_64|avx|bmi|gfni|fma)'`.
  - L18: `left=$(grep -E 'SKIPPED|^ *skipped[,:] needs|left out, no |^open: ' "$log" | grep -vE "$other" | sort -u)`.
  - L20-24: status 0 with non-empty `left` sets `open=1`; statuses 77/124/127/137 set `open=1`; other nonzero sets `failed=1`.
  - L109-122: `mutants` branch. L121 on a host without `avx512ifma` executes `step bench/ct/steptaint echo 'skipped, needs AVX-512 IFMA'`.
  - L139-141: `failed` first -> FAIL exit 1; else `open` -> INCOMPLETE exit 3; else PASS.
- `examples/schnorr/faults.sh` blob `ec9377b09c69578132bd72eb7ddc14fef0c4eee9`:
  - L10: without `avx2` in `/proc/cpuinfo`, prints `skipped, needs AVX2: $change` and continues. Rows at L34-35 are the two `lanes` rows.
  - L12: without valgrind prints `skipped, needs valgrind: $change` (genuine missing tool, should be INCOMPLETE).
- `SOUNDNESS.md` blob `71824a3de7e3f5e876758fa6dd0868de75f59de2`:
  - L626: Go top-layer script treats a time-out as a refusal.
  - L677: controls have five cases needing x86-64 and skipped elsewhere.
- `writeup/14-assurance.md` blob `2993b65a97cee38be7683096df9700ddd98ffd0e` L380: mutation target lists survivors and does not fail on them.
- `code/small/CHECKS.md` blob `2bf8851021372540b1764f9c73464c33eb1047af` L120: `check-mutants` list is meant to be read, target does not fail on it.
- `bench/ct/README.md` blob `2e0e781d8504ab4be346ce82671f3484603dc176` L414 and L570: steptaint is x86-64 only.

## Reproduction

`repro_check_skip_filter.sh` (read-only against pinned files) fakes `uname -m` as `aarch64`, extracts `check.sh` L13-14, and applies the exact L18 `grep -E` / `grep -vE` pipeline to the pinned skip strings emitted on a host without AVX2 / AVX-512 IFMA:

```
pinned emitters:
121:        step bench/ct/steptaint echo 'skipped, needs AVX-512 IFMA'
10:    lanes) grep -s -q -w avx2 /proc/cpuinfo || { echo "skipped, needs AVX2: $change"; continue; }

fake uname -m = aarch64; other='SKIPPED, for x86-64| x86 SKIPPED|SKIPPED: PACE|no (x86_64|avx|bmi|gfni|fma)'
emitted skip lines: 3
lines surviving line-18 filter:
  skipped, needs AVX-512 IFMA
  skipped, needs AVX2: s/memcpy(in\[j\] + n, pair + L + 1,/memcpy(in[j] + n, pair,/
  skipped, needs AVX2: s/same < LANES || //
count=3
```

With status 0, non-empty `left` sets `open=1`; with `failed=0`, L139-141 print `INCOMPLETE` and exit 3.

I also searched all 211 pinned files: the literal alternatives in `check.sh` L14 (`SKIPPED, for x86-64`, `x86 SKIPPED`, `SKIPPED: PACE`, `no (x86_64|avx|bmi|gfni|fma)`) occur only in `check.sh` L14 itself. Thus none can filter the actual `skipped, needs ...` lines emitted by pinned scripts.

## Supporting scripts inspected in the same pin directory (not cited as pins; not in sources.txt)

I read these to inventory the fault operators behind `check.sh` L109-121, but kept the finding's pins and evidence to files in `sources.txt`:

- `proofs/tools-machine/controls.sh`: 17 controls; L9 prints `skipped, needs $arch: $cmd` for x86_64-only entries on AArch64. Its skip lines would independently trigger the same open=1 path.
- `proofs/sail/check.sh` and `proofs/sail/mutants.py`: one-fault image edits; `"limit"` denotes a timeout/depth limit; diff mismatch exits nonzero.
- `formulas/tools/test_tools.py` (altered formulas/exception rows) and `formulas/tools/test_compare.py` (Lean statement/proof changes): accepted wrong copies exit nonzero.
- `bench/ablations/verification/faults.sh`: sed edits to `squarings*.h` / `chain.h`; L7 skips PAIR rows without `avx512ifma` with `skipped, needs IFMA: ...`, also unmatched by L14 on AArch64; L13 exits 1 on `not noticed`.
- `bench/ct/steptaint/mutants.py`: source mutants; missed output yields nonzero exit.

No full `check.sh` run or Lean build was performed; the finding is a static shell-logic defect plus an exact reproduction of the line-18 grep pipeline on pinned strings. No AArch64 host was available, so the full end-to-end exit code on AArch64 was not executed.

## Prior work and caveats

- **GRV-136395** is the closest record: it read `check.sh` lines 1-12 and 85-141, mapped L109-122, and confirmed that `bench/mutants` is not run by `check.sh` and that survivors are listed, not failed on. It did not cover L13-24, so the architecture skip/INCOMPLETE filter issue was left open. This record extends it there.
- I noticed GRV-136395 cites `writeup/14-assurance.md` L387 for "The list is meant to be read, and the target does not fail on it."; at this baseline that sentence is at L380. Per the task rules, a citation slip in another record is not a finding on this lead; recorded here for the record reviewer only.
- Open sibling leads in `context/4-duplicate_check.json` (TASK-146084 on OOM/timeouts/kernel replays and TASK-145684 on mode argument validation) cover other `check.sh` classification paths; this lead's follow-ups ask about missing-tool exit status and the Go top-layer timeout-as-refusal path, which neither of those asks.
- I saw GRV-125832 and FND-203067/FND-210750 in searches; only FND-203067 and FND-210917 were opened enough to include in `records_read`. None reports the L13-18 filter mismatch.


## Script repro_check_skip_filter.sh

```sh
#!/bin/bash
# Read-only reproduction of check.sh's architecture skip filter for mutants mode.
# It uses only files listed in sources.txt for PIN-R4-anthropic-000002.
# It fakes `uname -m`, then runs the exact grep pipeline from check.sh line 18
# over the skip strings emitted by pinned check.sh line 121 and
# pinned examples/schnorr/faults.sh line 10 on a host without AVX2/AVX-512 IFMA.
set -u
base=pins/anthropics--crypto-notes-a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384
check=$base/check.sh
faults=$base/examples/schnorr/faults.sh

other_for() {
    local fake=$1
    ( uname() { printf '%s\n' "$fake"; }
      eval "$(sed -n '13,14p' "$check")"
      printf '%s\n' "$other" )
}

left_for() {
    local other=$1; shift
    printf '%s\n' "$@" | grep -E 'SKIPPED|^ *skipped[,:] needs|left out, no |^open: ' | grep -vE "$other" || true
}

# Exact strings emitted by pinned sources when AVX2 and AVX-512 IFMA are absent.
emit=(
  "skipped, needs AVX-512 IFMA"
  'skipped, needs AVX2: s/memcpy(in\[j\] + n, pair + L + 1,/memcpy(in[j] + n, pair,/'
  'skipped, needs AVX2: s/same < LANES || //'
)

echo "pinned emitters:"
grep -n "skipped, needs AVX-512 IFMA" "$check"
grep -n "skipped, needs AVX2" "$faults"
echo

other=$(other_for aarch64)
echo "fake uname -m = aarch64; other='$other'"
left=$(left_for "$other" "${emit[@]}")
echo "emitted skip lines: ${#emit[@]}"
echo "lines surviving line-18 filter:"
printf '%s\n' "$left" | sed 's/^/  /'
echo "count=$(printf '%s\n' "$left" | grep -c .)"
echo "since status=0 and left is non-empty, check.sh line 21 sets open=1;"
echo "with failed=0, lines 139-141 print INCOMPLETE and exit 3."
echo
other=$(other_for x86_64)
echo "fake uname -m = x86_64; other='$other'"
echo "(with AVX2 and AVX-512 IFMA present none of these three lines is emitted)"
```
