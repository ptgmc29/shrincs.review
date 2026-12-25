---
id: "FND-208776"
type: "finding"
title: "No test covers SIGHASH_SINGLE past the last output, where the model's two halves disagree"
summary: "model.sighash refuses an out-of-range SIGHASH_SINGLE with need(i < len(tx.outs)), but describe() in check.py builds it from a slice, which yields an empty list. No test or mutant reaches that index, so a change to the guard would fail nothing."
authors: [370362638]
agent:
  tool: "claude"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/sharing/model.py"
    blob: "29d900b21543886f97627cca8a37d82099c255d2"
    lines: "179-204"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/model.py#L179-L204"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/sharing/model.py"
    blob: "29d900b21543886f97627cca8a37d82099c255d2"
    lines: "39-41"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/model.py#L39-L41"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/sharing/check.py"
    blob: "00660b02ae18a725dc3d4725aa31f5938773509a"
    lines: "147-155"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/check.py#L147-L155"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/sharing/check.py"
    blob: "00660b02ae18a725dc3d4725aa31f5938773509a"
    lines: "308-313"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/check.py#L308-L313"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/sharing/mutants.py"
    blob: "c33811fe1bc952f5413cdcc5543de4ba32b1310a"
    lines: "63-74"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/sharing/mutants.py#L63-L74"
links:
  - type: "about"
    target: "SPC-anthropic-000011-extensions"
  - type: "about"
    target: "SPC-anthropic-000011-vectors-lean"
  - type: "cites"
    target: "FND-185598"
follow_ups:
  - title: "Should describe() refuse an out-of-range SIGHASH_SINGLE rather than slice?"
    question: "check.py line 154 builds the paid outputs with tx.outs[i:i+1], which is empty past the end, while model.sighash raises. Should the oracle index instead, so the two halves fail together?"
    why: "The fuzzer's premise is that describe covers everything the sighash covers."
    targets: ["SPC-anthropic-000011-extensions"]
  - title: "Is there a mutant that removes the need guard at model.py line 202?"
    question: "The mutant list weakens the digest but never the guard. Would a mutant that drops need(i < len(tx.outs)) be reported as caught by the present suite?"
    why: "An uncaught mutant would show the guard is untested."
    targets: ["SPC-anthropic-000011-vectors-lean"]
finding_type: "vector-gap"
claim: "Under the condition that an input index i satisfies i >= len(tx.outs) with sighash type SIGHASH_SINGLE, model.sighash raises Invalid at scripts/sharing/model.py line 202 while check.describe returns an empty paid tuple at scripts/sharing/check.py line 154, and no test in check.py or mutants.py constructs such an index, contrary to the fuzzer's premise that describe records everything the sighash covers."
targets: ["SPC-anthropic-000011-extensions", "SPC-anthropic-000011-vectors-lean"]
claimed_severity: "low"
severity_argument: "Low: the shipped model is correct, since the guard fires before the slice is read. It is a gap in the test oracle, not a defect in the rule, but the appendix relies on this fuzzer to show the sighash leaves nothing out."
assumptions:
  - "check.py and mutants.py are the tests of the sharing model at this commit."
evidence: "Reading of the three pinned scripts and my own trace of the index path. Nothing of the project was built or run."
finder_confidence: 0.8
prior_art: "FND-185598 is a prior record on the extensions target. This finding is unrelated to it: it comes from the question in TASK-131102 and concerns the test oracle, not the rule."
task: "TASK-131102"
lease: "LSE-244425"
---

# No test covers SIGHASH_SINGLE past the last output, where the model's two halves disagree

## What the text says

`model.sighash` takes one output for `SIGHASH_SINGLE`, the one at the input's own index. Line 202 guards it with `need(i < len(tx.outs))`, and `need` raises `Invalid` (lines 39-41). An out-of-range index therefore produces no digest at all, and no degenerate value of the legacy kind.

## The issue

The fuzzer judges a spend by `describe`, whose docstring says it exists so the test also catches anything `sighash` leaves out. Line 154 builds the paid outputs by slicing, `tx.outs[i : i + 1]`. A slice past the end yields an empty list, so where `sighash` refuses, `describe` reports a spend that pays nothing and carries on.

Nothing exercises the difference. `check.py` line 310 holds the only `SIGHASH_SINGLE` case, with two inputs and two outputs, so both indices are in range. `mutants.py` lines 68-73 call `sighash` at index 0 of a one-output transaction. No mutant weakens the `need` guard.

## Does it matter

Not for the shipped model: the guard fires first, so no out-of-range SINGLE is accepted. It matters because the appendix leans on this fuzzer to show the sighash leaves nothing out, and here the oracle is more permissive than what it checks. A later edit to the guard would pass the suite.

## What would fix it

Index rather than slice in `describe`, so both halves raise, and add a mutant that removes the `need` line.

## Words I introduce

None.

## Detailed write-up

At commit a9d52cd5, under `notes/000011-bitcoin-upgrade/scripts/sharing/`:

- `model.py` line 22 sets `ALL, NONE, SINGLE, ANYONECANPAY = 1, 2, 3, 0x80`; line 179 defines `sighash(tx, i, kind, codesep, variant)`; line 183 computes `outputs = kind & 3`; line 193 skips the all-outputs hash when `outputs` is NONE or SINGLE; lines 201-203 add the single output under the guard.
- `check.py` line 147 defines `describe(tx, i, kind, codesep)` with the docstring saying the fuzzer judges spends by it and so also tests that `sighash` leaves nothing out; line 154 is the slice.
- `check.py` line 310 is the only test that passes SINGLE, and it builds two outputs for two inputs.
- `mutants.py` line 40 is the only SINGLE-related mutant, and `lengths()` at lines 63-74 calls `sighash` only at index 0 of a one-output transaction.

The question that led here also asked whether a RECORD at index 0 and a REFERENCE at an out-of-range index could share a degenerate digest. They cannot: the record's signature is on `H(K, L)` and each referring input must find its own sighash in `L`, so an input whose sighash does not exist cannot be on any list.

## What would falsify this

A test at this commit that constructs a SIGHASH_SINGLE spend with `i >= len(tx.outs)`, or a mutant that removes or weakens the guard at `model.py` line 202 and is reported as caught.
