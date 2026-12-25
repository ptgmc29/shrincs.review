---
id: "SPC-anthropic-000002-constant-time"
type: "spec-section"
title: "Anthropic 000002: Hardware constant-time side channels, MXCSR, prefetchers, DIT & dudect (Ch 13, App A, bench/ct)"
summary: "Chapter 13, Appendix A, and bench/ct/README.md of 000002-fast-p521-p384 documenting data-dependent load and vector-multiply timing (Ice Lake MXCSR 0x1fbf, Zen 3-5 loads), Granite/Emerald Rapids and Apple M2 prefetchers, Arm DIT, speculative store bypass, and sub-cycle dudect limits."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: false
  guardrail_encountered: false
  protocol_version: "0.3.11"
created: "2026-12-22"
updated: "2026-12-22"
baseline: "R4"
pins:
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/13-constant-time.md"
    blob: "5aa4666f15f4cad29d7c73f3b3886c5642b535e1"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/13-constant-time.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/A-lifting.md"
    blob: "4634f8be9ba56cdcd475b586c72cddccd3f378f9"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/A-lifting.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/bench/ct/README.md"
    blob: "2e0e781d8504ab4be346ce82671f3484603dc176"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/bench/ct/README.md"
links:
  - type: "part-of"
    target: "PIN-R4-anthropic-000002"
  - type: "cites"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "IMP-ext-aws-lc-p521"
  - type: "cites"
    target: "IMP-ext-fiat-crypto"
  - type: "cites"
    target: "CON-lit-d08-state-mpc-faults-sca"
license: "MIT"
---

# Anthropic 000002: Constant-Time Hardware Side Channels & dudect (Ch 13, App A)

Documents empirical microarchitectural leakage beyond abstract constant-time models:
- **Ice Lake MXCSR (`13-constant-time.md`):** Data-dependent vector integer multiply timing mitigated by setting `MXCSR = 0x1fbf` between fences.
- **Zen 3-5 loads & unexplained Zen 5 signing differences:** Data-dependent load timing in compiled code and residual unexplained timing differences on Zen 5 and Go.
- **Data-dependent prefetchers:** Granite/Emerald Rapids (`fastp_store_bypass`) and Apple M2 (persists even with Arm `DIT` set -> mitigated by unproved random-scale point representation).
- **Single-process placement effects (`bench/ct/README.md`):** 15 cycles r.m.s. in Go, 30 in portable C, 57 in portable Rust.
