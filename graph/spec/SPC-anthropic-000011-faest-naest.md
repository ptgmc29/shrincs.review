---
id: "SPC-anthropic-000011-faest-naest"
type: "spec-section"
title: "Anthropic 000011: FAEST v3.0 comparison, stateless hash frontier, NAEST stealth addresses & pitfalls (Ch 15-17, App J-L)"
summary: "Chapters 15-17, Appendices J-L, references.md, and scripts/{faest,naest,frontier} of anthropics/crypto-notes 000011-bitcoin-upgrade comparing SHRINCS with FAEST v3.0, exploring compact hash-based parameter sets, specifying a proved NAEST variant, and demonstrating two FAEST key-recovery pitfalls."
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
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/15-faest.md"
    blob: "3b23744186ea2ee34e68f4231df46acb7b11cab8"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/15-faest.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/16-naest.md"
    blob: "136ce07c53d5450e7c73689673d1dd853763f3e6"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/16-naest.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/17-faest-pitfalls.md"
    blob: "26de4628d4c9a648b168dac629dc4e3ed32ece48"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/17-faest-pitfalls.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/appendices/j-measurements.md"
    blob: "2f47092bb7964bbe435bb2660319d5600b5ef9be"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/j-measurements.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/appendices/k-naest.md"
    blob: "332259f0b063f0c693ada5eacaa6a8ca6e6ff220"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/k-naest.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/appendices/l-faest-proof.md"
    blob: "f4985c4f18b7e2097fbe8c4bc7b3994362f2f1b2"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/l-faest-proof.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/references.md"
    blob: "5afdb12ecc56c93dce3c7a559743de4d0f9a8231"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/references.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/faest/voleith.h"
    blob: "7601d66d9428bf0a7c5dc2229914ef18ba1e5ba3"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/voleith.h"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/scripts/frontier/search.py"
    blob: "f1176e4c40eb1db6e233eff2304a029b23ead58d"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/frontier/search.py"
links:
  - type: "part-of"
    target: "PIN-R4-anthropic-000011"
  - type: "cites"
    target: "CON-lit-d10-comparative-pqc-breaks"
  - type: "cites"
    target: "SPC-shrincs-md"
  - type: "cites"
    target: "SPC-performance"
license: "MIT"
---

# Anthropic 000011: FAEST v3.0, NAEST & Stateless Hash-Based Frontier (Chapters 15-17, Appendices J-L)

Covers post-quantum alternatives and comparative benchmarks in `000011-bitcoin-upgrade`:
- **SHRINCS vs FAEST (`15-faest.md`, `Appendix J`, `scripts/frontier/`):** Size, signing/verification speed, and assumption tradeoffs between SHRINCS, FAEST v3.0 (VOLE-in-the-head over AES), and custom low-signature-count WOTS+C / PORS+FP stateless hash-based parameter sets.
- **NAEST watch-only and stealth addresses (`16-naest.md`, `Appendix K`, `scripts/naest/`):** Implementation and security bounds for a modified NAEST scheme over FAEST (117.6 classical bits; 57.3 fixed-address / 44.6 chosen-address quantum bits under ideal-cipher heuristic A8).
- **FAEST implementation pitfalls & proof repair (`17-faest-pitfalls.md`, `Appendix L`, `scripts/faest/`):** Full-size key recovery from second valid counter under repeated randomness (40/40) and viewer-known witness prefix (200/200), plus witness-independent offset proof repair.
