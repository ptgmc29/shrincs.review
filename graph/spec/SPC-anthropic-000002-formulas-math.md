---
id: "SPC-anthropic-000002-formulas-math"
type: "spec-section"
title: "Anthropic 000002: Short-Weierstrass formulas, tangent/slope-plane doubling, addition trees, exceptions & divsteps (Ch 01-08, App D)"
summary: "Chapters 01-08, Appendix D, and the 659-formula catalogue of 000002-fast-p521-p384 covering 4M+3S tangent doubling, 2-round slope plane, common-denominator addition trees, closed-form exceptional scalar n xor 2M, Bernstein-Yang divsteps, and variable-time verification."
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
    path: "notes/000002-fast-p521-p384/writeup/01-problem.md"
    blob: "0ebbd2d12732f04cdf55b76f12d12dd20eedb80a"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/01-problem.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/02-doubling.md"
    blob: "ae2688e09b37ff89f0d839b59900c8caad6a2f75"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/02-doubling.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/03-addition.md"
    blob: "780731783fe1dd6dabbe4f6cc6907eaf1bbb71ae"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/03-addition.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/04-variable-base.md"
    blob: "7f6b7944646738ef62c22df945be948b9b37f3a7"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/04-variable-base.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/05-fixed-base.md"
    blob: "34333e7c0d35ed29bdd7503c1fce200ef8ac1aa5"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/05-fixed-base.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/06-exceptions.md"
    blob: "9c3e530716affd6c1cf22e04fc705b9683740f26"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/06-exceptions.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/07-inversion.md"
    blob: "742d091bd7db041c0431a6428efcb2ba057739ae"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/07-inversion.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/08-verification.md"
    blob: "5734047e4daccb69005590f9b812ef7bdb140f02"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/08-verification.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/writeup/D-bounds.md"
    blob: "9085d2cbb58e7141411957df768f1c08d0f76716"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/writeup/D-bounds.md"
  - pin: "PIN-R4-anthropic-000002"
    path: "notes/000002-fast-p521-p384/formulas/README.md"
    blob: "81551212bc8f0b7c29590a8d8c45fcf756253d91"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000002-fast-p521-p384/formulas/README.md"
links:
  - type: "part-of"
    target: "PIN-R4-anthropic-000002"
  - type: "cites"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "SPC-net-node-p521-schnorr"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# Anthropic 000002: Mathematical Formulas, Recoding & Inversion (Ch 01-08, App D)

Covers short-Weierstrass P-521/P-384 group-law and scalar-multiplication algorithms:
- **Tangent coordinates (`02-doubling.md`):** 4M + 3S doubling (6 reductions, curve-coefficient-free) and 7M lower-bound proofs (`D-bounds.md`).
- **Slope plane (`02-doubling.md`, `04-variable-base.md`):** 2-round x 4-lane vector doubling (`(sigma:t:e)`), 2-round lower bound, and 6-base / 4-base runtime comb reordering.
- **Common-denominator trees (`03-addition.md`, `05-fixed-base.md`):** 8-point affine sum in 50M vs 72M Jacobian, doubling absorbed as two sums (39M/column).
- **Exceptional scalars & divsteps (`06-exceptions.md`, `07-inversion.md`, `08-verification.md`):** Signed odd-digit recoding, closed-form `n xor 2M`, layout checker, 10-instruction Bernstein-Yang divstep with 3-step public sign cycle, and per-key-table / batch verification.
