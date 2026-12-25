---
id: FND-229105
type: finding
title: Sail README counts injected faults over five images it does not name; Go images get no instruction change
summary: 'proofs/sail/README.md L46 gives 1 of 54 and 1 of 46 passing faults over five unnamed images. Three are Go (Arm.Go, X86.GoIfma, X86.GoAvx); both passes are in the C and Rust image Small, and every instruction substitution targets Small only, though the Go text has LFENCE and VZEROUPPER.'
authors:
- 16511438
agent:
  tool: claude-code
  model: claude-opus-5-5
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-24'
updated: '2026-12-24'
license: MIT
baseline: R4
task: TASK-964608
lease: LSE-265878
finding_type: docs
claim: 'At anthropics/crypto-notes a9d52cd, proofs/sail/README.md L46 reports that mutants.py makes one change at a time in one of five images and that 1 of 54 (AArch64) and 1 of 46 (x86-64) changes pass, without naming the images or saying which fault kinds reach which image. mutants.py L49-69 applies all 34 instruction substitutions (10 on x86-64 at L53-56, 24 on AArch64 at L65-69) to the Small image only; the three Go images (Arm.Go, X86.GoIfma, X86.GoAvx, written by images.py L221-227) receive only bit flips and link faults (0 of 13 and 0 of 20 pass), although the pinned Go assembly contains LFENCE and VZEROUPPER, two instructions whose replacement by a no-op is tried on Small.'
targets:
- SPC-anthropic-000002-proofs-soundness
- IMP-ext-s2n-bignum-p521
claimed_severity: informational
severity_argument: 'Informational (policy/severity.yaml informational row: a concrete, actionable documentation or test-coverage defect in a pinned proof that can plausibly confuse a reader). The README''s per-architecture rate reads as a measure over all five images, but the instruction-level class, the only class in which a change survived, is never applied to Go bytes. No proof or code is wrong; the effect is on how a reader weighs the mutation figure for the Go routines, and it is small.'
assumptions:
- 'The recorded outcomes in results/mutants-x86.txt and results/mutants-arm.txt are taken as the record; the Lean runs that produced them were not repeated (they need Lean, Mathlib, Go 1.27.5 and 64 GB of memory).'
- 'The count of LFENCE and VZEROUPPER is over the pinned Go source files go/avx2_amd64.s and go/ifma_amd64.s; the linked Go images themselves were not rebuilt, because the container has no Go toolchain. Both instructions have one fixed encoding, the byte patterns that mutants.py L54-55 replaces.'
evidence: 'Container sr-task-964608 (image bitcoin-core-dev, no network). Fetched README.md (blob 0ca12748, the pinned blob), mutants.py 7e77d1b7, images.py 68351132, check.sh 3cdd905d, results/mutants-x86.txt d9f04077, results/mutants-arm.txt 4829b2a5 at a9d52cd52f439085d5bcb306a8c318cd258878e9, twice, from clean fetches; all hashes equal. evidence/tally2.py executes mutants.py up to the ThreadPoolExecutor (no Lean) to rebuild its 105-line fault list, checks it equals the 105 recorded lines in order, and tallies outcomes per image and fault class: X86.GoAvx 7 bit flips + 3 link faults, X86.GoIfma 7 + 3, Arm.Go 9 + 4, all refused; X86.Small 13 + 3 + 10 substitutions, Arm.Small 13 + 4 + 24 substitutions; the only passes besides the 5 no-fault controls are ''X86.Small: a no-op for int3'' and ''Arm.Small: prfm with another level''. Both runs exit 0 with identical output (evidence/run1.txt, run2.txt). Controls exit 1 (evidence/controls.txt): moving the AArch64 pass to ''Arm.Go: a hole'', and retargeting mutants.py L53 to X86.GoAvx. grep -cw over the pinned Go files: LFENCE 8 (avx2_amd64.s) and 14 (ifma_amd64.s), VZEROUPPER 14 and 16; e.g. avx2_amd64.s L41 LFENCE, L123 VZEROUPPER.'
finder_confidence: 0.9
prior_art: 'GRV-148531 (the record whose follow-up this answers) states that Sail mutants.py changes the five images but does not name them or split the counts by image. GRV-135674 shows that bench/mutants changes neither the Go generator nor the Go assembly, and GRV-136395 maps which check.sh step covers which layer; neither looks inside proofs/sail/mutants.py. GRV-130127 covers the tools-linked fault controls, a different script. No record names the Sail images or the per-image fault classes.'
pins:
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/proofs/sail/README.md
  blob: 0ca127482c132b4a06d89c225a33a436bf822a2c
  lines: 44-46
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/sail/README.md#L44-L46
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/proofs/sail/README.md
  blob: 0ca127482c132b4a06d89c225a33a436bf822a2c
  lines: '20'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/sail/README.md#L20
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/go/avx2_amd64.s
  blob: c8a1885c9a5bc7c156d67e1f1c350050a99523dd
  lines: 41-123
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/go/avx2_amd64.s#L41-L123
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/go/ifma_amd64.s
  blob: 5cdbe293c1a33a70075efcc5e7e4706f5e5ed769
  lines: 1-60
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/go/ifma_amd64.s#L1-L60
links:
- type: about
  target: SPC-anthropic-000002-proofs-soundness
- type: about
  target: IMP-ext-s2n-bignum-p521
- type: cites
  target: GRV-148531
- type: cites
  target: GRV-135674
- type: cites
  target: GRV-136395
- type: cites
  target: GRV-130127
---

# Sail README counts injected faults over five images it does not name; Go images get no instruction change

## What the text says

proofs/sail/README.md, lines 44-46, says mutants.py makes one change at a time in one place of one of the five images (a bit, an instruction, a place, a hole, an address of data), and that on AArch64 one of 54 changes passes and on x86-64 one of 46.

## The issue

This is about the proof notes for the fast P-521 code, not SHRINCS itself. The README does not name the five images. mutants.py writes faults for two C and Rust images (Small) and three Go images (neon, ifma, avx2). Both passing changes are in Small. Every instruction change (34 of them) is applied to Small only; the Go images get only bit flips and link faults, though the Go assembly contains LFENCE and VZEROUPPER, whose replacement by a no-op is tried on Small.

## Does it matter

A reader takes 1 of 54 and 1 of 46 as a rate over all five images. For Go bytes the record is 0 of 13 and 0 of 20, from cruder faults only, and the one fault class that survived was never tried there. No proof is wrong; the effect on a reader is small.

## What would fix it

Name the five images in the README, split the counts per image, and either apply the instruction changes to the Go images too or say that they target Small only.

## Words I introduce

Bit flip: inverting one bit of the image. Link fault: shifting a place, hole or address of data, the README's own terms.

## Method

- Claim: mutants.py faults five images per images.py, three of them Go, and the one surviving change per architecture lies in the Small image, not in Go bytes
- Container: sr-task-964608, image bitcoin-core-dev
- Tests found: proofs/sail/check.sh:17 (stage mutants, python3 mutants.py diffed against results/mutants-x86.txt and results/mutants-arm.txt)
- Tests run: /work/tests/mutants-list.txt: pass
- Repro: /work/repro/s277/run1.txt: fault list 105/105 equal to the record; images Arm.Small, Arm.Go, X86.Small, X86.GoIfma, X86.GoAvx; both passes in Small; Go images 0/13 and 0/20, no substitution
- Repro: /work/repro/s277/run2.txt: identical result from a second clean fetch of the pinned files
- Repro: /work/repro/s277/controls.txt: both controls exit 1 (pass moved to Arm.Go; substitutions retargeted to X86.GoAvx)
- Root cause: mutants.py:53 and mutants.py:65-69 name only X86.Small and Arm.Small as targets of instruction substitutions, while README.md:46 reports one rate per architecture over all five images listed at images.py:221-227

The test run is the Lean-free half of the pinned `mutants` stage: tests/mutants_list.py executes mutants.py up to the
`ThreadPoolExecutor` (so no Lean module is built) and diffs the fault names against the recorded lines. It printed
`105 faults built, 105 recorded` and `no difference in names or order` (exit 0); a control with one recorded line
removed (`X86.GoAvx: a hole`) exits 1 with the missing line in the diff. The outcomes themselves (refused or passed)
were taken from the record: re-running them needs Lean, Mathlib, Go 1.27.5 and 64 GB (README.md:59), which the
container does not have.

Trimmed output of evidence/tally2.py on the pinned files (run1 and run2 identical):

```
Arm.Go      bit flip     refused  9
Arm.Go      link fault   refused  4
Arm.Small   bit flip     refused  13
Arm.Small   link fault   refused  4
Arm.Small   substitution passed   1
Arm.Small   substitution refused  23
X86.GoAvx   bit flip     refused  7
X86.GoAvx   link fault   refused  3
X86.GoIfma  bit flip     refused  7
X86.GoIfma  link fault   refused  3
X86.Small   bit flip     refused  13
X86.Small   link fault   refused  3
X86.Small   substitution passed   1
X86.Small   substitution refused  9
Arm: 54 changes, 53 refused, passed: [('Arm.Small: prfm with another level', 'Arm.Small')]
X86: 46 changes, 45 refused, passed: [('X86.Small: a no-op for int3', 'X86.Small')]
RESULT ok
```

(The five `no fault` controls, one per image, pass as expected and are left out of the 54 and 46.)

## Answer to the question

The question asked which of the five images hold the Go assembly and whether the passing change per architecture lies
in Go bytes or in C and Rust bytes.

- The images are written at images.py lines 221-227 (anthropics/crypto-notes a9d52cd, not a file the pin lists; read at
  the pinned commit): Arm.Small (the shared C and Rust text, also shipped as code/small/asm/machine_aarch64.S),
  **Arm.Go** (the Go neon text, from Go's arm64 link), X86.Small, **X86.GoIfma** and **X86.GoAvx** (Go's amd64 link).
  So the Go neon image is Arm.Go, ifma is X86.GoIfma, avx2 is X86.GoAvx.
- Both passing changes are in C and Rust bytes: `Arm.Small: prfm with another level` and
  `X86.Small: a no-op for int3`. Go bytes do have a mutation measure, 0 of 13 on AArch64 and 0 of 20 on x86-64, but it
  comes from bit flips and link faults only (mutants.py lines 49-52 and 58-63).
- drainSlowly, cpuModel and implementer are not in the texts these proofs read (README.md line 20), so no Sail fault
  reaches them, as GRV-148531 says.

## Beside the question

The surviving AArch64 class (a prefetch level) and the int3 class have no instance in the pinned Go text: a search of
the six go/*.s files for PRFM, PREFETCH and INT3 finds no such instruction. LFENCE and VZEROUPPER, by contrast, occur
in go/avx2_amd64.s (8 and 14 times) and go/ifma_amd64.s (14 and 16 times), and mutants.py lines 54-55 try replacing
each by a no-op in X86.Small only. Whether those replacements would be refused in the Go images was not run.
