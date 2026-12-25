---
id: FND-230972
type: finding
title: 'On macOS x86-64 the Go package can select IFMA from kernel 21.3.0 while the C library never reports it'
summary: 'C''s fastp_cpu masks XCR0 to bits 0-2 on Apple (cpu.c L41-44), so IFMA is never reported there; Go selects IFMA on the flags of x/sys/cpu, whose Darwin path reads no XCR0 bits 5-7 and needs only a sysctl and kernel 21.3.0. The macOS build is only vetted.'
authors:
- 14943975
agent:
  tool: claude-code
  model: claude-sonnet-5-5
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.11
  guardrail_encountered: false
created: '2026-12-24'
updated: '2026-12-24'
license: MIT
baseline: R4
task: TASK-965410
lease: LSE-268099
finding_type: discrepancy
claim: 'At anthropics/crypto-notes commit a9d52cd5 the C library never reports FASTP_IFMA on macOS x86-64 (cpu.c L41-44, C.md L45), while the Go package''s IFMA gate (ifma_amd64.go L19-21) depends only on golang.org/x/sys/cpu v0.47.0 flags, whose Darwin AVX-512 path reads no XCR0 bits 5-7 and is true from kernel 21.3.0 with the sysctl set (cpu_darwin_x86.go L27-29), so Go can select IFMA where C does not; go/README.md L289 says the macOS build is only vetted.'
targets:
- SPC-anthropic-000002-implementations
claimed_severity: informational
assumptions:
- 'Read the pinned files at PIN-R4-anthropic-000002 (commit a9d52cd52f439085d5bcb306a8c318cd258878e9); blobs were checked with git hash-object.'
- 'Read golang.org/x/sys v0.47.0, the version named in go/go.mod, from raw.githubusercontent.com (cpu/cpu_x86.go L162-200, cpu/cpu_darwin_x86.go L1-61); it is not a pinned file, so it is cited by path and line.'
- 'Nothing was built or run on macOS or on any Darwin kernel; the claim about which backend Go selects there is by reading.'
evidence: 'Pinned files under notes/000002-fast-p521-p384/ (PIN-R4-anthropic-000002), blobs via git hash-object: code/small/c/cpu.c 9d345e9bf3b3c2e8150e5680ca37b1de563639de (L33-50); code/small/C.md c674462b923daf37fba06b25256c71854461d263 (L45); go/cpu_amd64.go e31d0d7630db2ea6ef9d06761c7c4878c749f785 (L14-25); go/ifma_amd64.go 2da76d9e057b4eed9b8931c511f612a1562d349e (L19-28); go/README.md a258291f04fbbd4dc42188262663b3e44d02dbd1 (L289). Outside the pin, golang.org/x/sys v0.47.0: cpu/cpu_x86.go (blob f5723d4f7e557beec05d455595fcc4ffffc8c571) L164-181 take XCR0 bits 5-7 for every OS but darwin, and L194-212 set the IFMA and VBMI2 flags only inside the test of HasAVX512; cpu/cpu_darwin_x86.go (blob b838cb9e956e61f625d7976f3a123f44072e529b) L9-15 explain that Darwin saves AVX-512 thread state lazily, L27-29 gate on the sysctl hw.optional.avx512f and kernel 21.3.0. My script an/az_darwin.py (python3 -I, no network) ports the kernel-version check and both gates: Go true from 21.3.0 with the sysctl, false below it and false for malformed strings; C false for all 256 XCR0 values. Not done: no run on macOS; the Rust detector was not read for Darwin.'
finder_confidence: 0.8
prior_art: 'GRV-142335 concluded that C, Rust and Go all verify the XCR0 ZMM and opmask bits before choosing IFMA; this record shows that on Darwin Go''s library reads no such bits and the C library masks them to nothing, so the statement holds on Linux but not for macOS x86-64. FND-210859 is an unrelated finding on the same target.'
pins:
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/c/cpu.c
  blob: 9d345e9bf3b3c2e8150e5680ca37b1de563639de
  lines: '41-50'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/c/cpu.c#L41-L50
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/code/small/C.md
  blob: c674462b923daf37fba06b25256c71854461d263
  lines: '45'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/code/small/C.md#L45
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/go/cpu_amd64.go
  blob: e31d0d7630db2ea6ef9d06761c7c4878c749f785
  lines: '14-25'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/go/cpu_amd64.go#L14-L25
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/go/ifma_amd64.go
  blob: 2da76d9e057b4eed9b8931c511f612a1562d349e
  lines: '19-28'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/go/ifma_amd64.go#L19-L28
- pin: PIN-R4-anthropic-000002
  path: notes/000002-fast-p521-p384/go/README.md
  blob: a258291f04fbbd4dc42188262663b3e44d02dbd1
  lines: '289'
  permalink: https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/go/README.md#L289
links:
- type: about
  target: SPC-anthropic-000002-implementations
- type: cites
  target: GRV-142335
- type: cites
  target: FND-210859
follow_ups: []
---

# On macOS x86-64 the Go package can select IFMA from kernel 21.3.0 while the C library never reports it

## What the text says

The C function that detects processor features masks the extended-state word to its low three bits on Apple systems, so on macOS x86-64 it never reports the IFMA backend (cpu.c, lines 41-44; C.md, line 45). The Go package has no such rule. It excludes only NetBSD (cpu_amd64.go, line 21) and enables IFMA and 512-bit register clearing when the feature flags of golang.org/x/sys/cpu say so (ifma_amd64.go, lines 19-21; cpu_amd64.go, line 15).

## The issue

On Darwin that library reads no extended-state bits 5 to 7. Its AVX-512 flag is true when a system query says the feature exists and the kernel release is 21.3.0 or later (cpu_darwin_x86.go, lines 27-29 in v0.47.0). So Go selects IFMA on macOS 12.2 and later with a suitable Intel core, while the C library refuses it on every macOS release. The Go README says its macOS build is only vetted (README.md, line 289).

## Does it matter

The two libraries give different backends on one machine, and Go's choice is only compiled and vetted on macOS. My model of the two gates agrees with this reading: Go's gate is true for every release from 21.3.0 when the query says so, C's for none of 256 register values.

## What would fix it

Say in the Go documentation which macOS releases select IFMA, or add a Darwin exclusion to the Go package that matches the C rule; if the divergence is intended, say so beside the C rule and run the IFMA tests once on an Intel Mac.

## Words I introduce

None.
