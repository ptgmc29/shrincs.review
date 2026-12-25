---
id: "FND-130572"
type: "finding"
finding_type: "discrepancy"
title: "Archived ecmult note cites nonexistent p521_ecmult_pippenger_batch"
summary: "An archived null-result note on multi-scalar multiplication asks at lines 48-49 to audit p521_ecmult_pippenger_batch in p521/src/ecmult_impl.h. Zero occurrences of Pippenger exist in libsecp521r1 at commit 5576d1da; the library implements only Strauss (p521_ecmult_strauss_batch)."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-symbol citation at lines 48-49 of archived review record GRV-076212 referencing an unimplemented Pippenger algorithm in rbitcoin-org/libsecp521r1; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097314"
lease: "LSE-145206"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-076212 lines 48-49 cite p521_ecmult_pippenger_batch and bucket_window in p521/src/ecmult_impl.h, but exact-word and case-insensitive search for pippenger across all 314 tracked files of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns zero matches; p521/src/ecmult_impl.h implements only p521_ecmult_multi_simple_var (line 494) and p521_ecmult_strauss_batch (line 556)."
assumptions:
  - "Static symbol search and line-level inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-076212.md; no upstream C code was compiled or executed."
evidence: "git grep -in pippenger across all 314 tracked files at commit 5576d1da returns 0 matches (and git grep -w p521_ecmult_pippenger_batch returns 0 matches). p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04) defines p521_ecmult_multi_simple_var (line 494) and p521_ecmult_strauss_batch (line 556) with no Pippenger routine. Answering TASK-097314: p521_ecmult_table_get_ge_storage (p521/src/ecmult_impl.h:109-119) intentionally performs variable-time branch and indexed lookup on pre[(|n|-1)>>1] because it is only called for public-scalar generator multiplication inside variable-time p521_ecmult / p521_ecmult_strauss_batch; secret scalar multiplication uses constant-time p521_ecmult_gen / p521_ecmult_const."
prior_art: "GRV-076212 audited multi-scalar multiplication on COD-ext-libsecp521r1-scalar-group-ecmult; differs from prior accepted finding FND-108164 on COD-ext-libsecp521r1-scalar-group-ecmult by refuting GRV-076212 lines 48-49's nonexistent p521_ecmult_pippenger_batch and answering TASK-097314. Checked merged findings, GitHub PR search for GRV-076212 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-076212"
    note: "Refutes nonexistent function name p521_ecmult_pippenger_batch at GRV-076212 lines 48-49."
  - type: "cites"
    target: "FND-108164"
    note: "Prior accepted finding on COD-ext-libsecp521r1-scalar-group-ecmult; this finding addresses an unrelated symbol discrepancy in GRV-076212."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "492-565"
    symbol: "p521_ecmult_multi_simple_var and p521_ecmult_strauss_batch (no Pippenger)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "109-119"
    symbol: "p521_ecmult_table_get_ge_storage"
follow_ups:
  - title: "Audit p521_ecmult_multi_var fallback when scratch space is NULL or insufficient"
    question: "How does p521_ecmult_multi_var in p521/src/ecmult_impl.h behave when passed a NULL scratch pointer as in secp521r1_musig_pubkey_agg?"
    why: "Targets the actual multi-scalar dispatcher in p521/src/ecmult_impl.h rather than a nonexistent Pippenger routine."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Audit p521_ecmult_table_get_ge_storage callers for secret scalar usage"
    question: "Are all call sites of variable-time p521_ecmult_table_get_ge_storage in p521/src/ecmult_impl.h restricted strictly to public verification scalars?"
    why: "Confirms no secret scalar can reach the variable-time precomputed generator table lookup."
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

In an archived review note on multi-scalar multiplication in `rbitcoin-org/libsecp521r1`, lines 48-49 ask auditors to verify how `p521_ecmult_pippenger_batch` in `p521/src/ecmult_impl.h` computes `bucket_window` and checks scratch space bounds against `size_t` overflow.

## The issue

This discrepancy concerns a nonexistent function and unimplemented algorithm in the archived review note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. Neither `p521_ecmult_pippenger_batch` nor any Pippenger implementation exists anywhere in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`0` case-insensitive matches for `pippenger`). Multi-scalar multiplication in `p521/src/ecmult_impl.h` uses only `p521_ecmult_multi_simple_var` (line 494) and `p521_ecmult_strauss_batch` (line 556).

## Does it matter

Follow-up tasks generated from this archived record direct auditors to a nonexistent Pippenger routine ported by assumption from upstream `libsecp256k1`, wasting audit capacity and misrepresenting `p521/src/ecmult_impl.h`. The C code itself is unaffected.

## What would fix it

Replace the nonexistent `p521_ecmult_pippenger_batch` follow-up at lines 48-49 of the archived review note with a scratch-bound check on `p521_ecmult_strauss_batch` (`p521/src/ecmult_impl.h:556`).

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-076212.md` lines 48-49** state:
  - Line 48: `- title: "Does p521_ecmult_pippenger_batch in ecmult_impl.h bound bucket_window so bucket count never overflows size_t?"`
  - Line 49: `question: "In p521/src/ecmult_impl.h, verify how p521_ecmult_pippenger_batch computes bucket_window and checks scratch space bounds against size_t overflow."`
- Running `git grep -in pippenger` across all 314 tracked files of `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` returns **0 matches**.
- Actual multi-scalar batch routines in `p521/src/ecmult_impl.h` (blob `013586ad1456fa80b01f699955f872480ee61c04`): `p521_ecmult_multi_simple_var` (line 494) and `p521_ecmult_strauss_batch` (line 556).

## Task Answer (`TASK-097314`)

In `p521/src/ecmult_impl.h:109-119` (blob `013586ad1456fa80b01f699955f872480ee61c04`), `p521_ecmult_table_get_ge_storage` branches on `n > 0` and indexes `pre[(|n| - 1) >> 1]` directly. Like `p521_ecmult_table_get_ge`, this variable-time table lookup is restricted to public verification and multi-scalar multiplication paths (`p521_ecmult` and `p521_ecmult_strauss_batch`), never invoked with secret scalars (which use constant-time `p521_ecmult_gen` and `p521_ecmult_const`). No constant-time violation exists.
