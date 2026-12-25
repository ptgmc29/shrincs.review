---
id: "FND-125514"
type: "finding"
title: "secp521r1.h marks all symbols dllimport on Windows unless SECP521R1_STATIC is set; no document names the macro"
summary: "On Windows, secp521r1.h declares all 98 public functions and data objects dllimport unless the client defines SECP521R1_STATIC. The Makefile builds only a static archive and no P-521 document names the macro, so a plain client fails to link. The bundled libsecp256k1 header documents its equivalent."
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
task: "TASK-097517"
lease: "LSE-138801"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete, actionable documentation defect that can plausibly confuse an implementer. A Windows integrator who builds the library as documented and includes its header gets a link failure on every public symbol, and the name of the macro that resolves it appears in no README, header comment or other document. No computed value is affected, and with the macro defined the same client links and runs, so this is not above informational."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258, under the condition that a client is compiled for Windows and includes p521/include/secp521r1.h without defining SECP521R1_STATIC, every public function and data object is declared __declspec(dllimport) (lines 43-45), so linking against libsecp521r1.a, the only library the Makefile builds, fails with undefined references to __imp_secp521r1_ symbols; the macro is named in no README, header comment or other document of the checkout, contrary to the bundled include/secp256k1.h lines 157-160, which state that the equivalent macro must be defined when consuming the static library on Windows."
targets:
  - "IMP-ext-libsecp521r1"
assumptions:
  - "The client is built for Windows (_WIN32 defined) and links the static archive that make produces; the checkout has no shared-library or DLL target."
  - "Observed with x86_64-w64-mingw32-gcc 14 and GNU ld; programs run under wine 10.0. MSVC, which the checkout's Windows CI script uses, was not available; the header logic tested is the same for it."
evidence: "Built the unmodified library for 64-bit Windows as the Makefile does (objects, ar rcs) and linked my own public-API client against it (findings/FND-125514/evidence/, output in results.txt). Compiled with only the include path, the link fails: all 15 library symbols the client uses are undefined __imp_secp521r1_ references. With -DSECP521R1_STATIC the same client links and runs. Built as a DLL with -DSECP521R1_DLL_EXPORT, the export table has exactly the 98 names the public headers declare, and the client compiled without the macro links and runs. A search of the checkout finds SECP521R1_STATIC in one header condition and in the compiler flags of the Makefile and the two CI scripts, nowhere else."
evidence_receipts:
  - claim: "secp521r1.h lines 43-45 define SECP521R1_API as __declspec(dllimport) for a client on Windows unless SECP521R1_STATIC is defined, with no comment; include/secp256k1.h lines 157-160 carry a comment saying the equivalent macro must be defined when consuming the static library."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Source reading at the pinned commit."
  - claim: "A Windows client compiled with only the include path fails to link against libsecp521r1.a: 15 of 15 library symbols it uses are undefined __imp_ references; with -DSECP521R1_STATIC it links and runs."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "mingw-w64 gcc 14 and GNU ld on x86-64, run under wine; not MSVC and not the project's isolated runner."
    evidence_path: "findings/FND-125514/evidence/results.txt"
  - claim: "The Makefile builds libsecp521r1.a and no shared library; the Makefile, ci.sh and the Windows script ci_win.bat define SECP521R1_STATIC for every program they link against the library; the name appears in no .md file and no header comment."
    pin_index: 1
    method: "runner"
    result: "supports"
    limitations: "Search over the checkout at the pinned commit; ci_win.bat was read, not run."
    evidence_path: "findings/FND-125514/evidence/results.txt"
finder_confidence: 0.9
prior_art: "Searched findings/ and graveyard/ on upstream/main for SECP521R1_STATIC, dllimport, __imp_, mingw and LLP64, searched pull requests for SECP521R1_STATIC and dllimport, and ran MCP duplicate_check on the title (nearest 0.24, no duplicate), 2026-12-19. The macro occurs only inside the build commands of two findings' evidence scripts. GRV-082801 checked the public object types under eight compiler and ABI combinations on Linux, and FND-120952 reported names the library shares with libsecp256k1 when both are linked; neither built for Windows. This finding differs by building and linking for Windows and reporting the undocumented macro."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "31-49"
    symbol: "SECP521R1_API"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L31-L49"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "76-90"
    symbol: "Build, Test & Benchmark"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L76-L90"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-082801"
    note: "Earlier record on the public object types under eight compiler and ABI combinations, all on Linux; this finding adds a Windows build and looks at how the header declares the symbols there."
  - type: "cites"
    target: "FND-120952"
    note: "Earlier finding on what a program linking this library has to know that the documents do not say (shared callback names); this one is the same kind of gap for Windows linking."
follow_ups:
  - title: "Do the benchmark, fuzz and co-link programs of the checkout build and run against a Windows DLL build of libsecp521r1?"
    question: "Built as a DLL with -DSECP521R1_DLL_EXPORT, libsecp521r1 exports exactly the 98 names its headers declare, and test_verify.c runs against it. The other programs of the checkout (the benchmarks under perf/, the fuzz harness, test_link.c with the bundled libsecp256k1, the constant-time test) include internal headers or define SECP521R1_STATIC. Which of them use only exported names, and do those build and pass against the DLL, including uses of the eight exported data objects in static initialisers, which are not constant expressions for imported data?"
    why: "A DLL is the other way Windows users consume a library; a program that reaches for a non-exported name or initialises static data from an imported object fails only in that configuration."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does check_headers.py --check-exports handle PE-COFF symbol names, and does make check pass for a mingw Windows target?"
    question: "p521/ci/ci_win.bat covers MSVC and clang-cl, and p521/ci/ci.sh sets an .exe suffix for mingw hosts and lets its symbol check accept PE-COFF name forms, so a mingw build is anticipated too. The four test programs and the three exhaustive-order programs pass when cross-built with x86_64-w64-mingw32-gcc and run under wine. Do the remaining steps of make check (the header check, the export check of tools/check_headers.py on a PE-COFF archive, the co-link test with the bundled libsecp256k1 and its x86-64 assembly flag) also build and pass for that target, and for the 32-bit i686-w64-mingw32 target?"
    why: "The build scripts name the target but nothing in the checkout shows it has been run end to end; the steps that parse symbol tables are the ones most likely to differ on PE-COFF."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

p521/include/secp521r1.h, lines 43-45, sets the marker put on every public declaration: for a client on
Windows it is `__declspec(dllimport)` unless `SECP521R1_STATIC` is defined, without comment.
The header it was adapted from, include/secp256k1.h, lines 157-160, says: "On Windows, SECP256K1_STATIC must
be defined when consuming libsecp256k1 as a static library." p521/README.md, lines 76-82, tells users to
build with `make check`, which produces the static archive libsecp521r1.a.

## The issue

This is about the libsecp521r1 P-521 library, not the SHRINCS scheme. The macro a Windows client must define
is named nowhere in the P-521 documentation: not in the README, not in a header comment, not in any other
document. The only library the build produces is static. A Windows program that includes the header and
links the archive therefore fails to link: every function and data object it uses becomes an undefined
`__imp_secp521r1_...` reference. The project's own builds, its Windows CI included, pass it on the command line.

## Does it matter

Not for results: with the macro defined, the same client links and runs. It matters to an integrator on
Windows, whose first build ends in link errors about missing import symbols, with nothing in the
documentation to search for.

## What would fix it

Restore the comment from the libsecp256k1 header next to the `SECP521R1_STATIC` test, and add a line to the
README's build section saying that Windows clients of libsecp521r1.a must compile with
`-DSECP521R1_STATIC`.

## Words I introduce

None.

## Details

### Source

The P-521 header chooses the marker in the same way as the libsecp256k1 header, without that header's
comments. The comment that is missing reads, in the bundled file:

> On Windows, SECP256K1_STATIC must be defined when consuming libsecp256k1 as a static library. Note that
> SECP256K1_STATIC is a "consumer-only" macro, and it has no meaning when building libsecp256k1.

Source: rbitcoin-org/libsecp521r1, include/secp256k1.h lines 157-160 at commit
5576d1da62415864b2046e0e208ad63f89d95258 (the bundled libsecp256k1, MIT licence).

In the P-521 header the corresponding lines are a bare condition, `defined(_WIN32) &&
!defined(SECP521R1_STATIC)` at line 44, followed by the `dllimport` definition. In the whole checkout the
name `SECP521R1_STATIC` occurs in that one condition and in compiler flags: p521/Makefile and p521/ci/ci.sh
compile every program they link against the library with `-DSECP521R1_STATIC`, and the Windows script
p521/ci/ci_win.bat does the same with `/DSECP521R1_STATIC` (lines 47, 53 and 54). No `.md` file contains
it. The Makefile has no shared-library target; its library is libsecp521r1.a, and ci_win.bat likewise builds
a static libsecp521r1.lib.

Windows is a tested target of the project: ci_win.bat builds and runs the tests with MSVC and clang-cl for
x64 and x86, and ci.sh gives executables an `.exe` suffix for mingw hosts (line 56). The scripts show that
the authors' own Windows builds need the macro; the knowledge is in the scripts' command lines only.

### Runs

x86_64-w64-mingw32-gcc 14 with the Makefile's warning flags and module list, unmodified sources; programs
run under wine 10.0. The client is `client.c` in the evidence: it includes four public headers and uses 12
functions and 3 data objects of the library.

| Library | Client compiled with | Link | Run |
|---|---|---|---|
| static archive (objects + `ar rcs`, as the Makefile does) | include path only | fails: 15 undefined references, all `__imp_secp521r1_...` (12 functions, 3 data objects) | - |
| same archive | include path and `-DSECP521R1_STATIC` | succeeds | all calls return 1 |
| DLL (`-shared -DSECP521R1_DLL_EXPORT`) and its import library | include path only | succeeds | all calls return 1 |

The DLL's export table lists 98 names, exactly the 90 functions and 8 data objects the public headers
declare, with none missing and none extra, so the header's export branch is complete. `test_verify.c`,
compiled without the macro, also links against the DLL and passes.

The library itself works on this target: the four pinned test programs, built for 64-bit Windows with both
field backends and without warnings, all pass under wine (results.txt, part 4), as do the three
exhaustive-order programs.

### Limits

- mingw-w64 and GNU ld only. MSVC, the compiler of the project's Windows CI script, was not available here;
  the same header logic applies to it, and its linker reports unresolved `__imp_` symbols in this
  situation, but that was not run.
- x86-64 Windows only; the 32-bit target was compiled but not run.
- The README does not mention Windows at all; the Windows CI script and the header's Windows branches are
  what make it a supported target.
