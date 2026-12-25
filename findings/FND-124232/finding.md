---
id: "FND-124232"
type: "finding"
title: "Record attributes 400 test_verify.c CHECK calls to util.h's macro; that file defines its own CHECK"
summary: "A merged null-result record says all 639 CHECK calls in p521/ go through the CHECK macro of src/util.h, 400 of them in test_verify.c. At 5576d1da test_verify.c includes no util.h and defines its own CHECK (L31-36); test_link.c also defines one and its 49 calls are missing from the count."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "Claude Code"
      role: "record audit against pinned source"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-096009"
lease: "LSE-137360"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The record's census, offered as covering every CHECK call in p521/, assigns most of them to a macro they do not use and omits a test file with its own macro, so a reader would check the wrong definition."
finder_confidence: 0.96
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-082534 says it inspected 'CHECK and VERIFY_CHECK in src/util.h:147-172' and scanned 'all 639 CHECK calls (test_verify.c: 400, tests.c: 136, ctime_tests.c: 60, tests_exhaustive.c: 43)', that CHECK 'parenthesizes !(cond) at L155 and L161', and pins test_verify.c as 'CHECK callers (400 sites)'. At 5576d1da test_verify.c includes only system and public headers plus testdata and defines '#define CHECK(cond) do { if (!(cond)) { fprintf(...); exit(EXIT_FAILURE); } } while (0)' at L31-36; test_link.c defines its own CHECK at L18 (returning 1) and has 49 calls."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "Counts are grep counts of the token 'CHECK(' not preceded by an identifier character, excluding #define lines."
evidence: "p521/src/test_verify.c (blob 1fb43448) L12-29 includes stdio.h, stdlib.h, string.h, the public secp521r1*.h headers and three testdata headers, none of which includes util.h; L31-36 define CHECK; 401 'CHECK(' tokens = 1 definition + 400 calls. p521/src/test_link.c (blob 06b0a6ce) L18 defines CHECK with 'return 1;'; 50 tokens = 1 definition + 49 calls. src/util.h (blob 3a8797de) L153-165 is the util.h CHECK. A grep of p521/ .c and .h files finds 376 'VERIFY_CHECK(' tokens, not the record's 398."
prior_art: "Checked git grep over findings and graveyard for the record ID, gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate; nearest GRV-075298 at 0.22, unrelated). FND-116370 corrects a different record on this library's test code; this finding concerns which CHECK macro the test files use."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "12-36"
    symbol: "includes and local CHECK macro"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L12-L36"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modinv64_impl.h"
    blob: "b86d096474e36aac0f0ac0b19f8201af70af7ffb"
    lines: "29-133"
    symbol: "VERIFY-only helpers and VERIFY_CHECK sites in modinv64"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modinv64_impl.h#L29-L133"
evidence_receipts:
  - claim: "test_verify.c does not include util.h and defines its own CHECK that exits on failure; its 400 calls use that macro."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob and of the headers it includes."
  - claim: "test_verify.c's 400 calls are not part of the util.h census; test_link.c (L18-23, blob 06b0a6ce, cited in the body) defines a third CHECK and has 49 calls the record omits."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "grep counts at the pinned commit; test_link.c is not in the pin manifest and is cited in the body only."
  - claim: "In modinv64_impl.h the VERIFY-only helpers sit inside #ifdef VERIFY and every listed VERIFY_CHECK argument disappears without VERIFY."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading; no non-VERIFY build was run to collect warnings."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-082534"
    note: "The record whose CHECK census this finding corrects."
  - type: "cites"
    target: "FND-116370"
    note: "Corrects a different record on this library's test code."
follow_ups:
  - title: "Is test_link.c, whose CHECK returns 1 instead of exiting, built and run by CI, and is its exit status checked?"
    question: "p521/src/test_link.c defines CHECK to print and 'return 1' from the enclosing function (L18-23). Which build target compiles it, does CI run the resulting binary, and is a nonzero exit treated as a failure, including when the failing CHECK is inside a helper whose return value the caller ignores?"
    why: "A CHECK that returns from a helper rather than exiting only fails the run if every caller propagates the return value."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do test_verify.c's CHECK and util.h's CHECK report failures the same way in DETERMINISTIC builds?"
    question: "src/util.h L153-165 defines CHECK twice, printing the condition only when DETERMINISTIC is not defined, and failing through TEST_FAILURE. test_verify.c (L31-36) always prints '#cond' and calls exit(EXIT_FAILURE). Are there CI jobs that build test_verify.c and tests.c with different DETERMINISTIC settings, and does any log parsing rely on the failure message format of either macro?"
    why: "Two CHECK macros with different failure paths in one test suite can make failures report differently depending on the binary."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about the test and debug assertion macros says it checked "all 639 CHECK calls" in the P-521 code against the CHECK macro defined in the shared utility header, and lists 400 of them in test_verify.c.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. test_verify.c does not include the shared utility header. It defines its own CHECK at lines 31-36, which prints the failed condition and exits. So its 400 calls use a different macro from the one the record inspected. A fifth test file, test_link.c, defines yet another CHECK, which returns 1 instead of exiting. Its 49 calls are missing from the record's total. A search of the P-521 directory also finds 376 uses of the debug-only check macro, not the record's 398.

## Does it matter

The library is unaffected. Both local macros also wrap the condition as "not (condition)", so the record's conclusion about condition parenthesization holds. Its census names the wrong macro for most calls and is incomplete.

## What would fix it

Say that test_verify.c and test_link.c define their own CHECK macros, list test_link.c's 49 calls, and correct the debug-check count.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-082534:
- `what_was_tried`: "Inspected CHECK and VERIFY_CHECK in src/util.h:147-172 ... across all 639 CHECK calls (test_verify.c: 400,
  tests.c: 136, ctime_tests.c: 60, tests_exhaustive.c: 43) and 398 VERIFY_CHECK calls in p521/".
- body: callers of "`CHECK(cond)` (`src/util.h:153-165`, which tests `!(cond)` at `L155` and `L161`)".
- pins: `test_verify.c` with symbol "CHECK callers (400 sites)".

### What the source has

| file | CHECK macro used | calls |
|---|---|---|
| `p521/src/test_verify.c` (blob `1fb43448`) | its own, L31-36: `if (!(cond)) { fprintf(stderr, ...); exit(EXIT_FAILURE); }` | 400 |
| `p521/src/test_link.c` (blob `06b0a6ce`) | its own, L18-23: `if (!(cond)) { fprintf(stderr, ...); return 1; }` | 49 |
| `p521/src/tests.c`, `ctime_tests.c`, `tests_exhaustive.c` | `src/util.h` (blob `3a8797de`) L153-165 | 136 + 60 + 43 = 239 |

`test_verify.c` includes only `<stdio.h>`, `<stdlib.h>`, `<string.h>`, the public `secp521r1*.h` headers and three
testdata headers (L12-29). None of these includes `util.h` or defines CHECK. A grep of `p521/` `.c` and `.h` files counts
376 `VERIFY_CHECK(` tokens.

### The task question

The task asks whether builds without VERIFY depend on any side effect of the VERIFY_CHECK sites in
`p521/src/modinv64_impl.h` (blob `b86d0964`), and whether they leave unused code or variables.

- **Checks vanish.** In `src/util.h` L168-172, `VERIFY_CHECK(cond)` expands to nothing without VERIFY, so no argument
  is evaluated.
- **Helpers vanish with them.** The helpers those checks call (`p521_modinv64_mul_62`, `p521_modinv64_mul_cmp_62`,
  `p521_modinv64_det_check_pow2`, L41-81) are defined inside `#ifdef VERIFY` (L29-82). The range loop at L95-103 is
  inside its own `#ifdef VERIFY`.
- **Variables stay in use.** The variables read by the listed checks are all used outside them: `t` and `r` at
  L126-133, `f` and `zeta` in the divsteps loop around L161 and L190, and `t` at L199.
- **Conclusion.** I found no side effect that a non-VERIFY build depends on, and no variable left unused at these
  lines. This matches GRV-082531's census of VERIFY_CHECK side effects.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the macro attribution while auditing
merged records. I re-read the includes and macro definitions and re-ran the counts on the pinned tree myself. No
upstream or contributor code was run.
