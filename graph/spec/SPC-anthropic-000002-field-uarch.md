---
id: "SPC-anthropic-000002-field-uarch"
type: "spec-section"
title: "Anthropic 000002: Scalar/vector field arithmetic, mixed-radix P-521, machine frequency pacing & benchmarks (Ch 09-12, App C & E)"
summary: "Chapters 09-12, Appendices C and E, and bench/RESULTS.md of 000002-fast-p521-p384 covering mixed-radix permuted fixed-radix mod 2^521-1, AVX-512 IFMA / AVX2 / NEON field backends, frequency-transition fence pacing, and 12-core benchmarks vs AWS-LC and Verified Garbage."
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
    path: "notes/000002-fast-p521-p384/writeup/09-field-scalar.md"
    blob: "65d331751468e852c4677dbc8b8550896210ea1e"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/09-field-scalar.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/10-field-vector.md"
    blob: "1d0017ba7f4007f45546d8766cc0243a1f4b98d0"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/10-field-vector.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/11-machine.md"
    blob: "775057e39b4b7ed58462026865545ccf9c1df476"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/11-machine.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/12-search-measure.md"
    blob: "5c10066fda3cbce92db3962daab1ec5001f73993"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/12-search-measure.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/C-dead-ends.md"
    blob: "bc24e899d2b693b62c2ef63ba5e489b9c5713ed7"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/C-dead-ends.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/E-results.md"
    blob: "f298deb3a3a1d1858fd9766753645008b4f5b66f"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/E-results.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/bench/RESULTS.md"
    blob: "1af31a811f10bd789c01642a0cba0b7695eab76c"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/bench/RESULTS.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/bench/results/SUMMARY.md"
    blob: "0b27a0c56d3fcf6a683813add456f77ebf334234"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/bench/results/SUMMARY.md"
links:
  - type: "part-of"
    target: "PIN-R4-anthropic-000002"
  - type: "cites"
    target: "SPC-anthropic-000011-proposal"
  - type: "cites"
    target: "IMP-ext-aws-lc-p521"
  - type: "cites"
    target: "IMP-ext-fiat-crypto"
  - type: "cites"
    target: "IMP-ext-s2n-bignum-p521"
  - type: "cites"
    target: "SPC-net-node-p2mr-limits"
license: "MIT"
---

# Anthropic 000002: Field Arithmetic, Microarchitecture & Benchmarks (Ch 09-12, App C & E)

Covers P-521/P-384 field representations and microarchitectural tuning:
- **Mixed-radix mod `2^521 - 1` (`09-field-scalar.md`, `10-field-vector.md`):** Permuted fixed-radix multiplication (Crandall-Fagin irrational-base variant), AVX-512 IFMA 52-bit limbs, AVX2, scalar ADX/MULX, and AArch64 NEON/UMULH.
- **Machine effects (`11-machine.md`, `12-search-measure.md`):** Empirical clock-frequency drop rule on Ice Lake / Cascade Lake, fence pacing saving 40-50% at 3 ms spacing on Sapphire/Emerald/Granite Rapids at up to +25% back-to-back cost, and timing-guided instruction scheduling.
- **Benchmarks (`E-results.md`, `bench/RESULTS.md`):** 3.4-5.3x ECDH / 4.2-7.2x verify speedup over AWS-LC 5.12 on IFMA cores, directly feeding `000011-bitcoin-upgrade`'s `r = 7.4` P-521 cost assumption.
