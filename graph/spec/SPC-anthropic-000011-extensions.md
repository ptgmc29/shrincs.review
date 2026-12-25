---
id: "SPC-anthropic-000011-extensions"
type: "spec-section"
title: "Anthropic 000011: PQC payment channels & cross-input shared signatures (Ch 09-10, App A & F)"
summary: "Chapters 09-10 and Appendices A and F of anthropics/crypto-notes 000011-bitcoin-upgrade specifying a disabling-safe Lightning payment channel with derived one-time HTLC keys and a cross-input shared-signature rule for SHRINCS and hybrids."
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
    path: "notes/000011-bitcoin-upgrade/09-channel.md"
    blob: "b7ea1dfd6f76cee0e71e1a2576b454e527f5d982"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/09-channel.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/10-shared-signatures.md"
    blob: "18f5baff06b608dc013043b35937dfa305ef9565"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/10-shared-signatures.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/appendices/a-channel.md"
    blob: "07b254020517c972388883f6a798d80caf562e22"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/a-channel.md"
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/appendices/f-sharing.md"
    blob: "a20f6201feb7cf15dac8b591e2761af8e6ff097e"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/f-sharing.md"
links:
  - type: "part-of"
    target: "PIN-R4-anthropic-000011"
  - type: "cites"
    target: "SPC-net-node-p2mr-pqc-leaf"
  - type: "cites"
    target: "SPC-net-node-p2mr-spending"
  - type: "cites"
    target: "SPC-checksigmux-0xc2"
  - type: "cites"
    target: "CON-p2mr"
license: "MIT"
---

# Anthropic 000011: Protocol Extensions (Chapters 09-10, Appendices A & F)

Covers two Bitcoin protocol extensions proposed in `000011-bitcoin-upgrade`:
- **Disabling-safe payment channel (`09-channel.md`, `Appendix A`):** Uses long-lived stateful SHRINCS keys (`U` with 2^20 OTS keys, `K` with 2^8 OTS keys) plus PRF-derived 1-level HTLC keys (`E'`), bounded model checking (`scripts/channel/model_check.py`), and BIP 431 TRUC anchor-child size constraints.
- **Shared signatures (`10-shared-signatures.md`, `Appendix F`):** Introduces `RECORD (0x10)` and `REFERENCE (0x20)` flags so one SHRINCS signature authorizes many inputs (~90% size reduction on 20-input backup spends), backed by Lean authorization and malleability proofs (`Spec/Sharing.lean`) and a Python model validator (`scripts/sharing/model.py`).
