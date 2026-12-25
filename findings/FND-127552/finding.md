---
id: "FND-127552"
type: "finding"
title: "HD xpub context-usage audit cites nonexistent p521_eckey_pubkey_save instead of secp521r1_pubkey_save"
summary: "An archived libsecp521r1 HD xpub context-usage audit labels p521/src/p521_impl.h lines 260-276 with p521_eckey_pubkey_save, which does not exist anywhere in the repository; the function defined at lines 274-276 is static void secp521r1_pubkey_save."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-086548"
lease: "LSE-141111"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-077520 labels p521/src/p521_impl.h lines 260-276 with nonexistent symbol p521_eckey_pubkey_save (0 occurrences in the repository); the function at lines 274-276 is static void secp521r1_pubkey_save(secp521r1_pubkey *pubkey, p521_ge *ge)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "GRV-077520"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "260-276"
    symbol: "secp521r1_pubkey_save"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L260-L276"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-077520"
    note: "Archived null-result record attributing p521/src/p521_impl.h lines 260-276 to nonexistent function p521_eckey_pubkey_save."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of p521_eckey_pubkey_save. In p521/src/p521_impl.h (blob 96863a2cd061c76388cd4fe181b1edc6cbefa648), lines 260-276 contain static int secp521r1_pubkey_load (lines 262-272) and static void secp521r1_pubkey_save (lines 274-276), which calls p521_ge_to_bytes."
prior_art: "Checked upstream/main findings, graveyard records, and GitHub pull requests; no existing finding or PR reports the nonexistent symbol p521_eckey_pubkey_save in GRV-077520."
severity_argument: "Informational record discrepancy: secp521r1_pubkey_save works as intended and takes no context parameter, so there is no library bug, only a nonexistent function name in the archived review record."
evidence_receipts:
  - claim: "p521/src/p521_impl.h lines 274-276 define static void secp521r1_pubkey_save; p521_eckey_pubkey_save has 0 occurrences in the repository."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Does secp521r1_pubkey_load reject every 132-byte all-zero buffer via p521_fe_is_zero(&y)?"
    question: "In p521/src/p521_impl.h lines 262-272, verify whether any non-canonical encoding of y == 0 or y >= p can bypass p521_fe_set_bytes_limit or p521_fe_is_zero(&y)."
    why: "Confirms that uninitialized or zeroed secp521r1_pubkey structs are unconditionally rejected by secp521r1_pubkey_load."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does secp521r1_keypair_pub require keypair validation before copying bytes 66..197?"
    question: "In p521/src/modules/extrakeys/main_impl.h lines 73-80, secp521r1_keypair_pub copies keypair->data[66..197] directly without invoking secp521r1_pubkey_load. Verify whether downstream public-key consumers always validate the copied pubkey."
    why: "Ensures invalid bytes in a caller-corrupted keypair cannot bypass curve-point validation downstream."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-packed66-encodings"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` HD extended-public-key context-usage review record, the fourth source reference (lines 75-80) labels `p521/src/p521_impl.h` lines 260-276 with `pubkey_load and ctx-free p521_eckey_pubkey_save/ge_to_bytes`.

## The issue

This finding is about the archived `libsecp521r1` review record, not a bug in the C library. The symbol `p521_eckey_pubkey_save` does not exist anywhere in the repository. Lines 260-276 of `p521/src/p521_impl.h` define `static int secp521r1_pubkey_load` (lines 262-272) and `static void secp521r1_pubkey_save` (lines 274-276).

## Does it matter

Impact is informational only. Both `secp521r1_pubkey_load` and `secp521r1_pubkey_save` behave as intended in the C library, but citing `p521_eckey_pubkey_save` in the archived pin breaks symbol lookups and conflates the `secp521r1_` helper prefix with `p521_eckey_`.

## What would fix it

Replace `p521_eckey_pubkey_save` with `secp521r1_pubkey_save` in the archived review record's fourth source reference.

## Words I introduce

None. All terms come directly from `p521/src/p521_impl.h` and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-086548` (`secp521r1_keypair_pub` aliasing between `pubkey` and `keypair`)

Inspecting `p521/src/modules/extrakeys/main_impl.h` lines 73-80 confirms:

- `secp521r1_keypair_pub` takes `secp521r1_pubkey *pubkey` (132 bytes) and `const secp521r1_keypair *keypair` (198 bytes), which are distinct incompatible C struct types that cannot legitimately alias under C strict aliasing rules.
- Line 76 executes `memset(pubkey, 0, sizeof(*pubkey))` (zeroing 132 bytes) before line 78 executes `memcpy(pubkey->data, &keypair->data[66], 132)`.
- If a caller deliberately violated C aliasing rules by casting the same base address to both `pubkey` and `keypair`, line 76 would zero bytes 0..131 (erasing `keypair->data[66..131]` before the copy). Under conforming C usage, no aliasing is possible.

### 2. Objective Discrepancy in `GRV-077520`

In `graveyard/GRV-077520.md`:
- `pins[3]` (lines 75-80): `path: "p521/src/p521_impl.h"`, `lines: "260-276"`, `symbol: "pubkey_load and ctx-free p521_eckey_pubkey_save/ge_to_bytes"`

Word-boundary search (`git grep -w p521_eckey_pubkey_save`) across the pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences. In `p521/src/p521_impl.h` (blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`), lines 274-276 define `static void secp521r1_pubkey_save(secp521r1_pubkey *pubkey, p521_ge *ge)`.
