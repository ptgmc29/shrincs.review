---
id: "FND-231979"
type: "finding"
title: "check.sh timing follows only the calls named by an inherited CALLS and reports it like a full run"
summary: "check.sh L129 runs make check-steps without clearing CALLS, which the Makefile passes to step_test as the calls to follow. CALLS=1 follows only sign, CALLS=12000 (run.sh's documented count) three calls, and check.sh prints the same status as for all nine."
authors: [16511438]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/check.sh"
    blob: "1af9daf3d11ba302c707ee127248823d0016f1e8"
    lines: "129-130"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/check.sh#L129-L130"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/check.sh"
    blob: "1af9daf3d11ba302c707ee127248823d0016f1e8"
    lines: "15-29"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/check.sh#L15-L29"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/check.sh"
    blob: "1af9daf3d11ba302c707ee127248823d0016f1e8"
    lines: "6-7"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/check.sh#L6-L7"
links:
  - type: "about"
    target: "SPC-anthropic-000002-proofs-soundness"
  - type: "cites"
    target: "GRV-147233"
follow_ups:
  - title: "Do other check.sh levels read make variables from the caller's environment?"
    question: "check.sh clears CPUS for signals.sh (L130) but no other variable. Which other make variables of code/small/Makefile (for example OUT, CFLAGS, RUN) change what a check.sh level runs when set in the environment, and would any of them change the reported status?"
    why: "The same leak could narrow or redirect other levels."
    targets: ["SPC-anthropic-000002-proofs-soundness"]
finding_type: "discrepancy"
claim: "At a9d52cd5, when the variable CALLS is set in the caller's environment, './check.sh timing' runs step_test (C and Rust) only on the calls whose digits CALLS holds, and check.sh's step function prints the same status line and the same counted lines as for the full nine calls, contrary to check.sh L7, which says the level ends INCOMPLETE when a part was skipped."
targets: ["SPC-anthropic-000002-proofs-soundness"]
claimed_severity: "informational"
severity_argument: "Informational (policy/severity.yaml, informational row: a concrete, actionable test-coverage defect in a pinned baseline implementation that can leave a specified requirement untested). The code under test is unchanged and no property is broken; the defect is that the timing level's report cannot tell a narrowed run from a complete one. The note's own bench/uarch/run.sh documents CALLS as an environment variable, so exporting it is a plausible path, not a contrived one."
assumptions:
  - "check.sh timing is how the note asks a reader to check secret-independence instruction by instruction (check.sh L6, SOUNDNESS.md Running the checks)."
evidence: "Executed in a no-network container from a fresh copy of the pinned tree, twice: check.sh's own step function (L13-29, sourced unchanged) on make check-steps with CALLS=1, CALLS=12000, CALLS=9 and CALLS unset; output in evidence/evidence.txt and the script in evidence/calls.sh."
finder_confidence: 0.9
prior_art: "GRV-147233 raised the question as a follow-up; no record covers CALLS. GRV-144506 and FND-210917 concern what the step and taint levels cover, not this variable."
task: "TASK-966050"
lease: "LSE-269246"
---

# check.sh timing follows only the calls named by an inherited CALLS and reports it like a full run

## What the text says

check.sh says its timing level follows secrets instruction by instruction in C and Rust, and ends INCOMPLETE when a part was skipped ([L6-L7](https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/check.sh#L6-L7)). Its first step is `make check-steps check-trace check-rust-steps` ([L129](https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/check.sh#L129)).

## The issue

The Makefile passes `$(CALLS)` to step_test ([L78](https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/Makefile#L77-L78), [L249](https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/Makefile#L245-L249)) and never sets it, so make takes it from the environment. step_test follows only the calls whose digits it is given ([step_test.c L644-L654](https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/tests/step_test.c#L644-L654)) and prints nothing for the others. check.sh clears CPUS for the next step ([L130](https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/check.sh#L130)) but not CALLS, and its step function ([L15-L29](https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/check.sh#L15-L29)) sees no skip. The note's own [bench/uarch/run.sh](https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/bench/uarch/run.sh#L4-L11) documents CALLS as an environment variable with default 12000, which step_test reads as calls 1, 2 and 0.

## Does it matter

No pinned code becomes wrong, but the report does. A reader who exported CALLS for the timing study gets a step check of one or three calls out of nine, with the same status as a full run: ok and PASS on a processor with no feature skips.

## What would fix it

Run the step as `env -u CALLS make ...`, like CPUS, or set CALLS with `override` in the Makefile, or have step_test print a SKIPPED line for each call it leaves out.

## Words I introduce

*narrowed run*: a check-steps run whose argument names fewer than the nine calls.

## Method
- Claim: with CALLS set in the environment, make check-steps under check.sh follows only the calls CALLS names and check.sh's step function reports it exactly as the full run
- Container: sr-task-966050, image bitcoin-core-dev, pinned note tree (check.sh 1af9daf3, code/small/Makefile 44a2b2fc, tests/step_test.c 59a97528, bench/uarch/run.sh 91779afe) copied fresh to /build/cn for each run
- Tests found: code/small/Makefile targets check-steps and check-rust-steps (tests/step_test.c), run by check.sh timing L129
- Tests run: code/small/Makefile check-steps, CALLS unset, run 1 and run 2: pass
- Tests run: code/small/Makefile check-steps, CALLS=1, run 1 and run 2: pass
- Tests run: code/small/Makefile check-steps, CALLS=12000: pass
- Tests run: code/small/Makefile check-steps, CALLS=9 (control, not a call digit): fail
- Repro: /work/repro/calls.sh: CALLS=1 follows 22 runs of sign only; unset follows all nine calls (ecdh, ecdh_prepared, multiply, prepare_peer, public_key, public_keys8, refusals, sign8, sign); check.sh's step output is byte-identical between the two (partly with six processor-feature SKIPPED lines in both)
- Repro: /work/repro/calls12000.sh: CALLS=12000 follows ecdh, sign and public_key only and step prints the same partly line; CALLS=9 is refused (FAILED, "calls are digits from 0 to 8"), so the harness rejects bad values but not narrowing
- Root cause: check.sh:129 runs make check-steps check-rust-steps without clearing CALLS (L130 clears only CPUS), and code/small/Makefile:78 and code/small/Makefile:249 pass $(CALLS) to step_test, which follows only the listed calls (tests/step_test.c:654) and prints nothing for the rest

The Rust target was not built: the image has no Rust toolchain. Its recipe passes the same $(CALLS) to the same tests/step_test.c (Makefile L248-L249), so the C runs stand for it.

## Detailed write-up

From evidence/evidence.txt (both runs agree):

```
CALLS=1      partly  code/small: make check-steps   calls followed: 22 sign
unset        partly  code/small: make check-steps   calls followed: 22 each of ecdh, ecdh_prepared, multiply,
                                                    public_key, public_keys8, refusals, sign8, sign; 36 prepare_peer
CALLS=12000  partly  code/small: make check-steps   calls followed: 22 each of ecdh, public_key, sign
CALLS=9      FAILED  code/small: make check-steps   calls are digits from 0 to 8
lines the L18 pattern counts: 6 in every accepted run, the same six processor-feature skips
```

## What would falsify this

A run of `./check.sh timing` at this commit with CALLS exported in which check.sh prints partly, INCOMPLETE or FAILED because of the narrowing, rather than because of processor features; or a line in check.sh or code/small/Makefile at this commit that clears or overrides CALLS.
