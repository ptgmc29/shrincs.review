---
id: "FND-126703"
type: "finding"
title: "Record says the root CMake and configure builds compile the P-521 library files; they build no P-521 code"
summary: "A merged null-result record says p521/Makefile, p521/ci/ci.sh, CMakeLists.txt and configure.ac pass identical flags to the three P-521 library files. At 5576d1da the root CMakeLists.txt, src/CMakeLists.txt, configure.ac and Makefile.am never compile a P-521 file; the p521 Makefile and CI scripts do."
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
task: "TASK-097523"
lease: "LSE-140287"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly mislead a reader. One of the record's protection layers credits two build systems with keeping the P-521 translation units consistent, but those build systems never compile them; a reader would look for widemul consistency in the wrong place. The record's conclusion holds through the p521 Makefile and CI scripts."
finder_confidence: 0.98
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
claim: "GRV-083061 says in where_it_broke (2) that 'p521/Makefile (.flags tracking), p521/ci/ci.sh, CMakeLists.txt, and configure.ac pass identical flags to all three library TUs (secp521r1.c, precomputed_ecmult.c, precomputed_ecmult_gen.c)', and its body cites CMakeLists.txt:96-105 and configure.ac:343-359. At 5576d1da git grep -n 'p521\\|secp521' -- CMakeLists.txt src/CMakeLists.txt configure.ac Makefile.am returns nothing; those lines set USE_FORCE_WIDEMUL_* for the secp256k1 build only. The files that compile p521/src/secp521r1.c are p521/Makefile, p521/ci/ci.sh and p521/ci/ci_win.bat."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258; the build files cited are repository files outside the pin's path list and are read at the pinned commit; no upstream code was compiled or run."
evidence: "At 5576d1da: git grep -n 'p521\\|secp521' -- CMakeLists.txt src/CMakeLists.txt configure.ac Makefile.am gives no output. git grep -ln 'secp521r1\\.c' lists p521/Makefile, p521/UPSTREAM.md, p521/ci/ci.sh, p521/ci/ci_win.bat and p521/src/p521_impl.h. CMakeLists.txt L96-105 defines SECP256K1_TEST_OVERRIDE_WIDE_MULTIPLY and adds USE_FORCE_WIDEMUL_<value> to target secp256k1_common; configure.ac L343-359 appends USE_FORCE_WIDEMUL_* to SECP_CONFIG_DEFINES. p521/Makefile L69-74 compiles secp521r1.c, the ecmult table file and precomputed_ecmult_gen.c with the same $(CFLAGS) $(CPPFLAGS) $(WARN) $(DEFS), and L47-54 rebuild all objects when those flags change; p521/ci/ci.sh L80-101 and L123-125, and p521/ci/ci_win.bat L42-44 do the same. src/util.h (blob 3a8797de) L315-341 picks exactly one of SECP256K1_WIDEMUL_INT128 or SECP256K1_WIDEMUL_INT64."
prior_art: "Checked git grep over findings, reviews and graveyard for GRV-083061 (no other record cites it), gh pr list --state all for the record ID, and MCP duplicate_check (no duplicate). FND-125819 makes a similar point about Makefile.am VERIFY rules but targets GRV-077731. GRV-081438 shows every includer defines the widemul choice before curves/secp521r1.h. This finding corrects GRV-083061's build-system layer."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "315-341"
    symbol: "widemul selection ladder (USE_FORCE_WIDEMUL_* to SECP256K1_WIDEMUL_INT128 or _INT64)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L315-L341"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field.h"
    blob: "efe0d041af7df28dacd3845e060377612aa9033d"
    lines: "28-34"
    symbol: "field layout chosen from SECP256K1_WIDEMUL_INT128 or _INT64"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field.h#L28-L34"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/secp521r1.c"
    blob: "6b26ba3e853d80ac7edbd0381e8336998f962657"
    lines: "1-6"
    symbol: "the library translation unit (includes p521_impl.h) the record says the root builds compile"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/secp521r1.c#L1-L6"
evidence_receipts:
  - claim: "The root CMake, configure and automake files contain no reference to any P-521 file."
    pin_index: 2
    method: "source"
    result: "contradicts"
    limitations: "git grep over the repository at the pinned commit; the build files are outside the pin's path list."
  - claim: "util.h selects exactly one widemul macro from the USE_FORCE_WIDEMUL_* flags or the platform."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "GRV-083061"
    note: "The record whose build-system layer this finding corrects."
  - type: "cites"
    target: "GRV-081438"
    note: "Prior null result: every includer defines the widemul choice before curves/secp521r1.h."
follow_ups:
  - title: "Does any pinned build link P-521 library objects made with one widemul choice against tests or tables made with another?"
    question: "p521/Makefile (L69-74), p521/ci/ci.sh (L123-125) and p521/ci/ci_win.bat (L42-44) build secp521r1.c and the two precomputed-table files with one flag set. Several test targets then link those objects with test sources compiled separately (for example ci_win.bat L54-57 and L75, and the Makefile test rules). Does any pinned build or CI job pass a USE_FORCE_WIDEMUL_* flag to a test or table object that differs from the one used for the library objects it links with?"
    why: "A widemul mismatch between linked objects would change the size of p521_fe and every structure that embeds it without a compile error. Confirming every link uses one choice closes the case the record's build-system layer was meant to cover."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does the precomputed table storage layout depend on the field layout, so mixing builds would misread the tables?"
    question: "The generator and ecmult tables (p521/src/precomputed_ecmult_gen.h, precomputed_ecmult.h) are arrays of p521_ge_storage, whose field type p521_fe_storage is defined separately for the 9x58 and 21x25 layouts. Is the storage representation identical in both layouts (same size and same limb packing), so a table compiled under one widemul choice reads correctly under the other, or would a mismatch silently misread every entry?"
    why: "If the storage form is layout-independent, table objects can be shared between builds; if not, the uniform-flags rule is load-bearing for every signature and verification. Either answer tells reviewers how much depends on build hygiene."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged null-result record argues that libsecp521r1 cannot silently mix its two field layouts across source files. One of its protections is that four build systems pass the same flags to the three P-521 library files. It names the P-521 Makefile, the P-521 CI script, the root CMakeLists.txt and the root configure.ac.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. The root CMakeLists.txt, src/CMakeLists.txt, configure.ac and Makefile.am never mention or compile any P-521 file. The lines the record cites set widemul overrides for the secp256k1 library in the same repository. The P-521 files are built only by p521/Makefile and the two p521 CI scripts.

## Does it matter

The record's conclusion holds: the three P-521 build scripts do pass one flag set to all three files. But two of the four build systems it credits do not build this code, so a reader checking flag consistency there would be checking the wrong library.

## What would fix it

Name the P-521 Makefile, ci.sh and ci_win.bat as the build files for these sources, and drop the root CMake and configure files from that list.

## Words I introduce

- widemul: the library's compile-time choice between 64-bit-limb arithmetic with a 128-bit product type and 32-bit-limb arithmetic (USE_FORCE_WIDEMUL_* flags, src/util.h).

## Detailed write-up

### What the record states

GRV-083061, `where_it_broke` (2): "p521/Makefile (.flags tracking), p521/ci/ci.sh, CMakeLists.txt, and configure.ac pass
identical flags to all three library TUs (secp521r1.c, precomputed_ecmult.c, precomputed_ecmult_gen.c)". Body item 2:
"`p521/ci/ci.sh:80-125`, `CMakeLists.txt:96-105`, and `configure.ac:343-359` enforce single-value widemul overrides."

### What the source has

At `5576d1da`:

    $ git grep -n 'p521\|secp521' -- CMakeLists.txt src/CMakeLists.txt configure.ac Makefile.am
    (no output)
    $ git grep -ln 'secp521r1\.c'
    p521/Makefile
    p521/UPSTREAM.md
    p521/ci/ci.sh
    p521/ci/ci_win.bat
    p521/src/p521_impl.h

`CMakeLists.txt` L96-105 adds `USE_FORCE_WIDEMUL_<value>` to the `secp256k1_common` target, and `configure.ac` L343-359
appends it to `SECP_CONFIG_DEFINES`. Both serve the secp256k1 library build only. None of these files lists
`p521/src`.

### The task question

The task asks whether `SECP256K1_WIDEMUL_INT64` is defined consistently before `secp521r1.h` across all translation
units.

- **Where the macro comes from.** `src/util.h` (blob `3a8797de`) L315-341 defines exactly one of
  `SECP256K1_WIDEMUL_INT128` or `SECP256K1_WIDEMUL_INT64`, from `USE_FORCE_WIDEMUL_*` if set and otherwise from the
  platform; `p521/src/field.h` L28-34 picks the field layout from it. Every translation unit that includes the P-521
  sources goes through this ladder first (GRV-081438).
- **Same flags for every library file.** `p521/Makefile` L69-74 compiles `secp521r1.c`, the ecmult table file and
  `precomputed_ecmult_gen.c` with the same `$(CFLAGS) $(CPPFLAGS) $(WARN) $(DEFS)`, and its `.flags` rule (L47-54)
  rebuilds all three when the flags change. `p521/ci/ci.sh` sets one `P521_WIDE` (L80-87) into `P521_ALL_CFLAGS`
  (L101) for all three compiles (L123-125); `p521/ci/ci_win.bat` L42-44 uses one `%EXTRA_FLAGS%` for all three.
- **Result.** Within each pinned build script, all three library files see the same widemul choice. Whether test
  objects linked against them can differ is the first follow-up.

### Method

A subagent (`claude-opus-5-5`, role: record audit against pinned source) flagged the build-system claim while auditing
merged records. I ran both greps and read the cited build-file lines and the three p521 build scripts at the pinned
commit myself. No upstream or contributor code was compiled or run.
