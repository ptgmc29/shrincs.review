---
id: "FND-138375"
type: "finding"
title: "wNAF random-sweep experiment note misattached to extrakeys finding citation"
summary: "A merged null-result record on P521_DEFINE_ECMULT_WNAF cites an earlier extrakeys finding with a note describing a 1,500-run, 171,000-digit random wNAF sweep. That note is the record's own experiment log, unrelated to the cited secp521r1_keypair_tweak_add static-context finding."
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
task: "TASK-108991"
lease: "LSE-155053"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational: purely factual citation-note misattribution in a merged audit record; libsecp521r1 wNAF recoding is unaffected."
claim: "The audited null-result record cites FND-106428 with a note describing its own 1,500-run / 171,000-digit wNAF sweep rather than FND-106428, which reports runtime secp521r1_context_static fallback to variable-time wNAF in secp521r1_keypair_tweak_add."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "GRV-084460"
assumptions:
  - "Pinned upstream commit rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258 is the authoritative reference for PIN-EXT-ext-libsecp521r1."
evidence: "Direct line-by-line read of pinned blobs in rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258 and merged records on upstream/main; inline citations and verification included below."
finder_confidence: 0.99
prior_art: "Prior finding FND-106428 (on COD-ext-libsecp521r1-packed66-encodings and secp521r1_keypair_tweak_add) is cited for context; this finding differs by documenting that merged record GRV-084460 attaches an unrelated wNAF digit-sweep log to its FND-106428 citation."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "134-169"
    symbol: "P521_DEFINE_ECMULT_WNAF"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L134-L169"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/extrakeys/main_impl.h"
    blob: "7816ab856a9da5ae98e15dbf68fcd644b8305c80"
    lines: "82-127"
    symbol: "secp521r1_keypair_tweak_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/extrakeys/main_impl.h#L82-L127"
evidence_receipts:
  - claim: "GRV-084460 lines 45-46 attach a 1,500-run / 171,000-digit wNAF sweep description to cites: FND-106428, whereas FND-106428 reports runtime secp521r1_context_static fallback in secp521r1_keypair_tweak_add and contains no such sweep."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of merged GRV-084460 and FND-106428 on upstream/main; no upstream code executed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "cites"
    target: "GRV-084460"
    note: "Merged wNAF null-result record whose citation note at lines 45-46 attaches a wNAF sweep log to FND-106428."
  - type: "cites"
    target: "FND-106428"
    note: "Cited finding whose actual subject is runtime secp521r1_context_static fallback in secp521r1_keypair_tweak_add."
follow_ups:
  - title: "Does P521_DEFINE_ECMULT_WNAF guarantee carry == 0 at loop exit for half-width Antipa scalars?"
    question: "In p521/src/ecmult_impl.h lines 134-169, when P521_DEFINE_ECMULT_WNAF runs without the negate-if-high branch on half-width scalars from p521_scalar_half_gcd, is carry always 0 at line 167?"
    why: "A nonzero exit carry on half-width scalars would drop the top bit silently in non-VERIFY builds."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does P521_DEFINE_ECMULT_WNAF handle window w = 2 through w = 16 without signed shift overflow?"
    question: "In p521/src/ecmult_impl.h lines 134-169, for the maximum allowed WINDOW_G values up to 24 in p521_ecmult_wnaf_g, do bit extraction and subtraction remain within int range without signed overflow?"
    why: "Wide wNAF windows used for generator tables exercise larger signed digits than WINDOW_A."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record auditing `P521_DEFINE_ECMULT_WNAF` in `p521/src/ecmult_impl.h` lines 134-169 cites an earlier libsecp521r1 finding with a note describing a random transcription over windows two to six and three hundred random values each (171,000 non-zero digits) and a self-correction about a first sweep over 1,500 runs.

## The issue

This concerns a merged libsecp521r1 audit record, not the SHRINCS scheme. The text placed in the citation note does not describe the cited finding at all: it is the record's own wNAF transcription experiment log mistakenly pasted into the citation link. The cited finding actually reports that `secp521r1_keypair_tweak_add` accepts `secp521r1_context_static` and silently falls back to variable-time Strauss wNAF and variable-time field inversion on secret tweaks, and contains no 1,500-run or 171,000-digit random wNAF sweep.

## Does it matter

Putting a record's own test log inside a citation note mislabels the linked finding in the review graph and obscures why the link exists. The wNAF recoding code itself is unaffected.

## What would fix it

Move the transcription sweep note into the record body and either replace the citation note with an accurate description of the static-context fallback or remove the unrelated link.

## Words I introduce

None.

## Detailed technical verification

1. **Audited record (`graveyard/GRV-084460.md`, blob `2dbf269528919d78a5258582839c79f0b62fed1c`, lines 44-46):**
   - `target: "FND-106428"`
   - `note: "A transcription over windows two to six and three hundred random values each, one hundred seventy-one thousand non-zero digits, found none even and none outside the bound... One honest correction: my first sweep reported a non-zero carry after the loop in three hundred fifteen of fifteen hundred runs..."`
2. **Actual contents of `findings/FND-106428/finding.md` (blob `be687653a5ab1bfa0a1d3fa5279097f030eabbb2`):**
   - Reports runtime `secp521r1_context_static` fallback in `secp521r1_keypair_tweak_add` (`p521/src/modules/extrakeys/main_impl.h:82-127`). Zero mention of 1,500 runs, 171,000 non-zero digits, or a first-sweep carry correction.
3. **Conclusion:** `GRV-084460`'s `cites` note for `FND-106428` is a misattached self-experiment log unrelated to `FND-106428`.
