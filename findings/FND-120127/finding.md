---
id: "FND-120127"
type: "finding"
title: "p521_scalar_cond_negate jumps on its flag in gcc -O0 and -Og builds, so make check-ctime fails there"
summary: "In libsecp521r1, gcc 14.2 at -O0 or -Og compiles the return expression of p521_scalar_cond_negate to a conditional jump on flag. The library's own Valgrind harness then reports three secret-dependent jumps and make check-ctime exits with an error; -O1 and above and clang are clean."
authors: [81634424]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-925591"
lease: "LSE-131885"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml (severity-3): a deviation with no plausible path to a broken property. The jump exposes one bit per call (in the only non-test caller, whether the ECDSA s value was negated), which is not known to help recover a key, and it occurs only in builds without optimisation. It is above informational because it is a measured code-generation difference in a function the README lists as constant time, and because the documented verification command fails in those builds."
claim: "Under rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 built with gcc 14.2.0 on x86-64 at -O0 or -Og, the statement return 2 * (flag == 0) - 1 in p521_scalar_cond_negate (p521/src/scalar_impl.h:543) is compiled to a compare and conditional jump on flag; with flag derived from secret data, Valgrind reports the jump at ctime_tests.c:102 and in both ECDSA signing calls, and make check-ctime exits with error 42, contrary to p521/README.md:65-71, which lists constant-time scalar arithmetic as verified under Valgrind ctime_tests."
targets:
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "The library is built with gcc at -O0 or -Og (for example a debug build, or CFLAGS passed to the pinned Makefile, whose default is -O2). Observed with gcc 14.2.0 on x86-64 Linux only; other gcc versions and other targets were not tried."
  - "The flag argument is secret. In the pinned sources the only caller outside the tests is p521_ecdsa_sig_sign (p521/src/ecdsa_impl.h:206), where flag is whether s exceeds n/2 before normalisation; the pin description places the ECDSA module outside its consensus-critical set."
  - "Valgrind memcheck reports a conditional jump that depends on bytes marked undefined; this shows a data-dependent branch in the machine code, not a measured timing difference."
evidence: "Compiled the unmodified pinned tree and ran its own harness. (1) make CFLAGS='-O0 -g' check-ctime and make CFLAGS='-Og -g' check-ctime each end with three Valgrind reports at scalar_impl.h:543 and make error 42; CFLAGS='-O2 -g' gives 0 reports. (2) A hand-built matrix of ctime_tests.c: gcc -O0 and -Og report (also with USE_FORCE_WIDEMUL_INT64 and USE_FORCE_WIDEMUL_INT128_STRUCT); gcc -O1, -Os, -O2, -O3 and clang 19 at -O0, -O1, -O2, -Os report nothing; gcc -O1 with if-conversion disabled reports again. (3) objdump of the -O0 build shows cmpl $0x0 on the stack slot of flag followed by jne and two constant loads. (4) Control: on a copy with line 543 changed to return 1 - 2 * flag, the same two make commands give 0 reports and make check-tests passes. Commands, the Valgrind output, the matrix and the disassembly are in evidence/reproduce.txt."
evidence_receipts:
  - claim: "p521_scalar_cond_negate ends with return 2 * (flag == 0) - 1, a comparison on the plain int parameter."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Source reading at the pinned commit."
  - claim: "With gcc 14.2 -O0 or -Og the pinned ctime_tests.c gives three Valgrind reports, all at scalar_impl.h:543, and make check-ctime fails."
    pin_index: 1
    method: "runner"
    result: "supports"
    limitations: "Own machine, gcc 14.2.0 and Valgrind 3.24 on x86-64 Linux only; not the project's isolated runner."
    evidence_path: "findings/FND-120127/evidence/reproduce.txt"
  - claim: "The README lists constant-time scalar arithmetic among the paths verified under Valgrind ctime_tests and gives make check-ctime as the command."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "The README does not name the optimisation levels it covers."
finder_confidence: 0.9
prior_art: "Searched findings/ and graveyard/ on upstream/main for cond_negate, scalar_impl.h:543, ctime_tests and check-ctime together with -O0 and -Og, searched pull-request titles for cond_negate, and ran MCP duplicate_check on the title (no duplicate). Earlier records on this function are source-level: GRV-073736 (behaviour for a flag outside 0 and 1), GRV-078938 (the volatile barrier in p521_scalar_cmov, with gcc 14.2 code generation at optimising levels) and GRV-080256 (the ternary in the test-only scalar_low_impl.h twin). None of them ran the pinned ctime harness at -O0 or -Og or looked at the return expression in the main implementation. This finding differs by reporting a measured failure of the pinned harness and naming the statement that causes it."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "537-544"
    symbol: "p521_scalar_cond_negate"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L537-L544"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ctime_tests.c"
    blob: "ae2df246c225fc0d39776ca1858ed25c598b32b4"
    lines: "92-114"
    symbol: "run_field_scalar_group_ctime_tests"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ctime_tests.c#L92-L114"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "65-84"
    symbol: "Constant-time secret paths"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L65-L84"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-078938"
    note: "Earlier source-level record on the volatile barrier in p521_scalar_cmov with gcc 14.2 code generation at optimising levels; this finding reports the neighbouring return expression at -O0 and -Og, which has no barrier."
  - type: "cites"
    target: "GRV-073736"
    note: "Earlier record on p521_scalar_cond_negate for a flag outside 0 and 1; this finding concerns valid flags and compiler output."
---

## What the text says

p521/README.md, lines 65-71, lists "constant-time scalar arithmetic" among the constant-time secret paths and
says they are "verified under Valgrind `ctime_tests`"; line 84 gives `make check-ctime` as the command. In
p521/src/scalar_impl.h, lines 537-544, `p521_scalar_cond_negate` negates a scalar when `flag` is 1 and then
returns `2 * (flag == 0) - 1`.

## The issue

This is about the libsecp521r1 P-521 library, not the SHRINCS scheme. Built with gcc 14.2 at `-O0` or `-Og`,
that return expression becomes a compare and a conditional jump on `flag`. `ctime_tests.c` passes a `flag` taken
from bytes it marks as secret (line 102), and ECDSA signing passes whether `s` is high, so Valgrind reports the
jump and `make check-ctime` fails with three reports. At `-O1` and above, and with clang, there is no report.

## Does it matter

Little. The jump reveals one bit per call: in ECDSA signing, whether `s` was negated. No other secret-dependent
jump shows up in these builds. But the documented check does not pass for unoptimised or debug builds, and
nothing in the build files rules those out.

## What would fix it

Return `1 - 2 * flag`, which needs no comparison; with that one-line change the harness passes at `-O0` and
`-Og`. Alternatively, state that secret-handling builds need `-O1` or higher.

## Words I introduce

None.

## Details

### The statement

`p521_scalar_cond_negate` (p521/src/scalar_impl.h:537-544) computes the negation, selects it with
`p521_scalar_cmov(r, &neg, flag)` and ends with:

> return 2 * (flag == 0) - 1;

Source: rbitcoin-org/libsecp521r1, p521/src/scalar_impl.h line 543 at commit
5576d1da62415864b2046e0e208ad63f89d95258, MIT licence.

`p521_scalar_cmov` reads its flag through a `volatile` copy before building a mask, so the selection itself stays
free of branches. The return expression uses the plain `int` parameter in a comparison. A compiler may turn
`2 * (flag == 0) - 1` into "1 if flag is 0, else -1", and gcc does so before its later passes would turn that
back into straight-line code; at `-O0` and `-Og` those later passes do not run.

### What was run

Unmodified sources from a `git archive` of the pinned commit; gcc (Debian 14.2.0-19) 14.2.0, Debian clang
19.1.7, Valgrind 3.24.0, x86-64 Linux; every built binary run under a seccomp filter that denies socket creation.

| Build of `ctime_tests.c` | Valgrind reports | Site |
|---|---|---|
| `make CFLAGS='-O0 -g' check-ctime` | 3, make error 42 | scalar_impl.h:543 |
| `make CFLAGS='-Og -g' check-ctime` | 3, make error 42 | scalar_impl.h:543 |
| `make CFLAGS='-O2 -g' check-ctime` (default level) | 0 | - |
| gcc `-O1`, `-Os`, `-O3` | 0 | - |
| gcc `-O0` with `USE_FORCE_WIDEMUL_INT64` or `USE_FORCE_WIDEMUL_INT128_STRUCT` | 3 | scalar_impl.h:543 |
| gcc `-O1 -fno-if-conversion -fno-if-conversion2 -fno-tree-ter` | 5 | scalar_impl.h:543 |
| clang `-O0`, `-O1`, `-O2`, `-Os` | 0 | - |

The three reports at `-O0` come from `ctime_tests.c:102` (the direct call with a secret-marked flag) and from
`p521_ecdsa_sig_sign` (ecdsa_impl.h:206) reached through `secp521r1_ecdsa_sign` (ctime_tests.c:201) and
`secp521r1_ecdsa_sign_recoverable` (ctime_tests.c:208). The `-O0` machine code at the end of the function is a
`cmpl $0x0` on the stack slot holding `flag`, a `jne`, and two constant loads of 1 and -1.

No other site is reported: once line 543 is changed (below), the whole harness is clean at `-O0` and `-Og`.

### Control

On a copy of the tree with line 543 replaced by `return 1 - 2 * flag;` (same value for flag 0 and 1, which the
function already requires through `VERIFY_CHECK(flag == 0 || flag == 1)`), `make CFLAGS='-O0 -g' check-ctime`
and `make CFLAGS='-Og -g' check-ctime` both end with 0 reports, and `make CFLAGS='-O0' check-tests` passes.

### Reach

- Callers at the pinned commit: `p521_ecdsa_sig_sign` (ecdsa_impl.h:206, return value unused) and the tests.
  Schnorr signing, key generation, tweaking and ECDH do not call it, and an own Valgrind run of the Schnorr and
  adaptor signers at `-O0` gave no report.
- The bit exposed in ECDSA signing is whether `s` was above n/2 before normalisation. In a recoverable signature
  the same bit is folded into the recovery id. I know of no way to use this single bit against the key.
- The pinned Makefile defaults to `-O2` (`CFLAGS ?= -O2`) and the pinned CI script (p521/ci/ci.sh) adds `-O2`
  when the caller's flags name no level, so the default configuration is not affected. Both accept caller-supplied
  flags, and neither rejects `-O0` or `-Og`.

### Limits of this report

- One compiler version and one architecture. Other gcc releases may or may not produce the jump.
- Valgrind shows the dependence of a jump on marked bytes; no timing measurement was made.
- The 32-bit x86 build could not be run under Valgrind on this machine.
