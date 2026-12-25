---
id: "FND-123479"
type: "finding"
title: "Null-result record says p521_ge_set_gej normalizes the blinding offset point; its coordinates are not"
summary: "A merged null-result record says p521_ge_set_gej writes the context's ge_offset normalized (magnitude 1, normalized 1). At 5576d1da p521_ge_impl_set_gej ends with two p521_fe_mul calls, which mark the coordinates magnitude 1 but not normalized; nothing in set_gej normalizes them."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "Claude Code"
      role: "record audit against pinned source"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-088826"
lease: "LSE-136192"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. Magnitude 1 is within all bounds, but a reader relying on the record would assume the affine coordinates are canonical and could serialize or compare them without normalizing first."
finder_confidence: 0.96
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-schnorr-nonces-protections"
claim: "GRV-081437 states in its summary 'ge_offset via set_gej (mag=1, normalized=1)', in where_it_broke 'p521_ge_set_gej normalizes ge_offset (magnitude = 1)', and in its body that set_gej 'writes normalized ge_offset'. At 5576d1da, p521_ge_impl_set_gej (group_impl.h L113-124) inverts z, then computes x and y with p521_fe_mul (L119-120) and copies them; the p521_fe_mul wrapper sets magnitude 1 and normalized 0 (field_impl.h L264-265), and neither p521_ge_impl_set_gej nor the p521_ge_set_gej wrapper (L125-129) calls a normalize function."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "Magnitude and normalized are VERIFY-build bookkeeping; the finding concerns what the record states about them and about the coordinates' representation."
evidence: "group_impl.h (blob e4879a33) L113-124: p521_fe_inv(&a->z, &a->z); p521_fe_sqr(&z2, &a->z); p521_fe_mul(&z3, &a->z, &z2); p521_fe_mul(&a->x, &a->x, &z2); p521_fe_mul(&a->y, &a->y, &z3); p521_fe_set_int(&a->z, 1); r->x = a->x; r->y = a->y. L125-129 wrapper: VERIFY checks only. field_impl.h (blob 9f6f1c1b) L264-265 in the p521_fe_mul wrapper: r->magnitude = 1; r->normalized = 0. Call site ecmult_gen_impl.h L161. schnorrsig/main_impl.h L318-320 normalizes check_T.x and .y after p521_ge_set_gej before comparing bytes."
prior_art: "Checked git grep over findings and graveyard for the record ID, PRs, and MCP duplicate_check (no duplicate; nearest unrelated at 0.31). No finding cites the record or corrects the same statement elsewhere. FND-106428 and FND-107482 concern other code on this target."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "113-129"
    symbol: "p521_ge_impl_set_gej and p521_ge_set_gej"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L113-L129"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "256-267"
    symbol: "p521_fe_mul wrapper"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L256-L267"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "316-322"
    symbol: "normalization after p521_ge_set_gej in adaptor_extract"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L316-L322"
evidence_receipts:
  - claim: "p521_ge_impl_set_gej produces x and y with p521_fe_mul and copies them without any normalize call; the wrapper adds only VERIFY checks."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The p521_fe_mul wrapper marks its result magnitude 1 and normalized 0."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "adaptor_extract normalizes the coordinates returned by p521_ge_set_gej before byte comparison, consistent with them not being normalized."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Corroboration from another call site; not a proof by itself."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-schnorr-nonces-protections"
  - type: "cites"
    target: "GRV-081437"
    note: "The record whose normalization statement this finding corrects."
  - type: "cites"
    target: "FND-107482"
    note: "Prior finding on this target about different code."
follow_ups:
  - title: "Does every caller that serializes or byte-compares a p521_ge from p521_ge_set_gej normalize its coordinates first?"
    question: "p521_ge_set_gej (p521/src/group_impl.h L113-129) leaves x and y at magnitude 1 but not normalized. Some callers normalize before using bytes (for example p521/src/modules/schnorrsig/main_impl.h L318-320). Do all callers in the in-scope modules that serialize, hash or byte-compare such a point normalize first, either explicitly or through a serializer that normalizes, such as p521_eckey_pubkey_serialize_packed?"
    why: "A non-normalized coordinate can have two byte encodings; any caller that hashed or compared raw limbs without normalizing would accept or produce non-canonical bytes."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Is the context's ge_offset point ever serialized or hashed without normalizing its coordinates first?"
    question: "p521_ecmult_gen_blind stores ge_offset from p521_ge_set_gej (p521/src/ecmult_gen_impl.h L161), so its coordinates are at magnitude 1 but not normalized. Is ge_offset ever converted to bytes, hashed, compared or stored in a p521_ge_storage in p521/src without a normalize step, or is it used only as an operand of group additions that accept unnormalized coordinates?"
    why: "If ge_offset reached a byte-level consumer directly, the bytes could differ between two equal points. Confirming that it is used only arithmetically closes the question for the blinding state."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged record about the magnitudes used in context blinding says that converting the blinding offset point from projective to affine form writes it normalized, with the normalized mark set.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The conversion function in group_impl.h, lines 113-124, inverts the projective coordinate and computes the affine x and y with field multiplications, then copies them. A field multiplication marks its result as magnitude 1 but not normalized, and the conversion calls no normalize function. So the offset point's coordinates are not normalized.

## Does it matter

The bounds argument still holds, because magnitude 1 is far within limits. The record's statement that the point is normalized is wrong, and a reader relying on it could treat its coordinate bytes as canonical without normalizing them.

## What would fix it

State that the conversion leaves the coordinates at magnitude 1 but not normalized.

## Words I introduce

None.

## Detailed write-up

### The task question

The task asks whether `r->x` and `r->y` produced by `p521_ge_impl_set_gej` (lines 119-123) are guaranteed normalized before
`schnorr/nonce` hashing. At 5576d1da (`p521/src/group_impl.h`, blob `e4879a33`, L113-124) they are not: x and y come from
`p521_fe_mul` (L119-120), whose wrapper marks the result magnitude 1, normalized 0 (`p521/src/field_impl.h`, blob
`9f6f1c1b`, L264-265), and the function copies them without normalizing. Callers that need canonical bytes normalize
themselves or go through a serializer that does, for example `adaptor_extract` normalizes `check_T.x` and `.y` after
`p521_ge_set_gej` (`p521/src/modules/schnorrsig/main_impl.h` L318-320). So the answer is no, not inside set_gej; the
guarantee, where needed, comes from the caller.

### What the record states

GRV-081437, summary: "ge_offset via set_gej (mag=1, normalized=1)"; `where_it_broke`: "p521_ge_set_gej normalizes
ge_offset (magnitude = 1)"; body: "`p521_ge_set_gej` writes normalized `ge_offset` (`magnitude = 1`)". The call is at
`p521/src/ecmult_gen_impl.h` L161.

The record's conclusion, that magnitudes during context blinding stay far below limb headroom, is not affected.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) found the statement while auditing merged
records. I re-read `p521_ge_impl_set_gej`, its wrapper, the `p521_fe_mul` wrapper and the extract call site myself. No
upstream or contributor code was run.
