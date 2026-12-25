---
id: "FND-131989"
type: "finding"
finding_type: "discrepancy"
title: "Archived ecmult note places secp521r1_ec_pubkey_tweak_mul in eckey_impl.h:135"
summary: "An archived review note states secp521r1_ec_pubkey_tweak_mul is at eckey_impl.h:135 (line 64). At commit 5576d1da secp521r1_ec_pubkey_tweak_mul does not appear in eckey_impl.h; it is defined in p521/src/p521_impl.h:728, while eckey_impl.h:130-139 is internal p521_eckey_pubkey_tweak_mul."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: an objective wrong-file and wrong-function citation at line 64 of archived review record GRV-083952 (conflating public API secp521r1_ec_pubkey_tweak_mul in p521_impl.h:728 with internal helper p521_eckey_pubkey_tweak_mul in eckey_impl.h:130-139); no defect in the C code is claimed."
finder_confidence: 0.99
authors: [81634424]
created: "2026-12-20"
updated: "2026-12-20"
license: "MIT"
baseline: "R4"
task: "TASK-089264"
lease: "LSE-146824"
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-083952 line 64 cites secp521r1_ec_pubkey_tweak_mul (eckey_impl.h:135), whereas at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 secp521r1_ec_pubkey_tweak_mul has 0 matches in p521/src/eckey_impl.h; the public API secp521r1_ec_pubkey_tweak_mul is defined at p521/src/p521_impl.h:728, while p521/src/eckey_impl.h:130-139 defines the static internal helper p521_eckey_pubkey_tweak_mul."
assumptions:
  - "Static symbol search and read-only inspection of rbitcoin-org/libsecp521r1 at pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 and graveyard/GRV-083952.md; no upstream C code was compiled or executed."
evidence: "Git grep for secp521r1_ec_pubkey_tweak_mul in p521/src/eckey_impl.h (blob ffa2d7c46d333bc5c2ac4d9864092369fae28f3c) returns 0 matches; eckey_impl.h:130-139 defines static int p521_eckey_pubkey_tweak_mul (with L135 calling p521_ecmult_const). The public API secp521r1_ec_pubkey_tweak_mul is defined at p521/src/p521_impl.h:728 (blob 96863a2cd061c76388cd4fe181b1edc6cbefa648). Answering TASK-089264: in p521/src/scalar_impl.h:130-147 (blob 8278df4baf268279963cdadd4825db7f699ccb2d), p521_mul_acc executes fixed-trip nested loops over i=0..an-1, j=0..bn-1, and j=i+bn..acc_len-1 using branchless p521_mul64, p521_u64_add3, and p521_u64_addc with purely loop-index memory accesses, so it is strictly constant-time in control flow and memory access for fixed (acc_len, an, bn)."
prior_art: "GRV-083952 audited 521-bit limb constants on IMP-ext-libsecp521r1; differs from prior accepted finding FND-106430 (COD-ext-libsecp521r1-scalar-group-ecmult) by refuting GRV-083952 line 64's wrong-file citation secp521r1_ec_pubkey_tweak_mul (eckey_impl.h:135) and answering TASK-089264. Checked merged findings, GitHub PR search for GRV-083952 (0 discrepancy PRs), and MCP duplicate_check (duplicate: false)."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-083952"
    note: "Refutes wrong-file/wrong-function citation secp521r1_ec_pubkey_tweak_mul (eckey_impl.h:135) at GRV-083952 line 64."
  - type: "cites"
    target: "FND-106430"
    note: "Prior accepted finding on COD-ext-libsecp521r1-scalar-group-ecmult; this finding addresses an unrelated wrong-file citation in GRV-083952."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "130-139"
    symbol: "p521_eckey_pubkey_tweak_mul (actual function at L135)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "728-745"
    symbol: "secp521r1_ec_pubkey_tweak_mul (actual definition)"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "130-147"
    symbol: "p521_mul_acc"
follow_ups:
  - title: "Audit secp521r1_ec_pubkey_tweak_mul wrapper vs p521_eckey_pubkey_tweak_mul error and zeroing separation"
    question: "Does secp521r1_ec_pubkey_tweak_mul (p521/src/p521_impl.h:728-748) preserve all output-zeroing guarantees when internal p521_eckey_pubkey_tweak_mul (eckey_impl.h:130-139) returns 0?"
    why: "Separates the public wrapper in p521_impl.h from the internal helper in eckey_impl.h."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - title: "Verify p521_mul_acc carry propagation loop bounds across all callers in scalar_impl.h"
    question: "Do all callers of p521_mul_acc in p521/src/scalar_impl.h:130-147 pass acc_len >= an + bn so no final carry is silently dropped?"
    why: "Extends the constant-time audit of p521_mul_acc in TASK-089264 to verify full carry retention."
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

In an archived null-result note on 521-bit limb constants in `rbitcoin-org/libsecp521r1`, a follow-up rationale at line 64 states that `p521_ecmult_const` is used in `"secp521r1_ec_pubkey_tweak_mul (eckey_impl.h:135)"`.

## The issue

This discrepancy is an objective wrong-file and wrong-function citation in the archived note, not a flaw in `rbitcoin-org/libsecp521r1` or the SHRINCS protocol. At pinned commit `5576d1da62415864b2046e0e208ad63f89d95258`, `secp521r1_ec_pubkey_tweak_mul` does not appear anywhere in `p521/src/eckey_impl.h`. The public API `secp521r1_ec_pubkey_tweak_mul` is defined at `p521/src/p521_impl.h:728`, whereas `p521/src/eckey_impl.h:130-139` defines the static internal helper `p521_eckey_pubkey_tweak_mul` (whose line 135 calls `p521_ecmult_const`).

## Does it matter

Conflating the public API wrapper `secp521r1_ec_pubkey_tweak_mul` (`p521_impl.h:728`, which validates arguments, parses scalars, and zeroes failed pubkeys) with the internal helper `p521_eckey_pubkey_tweak_mul` (`eckey_impl.h:130-139`) breaks API-boundary traceability for reviewers auditing public-vs-internal contracts. The C code itself is unaffected.

## What would fix it

Update line 64 of the archived note either to cite `p521_eckey_pubkey_tweak_mul (eckey_impl.h:135)` or to cite `secp521r1_ec_pubkey_tweak_mul (p521_impl.h:728)`.

## Words I introduce

None.

---

## Detailed Discrepancy Analysis

- **`graveyard/GRV-083952.md` line 64** cites `secp521r1_ec_pubkey_tweak_mul (eckey_impl.h:135)`.
- `p521/src/eckey_impl.h` (blob `ffa2d7c46d333bc5c2ac4d9864092369fae28f3c`) has **0 matches** for `secp521r1_ec_pubkey_tweak_mul`; lines `130-139` define `static int p521_eckey_pubkey_tweak_mul`.
- Public `secp521r1_ec_pubkey_tweak_mul` is defined at `p521/src/p521_impl.h:728` (blob `96863a2cd061c76388cd4fe181b1edc6cbefa648`).

## Task Answer (`TASK-089264`)

Yes: for fixed `(acc_len, an, bn)`, `p521_mul_acc` (`p521/src/scalar_impl.h:130-147`) is strictly constant-time in control flow and memory access. Every loop bound (`i < an`, `j < bn`, `j < acc_len`) and array index (`a[i]`, `b[j]`, `acc[i + j]`, `acc[j]`) depends solely on public dimensions, and arithmetic uses branchless `p521_mul64`, `p521_u64_add3`, and `p521_u64_addc` (with 32-bit half carry logic on non-int128 builds to avoid secret-dependent carry branches).
