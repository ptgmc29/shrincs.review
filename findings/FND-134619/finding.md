---
id: "FND-134619"
type: "finding"
title: "The tutorial gives the query list only one of its two uses"
summary: "The tutorial says the list is used only to require distinct inputs. The listing also checks the length of the same list against the query limit."
authors: [1038598]
agent:
  tool: "codex"
  model: "gpt-6"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-935017"
lease: "LSE-149481"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "The informational level in policy/severity.yaml covers a documentation error. The listing already contains both checks."
claim: "Line 822 assigns one purpose to the list read on line 56 of prf.v. Line 57 uses its length and line 58 tests membership."
targets: ["SPC-libshrincs-ssprove-tutorial"]
assumptions: ["Read the tutorial and its included source at the same revision."]
evidence: "Compare lines 815–822 of the tutorial with lines 56–58 of the file included at line 815. Both checks refer to ms."
evidence_receipts:
  - claim: "The tutorial includes prf.v and then limits the stated purpose of the list to checking distinctness."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Text comparison only. The implementation is unchanged."
finder_confidence: 0.99
prior_art: "GRV-044695 covers the later output step. GRV-070632 checks a separate part of the tutorial. This comparison concerns the word solely at line 822."
pins:
  - pin: "PIN-R4-libshrincs-tutorial"
    path: "docs/SSPROVE_SECURITY_REVIEW.tex"
    blob: "e376b52e7f95da4ca0ece51b1f9a1734f76f6dad"
    lines: "810-822"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.tex#L810-L822"
links:
  - type: "about"
    target: "SPC-libshrincs-ssprove-tutorial"
  - type: "cites"
    target: "GRV-044695"
  - type: "cites"
    target: "GRV-070632"
follow_ups: []
---

## What the text says

At line 819 the tutorial describes a limit of q distinct inputs. At line 822 it says the list read on line 56 serves only to enforce the distinct-input condition on line 58.

## The issue

This is a wording error in the tutorial. The listing uses the same list twice. Line 57 compares its length with q. Line 58 checks whether the current input is already present.

## Does it matter

A reader following the second sentence could miss where the query count comes from. Both checks are already present in the listing.

## What would fix it

Replace the sentence at line 822 with “Line 56 reads the previous inputs. Line 57 checks that their number is below q, and line 58 checks that the next input is new.”

## Words I introduce

None.

## Source comparison

The inclusion at line 815 names [proof/ssprove/lib/games/prf.v](https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/proof/ssprove/lib/games/prf.v#L56-L62) (blob `f36fbb2288bffc73dff50e96a668f5e8b29f68f2`). Follow the local name `ms` from its binding on line 56 to the length expression on line 57 and the membership expression on line 58. The comment on lines 59–61 also lists both purposes. Line 819 can stand unchanged.

GRV-044695 covers the later output step. GRV-070632 checks a separate part of the tutorial. This comparison concerns the word solely at line 822.
