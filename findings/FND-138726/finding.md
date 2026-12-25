---
id: "FND-138726"
type: "finding"
title: "Archived scalar bit-read audit cites nonexistent fixed-window macro p521_wnaf_fixed"
summary: "In graveyard/GRV-086071.md, both follow-ups (lines 89, 95) cite a nonexistent fixed-window macro p521_wnaf_fixed at p521/src/ecmult_impl.h:150-160; lines 134-169 define the variable-time signed-wNAF macro P521_DEFINE_ECMULT_WNAF (p521_ecmult_wnaf_i8, p521_ecmult_wnaf_g)."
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
task: "TASK-108998"
lease: "LSE-155436"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Purely archival metadata and follow-up discrepancy in a merged null-result record: naming a nonexistent fixed-window macro misleads follow-up auditors inspecting variable-time signed-wNAF recoding, without affecting libsecp521r1 runtime behavior."
claim: "graveyard/GRV-086071.md lines 89 and 95 twice cite a nonexistent fixed-window macro p521_wnaf_fixed at p521/src/ecmult_impl.h:150-160, whereas lines 134-169 define the variable-time signed-wNAF macro P521_DEFINE_ECMULT_WNAF (instantiated at lines 172-174 as p521_ecmult_wnaf_i8 and p521_ecmult_wnaf_g)."
assumptions:
  - "Evaluated strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and merged graveyard/GRV-086071.md on upstream/main."
evidence: "Static inspection of p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04) lines 131-175 and full-repository symbol search compared against graveyard/GRV-086071.md lines 88-96."
finder_confidence: 0.99
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "134-174"
    symbol: "P521_DEFINE_ECMULT_WNAF, p521_ecmult_wnaf_i8, p521_ecmult_wnaf_g"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_impl.h#L134-L174"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-086071"
    note: "Subject archived null-result record whose follow-ups cite nonexistent macro p521_wnaf_fixed and describe it as fixed-window recoding."
  - type: "cites"
    target: "FND-108185"
    note: "Prior merged finding on COD-ext-libsecp521r1-scalar-group-ecmult."
prior_art: "Checked prior merged findings on COD-ext-libsecp521r1-scalar-group-ecmult (including FND-108185) and open pull requests; none report the nonexistent p521_wnaf_fixed macro citation in GRV-086071."
evidence_receipts:
  - claim: "p521/src/ecmult_impl.h:134-174 defines variable-time signed-wNAF macro P521_DEFINE_ECMULT_WNAF (p521_ecmult_wnaf_i8, p521_ecmult_wnaf_g) with zero occurrences of p521_wnaf_fixed in the repository."
    method: "source"
    pin_index: 0
    result: "supports"
    limitations: "Static read of commit-pinned source; no upstream code executed."
follow_ups:
  - title: "Audit P521_DEFINE_ECMULT_WNAF scalar_get_bits_var limb bounds near bit 520 for w in 2..24"
    question: "In p521/src/ecmult_impl.h lines 134-169, when p521_ecmult_wnaf_i8 or p521_ecmult_wnaf_g calls p521_scalar_get_bits_var(&s, bit, now) near bit 512..521 with now > 1, does p521_scalar_get_bits_limb32 enforce w + 1 < 9 without reading past d[8]?"
    why: "Replaces the nonexistent p521_wnaf_fixed follow-up with the actual P521_DEFINE_ECMULT_WNAF macro and its two instantiated helpers."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify P521_DEFINE_ECMULT_WNAF carry == 0 termination invariant for half-width and full-width P-521 scalars"
    question: "In p521/src/ecmult_impl.h lines 146-168, does VERIFY_CHECK(carry == 0) always hold for both full-width scalars (len = P521_WNAF_LEN, negated when high) and half-width scalars (len <= 265, unnegated) across all allowed window widths?"
    why: "Confirms the variable-time signed-wNAF termination check holds across both full-width and split-scalar callers."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

An archived null-result audit of `libsecp521r1` scalar bit reads in `gej_mul_simple` refers twice in its follow-up questions to a fixed-window recoding macro named `p521_wnaf_fixed` at `p521/src/ecmult_impl.h`, lines 150-160, asking whether `p521_wnaf_fixed` keeps window reads within the nine-limb scalar array.

## The issue

This discrepancy is about an archived `libsecp521r1` review record, not the SHRINCS scheme itself. No macro or function named `p521_wnaf_fixed` exists anywhere in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`, and lines 150-160 of `p521/src/ecmult_impl.h` do not implement fixed-window recoding. Those lines sit inside the variable-time signed-wNAF generator macro `P521_DEFINE_ECMULT_WNAF` (lines 134-169), instantiated at lines 172-174 as `p521_ecmult_wnaf_i8` and `p521_ecmult_wnaf_g`, which advances bit by bit past bits matching `carry` at lines 152-155 rather than stepping by a fixed window width.

## Does it matter

The runtime library code is unaffected, so the impact is informational. However, naming a nonexistent fixed-window macro misleads follow-up reviewers trying to locate the recoding code or analyze its step pattern and constant-time properties.

## What would fix it

Update both follow-up questions in the archived record to name `P521_DEFINE_ECMULT_WNAF` (and its instantiations `p521_ecmult_wnaf_i8` and `p521_ecmult_wnaf_g`) and describe it accurately as variable-time signed-wNAF recoding rather than fixed-window recoding.

## Words I introduce

None.

## Detailed verification

### 1. Exact statements in `graveyard/GRV-086071.md`

- Line 89 (`follow_ups[0].question`):
  - `"The fixed-window recoding macro p521_wnaf_fixed at p521/src/ecmult_impl.h:150-160 calls p521_scalar_get_bits_var(&s, bit, now) where now = min(w, len - bit), w in [2, max_w], and bit advances by now across [0, len)."`
- Line 95 (`follow_ups[1].question`):
  - `"Enumerate the offsets where w = 8 and count > 1 is requested by p521_wnaf_fixed and confirm the w + 1 < 9 guard forces a single-limb read there instead of an out-of-bounds access."`

### 2. Ground truth in `rbitcoin-org/libsecp521r1@5576d1da62415864b2046e0e208ad63f89d95258`

- Searching the entire pinned repository yields zero occurrences of `p521_wnaf_fixed`.
- `p521/src/ecmult_impl.h` (blob `013586ad1456fa80b01f699955f872480ee61c04`), lines 131-174:
  ```c
  /* Convert a scalar a into width-w signed wNAF of length <= len (variable time).
   * If a >= n/2 (is_high), negates a first for full-width scalars (len >= 522);
   * for half-width scalars (a < 2^261, len <= 265), keeps sign = +1 directly. */
  #define P521_DEFINE_ECMULT_WNAF(fn_name, elem_t, max_w)   static int fn_name(elem_t *wnaf, int len, const p521_scalar *a, int w) {       ...
      while (bit < len) {           int now, word;           if (p521_scalar_get_bits_var(&s, (unsigned int)bit, 1) == (unsigned int)carry) {               bit++;               continue;           }           now = w;           if (now > len - bit) {               now = len - bit;           }           word = (int)p521_scalar_get_bits_var(&s, (unsigned int)bit, (unsigned int)now) + carry;           ...
          bit += now;       }       VERIFY_CHECK(carry == 0);       return last_set_bit + 1;   }

  P521_DEFINE_ECMULT_WNAF(p521_ecmult_wnaf_i8, signed char, 6)
  P521_DEFINE_ECMULT_WNAF(p521_ecmult_wnaf_g, p521_wnaf_g_t, P521_WNAF_G_MAX_W)
  ```
- Because lines 152-155 skip any single bit equal to `carry` via `bit++; continue;`, this is variable-time signed-wNAF recoding, not fixed-window recoding (`wnaf_fixed`).

### 3. Reproducible static check

```sh
git grep -n "p521_wnaf_fixed" p521/
# -> (0 matches)
git grep -n "P521_DEFINE_ECMULT_WNAF" p521/src/ecmult_impl.h
# -> lines 134, 172, 174
```
