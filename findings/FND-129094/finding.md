---
id: "FND-129094"
type: "finding"
title: "Header prerequisite audit cites nonexistent secp256k1_u128 type instead of secp256k1_uint128"
summary: "An archived libsecp521r1 audit labels src/int128.h lines 6-88 as secp256k1_u128 declarations; secp256k1_u128 does not exist in the repository (the 128-bit unsigned type is secp256k1_uint128, with helper functions secp256k1_u128_*)."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-087011"
lease: "LSE-143738"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-079077 labels src/int128.h lines 6-88 with nonexistent identifier secp256k1_u128 (0 occurrences in the repository); the header declares secp256k1_u128_* helper functions operating on type secp256k1_uint128."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - "GRV-079077"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/int128.h"
    blob: "5355fbfae0fcca1634f184a7cbf3fcdcb0798ab3"
    lines: "6-35"
    symbol: "secp256k1_uint128 / secp256k1_u128_load / secp256k1_u128_mul"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/int128.h#L6-L35"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-079077"
    note: "Archived null-result record attributing src/int128.h lines 6-88 to nonexistent identifier secp256k1_u128."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of secp256k1_u128. In src/int128.h (blob 5355fbfae0fcca1634f184a7cbf3fcdcb0798ab3), lines 16-88 declare secp256k1_u128_load, secp256k1_u128_mul, and sibling helpers operating on secp256k1_uint128."
prior_art: "Checked upstream/main findings (including FND-106428 on COD-ext-libsecp521r1-schnorr-nonces-protections), graveyard records, and GitHub pull requests; FND-106428 addresses a different issue and no existing finding or PR reports the nonexistent identifier secp256k1_u128 in GRV-079077."
severity_argument: "Informational record discrepancy: src/int128.h compiles cleanly across all widemul modes, so there is no library defect, only a nonexistent standalone identifier secp256k1_u128 in the archived review record."
evidence_receipts:
  - claim: "src/int128.h lines 6-35 declare secp256k1_u128_* helpers on secp256k1_uint128; standalone secp256k1_u128 has 0 occurrences."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Verify GRV-079077 pin symbol fix from secp256k1_u128 to secp256k1_uint128 in src/int128.h"
    question: "Confirm whether any other source references in GRV-079077 abbreviate secp256k1_uint128 or secp256k1_int128 as secp256k1_u128 or secp256k1_i128."
    why: "Ensures every symbol reference in GRV-079077 resolves cleanly against src/int128.h."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_keccak_f1600 Theta parity step in shake256_impl.h matches FIPS 202 lane indexing"
    question: "In p521/src/shake256_impl.h lines 44-53, check that bc[i] and t lane rotations match FIPS 202 Section 3.2.1 across all 24 rounds."
    why: "Confirms the baseline Keccak-f[1600] Theta implementation independent of hardware fault models."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` audit of generated field-multiplication header prerequisites, the ninth source reference (lines 75-80) labels `src/int128.h` lines 6-88 with the symbol `secp256k1_u128 declarations`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The standalone identifier `secp256k1_u128` does not exist anywhere in the repository. Lines 16-88 of `src/int128.h` declare helper functions prefixed `secp256k1_u128_*` (`secp256k1_u128_load`, `secp256k1_u128_mul`, `secp256k1_u128_accum_mul`, and related helpers) that operate on the 128-bit type `secp256k1_uint128`.

## Does it matter

Impact is informational only. The 128-bit helper declarations in `src/int128.h` are valid and satisfied across all supported build modes, so runtime behavior is unaffected, but the nonexistent standalone symbol `secp256k1_u128` breaks automated symbol lookups against the pinned source tree.

## What would fix it

Replace `secp256k1_u128 declarations` with `secp256k1_uint128 / secp256k1_u128_load / secp256k1_u128_mul` in the archived review record's ninth source reference.

## Words I introduce

None. All terms come directly from `src/int128.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-087011` (Theta parity fault in `p521_keccak_f1600` vs signature self-verification)

Inspecting `p521/src/shake256_impl.h` lines 44-53 and `p521/src/modules/schnorrsig/main_impl.h` line 77 confirms:

- Signature self-verification checks `s*G == R + e*P`, which catches faults occurring *after* `k` is chosen (such as a corrupted `R = k*G` or corrupted `s = k + e*d`).
- A transient fault inside `p521_keccak_f1600` during nonce generation merely substitutes a different valid nonce `k'`, so `(R', s')` still satisfies `s'*G == R' + e'*P` and passes self-verification. Preventing transient nonce-hash faults therefore requires redundant hash computation or hardware protection rather than signature self-verification alone.

### 2. Objective Discrepancy in `GRV-079077`

In `graveyard/GRV-079077.md`:
- `pins[8]` (lines 75-80): `path: "src/int128.h"`, `lines: "6-88"`, `symbol: "secp256k1_u128 declarations"`

Word-boundary search (`git grep -w secp256k1_u128`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences. In `src/int128.h` (blob `5355fbfae0fcca1634f184a7cbf3fcdcb0798ab3`), the unsigned 128-bit type is `secp256k1_uint128` and the declared helper functions are `secp256k1_u128_load`, `secp256k1_u128_mul`, etc.
