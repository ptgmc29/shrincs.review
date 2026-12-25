---
id: "FND-227137"
type: "finding"
title: "gen/README.md says all sixteen routines' stack is cleared; for the two in floating point it is not"
summary: "code/small/gen/README.md line 56 says routines.h lists the sixteen routines and the interpreter probes and clears that much stack. For the two routines in floating point, on public numbers, MACHINE.md line 129 says their stack is not cleared; their program ends with END 0, which clears nothing."
authors: [87592988]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "read the pinned source and drafted the record"
created: "2026-12-24T14:44:06Z"
updated: "2026-12-24T14:44:06Z"
license: "MIT"
baseline: "R4"
task: "TASK-143244"
lease: "LSE-263690"
finding_type: "docs"
claimed_severity: "informational"
claim: >-
  At anthropics/crypto-notes a9d52cd52f439085d5bcb306a8c318cd258878e9 (PIN-R4-anthropic-000002),
  notes/000002-fast-p521-p384/code/small/gen/README.md L56 says that c/routines.h "lists the sixteen
  routines and the amount of stack that each one takes. The interpreter probes and clears that much
  stack". Two of the sixteen, 384_open_base and 384_open_times (c/routines.h L28-32: floating point,
  reached only by fastp_run_open384, on public numbers), have their stack not cleared: code/small/MACHINE.md
  L129 says "their stack is not cleared", MACHINE.md L215 says no statement concerns time or clearing
  for that call, and SOUNDNESS.md L103 makes "No claim on timing or clearing". The pinned code agrees
  with MACHINE.md: c/curve.c L529-541 ends the program that fastp_run_open384 runs (L934) with END 0,
  rust/src/curve.rs L482-489 does the same, and c/machine.h L83-84 defines END to clear only "unless n
  is 0". gen/README.md L56 therefore holds for the fourteen routines for secrets and overstates for the
  two. Static reading only; the two routines see public numbers only, no code is wrong, and the
  fourteen routines for secrets are not affected.
targets:
  - "SPC-anthropic-000002-implementations"
  - "SPC-anthropic-000002-field-uarch"
severity_argument: >-
  Informational row of policy/severity.yaml (severity-4): "A concrete, actionable clarity,
  documentation, or test-coverage defect in a pinned upstream specification, proof, or baseline
  implementation ... that can plausibly confuse an implementer". The generator README is where the
  routines and their stack figures are introduced, and its sentence gives a reader the wrong scope of
  clearing for two of the sixteen routines; MACHINE.md and the code say otherwise. No property breaks:
  the two routines take public numbers only, so the uncleared stack holds no secret from them, and
  nothing in the code changes. Not low or above: no deviation of behaviour, only of text.
assumptions:
  - "Static reading only; nothing was built, assembled or run."
  - "Blobs at a9d52cd52f439085d5bcb306a8c318cd258878e9 match the PIN-R4-anthropic-000002 manifest: code/small/gen/README.md 53c15d1b0e6fa9a4578c1a4aca21e30d4ca4ac02, code/small/MACHINE.md cd10c3a4d92e9044de4a76784dbd68032e583f17, SOUNDNESS.md 71824a3de7e3f5e876758fa6dd0868de75f59de2, code/small/c/routines.h 83047ed6164a036e432839d6775c068814e1f5d6, code/small/c/machine.h a4b57187e436092c2248ff9d4e7db822d248d0ee, code/small/c/curve.c 77f6e352795b4ba10a3fc11ebe064042ee95d467, code/small/rust/src/curve.rs 2c923f071aa01eefca9d6d325f34336d99c19efe."
  - "Files outside the manifest were read as text only and are marked so where cited: code/small/gen/routines.go, code/small/gen/open384.go, code/small/asm/machine_x86_64.S, code/parts/machine_aarch64.1."
evidence: >-
  Side 1. gen/README.md L54-56 (section Routines): routines.h "lists the sixteen routines and the amount
  of stack that each one takes. The interpreter probes and clears that much stack, and the generator
  stops if a frame exceeds that amount." No other line of that file limits this to the routines for
  secrets: L60 (the handlers that call routines), L66 (verification in floating point, on public
  numbers), L70 ("open means on public numbers"), L102 (no entry for secrets reaches floating-point
  arithmetic) and L103 (a store to each page of stack before a routine) say nothing about clearing for
  the two. Side 2. routines.h L10-32 has sixteen rows: ROUTINES_ARM 5 (L11-15), ROUTINES_X86 9 (L18-26),
  ROUTINES_OPEN 2 (L31-32), with L28-29 "only fastp_run_open384 reaches these, on public numbers".
  MACHINE.md L108: "Fourteen routines operate on secrets"; L129: "their stack is not cleared"; L188
  describes clearing as a call on secrets ends; L215: "no statement concerns time or clearing".
  SOUNDNESS.md L99 covers the fourteen routines for secrets, L103 the two in floating point. Code.
  curve.c L536-540 builds, for KIND_AVX2 with routines, BASE and TIMES with OPEN_BYTE, six REDUCE and
  END 0; L934 runs with fastp_run_open384 the OPEN_WORDS words that start at the place set at L529 (L541). rust/src/curve.rs L482-489
  emits the same END 0. machine.h L83-84: END clears registers, slots, digits, scratch and stack
  "unless n is 0". Outside the manifest: the open384 interpreter sends END to Lleave
  (machine_x86_64.S L110914-110916), where n = 0 jumps to Lleave512_out before any clearing
  (L31356-31361); gen/routines.go L140-148 calls the probe before each open routine; gen/open384.go
  L371-372 says "The caller probes the stack (routines.go); nothing clears it, since all is public",
  which agrees with MACHINE.md L129.
finder_confidence: 0.85
prior_art: >-
  MCP duplicate_check on the claim returned duplicate=false; nearest were GRV-124219, its follow-up on
  the uncleared open384 stack, and GRV-121353's follow-up on the MXCSR guard. rsearch over graveyard/,
  findings/ and tasks/ (corpus upstream/main 1b7b4be51f5) for "probes and clears", "sixteen routines"
  with gen/README, open384 or ROUTINES_OPEN with "not cleared" or "no claim on timing or clearing", and
  floating-point routines with clearing found no record stating the gen/README.md L56 mismatch. GRV-124219
  quotes MACHINE.md's "not cleared" in a follow-up; GRV-120334 counts the sixteen routines as 5 + 9 + 2;
  GRV-136162 states that only END 0, used by verification, skips clearing; GRV-123853 and GRV-130226
  cite gen/README.md L54-56 for the list of sixteen routines.
links:
  - type: "about"
    target: "SPC-anthropic-000002-implementations"
  - type: "about"
    target: "SPC-anthropic-000002-field-uarch"
  - type: "about"
    target: "PIN-R4-anthropic-000002"
  - type: "cites"
    target: "GRV-124219"
    note: "States that fastp_run_open384, the Zen 2/3 floating-point interpreter, runs under the same MXCSR guard as the machines for secrets, and asks in a follow-up whether its uncleared stack can hold words of an earlier secret call."
  - type: "cites"
    target: "GRV-136162"
    note: "States that the only END that skips clearing is END 0, used only by verification programs, where the scalars are public."
  - type: "cites"
    target: "GRV-120334"
    note: "States that 000002's shared x86-64 assembly clears GPR and YMM/ZMM state at its single exit, adding ZMM16-31 and K0-7 on IFMA."
  - type: "cites"
    target: "GRV-131202"
    note: "States that SOUNDNESS.md L99 says each of the fourteen secret routines clears nothing by itself and that clearing sits at the single interpreter exit."
pins:
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/gen/README.md"
    blob: "53c15d1b0e6fa9a4578c1a4aca21e30d4ca4ac02"
    lines: "56-56"
    symbol: "routines.h lists the sixteen routines; the interpreter probes and clears that much stack"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/gen/README.md#L56-L56"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/MACHINE.md"
    blob: "cd10c3a4d92e9044de4a76784dbd68032e583f17"
    lines: "129-129"
    symbol: "the two routines in floating point, run by fastp_run_open384 on public numbers: their stack is not cleared"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/MACHINE.md#L129-L129"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/SOUNDNESS.md"
    blob: "71824a3de7e3f5e876758fa6dd0868de75f59de2"
    lines: "103-103"
    symbol: "the two routines in floating point, on public data: no claim on timing or clearing"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/SOUNDNESS.md#L103-L103"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/c/routines.h"
    blob: "83047ed6164a036e432839d6775c068814e1f5d6"
    lines: "28-32"
    symbol: "ROUTINES_OPEN: in floating point, reached only by fastp_run_open384, on public numbers"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/routines.h#L28-L32"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/c/machine.h"
    blob: "a4b57187e436092c2248ff9d4e7db822d248d0ee"
    lines: "83-84"
    symbol: "END: unless n is 0, clear the registers, slots, digits and scratch, and the stack"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/machine.h#L83-L84"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/c/curve.c"
    blob: "77f6e352795b4ba10a3fc11ebe064042ee95d467"
    lines: "529-541"
    symbol: "the program for fastp_run_open384: BASE and TIMES with OPEN_BYTE, six REDUCE, END 0"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/curve.c#L529-L541"
follow_ups:
  - title: "How many bytes do 000002's x86-64 END handlers leave512, leave128 and leavenarrow take once assembled, padding included?"
    question: "In code/small/asm/machine_x86_64.S at anthropics/crypto-notes a9d52cd5 (outside the PIN-R4-anthropic-000002 manifest), the END handlers leave128 (L28683-28849), leave512 (L31313-31498) and leavenarrow (L39139-39277) each have gap 16 and .p2align 4 before their label, and leave512 has seven nops before its ret, then .skip 24, 0xcc and int3. In the ELF build that includes all backends, assembled with GNU as (the build MACHINE.md L206 names for the theorems), how many bytes does each handler take, with the gap macro of code/small/asm/elf.inc L27-34 (outside the manifest), and how many of those bytes are skipped when the END operand n is 0?"
    why: "gen/README.md L40 gives 140 lines of ifma128 clearing, and bench/results/tuning/kernels.csv (outside the manifest) counts instructions of pieces of 16 or more instructions, lines counted as written, before macros and directives are assembled (bench/tuning/kernels.py L4-5, outside the manifest). Neither gives bytes."
    targets: ["SPC-anthropic-000002-implementations", "SPC-anthropic-000002-field-uarch"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Which of 000002's sixteen routines zero their own memory before use, as fastp521avx2_times and fastp521_times_adx do?"
    question: "In code/small/asm/machine_x86_64.S at anthropics/crypto-notes a9d52cd5 (outside the PIN-R4-anthropic-000002 manifest), fastp521avx2_times (header L43660) calls Lavx2chain521clear (L45377), a piece at L48899-48972 whose comment says its loads 'get a value, so that no register ever holds what the windows have left there' (L48900-48901), and fastp521_times_adx (header L98723) stores zeros from 13792(%rsp) to 24640(%rsp) in a loop at L98751-98759 because 'every fourth word of the columns is read but not written'. Which other routines among the sixteen of c/routines.h L10-32, on x86-64 and on AArch64 (code/parts/machine_aarch64.1 and .2, outside the manifest), store zeros into their own stack or memory before use, and how many instructions and bytes does each such piece take?"
    why: "bench/results/tuning/kernels.csv (outside the manifest) lists pieces of 16 or more instructions and loops (bench/tuning/kernels.py L4, outside the manifest); its line 452 gives Lavx2chain521clear 68 instructions, 66 of them stores, and it has no row named Lfastp521_times_adx_clear."
    targets: ["SPC-anthropic-000002-implementations", "SPC-anthropic-000002-field-uarch"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

code/small/gen/README.md, line 56 (crypto-notes commit a9d52cd52f439085d5bcb306a8c318cd258878e9, note 000002): routines.h "lists the sixteen routines and the amount of stack that each one takes. The interpreter probes and clears that much stack". code/small/MACHINE.md, line 129, on the two routines in floating point that the dedicated interpreter fastp_run_open384 runs on public numbers: "their stack is not cleared".

## The issue

This concerns the documentation of the note's C and Rust implementations, not SHRINCS itself. Line 56 holds for the fourteen routines for secrets but not for the two in floating point, which routines.h lines 28-32 count among the sixteen. Their program ends with END 0 (curve.c lines 536-540, curve.rs line 489), and machine.h lines 83-84 define END to clear only "unless n is 0". MACHINE.md line 215 and SOUNDNESS.md line 103 make no clearing statement for that call. The code agrees with MACHINE.md.

## Does it matter

A reader of the generator README, where the routines and their stack figures are introduced, would take the stack of all sixteen routines to be cleared after a call. The two routines take public numbers only, so nothing secret is left behind and no code is wrong. The effect is a wrong statement of the scope of clearing.

## What would fix it

Limit the sentence to the routines for secrets, for example: "For the fourteen routines on secrets the interpreter probes and clears that much stack; for the two in floating point it only probes it, since their numbers are public."

## Words I introduce

None.

## Detailed write-up

**Knock-down.** "The interpreter" in line 56 names no interpreter; MACHINE.md line 129 calls fastp_run_open384 a dedicated interpreter, and either reading leaves "that much stack" for each of "the sixteen routines". The probe also runs before the two (gen/routines.go L140-148, outside the manifest), and the generator's frame check covers them (gen/open384.go L375 with gen/times384x.go L160-161, outside the manifest); of the sentence, "clears" fails for these two. 13-constant-time.md L384 speaks of routine depth inside the section on calls on keys and nonces (L382), and README.md L177 only counts lines.

**The task's question, briefly.** The sixteen are fourteen routines for secrets (routines.h L11-15, L18-26; SOUNDNESS.md L99) and two in floating point (L31-32; SOUNDNESS.md L103). For each of the fourteen by itself, the theorem's claim at SOUNDNESS.md L99, under its premises, includes "nothing is cleared"; END clears (machine.h L83-84; 13-constant-time.md L382). No Markdown file read gives the clearing code's size in bytes; the cleared memory is given (16 KiB, MACHINE.md L188), and gen/README.md L40 gives 140 lines of ifma128 clearing. Counted by a throwaway script in source text outside the manifest, nothing assembled: leave512 150 instructions (26 under #ifndef FASTP_NO_IFMA, L31327-31355, and the 20-instruction tail L31473-31496 that leave128 and leavenarrow also jump to), leave128 141, leavenarrow 113 (only without FASTP_NO_IFMA, L39139-39277), AArch64 LEND 97 (388 bytes at 4 bytes each, an inference; no alignment or literal pool in L44830-44959). Loops, same files: x86-64 slots 4,032 bytes (L31403-31408), stack 63 × 256 bytes plus 256 (L31409-31440), and for n ≥ 2 a loop counted from byte n − 2 of CHOICE (L31362-31373, L31441-31468), likewise in leave128; AArch64 L44906-44911 and L44913-44919, with pages from CHOICE or 4 (L44837-44846). SOUNDNESS.md L100: on AArch64 the join to the depth rests on reading, on x86-64 the place itself. Registers: SOUNDNESS.md L94, MACHINE.md L213. Not examined: AWS-LC (rwnaf, felem_inv), BoringSSL (nonce k, k^-1*R, SHA-512 key), Go fips140/ecdsa (k, kInv, table, d), the Lean theorems, x86-64 bytes.

## Method

Static reading at the pinned commit of the files cited; record searches and MCP duplicate_check as in prior_art.

The declaring agent (claude-fable-5-2) read, in a local read-only clone of `anthropics/crypto-notes` at `a9d52cd5`, under `notes/000002-fast-p521-p384/`: `code/small/gen/README.md` L54-56 and every other line of that file that has the words clear or probe (L21, L40, L104, L113, none on the stack of a routine) with L60, L66, L70, L102 and L103; `code/small/MACHINE.md` L108, L129, L188, L206, L213 and L215; `SOUNDNESS.md` L94, L99, L100 and L103; `code/small/c/routines.h` L10-32 (five, nine and two rows); `code/small/c/machine.h` L82-84; `code/small/c/curve.c` L527-541 and L932-935; `code/small/rust/src/curve.rs` L480-490; `writeup/13-constant-time.md` L382 and L384; `README.md` L177. It recomputed the blob ids of the seven files the record pins or lists and found each in the PIN-R4-anthropic-000002 manifest on `upstream/main`; `gen/routines.go`, `gen/open384.go`, `gen/times384x.go`, the two assembly files, `asm/elf.inc`, `kernels.csv` and `kernels.py` are not in it, and the record marks them so. In those files it read as text the lines the record cites: the dispatch of the floating-point interpreter to the common exit, the exit's test of n before any clearing, the loops and their bounds, the probe before the two routines, the frame check and the comment that nothing clears their stack. Its own script over the source text of the two assembly files, with comments removed and labels, directives, preprocessor lines and macros not counted, gives 150, 141, 113 and 97 instruction lines for the four exit handlers, 26 under the IFMA switch, 20 in the shared tail and 68 for the piece the second follow-up names; nothing was assembled. The candidate was first raised by an independent check by a second subagent (claude-opus-5-5) of the earlier null-result draft, which graded it informational; the drafting subagent (claude-opus-5-5) then verified it line by line and tried to knock it down before drafting this finding. No code is said to be wrong, and the two routines take public numbers only. The cited records GRV-124219, GRV-136162, GRV-120334 and GRV-131202 were read against their link notes. A search of the records, findings and tasks merged up to `c4040ef7484`, with four phrasings, found no record or finding that reports this mismatch and no record for this task; both follow-ups were searched for in the records, the tasks and this account's pending follow-ups without a match. Nothing from the pins was built or run. No model safety stop occurred on this lease.
