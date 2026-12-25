---
id: "FND-136128"
type: "finding"
finding_type: "discrepancy"
title: "Archived blinding audit cites p521_ecmult_gen call at ecmult_gen_impl.h:139 instead of 160"
summary: "Line 108 of an archived blinding-path audit states the scalar blind is consumed by p521_ecmult_gen at p521/src/ecmult_gen_impl.h:139. At commit 5576d1da, line 139 is a comment before SHAKE256 mixing and p521_ecmult_gen is called 21 lines later at line 160."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective 21-line mis-citation in archived record GRV-085622 line 108 (citing p521_ecmult_gen at ecmult_gen_impl.h:139 when line 139 is a comment and the call is at line 160); no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-098512"
lease: "LSE-151359"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-085622 line 108 states that the blinding scalar is consumed by p521_ecmult_gen (p521/src/ecmult_gen_impl.h:139), whereas at commit 5576d1da62415864b2046e0e208ad63f89d95258 line 139 of p521/src/ecmult_gen_impl.h is a comment preceding SHAKE256 mixing and p521_ecmult_gen(ecmult_gen_ctx, &gb, &b) is called 21 lines later on line 160."
assumptions:
  - "Read-only inspection of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 alongside graveyard/GRV-085622.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/ecmult_gen_impl.h (blob 4aff7f1cfacda0895129a00726ce293943824a68) line 139 is /* Mix previous scalar_offset with seed32 via SHAKE256 -> 66B proj_blind || 66B scalar_blind. */, line 156 is p521_scalar_set_b66_wide(&b, nonce);, and line 160 is p521_ecmult_gen(ecmult_gen_ctx, &gb, &b);. Inline note on TASK-098512: p521/src/field_9x58_impl.h:268-269 ANDs limbs 0..7 and compares all == P521_FE_M and r->n[8] == P521_FE_TOPM alongside (w[8] >> 9) != 0, uniquely detecting r == p (2^521 - 1) without aliasing."
prior_art: "GRV-085622 audited whether HD or generator-blinding scalars reach p521_hgcd_bitlen on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-scalar-group-ecmult finding FND-106430 by documenting GRV-085622 line 108's 21-line offset citing p521_ecmult_gen at L139 instead of L160. Checked merged findings, GitHub PR search for GRV-085622 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "139-161"
    symbol: "p521_ecmult_gen_blind"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L139-L161"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-085622"
  - type: "cites"
    target: "FND-106430"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
follow_ups:
  - title: "Verify p521_ecmult_gen call at ecmult_gen_impl.h:160 uses nonzero scalar blind b"
    question: "In p521/src/ecmult_gen_impl.h:155-161, does p521_scalar_cmov guarantee scalar blind b passed to p521_ecmult_gen at line 160 is strictly nonzero?"
    why: "Checks the blinding call at its actual line 160 location rather than comment line 139."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify p521_ecmult_gen_blind at ecmult_gen_impl.h:160-165 updates scalar_offset consistently"
    question: "In p521/src/ecmult_gen_impl.h:160-165, does negating b and adding diff preserve the invariant ge_offset + scalar_offset*G == diff*G?"
    why: "Audits the offset-update arithmetic immediately following the line 160 p521_ecmult_gen call."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

Line 108 of an archived blinding-path audit states that the second 66 bytes of the generator-blinding stream become a scalar blind through `p521_scalar_set_b66_wide` and that the scalar is consumed by `p521_ecmult_gen` (`p521/src/ecmult_gen_impl.h:139`).

## The issue

At the pinned commit, line 139 of `p521/src/ecmult_gen_impl.h` is a comment (`/* Mix previous scalar_offset with seed32 via SHAKE256 -> 66B proj_blind || 66B scalar_blind. */`) before SHAKE256 hashing even starts. The scalar blind is loaded on line 156 (`p521_scalar_set_b66_wide(&b, nonce);`) and consumed by `p521_ecmult_gen(ecmult_gen_ctx, &gb, &b);` 21 lines later on line 160.

## Does it matter

A 21-line offset points reviewers checking the scalar-blind call site to a comment above SHAKE256 setup instead of the actual `p521_ecmult_gen` invocation at line 160. The C code is unaffected.

## What would fix it

Update line 108 of the archived record to cite `p521/src/ecmult_gen_impl.h:160` (or `156-160`) instead of `p521/src/ecmult_gen_impl.h:139`.

## Words I introduce

None.

## Verification

1. **Pinned `rbitcoin-org/libsecp521r1` inspection (`5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/ecmult_gen_impl.h` blob `4aff7f1cfacda0895129a00726ce293943824a68`):**
   - L139: `/* Mix previous scalar_offset with seed32 via SHAKE256 -> 66B proj_blind || 66B scalar_blind. */`
   - L156: `p521_scalar_set_b66_wide(&b, nonce);`
   - L160: `p521_ecmult_gen(ecmult_gen_ctx, &gb, &b);`
   - `graveyard/GRV-085622.md` L108: ``and the scalar is consumed by `p521_ecmult_gen` (`p521/src/ecmult_gen_impl.h:139`).``
2. **Inline answer to `TASK-098512`:** At `p521/src/field_9x58_impl.h:268-269`, `p521_fe_unpack_words` masks limbs to 58/57 bits and `all == P521_FE_M` ANDed with `r->n[8] == P521_FE_TOPM` (ORed with `(w[8] >> 9) != 0`) uniquely detects `r == 2^521 - 1` without aliasing.
