---
id: "FND-139302"
type: "finding"
title: "Null-result record truncates p521_modinv32_normalize_30 mid-function at blank line 84"
summary: "GRV-087170 pins p521_modinv32_normalize_30 to modinv32_impl.h:59-84, ending on a blank line and omitting lines 85-105 (both carry loops, second modulus add, output store, stack wipe, and postconditions), and pins modinv32_var at 467-493, clipping its closing brace at line 494."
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
task: "TASK-104901"
lease: "LSE-156653"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Purely archival audit-record discrepancy: GRV-087170 truncates its primary pin of p521_modinv32_normalize_30 at blank line 84 (omitting 21 lines of the function body through line 105) and clips line 494 of p521_modinv32_var, with no runtime code defect."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
prior_art: "Checked prior merged findings on COD-ext-libsecp521r1-field-safegcd (FND-107468) and open pull requests; none report these mid-function pin truncations in GRV-087170."
claim: "graveyard/GRV-087170.md pins p521_modinv32_normalize_30 to p521/src/modinv32_impl.h:59-84, stopping on blank line 84 and truncating the remaining 21 lines of the function (lines 85-105), and pins p521_modinv32_var shrink and call to lines 467-493, clipping its closing brace at line 494."
assumptions:
  - "All source citations in GRV-087170 refer to rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - "Line numbers in p521/src/modinv32_impl.h are measured directly from blob c12dd1872493b669593e0f4769da8660484751cf."
evidence: "Direct inspection of graveyard/GRV-087170.md lines 56-73 against p521/src/modinv32_impl.h lines 59-105 and 467-494."
finder_confidence: 0.99
evidence_receipts:
  - claim: "In p521/src/modinv32_impl.h, p521_modinv32_normalize_30 spans lines 59-105; line 84 is blank, and lines 85-105 contain two carry-propagation loops, the second conditional modulus addition, output writeback, secp256k1_memclear_explicit, and VERIFY postconditions."
    method: "source"
    pin_index: 0
    result: "supports"
    limitations: "Static line-by-line inspection of commit-pinned source."
  - claim: "In p521/src/modinv32_impl.h, p521_modinv32_var closes at line 494, one line past the 467-493 span cited in GRV-087170."
    method: "source"
    pin_index: 1
    result: "supports"
    limitations: "Static line-by-line inspection of commit-pinned source."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "59-105"
    symbol: "p521_modinv32_normalize_30 (full definition; blank L84, body continues L85-105)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L59-L105"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv32_impl.h"
    blob: "c12dd1872493b669593e0f4769da8660484751cf"
    lines: "467-494"
    symbol: "p521_modinv32_var shrink, normalize_30 call, and closing brace at L494"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv32_impl.h#L467-L494"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-087170"
    note: "Target null-result record whose primary pin of p521_modinv32_normalize_30 truncates at blank line 84, omitting lines 85-105."
  - type: "cites"
    target: "FND-107468"
    note: "Prior merged finding on COD-ext-libsecp521r1-field-safegcd."
follow_ups:
  - title: "Audit p521_modinv32_normalize_30 carry loops at modinv32_impl.h:85-105"
    question: "In p521/src/modinv32_impl.h lines 85-105, verify that both carry-propagation loops, the second conditional modulus add at lines 90-91, and final limb mask checks keep all 18 limbs in [0, M30] without int32_t overflow."
    why: "Covers the 21 lines of p521_modinv32_normalize_30 omitted by GRV-087170's truncated pin."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit p521_modinv32_normalize_30 stack wipe at modinv32_impl.h:102"
    question: "In p521/src/modinv32_impl.h line 102, verify whether secp256k1_memclear_explicit(v, sizeof(v)) leaves any other secret-dependent local (cond_add, cond_negate, vcond_negate) uncleared on the stack."
    why: "Checks constant-time stack hygiene in the portion of p521_modinv32_normalize_30 omitted by GRV-087170."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The null-result record auditing the `sign` bit-31 contract of `p521_modinv32_normalize_30` cites `p521/src/modinv32_impl.h` lines 59 to 84 for `p521_modinv32_normalize_30`, and cites `p521/src/modinv32_impl.h` lines 467 to 493 for the length-shrink and normalization tail of `p521_modinv32_var`.

## The issue

This discrepancy concerns truncated source line citations in that review record rather than a defect in SHRINCS or `libsecp521r1`. In `p521/src/modinv32_impl.h`, `p521_modinv32_normalize_30` runs from line 59 through line 105. Ending at line 84 lands on an empty line right after the conditional negation loop and drops the remaining 21 lines of the function: both carry-propagation loops, the second conditional modulus addition, the output writeback, the explicit stack clear, and the postcondition checks. In addition, `p521_modinv32_var` closes at line 494, one line past the cited 467 to 493 span.

## Does it matter

Informational only. The record's conclusion on the sign parameter passed by the two internal callers holds, but truncating the primary function citation in half drops the normalization steps that consume the negated limbs.

## What would fix it

Extend the `p521_modinv32_normalize_30` citation in `p521/src/modinv32_impl.h` from lines 59 to 84 to lines 59 to 105, and extend the `p521_modinv32_var` tail citation from lines 467 to 493 to lines 467 to 494.

## Words I introduce

None.

## Detailed technical verification

At `rbitcoin-org/libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/modinv32_impl.h` (blob `c12dd1872493b669593e0f4769da8660484751cf`) contains:

1. **`p521_modinv32_normalize_30` spans lines 59–105, not 59–84:** `GRV-087170` `pins[0]` (lines 56–61) cites `lines: "59-84"`. Line 83 is the conditional negation loop `for (i = 0; i < P521_MODINV32_LIMBS; ++i) v[i] = (v[i] ^ cond_negate) - cond_negate;` and **line 84 is blank**. The remaining 21 lines of `p521_modinv32_normalize_30` are:
   - Lines `85–88`: first 30-bit carry-propagation loop (`v[i + 1] += v[i] >> 30; v[i] &= M30;`)
   - Lines `90–91`: second conditional modulus addition (`cond_add = v[P521_MODINV32_LIMBS - 1] >> 31; ...`)
   - Lines `93–96`: second 30-bit carry-propagation loop
   - Lines `98–101`: writeback to `r->v[i]` and `VERIFY_CHECK(v[i] >> 30 == 0)`
   - Line `102`: `secp256k1_memclear_explicit(v, sizeof(v));`
   - Lines `103–104`: postcondition `VERIFY_CHECK`s (`0 <= r < modulus`)
   - Line `105`: closing brace `}`
2. **`p521_modinv32_var` tail closes at line 494, not 493:** `GRV-087170` `pins[2]` (lines 68–73) cites `lines: "467-493"` (`L493` is `*x = d;`), clipping the closing brace `}` at **line 494**.

No upstream code was compiled or executed.
