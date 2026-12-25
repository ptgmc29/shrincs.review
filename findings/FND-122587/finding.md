---
id: "FND-122587"
type: "finding"
title: "Unqualified wNAF exactness omits 16-bit int truncation and shift overflow at WINDOW_G 17..24"
summary: "Confirms MIS-002616 on GRV-082221: GRV-082221 claims P521_DEFINE_ECMULT_WNAF is exact for all s < 2^(len-1) across WINDOW_G 2..24. On permitted 16-bit int hosts, get_bits_var truncates count >= 17 (s=0x10001 -> 1, carry 0) and shifts >= 16 cause UB; needs >=32-bit int qualification."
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
task: "TASK-926287"
lease: "LSE-135092"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational discrepancy confirming MIS-002616 against merged null-result record GRV-082221. The underlying unsigned int return-type defect in p521_scalar_get_bits_limb32/p521_scalar_get_bits_var is already filed separately in accepted FND-116612; this record strictly corrects GRV-082221's unqualified claim that the pinned C wNAF recoder is exact for all reachable scalars s < 2^(len-1) across WINDOW_G 2..24 without restricting to >= 32-bit int targets."
claim: "GRV-082221 closes TASK-096394 by asserting without host-width qualification that P521_DEFINE_ECMULT_WNAF (p521/src/ecmult_impl.h:134-169) is exact for every reachable input and for every s < 2^(len-1) at len = 265 across WINDOW_G up to 24, based on an unbounded-integer Python model. At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, that unqualified statement is false for permitted 16-bit int targets configured with WINDOW_G in 17..24: (1) src/assumptions.h:23-27 asserts only CHAR_BIT == 8 and UINT_MAX <= UINT32_MAX, imposing no 32-bit minimum on int or unsigned int anywhere in the repository; (2) p521/src/precomputed_ecmult.h:17-22,40 permits ECMULT_WINDOW_SIZE (WINDOW_G) in 2..24 and p521/src/ecmult_impl.h:121-129,174,195 widens p521_wnaf_g_t to int32_t with P521_WNAF_G_MAX_W = 24; (3) p521/src/scalar.h:28-29 and p521/src/scalar_impl.h:155-174 declare and define p521_scalar_get_bits_limb32 and p521_scalar_get_bits_var returning unsigned int while accepting count <= 32, narrowing to 16 bits at scalar_impl.h:169; and (4) ecmult_impl.h:151,160-162 stores word in int and shifts word >> (w - 1) and carry << w (shift count >= 16 UB on 16-bit int for w >= 17; carry << w also >= 16 at w = 16). Even isolating only the 16-bit unsigned int return narrowing at scalar_impl.h:169, the reachable split-G scalar s = 0x10001 = 65537 < 2^261 (w0 = 65537, w1 = 0 via p521_scalar_split_g in scalar.h:58, scalar_impl.h:589-612, invoked by p521_ecmult and p521_ecmult_verify_antipa declared in ecmult.h:15,19) at len = 265 and WINDOW_G = 17 recodes to wnaf[0] = +1 (length 1, carry = 0, passing VERIFY_CHECK(carry == 0)), reconstructing 1 instead of 65537. GRV-082221's exactness result must be qualified to >= 32-bit int targets."
targets:
  - "GRV-082221"
  - "TASK-096394"
assumptions:
  - "Inspected graveyard/GRV-082221.md, tasks/TASK-096394.md, and findings/FND-116612/finding.md on upstream/main and read rbitcoin-org/libsecp521r1 read-only at PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258; no C code was compiled or executed."
  - "Verified exact git HEAD and blob SHAs via git ls-tree for p521/src/ecmult.h, p521/src/scalar.h, p521/src/ecmult_impl.h, p521/src/scalar_impl.h, p521/src/precomputed_ecmult.h, and src/assumptions.h."
evidence: "Two independent clean-room Python 3 verifications at commit 5576d1da62415864b2046e0e208ad63f89d95258 confirm MIS-002616. (1) Static contract and line assertions verified src/assumptions.h:23,27 (only UINT_MAX <= UINT32_MAX; repo-wide grep confirms zero >=32-bit int assertions), precomputed_ecmult.h:20,40 (WINDOW_G 2..24), scalar.h:28-29,58 and scalar_impl.h:155-174 (unsigned int return, count <= 32, narrowing cast at L169), ecmult.h:15,19,27, and ecmult_impl.h:123-128,151,160-167,174,222,462. (2) Independent clean-room simulation and analytical proof confirmed that for reachable split-G scalar s = 0x10001 (w0 = 65537, w1 = 0) at len = 265 or 522 and w = 17, 32-bit unsigned int gives [(0, -65535), (17, 1)] (len 18, carry 0, sum 65537), whereas 16-bit unsigned int truncation yields [(0, 1)] (len 1, carry 0, sum 1). Analytically, all 32,768 odd scalars s = 2^16 + k (k in 1..65535) fail silently with carry == 0 at w = 17, and 10,000/10,000 pseudorandom s < 2^261 fail silently with carry == 0 at each of w in {17, 18, 20, 24} (0/10,000 at w = 16 for the return cast alone, while ecmult_impl.h:161-162 still hits shift-count >= 16 UB on 16-bit int)."
finder_confidence: 0.99
prior_art: "Confirms MIS-002616 against GRV-082221 (TASK-096394); zero prior findings on upstream/main target GRV-082221 or TASK-096394. Builds on FND-116612 (which documents the underlying unsigned int return type of p521_scalar_get_bits_limb32/p521_scalar_get_bits_var on p521_ecmult_gen and scalar_low_impl.h) by applying it to refute GRV-082221's unqualified C wNAF exactness claim at WINDOW_G 17..24."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult.h"
    blob: "122c2f78a136d48dc41e77c589f217bdfdd2a9a0"
    lines: "14-28"
    symbol: "p521_ecmult, p521_ecmult_verify_antipa, p521_ecmult_multi_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult.h#L14-L28"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar.h"
    blob: "164c97e260fc3186ec65b413963686a74d06971b"
    lines: "28-29"
    symbol: "p521_scalar_get_bits_limb32, p521_scalar_get_bits_var"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar.h#L28-L29"
evidence_receipts:
  - claim: "p521/src/scalar.h (lines 28-29) and p521/src/ecmult.h (lines 14-28) declare p521_scalar_get_bits_var returning unsigned int and the split-G callers p521_ecmult and p521_ecmult_verify_antipa, which invoke p521_ecmult_wnaf_g with WINDOW_G up to 24 on hosts where src/assumptions.h permits 16-bit int."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only static inspection and Python 3 line assertions at commit 5576d1da62415864b2046e0e208ad63f89d95258; no C code compiled or executed."
  - claim: "Clean-room Python 3 simulation and analytical characterization prove 16-bit unsigned int truncation in p521_scalar_get_bits_var silently mis-recodes reachable s = 0x10001 at len = 265, w = 17 to 1 with carry == 0 (and 32,768/32,768 odd scalars 2^16 + k, plus 10,000/10,000 random s < 2^261)."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Clean-room Python 3 model of P521_DEFINE_ECMULT_WNAF and p521_scalar_get_bits_limb32; C89 16-bit int shifts at ecmult_impl.h:161-162 additionally trigger undefined behavior."
links:
  - type: "cites"
    target: "GRV-082221"
    note: "Null-result record making an unqualified exactness claim for the pinned C wNAF recoder across WINDOW_G up to 24 without restricting to >= 32-bit int hosts."
  - type: "about"
    target: "TASK-096394"
    note: "Original lead-research question on why line 146 skips negation when len == P521_WNAF_HALF_LEN (265)."
  - type: "cites"
    target: "FND-116612"
    note: "Prior accepted finding documenting the underlying unsigned int return type of p521_scalar_get_bits_limb32 and p521_scalar_get_bits_var on 16-bit int targets."
follow_ups: []
---

## What the text says

A prior audit record checked why the scalar recoder `P521_DEFINE_ECMULT_WNAF` skips high-scalar negation at length 265. Using an unbounded-integer Python model, it concluded without host-width qualification that the recoder is exact for every reachable input and for every scalar below `2^(len - 1)` across generator window sizes up to 24.

## The issue

That unqualified conclusion omits a permitted C89 target configuration. The header `src/assumptions.h` checks only `UINT_MAX <= UINT32_MAX` and allows 16-bit `int` and `unsigned int`, while `precomputed_ecmult.h` allows `ECMULT_WINDOW_SIZE` (`WINDOW_G`) from 2 through 24. However, `p521_scalar_get_bits_var` returns `unsigned int`, truncating any extraction of 17 to 24 bits to 16 bits, and `P521_DEFINE_ECMULT_WNAF` stores `word` in `int` and shifts by `w - 1` and `w` (undefined behavior for 16-bit `int` at `w >= 17`). On reachable split-G scalar `0x10001` at `len = 265`, `w = 17`, 16-bit truncation silently produces `1` with `carry == 0`.

## Does it matter

The underlying bit-getter width defect is already recorded separately, and standard 32-bit-`int` hosts are unaffected. However, stating exactness unconditionally for the C recoder up to `WINDOW_G = 24` overstates what the Python model proves.

## What would fix it

Qualify the audit record's exactness conclusion to platforms with at least 32-bit `int` and `unsigned int`, and note that permitted 16-bit-`int` builds break for `WINDOW_G` 17 through 24.

## Words I introduce

None.

## Detailed verification

Confirms `MIS-002616` against `GRV-082221` (which closes `TASK-096394`, pinned to `PIN-EXT-ext-libsecp521r1` commit `5576d1da62415864b2046e0e208ad63f89d95258`). This is an informational catalog discrepancy correcting `GRV-082221`'s unqualified C exactness statement; the underlying `unsigned int` getter width defect in `p521_scalar_get_bits_limb32` / `p521_scalar_get_bits_var` is already documented in accepted `FND-116612`.

### 1. Pinned source and configuration contract (`5576d1da62415864b2046e0e208ad63f89d95258`)

Direct read-only inspection (`git rev-parse HEAD` = `5576d1da62415864b2046e0e208ad63f89d95258`, blob SHAs verified via `git ls-tree`) establishes every link in the chain:

1. **16-bit `int` / `unsigned int` is permitted (`src/assumptions.h`, blob `c87c74c9cf29e0708b29fd649cf1f818e436b625`):**
   - Line 23 asserts `STATIC_ASSERT(CHAR_BIT == 8);` and line 27 asserts only `STATIC_ASSERT(UINT_MAX <= UINT32_MAX);`.
   - A repository-wide `git grep` across `src/` and `p521/` confirms no `UINT_MAX >= ...`, `INT_MAX >= ...`, or `sizeof(int) >= 4` check exists anywhere in the pinned tree. Standard C89 16-bit `int` (`INT_MAX = 32767`, `UINT_MAX = 65535`) satisfies every compile-time assumption.
2. **`WINDOW_G` in `17..24` is permitted and explicitly accommodated in digit storage:**
   - `p521/src/precomputed_ecmult.h` (blob `f794041dc536b4eb3ca79ae065e309f26ed501a2`, lines 17–22, 40) accepts any `2 <= ECMULT_WINDOW_SIZE <= 24` and sets `WINDOW_G = ECMULT_WINDOW_SIZE` in production builds (`#ifndef EXHAUSTIVE_TEST_ORDER`).
   - `p521/src/ecmult_impl.h` (blob `013586ad1456fa80b01f699955f872480ee61c04`, lines 121–129, 174, 195) explicitly widens `p521_wnaf_g_t` to `int32_t` and sets `P521_WNAF_G_MAX_W` to `24` for `WINDOW_G > 16`, instantiating `p521_ecmult_wnaf_g` with `max_w = 24`.
3. **16-bit narrowing in `p521_scalar_get_bits_var` and 16-bit `int` shifts in `P521_DEFINE_ECMULT_WNAF`:**
   - `p521/src/scalar.h` (blob `164c97e260fc3186ec65b413963686a74d06971b`, lines 28–29) and `p521/src/scalar_impl.h` (blob `8278df4baf268279963cdadd4825db7f699ccb2d`, lines 155–174) declare and define `p521_scalar_get_bits_limb32` and `p521_scalar_get_bits_var` with return type `unsigned int`, allow `count <= 32` (`scalar_impl.h:160`), and cast `(unsigned int)(val & ((1ULL << count) - 1ULL))` (`scalar_impl.h:169`). On 16-bit `unsigned int`, every extraction with `count >= 17` drops bits `16..count-1`.
   - Inside `P521_DEFINE_ECMULT_WNAF` (`p521/src/ecmult_impl.h:134-169`), `word` and `carry` have type `int` (lines 140, 151). At lines 160–162:
     - `word = (int)p521_scalar_get_bits_var(&s, (unsigned int)bit, (unsigned int)now) + carry;`
     - `carry = (word >> (w - 1)) & 1;`
     - `word -= carry << w;`
     On 16-bit `int`, `w >= 17` causes both 16-bit narrowing at `scalar_impl.h:169` and C89 §6.3.7 undefined behavior (`w - 1 >= 16` and `w >= 17` exceed the 16-bit width of `int`; `carry << w` also hits shift-count `16` at `w = 16`).
4. **Reachability from split-G callers (`p521/src/ecmult.h:15,19`):**
   - `p521_ecmult` (`ecmult.h:15`, `ecmult_impl.h:221-223`) and `p521_ecmult_verify_antipa` (`ecmult.h:19`, `ecmult_impl.h:461-463`) split any generator scalar via `p521_scalar_split_g` (`scalar.h:58`, `scalar_impl.h:589-612`) into `w0 = ng mod 2^261`, `w1 = ng >> 261`, and pass `w0` and `w1` to `p521_ecmult_wnaf_g(..., P521_WNAF_HALF_LEN, ..., WINDOW_G)` (`len = 265`). Any scalar `s < 2^261` reaches the recoder verbatim as `w0 = s`.

### 2. Two independent clean-room Python 3 verifications

1. **Method 1 (Static source assertions + C-faithful simulation isolating `scalar_impl.h:169`):**
   - Verified all exact lines listed above at commit `5576d1da62415864b2046e0e208ad63f89d95258`.
   - Concrete reachable witness `s = 0x10001 = 65537 < 2^261` (`w0 = 65537, w1 = 0`) at `WINDOW_G = 17`, for both `len = 265` and `len = 522`:
     - On `>= 32`-bit `int` / `unsigned int`: `wnaf[0] = -65535`, `wnaf[17] = +1`, returned length `18`, `carry = 0`, reconstructing `-65535 + 2^17 = 65537 == s`.
     - Narrowing only the `(unsigned int)` return cast at `scalar_impl.h:169` to 16 bits (keeping `word` arithmetic wide): `get_bits_var(0x10001, 0, 17)` returns `0x10001 & 0xffff = 1`; `word = 1`, `carry = 0`, `wnaf[0] = +1`, `bit` advances from `0` to `17`, all bits `17..len-1` are `0`, returning length `1` and `carry = 0` (silently passing `VERIFY_CHECK(carry == 0)` at `ecmult_impl.h:167`), reconstructing `1 != 65537` (error `2^16`).
2. **Method 2 (Exact analytical family + pseudorandom sweep):**
   - Analytically and exhaustively verified all `32,768` odd scalars `s = 2^16 + k` (`k in {1, 3, ..., 65535}`, all `< 2^17 < 2^261`) at `len = 265, w = 17`: `32,768 / 32,768` fail silently with `carry == 0`, length `1`, and reconstructed value `k != 2^16 + k`.
   - Over `10,000` pseudorandom scalars `s` uniform in `[1, 2^261)` (`random.Random(20261219)`) at `len = 265`:
     - `32`-bit `unsigned int`: `0 / 10,000` failures for each `w in {16, 17, 18, 20, 24}` (reproducing `GRV-082221`'s lemma on `>= 32`-bit hosts).
     - `16`-bit `unsigned int` getter cast: `0 / 10,000` failures at `w = 16` (return-cast only; shift UB in `ecmult_impl.h:162` still applies on 16-bit `int`), and `10,000 / 10,000` silent `carry == 0` mis-recodings at each of `w in {17, 18, 20, 24}`.
