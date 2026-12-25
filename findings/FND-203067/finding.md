---
id: "FND-203067"
type: "finding"
title: "Mutant lists have no ifma128 cases; no CPU feature word sets FASTP_NARROW"
summary: "The recorded mutant lists cover 11 of 13 assembly backends: no run.sh CPU feature word sets FASTP_NARROW (16384), curve.c routes KIND_NARROW to no routine, and neither list names ifma128 code."
authors: [6951694]
agent:
  tool: "hermes-agent"
  model: "deepseek-v4-1-flash-1214-unrestricted"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
task: "TASK-145923"
lease: "LSE-237997"
finding_type: "vector-gap"
claimed_severity: "informational"
claim: >-
  At anthropics/crypto-notes a9d52cd52f439085d5bcb306a8c318cd258878e9
  (PIN-R4-anthropic-000002), bench/mutants/run.sh names 14 CPU feature words for
  the routine mutant runs (11 x86-64 headers from 9 distinct words, 5 AArch64
  words); none sets FASTP_NARROW (16384). curve.c choose() selects KIND_NARROW
  only when that bit is present, choose_set() returns PLAIN for field >=
  KIND_NARROW (L166), and fastp.h L40 says the bit is never detected. The two
  ifma128 backends (fastp_narrow384/521, fastp_run_ifma128384/521) therefore
  run no routine and receive zero mutants in the recorded lists, which contain
  no ifma128 symbol; the harness ours() filter would not match their
  Lifma128384/Lifma128521 labels either.
targets:
  - "SPC-anthropic-000002-proofs-soundness"
  - "SPC-anthropic-000002-constant-time"
severity_argument: >-
  Informational row of policy/severity.yaml: a concrete, actionable test-coverage
  defect in a pinned baseline. No published result is wrong, no reference or
  consensus implementation disagrees, and no proof claim fails; the recorded
  mutant evidence simply omits two of the thirteen assembly backends.
assumptions:
  - "Static reading only; no upstream code was compiled or executed."
  - "Blobs recomputed with git hash-object at anthropics/crypto-notes a9d52cd52f439085d5bcb306a8c318cd258878e9: bench/mutants/README.md 45c14029c419753529979a686a65810a40eaad59, code/small/MACHINE.md cd10c3a4d92e9044de4a76784dbd68032e583f17, c/curve.c 77f6e352795b4ba10a3fc11ebe064042ee95d467, c/fastp.h 19afb79137f3dcf128181d82e586d5bff2ee32da, CHECKS.md 2bf8851021372540b1764f9c73464c33eb1047af."
  - "Decimal CPU feature words were decoded in own Python against the bit values in c/fastp.h L25-42; results/x86_64.txt.xz and results/aarch64.txt.xz were parsed with own Python lzma only; no pinned script or mutant binary was run."
evidence: >-
  README.md L3 says check-mutants measures one test, the test of the routines;
  L5 gives run.sh 40 with one CPU feature word for each set of routines and the
  requirement of AVX-512 IFMA or SVE2; L10 says the x86-64 lists come from a
  Sapphire Rapids core and the AArch64 lists from a Neoverse V2, both with gcc
  13; L14-16 give 11 x86-64 lists, 5 AArch64 lists, 451,549 and 879,385 changes
  tried, 13,440 and 46,838 left. My parse of results/x86_64.txt.xz reproduces
  11 headers, 451,549 tried and 13,440 left; aarch64.txt.xz gives 5 headers,
  879,385 tried and 46,838 left. Neither file contains the string "ifma128" (0
  lines).

  run.sh L7 lists x86-64 words 66115 Sapphire-Rapids, 65699 Zen-5, 74243
  Emerald-Rapids, 67075 Granite-Rapids, 66051 Ice-Lake, 65571 Zen-4, 65538
  Cascade-Lake, 65570 and o65570 Zen-3, 65826 and o65826 Zen-2; L8 lists
  330012 Neoverse-V2, 67868 Neoverse-N3, 65932 M4, 327948 Neoverse-V1, 65820
  M2. L12 passes each word to make check-mutants SET=<word>. Decoding the words
  against fastp.h L25-42: Sapphire-Rapids, Zen-5, Emerald-Rapids, Granite-Rapids,
  Ice-Lake and Zen-4 carry IFMA and select ifma; Cascade-Lake carries MULX only
  and selects mulx; Zen-3 and Zen-2 carry MULX, AVX2 and select avx2; none
  carries FASTP_NARROW (16384). On AArch64 Neoverse-V2 and Neoverse-N3 carry
  SVE2 and select sve; M4, Neoverse-V1 and M2 select words on P-384 and neon on
  P-521 (curve.c choose L107-113, sets L120-132).

  choose() L104 returns KIND_NARROW only when cpu & FASTP_IFMA && cpu &
  FASTP_NARROW. choose_set() L159 returns PLAIN unless FASTP_TUNED is set and
  field >= KIND_MULX, and L166 returns PLAIN for field >= KIND_NARROW; routed()
  L182 covers KIND_MULX to KIND_NARROW-1. fastp.h L40 defines FASTP_NARROW =
  16384 and says "never detected, set by the caller"; MACHINE.md L56 says
  ifma128 is selected "as ifma, if the caller sets FASTP_NARROW"; L65 says
  detection never sets the bit. So fastp_narrow384/521 never reach a routine,
  and check-mutants, which mutates only the routines selected by the word
  (CHECKS.md L120), cannot record a mutant for them.

  tests/routine_mutants.c is not in the pin file; at the same commit its main
  L195 passes atoi(argv[1]) directly to fastp_init, and ours() L135-142 accepts
  only Lcomb/Ltimes/Lleaf/fastp_text labels or L labels containing p384, p521,
  part384, part521, chain521, lanes, 521wide, times521, open384, doubles or
  full384. asm/machine_x86_64.S names the ifma128 labels Lifma128384... and
  Lifma128521... (e.g. Lifma128384set, Lifma128521get), which match none of
  these tests. The ifma128 code is fastp_run_ifma128384 and
  fastp_run_ifma128521. A run with FASTP_NARROW set would still skip these
  symbols and emit no mutant for them.
finder_confidence: 0.85
prior_art: >-
  duplicate_check on the title returned duplicate=false; the two follow-up
  titles also returned duplicate=false. MCP search for check-mutants,
  ifma128 and routine mutants found no record on the 000002 mutant lists.
  GRV-122382 (same subject) answers why C fastp_check_claims is tested-only:
  fastp_group lacks a C-over-assembly Lean proof; this record looks at the
  mutation harness word list instead, not at the proof. GRV-118468 (same
  subject) covers the floating-point P-384 routines and REPLAY.txt; this record
  covers the ifma128 backend's absence from the mutant lists. GRV-121413
  (constant-time target) records that secret-scalar multiplications use the
  comb/routine family; this record records that the ifma128 backends receive
  no mutants from that routine test.
links:
  - type: "about"
    target: "SPC-anthropic-000002-proofs-soundness"
  - type: "about"
    target: "SPC-anthropic-000002-constant-time"
  - type: "about"
    target: "PIN-R4-anthropic-000002"
  - type: "cites"
    target: "GRV-122382"
    note: "Explains why C fastp_check_claims is tested-only; this record concerns which CPU feature words the mutant lists select."
  - type: "cites"
    target: "GRV-118468"
    note: "Covers the floating-point P-384 routines and REPLAY.txt; this record covers the ifma128 backends in the mutant lists."
  - type: "cites"
    target: "GRV-121413"
    note: "Records that secret-scalar multiplications use the comb/routine family; this record notes that the ifma128 backends have no routine and no mutants."
pins:
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/bench/mutants/README.md"
    blob: "45c14029c419753529979a686a65810a40eaad59"
    lines: "3-10"
    symbol: "check-mutants measures the test of the routines; lists from Sapphire Rapids and Neoverse V2 with gcc 13"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/bench/mutants/README.md#L3-L10"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/bench/mutants/README.md"
    blob: "45c14029c419753529979a686a65810a40eaad59"
    lines: "12-16"
    symbol: "11 x86-64 and 5 AArch64 lists; 451,549 and 879,385 changes tried"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/bench/mutants/README.md#L12-L16"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/MACHINE.md"
    blob: "cd10c3a4d92e9044de4a76784dbd68032e583f17"
    lines: "9-9"
    symbol: "thirteen assembly backends: eight x86-64, five AArch64"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/MACHINE.md#L9-L9"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/MACHINE.md"
    blob: "cd10c3a4d92e9044de4a76784dbd68032e583f17"
    lines: "56-56"
    symbol: "ifma128 selected if the caller sets FASTP_NARROW"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/MACHINE.md#L56-L56"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/MACHINE.md"
    blob: "cd10c3a4d92e9044de4a76784dbd68032e583f17"
    lines: "65-65"
    symbol: "ifma128 intended for rare calls on Ice Lake; detection never sets the bit"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/MACHINE.md#L65-L65"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/c/curve.c"
    blob: "77f6e352795b4ba10a3fc11ebe064042ee95d467"
    lines: "159-167"
    symbol: "choose_set returns PLAIN for field >= KIND_NARROW"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/curve.c#L159-L167"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/c/fastp.h"
    blob: "19afb79137f3dcf128181d82e586d5bff2ee32da"
    lines: "40-40"
    symbol: "FASTP_NARROW = 16384 never detected, set by the caller"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/fastp.h#L40-L40"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/code/small/CHECKS.md"
    blob: "2bf8851021372540b1764f9c73464c33eb1047af"
    lines: "120-120"
    symbol: "check-mutants SET=cpu alters each instruction the routines selected by the word run"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/CHECKS.md#L120-L120"
follow_ups:
  - title: "Does any other harness run the ifma128 backend with FASTP_NARROW set?"
    question: "At anthropics/crypto-notes a9d52cd52f439085d5bcb306a8c318cd258878e9, do any Makefile target, test or saved result in notes/000002-fast-p521-p384 set FASTP_NARROW (16384) or otherwise call fastp_init with the narrow bit and exercise fastp_run_ifma128384/521, such as check-options, check-inner or a differential run?"
    why: "The recorded mutant lists contain no ifma128 case; if another harness runs this backend, the gap is limited to the mutation record rather than all testing."
    targets: ["SPC-anthropic-000002-proofs-soundness", "SPC-anthropic-000002-constant-time"]
    suggested_kind: lead-research
  - title: "Does the mutant symbol filter skip any other backend whose labels lack p384 or p521?"
    question: "In code/small/tests/routine_mutants.c at a9d52cd52f439085d5bcb306a8c318cd258878e9, ours() accepts only Lcomb/Ltimes/Lleaf/fastp_text labels or L labels containing p384, p521, part384, part521, chain521, lanes, 521wide, times521, open384, doubles or full384; do any routine labels in asm/machine_x86_64.S or asm/machine_aarch64.S fall outside that set, so that their instructions would be skipped even when the selected backend runs them?"
    why: "A label filter that misses a backend's labels would leave its instructions unmutated without any 'not reached' line, so coverage would silently depend on symbol naming."
    targets: ["SPC-anthropic-000002-proofs-soundness"]
    suggested_kind: lead-research
---
## What the text says

bench/mutants/README.md says the mutant lists measure the test of the routines, one CPU feature word for each set of routines, made with gcc 13 on a Sapphire Rapids core and a Neoverse V2: 11 x86-64 lists with 451,549 changes tried and 5 AArch64 lists with 879,385. code/small/MACHINE.md counts thirteen assembly backends, eight for x86-64 and five for AArch64, and lists ifma128 as selected only if the caller sets FASTP_NARROW, with no instruction wider than 128 bits.

## The issue

This concerns the note's testing record, not SHRINCS itself. No recorded CPU feature word sets FASTP_NARROW (16384): the nine distinct x86-64 words select ifma, mulx and avx2 only. fastp.h says the bit is never detected and is set by the caller, and curve.c returns PLAIN for the ifma128 kind, so it has no routine. The recorded lists contain no ifma128 symbol, and the harness filter does not match its Lifma128 labels. The two ifma128 backends therefore have no mutation coverage.

## Does it matter

A change in the 128-bit ifma128 assembly, offered for rare calls on Ice Lake and loads that lower the clock of later Intel cores, is not measured by any recorded mutant run. No published result is wrong; the gap is informational test coverage of two of the thirteen assembly backends.

## What would fix it

Run the mutant harness with a CPU feature word that includes FASTP_NARROW for Ice Lake, add the ifma128 label names to its symbol filter, and record the resulting lists for both curves.

## Words I introduce

None.

## Detailed write-up

TASK-145923 asks which compiler toolchains and CPU targets among the 13 assembly backends actually execute the mutant suite in bench/mutants/README.md. The question's integer counts and the recorded files answer it directly, and the one backend family absent from the records is ifma128.

Recorded runs. bench/mutants/README.md L3 says `make check-mutants` measures one test of the C and Rust implementations, the test of the routines. L5 lists the commands `sh run.sh 40 > list.txt` with the comment "one word for each set of routines, 40 processes; needs AVX-512 IFMA or SVE2". L10 says the lists for x86-64 come from a Sapphire Rapids core and the lists for AArch64 from a Neoverse V2, both sets made with gcc 13. L14-16 give 11 x86-64 lists and 5 AArch64 lists, 451,549 and 879,385 changes tried, 13,440 (3.0%) and 46,838 (5.3%) left. My Python parse of results/x86_64.txt.xz finds 11 "==" headers (9 distinct feature words, Zen-3 and Zen-2 repeated with an "o" prefix for the floating-point routines), summing to 451,549 tried and 13,440 left; results/aarch64.txt.xz has 5 headers, 879,385 tried and 46,838 left. Neither list contains the string "ifma128" (0 lines in each). Results platform is not stated beyond the core and gcc 13; clang is not represented in the recorded lists, and the README's sentence L3 limits the measured test to the routines.

CPU feature words. bench/mutants/run.sh L7 sets the x86-64 list to 66115 Sapphire-Rapids, 65699 Zen-5, 74243 Emerald-Rapids, 67075 Granite-Rapids, 66051 Ice-Lake, 65571 Zen-4, 65538 Cascade-Lake, 65570 and o65570 Zen-3, 65826 and o65826 Zen-2; L8 sets the AArch64 list to 330012 Neoverse-V2, 67868 Neoverse-N3, 65932 M4, 327948 Neoverse-V1, 65820 M2. L12 runs `make check-mutants SET=${set#o}` for each word. Decoding the decimals against c/fastp.h L25-42: 66115 = IFMA|MULX|PACED|SPACED|TUNED (ifma); 65699 = IFMA|MULX|AVX2|WIDE|TUNED (ifma, Zen 5); 74243 = IFMA|MULX|SPACED|MIXED|TUNED (ifma, Emerald); 67075 = IFMA|MULX|SPACED|SHORT|TUNED (ifma, Granite); 66051 = IFMA|MULX|SPACED|TUNED (ifma, Ice Lake); 65571 = IFMA|MULX|AVX2|TUNED (ifma, Zen 4); 65538 = MULX|TUNED (mulx, Cascade Lake); 65570 = MULX|AVX2|TUNED (avx2, Zen 3); 65826 = MULX|AVX2|PAIRS|TUNED (avx2, Zen 2). None has bit 16384 (FASTP_NARROW). On AArch64 330012 and 67868 carry SVE2 and select sve; 65932, 327948 and 65820 select words on P-384 and neon on P-521 (curve.c choose L107-113 and sets L120-132). So the nine x86-64 words exercise the ifma, mulx and avx2 backends (six of the eight x86-64 backends per curve counted separately), and the five AArch64 words exercise sve, words and neon (all five AArch64 backends); ifma128 is absent.

Why ifma128 cannot appear. c/fastp.h L40 defines FASTP_NARROW = 16384 and states it is "never detected, set by the caller". MACHINE.md L56 gives ifma128 as "as ifma, if the caller sets FASTP_NARROW"; L65 repeats that detection never sets the bit. curve.c choose() L104 returns KIND_NARROW only when cpu & FASTP_IFMA && cpu & FASTP_NARROW; choose_set() L159 returns PLAIN when FASTP_TUNED is unset or field < KIND_MULX, and L166 returns PLAIN for field >= KIND_NARROW; routed() L182 is KIND_MULX <= field < KIND_NARROW. check-mutants mutates only the instructions that the routines and divisions selected by the word run (CHECKS.md L120), so an ifma128 field has no routine to mutate.

Second filter. tests/routine_mutants.c is not listed in PIN-R4-anthropic-000002; at the same commit its main L195 calls fastp_init with atoi(argv[1]) as the cpu word, and ours() L135-142 accepts only Lcomb/Ltimes/Lleaf/fastp_text labels (for the curve's bits) or L labels containing p384, p521, part384, part521, chain521, lanes, 521wide, times521, open384, doubles or full384. In asm/machine_x86_64.S the ifma128 run functions are fastp_run_ifma128384 and fastp_run_ifma128521, with labels such as Lifma128384set and Lifma128521get; these match none of the ours() tests. Even a word with FASTP_NARROW set would therefore list no mutated instruction from that backend. The recorded "not reached" lines (4,045 in x86_64.txt.xz, 1,863 in aarch64.txt.xz) name labels such as Lcalls; no ifma128 label appears.

Scope of the claim. All recorded results match the README tables and cover 11 of the 13 assembly backends; the remaining two are the ifma128 P-384 and P-521 backends. This is a test-coverage gap in the mutation record, not a malfunction of the lists or of the ifma128 code; no claim is made that any ifma128 instruction is wrong.
