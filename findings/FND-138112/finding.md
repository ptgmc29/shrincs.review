---
id: "FND-138112"
type: "finding"
title: "Rust wallet PublicKey::from_slice record misattributed to libsecp521r1 and extrakeys finding"
summary: "A merged null-result record auditing Rust PublicKey::from_slice in shrincsnet/bdk-dev crates/shrincs/src/lib.rs sets subject, about, and both follow-ups to IMP-ext-libsecp521r1 and cites a C libsecp521r1 extrakeys finding as 'the pinned wallet crate'."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-107272"
lease: "LSE-154682"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational: purely factual cross-repository metadata misattribution in a merged audit record; neither the Rust SHRINCS wallet crate nor libsecp521r1 code is affected."
claim: "The audited null-result record on crates/shrincs/src/lib.rs PublicKey::from_slice misattributes subject, about, and both follow_ups[].targets to IMP-ext-libsecp521r1 (C P-521 curve library) and cites FND-106428 with the false note 'the pinned wallet crate'."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-087371"
assumptions:
  - "Pinned upstream commits rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258 and shrincsnet/bdk-dev@88a2202a87c4cce92db474c5c0c4997ada2d4cab are authoritative."
evidence: "Direct line-by-line read of merged graveyard and finding records on upstream/main and pinned source metadata; inline verification included below."
finder_confidence: 0.99
prior_art: "Prior findings FND-106428 (on C secp521r1_keypair_tweak_add) and FND-108185 (on COD-ext-libsecp521r1-scalar-group-ecmult) are cited for context; this finding differs by documenting the cross-repository libsecp521r1/bdk-dev metadata misattribution in merged record GRV-087371."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "346-351"
    symbol: "PublicKey::from_slice"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L346-L351"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "82-127"
    symbol: "secp521r1_keypair_tweak_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L82-L127"
evidence_receipts:
  - claim: "GRV-087371 pins exclusively shrincsnet/bdk-dev crates/shrincs/src/lib.rs under PIN-R4-net-wallet, yet assigns subject, about, and follow_ups to IMP-ext-libsecp521r1 and cites C finding FND-106428 as 'the pinned wallet crate'."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of merged GRV-087371 and FND-106428 on upstream/main; no upstream code executed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-087371"
    note: "Merged Rust wallet PublicKey::from_slice record containing cross-repo IMP-ext-libsecp521r1 and FND-106428 misattributions."
  - type: "cites"
    target: "FND-106428"
    note: "C libsecp521r1 extrakeys finding falsely described as 'the pinned wallet crate' in GRV-087371."
  - type: "cites"
    target: "FND-108185"
    note: "Prior finding on COD-ext-libsecp521r1-scalar-group-ecmult checked for non-overlap."
follow_ups:
  - title: "Does bdk-dev crates/shrincs SecretKey::from_slice enforce exact length via array TryFrom like PublicKey?"
    question: "In shrincsnet/bdk-dev crates/shrincs/src/lib.rs, do SecretKey and other fixed-size deserializers use <[u8; SIZE]>::try_from and return Error::InvalidLength identically to PublicKey::from_slice lines 346-351?"
    why: "Divergent slice-parsing patterns across key types could accidentally truncate or accept malformed serialized keys."
    targets: ["IMP-net-wallet"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does bdk-dev crates/shrincs reject an all-zero 48-byte PublicKey during verify or wallet descriptor import?"
    question: "In shrincsnet/bdk-dev crates/shrincs/src/lib.rs, since PublicKey::from_slice accepts any 48 bytes including all zeros, does any downstream verification or descriptor routine treat an all-zero key specially?"
    why: "Clarifying whether all-zero SHRINCS public keys have any degenerate behavior ensures parsing assumptions match wallet callers."
    targets: ["IMP-net-wallet"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record auditing Rust `PublicKey::from_slice` in `shrincsnet/bdk-dev` `crates/shrincs/src/lib.rs` sets its subject, about link, and both follow-up targets to the C `libsecp521r1` library and cites an earlier C `libsecp521r1` extrakeys finding with the note describing it as the pinned wallet crate.

## The issue

This concerns a merged audit record's metadata, not the SHRINCS scheme itself. All three source excerpts in the record belong to the Rust SHRINCS wallet crate (`shrincsnet/bdk-dev`, `crates/shrincs/src/lib.rs`), completely separate from the C `rbitcoin-org/libsecp521r1` elliptic-curve library. Furthermore, the cited finding audits `secp521r1_keypair_tweak_add` in C `p521/src/modules/extrakeys/main_impl.h` and never references `shrincsnet/bdk-dev` or any Rust wallet crate.

## Does it matter

Cross-repository misattribution routes Rust SHRINCS wallet follow-up tasks into the C P-521 curve queue and corrupts citation provenance across unrelated implementations. Neither implementation's code is affected.

## What would fix it

Retarget the record's subject, about link, and follow-ups to the SHRINCS wallet implementation, and remove the misattributed C extrakeys citation.

## Words I introduce

None.

## Detailed technical verification

1. **Audited record (`graveyard/GRV-087371.md`, blob `245ca18d4ee2ca96d1b6d04503e624bb9e8668e8`):**
   - All 3 pins reference `PIN-R4-net-wallet` / `shrincsnet/bdk-dev` `crates/shrincs/src/lib.rs` (`L346-351`, `L340-344`, `L59-59`).
   - Line 21: `subject: "IMP-ext-libsecp521r1"` (wrong repository/language).
   - Lines 49-50: `links: about -> IMP-ext-libsecp521r1`.
   - Lines 51-53: `links: cites -> FND-106428`, `note: "the pinned wallet crate"`.
   - Lines 58, 64: both `follow_ups[].targets` set to `["IMP-ext-libsecp521r1"]`.
2. **Actual scope of `FND-106428` (`findings/FND-106428/finding.md`, blob `be687653a5ab1bfa0a1d3fa5279097f030eabbb2`):**
   - Audits C `secp521r1_keypair_tweak_add` in `rbitcoin-org/libsecp521r1`; zero mentions of `bdk-dev`, `crates/shrincs`, or any wallet crate.
3. **Conclusion:** `GRV-087371` misattributes its subject, about link, citation, and both follow-ups across completely different repositories.
