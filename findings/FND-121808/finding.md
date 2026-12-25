---
id: "FND-121808"
type: "finding"
title: "Null-result record on p521_ge_impl_set_gej_var pins two nonexistent function symbols"
summary: "A merged null-result record on p521_ge_impl_set_gej_var pins schnorrsig/main_impl.h:235-249 as secp521r1_adaptor_verify and silentpayments/main_impl.h:393-450 as secp521r1_sp_create_silentpayment_shared_output. Neither symbol exists at commit 5576d1da."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-100907"
lease: "LSE-133987"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: this corrects two nonexistent function symbol citations in merged GRV-080624 without alleging a defect in libsecp521r1's Jacobian-to-affine conversion."
claim: "In rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521_ge_impl_set_gej_var (p521/src/group_impl.h:131-145) safely calls verified helpers p521_gej_is_infinity(a) (L133, before any mutation of verified a) and p521_ge_set_xy(r, &a->x, &a->y) (L144, after a->x and a->y are magnitude-1 products and a->z is set to 1 at L143), so redundant VERIFY checks cannot fail mid-update. Merged GRV-080624 (answering TASK-089095 on p521_ge_impl_set_gej_var) pins two nonexistent function symbols: secp521r1_adaptor_verify at p521/src/modules/schnorrsig/main_impl.h:235-249 (line 116) and secp521r1_sp_create_silentpayment_shared_output at p521/src/modules/silentpayments/main_impl.h:393-450 (line 122). Full-repository search confirms zero occurrences of either symbol; the real functions are secp521r1_adaptor_preverify (schnorrsig/main_impl.h:211) and secp521r1_silentpayments_recipient_prevouts_summary_create (silentpayments/main_impl.h:411)."
targets:
  - "GRV-080624"
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
assumptions:
  - "Read-only static inspection and full-tree search of rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged graveyard/GRV-080624.md; no upstream C code compiled or executed."
evidence: "Direct inspection and full-tree python3 -I grep of commit 5576d1da62415864b2046e0e208ad63f89d95258 confirm: (1) Neither secp521r1_adaptor_verify nor secp521r1_sp_create_silentpayment_shared_output appears anywhere in the repository; p521/src/modules/schnorrsig/main_impl.h (blob 1388b9f9aba2f0ae14d5b561a090cee6b1fba50e) defines secp521r1_adaptor_preverify at L211, and p521/src/modules/silentpayments/main_impl.h (blob 6c109d312c71c08a3f45acb6a9fe7493c84b7fb6) defines secp521r1_silentpayments_recipient_prevouts_summary_create at L411; (2) In p521/src/group_impl.h:131-150 (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7), all VERIFY invariants hold at both L133 and L144."
finder_confidence: 0.99
prior_art: "Answers TASK-100907 on verified helper calls inside p521_ge_impl_set_gej_var and corrects merged GRV-080624 (answering TASK-089095, which cited GRV-072889 and GRV-077069). Differs from GRV-072889 and GRV-077069 by verifying L133/L144 VERIFY-check safety and refuting GRV-080624's two nonexistent symbol pins. Verified zero prior findings or open PRs target GRV-080624."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "131-150"
    symbol: "p521_ge_impl_set_gej_var and p521_ge_set_gej_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L131-L150"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "211-249"
    symbol: "secp521r1_adaptor_preverify"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L211-L249"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/silentpayments/main_impl.h"
    blob: "6c109d312c71c08a3f45acb6a9fe7493c84b7fb6"
    lines: "411-450"
    symbol: "secp521r1_silentpayments_recipient_prevouts_summary_create"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/silentpayments/main_impl.h#L411-L450"
evidence_receipts:
  - claim: "p521_ge_impl_set_gej_var invokes p521_gej_is_infinity (L133) before mutation and p521_ge_set_xy (L144) only after a->x, a->y are magnitude-1 products and a->z is 1, so redundant VERIFY checks never fail."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection without compiling upstream C."
  - claim: "secp521r1_adaptor_verify does not exist anywhere in libsecp521r1; schnorrsig/main_impl.h:211-249 is secp521r1_adaptor_preverify."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Full-tree read-only grep on commit 5576d1da."
  - claim: "secp521r1_sp_create_silentpayment_shared_output does not exist anywhere in libsecp521r1; silentpayments/main_impl.h:411-450 is secp521r1_silentpayments_recipient_prevouts_summary_create."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Full-tree read-only grep on commit 5576d1da."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-080624"
    note: "Refutes GRV-080624's two nonexistent symbol pins (secp521r1_adaptor_verify and secp521r1_sp_create_silentpayment_shared_output)."
  - type: "cites"
    target: "GRV-072889"
    note: "Prior p521_ge_impl_set_gej_var record cited by GRV-080624; this finding checks L133/L144 VERIFY calls and refutes GRV-080624's nonexistent symbol pins."
follow_ups:
  - title: "Verify p521_ge_impl_set_gej_var leaves a->x and a->y valid when a->infinity is 1"
    question: "In p521/src/group_impl.h lines 131-145, when p521_gej_is_infinity(a) returns 1 and line 135 returns early, does P521_GEJ_VERIFY(a) at line 149 still pass with untouched a->x, a->y, and a->z?"
    why: "Confirms the infinity early-return preserves every Jacobian postcondition required by p521_ge_set_gej_var."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    suggested_kind: "lead-research"
  - title: "Verify p521_ge_impl_set_gej_var magnitude bounds on a->z before p521_fe_inv_var"
    question: "In p521/src/group_impl.h lines 138-144, does p521_fe_inv_var(&a->z, &a->z) handle every Jacobian z magnitude permitted by P521_GEJ_VERIFY(a) (up to magnitude 8) before squaring and multiplying into a->x and a->y?"
    why: "Confirms no intermediate magnitude violation can occur between line 138 and line 144."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    suggested_kind: "lead-research"
---

## What the text says

In the merged null-result record on in-place mutation in p521_ge_impl_set_gej_var for rbitcoin-org/libsecp521r1 at commit 5576d1da, the source citation list pins p521/src/modules/schnorrsig/main_impl.h lines 235-249 as symbol "secp521r1_adaptor_verify" (line 116) and p521/src/modules/silentpayments/main_impl.h lines 393-450 as symbol "secp521r1_sp_create_silentpayment_shared_output" (line 122).

## The issue

This finding is about the libsecp521r1 review record, not a bug in SHRINCS or libsecp521r1. Neither symbol exists anywhere in rbitcoin-org/libsecp521r1 at commit 5576d1da. In p521/src/modules/schnorrsig/main_impl.h, lines 235-249 belong to secp521r1_adaptor_preverify (defined at line 211). In p521/src/modules/silentpayments/main_impl.h, line 411 defines secp521r1_silentpayments_recipient_prevouts_summary_create.

## Does it matter

Inside p521_ge_impl_set_gej_var (p521/src/group_impl.h lines 131-145), the verified helper calls at lines 133 and 144 operate on valid states and cannot fail mid-update, so libsecp521r1 has no defect. However, citing two invented function names in the caller inventory misleads readers auditing callers of p521_ge_set_gej_var.

## What would fix it

Replace "secp521r1_adaptor_verify" with "secp521r1_adaptor_preverify" and "secp521r1_sp_create_silentpayment_shared_output" with "secp521r1_silentpayments_recipient_prevouts_summary_create" in the review record.

## Words I introduce

None.

## Detailed Technical Verification

### 1. Answer to TASK-100907 (Verified helper calls inside `p521_ge_impl_set_gej_var`)

At commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521_ge_impl_set_gej_var` (`p521/src/group_impl.h:131-145`, called by `p521_ge_set_gej_var` at `L146-150`):
- At `L133`, `p521_gej_is_infinity(a)` runs before any field of `a` is modified, while `P521_GEJ_VERIFY(a)` has just passed at `L147`; if true, `p521_ge_set_infinity(r)` (`L134`) sets a valid affine infinity point and returns.
- For finite points (`L137-144`), `p521_fe_inv_var(&a->z, &a->z)` (`L138`) normalizes `a->z` (`mag=1`), `z2`, `z3`, `a->x`, and `a->y` all become `mag=1` field products (`L139-142`), and `p521_fe_set_int(&a->z, 1)` (`L143`) restores valid `z=1`. Thus `p521_ge_set_xy(r, &a->x, &a->y)` (`L144`) executes on fully valid magnitude-1 coordinates and cannot fail mid-update.

### 2. Contradiction with `GRV-080624`

`GRV-080624` pins `secp521r1_adaptor_verify` (`L116`, `schnorrsig/main_impl.h:235-249`) and `secp521r1_sp_create_silentpayment_shared_output` (`L122`, `silentpayments/main_impl.h:393-450`). Full-tree search at commit `5576d1da62415864b2046e0e208ad63f89d95258` finds **0 occurrences** of either symbol; the real functions are `secp521r1_adaptor_preverify` (`schnorrsig/main_impl.h:211`) and `secp521r1_silentpayments_recipient_prevouts_summary_create` (`silentpayments/main_impl.h:411`).
