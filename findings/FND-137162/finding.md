---
id: "FND-137162"
type: "finding"
title: "ecmult_impl.h defines p521_ecmult_wnaf_i8 and p521_ecmult_wnaf_g, not p521_ecmult_wnaf"
summary: "A merged null-result record cites nonexistent function p521_ecmult_wnaf four times across its metadata, evidence receipt, and analysis for p521/src/ecmult_impl.h. The pinned header instead defines p521_ecmult_wnaf_i8 (L172) and p521_ecmult_wnaf_g (L174)."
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
task: "TASK-107774"
lease: "LSE-153267"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational: purely a factual symbol-naming discrepancy in a merged audit record; the underlying wNAF recoding and zero-slot skip guards in libsecp521r1 are unaffected."
claim: "The audited null-result record repeatedly names nonexistent function p521_ecmult_wnaf in what_was_tried, evidence_receipts, body analysis, and reusable_parts, whereas p521/src/ecmult_impl.h defines no p521_ecmult_wnaf symbol and instead instantiates p521_ecmult_wnaf_i8 (line 172) and p521_ecmult_wnaf_g (line 174) via P521_DEFINE_ECMULT_WNAF."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "GRV-085651"
assumptions:
  - "Pinned upstream commits PIN-EXT-ext-libsecp521r1 (5576d1da62415864b2046e0e208ad63f89d95258) and PIN-R4-net-node (d8b78453361927175ce9c3c4465bd9294659f26a) are authoritative."
evidence: "Direct line-by-line read of pinned blobs and merged records on upstream/main; inline citations and verification included below."
finder_confidence: 0.99
prior_art: "Prior target record FND-108185 covers libsecp521r1 scalar/group ecmult; this finding differs by documenting nonexistent symbol p521_ecmult_wnaf cited four times in merged record GRV-085651. Checked merged findings/, open PRs, and MCP duplicate_check."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "134-175"
    symbol: "P521_DEFINE_ECMULT_WNAF, p521_ecmult_wnaf_i8, p521_ecmult_wnaf_g"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L134-L175"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "207-233"
    symbol: "p521_ecmult"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L207-L233"
evidence_receipts:
  - claim: "p521/src/ecmult_impl.h lines 134-174 define macro P521_DEFINE_ECMULT_WNAF and instantiate p521_ecmult_wnaf_i8 (L172) and p521_ecmult_wnaf_g (L174); no symbol named p521_ecmult_wnaf exists anywhere in p521/."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only inspection and full-tree grep of pinned blob 013586ad at commit 5576d1da; no upstream code executed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-085651"
  - type: "cites"
    target: "FND-108185"
follow_ups:
  - title: "Verify p521_ecmult_wnaf_g element width widening when WINDOW_G exceeds 16"
    question: "In p521/src/ecmult_impl.h lines 121-129 and 173-174, when WINDOW_G is configured between 17 and 24 so p521_wnaf_g_t widens to int32_t, do all signed digits stay strictly within int32_t without shift overflow in P521_DEFINE_ECMULT_WNAF line 162?"
    why: "Checks the non-default wide-window typedef branch of p521_ecmult_wnaf_g for signed shift safety on 32-bit int platforms."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Check p521_ecmult_wnaf_i8 carry check on zero scalar input"
    question: "In p521/src/ecmult_impl.h lines 135-169, if p521_ecmult_wnaf_i8 or p521_ecmult_wnaf_g is called with a zero scalar, does it return 0 with carry == 0 and leave the output buffer all zeros?"
    why: "Confirms the boundary return value last_set_bit + 1 equals 0 when no bit is set, independent of caller zero-scalar guards."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

In its audit summary, third evidence receipt, main body, and reusable parts section, the merged null-result record repeatedly cites a function named `p521_ecmult_wnaf` in `p521/src/ecmult_impl.h` (lines 97-255) as the wNAF recoder evaluated for window widths 6 and 15.

## The issue

This finding is about a factual discrepancy in a merged audit record for `libsecp521r1`, not a bug in the SHRINCS scheme or in `libsecp521r1`. No function named `p521_ecmult_wnaf` exists anywhere in `libsecp521r1`. Instead, `p521/src/ecmult_impl.h` defines a generator macro `P521_DEFINE_ECMULT_WNAF` at lines 134 to 169 and instantiates two distinct typed functions: `p521_ecmult_wnaf_i8` at line 172 (for `WINDOW_A` up to 6, returning `signed char` digits) and `p521_ecmult_wnaf_g` at line 174 (for `WINDOW_G`, returning `p521_wnaf_g_t` digits). In `p521_ecmult`, line 208 calls `p521_ecmult_wnaf_i8` and lines 222, 223, and 230 call `p521_ecmult_wnaf_g`.

## Does it matter

The underlying zero-slot counts and skip-guard conclusions still hold, so there is no code defect in the implementation. Naming a nonexistent symbol breaks symbol lookup against `p521/src/ecmult_impl.h` and obscures the split between the 8-bit `WINDOW_A` recoder and the wider `WINDOW_G` recoder.

## What would fix it

Replace `p521_ecmult_wnaf` across the record's metadata, evidence receipt, body, and reusable notes with `p521_ecmult_wnaf_i8` (width 6) and `p521_ecmult_wnaf_g` (width 15), referencing their macro definition at lines 134 to 174.

## Words I introduce

None.

## Detailed verification

Direct inspection of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` against `graveyard/GRV-085651.md`:

1. **Four occurrences of nonexistent `p521_ecmult_wnaf` in `graveyard/GRV-085651.md`:**
   - Line 23 (`what_was_tried`): *"audited `p521_ecmult_gen` (`ecmult_gen_impl.h`), `p521_ecmult_const` (`ecmult_const_impl.h`), and `p521_ecmult_wnaf` (`ecmult_impl.h`)"*.
   - Line 62 (`evidence_receipts[2]`): *"`p521_ecmult_wnaf` (w=6, 15) produces 440/473 (hardened) and 439/476 (combined.s) zero slots"*.
   - Line 114 (body): *"`p521_ecmult` / `p521_ecmult_wnaf` (`p521/src/ecmult_impl.h:97-255`, blob `013586ad`)"*.
   - Line 128 (`Reusable parts`): *"verifiers for `p521_ecmult_gen` (`11x6x8`), `p521_ecmult_const` (`105x5`), and `p521_ecmult_wnaf` (`w = 6, 15`)"*.
2. **Actual definitions in `p521/src/ecmult_impl.h` (blob `013586ad1456fa80b01f699955f872480ee61c04`):**
   - Lines 134-169 define `#define P521_DEFINE_ECMULT_WNAF(fn_name, elem_t, max_w)`.
   - Line 172 instantiates `P521_DEFINE_ECMULT_WNAF(p521_ecmult_wnaf_i8, signed char, 6)`.
   - Line 174 instantiates `P521_DEFINE_ECMULT_WNAF(p521_ecmult_wnaf_g, p521_wnaf_g_t, P521_WNAF_G_MAX_W)`.
   - A full-tree search for exact word `p521_ecmult_wnaf` under `p521/` returns zero matches.
