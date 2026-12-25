---
id: "FND-138914"
type: "finding"
title: "Archived divsteps_62_var termination audit misplaces loop lines 219/229/231 and truncates modinv64_var"
summary: "In graveyard/GRV-074941.md, body lines 89-91 cite i=62 at L220 (blank; actual L219), i-=zeros at L228 (actually eta-=zeros; i-=zeros is L229), and break at L230 (comment; actual L231), while pins truncate divsteps_62_var at L283 (ends L285) and modinv64_var at L603 (ends L610)."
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
task: "TASK-107260"
lease: "LSE-155622"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Purely archival line-citation and pin-range discrepancy in a merged null-result record: five misstated line numbers in the core termination proof and truncated function spans misdirect reviewers without affecting libsecp521r1 runtime behavior."
claim: "graveyard/GRV-074941.md misplaces three core loop statements of p521_modinv64_divsteps_62_var (citing L220/L228/L230 instead of L219/L229/L231 in p521/src/modinv64_impl.h) and truncates both pins and frontmatter spans for divsteps_62_var (214-283 vs 214-285) and modinv64_var (537-603 vs 537-610)."
assumptions:
  - "Evaluated strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and merged graveyard/GRV-074941.md on upstream/main."
evidence: "Static line-by-line inspection of p521/src/modinv64_impl.h (blob b86d096474e36aac0f0ac0b19f8201af70af7ffb) lines 214-285 and 537-610 compared against graveyard/GRV-074941.md lines 25, 34, 40, and 88-92."
finder_confidence: 0.99
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "COD-ext-libsecp521r1-field-safegcd"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "214-232"
    symbol: "p521_modinv64_divsteps_62_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L214-L232"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "601-610"
    symbol: "p521_modinv64_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L601-L610"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-074941"
    note: "Subject archived null-result record with misplaced lines 220/228/230 and truncated modinv64_impl.h spans 214-283 and 537-603."
  - type: "cites"
    target: "FND-107468"
    note: "Prior merged finding on COD-ext-libsecp521r1-field-safegcd."
  - type: "cites"
    target: "FND-108185"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult."
prior_art: "Checked prior merged findings on COD-ext-libsecp521r1-field-safegcd (including FND-107468) and COD-ext-libsecp521r1-scalar-group-ecmult (including FND-108185) and open pull requests; none report the misplaced line citations and truncated modinv64_impl.h spans in GRV-074941."
evidence_receipts:
  - claim: "In p521/src/modinv64_impl.h, i = 62 is at L219 (L220 is blank), i -= zeros is at L229 (L228 is eta -= zeros), if (i == 0) break is at L231 (L230 is a comment), and divsteps_62_var ends at L285."
    method: "source"
    pin_index: 0
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
  - claim: "In p521/src/modinv64_impl.h, p521_modinv64_var ends at L610 (VERIFY_CHECK ends L605; normalize and *x = d close at L608-610), not L603."
    method: "source"
    pin_index: 1
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
follow_ups:
  - title: "Audit p521_modinv64_divsteps_62_var sentinel shift UINT64_MAX << i for i in 1..62 at modinv64_impl.h:219-231"
    question: "In p521/src/modinv64_impl.h lines 219-231, verify that i starts at 62 (line 219), decrements by zeros at line 229, and exits at line 231 before i can reach 0 or 64 in UINT64_MAX << i at line 223."
    why: "Verifies the exact sentinel shift bounds using the true line numbers 219, 223, 229, and 231."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit p521_modinv64_var x == 0 post-loop VERIFY_CHECK and normalization path at modinv64_impl.h:599-610"
    question: "In p521/src/modinv64_impl.h lines 599-610, verify that when x == 0 enters p521_modinv64_var, d remains 0 and p521_modinv64_normalize_62(&d, f.v[len - 1], modinfo) writes 0 to *x without negative wraparound."
    why: "Covers the x == 0 post-loop check and output normalization at lines 601-610 omitted by the truncated 537-603 citation."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived null-result audit of `p521_modinv64_divsteps_62_var` termination in `libsecp521r1` states in its proof that `i` starts at 62 on line 220, decreases only by `zeros` on line 228, and breaks when `i == 0` on line 230 of `p521/src/modinv64_impl.h`. Its source ranges also cite `p521_modinv64_divsteps_62_var` as lines 214-283 and `p521_modinv64_var` as lines 537-603.

## The issue

This discrepancy is about an archived `libsecp521r1` review record, not the SHRINCS scheme itself. Five line citations disagree with `p521/src/modinv64_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258`: `int i = 62, limit, zeros;` is on line 219 (line 220 is blank); `i -= zeros;` is on line 229 (line 228 is `eta -= zeros;`); `if (i == 0) break;` is on line 231 (line 230 is a comment); `p521_modinv64_divsteps_62_var` ends at line 285 (`return eta; }`), not 283; and `p521_modinv64_var` ends at line 610, so stopping at 603 splits `VERIFY_CHECK` (lines 601-605) and omits normalization and `*x = d;` (lines 608-610).

## Does it matter

The runtime library code is unaffected, so the impact is informational. However, three consecutive off-by-one citations in the core termination proof point readers at a blank line, the wrong variable update (`eta`), and a comment, while the truncated function ranges drop both return blocks.

## What would fix it

Correct the body citations in the archived record from lines 220, 228, and 230 to lines 219, 229, and 231, and extend the `p521/src/modinv64_impl.h` spans to `214-285` and `537-610`.

## Words I introduce

None.

## Detailed verification

### 1. Exact statements in `graveyard/GRV-074941.md`

- Line 25 (`what_was_tried`): `p521_modinv64_divsteps_62_var and p521_modinv64_var (p521/src/modinv64_impl.h:214-283, 537-603)`
- Lines 34-35 (`pins[0]`): `lines: "214-283"`, `symbol: "p521_modinv64_divsteps_62_var"`
- Lines 40-41 (`pins[1]`): `lines: "537-603"`, `symbol: "p521_modinv64_var"`
- Lines 88-91 (body): ``In `p521_modinv64_divsteps_62_var` (`p521/src/modinv64_impl.h:214-283`), `i` starts at 62 (line 220), decreases only by `zeros` (line 228), and the loop breaks as soon as `i == 0` (line 230)``

### 2. Ground truth in `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`

In `p521/src/modinv64_impl.h` (blob `b86d096474e36aac0f0ac0b19f8201af70af7ffb`, 685 lines):

```c
219:     int i = 62, limit, zeros;
220:
221:     for (;;) {
...
228:         eta -= zeros;
229:         i -= zeros;
230:         /* We're done once we've done 62 divsteps. */
231:         if (i == 0) break;
...
284:     return eta;
285: }
```

And at the end of `p521_modinv64_var`:

```c
601:     VERIFY_CHECK(p521_modinv64_mul_cmp_62(&f, len, &P521_SIGNED62_ONE, -1) == 0 ||
602:                  p521_modinv64_mul_cmp_62(&f, len, &P521_SIGNED62_ONE, 1) == 0 ||
603:                  (p521_modinv64_mul_cmp_62(x, P521_MODINV64_LIMBS, &P521_SIGNED62_ONE, 0) == 0 &&
604:                   p521_modinv64_mul_cmp_62(&d, P521_MODINV64_LIMBS, &P521_SIGNED62_ONE, 0) == 0 &&
605:                   p521_modinv64_mul_cmp_62(&f, len, &modinfo->modulus, 1) == 0));
606:
607:     /* Optionally negate d, normalize to [0,modulus), and return it. */
608:     p521_modinv64_normalize_62(&d, f.v[len - 1], modinfo);
609:     *x = d;
610: }
```

### 3. Reproducible static check

```sh
nl -ba p521/src/modinv64_impl.h | sed -n '219,231p;282,285p;601,610p'
```
