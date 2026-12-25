---
id: "FND-130040"
type: "finding"
finding_type: "discrepancy"
title: "Archived field-cmov note cites nonexistent p521_fe_impl_storage_cmov"
summary: "An archived null-result note on libsecp521r1 cites nonexistent function p521_fe_impl_storage_cmov twice at lines 62-63 for field_9x58_impl.h and field_21x25_impl.h. Zero matches exist at commit 5576d1da; the actual function is p521_fe_storage_cmov (L359 and L312)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-symbol citation in archived review record GRV-083392 (lines 62-63) that breaks symbol traceability across both field backends; no defect in the C field code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097099"
lease: "LSE-144673"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-083392 lines 62-63 cite nonexistent function p521_fe_impl_storage_cmov twice for p521/src/field_9x58_impl.h and p521/src/field_21x25_impl.h. Exact-word search across all 314 tracked files of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches for p521_fe_impl_storage_cmov; unlike p521_fe_impl_cmov, the storage conditional move has no _impl_ wrapper and is defined directly as p521_fe_storage_cmov at p521/src/field.h:119, p521/src/field_9x58_impl.h:359, and p521/src/field_21x25_impl.h:312."
assumptions:
  - "Static symbol search and line-level inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-083392.md; no upstream C code was compiled or executed."
evidence: "git grep -w p521_fe_impl_storage_cmov returns 0 matches across all 314 tracked files at commit 5576d1da. The actual symbol is p521_fe_storage_cmov, declared at p521/src/field.h:119 (blob efe0d041af7df28dacd3845e060377612aa9033d) and defined directly at p521/src/field_9x58_impl.h:359-370 (blob 9add48b40288726187fb58d64249f0a3587b246b) and p521/src/field_21x25_impl.h:312-323 (blob 0ba766e7357c1d18aebd5e841677ca7de5f9924e). Answering TASK-097099: p521_scalar_set_b66_wide (p521/src/scalar_impl.h:176-207, blob 8278df4baf268279963cdadd4825db7f699ccb2d) folds top 7 bits via hi * p521_sc_nc and runs p521_sc_csub_n (L203-204), ensuring r < n < 2^521 (r->d[8] <= 0x1ff), so p521_scalar_get_b66 (L242-250) always emits bin[0] = (r->d[8] >> 8) & 0xff in {0, 1}."
prior_art: "GRV-083392 audited field backend invariants on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-shake256-hash-sizing finding FND-112165 by correcting GRV-083392 lines 62-63's nonexistent symbol p521_fe_impl_storage_cmov and answering TASK-097099. Checked merged findings, GitHub PR search for GRV-083392 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-083392"
    note: "Refutes nonexistent symbol p521_fe_impl_storage_cmov at GRV-083392 lines 62-63."
  - type: "cites"
    target: "FND-112165"
    note: "Prior finding on COD-ext-libsecp521r1-shake256-hash-sizing; this finding addresses an unrelated symbol error in GRV-083392."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "115-122"
    symbol: "p521_fe_storage_cmov"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "359-370"
    symbol: "p521_fe_storage_cmov"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "312-323"
    symbol: "p521_fe_storage_cmov"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "176-250"
    symbol: "p521_scalar_set_b66_wide, p521_scalar_get_b66"
follow_ups:
  - title: "Compare p521_fe_storage_cmov flag masking across 9x58 and 21x25 field backends"
    question: "Compare p521_fe_storage_cmov in p521/src/field_9x58_impl.h:359-370 and p521/src/field_21x25_impl.h:312-323 to verify whether both use volatile vflag and branchless bitwise selection across all storage limbs."
    why: "Answers the constant-time storage-cmov audit against the actual symbol p521_fe_storage_cmov."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-field-safegcd"
  - title: "Verify p521_scalar_set_b66_wide carry zero assertion for maximal 66-byte input 0xFF^66"
    question: "In p521/src/scalar_impl.h lines 176-207, prove algebraically whether bin = 0xFF^66 (hi = 127) preserves carry == 0 at line 202 and reduces strictly below 2*n before the single p521_sc_csub_n."
    why: "Confirms top-limb carry clearance holds even at the maximal 528-bit wide input boundary."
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

In an archived review note on field backend invariants in `rbitcoin-org/libsecp521r1`, lines 62-63 cite `p521_fe_impl_storage_cmov` twice as a function to inspect in `p521/src/field_9x58_impl.h` and `p521/src/field_21x25_impl.h`.

## The issue

This discrepancy concerns a nonexistent function name in the archived review note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. No function named `p521_fe_impl_storage_cmov` exists anywhere in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258`. Unlike `p521_fe_impl_cmov` (which is wrapped by `p521_fe_cmov`), the storage conditional move has no `_impl_` layer and is defined directly as `p521_fe_storage_cmov` in both field backends.

## Does it matter

Automated symbol indexing or reviewers following the archived note's follow-up and searching for `p521_fe_impl_storage_cmov` receive zero matches, breaking traceability to the actual storage conditional-move implementations. The C code itself is unaffected.

## What would fix it

Replace both occurrences of `p521_fe_impl_storage_cmov` at lines 62-63 of the archived review note with `p521_fe_storage_cmov`.

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-083392.md` lines 62-63** contain `p521_fe_impl_storage_cmov` in both the follow-up `title` and `question`.
- Exact-word search (`git grep -w p521_fe_impl_storage_cmov`) across all 314 tracked files of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns **0 matches**.
- The actual function is `p521_fe_storage_cmov`, declared at `p521/src/field.h:119` (blob `efe0d041af7df28dacd3845e060377612aa9033d`) and defined directly at `p521/src/field_9x58_impl.h:359-370` (blob `9add48b40288726187fb58d64249f0a3587b246b`) and `p521/src/field_21x25_impl.h:312-323` (blob `0ba766e7357c1d18aebd5e841677ca7de5f9924e`).

## Task Answer (`TASK-097099`)

In `p521/src/scalar_impl.h` (blob `8278df4baf268279963cdadd4825db7f699ccb2d`), `p521_scalar_set_b66_wide` (L176-207) masks `w[8] &= 0x1ffULL` (L185), folds `hi * p521_sc_nc` (L189-201, asserting `carry == 0` at L202), and conditionally subtracts `n` via `p521_sc_csub_n` (L203-204), enforcing `P521_SCALAR_VERIFY(r)` (`r < n < 2^521`, hence `r->d[8] <= 0x1ff`). Consequently `p521_scalar_get_b66` (L242-250) writes `bin[0] = (unsigned char)((a->d[8] >> 8) & 0xffU)` at L245, guaranteeing byte 0 stays strictly in `{0, 1}` (as in `master` line 1 `00d9bb1e...`).
