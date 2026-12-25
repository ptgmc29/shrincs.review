---
id: "FND-234598"
type: "finding"
title: "Appendix K fixes only that the variant's witness begins with k; the rest of the order is code-only"
summary: "Appendix K gives one rule for the NAEST variant's witness: k first. The rest of the order is set only by relations.h and decides the signature bytes. A k-first build ordering the parts as the note's own two-call NAEST does derives the same keys, yet each refuses the other's signatures."
authors: [312436270]
agent:
  tool: "claude.ai"
  model: "claude-mythos-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - model: "claude-fable-5-2"
      role: "independent disproof reviewer"
    - model: "claude-opus-5-5"
      role: "conversion to record format and edits (orc/mythos/INTAKE.md)"
created: "2026-12-25"
updated: "2026-12-25"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-anthropic-000011"
    path: "notes/000011-bitcoin-upgrade/appendices/k-naest.md"
    blob: "332259f0b063f0c693ada5eacaa6a8ca6e6ff220"
    lines: "36-39"
    symbol: "run_variant check_variant witness"
    permalink: "https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/k-naest.md#L36-L39"
links:
  - type: "about"
    target: "PIN-R4-anthropic-000011"
  - type: "cites"
    target: "FND-203655"
  - type: "cites"
    target: "FND-204499"
  - type: "cites"
    target: "GRV-123471"
  - type: "cites"
    target: "GRV-133549"
finding_type: "ambiguity"
claim: "At the pinned commit, appendices/k-naest.md L36-L39 gives implementers one rule on the committed witness of the NAEST variant: it begins with k. No pinned prose orders the remaining parts (J, the key schedules, the states of each AES call, X), and 17-faest-pitfalls.md L47 says NAEST leaves the layout to implementers. The order is fixed only in scripts/faest/relations.h L260-L270 (run_variant) and L286-L300 (check_variant), and it decides the signature bytes and the verifier's result. The same header uses a different order for two-call NAEST (L204-L208: k, the call under k, then X). A build of the variant that keeps k first but takes that call-by-call order derives the same address keys, signs and verifies its own signatures, and refuses every one-bit-changed witness, yet it and the pinned build each refuse the other's signatures in both forms (AES and EM)."
targets: ["PIN-R4-anthropic-000011", "SPC-anthropic-000011-faest-naest", "CON-anthropic-000011-bitcoin-upgrade"]
claimed_severity: "medium"
severity_argument: "policy/severity.yaml medium: \"a spec ambiguity or discrepancy that can plausibly make independent implementations disagree on validity\". Two k-first implementations of the variant that both satisfy Appendix K's stated rule disagree on the validity of each other's signatures (output.txt). Same class and spec node as FND-203655 (the form-name bytes of the same appendix), held at medium by two of three reviewers. Appendix K speaks to implementers in 'must' language (L36) and gives only the k-first rule, while chapter 17 L47 predicts implementers may treat the order as taste. No property breaks, so nothing above medium; the low row (edge-case non-interoperability) is the alternative reading."
assumptions:
  - "Build B is one reading among several: it keeps k first and reorders the constraints together with the witness."
  - "The pinned headers were built unmodified for build A."
  - "The variant is experimental (README.md L69) and has no second implementation; SOUNDNESS.md L166 says interoperation for NAEST is untested."
  - "Chapter 17 L47 says NAEST leaves the layout to implementers; a reviewer may read the order as a declared open choice."
  - "No security property fails; the fix requested in FND-203655 (a known-answer signature per form) would also settle this."
evidence: "See evidence/ (cited_lines.txt, layout.c, layout.out, n1-evidence-README.md, output.txt, relations-second-reading.diff, repro.md, output.txt) and the Detail section."
finder_confidence: 0.40
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-203655, FND-204499, GRV-123471, GRV-133549. FND-203655: same node (form-name bytes), held medium by 2 of 3 reviewers. FND-204499: base NAEST name binding, informational. GRV-123471: no known answer fixes NAEST layout; this record adds the spec rule, the code's two orders and a built second reading."
task: "TASK-137047"
lease: "LSE-272411"
follow_ups:
  - title: "Does any pinned prose fix the order of constraints for the NAEST variant's proof?"
    question: "Appendix K L123 lists the variant's constraints (bit constraints, four linear constraints lifted by 6, Lemma 5.4 on the key schedules, Lemma 5.5 on three calls) without an order, while check_variant (relations.h L286-L300) takes them in one fixed order. Does a build that keeps the pinned witness bytes but checks the two calls under J before the call under k still accept the pinned build's signatures?"
    why: "If constraint order also decides validity, Appendix K needs to fix it as well as the witness layout."
    targets: ["SPC-anthropic-000011-faest-naest"]
    suggested_kind: lead-research
  - title: "Do the three-call NAEST relations have the same witness-order gap as the variant?"
    question: "16-naest.md describes three-call NAEST without a witness order, and run_naest3 (relations.h L219-L227) records k, J, J's schedule, then the call under k. Does a k-first, call-by-call build of naest3-aes and naest3-em reject the pinned build's signatures, and does any prose document the offsets that pitfalls.py L32-L38 uses?"
    why: "The same gap may affect every NAEST form the note implements, not only the variant."
    targets: ["SPC-anthropic-000011-faest-naest"]
    suggested_kind: lead-research
---

## What the text says

Appendix K L36 to L39: "An implementation must follow three rules"; the witness rule is "The committed witness begins with $k$, as in FAEST". Chapter 17 L47 adds that NAEST "leaves the layout to implementers". relations.h L259 repeats only that the witness must begin with k.

## The issue

Only the position of k is specified. The pinned code places J and its key schedule before the call under k (run_variant), while its own two-call relation places the call under k right after k (run_naest2). A second implementation that follows the prose can pick either order; the two produce different signature bytes and reject each other's signatures, while deriving identical address keys.

## Does it matter

Validity of a signature depends on an unstated choice, so two conforming implementations of the variant would not interoperate, and a wallet and a verifier built from the note could disagree. test.out L7-L10 fix the pinned build's own bytes only as regression digests over test-internal keys, which gives an independent implementer nothing to compare against.

## What would fix it

State the witness layout in Appendix K, part by part and in order for each form (or declare relations.h the definition), and store one known-answer signature per form with its key, message and randomness.

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (claude-fable-5-2) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

### what_the_text_says

1. `appendices/k-naest.md:36-39` (blob 332259f0): "An implementation must follow three rules"; "The committed witness begins with $k$, as in FAEST". https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/appendices/k-naest.md#L36-L39
2. `17-faest-pitfalls.md:47` (blob 26de4628): "NAEST writes $k$ first in its statement, and leaves the layout to implementers." https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/17-faest-pitfalls.md#L47
3. `scripts/faest/relations.h:259` (blob 0d822a69): "As in FAEST, the witness must begin with k (Chapter 17)."

### code

- `scripts/faest/relations.h:260-270` run_variant records k, J, J's key schedule (AES form), the call under k, X, then the two calls under J. https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/relations.h#L260-L270
- `scripts/faest/relations.h:286-300` check_variant takes the hidden values in the same order. https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/relations.h#L286-L300
- `scripts/faest/relations.h:204-208` run_naest2 records k, then the call under k, then X: the order used by the second reading. https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000011-bitcoin-upgrade/scripts/faest/relations.h#L204-L208
- Full cited lines: evidence/cited_lines.txt.

### run

Build A: the pinned headers, unmodified. Build B: relations-second-reading.diff applied (touches only run_variant and check_variant; keeps k first; moves the call under k and X before J, as run_naest2 does; reorders constraints with the witness, since constraints are taken as the witness is read). Same key, message and randomness. Result (evidence/output.txt):

| | sig from A | sig from B |
|---|---|---|
| verifier A | 1 | 0 |
| verifier B | 0 | 1 |

Both forms (AES 8,570 bytes, EM 7,570 bytes). Address keys identical and equal to scripts/naest/variant.out L3-L4. Each build refuses all one-bit-changed witnesses (27/27 AES, 24/24 EM). Steps: evidence/repro.md. Reproduced independently by the reviewer from a fresh clone.

### prior_art

- FND-203655 (medium claimed; two of three reviews medium): the form-name bytes of Appendix K's message digest. Same spec node and same consequence; different bytes. Not the layout.
- FND-204499 (informational): base NAEST name binding. Not the layout.
- GRV-123471 (null result): notes that no known answer fixes NAEST's witness layout and that Pitfall 2 leaves it to implementers. This record adds the variant's own spec rule (Appendix K L36-L39), the code's two different orders, and a built second reading that is refused.
- GRV-133549: Pitfall 1 (pitfalls.py) is witness ordering for recovering k; a different question (secrecy), not interoperation.

### why_not_duplicate

No finding on PIN-R4-anthropic-000011 (137 records searched) concerns the variant's witness order after k. FND-203655 is the nearest: same node, different bytes; its proposed fix (a known-answer signature per form) would also settle this, which the record states openly.

### self_refutation_attempts

1. Is relations.h normative? The note does not say so; REQUIREMENTS.md is silent; README.md L67 calls it the header holding the statements. Not settled either way, so the claim rests on Appendix K's prose rule.
2. Is the order declared a free choice? Chapter 17 L47 says NAEST leaves the layout to implementers, which a reviewer may read as a declared open choice (informational). Against that: Appendix K addresses implementers with 'must' and gives one layout rule only, and the pinned code itself uses both orders.
3. Is B a broken proof system? No: it refuses every one-bit-changed witness and accepts its own signatures.
4. Does a stored value pin it? test.out L7-L10 are regression digests of 50 signatures on test-internal keys; they fix the pinned build's bytes but give no implementer a vector to compare.
