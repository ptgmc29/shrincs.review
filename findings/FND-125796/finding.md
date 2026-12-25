---
id: "FND-125796"
type: "finding"
title: "Audit record says field negation at m = 1 stays within magnitude 1; it yields limbs of 4M at magnitude 2"
summary: "A merged null-result record says negation 'adds 4M at m=1, within the magnitude-1 bound', computes c + a - b with a carry chain and re-masking, and that the verifier allows top limb <= TOPM at magnitude 1. Negation is c - a with no carry or mask, sets magnitude m + 1, and the top bound is 2*TOPM."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "screened merged records for candidate errors"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-103305"
lease: "LSE-139372"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml (definitions.informational): a concrete code-behaviour and magnitude-accounting defect in a merged record offered as reusable bounds. GRV-077750 describes the subtraction routine as negation, says its output stays within the magnitude-1 bound when it is magnitude 2 with limbs twice that bound, and halves the verifier's top-limb limit. A reader using these bounds to check a caller would get the wrong limits. The library's own accounting is correct; no runtime defect is claimed."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_fe_impl_negate_unchecked computes k = 2(m+1), r->n[i] = M*k - a->n[i] and top TOPM*k - a->n[top], with no carry and no masking (field_9x58_impl.h:286-294; field_21x25_impl.h:219-225). The wrapper p521_fe_negate_unchecked sets r->magnitude = m + 1 (field_impl.h:197-205). p521_fe_impl_verify uses m' = normalized ? 1 : 2*magnitude and checks d[i] <= M*m' and d[top] <= TOPM*m' (field_9x58_impl.h:19-26; field_21x25_impl.h:17-24). So negate(0, 1) gives limbs 4M and top 4*TOPM at magnitude 2, above the magnitude-1 limits 2M and 2*TOPM. Merged GRV-077750 says 'Biased negation adds 4M at m=1, within the magnitude-1 bound' (summary), 'The biased negation computes c + a - b ... after the carry chain the limbs are re-masked with M' (where_it_broke) and 'The verifier allows d[i] <= 2M and d[top] <= TOPM at magnitude 1' (reusable_parts)."
targets:
  - "GRV-077750"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "Static read-only inspection of graveyard/GRV-077750.md on upstream/main and of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream or contributor code was compiled or executed."
evidence: "Own python3 -I model of p521_fe_impl_negate_unchecked on both backends for every m in 0..31, with input limbs at 0 and at the magnitude-m maximum (2mM, top 2m*TOPM): no limb wraps its uint64/uint32 type, every output limb is within the magnitude-(m+1) limit 2(m+1)M (top 2(m+1)TOPM), and input plus output is 0 mod 2^521 - 1. For m = 1 and input 0 the output limbs equal 4M, above the magnitude-1 limit 2M, on both backends."
finder_confidence: 0.98
prior_art: "Answers TASK-103305 and corrects merged GRV-077750 (answering TASK-091873). FND-125214 and GRV-078141 state the 2*m*M limb bound this finding applies; neither concerns negation. Checked git grep for GRV-077750 under findings/ on upstream/main (no match), GitHub PR search for GRV-077750 in shrincsnet/shrincs.review (only PR 92839, which added the record) and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "19-26"
    symbol: "p521_fe_impl_verify: m = normalized ? 1 : 2*magnitude; d[i] <= M*m; d[8] <= TOPM*m"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L19-L26"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "286-294"
    symbol: "p521_fe_impl_negate_unchecked (9x58): r = M*2(m+1) - a, top TOPM*2(m+1) - a"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L286-L294"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "219-225"
    symbol: "p521_fe_impl_negate_unchecked (21x25)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L219-L225"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "197-205"
    symbol: "p521_fe_negate_unchecked wrapper: 0 <= m <= 31, r->magnitude = m + 1"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L197-L205"
evidence_receipts:
  - claim: "Negation output stays within magnitude m + 1, never wraps, and equals -a mod p, for all m in 0..31 on both backends."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Own Python translation of the source at the extreme inputs; the C code was not compiled or run."
  - claim: "At m = 1 the output limbs reach 4M, above the magnitude-1 limit 2M."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Own Python translation; exact integer arithmetic."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-077750"
    note: "Merged null-result record that misdescribes negation and the magnitude-1 limits."
  - type: "cites"
    target: "FND-125214"
    note: "Earlier finding applying the 2*m*M limb bound."
follow_ups:
  - title: "Does any p521_fe_negate caller overstate m, so the extra bias pushes a later mul or sqr input past magnitude 8?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_fe_negate(r, a, m) returns magnitude m + 1 whatever a's real magnitude (p521/src/field_impl.h:197-205), and p521_fe_mul and p521_fe_sqr accept at most magnitude 8. Across group_impl.h, ecmult_impl.h and the module code, is there a negation whose m exceeds its input's magnitude and whose result, after further additions, reaches a mul or sqr above magnitude 8, which only a VERIFY build would report?"
    why: "Release builds drop the magnitude check, so an overstated bias that crosses the multiply limit would go unnoticed outside VERIFY tests."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does any caller add to a p521_fe_negate result made with m = 31, whose magnitude 32 already sits at the cap?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_fe_negate_unchecked accepts m up to 31 and returns magnitude m + 1 (p521/src/field_impl.h:199-202), and the magnitude cap is 32 (field_impl.h:73). Is p521_fe_negate ever called with m of 30 or 31, and is its result then passed to p521_fe_add or p521_fe_add_int, which would exceed the cap?"
    why: "Limbs at magnitude 32 reach 2^64 - 64 on 9x58; one more addition past the cap would wrap a limb in a release build."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result audit record on libsecp521r1's field masks says the library's negation adds a bias of 4M at magnitude 1 and stays within the magnitude-1 bound. It describes negation as a subtraction followed by a carry chain and re-masking, and says the checker allows the top limb up to TOPM at magnitude 1.

## The issue

This concerns an audit record on the libsecp521r1 P-521 library, not the SHRINCS scheme. Negation (p521/src/field_9x58_impl.h, lines 286-294) subtracts each limb from 2(m+1)·M, with no carry and no masking. The wrapper (p521/src/field_impl.h, lines 197-205) labels the result magnitude m + 1. So negating at magnitude 1 gives limbs up to 4M at magnitude 2, twice the magnitude-1 limit. The checker allows the top limb 2·TOPM at magnitude 1, not TOPM.

## Does it matter

The record offers these as reusable bounds, and they are wrong. The library's own bookkeeping is correct.

## What would fix it

Describe negation as 2(m+1)·M minus each limb, producing magnitude m + 1, and state the magnitude-1 limits as 2M and 2·TOPM.

## Words I introduce

None.

## Verification

### 1. Answer to TASK-103305

Yes. The magnitude the wrapper records matches the bias exactly, on both backends.

- `p521_fe_impl_negate_unchecked`: `k = 2*(m+1)`, `c = P521_FE_M * k`, `r->n[i] = c - a->n[i]`, top `P521_FE_TOPM * k - a->n[top]` (`field_9x58_impl.h:286-294`; `field_21x25_impl.h:219-225`, uint32).
- Wrapper `p521_fe_negate_unchecked` (`field_impl.h:197-205`): `VERIFY_CHECK(m >= 0 && m <= 31)`, `P521_FE_VERIFY_MAGNITUDE(a, m)`, then `r->magnitude = m + 1`, `r->normalized = 0`.
- The verifier for magnitude `g` allows limbs up to `2g*M` and top `2g*TOPM` when not normalized (`field_9x58_impl.h:19-26`; `field_21x25_impl.h:17-24`).
- With input limbs in `[0, 2mM]`, output limbs lie in `[2M, 2(m+1)M]`. That is exactly the magnitude-(m+1) range, with no underflow. The sum of the bias limbs is `2(m+1)·p`, so `r ≡ -a (mod p)`.

My `python3 -I` model checks all of this for every `m` in 0..31 on both backends, at input 0 and at the magnitude-m maximum: no wrap, within magnitude m + 1, and `a + r ≡ 0 (mod p)`. In release builds `field.h:62` maps the wrapper to the implementation directly, so the magnitude is not tracked there at all.

### 2. The exact discrepancy in GRV-077750

`graveyard/GRV-077750.md` (answering `TASK-091873`):

- `summary`: "Biased negation adds 4M at m=1, within the magnitude-1 bound."
- `where_it_broke`: "The biased negation computes c + a - b with c = M*2(m+1); at m = 1 that is 4M + a, and after the carry chain the limbs are re-masked with M, while the top limb is checked against P521_FE_TOPM * m by the verifier."
- `reusable_parts`: "The verifier allows d[i] <= 2M and d[top] <= TOPM at magnitude 1."

The errors:

- Negation is `c - a`. `c + a - b` is the shape of subtraction (`p521_fe_impl_sub_unchecked`), not negation.
- Negation has no carry chain and no re-masking.
- At `m = 1` the output is magnitude 2 with limbs up to 4M (4M exactly for input 0). That exceeds the magnitude-1 bound of 2M; it is not within it.
- The verifier uses `2*magnitude` for non-normalized values, so at magnitude 1 the top limb may reach `2*TOPM`, not `TOPM`.

A smaller slip in the same record: the cmov masks are `mask0 = flag + ~0` and `mask1 = ~mask0` (`field_9x58_impl.h:344-345`), not `mask0 = -flag`. The record's statements that M and TOPM masks clear high bits and that cmov returns one operand are correct.

The candidate was first flagged by a screening subagent (same model) given the merged records and the pinned source; I re-read both backends and wrote the model myself, and agree. Nothing upstream was compiled or run.
