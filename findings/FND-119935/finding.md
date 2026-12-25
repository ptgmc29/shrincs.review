---
id: "FND-119935"
type: "finding"
title: "PRINT_BUF truncates 64-bit size_t length via unsigned long cast on 64-bit Windows"
summary: "At src/util.h:28-31, PRINT_BUF(buf, len) casts size_t len to (unsigned long) for printf('%lu') before calling print_buf_plain(buf, len). On 64-bit Windows (LLP64, 32-bit unsigned long), len >= 2^32 is silently truncated mod 2^32 in the header while print_buf_plain dumps all len bytes."
authors: [81634424]
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-095082"
lease: "LSE-131628"
finding_type: "impl-bug"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: PRINT_BUF in src/util.h:28-31 is a debug macro with zero current callers in the pinned repository and truncation only triggers for buffers of 2^32 bytes or larger on LLP64 platforms (64-bit Windows). It is nevertheless a concrete, verified portability defect in a pinned header included by p521/src/p521_impl.h:18 on a CI-supported Windows 64-bit target, and it also corrects GRV-078378's false statement that PRINT_BUF and print_buf_plain do not exist at commit 5576d1da."
claim: "At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, src/util.h:28-31 defines PRINT_BUF(buf, len) with printf(\"%s[%lu] = \", #buf, (unsigned long)len) followed by print_buf_plain(buf, len) (src/util.h:33-45, taking size_t len), and p521/src/p521_impl.h:18 includes util.h (resolved to src/util.h). On 64-bit Windows (LLP64 data model: sizeof(unsigned long) == 4, sizeof(size_t) == 8; built in CI via x86_64-w64-mingw32 and win64-native / p521/ci/ci_win.bat), converting size_t len to unsigned long silently reduces any len >= 2^32 modulo 2^32 under C89 6.2.1.2 (for example, len = 2^32 + 5 = 4294967301 prints buf[5] = while print_buf_plain iterates over all 4294967301 bytes). No in-tree file currently calls PRINT_BUF, and contrary to GRV-078378, both PRINT_BUF and print_buf_plain are present at src/util.h:28-45."
targets:
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Static read-only inspection of PIN-EXT-ext-libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258; no repository or contributor code was compiled or executed."
  - "64-bit Windows (MSVC x64, clang-cl x64, and x86_64-w64-mingw32) uses the LLP64 ABI (32-bit unsigned long, 64-bit size_t)."
evidence: "Direct inspection of src/util.h:28-45 (blob 3a8797debe09271ebc3a9519e16d6a8fba2d48c3) and p521/src/p521_impl.h:18 (blob 96863a2cd061c76388cd4fe181b1edc6cbefa648) plus clean-room python3 -I modular narrowing checks under C89 6.2.1.2 confirm: (1) len = 0xffffffff (2^32 - 1) prints 4294967295 without truncation; (2) len = 0x100000000 (2^32) truncates to (unsigned long)len = 0 while print_buf_plain loops 2^32 times; (3) len = 0x100000005 (4294967301) truncates to 5 in the header while dumping 4294967301 bytes; (4) len = 0xffffffffffffffff (2^64 - 1) truncates to 4294967295."
finder_confidence: 0.99
prior_art: "Answers TASK-095082. Cites GRV-080669 (which verified src/util.h:28-45 defines PRINT_BUF and print_buf_plain and noted GRV-078378 wrongly claimed both were absent) and GRV-078378 (whose false absence claim is refuted here). Distinct from GRV-079312 (-Wunused-function warning). Checked git grep on findings/ (0 hits for PRINT_BUF) and MCP duplicate_check (duplicate: false)."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "27-45"
    symbol: "PRINT_BUF, print_buf_plain"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "13-25"
    symbol: "include of util.h (resolved to src/util.h)"
evidence_receipts:
  - claim: "src/util.h:28-31 casts len to (unsigned long) for printf('%lu') while passing uncast size_t len to print_buf_plain(buf, len) (src/util.h:33-45)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only inspection of src/util.h:27-45; PRINT_BUF has zero callers in the pinned repository."
  - claim: "Under C89 6.2.1.2 on LLP64 (sizeof(unsigned long)==4, sizeof(size_t)==8), clean-room arithmetic confirms len = 2^32 and 2^32 + 5 narrow to 0 and 5 respectively in the printed header while print_buf_plain receives the full 64-bit size_t."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room python3 -I verification of unsigned narrowing modulo 2^32; no Windows binary compiled or executed."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-080669"
    note: "Prior null result confirming src/util.h:28-45 defines PRINT_BUF and print_buf_plain and noting GRV-078378 falsely reported them absent; this finding specifically answers TASK-095082 on LLP64 size_t truncation."
  - type: "cites"
    target: "GRV-078378"
    note: "Prior null result that falsely claimed PRINT_BUF and print_buf_plain are absent from commit 5576d1da; both are defined at src/util.h:28-45."
follow_ups:
  - title: "Check unsigned long casts of size_t across P-521 printf diagnostics and tests"
    question: "Across p521/src/tests.c, p521/src/test_verify.c, p521/src/tests_exhaustive.c, and p521/src/ctime_tests.c, does any other printf or fprintf call cast a size_t expression to unsigned long with %lu where LLP64 64-bit Windows would truncate values >= 2^32?"
    why: "Confirms whether the LLP64 %lu narrowing pattern in src/util.h:29 is isolated to PRINT_BUF or recurs in P-521 test harnesses built under win64-native and x86_64-w64-mingw32."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-packed66-encodings"
  - title: "Verify size_t-to-uint64_t width assumption in SHAKE256 frame writer"
    question: "In p521/src/shake256_impl.h:122-129, p521_shake256_v4_write_frame casts size_t len to (uint64_t)len; do all pinned P-521 public APIs accepting size_t message lengths guard or bound len consistently across 32-bit ILP32 and 64-bit LLP64/LP64 targets?"
    why: "Checks integer width conversions on consensus-critical SHAKE256 framing inputs across the 32-bit and 64-bit platforms exercised by CI."
    targets:
      - "IMP-ext-libsecp521r1"
      - "COD-ext-libsecp521r1-shake256-hash-sizing"
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents: []
---

## What the text says

In `src/util.h` lines 28–31 (included by `p521/src/p521_impl.h` line 18), the debug macro `PRINT_BUF(buf, len)` prints the array header with `printf("%s[%lu] = ", #buf, (unsigned long)len);` and then calls `print_buf_plain(buf, len);`, whose second parameter has type `size_t` (`src/util.h` line 33).

## The issue

This concerns the libsecp521r1 utility header `src/util.h`, not the SHRINCS scheme itself. On 64-bit Windows (the LLP64 data model built by the repository's `x86_64-w64-mingw32` and `win64-native` CI jobs), `size_t` is 64 bits wide while `unsigned long` is only 32 bits wide. Casting `size_t len` to `(unsigned long)len` silently reduces any length of `2^32` or more modulo `2^32` in the printed header, while `print_buf_plain(buf, len)` still receives the un-truncated 64-bit `size_t` length and iterates over all `len` bytes. For example, `len = 2^32 + 5` prints `buf[5] = ` before emitting `4,294,967,301` bytes.

## Does it matter

Yes, at informational severity. `PRINT_BUF` has zero callers in the pinned tree and truncation occurs only for buffers of at least 4 GiB on 64-bit Windows, so there is no runtime security effect today. However, it is a concrete LLP64 portability mismatch in a pinned utility header, and confirming its presence at `src/util.h` lines 28–45 also corrects an earlier review that wrongly claimed `PRINT_BUF` was absent.

## What would fix it

Bind `size_t print_buf_len_ = (len);` inside `print_buf_plain` or the macro, and format `size_t` portably (using `%zu` under C99+ or splitting into high/low `unsigned long` chunks in C89) instead of narrowing to 32-bit `unsigned long`.

## Words I introduce

None.

---

## Detailed technical evidence

### 1. Exact source in `src/util.h:28-45`

`src/util.h` (blob `3a8797debe09271ebc3a9519e16d6a8fba2d48c3`, included at `p521/src/p521_impl.h:18`) defines:
- Lines 28–31:
  - `PRINT_BUF(buf, len)` expands to a `do { ... } while(0)` block calling `printf("%s[%lu] = ", #buf, (unsigned long)len);` on line 29 and `print_buf_plain(buf, len);` on line 30.
- Lines 33–45:
  - `static void print_buf_plain(const unsigned char *buf, size_t len)` loops `for (i = 0; i < len; i++)` using `size_t i`.

### 2. LLP64 truncation on 64-bit Windows CI targets

In the repository's `.github/workflows/ci.yml` (blob `b642df07003336acc7a1a33ec184df81ef10ac23`, lines 767–769 and 827) and `p521/ci/ci_win.bat` (blob `3e0badb9ebb06b36f81e9437734efbd089e1ec7d`), libsecp521r1 explicitly targets 64-bit Windows (`x86_64-w64-mingw32`, MSVC `cl.exe`, and `clang-cl`), where the LLP64 ABI defines `sizeof(unsigned long) == 4` (`ULONG_MAX = 2^32 - 1`) and `sizeof(size_t) == 8` (`SIZE_MAX = 2^64 - 1`).

Under C89 §6.2.1.2, converting an unsigned 64-bit `size_t` to 32-bit `unsigned long` reduces the value modulo `2^32`. Clean-room `python3 -I` boundary verification:

| `size_t len` (hex) | `size_t len` (dec) | `(unsigned long)len` on LLP64 | Header vs loop bytes |
| --- | --- | --- | --- |
| `0x0000000000000042` | `66` | `66` | Match (`66` vs `66`) |
| `0x00000000ffffffff` | `4294967295` | `4294967295` | Match (`2^32 - 1`) |
| `0x0000000100000000` | `4294967296` | `0` | **Truncated**: header `0`, loop `2^32` |
| `0x0000000100000005` | `4294967301` | `5` | **Truncated**: header `5`, loop `2^32 + 5` |
| `0xffffffffffffffff` | `18446744073709551615` | `4294967295` | **Truncated**: header `2^32 - 1`, loop `2^64 - 1` |

### 3. Scope and relation to prior work

- Zero files in the pinned tree currently invoke `PRINT_BUF`, so no production path executes this cast today.
- `GRV-078378` (answering `TASK-095087`) falsely reported that `PRINT_BUF` and `print_buf_plain` do not exist at commit `5576d1da`. As `GRV-080669` also observed, both are defined in `src/util.h:28-45` and included by `p521/src/p521_impl.h:18`.
