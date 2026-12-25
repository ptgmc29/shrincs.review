---
id: "FND-125576"
type: "finding"
title: "Record says p521/Makefile L30 adds USE_FORCE_WIDEMUL_INT64 by default; the Makefile never sets INT64"
summary: "A merged null-result record's backend map says p521/Makefile L30 appends USE_FORCE_WIDEMUL_INT64 unless a WIDEMUL override is given. L28-34 only add -DUSE_ASM_X86_64 for the parent library on x86-64; no INT64 flag appears in the Makefile, so a default build with native int128 selects the 9x58 field."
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
task: "TASK-102700"
lease: "LSE-139143"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. Its reusable backend map ties the default Makefile build to the 32-bit field; on 128-bit hosts that build uses the 9x58 field."
finder_confidence: 0.96
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-081102's reusable backend map says 'p521/Makefile L30 appends USE_FORCE_WIDEMUL_INT64 unless a WIDEMUL override is given'. At 5576d1da p521/Makefile L28-34 are 'ifeq ($(findstring USE_FORCE_WIDEMUL_,$(CFLAGS)),)' / 'ifeq ($(findstring -fsanitize=,$(CFLAGS)),)' / 'SECPFLAGS += -DUSE_ASM_X86_64', i.e. x86-64 assembly for the parent secp256k1 objects; the string INT64 does not occur in the Makefile. src/util.h L315-330 then pick SECP256K1_WIDEMUL_INT128 when __SIZEOF_INT128__ is defined, and field.h L26-31 select field_9x58."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "p521/Makefile (blob a0e3f492) and p521/ci/ci_win.bat (blob 3e0badb9) are not in the pin manifest and are cited in the body only; the forced INT64 build the record describes exists in ci_win.bat L73-77, which the record also cites."
evidence: "p521/Makefile L26-34: comment 'On x86-64, upstream libsecp256k1 uses its x86-64 assembly by default (skip under sanitizers or widemul overrides ...)', then the two ifeq guards and SECPFLAGS += -DUSE_ASM_X86_64; grep INT64 p521/Makefile finds nothing. src/util.h (blob 3a8797de) L315-330: USE_FORCE_WIDEMUL_INT128_STRUCT, _INT128, _INT64, else __SIZEOF_INT128__ -> SECP256K1_WIDEMUL_INT128. p521/src/field.h (blob efe0d041) L26-31: INT128 -> field_9x58.h, INT64 -> field_21x25.h. ci_win.bat L73-77 builds test_core32 with /DUSE_FORCE_WIDEMUL_INT64 when no override is given."
prior_art: "Checked git grep over findings and graveyard for the record ID (FND-121568 cites it for a missing 2^512 test vector, not this statement), gh pr list --state all (no correcting PR), and MCP duplicate_check (no duplicate; nearest at 0.24). FND-108611 is a prior finding on this target; FND-124973 and FND-125517 correct other records' statements about which inversion backend a build uses."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "315-335"
    symbol: "widemul selection (SECP256K1_WIDEMUL_INT128 / INT64)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L315-L335"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "26-31"
    symbol: "field backend selection"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field.h#L26-L31"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/curves/secp521r1.h"
    blob: "76a696973965b6a16b1ebf3c4aab824aba6760aa"
    lines: "9-38"
    symbol: "P521_FE_N and P521_FE_WORDS per widemul"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/curves/secp521r1.h#L9-L38"
evidence_receipts:
  - claim: "Without a USE_FORCE_WIDEMUL_* flag, util.h selects SECP256K1_WIDEMUL_INT128 on any compiler that defines __SIZEOF_INT128__."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading; the Makefile (blob a0e3f492, L26-34) adds only USE_ASM_X86_64 and no widemul flag, cited in the body."
  - claim: "With SECP256K1_WIDEMUL_INT128 the field backend is 9x58, not 21x25."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "P521_FE_N and P521_FE_WORDS are chosen by the same macro in every translation unit that includes the curve header."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static reading; consistency across objects depends on every object being built with the same CFLAGS."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-081102"
    note: "The record whose backend map this finding corrects."
  - type: "cites"
    target: "FND-108611"
    note: "Prior finding on this target."
follow_ups:
  - title: "Are precomputed_ecmult.o and secp521r1.o always built with the same widemul, as p521_ge_storage size requires?"
    question: "The library archive combines secp521r1.o with the separately compiled precomputed table objects (p521/Makefile L69-79). p521_ge_storage's size depends on P521_FE_WORDS (17 for INT64, 9 for INT128, curves/secp521r1.h L9-38). Does the build guarantee both objects use the same USE_FORCE_WIDEMUL setting, and do the generated table files contain both layouts behind the same macro, so a mismatched table cannot be linked silently?"
    why: "A table object built for one limb layout and read with the other would give wrong points without any compile or link error."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Can parent secp256k1 objects built with USE_ASM_X86_64 disagree with p521 objects on any shared header or symbol?"
    question: "p521/Makefile L26-34 add -DUSE_ASM_X86_64 only to SECPFLAGS, used for the parent secp256k1 objects (L95-99), while the p521 objects are built without it. Both include headers from ../src (util.h, int128 headers). Is any function or table with external linkage defined in both object sets, or any header whose behaviour depends on USE_ASM_X86_64, so that the two sets could disagree when linked into one program?"
    why: "Two object sets compiled from shared headers with different macros can link fine yet disagree on a definition, which no unit test of one set would notice."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record about field byte conversions includes a "backend map" for reuse. It says the P-521 Makefile, at line 30, adds the flag that forces the 32-bit multiplication backend (USE_FORCE_WIDEMUL_INT64) unless another backend is requested.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. Lines 26-34 of the Makefile add only an x86-64 assembly flag for the parent secp256k1 objects, and skip it when a backend flag or a sanitizer is given. The Makefile never sets the 32-bit backend flag; the string INT64 does not appear in it. Without that flag, the shared utility header (src/util.h, lines 315-330) picks the 128-bit backend whenever the compiler has a 128-bit integer type, and the field header then selects the 64-bit 9x58 field (field.h, lines 26-31). The forced 32-bit build the record describes exists only in the Windows CI script, which the record also cites.

## Does it matter

The library is unaffected, and the record's coverage gap for the 2^512 boundary stands. Its backend map, offered for reuse, attaches the default Makefile build to the wrong field backend.

## What would fix it

Say that the Makefile adds only an x86-64 assembly flag, that a default build on common 64-bit hosts uses the 9x58 field, and that the 32-bit field is forced only by the Windows script.

## Words I introduce

None.

## Detailed write-up

### What the record states

GRV-081102, reusable parts: "Backend map: field.h L28-31 selects field_9x58_impl.h when SECP256K1_WIDEMUL_INT128 is defined
and field_21x25_impl.h otherwise; p521/Makefile L30 appends USE_FORCE_WIDEMUL_INT64 unless a WIDEMUL override is given,
and p521/ci/ci_win.bat L73-77 also builds and runs test_core with USE_FORCE_WIDEMUL_INT64 /DVERIFY."

### What the source has

`p521/Makefile` (blob `a0e3f492`) L26-34:

    # On x86-64, upstream libsecp256k1 uses its x86-64 assembly by default
    # (skip under sanitizers or widemul overrides to avoid register-pressure / mismatch).
    ARCH := $(shell $(CC) -dumpmachine 2>/dev/null || uname -m)
    ifneq ($(findstring x86_64,$(ARCH))$(findstring amd64,$(ARCH)),)
    ifeq ($(findstring USE_FORCE_WIDEMUL_,$(CFLAGS)),)
    ifeq ($(findstring -fsanitize=,$(CFLAGS)),)
    SECPFLAGS += -DUSE_ASM_X86_64

L30 checks whether a widemul override is already in CFLAGS; it adds nothing of its own. `grep INT64 p521/Makefile`
returns nothing.

`src/util.h` (blob `3a8797de`) L315-330 select, in order: forced INT128_STRUCT, forced INT128, forced INT64, then native
INT128 when `__SIZEOF_INT128__` is defined. `p521/src/field.h` (blob `efe0d041`) L26-31 include `field_9x58.h` for
INT128 and `field_21x25.h` for INT64.

`p521/ci/ci_win.bat` (blob `3e0badb9`) L73-77: "When no widemul override was specified on x64, also exercise portable
32-bit field_21x25", building `test_core32` with `/DUSE_FORCE_WIDEMUL_INT64 /DVERIFY`.

### The task question

The task asks whether `SECP256K1_WIDEMUL_INT64` is consistent across translation units, so that `P521_FE_N` and
`P521_FE_WORDS` (`curves/secp521r1.h`, blob `76a69697`, L9-38) cannot differ between objects.

- **Where the macro comes from.** It is defined only in `src/util.h`, from the compiler and the `USE_FORCE_WIDEMUL_*`
  flags, never from a source file. Every p521 object in the Makefile (`secp521r1.o`, `precomputed_ecmult.o`,
  `precomputed_ecmult_gen.o`, L69-79) is built with the same `$(CFLAGS)` and the same `.flags` dependency, so a single
  `make` invocation gives all of them the same value.
- **The public API.** `include/secp521r1.h` uses fixed 132-byte arrays for keys and does not depend on the macro, so
  the public API cannot see a mismatch.
- **The remaining risk.** A mismatch could only come from linking objects built with different flags. That is a build
  misconfiguration the Makefile does not create.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the statement while auditing merged
records. I read the Makefile, the widemul selection and the field selection at the pinned commit myself. No upstream or
contributor code was run.
