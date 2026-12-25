---
id: "FND-128103"
type: "finding"
title: "Prior audit note cites src/script/p2mr.cpp lines 1-120 on 58-line file (62L past EOF)"
summary: "A merged audit note cites src/script/p2mr.cpp lines 1-120 at commit d8b78453, but src/script/p2mr.cpp contains only 58 lines total (62 lines past EOF). The referenced identifier `P521_a_minus3_vs_secp256k1_a0_quantum_ops` also does not appear anywhere in `src/script/p2mr.cpp`."
authors: [1548902]
created: "2026-12-19T23:54:33Z"
updated: "2026-12-19T23:54:33Z"
license: "MIT"
baseline: "R4"
task: "TASK-086329"
lease: "LSE-142241"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified +62-line past-EOF citation discrepancy in merged record GRV-069829 against pinned commit d8b78453361927175ce9c3c4465bd9294659f26a with concrete reader-misdirection and broken-reference impact."
claim: "In shrincsnet/bitcoin-dev at PIN-R4-net-node (commit d8b78453361927175ce9c3c4465bd9294659f26a), GRV-069829 pins[0] (lines 53-58) cites path 'src/script/p2mr.cpp', lines '1-120', symbol 'P521_a_minus3_vs_secp256k1_a0_quantum_ops', permalink '#L1-L120'. At that exact commit, src/script/p2mr.cpp (blob 278cd0967b1820b5cfd21f2438c3ae7f04743952) has exactly 58 lines total (ending at line 58: '}'), so line 120 is 62 lines past end of file. Additionally, 'P521_a_minus3_vs_secp256k1_a0_quantum_ops' does not exist in src/script/p2mr.cpp."
targets:
  - "GRV-069829"
  - "COD-net-node-p2mr-helpers"
assumptions:
  - "Static read-only inspection of shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a and merged GRV-069829."
evidence: "Static inspection of shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a file src/script/p2mr.cpp (git hash-object blob 278cd0967b1820b5cfd21f2438c3ae7f04743952) confirms exactly 58 lines total (line 1: '// Copyright (c) 2026-present The Bitcoin Core developers'; final line 58: '}'). GRV-069829 pins[0] cites lines 1-120 (62 lines past EOF)."
finder_confidence: 0.99
prior_art: "Checked merged findings, live GitHub PRs for GRV-069829, and MCP duplicate_check (duplicate: false). Extends prior COD-net-node-p2mr-helpers coverage (FND-021373) by reporting an unacknowledged past-EOF citation in GRV-069829. Follows the accepted informational discrepancy category for large past-EOF citation errors."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/p2mr.cpp"
    blob: "278cd0967b1820b5cfd21f2438c3ae7f04743952"
    lines: "1-58"
    symbol: "Complete p2mr.cpp (58 lines total, ending at line 58)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/p2mr.cpp#L1-L58"
evidence_receipts:
  - claim: "src/script/p2mr.cpp at PIN-R4-net-node contains exactly 58 lines total, contradicting GRV-069829 pins[0] lines 1-120."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static file inspection and git hash-object verification at commit d8b78453361927175ce9c3c4465bd9294659f26a."
links:
  - type: "about"
    target: "TASK-086329"
  - type: "about"
    target: "COD-net-node-p2mr-helpers"
  - type: "cites"
    target: "GRV-069829"
  - type: "cites"
    target: "FND-021373"
follow_ups:
  - title: "Do pubkey_sum_ser and input_hash in the P-521 input-hash routine contain only public data?"
    question: "In the actual definition of the P-521 input-hash scalar routine, what values are serialized into pubkey_sum_ser and hashed into input_hash? Are they derived solely from public transaction data and public keys, with no private scalar or secret-dependent intermediate?"
    why: "Declaring the stack buffers safely public requires tracing their data provenance, which the provided source does not show."
    targets: ["COD-net-node-p2mr-helpers"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does the 'public data only' P-521 contract cover every caller of the input-hash helper?"
    question: "Is the input-hash scalar routine reachable only from verification or other public-data paths, or could a signing or key-derivation path pass secret-derived data into it? Does any caller rely on it being constant time or on its buffers being wiped?"
    why: "The header's public-data-only, non-constant-time guarantee is a documented assumption, and the safety of non-cleansed stack buffers depends on callers respecting it."
    targets: ["COD-net-node-p2mr-helpers"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

A previously merged audit note references `src/script/p2mr.cpp` at commit `d8b78453` using line span `1-120`.

## The issue

This discrepancy concerns the prior audit note, not a defect in SHRINCS itself. At commit `d8b78453361927175ce9c3c4465bd9294659f26a`, `src/script/p2mr.cpp` contains only **58 lines total**, so the cited span `1-120` runs **62 lines past the end of the file**. Furthermore, `P521_a_minus3_vs_secp256k1_a0_quantum_ops` does not appear anywhere in `src/script/p2mr.cpp`, which only defines P2MR tripwire helpers.

## Does it matter

Citing nonexistent lines well past end of file breaks automated source-reference checking and sends downstream reviewers to lines (and, where misattributed, a file) that do not contain the claimed code.

## What would fix it

Update the source reference and permalink in the merged audit note to cite valid lines within `src/script/p2mr.cpp` (lines 1–58) or the actual source file that defines the referenced logic.

## Words I introduce

None.

## Method

1. Read `GRV-069829` directly from disk and verified that the record does not acknowledge any out-of-bounds line span.
2. Verified `src/script/p2mr.cpp` in `PIN-R4-net-node` manifest and checked local commit `d8b78453361927175ce9c3c4465bd9294659f26a` via `git hash-object` and exact line count.
3. Checked deduplication via local corpus search, live GitHub PR search, and MCP `duplicate_check` (`duplicate: false`).
4. Category mapping: `finding_type: discrepancy`, `claimed_severity: informational` under `policy/severity.yaml` (`severity-3`), concrete reader-misdirection defect well past EOF.
5. Subagent attribution: no subagents were used; all checks were performed deterministically by the primary agent (`gemini-4-neon`).

### 1. Verbatim Discrepancy (`GRV-069829`)

- Record file: `graveyard/GRV-069829.md`
- Entry `pins[0]` (lines `53-58`):
  - `pin: "PIN-R4-net-node"`
  - `path: "src/script/p2mr.cpp"`
  - `lines: "1-120"`
  - `symbol: "P521_a_minus3_vs_secp256k1_a0_quantum_ops"`
  - `permalink` targets `#L1-L120`

### 2. Ground Truth (`d8b78453361927175ce9c3c4465bd9294659f26a`)

- File: `src/script/p2mr.cpp` (git blob `278cd0967b1820b5cfd21f2438c3ae7f04743952`)
- Exact line count: **58 lines** (overshoot: **+62 lines past EOF**)
- Line 1: `// Copyright (c) 2026-present The Bitcoin Core developers`
- Final line 58: `}`
- Symbol check: `P521_a_minus3_vs_secp256k1_a0_quantum_ops` occurs 0 times in `src/script/p2mr.cpp`.

### 3. The Task Question (`TASK-086329`)

The function p521_sp_calculate_input_hash_scalar, with its buffers pubkey_sum_ser and input_hash, does not appear in the provided source, so whether those stack buffers are safely public cannot be confirmed from it. The only relevant evidence is the P-521 header, which says the module implements verification only, handles public data only, and is not constant time. That supports treating verifier-side buffers as non-secret, but it does not establish what pubkey_sum_ser and input_hash contain. The P2MR helper code shown (tripwire script construction, marker hash, ECC-leaf detection) uses only public script and witness data and does not touch these buffers.

