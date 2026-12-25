---
id: "SPC-anthropic-000011-shrincs-security"
type: "spec-section"
title: "Anthropic 000011: SHRINCS 0.2.0 security bounds, SM-DSPR proof & signing devices (Ch 11-13, App G-I)"
summary: "Chapters 11-13 and Appendices G-I of anthropics/crypto-notes 000011-bitcoin-upgrade covering SHRINCS 0.2.0 multi-key ROM/QROM strong unforgeability, 12-word vs 24-word wallet phrase limits, SPHINCS+ Conjecture 16 (SM-DSPR), hypertree pruning attacks, constant roots, and host-device coin flips."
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
    path: "notes/000011-bitcoin-upgrade/11-shrincs.md"
    blob: "e3f29202abdcc80224053d9094e4fcb7c83cd8f5"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/11-shrincs.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/12-security.md"
    blob: "19bfab24b29f543971878c987c298e626c0008c2"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/12-security.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/13-signing-devices.md"
    blob: "72e3bce2945b2bbbd810d6b5a95f308d0e57f59b"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/13-signing-devices.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/appendices/g-many-keys.md"
    blob: "0266a5e4281f6e95b1d10b37f3aa37cbc06e2add"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/g-many-keys.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/appendices/h-second-preimages.md"
    blob: "5ae8fa4a780ed43c90d1b37eb68372ca025be71c"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/h-second-preimages.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/appendices/i-signing-devices.md"
    blob: "ec90eb17c43ca425af43f428952ae9d6f158b3d3"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/i-signing-devices.md"
links:
  - type: "part-of"
    target: "PIN-R4-anthropic-000011"
  - type: "cites"
    target: "SPC-shrincs-md"
  - type: "cites"
    target: "SPC-sa-main"
  - type: "cites"
    target: "SPC-on-managing-state"
  - type: "cites"
    target: "SPC-wots-c"
  - type: "cites"
    target: "SPC-fxmss"
  - type: "cites"
    target: "SPC-fors"
  - type: "cites"
    target: "CON-buff-security"
  - type: "cites"
    target: "CON-qrom"
license: "MIT"
---

# Anthropic 000011: SHRINCS Security & Signing Devices (Chapters 11-13, Appendices G-I)

Covers Anthropic's cryptographic analysis of SHRINCS 0.2.0 (`SHRINCS/shrincs-bip@9a04e765`):
- **Many-key strong unforgeability (`12-security.md`, `Appendix G`):** Five-condition framework yielding 127.0 classical / 61.7 quantum bits across 2^27 unpruned keys, dropping to 101.0 / 49.5 bits for 12-word seed phrases, plus 2^67-2^68 owner two-message collisions and SHA-256 QROM indifferentiability limits.
- **Decisional second preimages (`Appendix H`):** Proof of SPHINCS+ Conjecture 16 (`R - W <= (q+1)/N` classical, `32q^2/N` quantum) and re-evaluation of Kudinov's SHRINCS proof (120 classical / 56 quantum bits).
- **Signing-device pitfalls (`13-signing-devices.md`, `Appendix I`):** Hypertree pruning cross-use forgery (2^29 median hashes), host-chosen constant-root collision (2^65 hashes), and host-device coin-flip protocol bounding subliminal leakage.
