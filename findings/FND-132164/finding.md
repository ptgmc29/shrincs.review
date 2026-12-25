---
id: "FND-132164"
type: "finding"
finding_type: "discrepancy"
title: "Archived table-build note cites nonexistent macro P521_GE_CONST"
summary: "An archived table-generation note asks whether p521_ecmult_compute_two_tables behaves identically for a runtime point vs static P521_GE_CONST G (line 65) and pins field_9x58_impl.h:220-272 as p521_fe_set_bytes_limit (line 33). At commit 5576d1da P521_GE_CONST does not exist."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective nonexistent-macro citation at line 65 (P521_GE_CONST has 0 matches) plus wrong-file symbol pin at line 33 (p521_fe_set_bytes_limit in field_9x58_impl.h vs actual field_impl.h:176) in archived review record GRV-079902; no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-097577"
lease: "LSE-146993"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-079902 line 65 refers to static generator G as P521_GE_CONST G (and line 33 pins p521/src/field_9x58_impl.h:220-272 under p521_fe_set_bytes_limit), whereas at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 P521_GE_CONST has 0 matches across the repository (p521_ge_const_g is initialized from P521_FE_CONST(P521_GX_LIMBS), P521_FE_CONST(P521_GY_LIMBS), 0) and p521_fe_set_bytes_limit lives in p521/src/field_impl.h:176 rather than field_9x58_impl.h."
assumptions:
  - "Static symbol search and read-only inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-079902.md; no upstream C code was compiled or executed."
evidence: "Git grep for P521_GE_CONST across rbitcoin-org/libsecp521r1 at 5576d1da returns 0 matches; p521/src/group.h:27 (blob efe0d041af7df28dacd3845e060377612aa9033d is field.h; group.h defines only P521_GEJ_CONST_INFINITY) defines no P521_GE_CONST macro. Furthermore, p521/src/field_9x58_impl.h:220-272 defines p521_fe_impl_set_bytes_limit (L262), while p521_fe_set_bytes_limit is in p521/src/field_impl.h:176 (blob 9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46). Answering TASK-097577: in p521_fe_impl_verify (p521/src/field_9x58_impl.h:19-32, blob 9add48b40288726187fb58d64249f0a3587b246b), int m = a->normalized ? 1 : 2 * a->magnitude (L21); for magnitude == 0 and normalized == 0, m = 0 enforces all limbs == 0, while p521_fe_set_int_unchecked(r, 0) sets all limbs to 0 with magnitude = 0 and normalized = 1 (passing L21-31 with m = 1)."
prior_art: "GRV-079902 audited 66-byte coordinate inputs and table computation on IMP-ext-libsecp521r1; differs from prior accepted finding FND-106430 (COD-ext-libsecp521r1-scalar-group-ecmult) by refuting GRV-079902 line 65's nonexistent P521_GE_CONST macro and line 33's pin mismatch, and answering TASK-097577. Checked merged findings, GitHub PR search for GRV-079902 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-079902"
    note: "Refutes nonexistent P521_GE_CONST macro at GRV-079902 line 65 and p521_fe_set_bytes_limit pin mismatch at line 33."
  - type: "cites"
    target: "FND-106430"
    note: "Prior accepted finding on COD-ext-libsecp521r1-scalar-group-ecmult; this finding addresses an unrelated macro citation discrepancy in GRV-079902."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "175-187"
    symbol: "p521_fe_set_bytes_limit (actual definition)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "19-32"
    symbol: "p521_fe_impl_verify"
follow_ups:
  - title: "Verify all callers of p521_ecmult_compute_two_tables pass canonical static generator p521_ge_const_g"
    question: "Do all callers of p521_ecmult_compute_two_tables in p521/src/ pass p521_ge_const_g (defined via P521_GX_LIMBS/P521_GY_LIMBS) rather than untrusted runtime points?"
    why: "Replaces the invalid P521_GE_CONST reference with the actual generator symbol p521_ge_const_g."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Check p521_fe_impl_verify in field_21x25_impl.h:17-34 parity with field_9x58_impl.h for magnitude 0"
    question: "Does p521_fe_impl_verify in p521/src/field_21x25_impl.h enforce the identical magnitude 0 and normalized < p invariants as p521/src/field_9x58_impl.h:19-32?"
    why: "Extends the 9x58 magnitude == 0 audit in TASK-097577 to the 32-bit 21x25 backend."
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

In an archived null-result note on 66-byte coordinate inputs and generator table computation, a follow-up title at line 65 asks whether `p521_ecmult_compute_two_tables` works identically `"when gen is a runtime point vs static P521_GE_CONST G?"`, and line 33 pins `p521/src/field_9x58_impl.h:220-272` under `p521_fe_set_bytes_limit`.

## The issue

This discrepancy is an objective nonexistent-macro citation (and secondary pin-symbol mismatch) in the archived note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. At pinned commit `5576d1da62415864b2046e0e208ad63f89d95258`, `P521_GE_CONST` has **0 matches** anywhere in the repository (`p521/src/group.h` defines `P521_GEJ_CONST_INFINITY`, not `P521_GE_CONST`; static generator `p521_ge_const_g` is constructed from `P521_FE_CONST(P521_GX_LIMBS)` and `P521_FE_CONST(P521_GY_LIMBS)`). Additionally, `p521_fe_set_bytes_limit` is defined in `p521/src/field_impl.h:176`, whereas `field_9x58_impl.h:262` defines `p521_fe_impl_set_bytes_limit`.

## Does it matter

Citing a nonexistent macro (`P521_GE_CONST`) carried over from libsecp256k1's `SECP256K1_GE_CONST` breaks symbol traceability in the spawned follow-up task. The C implementation itself is unaffected.

## What would fix it

Replace `P521_GE_CONST G` at line 65 of the archived note with `p521_ge_const_g` and update line 33 to `p521_fe_impl_set_bytes_limit` (or pin `p521/src/field_impl.h:176-187`).

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-079902.md` line 65** cites `P521_GE_CONST`.
- `git grep P521_GE_CONST` across `5576d1da` returns **0 matches**.
- **`graveyard/GRV-079902.md` line 33** labels `p521/src/field_9x58_impl.h:220-272` as `p521_fe_set_bytes_limit`; actual definition is `p521/src/field_impl.h:176` (`field_9x58_impl.h:262` is `p521_fe_impl_set_bytes_limit`).

## Task Answer (`TASK-097577`)

In `p521/src/field_9x58_impl.h:19-32`, `p521_fe_impl_verify` computes `int m = a->normalized ? 1 : 2 * a->magnitude;` (`L21`). For an unnormalized element (`normalized == 0`) with `magnitude == 0`, `m = 0` strictly enforces `d[0..8] == 0`. For `p521_fe_set_int_unchecked(r, 0)` (`field_impl.h:125-130`), all limbs are zeroed and `r->magnitude = 0`, `r->normalized = 1` are set; `p521_fe_verify` (`field_impl.h:72-77`) and `p521_fe_impl_verify` both pass cleanly (`m = 1`, all limbs `0 < p`).
