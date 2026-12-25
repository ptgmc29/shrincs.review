---
id: "FND-124528"
type: "finding"
title: "Public HD derivation accepts truncated hardened index 0x80000007 on permitted 16-bit unsigned int builds"
summary: "Confirms MIS-002648 on GRV-083027: GRV-083027 claims secp521r1_hd_derive_pub always rejects 0x80000007 and never strips bit 31. Since secp521r1_hd.h:54 takes unsigned int and assumptions.h:27 allows 16-bit unsigned int, 0x80000007UL truncates to 7 and derives a normal child (FND-116375)."
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-926612"
lease: "LSE-137748"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational discrepancy confirming MIS-002648 against merged null-result record GRV-083027. The underlying low-severity 16-bit unsigned int index truncation bug in secp521r1_hd_derive_pub and secp521r1_hd_derive_priv is already accepted in FND-116375; this finding strictly corrects GRV-083027's unqualified claim that 0x80000007 is always rejected and bit 31 is never stripped."
claim: "GRV-083027 closes TASK-095477 by unconditionally claiming that secp521r1_hd_derive_pub rejects hardened index 0x80000007 (p521/vectors/roasbeef_packed66/hd.txt:7), zeroes child, and returns 0, asserting that bit 31 is never stripped and 0x7fffffff is the largest accepted index, without citing accepted finding FND-116375. That conclusion holds only when unsigned int is 32 bits wide. At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/doc/hd.md:11-23 defines a 32-bit child index (be32(index), [child_index: 4 BE]) with hardened indices >= 0x80000000 and normal indices < 0x80000000, and p521/include/secp521r1_hd.h:14 defines SECP521R1_HD_HARDENED_BIT as 0x80000000UL, yet p521/include/secp521r1_hd.h:46,54 declare the index parameter of both secp521r1_hd_derive_priv and secp521r1_hd_derive_pub as unsigned int rather than uint32_t. Because src/assumptions.h:27 only asserts STATIC_ASSERT(UINT_MAX <= UINT32_MAX) with no lower bound, standard C89 16-bit unsigned int targets (UINT_MAX == 65535) are permitted. On such a target, passing SECP521R1_HD_HARDENED_BIT | 7U (0x80000007UL) reduces modulo 2^16 to index == 7U at the C call boundary; the guard (index & 0x80000000U) != 0 at p521/src/modules/hd/main_impl.h:222 evaluates false, child is not zeroed, and secp521r1_hd_derive_pub proceeds with idx_be = 00000007 to derive a normal child and return 1 (and secp521r1_hd_derive_priv at line 168 similarly reroutes hardened requests to hd/normal), as already established in FND-116375."
targets:
  - "GRV-083027"
  - "TASK-095477"
assumptions:
  - "Read-only static audit of graveyard/GRV-083027.md, tasks/TASK-095477.md, and findings/FND-116375/finding.md on upstream/main and rbitcoin-org/libsecp521r1 at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258; no C code was compiled or executed."
  - "Applied C89 unsigned integer conversion rules (modulo UINT_MAX + 1) on 16-bit unsigned int targets permitted by src/assumptions.h:27 (UINT_MAX <= UINT32_MAX)."
evidence: "Two independent clean-room Python 3 verifications at commit 5576d1da62415864b2046e0e208ad63f89d95258 confirm MIS-002648. (1) Exact line-anchored source checks verified p521/doc/hd.md:11-23 (32-bit child index be32(index), hardened >= 0x80000000 vs normal < 0x80000000), p521/vectors/roasbeef_packed66/hd.txt:7 (suffix 80000007), p521/include/secp521r1_hd.h:14,46,54 (0x80000000UL constant vs unsigned int index), src/assumptions.h:27 (UINT_MAX <= UINT32_MAX), and p521/src/modules/hd/main_impl.h:168,222-228. (2) Clean-room C89 modular width simulation confirmed that on permitted 16-bit unsigned int (UINT_MAX = 0xffff), 0x80000007UL converts to index = 0x00000007, making (index & 0x80000000U) == 0, bypassing the line 222 rejection guard and serializing idx_be = 00000007 into hd/normal derivation instead of rejecting and zeroing child."
finder_confidence: 0.99
prior_art: "Confirms MIS-002648 against GRV-083027 (TASK-095477); cites accepted low finding FND-116375 which already established the underlying 16-bit unsigned int index truncation bug. Zero prior findings on upstream/main target GRV-083027 or TASK-095477."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/doc/hd.md"
    blob: "5b84dc147554ebe8f69f2e5fa4b8a7397cbc8eef"
    lines: "11-24"
    symbol: "HD child index specification"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/doc/hd.md#L11-L24"
evidence_receipts:
  - claim: "p521/doc/hd.md:11-24 specifies 32-bit big-endian child indices (be32(index), [child_index: 4 BE]) partitioned at 0x80000000 between hd/hardened and hd/normal, whereas secp521r1_hd.h:54 takes unsigned int under assumptions.h:27 (UINT_MAX <= UINT32_MAX)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only static inspection at commit 5576d1da62415864b2046e0e208ad63f89d95258; no C code executed."
  - claim: "Clean-room C89 conversion model confirms that on permitted 16-bit unsigned int targets (UINT_MAX = 65535), 0x80000007UL reduces mod 2^16 to 7, bypassing main_impl.h:222's (index & 0x80000000U) != 0 guard so derive_pub returns 1 on normal index 7 without zeroing child."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Exact C89 modular unsigned conversion arithmetic; underlying bug already accepted as FND-116375."
links:
  - type: "cites"
    target: "GRV-083027"
    note: "Null-result record claiming derive_pub unconditionally rejects hardened index 0x80000007 and never strips bit 31."
  - type: "about"
    target: "TASK-095477"
    note: "Original lead-research question asking whether public-parent HD derivation rejects hardened index 0x80000007 and zeroes output."
  - type: "cites"
    target: "FND-116375"
    note: "Accepted low-severity finding establishing the underlying 16-bit unsigned int index truncation bug in hd_derive_priv and hd_derive_pub."
follow_ups: []
---

## What the text says

A prior audit record checked whether public-parent HD derivation rejects hardened child index `0x80000007` with an error and zeroed output instead of stripping bit 31. It concluded unconditionally that bit 31 is never stripped, `0x80000007` is rejected, the output is zeroed, and `0x7fffffff` is the largest accepted index.

## The issue

That conclusion holds only on targets where `unsigned int` is 32 bits wide. Although the HD specification requires a 32-bit child index partitioned at `0x80000000` and the header defines the hardened bit as an unsigned long constant `0x80000000UL`, both derivation APIs accept `unsigned int index` while the build assumptions permit 16-bit `unsigned int` (`UINT_MAX <= UINT32_MAX`). On a 16-bit `unsigned int` target, `0x80000007UL` truncates modulo `2^16` to `7` at the call boundary, so the bit-31 guard never triggers, the output is not zeroed, and public derivation returns success for normal child `7`.

## Does it matter

Yes for audit accuracy. The underlying implementation bug is already accepted in prior work, so the record's unqualified null result and assertion that bit 31 is never masked contradict the pinned C89 portability contract.

## What would fix it

Correct the record to scope its rejection claim to 32-bit `unsigned int` platforms and cross-reference the accepted finding documenting the 16-bit truncation defect.

## Words I introduce

- **Call-boundary modular truncation**: Implicit C unsigned narrowing conversion reducing a 32-bit unsigned long index modulo `UINT_MAX + 1` (`2^16` on 16-bit `unsigned int` targets) before the callee's guard executes.

## Full technical verification

### 1. Exact discrepancy between `TASK-095477` and `GRV-083027`

`tasks/TASK-095477.md` asked whether public-parent HD derivation rejects hardened index `0x80000007` (`p521/vectors/roasbeef_packed66/hd.txt:7`, suffix `...000000000000000480000007`) with an explicit error and zeroed output rather than dropping bit 31 and deriving a normal child.

`graveyard/GRV-083027.md` closed the question unconditionally as a null result without citing accepted finding `FND-116375`, asserting: *"Index 0x80000007 has bit31 set, so it is rejected exactly like 0x80000000; there is no masking of bit31 anywhere in the function ... Largest accepted index is 0x7fffffff."*

### 2. Independent source and C89 width verification

At `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`:

1. `p521/doc/hd.md:11-24` (blob `5b84dc147554ebe8f69f2e5fa4b8a7397cbc8eef`) specifies 32-bit child indices (`be32(index)`, `[child_index: 4 BE]`): hardened derivation requires `index >= 0x80000000` (`hd/hardened`) and normal derivation requires `index < 0x80000000` (`hd/normal`).
2. `p521/include/secp521r1_hd.h:14` defines `#define SECP521R1_HD_HARDENED_BIT 0x80000000UL`, but lines 46 and 54 declare `unsigned int index` for both `secp521r1_hd_derive_priv` and `secp521r1_hd_derive_pub`.
3. `src/assumptions.h:27` checks only `STATIC_ASSERT(UINT_MAX <= UINT32_MAX);` with no lower bound, permitting 16-bit `unsigned int` (`UINT_MAX == 0xffff`).
4. On any permitted 16-bit `unsigned int` build, passing `SECP521R1_HD_HARDENED_BIT | 7U` (`0x80000007UL`) converts modulo `2^16` to `index = 7U` (`0x00000007`) before entering `secp521r1_hd_derive_pub`:
   - `p521/src/modules/hd/main_impl.h:222`: `(index & 0x80000000U) != 0` evaluates `(7UL & 0x80000000UL) != 0` -> **false**.
   - Lines 223–224 (`memset(child, 0, sizeof(*child)); return 0;`) do **not** execute.
   - The function derives the normal child with `idx_be = 00000007` and returns `1`.
   - Likewise, `secp521r1_hd_derive_priv` at `p521/src/modules/hd/main_impl.h:168` takes the `hd/normal` branch instead of `hd/hardened`.

### 3. Relationship to prior work

Accepted low-severity finding `FND-116375` already established this 16-bit `unsigned int` index truncation defect in `secp521r1_hd_derive_priv` and `secp521r1_hd_derive_pub`. This informational discrepancy confirms `MIS-002648` against `GRV-083027` (`TASK-095477`).
