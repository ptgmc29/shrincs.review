---
id: "FND-125814"
type: "finding"
title: "Record says SECP256K1_RESTRICT is empty in C89 builds; with GCC, Clang or MSVC it expands to __restrict"
summary: "A merged null-result record says SECP256K1_RESTRICT 'expands empty in C89 and VERIFY builds' and that restrict would break C89 portability. In src/util.h L197-212 pre-C99 builds get __restrict__ (GCC/Clang) or __restrict (MSVC 1400+); it is empty only for VERIFY or other compilers."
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
task: "TASK-108370"
lease: "LSE-139391"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The library builds with -std=c89 (p521/Makefile L19), so the record's statement means a reader would think the restrict qualifier on p521_fe_mul's b operand has no effect in the library's own release build, when under GCC or Clang it does."
finder_confidence: 0.97
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-083474 says 'SECP256K1_RESTRICT also expands empty in C89 and VERIFY builds (src/util.h:199-213)' and that adding restrict to r or a 'would trigger ISO C99 6.7.3.1 UB and break C89 portability'. In src/util.h L197-212: if SECP256K1_BUILD and VERIFY, empty; otherwise, when __STDC_VERSION__ is absent or below 199901L, '__restrict__' under __GNUC__, '__restrict' under _MSC_VER >= 1400, empty only for other compilers; C99 and later get 'restrict'. p521_impl.h L10-11 define SECP256K1_BUILD, so the VERIFY half is right."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "The library's own build flags are those of p521/Makefile L19 (WARN = -std=c89 -pedantic ...), cited in the body because the Makefile is not in the pin manifest."
evidence: "src/util.h (blob 3a8797de) L197-212: '#if defined(SECP256K1_BUILD) && defined(VERIFY) / # define SECP256K1_RESTRICT / #else / # if (!defined(__STDC_VERSION__) || (__STDC_VERSION__ < 199901L) ) / #  if defined(__GNUC__) / #   define SECP256K1_RESTRICT __restrict__ / #  elif (defined(_MSC_VER) && _MSC_VER >= 1400) / #   define SECP256K1_RESTRICT __restrict / #  else / #   define SECP256K1_RESTRICT / ... # else / #  define SECP256K1_RESTRICT restrict'. p521_impl.h (blob 96863a2c) L10-11 define SECP521R1_BUILD and SECP256K1_BUILD. field_impl.h (blob 9f6f1c1b) L254-266 p521_fe_mul declares b SECP256K1_RESTRICT with VERIFY_CHECK(r != b) and VERIFY_CHECK(a != b)."
prior_art: "Checked git grep over findings and graveyard for the record ID (none), gh pr list --state all (only the record's own PR), and MCP duplicate_check (no duplicate; nearest TASK-095088 on SECP256K1_INLINE at 0.3, a different macro). GRV-080488 and FND-107998, cited by the record, concern aliasing of other helpers; FND-108311 is a prior finding on this field target. This finding corrects only the macro expansion statement."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "196-212"
    symbol: "SECP256K1_RESTRICT definition"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L196-L212"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "10-11"
    symbol: "SECP256K1_BUILD definition"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L10-L11"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_impl.h"
    blob: "9f6f1c1bad342f4ead756bc1c4dcf19c797b9d46"
    lines: "254-266"
    symbol: "p521_fe_mul with SECP256K1_RESTRICT b"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_impl.h#L254-L266"
evidence_receipts:
  - claim: "Without VERIFY, a pre-C99 build defines SECP256K1_RESTRICT as __restrict__ under GCC/Clang and __restrict under MSVC 1400+, and as empty only for other compilers."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the preprocessor conditions; no compiler was run."
  - claim: "The library translation unit defines SECP256K1_BUILD, so VERIFY builds get the empty macro, as the record says for that half."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "p521_fe_mul's b operand carries the qualifier, and a grep of all 121 p521_fe_mul calls finds no call with r == b or a == b."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Text grep over p521/src call sites with three plain arguments; calls through macros or pointers would need separate checking."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-083474"
    note: "The record whose macro-expansion statement this finding corrects."
  - type: "cites"
    target: "FND-108311"
    note: "Prior finding on this field target."
follow_ups:
  - title: "Which test binaries are built without VERIFY, so the active __restrict__ form of p521_fe_mul is exercised by any test?"
    question: "SECP256K1_RESTRICT is empty when SECP256K1_BUILD and VERIFY are both defined (src/util.h L197-199) and becomes __restrict__ otherwise under GCC/Clang. The unit tests, exhaustive tests and fuzz harness may be compiled with -DVERIFY. Which of the p521 test and benchmark binaries built by p521/Makefile or the CI scripts are compiled without VERIFY, so that code generated with the restrict qualifier on p521_fe_mul's b operand is actually run by a test?"
    why: "If every test binary defines VERIFY, the release-build code generation that depends on restrict is never tested, only the shipped library uses it."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does any p521 source file use the C99 restrict keyword or other C99 syntax that -std=c89 -pedantic would reject?"
    question: "The library builds with -std=c89 -pedantic (p521/Makefile L19) and relies on SECP256K1_RESTRICT to spell restrict portably (src/util.h L197-212). Do any p521/src or p521/include files use the bare restrict keyword, declarations after statements, // comments, or other C99-only constructs that a C89 pedantic build would warn about, and does CI treat those warnings as errors?"
    why: "A stray C99 construct would be caught only if a C89 pedantic build with warnings as errors runs in CI."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about aliasing in the field multiply kernels says the library's restrict macro (SECP256K1_RESTRICT) "expands empty in C89 and VERIFY builds", and that adding restrict to the kernels would break C89 portability.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The macro's definition (src/util.h, lines 197-212) is empty only in debug (VERIFY) builds of the library. In other builds compiled as C89 or earlier, it expands to the compiler's own restrict keyword: `__restrict__` under GCC and Clang, `__restrict` under recent MSVC. It is empty only on other compilers. The library is built with `-std=c89` (p521/Makefile, line 19), so in the usual release build the macro is active. The macro is itself the library's portable way to write restrict in C89.

## Does it matter

The library is unaffected and the record's aliasing conclusion still holds. A reader would wrongly believe the restrict qualifier on the multiply's second operand has no effect in release builds, so release-only aliasing assumptions would be overlooked.

## What would fix it

Say that the macro is empty in VERIFY builds and on compilers without a restrict extension, and is `__restrict__` or `__restrict` in C89 release builds with GCC, Clang or MSVC.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-083474:
- `where_it_broke`: "adding restrict to r or a would trigger ISO C99 6.7.3.1 UB and break C89 portability (util.h:199-213)".
- body: "`SECP256K1_RESTRICT` also expands empty in C89 and `VERIFY` builds (`src/util.h:199-213`)."

### What the source has

`src/util.h` (blob `3a8797de`) L196-212:

    /* Macro for restrict, when available and not in a VERIFY build. */
    #if defined(SECP256K1_BUILD) && defined(VERIFY)
    # define SECP256K1_RESTRICT
    #else
    # if (!defined(__STDC_VERSION__) || (__STDC_VERSION__ < 199901L) )
    #  if defined(__GNUC__)
    #   define SECP256K1_RESTRICT __restrict__
    #  elif (defined(_MSC_VER) && _MSC_VER >= 1400)
    #   define SECP256K1_RESTRICT __restrict
    #  else
    #   define SECP256K1_RESTRICT
    #  endif
    # else
    #  define SECP256K1_RESTRICT restrict
    # endif
    #endif

`p521/src/p521_impl.h` (blob `96863a2c`) L10-11 define `SECP521R1_BUILD` and `SECP256K1_BUILD`, so the VERIFY branch applies
to the library in debug builds. `p521/Makefile` L19 sets `WARN = -std=c89 -pedantic ...`, so a GCC or Clang release
build takes the `__restrict__` branch.

### The task question

The task asks whether all callers of `p521_fe_mul` uphold the restrict contract on `b` when VERIFY is off.

- **The contract.** `p521/src/field_impl.h` (blob `9f6f1c1b`) L254-266 declare `b` as `const p521_fe * SECP256K1_RESTRICT`
  and assert `r != b` and `a != b` only under VERIFY.
- **The callers.** A grep of all direct `p521_fe_mul(r, a, b)` calls in `p521/src` finds 121 calls. None has `r == b`
  or `a == b`; 34 have `r == a`, which the qualifier on `b` does not forbid.
- **Release builds.** In release builds, where `b` is `__restrict__`, no direct caller violates the contract. The
  record's count of 34 in-place calls agrees.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the statement while auditing merged
records. I read the macro, the build definition and the multiply wrapper in the pinned tree and counted the call sites
with my own script. No upstream or contributor code was run.
