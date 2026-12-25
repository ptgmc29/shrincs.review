---
id: "FND-122559"
type: "finding"
title: "Null-result record gives ecmult_const as 131 groups of 4 bits; the code uses 105 groups of 5 (max 525)"
summary: "A merged null-result record on get_bits_limb32 callers says ecmult_const reads offset = group * 4 for group 0..130 with count 4, so offset + count <= 524. At 5576d1da the production build uses groups of 5 bits, 105 groups (offset 520, count 5 at the top, maximum 525); no build has 131 groups."
authors: [81634424]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-19"
updated: "2026-12-19"
license: "MIT"
baseline: "R4"
task: "TASK-108326"
lease: "LSE-135061"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): a concrete documentation defect in a merged record that can plausibly confuse an implementer. The library code is correct and in bounds; the record misstates the window width, group count and maximum read of ecmult_const, which its readers would carry into further bound and coverage checks."
finder_confidence: 0.97
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
claim: "GRV-079840 (where_it_broke and the Verdict list) states that ecmult_const_impl.h L102 and L111 call p521_scalar_get_bits_limb32 with offset = group * 4, group in [0, 130], count = 4, giving offset + count <= 524. At commit 5576d1da62415864b2046e0e208ad63f89d95258, ecmult_const_impl.h L34-35 set P521_CONST_GROUP_SIZE 5 and P521_CONST_GROUPS 105 for every non-exhaustive build, so the calls use count 5 and group in [0, 104]; the first read (L100-102) is offset 520, count 5, and the maximum is 525. Exhaustive builds (L20-32) use 2 groups of 4, 3 or 2 bits. No configuration has 131 groups or reaches 524 with count 4."
assumptions:
  - "Read-only static reading of rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258 with blob IDs checked by git hash-object; no upstream code was compiled or run."
  - "The non-exhaustive branch (L33-36) is the one used by every production build; the exhaustive branch is selected only when EXHAUSTIVE_TEST_ORDER is defined."
evidence: "ecmult_const_impl.h (blob 9873ecf5e63834a4207bb501beac3e371c8aac2c) L34 #define P521_CONST_GROUP_SIZE 5, L35 #define P521_CONST_GROUPS 105 /* 105 * 5 = 525 >= 521 */; L100 group = P521_CONST_GROUPS - 1 (104); L102 and L111 p521_scalar_get_bits_limb32(&s, group * P521_CONST_GROUP_SIZE, P521_CONST_GROUP_SIZE). Exhaustive branch L20-32: orders 61, 17, 7 use group sizes 4, 3, 2 with P521_CONST_GROUPS 2. The read at offset 520, count 5 has w = 8, b = 8, b + count = 13 <= 64 in scalar_impl.h L155-170, so it reads d[8] only; bits 521..524 are zero because every scalar is below n."
prior_art: "Checked git grep over findings and graveyard, open and closed PRs, and MCP duplicate_check (no duplicate; nearest GRV-081292, which correctly states 105 groups of 5 for the full-order tests). FND-116190 corrects a different record about the order-7 tables, and FND-121905 corrects line numbers of ecmult_const_impl.h in another record; neither covers this. GRV-081948 noted the same slip in passing without filing it."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "20-36"
    symbol: "P521_CONST_GROUP_SIZE and P521_CONST_GROUPS"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L20-L36"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_const_impl.h"
    blob: "9873ecf5e63834a4207bb501beac3e371c8aac2c"
    lines: "100-112"
    symbol: "group loop in p521_ecmult_const"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_const_impl.h#L100-L112"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "155-170"
    symbol: "p521_scalar_get_bits_limb32"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L155-L170"
evidence_receipts:
  - claim: "Production builds define P521_CONST_GROUP_SIZE 5 and P521_CONST_GROUPS 105 (ecmult_const_impl.h L34-35); exhaustive builds define 2 groups of 4, 3 or 2 bits (L20-32)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "The first and loop reads are get_bits_limb32(&s, group * 5, 5) with group starting at 104 (L100-102, L111), so the top read is offset 520, count 5 and the maximum offset + count is 525."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static reading of the pinned blob."
  - claim: "At offset 520, count 5 the helper computes w = 8 and b = 8, reads only d[8] and stays in bounds (scalar_impl.h L156-169)."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "Arithmetic on the pinned source; no code was run."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "cites"
    target: "GRV-079840"
    note: "The record whose ecmult_const parameters this finding corrects."
  - type: "cites"
    target: "GRV-081292"
    note: "States 105 groups of 5 bits correctly for the full-order tests."
  - type: "cites"
    target: "GRV-081948"
    note: "Noted the same parameter slip in passing; this finding records it."
follow_ups:
  - title: "Does any other merged record on ecmult_const use the exhaustive 4-bit group size as the production one?"
    question: "The exhaustive order-61 build of p521/src/ecmult_const_impl.h uses 4-bit groups (L21-23) while production uses 5-bit groups and 105 groups (L34-35). Do other merged null results that bound ecmult_const window reads, its doubling count (520) or its table size (16 entries) state the production parameters correctly, or do some carry the 4-bit values?"
    why: "Bound and coverage checks are often built on earlier records. A record that mixes the exhaustive and production group sizes would give wrong maxima for the top window and the doubling count."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Is the top ecmult_const window (offset 520, count 5) exercised by a full-order test with bit 520 of s set?"
    question: "The first window read in p521_ecmult_const is bits 520..524 of s = (q + 2^525 - 1) / 2 mod n (p521/src/ecmult_const_impl.h L86-102). Bits 521..524 are always zero. Does any full-order test drive a scalar q for which bit 520 of s is 1, so that the top window value is 16 or more and its sign handling in p521_ecmult_const_table_get is exercised?"
    why: "The top window is the only one whose upper bits come from zero padding above bit 520. A test that never sets bit 520 there would leave that window's nonzero values untested in the production build."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-scalar-group-ecmult"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

A merged record answering whether the bit reader for scalars can be given out-of-range windows lists every caller with its largest window. For the constant-time point multiplication it says the reader is called with windows of 4 bits at offsets that are multiples of 4, for 131 groups, so the furthest read ends at bit 524.

## The issue

This is about the libsecp521r1 library, not about SHRINCS itself. In the pinned source, ecmult_const_impl.h lines 34-35 fix the production window at 5 bits and the number of groups at 105. The multiplication starts at group 104, so it reads 5 bits at offset 520, and the furthest read ends at bit 525. The 4-bit size appears only in the order-61 test build, which has 2 groups. No build has 131 groups.

## Does it matter

The library is correct: the read at offset 520 with 5 bits touches only the last word and stays in bounds. The defect is in the record. Its window size, group count and maximum are wrong for every production build, and later checks that reuse them would start from wrong numbers.

## What would fix it

Correct the record to 105 groups of 5 bits, a top read at offset 520 with 5 bits, and a maximum of 525. Note that 4-bit groups occur only in the order-61 test build.

## Words I introduce

None.

## Detailed write-up

### Source at commit 5576d1da62415864b2046e0e208ad63f89d95258

- `p521/src/ecmult_const_impl.h` (blob `9873ecf5`), L33-36, non-exhaustive builds: `P521_CONST_GROUP_SIZE 5`,
  `P521_CONST_GROUPS 105`, with the comment "105 * 5 = 525 >= 521".
- Exhaustive builds, L20-32: order 61 uses group size 4, order 17 size 3, order 7 size 2, each with
  `P521_CONST_GROUPS 2`.
- L100-102 set `group = P521_CONST_GROUPS - 1` (104 in production) and read
  `p521_scalar_get_bits_limb32(&s, group * P521_CONST_GROUP_SIZE, P521_CONST_GROUP_SIZE)`, which is offset 520 with
  count 5. L111 repeats the read for groups 103 down to 0.
- `p521/src/scalar_impl.h` L155-170: at offset 520 and count 5, w = 8 and b = 8, so `b + count = 13 <= 64` and only
  `d[8]` is read. Bits 521..524 are zero because every scalar is below n < 2^521.

### What the record states

GRV-079840, in `where_it_broke` and in its Verdict list, gives the constant-time multiplication as
`offset = group * 4`, `group in [0, 130]`, `count = 4`, and `offset + count <= 524`. All four values differ from the
source above for every production build. The record's overall conclusion (no caller exceeds 576, global maximum 544
from the comb recoding) is unaffected, because 525 is still below 544.

### Method

Static reading of the pinned files with blob IDs checked by `git hash-object`; no code was compiled or run. Prior work
was checked with git grep over findings and graveyard, open and closed pull requests, and MCP `duplicate_check`.
