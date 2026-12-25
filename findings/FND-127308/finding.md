---
id: "FND-127308"
type: "finding"
title: "SHAKE256 domain-suite review cites nonexistent function name p521_selftest instead of p521_selftest_passes"
summary: "An archived libsecp521r1 SHAKE256 domain-suite review labels p521/src/p521_impl.h lines 112-116 as p521_selftest, which does not exist anywhere in the repository; those lines sit inside static int p521_selftest_passes(void) (lines 89-118)."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-096424"
lease: "LSE-140894"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
claim: "GRV-082821 labels p521/src/p521_impl.h lines 112-116 with nonexistent symbol p521_selftest (0 occurrences in the repository); those lines sit inside static int p521_selftest_passes(void) starting at line 89."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-shake256-hash-sizing"
  - "GRV-082821"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "89-118"
    symbol: "p521_selftest_passes"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L89-L118"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/sha512_impl.h"
    blob: "039b5471cd15f9b94fd1129cdbbb36d183dea0f7"
    lines: "6-41"
    symbol: "P521_SHA512_IMPL_H, p521_sha512_k, p521_rotr64, p521_sha512_transform"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/sha512_impl.h#L6-L41"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/sha512.h"
    blob: "5df876a62167a2160be166c3445c6ba926949a00"
    lines: "6-42"
    symbol: "P521_SHA512_H"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/sha512.h#L6-L42"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-shake256-hash-sizing"
  - type: "cites"
    target: "GRV-082821"
    note: "Archived null-result record attributing p521/src/p521_impl.h lines 112-116 to nonexistent function p521_selftest."
assumptions:
  - "rbitcoin-org/libsecp521r1 is evaluated at commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "Full-tree word-boundary search finds zero occurrences of p521_selftest. In p521/src/p521_impl.h (blob 96863a2cd061c76388cd4fe181b1edc6cbefa648), lines 112-116 are inside static int p521_selftest_passes(void) (lines 89-118). Separately, P521_SHA512_IMPL_H in p521/src/sha512_impl.h is unique and every defined symbol in that file is static."
prior_art: "Checked upstream/main findings, graveyard records, and GitHub pull requests; no existing finding or PR reports the nonexistent symbol p521_selftest in GRV-082821."
severity_argument: "Informational record discrepancy: P521_SHA512_IMPL_H cleanly guards p521/src/sha512_impl.h and all its definitions are static, so there is no code defect, only a truncated function name in the archived review record."
evidence_receipts:
  - claim: "p521/src/p521_impl.h lines 112-116 sit inside static int p521_selftest_passes(void) (lines 89-118); p521_selftest has 0 occurrences in the repository."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Applies to commit 5576d1da62415864b2046e0e208ad63f89d95258."
  - claim: "P521_SHA512_IMPL_H is distinct from P521_SHA512_H and all functions plus p521_sha512_k in p521/src/sha512_impl.h have static internal linkage."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static source audit at commit 5576d1da62415864b2046e0e208ad63f89d95258."
follow_ups:
  - title: "Does p521_selftest_passes cover every consensus-critical hash primitive used in libsecp521r1?"
    question: "In p521/src/p521_impl.h lines 89-118, p521_selftest_passes tests memcmp, SHA-512(\"abc\"), SHAKE256(\"\", 32), and generator validity. Verify whether any framed libp521/v4 SHAKE256 or HMAC-SHA512 self-test is expected during context creation."
    why: "Clarifies the exact runtime self-test coverage executed on every secp521r1 context allocation."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Does p521_sha512_finalize clear both internal state and the 128-byte block buffer on exit?"
    question: "In p521/src/sha512_impl.h lines 114-140, verify whether p521_sha512_finalize or its callers invoke p521_sha512_clear to wipe secret input bytes left in hash->buf and hash->s after digest output."
    why: "Prevents lingering secret material in stack-allocated SHA-512 contexts used in key derivation or RFC 6979."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-shake256-hash-sizing"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

In the archived `libsecp521r1` SHAKE256 domain-suite review record, the fourth source reference (lines 64-68) labels `p521/src/p521_impl.h` lines 112-116 with the symbol `p521_selftest`, and the prose also refers to that function as `p521_selftest`.

## The issue

This finding is about the archived `libsecp521r1` SHAKE256 review record, not a bug in the C library. The symbol `p521_selftest` does not exist anywhere in the repository. Lines 112-116 of `p521/src/p521_impl.h` are inside `static int p521_selftest_passes(void)`, which spans lines 89-118.

## Does it matter

Impact is informational only. The `P521_SHA512_IMPL_H` header guard and internal-linkage declarations in `p521/src/sha512_impl.h` work properly without symbol collisions, but citing a nonexistent function name breaks symbol lookups and misidentifies the self-test helper.

## What would fix it

Replace `p521_selftest` with `p521_selftest_passes` in the archived review record's fourth source reference and accompanying prose.

## Words I introduce

None. All terms come directly from `p521/src/p521_impl.h`, `p521/src/sha512_impl.h`, `p521/src/sha512.h`, and the cited review record.

## Detailed Verification

### 1. Answer to `TASK-096424` (`P521_SHA512_IMPL_H` Header Guard and Multi-TU Linkage)

Inspecting `p521/src/sha512_impl.h` (blob `039b5471cd15f9b94fd1129cdbbb36d183dea0f7`) and `p521/src/sha512.h` (blob `5df876a62167a2160be166c3445c6ba926949a00`) confirms **yes**:

- `P521_SHA512_IMPL_H` (lines 6-7, 248) is unique across the entire repository; `p521/src/sha512.h` uses `P521_SHA512_H` (lines 6-7, 42), and upstream `secp256k1` hash headers use `SECP256K1_HASH_*` guards, so no guard collision is possible.
- Every object and function defined in `p521/src/sha512_impl.h` is declared `static`: `static const uint64_t p521_sha512_k[80]` (line 14), `static SECP256K1_INLINE uint64_t p521_rotr64` (line 37), `static void p521_sha512_transform` (line 41), and all 11 `p521_sha512_*`, `p521_hmac_sha512_*`, and `p521_rfc6979_hmac_sha512_*` functions (lines 81-246). Including `p521/src/sha512_impl.h` in multiple translation units gives every symbol internal linkage and causes zero duplicate-symbol linker errors.

### 2. Objective Discrepancy in `GRV-082821`

In `graveyard/GRV-082821.md`:
- `pins[3]` (lines 64-68): `path: "p521/src/p521_impl.h"`, `lines: "112-116"`, `symbol: "p521_selftest"`
- Also cited as `p521_selftest` in `where_it_broke` (line 38) and body (line 112).

Word-boundary search (`git grep -w p521_selftest`) across the entire pinned repository at `5576d1da62415864b2046e0e208ad63f89d95258` returns **0** occurrences. In `p521/src/p521_impl.h`, lines 112-116 (`p521_shake256_initialize(&sk)` through `if (memcmp(out32, shake256_empty, 32) != 0) return 0;`) reside inside `static int p521_selftest_passes(void)` (lines 89-118).
