---
id: "FND-132160"
type: "finding"
finding_type: "discrepancy"
title: "Archived negation note places p521_ge_from_storage in field_impl.h:298-303"
summary: "An archived table-negation note cites p521_ge_from_storage at field_impl.h:298-303 (line 87). At commit 5576d1da p521/src/field_impl.h:298-303 defines p521_fe_from_storage (field element), whereas p521_ge_from_storage (group point) lives in p521/src/group_impl.h:853-856."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective wrong-file and wrong-function citation at line 87 of archived review record GRV-079943 (mapping group function p521_ge_from_storage to field_impl.h:298-303 which defines p521_fe_from_storage); no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-089830"
lease: "LSE-146985"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-079943 line 87 cites p521_ge_from_storage (field_impl.h:298-303), whereas at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 p521_ge_from_storage has 0 occurrences in p521/src/field_impl.h (lines 298-303 define p521_fe_from_storage); p521_ge_from_storage is defined at p521/src/group_impl.h:853-856."
assumptions:
  - "Static symbol search and read-only line inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-079943.md; no upstream C code was compiled or executed."
evidence: "In p521/src/field_impl.h (blob 9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46), lines 298-303 define p521_fe_from_storage and p521_ge_from_storage has 0 occurrences. Group point unpacking p521_ge_from_storage is defined at p521/src/group_impl.h:853-856 (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7). Answering TASK-089830: in p521/src/ecmult_gen_impl.h:145-156 (blob 4aff7f1cfacda0895129a00726ce293943824a68), blind_out is 132 bytes squeezed from one 136-byte SHAKE256 rate block (c = 512 bits); blind_out[0..65] (proj_blind mod p) and blind_out[66..131] (scalar b mod n) are non-overlapping slices of the sponge output and are computationally indistinguishable from independent uniform 528-bit values."
prior_art: "GRV-079943 audited wNAF table y-negation on IMP-ext-libsecp521r1; differs from prior accepted finding FND-106430 (COD-ext-libsecp521r1-scalar-group-ecmult) by refuting GRV-079943 line 87's wrong-file citation p521_ge_from_storage (field_impl.h:298-303) and answering TASK-089830. Checked merged findings, GitHub PR search for GRV-079943 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-079943"
    note: "Refutes wrong-file/wrong-function citation p521_ge_from_storage (field_impl.h:298-303) at GRV-079943 line 87."
  - type: "cites"
    target: "FND-106430"
    note: "Prior accepted finding on COD-ext-libsecp521r1-scalar-group-ecmult; this finding addresses an unrelated wrong-file citation in GRV-079943."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "297-303"
    symbol: "p521_fe_from_storage (actual function at L298-303)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "850-856"
    symbol: "p521_ge_from_storage (actual definition)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "145-157"
    symbol: "p521_ecmult_gen_blind (disjoint 66B slices)"
follow_ups:
  - title: "Audit p521_ge_from_storage in group_impl.h:853-856 for infinity flag and coordinate bounds"
    question: "Does p521_ge_from_storage in p521/src/group_impl.h:853-856 always clear r->infinity = 0 and verify normalized magnitude 1 on both x and y via p521_fe_from_storage?"
    why: "Directs group-storage verification to the actual definition in p521/src/group_impl.h:853-856."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Verify SHAKE256 blinding domain separation tags in p521_ecmult_gen_blind at ecmult_gen_impl.h:135-156"
    question: "Does p521_ecmult_gen_blind domain-separate its 132-byte SHAKE256 squeeze from all Schnorr nonce and HD derivation SHAKE256 calls?"
    why: "Complements the single-block slice independence check in TASK-089830 with cross-context domain separation."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

In an archived null-result note on wNAF precomputed table negation, line 87 states that `p521_ecmult_table_get_ge_storage` loads the normalized entry `"via p521_ge_from_storage (field_impl.h:298-303)"`.

## The issue

This discrepancy is an objective wrong-file and wrong-function citation in the archived note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. At pinned commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521_ge_from_storage` does not appear anywhere in `p521/src/field_impl.h`. Lines `298-303` of `p521/src/field_impl.h` define the single-coordinate field function `p521_fe_from_storage`, whereas the affine group point function `p521_ge_from_storage` (which unpacks both `x` and `y` and clears `r->infinity = 0`) is defined in `p521/src/group_impl.h:853-856`.

## Does it matter

Conflating group-level `p521_ge_from_storage` (`group_impl.h:853-856`) with field-level `p521_fe_from_storage` (`field_impl.h:298-303`) breaks source traceability and obscures where `r->infinity = 0` and `P521_GE_VERIFY(r)` are enforced. The C code itself is unaffected.

## What would fix it

Update line 87 of the archived note to cite `p521_ge_from_storage` at `p521/src/group_impl.h:853-856` (noting it delegates per-coordinate unpacking to `p521_fe_from_storage` at `field_impl.h:298-303`).

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-079943.md` line 87** cites `p521_ge_from_storage` (`field_impl.h:298-303`).
- `p521/src/field_impl.h:298-303` (blob `9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46`) defines `p521_fe_from_storage`; `p521_ge_from_storage` has 0 occurrences in `field_impl.h`.
- `p521_ge_from_storage` is defined at `p521/src/group_impl.h:853-856` (blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`).

## Task Answer (`TASK-089830`)

Yes: in `p521/src/ecmult_gen_impl.h:145-156`, `p521_shake256_squeeze(&st, blind_out, 132)` extracts 132 bytes from a single 136-byte SHAKE256 rate block (Keccak-f[1600], capacity 512 bits). Because `blind_out[0..65]` (`proj_blind` reduced mod `p`) and `blind_out[66..131]` (`scalar b` reduced mod `n`) are strictly disjoint slices of the SHAKE256 sponge output, under the standard SHAKE256 XOF security model they are computationally indistinguishable from independent uniform 528-bit values.
