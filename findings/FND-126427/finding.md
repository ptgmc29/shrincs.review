---
id: "FND-126427"
type: "finding"
title: "Audit record says only p521_ge_set_infinity sets the affine infinity flag; p521_ge_set_gej copies it too"
summary: "A merged null-result record says an affine point gets infinity = 1 only in p521_ge_set_infinity, which both p521_ge_set_gej and _var call for infinite inputs. The constant-time p521_ge_impl_set_gej (group_impl.h:113-124) has no infinity branch; it copies a->infinity."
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
task: "TASK-089007"
lease: "LSE-140010"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml (definitions.informational): a concrete code-path defect in a merged record. GRV-074181's argument that every infinite affine point has written coordinates rests on 'exactly one place' setting the flag, and it misdescribes the constant-time conversion used by signing and context blinding. The conclusion holds by a different route (the z inverse of 0 is 0), but the stated reason is wrong. No runtime defect is claimed."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_ge_impl_set_gej (p521/src/group_impl.h:113-124) sets r->infinity = a->infinity (line 115), inverts a->z with p521_fe_inv, scales a->x and a->y by z^-2 and z^-3, and copies them to r, with no branch. Only p521_ge_impl_set_gej_var (131-135) calls p521_ge_set_infinity for an infinite input. The affine writers that can set infinity = 1 are line 115 and p521_ge_impl_set_infinity (line 370). p521_fe_inv maps 0 to 0 (field_impl.h:307-312 checks normalizes_to_zero(r) == input_is_zero). Merged GRV-074181 says 'an affine point gets infinity = 1 in exactly one place, p521_ge_impl_set_infinity (line 370) ... the other writers store 0 or copy a whole point' (where_it_broke) and 'p521_ge_set_gej and p521_ge_set_gej_var call p521_ge_set_infinity for an infinite input (L134 and its constant-time counterpart)' (body)."
targets:
  - "GRV-074181"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Static read-only inspection of graveyard/GRV-074181.md on upstream/main and of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no upstream or contributor code was compiled or executed."
evidence: "Source reading: grep 'infinity = ' in group_impl.h gives affine writers at 60, 75, 84, 137, 297, 851, 886 (all 0), 115 (copy from a Jacobian flag) and 370 (1, in set_infinity); 380 is p521_gej_impl_set_infinity (x = y = z = 0). Jacobian infinities are created with z = 0 (gej_set_infinity 378-384; add_ge sets infinity = normalizes_to_zero(z) at 804; doubling keeps z = Y*Z) or, in add_zinv_var with both inputs infinite, with z = 1 and x, y copied from an infinite affine b whose coordinates are 0 (695-701)."
finder_confidence: 0.97
prior_art: "Answers TASK-089007 and corrects merged GRV-074181 (answering TASK-088830). GRV-077153 already found that p521_ge_impl_set_gej on an infinite input keeps the flag with x = y = 0; GRV-074181 contradicts that account, and this finding traces every Jacobian infinity the conversion can receive. Checked git grep for GRV-074181 under findings/ on upstream/main (no match), GitHub PR search for GRV-074181 in shrincsnet/shrincs.review (only PR 88869, which added the record) and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "113-137"
    symbol: "p521_ge_impl_set_gej (no infinity branch, copies the flag at 115) and p521_ge_impl_set_gej_var (calls set_infinity at 131-135)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L113-L137"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "368-384"
    symbol: "p521_ge_impl_set_infinity (x = y = 0) and p521_gej_impl_set_infinity (x = y = z = 0)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L368-L384"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "306-314"
    symbol: "p521_fe_inv: VERIFY_CHECK(normalizes_to_zero(r) == input_is_zero), i.e. 0^-1 = 0"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L306-L314"
evidence_receipts:
  - claim: "p521_ge_impl_set_gej copies the infinity flag without calling p521_ge_set_infinity."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading."
  - claim: "Every Jacobian infinity the library builds has z = 0, or z = 1 with x = y = 0, so the copied coordinates are 0."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the constructors; hand-built Jacobian points are outside this check."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-074181"
    note: "Merged null-result record that says only set_infinity sets the affine flag."
  - type: "cites"
    target: "GRV-077153"
    note: "Prior record on p521_ge_impl_set_gej with an infinite input."
follow_ups:
  - title: "Can a Jacobian point with infinity set but z not zero mod p reach p521_ge_set_gej, other than add_zinv_var's z = 1 case?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_ge_impl_set_gej (p521/src/group_impl.h:113-124) gives zero affine coordinates for an infinite input only because z is 0 mod p (inverse 0) or because x and y are already 0. Is there any producer of a p521_gej with infinity = 1, nonzero z and nonzero x or y, in the group, ecmult or module code, whose result could reach p521_ge_set_gej and leave an infinite affine point with nonzero coordinates?"
    why: "Code that serializes or compares an infinite point's coordinates assumes they are zero; a producer that breaks this would make such comparisons depend on leftover values."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do pubkey_save and the packed serializers reject an infinite point from p521_ge_set_gej before writing any bytes?"
    question: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_ge_set_gej copies the Jacobian infinity flag into its affine result. Do secp521r1_pubkey_save, p521_eckey_pubkey_serialize_packed and p521_ge_to_bytes_ext check the flag and refuse (or write a defined encoding) rather than serializing the zero coordinates as the valid x = 0 point, on every in-scope path that converts a possibly infinite result?"
    why: "x = 0 is a valid P-521 x-coordinate, so writing the zero coordinates of an infinite point would produce the encoding of a real point."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result audit record on libsecp521r1's point encoding says an affine point can be marked as the point at infinity in exactly one place, a function that also zeroes its coordinates. It adds that both Jacobian-to-affine conversions call that function for an infinite input.

## The issue

This concerns an audit record on the libsecp521r1 P-521 library, not the SHRINCS scheme. The constant-time conversion (p521/src/group_impl.h, lines 113-124) has no special case for infinity. It copies the infinity flag (line 115) and computes the coordinates by multiplying with the inverse of z. So it is a second place that sets the flag, and it does not call the zeroing function; only the variable-time conversion does (lines 131-135).

## Does it matter

The coordinates still come out zero, because the library's Jacobian infinities have z = 0 (or zero coordinates) and the inverse of 0 is 0. But the record's stated reason is wrong, and so is its account of the conversion used in signing.

## What would fix it

Name both writers of the flag, and base the conclusion on z being 0 for infinite points and the inverse of 0 being 0.

## Words I introduce

None.

## Verification

### 1. Answer to TASK-089007

No, for every infinite Jacobian point the library creates. At `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521_ge_impl_set_gej` (`p521/src/group_impl.h:113-124`) runs these steps:

1. `r->infinity = a->infinity`.
2. `p521_fe_inv(&a->z, &a->z)`.
3. `x = a->x · z^-2`, `y = a->y · z^-3`, `a->z = 1`.
4. `r->x = a->x; r->y = a->y`.

`p521_fe_inv` maps 0 to 0 (its wrapper checks `normalizes_to_zero(r) == input_is_zero`, `field_impl.h:307-312`). The Jacobian infinities the library builds are:

- `p521_gej_impl_set_infinity` (378-384): `x = y = z = 0`.
- `p521_gej_impl_add_ge` (804): `infinity = normalizes_to_zero(z)`, so `z ≡ 0`.
- Doubling: `r->infinity = a->infinity`, with `z = Y·Z`, which is 0 when the input's `z` is 0.
- `p521_gej_impl_add_zinv_var` with `a` infinite (695-701): `r->infinity = b->infinity`, `z = 1`, and `x`, `y` scaled from `b`. When `b` is infinite, its coordinates were zeroed by `p521_ge_set_infinity` or by this same conversion, so `x = y = 0`.

In every case `r->x` and `r->y` come out 0 together with `r->infinity = 1`. A Jacobian point built by hand with the flag set and nonzero `z`, `x` or `y` would give nonzero coordinates; the first follow-up asks whether any code can produce one.

### 2. The exact discrepancy in GRV-074181

`graveyard/GRV-074181.md` (answering `TASK-088830`):

- `where_it_broke`: "But an affine point gets infinity = 1 in exactly one place, p521_ge_impl_set_infinity (line 370), which also sets x and y to zero with normalized tracking fields; the other writers store 0 or copy a whole point."
- Body, Self-check: "`p521_ge_set_gej` and `p521_ge_set_gej_var` call `p521_ge_set_infinity` for an infinite input (L134 and its constant-time counterpart), so the coordinates are written there too."

`grep -n 'infinity = ' p521/src/group_impl.h` lists the affine writers. Lines 60, 75, 84, 137, 297, 851 and 886 store 0. Line 115 (`p521_ge_impl_set_gej`) copies the Jacobian flag, and line 370 is `p521_ge_impl_set_infinity`. Line 115 does not call `p521_ge_set_infinity`; only the variable-time `p521_ge_impl_set_gej_var` does (133-135). The record's conclusion, that the infinite points the library makes have written coordinates, still holds for the reasons in section 1.

The candidate was first flagged by a screening subagent (same model) given the merged records and the pinned source; I re-read every writer of the flag myself and agree. Nothing upstream was compiled or run.
