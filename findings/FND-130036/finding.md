---
id: "FND-130036"
type: "finding"
finding_type: "discrepancy"
title: "Archived scratch-space note pins ecmult_impl.h lines 556-700 past 695-line EOF"
summary: "An archived null-result note on libsecp521r1 pins p521/src/ecmult_impl.h (blob 013586ad) at lines 556-700, extending 5 lines past end-of-file: at commit 5576d1da, p521/src/ecmult_impl.h has only 695 lines ending with #endif /* P521_ECMULT_IMPL_H */ at line 695."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective past-EOF line-range error in archived review record GRV-081523 (lines 73-77) citing nonexistent lines 696-700 of p521/src/ecmult_impl.h; no defect in the C implementation is asserted."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097097"
lease: "LSE-144669"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-081523 lines 73-77 pin p521/src/ecmult_impl.h (blob 013586ad1456fa80b01f699955f872480ee61c04) with lines: 556-700, which extends 5 lines past end-of-file. At pinned commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/ecmult_impl.h contains exactly 695 lines, with p521_ecmult_multi_var closing at line 693 and #endif /* P521_ECMULT_IMPL_H */ on line 695."
assumptions:
  - "Static line-count and blob-hash verification of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-081523.md; no upstream C code was compiled or executed."
evidence: "At commit 5576d1da, p521/src/ecmult_impl.h (git hash-object 013586ad1456fa80b01f699955f872480ee61c04) has exactly 695 lines (line 693 closes p521_ecmult_multi_var; line 695 is #endif /* P521_ECMULT_IMPL_H */), whereas graveyard/GRV-081523.md lines 73-77 pin lines 556-700. Answering TASK-097097: p521_sc_gte_n (p521/src/scalar_impl.h:73-81, blob 8278df4baf268279963cdadd4825db7f699ccb2d) executes a fixed 9-iteration loop (for (i = 0; i < 9; i++)) computing full borrow propagation via p521_u64_subb without any early exit on byte 0 or any limb."
prior_art: "GRV-081523 audited scratch-space allocation and multi-scalar multiplication paths on IMP-ext-libsecp521r1; differs from prior COD-ext-libsecp521r1-shake256-hash-sizing finding FND-112165 and prior past-EOF finding FND-121487 (on testdata/secp521r1.h in GRV-079919) by documenting GRV-081523's past-EOF pin on p521/src/ecmult_impl.h and answering TASK-097097. Checked merged findings, GitHub PR search for GRV-081523 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-081523"
    note: "Refutes past-EOF pin lines 556-700 on 695-line p521/src/ecmult_impl.h at GRV-081523 lines 73-77."
  - type: "cites"
    target: "FND-112165"
    note: "Prior finding on COD-ext-libsecp521r1-shake256-hash-sizing; this finding addresses an unrelated past-EOF pin in GRV-081523."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_impl.h"
    blob: "013586ad1456fa80b01f699955f872480ee61c04"
    lines: "661-695"
    symbol: "p521_ecmult_multi_var"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "73-81"
    symbol: "p521_sc_gte_n"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/vectors/roasbeef_packed66/shake256.txt"
    blob: "e2954f4cab491e652c163ffa320dffd8bae28287"
    lines: "3-3"
    symbol: "normal"
follow_ups:
  - title: "Confirm p521_ecmult_multi_var tail lines 661-693 release scratch checkpoint on every exit"
    question: "In p521/src/ecmult_impl.h lines 661-693, trace every early return in p521_ecmult_multi_var and p521_ecmult_strauss_batch to verify whether scratch space checkpoints are restored identically on success and failure."
    why: "Verifies memory-lifetime safety inside the actual line bounds (661-693) of p521_ecmult_multi_var."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Verify p521_sc_csub_n volatile mask prevents branch insertion across all nine limbs"
    question: "In p521/src/scalar_impl.h lines 90-108, check whether p521_sc_csub_n uses a volatile barrier on cond and computes borrow propagation without any data-dependent branches across all nine 64-bit limbs."
    why: "Complements the constant-time check on p521_sc_gte_n with its paired conditional subtraction helper."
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

In an archived review note on scratch-space allocation in `rbitcoin-org/libsecp521r1`, lines 73-77 pin `p521/src/ecmult_impl.h` (blob `013586ad1456fa80b01f699955f872480ee61c04`) at line range `556-700` for `p521_ecmult_strauss_batch` and `p521_ecmult_multi_var`.

## The issue

This discrepancy concerns a line-range error in the archived review note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. At pinned commit `5576d1da62415864b2046e0e208ad63f89d95258`, `p521/src/ecmult_impl.h` has only 695 lines, ending with `#endif /* P521_ECMULT_IMPL_H */` on line 695. Pinning lines `556-700` extends 5 lines past end-of-file.

## Does it matter

Automated pin-range extractors and human reviewers inspecting lines `556-700` encounter an out-of-bounds citation past the end of `p521/src/ecmult_impl.h`. The underlying C implementation is unaffected.

## What would fix it

Update `lines: "556-700"` at line 76 of the archived review note to `lines: "556-693"` (or `lines: "556-695"`).

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-081523.md` lines 73-77** contain:
  `path: "p521/src/ecmult_impl.h"`, `blob: "013586ad1456fa80b01f699955f872480ee61c04"`, `lines: "556-700"`, `symbol: "p521_ecmult_strauss_batch, p521_ecmult_multi_var"`.
- Direct line count of `p521/src/ecmult_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`git hash-object` = `013586ad1456fa80b01f699955f872480ee61c04`) is **695 lines**: `p521_ecmult_multi_var` ends with `return 1;` on line 692 and `}` on line 693, followed by blank line 694 and `#endif /* P521_ECMULT_IMPL_H */` on line 695. Lines 696-700 do not exist.

## Task Answer (`TASK-097097`)

Line 3 of `p521/vectors/roasbeef_packed66/shake256.txt` (`normal`, `00131795...`) has leading byte `0x00` while curve order `n` has leading byte `0x01`. In `p521/src/scalar_impl.h` (blob `8278df4baf268279963cdadd4825db7f699ccb2d`), `p521_sc_gte_n` (L73-81) executes a fixed 9-limb loop (`for (i = 0; i < 9; i++)`) calling `p521_u64_subb(&dummy, &borrow, a[i], p521_sc_n[i], borrow)` and returns `(int)(1 - borrow)`. There is no short-circuit exit on byte 0 or any limb, so the `scalar < n` comparison runs in constant time across all 9 limbs.
