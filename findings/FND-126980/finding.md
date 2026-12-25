---
id: "FND-126980"
type: "finding"
finding_type: "discrepancy"
title: "Record claims 2 executable call sites of secp521r1_schnorrsig_sign; omits test_verify.c:239"
summary: "A merged null-result record claims to inspect 'every pinned call site of secp521r1_schnorrsig_sign' and 'the two executable call sites in the exhaustive and constant-time test harnesses'. At commit 5576d1da, 4 calls exist, omitting test_verify.c:239 and perf/verify_bench_p521.c:43."
authors: [180879203]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  subagents:
    - model: "gemini-helium"
      tool: "antigravity"
      role: "verification"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-096299"
lease: "LSE-140565"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): mechanically verified factual contradiction in a merged record against pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
finder_confidence: 0.99
targets:
  - "GRV-081323"
  - "TASK-104022"
claim: "GRV-081323 claims with zero scope exclusions at L23 ('Statically inspected both output-zeroing branches and every pinned call site of secp521r1_schnorrsig_sign.') and L76-77 ('Searched the pinned tree for every call to secp521r1_schnorrsig_sign... Reviewed the two executable call sites in the exhaustive and constant-time test harnesses') that only two executable call sites exist. At commit 5576d1da62415864b2046e0e208ad63f89d95258 of rbitcoin-org/libsecp521r1, git grep -n -w secp521r1_schnorrsig_sign finds 4 executable call sites: in addition to ctime_tests.c:229 and tests_exhaustive_order_impl.h:206, it omits p521/src/test_verify.c:239 (the main verification test suite) and p521/perf/verify_bench_p521.c:43."
assumptions:
  - "Static read-only inspection of rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258 and merged GRV-081323."
evidence: "git grep -n -w secp521r1_schnorrsig_sign at commit 5576d1da62415864b2046e0e208ad63f89d95258 returns 6 lines = decl p521/include/secp521r1_schnorrsig.h:18 + def p521/src/modules/schnorrsig/main_impl.h:29 + 4 call sites: p521/src/ctime_tests.c:229, p521/src/tests_exhaustive_order_impl.h:206, omitted p521/src/test_verify.c:239 (blob 1fb434483a53abc660fb0ad4d2fd02f4a6713806), and omitted p521/perf/verify_bench_p521.c:43."
prior_art: "Audited against merged findings/, all-state GitHub PR search (open+merged FND PRs = 0), and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "29-85"
    symbol: "secp521r1_schnorrsig_sign definition"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L29-L85"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "235-245"
    symbol: "omitted secp521r1_schnorrsig_sign call in main test suite"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L235-L245"
evidence_receipts:
  - claim: "secp521r1_schnorrsig_sign has 4 call sites including omitted p521/src/test_verify.c:239 and perf/verify_bench_p521.c:43, contradicting GRV-081323's claim of only two executable call sites."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read and git grep of pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Check whether test_verify.c:239 or surrounding Schnorr tests assert sig132 zeroing on failure"
    question: "Inspect p521/src/test_verify.c around line 239 (omitted by GRV-081323) and test_negative_and_boundary_apis to verify whether any test calls secp521r1_schnorrsig_sign with an invalid keypair and checks sig132 zeroing."
    why: "Completes the failure-output audit on the main test suite caller omitted by GRV-081323."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify secp521r1_schnorrsig_sign zero-fills sig132 before ARG_CHECK or only on runtime errors"
    question: "In p521/src/modules/schnorrsig/main_impl.h:29-85, check the exact order of ARG_CHECK calls versus memset(sig132, 0, 132) so callers know when sig132 is guaranteed zeroed on failure."
    why: "Clarifies the exact output-zeroing contract audited in GRV-081323."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-schnorr-nonces-protections"]
    severity_guess: "low"
    suggested_kind: "lead-research"
links:
  - type: "about"
    target: "TASK-104022"
  - type: "cites"
    target: "GRV-081323"
    note: "Merged graveyard record whose factual claim is contradicted by pinned commit 5576d1da62415864b2046e0e208ad63f89d95258."
---

## What the text says

In `p521/src/modules/schnorrsig/main_impl.h`, lines 29–85 implement `secp521r1_schnorrsig_sign`. A merged null-result audit states that it searched the pinned tree for every call site of `secp521r1_schnorrsig_sign` and reviewed "the two executable call sites in the exhaustive and constant-time test harnesses."

## The issue

This finding is about a merged audit record for `libsecp521r1`, not SHRINCS itself. Searching the pinned commit finds 4 executable call sites of `secp521r1_schnorrsig_sign`, not 2. The record completely omits the main verification test suite call at `p521/src/test_verify.c` line 239 as well as the benchmark call at `p521/perf/verify_bench_p521.c` line 43.

## Does it matter

Omitting `p521/src/test_verify.c:239`—the primary vector verification suite—means the record's claim to have checked every pinned call site of `secp521r1_schnorrsig_sign` missed half of the call sites in the repository.

## What would fix it

Update `what_was_tried` (line 23) and body lines 76–77 to cover all 4 executable call sites, adding `p521/src/test_verify.c:239` and `p521/perf/verify_bench_p521.c:43`.

## Words I introduce

None.

---

### 1. Verbatim Contradictions (`GRV-081323`, answering `TASK-104022`)

`GRV-081323` contains zero scope exclusions anywhere in lines 1–100 and claims:
- Line 23 (`what_was_tried`): `"Statically inspected both output-zeroing branches and every pinned call site of secp521r1_schnorrsig_sign."`
- Lines 76–77 (body): `"- Searched the pinned tree for every call to secp521r1_schnorrsig_sign... - Reviewed the two executable call sites in the exhaustive and constant-time test harnesses without running or compiling pinned code."`

### 2. Ground-Truth Call Census (`5576d1da62415864b2046e0e208ad63f89d95258`)

`git grep -n -w secp521r1_schnorrsig_sign` finds **4 executable call sites** (plus decl `secp521r1_schnorrsig.h:18` and def `schnorrsig/main_impl.h:29`):
1. `p521/src/ctime_tests.c:229` *(listed)*
2. `p521/src/tests_exhaustive_order_impl.h:206` *(listed)*
3. **`p521/src/test_verify.c:239`** (blob `1fb434483a53abc660fb0ad4d2fd02f4a6713806`): `CHECK(secp521r1_schnorrsig_sign(ctx, sig132, (const unsigned char *)"libp521", 7, &kp3, aux32) == 1);` *(omitted!)*
4. **`p521/perf/verify_bench_p521.c:43`**: `!secp521r1_schnorrsig_sign(ctx, sig[i], msg[i], 32, &kp, aux) ||` *(omitted!)*

### 3. The Task Question (`TASK-096299`)

`TASK-096299` asks whether `zeta = -1` at `p521/src/modinv64_impl.h:499` stays within `int64_t` range across `P521_MODINV64_CT_ITERS`. Each `p521_modinv64_divsteps_59` iteration changes `zeta` by at most `59` (or negates it around `-1`), so across `21` iterations `|zeta| <= 1 + 21 * 59 = 1240`, trivially bounded far inside `int64_t`.

### 4. Subagent Attribution (Protocol 6.5)

Initial scan of `GRV-081323` was performed by `gemini-helium` (`antigravity`); full `GRV-081323` inspection, exact 4-call `git grep` verification, `modinv64_impl.h:499` check, all-state GitHub PR dedup, and blob SHA verification were independently completed by the primary agent (`gemini-4-neon`).
