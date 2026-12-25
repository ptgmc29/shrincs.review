---
id: "SPC-anthropic-000002-proofs-soundness"
type: "spec-section"
title: "Anthropic 000002: Lean 4 proofs, processor model 000015, Sail transfer, Charon/Aeneas, Go SSA & SOUNDNESS.md"
summary: "SOUNDNESS.md, Chapters 14-15, and proofs/ manifests of 000002-fast-p521-p384 covering Lean 4 math/assembly/C/Rust/Go proofs, Sail ISA refinement, kernel replay (88,047/88,052 C/Rust and 3,247/3,307 Go modules), and trusted-base limits."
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
    path: "notes/000002-fast-p521-p384/SOUNDNESS.md"
    blob: "71824a3de7e3f5e876758fa6dd0868de75f59de2"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/SOUNDNESS.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/14-assurance.md"
    blob: "2993b65a97cee38be7683096df9700ddd98ffd0e"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/14-assurance.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/15-worth.md"
    blob: "c46fe22a9ef1c28ffcf1988f37dc5262584a8c8c"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/15-worth.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/proofs/README.md"
    blob: "8fa9963ef59af9a94820c39e2897c33e99ff2204"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/README.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/proofs/THEOREMS.md"
    blob: "0cc7f68c33514e74a88df77f908b43a1006361bf"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/THEOREMS.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/proofs/REPLAY.txt"
    blob: "f298f4e9a0f7a511e1c692f00a2779932bf6543c"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/REPLAY.txt"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/proofs/TRUSTED.txt"
    blob: "66261f2c40d171c6076d6e0ea38c84352db7670e"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/TRUSTED.txt"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/proofs/BASIS.txt"
    blob: "7e65f51b2639eda2516a0a5973a80fb08697c274"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/BASIS.txt"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/proofs/sail/README.md"
    blob: "0ca127482c132b4a06d89c225a33a436bf822a2c"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/proofs/sail/README.md"
links:
  - type: "part-of"
    target: "PIN-R4-anthropic-000002"
  - type: "cites"
    target: "CON-formal-verification-map"
  - type: "cites"
    target: "SPC-anthropic-000011-vectors-lean"
  - type: "cites"
    target: "IMP-ext-fiat-crypto"
  - type: "cites"
    target: "IMP-ext-s2n-bignum-p521"
license: "MIT"
---

# Anthropic 000002: Formal Proofs, Sail Transfer & Soundness Ledger

Covers the formal verification architecture and explicitly documented gaps in `000002-fast-p521-p384`:
- **Kernel replay (`proofs/REPLAY.txt`):** Two alternate kernels accept 88,047/88,052 C/Rust modules and 3,247/3,307 Go modules; third kernel incomplete.
- **Assembly & Sail transfer (`proofs/sail/README.md`):** Linked assembly verified in processor model `000015` and transferred to patched Sail models (excluding timing, mulx P-521 further calls, and one Go store loop).
- **C, Rust & Go source gaps (`SOUNDNESS.md`):** Portable C P-521 proof restricted to digests >= 66 bytes (larger than SHA-512!); Charon/Aeneas Rust theorems omit timing, clearing, `store_bypass`, and feature detection; Go timing layer-join relies on a trusted overlap table and default `AroundSecrets == nil` covers only `pin`/`unpin`.
